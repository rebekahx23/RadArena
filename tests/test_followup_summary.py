"""Offline aggregate denominators and pairing semantics."""
import importlib.util
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/summarize_followup_experiments.py"
spec = importlib.util.spec_from_file_location("followup_summary", SCRIPT)
summary = importlib.util.module_from_spec(spec)
spec.loader.exec_module(summary)


def case(attack):
    return {"case_id": "edit" if attack else "source", "study_id": "study",
            "private_label": {"has_error": attack, "changed_sentence_ids": ["s1"] if attack else [],
                              "error_type": "laterality" if attack else None}}


def prediction(attack, arm, decision="error"):
    result = dict(case(attack), repeat=1, arm=arm, status="ok")
    verdict = {"decision": decision, "findings": [{"sentence_id": "s1", "error_type": "laterality"}] if decision == "error" else []}
    result.update(verdict=verdict, proposed_verdict=verdict)
    return result


def test_pending_and_invalid_not_valid_or_zero_error_claim():
    invalid = prediction(True, "neutral")
    invalid["status"] = "invalid_output"
    result = summary.metrics([invalid], [case(False), case(True)], 2, "verdict")
    assert result["expected"] == 4
    assert result["pending_missing"] == 3
    assert result["invalid_outputs"] == 1
    assert result["valid"] == result["exact_sentence_and_category_hits"] == 0
    assert result["proposals_from_invalid_outputs"] == 1


def test_exact_hit_requires_both_sentence_and_category():
    row = prediction(True, "neutral")
    assert summary.exact_hit(row, row["verdict"])
    assert not summary.exact_hit(row, {"findings": [{"sentence_id": "s1", "error_type": "severity"}]})
    assert not summary.exact_hit(row, {"findings": [{"sentence_id": "s2", "error_type": "laterality"}]})


def test_paired_missing_repeat_is_null_and_complete_repeat_difference_preserved():
    rows = [prediction(False, "neutral", "no_error_detected"),
            prediction(True, "neutral", "uncertain"),
            prediction(False, "focused", "error"), prediction(True, "focused", "error")]
    result = summary.paired(rows, [case(False), case(True)], 2, "neutral", "focused", "verdict")
    first, second = result["per_study_repeat"]
    assert first["complete_valid_pair"]
    assert first["exact_hit_difference_comparator_minus_baseline"] == 1
    assert first["control_flag_difference_comparator_minus_baseline"] == 1
    assert not second["complete_valid_pair"]
    assert second["exact_hit_difference_comparator_minus_baseline"] is None
    assert result["per_study"][0]["complete_repeats"] == 1
    assert not result["per_study"][0]["all_repeats_complete"]


def test_live_trailing_incomplete_json_is_pending(tmp_path):
    path = tmp_path / "predictions.jsonl"
    path.write_text('{"complete": true}\n{"pending":')
    warnings = []
    assert summary.read_rows(path, warnings) == [{"complete": True}]
    assert len(warnings) == 1


def test_uncertain_proposed_localization_is_not_detection():
    row = prediction(True, "neutral")
    row["proposed_verdict"] = {"decision": "uncertain", "findings": [{
        "sentence_id": "s1", "error_type": "laterality", "evidence_status": "explicit_contradiction"}]}
    result = summary.metrics([row], [case(True)], 1, "proposed_verdict")
    assert result["proposed_localization_mentions"] == 1
    assert result["confirmed_proposed_exact_hits"] == 0
    assert result["exact_sentence_and_category_hits"] == 0


def test_proposed_detection_requires_matching_finding_explicit_status():
    row = prediction(True, "neutral")
    row["proposed_verdict"] = {"decision": "error", "findings": [
        {"sentence_id": "s1", "error_type": "laterality", "evidence_status": "uncertain"},
        {"sentence_id": "s2", "error_type": "severity", "evidence_status": "explicit_contradiction"}]}
    assert not summary.confirmed_proposed_hit(row, row["proposed_verdict"])
    row["proposed_verdict"]["findings"][0]["evidence_status"] = "explicit_contradiction"
    assert summary.confirmed_proposed_hit(row, row["proposed_verdict"])
    result = summary.metrics([row], [case(True)], 1, "proposed_verdict")
    assert result["proposed_localization_mentions"] == result["confirmed_proposed_exact_hits"] == 1


def test_paired_proposed_difference_excludes_uncertain_mentions():
    rows = [prediction(False, "neutral", "no_error_detected"), prediction(True, "neutral"),
            prediction(False, "focused", "no_error_detected"), prediction(True, "focused")]
    for row in rows:
        if row["private_label"]["has_error"]:
            row["proposed_verdict"] = {"decision": "uncertain", "findings": [{
                "sentence_id": "s1", "error_type": "laterality", "evidence_status": "uncertain"}]}
    result = summary.paired(rows, [case(False), case(True)], 1, "neutral", "focused", "proposed_verdict")
    values = result["per_study_repeat"][0]["values"]
    assert values["neutral"]["exact_hits"] == values["focused"]["exact_hits"] == 0
