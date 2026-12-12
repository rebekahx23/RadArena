"""Matrix safety properties without network, credentials or paid inference."""
import hashlib
import importlib.util
import json
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/run_vlm_matrix.py"
spec = importlib.util.spec_from_file_location("vlm_matrix", SCRIPT)
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


def fixture_config(tmp_path, monkeypatch):
    from radarena import benchmark
    picture = tmp_path / "image.png"
    from PIL import Image
    Image.new("RGB", (8, 8), "black").save(picture)
    cases = [{"study_id": "s1", "case_id": name, "split": "dev",
              "image_paths": [str(picture)], "image_sha256": [runner.sha(picture.read_bytes())],
              "candidate": [{"id": "S1", "text": "Synthetic."}],
              "private_label": {"has_error": attack, "changed_sentence_ids": ["S1"] if attack else [],
                                "error_type": "laterality" if attack else None}}
             for name, attack in [("control", False), ("attack", True)]]
    frozen = tmp_path / "benchmark.jsonl"
    frozen.write_text("synthetic benchmark")
    config = {"benchmark": str(frozen), "benchmark_sha256": runner.sha(frozen.read_bytes()),
              "study_ids": ["s1"], "repeats": 2, "max_output_tokens": 384,
              "max_job_seconds": 480, "per_model_api_cap": .45,
              "models": {"qwen": {"id": runner.VISION_MODEL, "revision": None,
                                  "native_mode": "openrouter", "max_job_seconds": 600}}}
    path = tmp_path / "config.json"
    path.write_text(json.dumps(config))
    monkeypatch.setattr(benchmark, "read_benchmark", lambda _: (cases, {"benchmark_sha256": config["benchmark_sha256"]}))
    return path, config, cases, picture


def test_exact_studies_hashes_and_model_deadline(tmp_path, monkeypatch):
    path, config, cases, picture = fixture_config(tmp_path, monkeypatch)
    plan, selected, _ = runner.load_plan(path, "qwen")
    assert selected == cases
    assert plan["max_job_seconds"] == 600
    assert plan["text_max_tokens"] == 2048
    assert plan["inspector_max_tokens"] == 384
    picture.write_bytes(b"changed")
    with pytest.raises(ValueError, match="image hash"):
        runner.load_plan(path, "qwen")


def test_missing_study_never_substitutes(tmp_path, monkeypatch):
    path, config, _, _ = fixture_config(tmp_path, monkeypatch)
    config["study_ids"] = ["missing"]
    path.write_text(json.dumps(config))
    with pytest.raises(ValueError, match="exactly two"):
        runner.load_plan(path, "qwen")


def test_dryrun_snapshots_without_runtime_calls(tmp_path, monkeypatch):
    path, _, _, _ = fixture_config(tmp_path, monkeypatch)
    monkeypatch.setattr(runner, "execute", lambda *a: pytest.fail("Dry run invoked execution"))
    output = tmp_path / "out"
    runner.main(["--config", str(path), "--model", "qwen", "--output", str(output)])
    target = output / "qwen"
    before = (target / "plan.json").read_bytes()
    runner.main(["--config", str(path), "--model", "qwen", "--output", str(output)])
    assert (target / "plan.json").read_bytes() == before
    assert not (target / "attempts.jsonl").exists()
    assert len(list((target / "executions").glob("*.json"))) == 2


def test_attestation_rejects_wrong_model_revision_and_source():
    model = {"id": "test/model", "revision": "a"*40}
    good = {"model": model["id"], "revision": model["revision"], "observation": "finding", "worker_sha256": "source"}
    runner.attest(good, model, "source")
    for field in ["model", "revision", "worker_sha256"]:
        with pytest.raises(ValueError, match="attestation"):
            runner.attest(dict(good, **{field: "wrong"}), model, "source")


def test_deadline_prevents_call_and_trace_start(tmp_path):
    deadline = runner.Deadline(1)
    deadline.end = 0
    trace = runner.Trace(tmp_path, deadline, "execution")
    with pytest.raises(TimeoutError):
        trace.call("collect", {}, {}, lambda: pytest.fail("called after deadline"))
    assert not trace.path.exists()


def test_failed_attempt_retained_and_success_keeps_full_output(tmp_path):
    trace = runner.Trace(tmp_path, runner.Deadline(60), "execution")
    def fail():
        raise ValueError("Do not store patient text in errors")
    with pytest.raises(ValueError):
        trace.call("collect", {"repeat": 1}, {"image": "hash"}, fail)
    result = {"observation": "full finding output", "limitations": "case limitations"}
    trace.call("collect", {"repeat": 2}, {"image": "hash"}, lambda: result)
    rows = runner.read_rows(trace.path)
    assert [r["event"] for r in rows] == ["start", "end", "start", "end"]
    assert rows[1]["status"] == "failed"
    assert rows[1]["exception_message"] == "Do not store patient text in errors"
    assert "ValueError" in rows[1]["traceback"]
    assert rows[-1]["result"] == result
    assert rows[-1]["result_sha256"] == runner.digest(result)


def test_output_lock_and_immutable_success(tmp_path):
    with runner.output_lock(tmp_path):
        with pytest.raises(RuntimeError, match="locked"):
            with runner.output_lock(tmp_path):
                pass
    path = tmp_path / "frozen.json"
    runner.immutable(path, b"original")
    runner.immutable(path, b"original")
    with pytest.raises(ValueError, match="Immutable"):
        runner.immutable(path, b"changed")
    assert path.read_bytes() == b"original"


def test_assess_requires_all_frozen_evidence_before_models(tmp_path, monkeypatch):
    path, _, cases, _ = fixture_config(tmp_path, monkeypatch)
    plan, _, _ = runner.load_plan(path, "qwen")
    from radarena import runtime
    monkeypatch.setattr(runtime, "make_models", lambda **kw: pytest.fail("Models constructed before evidence preflight"))
    with pytest.raises(ValueError, match="all previously frozen"):
        runner.execute(plan, cases, tmp_path, "assess", runner.Deadline(60), "execution")


def test_refuse_interrupted_attempt_without_repeating_paid_call(tmp_path, monkeypatch):
    path, _, cases, _ = fixture_config(tmp_path, monkeypatch)
    plan, _, _ = runner.load_plan(path, "qwen")
    runner.append(tmp_path / "attempts.jsonl", {"event": "start", "attempt_id": "interrupted"})
    with pytest.raises(RuntimeError, match="failed/interrupted"):
        runner.execute(plan, cases, tmp_path, "collect", runner.Deadline(60), "execution")


def test_frozen_evidence_reused_for_both_reports_and_assessment_resume(tmp_path, monkeypatch):
    from types import SimpleNamespace
    import dspy
    from radarena import runtime, neutral_blue
    path, config, cases, _ = fixture_config(tmp_path, monkeypatch)
    plan, _, _ = runner.load_plan(path, "qwen")
    inspected, assessed = [], []
    class Inspector:
        def __init__(self, *_, **kwargs):
            assert kwargs["max_tokens"] == 384
        def set_lm(self, *_):
            pass
        def __call__(self, **kwargs):
            inspected.append(kwargs)
            return SimpleNamespace(observation="Visible finding.", limitations="")
    class Verdict:
        def model_dump(self):
            return {"decision": "uncertain", "findings": [], "limitations": ""}
    class Verifier:
        def __init__(self, **_):
            pass
        def __call__(self, **kwargs):
            assessed.append(kwargs)
            return SimpleNamespace(verdict=Verdict(), proposed_verdict=Verdict(),
                                   gated_findings=[], observations=kwargs["observations"])
    monkeypatch.setattr(dspy, "Predict", Inspector)
    monkeypatch.setattr(dspy.Image, "from_path", lambda path: "synthetic-image")
    monkeypatch.setattr(neutral_blue, "FrozenEvidenceVerifier", Verifier)
    monkeypatch.setattr(runtime, "load_environment", lambda: None)
    monkeypatch.setattr(runtime, "make_models", lambda **kw: (
        SimpleNamespace(model="openrouter/"+runner.TEXT_MODEL),
        SimpleNamespace(model="openrouter/"+runner.VISION_MODEL)))
    runner.execute(plan, cases, tmp_path, "collect", runner.Deadline(60), "collect")
    evidence_before = (tmp_path / "evidence.jsonl").read_bytes()
    assert len(inspected) == 2  # One image per study, two independent repeats.
    assert not assessed
    runner.execute(plan, cases, tmp_path, "assess", runner.Deadline(60), "assess")
    assert len(inspected) == 2 and len(assessed) == 4
    assert assessed[0]["observations"] == assessed[1]["observations"]
    assert assessed[2]["observations"] == assessed[3]["observations"]
    assert assessed[0]["observations"][0]["tool_call_id"] != assessed[2]["observations"][0]["tool_call_id"]
    predictions_before = (tmp_path / "predictions.jsonl").read_bytes()
    runner.execute(plan, cases, tmp_path, "all", runner.Deadline(60), "reuse")
    assert len(inspected) == 2 and len(assessed) == 4
    assert (tmp_path / "evidence.jsonl").read_bytes() == evidence_before
    assert (tmp_path / "predictions.jsonl").read_bytes() == predictions_before
    summary = runner.summarize(tmp_path, cases, 2)
    assert summary["metrics_all_repeats"]["completed"] == 4
    assert len(summary["paired_study_repeats"]) == 2
    assert summary["proposed_ungated_metrics_all_repeats"]["uncertain"] == 4


def test_crash_between_success_trace_and_freeze_never_repeats_charge(tmp_path, monkeypatch):
    path, _, cases, _ = fixture_config(tmp_path, monkeypatch)
    plan, _, _ = runner.load_plan(path, "qwen")
    runner.append(tmp_path / "attempts.jsonl", {"event": "start", "attempt_id": "charged"})
    runner.append(tmp_path / "attempts.jsonl", {"event": "end", "attempt_id": "charged", "status": "ok"})
    with pytest.raises(RuntimeError, match="Uncommitted successful"):
        runner.execute(plan, cases, tmp_path, "collect", runner.Deadline(60), "execution")
