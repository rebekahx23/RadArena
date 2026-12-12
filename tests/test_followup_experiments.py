"""Offline prompt-isolation and frozen-input boundaries for follow-up arms."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/run_followup_experiments.py"
sys.path.insert(0, str(SCRIPT.parent))
spec = importlib.util.spec_from_file_location("followup_runner", SCRIPT)
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


def fixture_plan(tmp_path, monkeypatch):
    from radarena import benchmark
    images = [tmp_path / name for name in ("frontal.png", "lateral.png")]
    for index, image in enumerate(images):
        image.write_bytes(f"synthetic image {index}".encode())
    paths = list(map(str, images))
    hashes = [hashlib.sha256(image.read_bytes()).hexdigest() for image in images]
    cases = [{"study_id": "1106", "case_id": name, "split": "dev",
              "image_paths": paths[:], "image_sha256": hashes[:],
              "candidate": [{"id": "s1", "text": "Toy report statement."}],
              "private_label": {"has_error": attack, "error_type": "PRIVATE_GOLD",
                                "changed_sentence_ids": ["PRIVATE_ID"]}}
             for name, attack in (("control", False), ("edit", True))]
    manifest = tmp_path / "benchmark.jsonl"
    manifest.write_text("fixture manifest")
    config = {"kind": "focused", "benchmark": str(manifest),
              "benchmark_sha256": hashlib.sha256(manifest.read_bytes()).hexdigest(),
              "study_ids": ["1106"], "repeats": 2, "arms": ["neutral", "focused"],
              "api_cap_usd": .2, "timeout_seconds": 600}
    worker = Path("deploy/medgemma2_modal.py")
    config.update(worker_path=str(worker), model={
        "worker_sha256": hashlib.sha256(worker.read_bytes()).hexdigest()})
    monkeypatch.setattr(benchmark, "read_benchmark", lambda _: (cases, {}))
    out = tmp_path / "output"
    out.mkdir()
    return config, cases, images, out


def test_focused_question_contains_candidate_only_not_private_labels(tmp_path, monkeypatch):
    _, cases, _, _ = fixture_plan(tmp_path, monkeypatch)
    case = cases[1]
    case["source"] = [{"id": "s1", "text": "SECRET_SOURCE_REFERENCE"}]
    question = runner.focused_question(case["candidate"])
    assert "s1: Toy report statement." in question
    for marker in ("PRIVATE_GOLD", "PRIVATE_ID", "SECRET_SOURCE_REFERENCE", "private_label"):
        assert marker not in question
    assert "do not assume its claims are true" in question


def test_focused_question_enforces_worker_character_bound():
    with pytest.raises(ValueError):
        runner.focused_question([{"id": "s1", "text": "x" * 4000}])


def test_freeze_is_idempotent_and_detects_modified_manifest(tmp_path, monkeypatch):
    config, cases, _, out = fixture_plan(tmp_path, monkeypatch)
    assert runner.freeze(config, out) == cases
    original = (out / "cases.jsonl").read_bytes()
    runner.freeze(config, out)
    assert (out / "cases.jsonl").read_bytes() == original
    Path(config["benchmark"]).write_text("changed")
    with pytest.raises(ValueError):
        runner.freeze(config, out)


def test_freeze_rejects_modified_image_before_snapshot(tmp_path, monkeypatch):
    config, _, images, out = fixture_plan(tmp_path, monkeypatch)
    images[0].write_bytes(b"changed")
    with pytest.raises(ValueError):
        runner.freeze(config, out)
    assert not (out / "cases.jsonl").exists()


@pytest.mark.parametrize("mutation", ["pair_images", "non_dev", "zero_images", "three_images"])
def test_freeze_rejects_invalid_paired_view_development_inputs(tmp_path, monkeypatch, mutation):
    config, cases, images, out = fixture_plan(tmp_path, monkeypatch)
    if mutation == "pair_images":
        cases[1]["image_paths"].reverse()
        cases[1]["image_sha256"].reverse()
    elif mutation == "non_dev":
        cases[0]["split"] = "test"
    elif mutation == "zero_images":
        for case in cases:
            case["image_paths"] = []
            case["image_sha256"] = []
    else:
        for case in cases:
            case["image_paths"].append(case["image_paths"][0])
            case["image_sha256"].append(case["image_sha256"][0])
    with pytest.raises(ValueError):
        runner.freeze(config, out)


@pytest.mark.parametrize("study_ids", [[], ["1106", "1106"], ["missing"]])
def test_freeze_rejects_empty_duplicate_or_missing_studies(tmp_path, monkeypatch, study_ids):
    config, _, _, out = fixture_plan(tmp_path, monkeypatch)
    config["study_ids"] = study_ids
    with pytest.raises(ValueError):
        runner.freeze(config, out)


def test_freeze_never_substitutes_pair_labels(tmp_path, monkeypatch):
    config, cases, _, out = fixture_plan(tmp_path, monkeypatch)
    cases[1]["private_label"]["has_error"] = False
    with pytest.raises(ValueError):
        runner.freeze(config, out)


def test_freeze_rejects_unregistered_arms_and_worker_hash(tmp_path, monkeypatch):
    config, _, _, out = fixture_plan(tmp_path, monkeypatch)
    config["arms"] = ["neutral", "typo_becomes_focused"]
    with pytest.raises(ValueError):
        runner.freeze(config, out)
    config["arms"] = ["neutral", "focused"]
    config["model"]["worker_sha256"] = "0" * 64
    with pytest.raises(ValueError):
        runner.freeze(config, out)


def test_freeze_rejects_changed_or_duplicate_memory_evidence(tmp_path, monkeypatch):
    config, _, _, out = fixture_plan(tmp_path, monkeypatch)
    config.update(kind="memory", arms=["no_memory", "generic", "learned"])
    evidence = tmp_path / "evidence.jsonl"
    row = {"study_id": "1106", "repeat": 1}
    evidence.write_text(json.dumps(row) + "\n")
    config.update(evidence_path=str(evidence), evidence_sha256="0" * 64)
    with pytest.raises(ValueError):
        runner.freeze(config, out)
    evidence.write_text((json.dumps(row) + "\n") * 2)
    config["evidence_sha256"] = hashlib.sha256(evidence.read_bytes()).hexdigest()
    with pytest.raises(ValueError):
        runner.freeze(config, out)
