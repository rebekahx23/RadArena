"""Offline unit tests for the S1 claim-specific gate audit (no model calls)."""
import importlib.util
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/audit_claim_specific_gate.py"
sys.path.insert(0, str(SCRIPT.parent))
spec = importlib.util.spec_from_file_location("claim_specific_gate", SCRIPT)
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


def score(observation, accused="IMPRESSION: Pneumothorax.", quote="There is no pneumothorax.",
          limitations="", status="explicit_contradiction", decision="error"):
    proposed = {"decision": decision, "limitations": "toy", "findings": [{
        "sentence_id": "s1", "error_type": "presence_absence", "tool_call_ids": ["v1"],
        "evidence": "toy", "evidence_quotes": [{"tool_call_id": "v1", "quote": quote}],
        "evidence_status": status}]}
    _, audit, accepted = gate.apply_policies(
        proposed, [{"id": "s1", "text": accused}],
        [{"tool_call_id": "v1", "observation": observation, "limitations": limitations}])
    return {p: bool(v) for p, v in accepted.items()}, audit[0]["reasons"]


def test_unrelated_qualifier_elsewhere_is_waived_only_by_claim_specific():
    ok, reasons = score("There is no pneumothorax. Possible mild atelectasis at the left base.")
    assert ok == {"current": False, "citation_only": True, "claim_specific": True}
    assert reasons["claim_specific"] is None


def test_qualifier_in_quote_sentence_vetoes_even_with_short_quote():
    ok, reasons = score("There is no pneumothorax, but a small one cannot be excluded.",
                        quote="There is no pneumothorax")
    assert ok["citation_only"] is True and ok["claim_specific"] is False
    assert reasons["claim_specific"] == "uncertainty_in_quote_sentence"


def test_qualifier_sharing_finding_term_vetoes():
    ok, reasons = score("There is no pneumothorax. Apical pneumothorax may be missed on a supine film.")
    assert ok["claim_specific"] is False
    assert reasons["claim_specific"] == "uncertainty_shares_finding_term_in_observation"


def test_qualifier_sharing_side_in_limitations_vetoes():
    ok, reasons = score("The left lung is clear.", accused="FINDINGS: Left lower lobe opacity.",
                        quote="The left lung is clear.", limitations="Left base limited by overlap.")
    assert ok["current"] is False and ok["claim_specific"] is False
    assert reasons["claim_specific"] == "uncertainty_shares_side_in_limitations"


def test_accused_without_recognised_terms_falls_back_to_whole_source_veto():
    ok, reasons = score("Normal study. Possibly suboptimal inspiration.", accused="IMPRESSION: Abnormal.",
                        quote="Normal study.")
    assert ok["claim_specific"] is False
    assert reasons["claim_specific"].startswith("fallback")


@pytest.mark.parametrize("status,decision", [("uncertain", "error"), ("explicit_contradiction", "uncertain")])
def test_status_and_decision_requirements_kept(status, decision):
    ok, _ = score("There is no pneumothorax.", status=status, decision=decision)
    assert not any(ok.values())


def test_provenance_still_validated():
    with pytest.raises(ValueError):
        score("There is no pneumothorax.", quote="not in the source")


def test_output_names_are_guarded(tmp_path):
    with pytest.raises(SystemExit):
        gate.main(["--runs-root", str(tmp_path), "--output-md", str(tmp_path / "vlm_gate_sensitivity.md"),
                   "--output-json", str(tmp_path / "s1_claim_specific_gate.json")])
