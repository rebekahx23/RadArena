"""Per-arm assessor_model override in run_heldout_eval (S5 secondary assessor-model arm)."""
import json
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_heldout_eval import FakeBackend, heldout, setup  # noqa: E402,F401
import eval_common  # noqa: E402

ERGO = {"name": "frozen_blue_ergo", "kind": "frozen_evidence", "memory": None, "assessor_model": "amazon/ergo-1.0"}


def with_ergo(setup):
    config = json.loads(setup["config"].read_text())
    config["arms"].append(dict(ERGO))
    setup["config"].write_text(json.dumps(config))


def test_override_arm_reuses_evidence_with_override_model_and_leaves_base_rows_identical(setup):
    base_out = setup["tmp"] / "base"
    seen = []

    def factory(run):
        seen.append(run["models"])
        return FakeBackend()

    heldout.main(["--config", str(setup["config"]), "--output", str(base_out), "--execute", "--arms", "direct_image,frozen_blue"],
                 backend_factory=factory)
    base_rows = (base_out / "predictions.jsonl").read_text()
    assert seen[-1]["assessor"] == "google/gemini-3-flash-preview"
    assert all("assessor_model" not in r for r in eval_common.read_rows(base_out / "predictions.jsonl"))

    with_ergo(setup)
    new = setup["tmp"] / "ergo"
    fake = FakeBackend()

    def factory2(run):
        seen.append(run["models"])
        return fake

    heldout.main(["--config", str(setup["config"]), "--output", str(new), "--execute", "--resume-from", str(base_out),
                  "--arms", "frozen_blue_ergo"], backend_factory=factory2)
    assert seen[-1]["assessor"] == seen[-1]["direct_image"] == "amazon/ergo-1.0"
    assert seen[-1]["inspector"] == "qwen/qwen3-vl-30b-a3b-instruct"
    assert not any(c[0] == "inspect" for c in fake.calls)  # frozen evidence only
    rows = eval_common.read_rows(new / "predictions.jsonl")
    ergo = [r for r in rows if r["arm"] == "frozen_blue_ergo"]
    assert len(ergo) == 12 and all(r["assessor_model"] == "amazon/ergo-1.0" for r in ergo)
    # Prior rows carried unchanged; same evidence used as frozen_blue.
    assert (new / "predictions.jsonl").read_text().startswith(base_rows)
    fb = {(r["case_id"], r["repeat"]): r.get("evidence_sha256") for r in rows if r["arm"] == "frozen_blue"}
    assert all(fb[(r["case_id"], r["repeat"])] == r.get("evidence_sha256") for r in ergo)


def test_override_arm_cannot_mix_with_base_arms(setup):
    base_out = setup["tmp"] / "base2"
    heldout.main(["--config", str(setup["config"]), "--output", str(base_out), "--execute", "--arms", "frozen_blue"],
                 backend_factory=lambda r: FakeBackend())
    with_ergo(setup)
    new = setup["tmp"] / "mix"
    with pytest.raises(ValueError, match="execute alone"):
        heldout.main(["--config", str(setup["config"]), "--output", str(new), "--execute", "--resume-from", str(base_out),
                      "--arms", "frozen_blue,frozen_blue_ergo"], backend_factory=lambda r: FakeBackend())


def test_override_only_for_frozen_evidence_arms(setup):
    config = json.loads(setup["config"].read_text())
    config["arms"][0]["assessor_model"] = "amazon/ergo-1.0"  # direct_image
    with pytest.raises(ValueError, match="frozen_evidence"):
        heldout.validate_config(config)


class _LM:
    def __init__(self, model, max_tokens):
        self.model, self.kwargs = "openrouter/" + model, {"max_tokens": max_tokens}


def test_completion_bound_is_per_model_and_reserve_uses_it():
    # amazon/ergo-1.0 alone may request up to 8192 tokens (protocol amendment); others stay at 2048.
    r = eval_common.prompt_reserve(_LM("amazon/ergo-1.0", 8192), "hi", None, {})
    assert r >= 8192 * 3.0 / 1e6
    with pytest.raises(ValueError):
        eval_common.prompt_reserve(_LM("amazon/ergo-1.0", 8193), "hi", None, {})
    with pytest.raises(ValueError):
        eval_common.prompt_reserve(_LM("google/gemini-3-flash-preview", 2049), "hi", None, {})
    eval_common.prompt_reserve(_LM("google/gemini-3-flash-preview", 2048), "hi", None, {})


def test_resume_can_execute_first_repeat_only(setup):
    base_out = setup["tmp"] / "base3"
    heldout.main(["--config", str(setup["config"]), "--output", str(base_out), "--execute", "--arms", "frozen_blue"],
                 backend_factory=lambda r: FakeBackend())
    with_ergo(setup)
    new = setup["tmp"] / "ergo-r1"
    heldout.main(["--config", str(setup["config"]), "--output", str(new), "--execute", "--resume-from", str(base_out),
                  "--arms", "frozen_blue_ergo", "--repeats", "1"], backend_factory=lambda r: FakeBackend())
    ergo = [r for r in eval_common.read_rows(new / "predictions.jsonl") if r["arm"] == "frozen_blue_ergo"]
    assert len(ergo) == 6 and {r["repeat"] for r in ergo} == {1}
    prov = json.loads((new / "resume_provenance.json").read_text())
    assert prov["repeats_executed"] == 1 and prov["source_repeats"] == 2
