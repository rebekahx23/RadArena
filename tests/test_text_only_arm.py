"""R1 text_only arm kind in run_heldout_eval: no image evidence, same assessor + gate, additive/default-off."""
import json
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_heldout_eval import FakeBackend, analyze, heldout, setup  # noqa: E402,F401
import eval_common  # noqa: E402

TEXT_ONLY = {"name": "text_only_blue", "kind": "text_only", "memory": None}


class TextFake(FakeBackend):
    """Proposes a quoted flag on every 'No pleural effusion' claim regardless of evidence."""

    def propose(self, candidate, observations, strategies, study_id):
        self.calls.append(("propose", json.dumps(candidate), json.dumps(observations), list(strategies)))
        tid = observations[0]["tool_call_id"]
        for s in candidate:
            if "No pleural effusion" in s["text"]:
                return {"decision": "error", "limitations": "", "findings": [{"sentence_id": s["id"],
                        "error_type": "presence_absence", "tool_call_ids": [tid], "evidence": "contradicts impression",
                        "evidence_quotes": [{"tool_call_id": tid, "quote": "No image evidence is available"}],
                        "evidence_status": "explicit_contradiction"}]}
        return {"decision": "no_error_detected", "findings": [], "limitations": ""}


def text_only_config(setup, extra_arms=()):
    config = json.loads(setup["config"].read_text())
    config["arms"] = [dict(TEXT_ONLY), *extra_arms]
    setup["config"].write_text(json.dumps(config))


def test_default_arm_kinds_unchanged_and_text_only_opt_in(setup):
    config = json.loads(setup["config"].read_text())
    assert all(a["kind"] != "text_only" for a in config["arms"])
    bad = dict(config, arms=[dict(TEXT_ONLY, memory="x.json")])
    with pytest.raises(ValueError):
        heldout.validate_config(bad)
    with pytest.raises(ValueError):
        heldout.validate_config(dict(config, arms=[dict(TEXT_ONLY, strategies="not a list")]))
    heldout.validate_config(dict(config, arms=[dict(TEXT_ONLY, strategies=["Check the report against itself."])]))
    with pytest.raises(ValueError):
        heldout.validate_config(dict(config, arms=[dict(TEXT_ONLY, assessor_model="m")]))


def test_text_only_run_makes_no_image_calls_and_uses_stub(setup, capsys):
    text_only_config(setup)
    heldout.main(["--config", str(setup["config"]), "--output", str(setup["tmp"] / "dry"), "--dry-run"])
    plan = json.loads(capsys.readouterr().out)["plan"]
    assert plan["collect_calls"] == 0 and plan["assess_calls"] == 6 * 2
    out = setup["tmp"] / "text"
    fake = TextFake()
    heldout.main(["--config", str(setup["config"]), "--output", str(out), "--execute"], backend_factory=lambda r: fake)
    assert not any(c[0] in ("inspect", "direct") for c in fake.calls)
    assert not (out / "evidence.jsonl").exists() or not eval_common.read_rows(out / "evidence.jsonl")
    proposes = [c for c in fake.calls if c[0] == "propose"]
    assert len(proposes) == 12
    assert all(json.loads(c[2]) == heldout.TEXT_ONLY_STUB and c[3] == [] for c in proposes)
    assert all(p not in json.dumps(fake.calls) for p in setup["paths"])  # no image paths reach the model
    rows = eval_common.read_rows(out / "predictions.jsonl")
    assert len(rows) == 12 and all(r["arm_kind"] == "text_only" and r["status"] == "ok" for r in rows)
    assert len({r["evidence_sha256"] for r in rows}) == 1
    pa = [r for r in rows if r["case_id"] == "a-pa"]
    # The claim-specific gate checks provenance + uncertainty only: a non-hedged quote of the
    # content-free stub passes it (documented R1 caveat), so accepted == proposed here.
    assert all(r["proposed_verdict"]["decision"] == "error" and r["verdict"]["decision"] == "error" for r in pa)
    assert all(q["quote"] == "No image evidence is available"
               for r in pa for f in r["proposed_verdict"]["findings"] for q in f["evidence_quotes"])
    roles = {json.loads(line).get("role") for p in (out / "openrouter_audit").rglob("*.jsonl") for line in p.read_text().splitlines() if line.strip()}
    assert "assess:frozen_evidence" not in roles
    res = analyze.analyze(out, resamples=50, cheat_draws=20)
    fam = res["arms"]["text_only_blue"]["family:presence_absence"]
    assert fam["proposed"]["detection"]["rate"] == 1.0 == fam["accepted"]["detection"]["rate"]


def test_text_only_mixes_with_image_arms_without_changing_them(setup):
    config = json.loads(setup["config"].read_text())
    base = [a for a in config["arms"] if a["name"] in ("direct_image", "frozen_blue")]
    text_only_config(setup, base)
    out = setup["tmp"] / "mixed"
    fake = FakeBackend()
    heldout.main(["--config", str(setup["config"]), "--output", str(out), "--execute"], backend_factory=lambda r: fake)
    rows = eval_common.read_rows(out / "predictions.jsonl")
    assert len(rows) == 6 * 2 * 3
    fb = [r for r in rows if r["arm"] == "frozen_blue" and r["status"] == "ok"]
    to = [r for r in rows if r["arm"] == "text_only_blue"]
    assert fb and {r["evidence_sha256"] for r in fb}.isdisjoint({r["evidence_sha256"] for r in to})
    assert sum(c[0] == "inspect" for c in fake.calls) == 6 * 2 * 2  # collection only for the frozen arm


def test_text_only_inline_strategies_reach_assessor_and_are_frozen(setup):
    rule = "Check the report against itself."
    text_only_config(setup, [{"name": "text_only_consistency", "kind": "text_only", "strategies": [rule]}])
    out = setup["tmp"] / "inline"
    fake = TextFake()
    heldout.main(["--config", str(setup["config"]), "--output", str(out), "--execute", "--arms", "text_only_consistency"],
                 backend_factory=lambda r: fake)
    proposes = [c for c in fake.calls if c[0] == "propose"]
    assert len(proposes) == 12 and all(c[3] == [rule] for c in proposes)
    frozen = {a["name"]: a for a in json.loads((out / "config.json").read_text())["arms"]}
    assert frozen["text_only_consistency"]["strategies"] == [rule] and frozen["text_only_blue"]["strategies"] == []
    rows = eval_common.read_rows(out / "predictions.jsonl")
    assert {r["arm"] for r in rows} == {"text_only_consistency"}
    assert rows[0]["strategies_sha256"] == eval_common.digest([rule])
