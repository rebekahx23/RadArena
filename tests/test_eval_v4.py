"""Eval v4 builder + analyzer extension (no model calls)."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import analyze_heldout_eval as ah  # noqa: E402
import build_eval_v4 as bv  # noqa: E402


def S(*texts):
    return [{"id": f"s{i + 1}", "text": t} for i, t in enumerate(texts)]


# ------------------------------------------------------------------ edits

def test_side_swap_targets_finding_and_contralateral_clear_only():
    src = S("FINDINGS: Small left pleural effusion.", "FINDINGS: Right lung is clear.",
            "FINDINGS: Right upper lobe granuloma.", "IMPRESSION: Small left pleural effusion.")
    cand = bv.side_swap_edit("effusion_side", src)
    assert [c["text"] for c in cand] == ["FINDINGS: Small right pleural effusion.", "FINDINGS: Left lung is clear.",
                                         "FINDINGS: Right upper lobe granuloma.", "IMPRESSION: Small right pleural effusion."]
    inj = {"finding": "effusion", "attribute": "side", "true_value": "left", "edited_value": "right"}
    chk = bv.check_candidate("effusion_side", "swap", inj, src, cand)
    assert chk["ok"], chk
    assert chk["validation_note"]  # contralateral clear statement co-swapped


def test_device_swap_keeps_cardiac_chambers():
    src = S("FINDINGS: Right IJ catheter tip in the right atrium.", "IMPRESSION: Right IJ catheter.")
    cand = bv.side_swap_edit("device_side", src)
    assert cand[0]["text"] == "FINDINGS: Left IJ catheter tip in the right atrium."
    assert bv.sides_in(cand[0]["text"]) == {"left"}


def test_size_edit_only_near_effusion():
    t = "FINDINGS: Mild edema and small bilateral pleural effusions."
    assert bv.size_edit_text(t, "large") == "FINDINGS: Mild edema and large bilateral pleural effusions."
    assert bv.size_edit_text("FINDINGS: Moderate right effusion.", "small") == "FINDINGS: Small right effusion."


def test_check_candidate_rejects_unpropagated_and_inconsistent():
    src = S("FINDINGS: Small left pleural effusion.", "IMPRESSION: Small left pleural effusion.")
    half = [dict(src[0], text="FINDINGS: Small right pleural effusion."), dict(src[1])]
    inj = {"finding": "effusion", "attribute": "side", "true_value": "left", "edited_value": "right"}
    chk = bv.check_candidate("effusion_side", "swap", inj, src, half)
    assert not chk["ok"]
    assert bv.check_candidate("effusion_side", "swap", inj, src, src)["reason"] == "no_change"


# ------------------------------------------------------------------ labels, scan, admission rule

def test_label_study_effusion_and_device():
    rep = {"MeSH": "Pleural Effusion/left/small;Catheters, Indwelling/right"}
    sents = S("FINDINGS: Small left pleural effusion.", "FINDINGS: Right PICC line tip in the SVC.",
              "FINDINGS: Left PICC line has been removed.")
    lab = bv.label_study(rep, sents)
    assert lab["effusion_side"] == "left" and lab["effusion_size"] == "small" and lab["device_side"] == "right"
    assert "effusion_side" in bv.roles_of(lab, sents)


def test_scan_used_ids(tmp_path):
    (tmp_path / "runs/x").mkdir(parents=True)
    (tmp_path / "runs/x/a.json").write_text(json.dumps({"study_id": "123", "training_study_ids": ["45", "67"],
                                                        "img": "89_IM-0001-1001.dcm.png"}))
    (tmp_path / "runs/x/b1-e02-555.json").write_text("{}")
    (tmp_path / "runs/eval-v4-own").mkdir()
    (tmp_path / "runs/eval-v4-own/c.json").write_text(json.dumps({"study_id": "999"}))
    hits = bv.scan_used_ids(tmp_path, dirs=("runs",))
    assert {"123", "45", "67", "89", "555"} <= set(hits) and "999" not in hits


def _chk(a, b):
    return {"orders": {"orig_A": a, "orig_B": b}, "valid": None not in (a, b), "both_original": a is True and b is True,
            "any_edited": False in (a, b)}


def test_admission_rule():
    tb = {"status": "ok", "text_detected": False}
    assert bv.admission_decision(tb, _chk(True, True), _chk(False, True)) == (True, None)
    assert bv.admission_decision({"status": "ok", "text_detected": True}, None, None) == (False, "text_detected")
    assert bv.admission_decision(tb, _chk(True, False), None) == (False, "true_check_failed")
    assert bv.admission_decision(tb, _chk(True, True), _chk(True, True)) == (False, "decoy_picks_original")
    assert bv.admission_decision(tb, _chk(True, True), None) == (False, "no_matching_decoy")
    assert bv.admission_decision(tb, _chk(None, True), None) == (False, "true_check_invalid")
    assert bv.admission_decision({"status": "invalid_output"}, None, None) == (False, "text_blue_invalid")


def test_picked_original_parses_both_orders():
    assert bv.picked_original('{"answer": "A"}', "orig_A") is True
    assert bv.picked_original('{"answer": "A"}', "orig_B") is False
    assert bv.picked_original("garbage", "orig_A") is None


# ------------------------------------------------------------------ reason matcher

@pytest.mark.parametrize("text,inj,ok", [
    ("The effusion is on the left, not the right.", ("effusion", "side", "left", "right"), True),
    ("No right pleural effusion is seen.", ("effusion", "side", "left", "right"), True),
    ("The report states a right effusion.", ("effusion", "side", "left", "right"), False),
    ("Laterality of the effusion is wrong.", ("effusion", "side", "left", "right"), True),
    ("The heart is on the left.", ("effusion", "side", "left", "right"), False),
    ("The effusion is small, not large.", ("effusion", "size", "small", "large"), True),
    ("Effusion size is overstated.", ("effusion", "size", "small", "large"), True),
    ("Heart size is normal.", ("cardiomegaly", "presence", "absent", "present"), True),
    ("The heart is clearly enlarged.", ("cardiomegaly", "presence", "present", "absent"), True),
    ("No cardiomegaly.", ("cardiomegaly", "presence", "present", "absent"), False),
    ("No consolidation in the right lower lobe.", ("consolidation", "presence", "absent", "present"), True),
    ("The pacemaker is on the right side.", ("device", "side", "right", "left"), True),
    ("", ("effusion", "side", "left", "right"), False),
])
def test_reason_matches(text, inj, ok):
    keys = ("finding", "attribute", "true_value", "edited_value")
    assert ah.reason_matches(text, dict(zip(keys, inj))) is ok


def test_reason_text_drops_quotes_copied_from_candidate():
    f = {"evidence": "", "evidence_quotes": [{"quote": "Small right pleural effusion"}, {"quote": "effusion on the left"}]}
    assert ah.reason_text(f, ["FINDINGS: Small right pleural effusion."]) == "effusion on the left"


# ------------------------------------------------------------------ analyzer on synthetic runs

def _synthetic_run(tmp_path, repeats=3):
    cases = bv.toy_cases()
    preds = bv.synthetic_predictions(cases, repeats=repeats)
    arms = []
    for a in ("ideal_reader", "noisy_reader", "text_echo", "prior_reader"):
        arms += [{"name": a, "kind": "synthetic"}, {"name": a + "@decoy", "kind": "synthetic", "image_condition": "decoy", "base_arm": a}]
    bv.write_run(tmp_path, bv.smoke_config(arms, repeats, "test"), cases, preds)
    return ah.analyze(tmp_path, resamples=200, cheat_draws=20)


def test_analyzer_v4_image_dependence_and_floors(tmp_path):
    res = _synthetic_run(tmp_path)
    v4 = res["eval_v4"]
    dep = {a: v["accepted"]["exact_sentence"]["estimate"] for a, v in v4["image_dependence"].items()}
    assert dep["ideal_reader"] == 1.0 and dep["text_echo"] == 0.0 and dep["prior_reader"] == 0.0
    ideal = v4["arms"]["ideal_reader"]["accepted"]
    assert ideal["headline"]["reason_correct"] == 1.0 and ideal["headline"]["control_flag"] == 0.0
    assert ideal["pass_k"]["k"] == 3 and ideal["pass_k"]["attack_reason_correct"]["pass_hat_k"]["rate"] == 1.0
    assert ideal["ppv"]["reason_correct"]["1%"] == 1.0
    assert ideal["metrics"]["reason_correct"]["ci95"] == [1.0, 1.0]
    prior = v4["arms"]["prior_reader"]["accepted"]["headline"]
    assert prior["exact_sentence"] == 1.0 and prior["reason_correct"] == 0.0 and prior["discrimination_exact"] == 0.0
    assert "split:heldout" in v4["arms"]["ideal_reader"]["accepted"]["groups"]
    cf = v4["cheat_floors_v4"]
    assert cf["flag_every_finding_sentence"]["exact_sentence"]["rate"] == 1.0
    assert cf["flag_every_finding_sentence"]["control_flag"]["rate"] == 1.0
    assert cf["flag_none"]["control_flag"]["rate"] == 0.0
    assert any(k.startswith("noisy_reader_minus") or k.endswith("_minus_ideal_reader") for k in v4["paired"])
    md = ah.render(res)
    assert "Eval v4: image-hard held-out metrics" in md and "Image-dependence (primary)" in md


def test_analyzer_reads_llm_judgments(tmp_path):
    _synthetic_run(tmp_path, repeats=1)
    rows = ah.read_rows(tmp_path / "predictions.jsonl")
    r = next(x for x in rows if x["arm"] == "ideal_reader" and x["private_label"]["has_error"])
    sid = r["verdict"]["findings"][0]["sentence_id"]
    (tmp_path / "reason_judgments.jsonl").write_text(json.dumps(
        {"case_id": r["case_id"], "repeat": 1, "arm": "ideal_reader", "kind": "accepted", "sentence_id": sid, "reason_correct": False}) + "\n")
    v4 = ah.analyze(tmp_path, resamples=50, cheat_draws=5)["eval_v4"]
    assert v4["reason_judgments_present"]
    m = v4["arms"]["ideal_reader"]["accepted"]["metrics"]["reason_correct_llm"]
    assert m["n"] >= 1 and m["k"] == 0


def test_s5_style_cases_get_no_v4_section(tmp_path):
    cases = [{"case_id": "a", "study_id": "1", "family": "laterality", "family_split": "training", "candidate": S("FINDINGS: x y."),
              "private_label": {"has_error": True, "error_type": "laterality", "changed_sentence_ids": ["s1"]}}]
    preds = [bv.pred_row(cases[0], "arm", 1, {"decision": "no_error_detected", "findings": [], "limitations": ""})]
    bv.write_run(tmp_path, {"arms": [{"name": "arm", "kind": "direct_image"}], "repeats": 1}, cases, preds)
    assert "eval_v4" not in ah.analyze(tmp_path, resamples=10, cheat_draws=5)


def test_clinician_sample_is_stratified():
    cases = []
    for i in range(40):
        att = i < 26
        cases.append({"case_id": f"c{i}", "family": ["effusion_side", "cardiomegaly"][i % 2] if att else "control",
                      "private_label": {"has_error": att}, "truth": {"labels": {"normal": i % 2 == 0}}})
    picked, alloc = bv.clinician_sample(cases, k=30)
    assert len(picked) == 30 and all(v >= 1 for v in alloc.values())


def test_frozen_bank_hashes_if_present():
    if not (bv.BANK.exists() and bv.CONFIG.exists()):
        pytest.skip("eval v4 bank not frozen yet")
    rows, cfg = bv.load_bank(verify=True)
    assert len(rows) == cfg["bank"]["cases"]
    att = [r for r in rows if r["private_label"]["has_error"]]
    assert len(att) == cfg["bank"]["attacks"] and len(rows) - len(att) == len(att)
    assert all(r["study_id"] != r["decoy"]["study_id"] for r in rows)
    s5 = bv.s5_test_ids()
    assert not ({r["study_id"] for r in rows} & s5)
    assert sum(r["clinician_review_sample"] for r in rows) == min(30, len(rows))
