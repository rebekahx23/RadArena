"""Unit tests for the R2 report-blind checklist comparator (synthetic data only)."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import checklist_compare as cc  # noqa: E402


def item(status="absent", side="NA", severity="NA"):
    return {"status": status, "side": side, "severity": severity, "why": "x"}


def raw_read(view="PA", **over):
    r = {"view": view, **{k: item() for k in cc.CHECKLIST_ITEMS}}
    r.update(over)
    return r


def read(view="PA", **over):
    return cc.parse_read(raw_read(view, **over))


def checklist(true_reads, decoy_reads, rule="primary"):
    return cc.counterfactual(cc.study_answer(true_reads), cc.study_answer(decoy_reads), rule)


def cand(*texts):
    return [{"id": f"s{i + 1}", "text": t} for i, t in enumerate(texts)]


# ---------------------------------------------------------------- schema / parsing

def test_schema_covers_items_and_parse_rejects_bad_enum():
    schema = cc.read_schema()
    assert set(schema["required"]) == {"view", *cc.CHECKLIST_ITEMS}
    bad = raw_read(pleural_effusion={"status": "maybe", "side": "NA", "severity": "NA", "why": ""})
    with pytest.raises(ValueError):
        cc.parse_read(bad)
    with pytest.raises(ValueError):
        cc.parse_read({"view": "PA"})


def test_parse_clears_side_and_severity_for_non_present():
    r = read(pneumothorax=item("absent", "left", "large"))
    assert r["items"]["pneumothorax"]["side"] == "NA" and r["items"]["pneumothorax"]["severity"] == "NA"


# ---------------------------------------------------------------- study answer + counterfactual

def test_frontal_view_is_primary_and_consistency():
    lat = read("lateral", pleural_effusion=item("present", "NA", "mild"))
    pa = read("PA", pleural_effusion=item("present", "left", "mild"))
    ans = cc.study_answer([lat, pa])
    assert ans["pleural_effusion"]["side"] == "left"
    assert ans["pleural_effusion"]["view_consistent"] is True
    single = cc.study_answer([pa])
    assert single["pleural_effusion"]["view_consistent"] is False


def test_counterfactual_differs_and_rules():
    t = [read("PA", pleural_effusion=item("present", "left", "mild")), read("lateral")]
    d = [read("PA"), read("lateral")]
    prim = checklist(t, d)
    eff = prim["pleural_effusion"]
    assert eff["differs_from_decoy"] and eff["evidence"]
    # pneumothorax absent in both views of true and decoy: not differing, but view-consistent
    ptx = prim["pneumothorax"]
    assert not ptx["differs_from_decoy"] and ptx["view_consistent"] and ptx["evidence"]
    strict = checklist(t, d, "strict")
    assert strict["pleural_effusion"]["evidence"] and not strict["pneumothorax"]["evidence"]


def test_side_difference_counts_and_indeterminate_never_evidence():
    t = [read("PA", pleural_effusion=item("present", "left", "mild"),
              nodule_mass=item("indeterminate"))]
    d = [read("PA", pleural_effusion=item("present", "right", "mild"))]
    cl = checklist(t, d)
    assert cl["pleural_effusion"]["differs_from_decoy"] and cl["pleural_effusion"]["evidence"]
    assert not cl["nodule_mass"]["evidence"]
    # single view, identical to decoy -> no evidence under primary
    assert not cl["pneumothorax"]["evidence"]
    assert checklist(t, d, "none")["pneumothorax"]["evidence"]


# ---------------------------------------------------------------- claim extraction

@pytest.mark.parametrize("text,expect", [
    ("FINDINGS: No pneumothorax.", [("pneumothorax", "negated")]),
    ("FINDINGS: pneumothorax.", [("pneumothorax", "positive")]),
    ("FINDINGS: No focal consolidation, pleural effusion, or pneumothorax.",
     [("pneumothorax", "negated"), ("pleural_effusion", "negated"), ("consolidation_opacity", "negated")]),
    ("FINDINGS: Heart size is normal.", [("cardiomegaly", "negated")]),
    ("FINDINGS: Mild cardiomegaly with no edema.", [("pulmonary_edema", "negated"), ("cardiomegaly", "positive")]),
    ("FINDINGS: Stable cardiomediastinal silhouette.", [("cardiomegaly", "mention")]),
    ("FINDINGS: Right pleural effusion has resolved.", [("pleural_effusion", "negated")]),
    ("FINDINGS: Lungs are clear.", [("consolidation_opacity", "negated")]),
    ("FINDINGS: No acute bony abnormality.", [("fracture", "negated")]),
])
def test_polarity(text, expect):
    got = [(c["item"], c["polarity"]) for c in cc.extract_claims(text)]
    assert sorted(got) == sorted(expect)


def test_side_and_severity_are_segment_local():
    claims = {c["item"]: c for c in cc.extract_claims("FINDINGS: Bibasilar atelectasis and small right-sided pleural effusion.")}
    assert claims["atelectasis"]["side"] == "bilateral"
    assert claims["pleural_effusion"]["side"] == "right" and claims["pleural_effusion"]["severity"] == "mild"
    c = cc.extract_claims("FINDINGS: Minimal streaky atelectasis the left lung base.")[0]
    assert (c["side"], c["severity"]) == ("left", "mild")


def test_hedge_is_clause_local():
    c = cc.extract_claims("FINDINGS: There is severe blunting of both costophrenic sulci, which may reflect effusions.")[0]
    assert c["item"] == "pleural_effusion" and c["polarity"] == "positive" and c["severity"] == "large"
    h = cc.extract_claims("IMPRESSION: Small area of atelectasis or infiltrate adjacent to the left hilum.")
    assert all(x["polarity"] == "hedged" for x in h)


# ---------------------------------------------------------------- comparison

TRUE = [read("PA", pleural_effusion=item("present", "right", "mild"), atelectasis=item("present", "right", "mild")),
        read("lateral", pleural_effusion=item("present", "NA", "mild"), atelectasis=item("present", "NA", "mild"))]
DECOY = [read("PA"), read("lateral")]


def test_presence_absence_both_directions():
    cl = checklist(TRUE, DECOY)
    v = cc.compare(cand("FINDINGS: pneumothorax.", "FINDINGS: No pleural effusion.", "FINDINGS: Right basilar atelectasis."), cl)
    got = {(f["sentence_id"], f["error_type"], f["item"]) for f in v["findings"]}
    assert ("s1", "presence_absence", "pneumothorax") in got
    assert ("s2", "presence_absence", "pleural_effusion") in got
    assert v["decision"] == "error"


def test_laterality_and_severity():
    cl = checklist(TRUE, DECOY)
    v = cc.compare(cand("FINDINGS: Small left pleural effusion.", "FINDINGS: Severe right atelectasis."), cl)
    got = {(f["sentence_id"], f["error_type"]) for f in v["findings"]}
    assert got == {("s1", "laterality"), ("s2", "severity")}


def test_consistent_report_is_clean_and_bilateral_never_contradicts():
    cl = checklist(TRUE, DECOY)
    v = cc.compare(cand("FINDINGS: Small right pleural effusion.", "FINDINGS: Mild bibasilar atelectasis.",
                        "FINDINGS: No pneumothorax."), cl)
    assert v["decision"] == "no_error_detected" and v["findings"] == []


def test_omission_requires_evidence_and_absence_from_report():
    cl = checklist(TRUE, DECOY)
    v = cc.compare(cand("FINDINGS: Small right pleural effusion.", "FINDINGS: No pneumothorax."), cl)
    om = [f for f in v["findings"] if f["error_type"] == "omission"]
    assert [f["item"] for f in om] == ["atelectasis"] and om[0]["sentence_id"] == "report_level"
    assert "atelectasis" in om[0]["evidence"]
    # omission blocked when the finding is not view-consistent (single frontal view only)
    cl1 = checklist(TRUE[:1], DECOY[:1])
    v1 = cc.compare(cand("FINDINGS: Small right pleural effusion."), cl1)
    assert not [f for f in v1["findings"] if f["error_type"] == "omission"]
    v2 = cc.compare(cand("FINDINGS: Small right pleural effusion."), cl1, {"omission_requires_view_consistent": False})
    assert [f["item"] for f in v2["findings"] if f["error_type"] == "omission"] == ["atelectasis"]


def test_non_evidence_items_never_flag():
    # decoy identical to true, single view: nothing passes the primary rule -> no flags at all
    t = [read("PA", pleural_effusion=item("present", "right", "mild"))]
    cl = checklist(t, t)
    v = cc.compare(cand("FINDINGS: pneumothorax.", "FINDINGS: Small left pleural effusion."), cl)
    assert v["decision"] == "no_error_detected"


def test_excluded_items_param():
    cl = checklist(TRUE, DECOY)
    v = cc.compare(cand("FINDINGS: pneumothorax."), cl, {"excluded_items": ["pneumothorax", "atelectasis", "pleural_effusion"]})
    assert v["decision"] == "no_error_detected"


def test_analyzer_scores_comparator_verdict():
    import analyze_heldout_eval as ah
    cl = checklist(TRUE, DECOY)
    label = {"has_error": True, "error_type": "laterality", "changed_sentence_ids": ["s1"], "edits": []}
    v = cc.compare(cand("FINDINGS: Small left pleural effusion."), cl)
    o = ah.outcomes({"private_label": label, "verdict": v}, "accepted")
    assert o["detection"] and o["exact_sentence"] and o["category"]
    olabel = {"has_error": True, "error_type": "omission", "changed_sentence_ids": ["s2"],
              "edits": [{"removed_text": "FINDINGS: Mild right basilar atelectasis."}]}
    vo = cc.compare(cand("FINDINGS: Small right pleural effusion.", "FINDINGS: No pneumothorax."), cl)
    oo = ah.outcomes({"private_label": olabel, "verdict": vo}, "accepted")
    assert oo["omission_detection"] and oo["omission_finding_match"]


def test_item_exclusion_and_mild_skip_params():
    cl = checklist(TRUE, DECOY)
    c = cand("FINDINGS: Small left lower lobe consolidation.", "FINDINGS: pneumothorax.", "FINDINGS: Small pneumothorax.")
    v = cc.compare(c, cl, {"absent_vs_positive_items_excluded": ["consolidation_opacity"], "absent_vs_positive_skip_mild": True})
    assert {f["sentence_id"] for f in v["findings"] if f["error_type"] == "presence_absence"} == {"s2"}
    v2 = cc.compare(cand("FINDINGS: No pleural effusion."), cl, {"present_vs_negated_items_excluded": ["pleural_effusion"]})
    assert not [f for f in v2["findings"] if f["error_type"] == "presence_absence"]
