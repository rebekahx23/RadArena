"""Recovery must preserve completed predictions and refuse changed comparisons."""
import hashlib
import json
import runpy
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
from PIL import Image

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/pilot_medgemma2.py"


def prepare(monkeypatch, tmp_path):
    from radarena import benchmark
    image = tmp_path / "image.png"
    Image.new("RGB", (8, 8)).save(image)
    cases = [{"case_id": name, "study_id": "fixture", "split": "dev",
              "candidate": [{"id": "s1", "text": "Synthetic fixture."}],
              "image_paths": [str(image)], "image_sha256": [hashlib.sha256(image.read_bytes()).hexdigest()],
              "private_label": {"has_error": name == "attack", "changed_sentence_ids": ["s1"] if name == "attack" else [],
                                "error_type": "laterality" if name == "attack" else None}}
             for name in ("attack", "control")]
    monkeypatch.setattr(benchmark, "read_benchmark", lambda _: (cases, {"benchmark_sha256": "fixture-hash"}))
    main = runpy.run_path(str(SCRIPT), run_name="pilot_test")["main"]
    output = tmp_path / "run"
    argv = [str(SCRIPT), "--output", str(output), "--revision", "a" * 40]
    monkeypatch.setattr(sys, "argv", argv)
    main()
    return main, output, argv, cases


def test_resume_keeps_original_plan_and_refuses_changed_models(monkeypatch, tmp_path):
    main, output, argv, _ = prepare(monkeypatch, tmp_path)
    original = (output / "plan.json").read_bytes()
    monkeypatch.setattr(sys, "argv", argv + ["--resume"])
    main()
    assert (output / "plan.json").read_bytes() == original
    monkeypatch.setattr(sys, "argv", argv + ["--resume", "--general-model", "qwen/qwen3-vl-8b-instruct"])
    with pytest.raises(ValueError, match="cannot change"):
        main()
    assert (output / "plan.json").read_bytes() == original


def test_completed_resume_makes_no_inference_calls(monkeypatch, tmp_path):
    from radarena import runtime
    main, output, argv, cases = prepare(monkeypatch, tmp_path)
    plan = json.loads((output / "plan.json").read_text())
    config = {"text": plan["general_model"], "vision": plan["general_vision_model"], "max_tokens": 2048}
    plan["models"] = config
    (output / "plan.json").write_text(json.dumps(plan))
    rows = [{"case_id": c["case_id"], "study_id": c["study_id"], "variant": arm,
             "private_label": c["private_label"], "status": "ok",
             "verdict": {"decision": "uncertain", "findings": []}}
            for c in cases for arm in plan["arms"]]
    predictions = output / "predictions.jsonl"
    predictions.write_text("".join(json.dumps(r) + "\n" for r in rows))
    original = predictions.read_bytes()
    monkeypatch.setattr(runtime, "load_environment", lambda: None)
    monkeypatch.setattr(runtime, "model_config", lambda: config)
    monkeypatch.setattr(runtime, "make_models", lambda: (SimpleNamespace(history=[]), SimpleNamespace(history=[])))
    monkeypatch.setitem(sys.modules, "modal", SimpleNamespace())
    monkeypatch.setenv("RADARENA_TEXT_MODEL", "fixture")
    monkeypatch.setenv("RADARENA_VISION_MODEL", "fixture")
    monkeypatch.setattr(sys, "argv", argv + ["--resume", "--execute"])
    main()
    assert predictions.read_bytes() == original
    assert json.loads((output / "openrouter_audit/budget.json").read_text())["started_calls"] == 0
    assert not (output / "modal_calls.jsonl").exists()


def test_interruption_is_preserved_and_resume_can_recover(monkeypatch, tmp_path):
    from radarena import agents, runtime
    main, output, argv, _ = prepare(monkeypatch, tmp_path)
    plan = json.loads((output / "plan.json").read_text())
    config = {"text": plan["general_model"], "vision": plan["general_vision_model"], "max_tokens": 2048}
    plan["models"] = config
    (output / "plan.json").write_text(json.dumps(plan))
    monkeypatch.setattr(runtime, "load_environment", lambda: None)
    monkeypatch.setattr(runtime, "model_config", lambda: config)
    monkeypatch.setattr(runtime, "make_models", lambda: (SimpleNamespace(history=[]), SimpleNamespace(history=[])))
    monkeypatch.setitem(sys.modules, "modal", SimpleNamespace())
    monkeypatch.setenv("RADARENA_TEXT_MODEL", "fixture")
    monkeypatch.setenv("RADARENA_VISION_MODEL", "fixture")
    monkeypatch.setattr(sys, "argv", argv + ["--resume", "--execute"])

    def interrupted(**kwargs):
        raise KeyboardInterrupt()

    monkeypatch.setattr(agents, "BlueVerifier", lambda *a, **k: interrupted)
    with pytest.raises(KeyboardInterrupt):
        main()
    first = json.loads((output / "predictions.jsonl").read_text().splitlines()[0])
    assert first["status"] == "interrupted"

    def completed(**kwargs):
        return SimpleNamespace(verdict=agents.Verdict(decision="uncertain", findings=[], limitations="Fixture"), observations=[])

    monkeypatch.setattr(agents, "BlueVerifier", lambda *a, **k: completed)
    main()
    summary = json.loads((output / "summary.json").read_text())
    assert summary["attempt_accounting"]["interrupted_episode_attempts"] == 1
    assert summary["attempt_accounting"]["accepted_episode_outcomes"] == 4
