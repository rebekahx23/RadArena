"""Offline tests for scripts/run_eval_v4.py and the analyzer's blank-arm extension (no model calls)."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import analyze_heldout_eval as ah  # noqa: E402
import run_eval_v4 as R4  # noqa: E402


def test_naive_instructions_drop_strict_and_blank_only():
    from radarena import r5 as R
    naive = R4.naive_instructions()
    assert R.STRICT_LINE not in naive and R.BLANK_LINE not in naive and "unambiguously" not in naive
    assert R.NEGATIVE_LINE in naive and "report_quote" in naive
    assert R4.instructions_for("strict", False) == R.R5_BLUE_INSTRUCTIONS
    assert R4.instructions_for("strict", True).endswith(R4.TOOLS_LINE)


def test_to_analyzer_verdict_puts_reason_in_evidence():
    v = {"decision": "error", "findings": [{"sentence_id": "s2", "error_type": "laterality", "finding": "left effusion",
                                            "report_quote": "left", "image_evidence": "The effusion is on the right."}],
         "unassessable": [], "limitations": ""}
    out = R4.to_analyzer_verdict(v)
    assert out["findings"][0]["evidence"] == "left effusion: The effusion is on the right."
    assert ah.reason_matches(ah.reason_text(out["findings"][0], ["FINDINGS: Small left pleural effusion."]),
                             {"finding": "effusion", "attribute": "side", "true_value": "right", "edited_value": "left"})


def test_budget_reserve_respects_arm_and_global_caps():
    b = R4.Budget(1.0, 0.7, {"a": 0.5, "b": 0.5}, {"a": 0.0, "b": 0.0})
    assert b.reserve("a", 0.2, 0.05) == 0.2
    assert b.reserve("b", 0.2, 0.05) == pytest.approx(0.1)        # global remaining 0.1
    assert b.reserve("a", 0.2, 0.05) is None and b.waiting_possible("a")
    b.settle("a", 0.2, 0.01)
    b.settle("b", 0.1, 0.01)
    assert b.global_spent == pytest.approx(0.72) and b.spent["a"] == pytest.approx(0.01)


def test_budget_near_cap_leaves_no_inflight_residue():
    # regression: reserve booked the unrounded remainder but returned round(amt, 6); settle left a residue and
    # waiting_possible() stayed true forever (eval v4 baselines stall at 720/816; R5 run stall at 271/272)
    b = R4.Budget(2.5, 2.4382417, {"a": 1.0}, {"a": 0.0})
    amt = b.reserve("a", 0.2, 0.06)
    assert amt is not None
    b.settle("a", amt, 0.0)
    assert b.inflight["a"] == 0.0 and not b.waiting_possible("a")


def test_analyzer_arms_and_resolve_checkpoint_arm(tmp_path):
    ck = {"kind": "r5_blue_checkpoint", "version": "r5-coevolution-v1", "lineage": "x", "role": "blue", "checkpoint": "c0",
          "rules": ["Check sides."], "library_rules": ["Check sides."], "gym_memory": None, "seed_exemplars": [],
          "blue_model": R4.GEMINI, "signature": "radarena.r5.R5ImageVerify", "exemplars_k": 4, "reasoning_profile": "trace"}
    from radarena import r5 as R
    from radarena.blue_gym import rules_sha
    ck.update(rules_sha256=rules_sha(ck["rules"]), instructions_sha256=R.sha(R.R5_BLUE_INSTRUCTIONS))
    p = tmp_path / "c0.json"
    p.write_text(json.dumps(ck))
    arm = R4.resolve_arm({"name": "r5x", "kind": "image_blue", "checkpoint": str(p), "cap_usd": 1.0,
                          "repeats": {"blank": 0}}, eval_ids=[])
    assert arm["detail"] == "original" and arm["prompt"] == "strict" and arm["strategies"] == ["Check sides."]
    names = [a["name"] for a in R4.analyzer_arms([arm])]
    assert names == ["r5x", "r5x@decoy"]
    bad = dict(ck, instructions_sha256="0" * 64)
    p.write_text(json.dumps(bad))
    with pytest.raises(ValueError):
        R4.resolve_arm({"name": "r5x", "checkpoint": str(p), "cap_usd": 1.0}, eval_ids=[])


def _row(case, arm, rep, decision, flagged=(), cond="true"):
    f = [{"sentence_id": s, "error_type": "laterality", "evidence": "x"} for s in flagged]
    v = {"decision": decision, "findings": f, "limitations": ""}
    return {"case_id": case["case_id"], "study_id": case["study_id"], "repeat": rep, "arm": arm, "status": "ok",
            "private_label": case["private_label"], "family": case["family"], "family_split": case["family_split"],
            "verdict": v, "proposed_verdict": v, "image_condition": cond}


def test_analyzer_blank_arms_are_not_paired_and_report_confident_rate(tmp_path):
    import build_eval_v4 as B
    cases = B.toy_cases()
    arms = [{"name": "x", "kind": "image_blue"}, {"name": "x@decoy", "kind": "image_blue", "image_condition": "decoy", "base_arm": "x"},
            {"name": "x@blank", "kind": "image_blue", "image_condition": "blank", "base_arm": "x"},
            {"name": "y", "kind": "image_blue"}, {"name": "y@blank", "kind": "image_blue"}]
    preds = []
    for c in cases:
        hit = c["private_label"]["changed_sentence_ids"][:1]
        preds += [_row(c, "x", 1, "error" if hit else "no_error_detected", hit), _row(c, "x@decoy", 1, "no_error_detected"),
                  _row(c, "x@blank", 1, "uncertain"), _row(c, "y", 1, "no_error_detected"), _row(c, "y@blank", 1, "error", ["s1"])]
    B.write_run(tmp_path, {"arms": arms, "repeats": 1, "heldout_families": ["effusion_size"]}, cases, preds)
    v4 = ah.analyze(tmp_path, resamples=50, cheat_draws=10)["eval_v4"]
    assert v4["blank_pairs"] == {"x": "x@blank", "y": "y@blank"}
    assert set(v4["paired"]) == {"y_minus_x"}
    assert v4["arms"]["x@blank"]["accepted"]["image_condition"] == "blank"
    assert v4["blank"]["x"]["accepted"]["confident"]["rate"] == 0.0
    assert v4["blank"]["y"]["accepted"]["confident"]["rate"] == 1.0
    assert v4["image_dependence"]["x"]["accepted"]["exact_sentence"]["estimate"] == 1.0
    assert "Blank images" in "\n".join(ah.render_v4(v4))


def test_copy_text_rows(tmp_path):
    case = {"case_id": "c1", "study_id": "1", "family": "control", "family_split": "control",
            "private_label": {"has_error": False, "changed_sentence_ids": []}}
    cfg = {"blue_arms": {"t": {"kind": "text_only", "repeats": {"true": 2, "decoy": 1, "blank": 1}}}}
    row = dict(_row(case, "t", 1, "no_error_detected"), base_arm="t")
    (tmp_path / "predictions.jsonl").write_text(json.dumps(row) + "\n")
    assert R4.copy_text_rows(tmp_path, cfg, [case]) == 2
    assert R4.copy_text_rows(tmp_path, cfg, [case]) == 0
    arms = sorted(json.loads(x)["arm"] for x in (tmp_path / "predictions.jsonl").read_text().splitlines())
    assert arms == ["t", "t@blank", "t@decoy"]


def test_tool_text_handles_failed_segmentation():
    import eval_v4_tools as T
    assert "segmentation failed" in T.tool_text({"measure_ctr": {"seg_ok": False}, "side_effusion_prob": {"seg_ok": False}})
    t = T.tool_text({"measure_ctr": {"seg_ok": True, "ctr": 0.55, "ctr_sym": 0.52},
                     "side_effusion_prob": {"seg_ok": True, "right": 0.7, "left": 0.1, "lung_height_L_over_R": 1.1}})
    assert "CTR = 0.55" in t and "RIGHT hemithorax P(effusion) = 0.70" in t and "25/30" in t


R5_RUN = ROOT / "runs/r5-coevolution-2026-12-06/full_v3"


@pytest.mark.skipif(not (R5_RUN / "arena_gym/checkpoints/arena_gym/r5_blue/c_last.json").exists(), reason="R5 checkpoints absent")
@pytest.mark.parametrize("lineage", ["arena_only", "arena_gym", "gym_only"])
def test_r5_lineage_arm_offline(lineage, tmp_path, monkeypatch):
    """r5_<lineage> arm: loads c_last, uses gemini_original_k4's image path (native PNG detail=original, strict prompt,
    k=4 exemplars) plus the checkpoint rules / gym exemplars; one image unit with a fake LM (no network)."""
    import types
    import dspy
    import radarena.runtime as rt
    from radarena.r5_runner import OriginalDetailImage
    args = R4.main.__globals__["argparse"].Namespace(config=None, checkpoint=None, r5_lineages=lineage, r5_run=str(R5_RUN),
                                                     r5_checkpoint="c_last", arm_cap=1.0, arms=None, repeats=None,
                                                     arm_cap_override=None)
    cases, rows, cfg = R4.load_cases()
    arm = R4.resolve_arm(R4.load_arm_specs(args)[0], cfg["split"]["all_study_ids"])
    ck = json.loads((R5_RUN / lineage / f"checkpoints/{lineage}/r5_blue/c_last.json").read_text())
    assert arm["name"] == f"r5_{lineage}" and arm["detail"] == "original" and arm["prompt"] == "strict"
    assert arm["exemplars_k"] == 4 and arm["strategies"] == ck["rules"]
    assert [a["name"] for a in R4.analyzer_arms([arm])] == [f"r5_{lineage}", f"r5_{lineage}@decoy", f"r5_{lineage}@blank"]
    seen = {}

    class FakePredict:
        def __init__(self, sig):
            seen["sig"] = sig

        def set_lm(self, lm):
            pass

        def __call__(self, **kw):
            seen["kw"] = kw
            sid = kw["candidate"][0].id
            return types.SimpleNamespace(verdict={"decision": "error", "unassessable": [], "limitations": "", "findings": [
                {"sentence_id": sid, "error_type": "presence_absence", "finding": "heart size",
                 "report_quote": kw["candidate"][0].text.split(":")[-1].strip().split()[0],
                 "image_evidence": "The heart is normal in size."}]})
    monkeypatch.setattr(dspy, "Predict", FakePredict)
    monkeypatch.setattr(rt, "make_judge_model", lambda *a, **k: types.SimpleNamespace(kwargs={}))
    ctx = R4.Context(tmp_path, rows)
    case = next(c for c in cases if c["family"] == "cardiomegaly")
    for cond in ("true", "decoy", "blank"):
        res = R4.image_unit(ctx, arm, case, cond, 1, tmp_path / cond, 0.2)
        assert res["status"] == "ok", res
        kw = seen["kw"]
        assert all(isinstance(i, OriginalDetailImage) for i in kw["images"]) and len(kw["images"]) == 2
        assert 1 <= len(kw["exemplar_images"]) <= 4 and kw["strategies"] == ck["rules"]
        assert res["verdict"]["findings"][0]["evidence"].startswith("heart size")
    assert res["views"][0].endswith("blank_gray_2048.png")
