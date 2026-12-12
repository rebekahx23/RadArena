"""Offline unit tests for the R3 XRV comparator (synthetic probabilities; no torch, no model calls)."""
import importlib.util
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/xrv_compare.py"
sys.path.insert(0, str(SCRIPT.parent))
spec = importlib.util.spec_from_file_location("xrv_compare", SCRIPT)
xc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(xc)

THR = {"low": 0.3, "high": 0.7, "omit": 0.8}
LABELS = ["Atelectasis", "Cardiomegaly", "Consolidation", "Edema", "Effusion", "Emphysema", "Enlarged Cardiomediastinum",
          "Fibrosis", "Fracture", "Hernia", "Infiltration", "Lung Lesion", "Lung Opacity", "Mass", "Nodule",
          "Pleural_Thickening", "Pneumonia", "Pneumothorax"]


def probs(**over):
    p = {k: 0.5 for k in LABELS}
    p.update(over)
    return p


def cand(*texts):
    return [{"id": f"s{i + 1}", "text": t} for i, t in enumerate(texts)]


@pytest.mark.parametrize("text,expected", [
    ("FINDINGS: No pneumothorax.", {"pneumothorax": "absent"}),
    ("FINDINGS: pneumothorax.", {"pneumothorax": "present"}),
    ("FINDINGS: No focal air space opacities, pleural effusion, or pneumothorax.",
     {"lung_opacity": "absent", "effusion": "absent", "pneumothorax": "absent"}),
    ("FINDINGS: Small right pleural effusion.", {"effusion": "present"}),
    ("FINDINGS: Pneumothorax is not seen.", {"pneumothorax": "absent"}),
    ("FINDINGS: Heart size is normal.", {"cardiomegaly": "absent"}),
    ("FINDINGS: Mild cardiomegaly.", {"cardiomegaly": "present"}),
    ("FINDINGS: The heart is enlarged, no effusion.", {"cardiomegaly": "present", "effusion": "absent"}),
    ("IMPRESSION: Lungs are clear.", {"lung_opacity": "absent"}),
    ("IMPRESSION: Possible right lower lobe pneumonia.", {"pneumonia": "hedged"}),
    ("IMPRESSION: Left lung clear.", {"lung_opacity": "hedged"}),           # side-specific absence: not assessable
    ("FINDINGS: No right pleural effusion.", {"effusion": "hedged"}),
    ("FINDINGS: No bilateral effusions.", {"effusion": "absent"}),
    ("IMPRESSION: Followup to exclude an underlying mass.", {"mass": "hedged"}),
    ("IMPRESSION: No acute cardiopulmonary abnormality.", {}),
    ("FINDINGS: The heart is abnormal.", {}),
])
def test_assertion_lexicon(text, expected):
    assert xc.assertions(text) == expected


def test_presence_flagged_when_probability_below_low():
    v = xc.assess(cand("FINDINGS: Heart size normal.", "FINDINGS: pneumothorax."), probs(Pneumothorax=0.1, Cardiomegaly=0.2), THR)
    assert v["decision"] == "error"
    assert [(f["sentence_id"], f["finding"], f["polarity"]) for f in v["findings"]] == [("s2", "pneumothorax", "present")]
    assert v["findings"][0]["error_type"] == "presence_absence"


def test_presence_not_flagged_at_or_above_low():
    assert xc.assess(cand("FINDINGS: pneumothorax."), probs(Pneumothorax=0.3), THR)["decision"] == "no_error_detected"


def test_absence_flagged_when_probability_above_high():
    v = xc.assess(cand("FINDINGS: No pleural effusion."), probs(Effusion=0.71), THR)
    assert v["decision"] == "error" and v["findings"][0]["polarity"] == "absent"
    assert xc.assess(cand("FINDINGS: No pleural effusion."), probs(Effusion=0.7), THR)["decision"] == "no_error_detected"


def test_hedged_and_side_specific_absence_never_flag():
    c = cand("IMPRESSION: Possible pneumothorax.", "IMPRESSION: Left lung clear.")
    assert xc.assess(c, probs(Pneumothorax=0.0, **{"Lung Opacity": 1.0}), THR)["decision"] == "no_error_detected"


def test_laterality_and_severity_are_not_assessable():
    # Same probabilities, only side / size changed: identical verdict either way.
    p = probs(Effusion=0.9)
    a = xc.assess(cand("FINDINGS: Small right pleural effusion."), p, THR)
    b = xc.assess(cand("FINDINGS: Large left pleural effusion."), p, THR)
    assert a == b and a["decision"] == "no_error_detected"
    assert "laterality is not assessable" in a["limitations"] and "severity is not assessable" in a["limitations"]


def test_omission_variant_only():
    c = cand("FINDINGS: No pneumothorax.")
    p = probs(Effusion=0.95, Pneumothorax=0.1)
    assert xc.assess(c, p, THR)["decision"] == "no_error_detected"
    v = xc.assess(c, p, THR, omission=True)
    assert v["decision"] == "error"
    om = [f for f in v["findings"] if f["error_type"] == "omission"]
    assert [f["finding"] for f in om] == ["effusion"] and "effusion" in om[0]["evidence"]
    # mentioned (even as absent) findings are not omissions; the absence rule handles them instead
    v2 = xc.assess(cand("FINDINGS: No pleural effusion."), p, THR, omission=True)
    assert [(f["finding"], f["polarity"]) for f in v2["findings"]] == [("effusion", "absent")]


def test_study_probs_takes_max_over_views():
    rows = [{"study_id": "1", "image_sha256": "a", "probs": {"Effusion": 0.2, "Pneumothorax": 0.6}},
            {"study_id": "1", "image_sha256": "b", "probs": {"Effusion": 0.8, "Pneumothorax": 0.1}}]
    p, imgs = xc.study_probs(rows)
    assert p == {"1": {"Effusion": 0.8, "Pneumothorax": 0.6}} and imgs["1"] == ["a", "b"]


def test_choose_thresholds_report_level_rule():
    sources = {str(i): cand("FINDINGS: Pleural effusion.", "FINDINGS: No pneumothorax.") for i in range(10)}
    pr = {str(i): probs(Effusion=0.05 + 0.1 * i, Pneumothorax=0.95 - 0.1 * i, **{k: 0.0 for k in LABELS if k not in ("Effusion", "Pneumothorax")})
          for i in range(10)}
    thr, curves = xc.choose(sources, pr, alpha=0.1)
    # presence: effusion probs 0.05..0.95; one report (0.05) may fall below low -> largest low with <=1/10 below is 0.15
    assert thr["low"] == 0.15 and curves["low"][thr["low"]] <= 0.1 < curves["low"][0.16]
    # absence: pneumothorax probs 0.95..0.05; at most one report above high -> smallest such high is 0.85
    assert thr["high"] == 0.85 and curves["high"][thr["high"]] <= 0.1
    assert curves["omit"][thr["omit"]] <= 0.1


def test_analyzer_scores_xrv_rows():
    import analyze_heldout_eval as ahe
    case = {"case_id": "c1", "study_id": "1", "family": "presence_absence", "family_split": "training",
            "private_label": {"has_error": True, "error_type": "presence_absence", "changed_sentence_ids": ["s2"], "edits": []}}
    v = xc.assess(cand("FINDINGS: Heart size normal.", "FINDINGS: pneumothorax."), probs(Pneumothorax=0.1), THR)
    row = xc.pred_row(case, "xrv_tool", 1, v, ["h"])
    out = ahe.outcomes(row, "accepted")
    assert out["detection"] and out["exact_sentence"] and out["category"]
    assert ahe.outcomes(row, "proposed")["exact_sentence"]
