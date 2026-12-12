from copy import deepcopy
from types import SimpleNamespace

import pytest

from radarena.data import Sentence
from radarena.neutral_blue import FrozenEvidenceVerifier, NEUTRAL_QUESTION


def run(observation="The right lung is clear.", quote=None, status="explicit_contradiction",
        tool_id="view_1", sentence_id="s1", limitations="", decision="error"):
    verifier = FrozenEvidenceVerifier()
    finding = {"sentence_id": sentence_id, "error_type": "presence_absence",
               "tool_call_ids": [tool_id], "evidence": "Toy report contradicts source.",
               "evidence_quotes": {tool_id: observation if quote is None else quote},
               "evidence_status": status}
    calls = []
    def assess(**kwargs):
        calls.append(kwargs)
        return SimpleNamespace(verdict={"decision": decision, "findings": [finding],
                                        "limitations": "Toy assessment"})
    verifier.assess = assess
    observations = [{"tool_call_id": "view_1", "observation": observation,
                     "limitations": limitations, "view_index": 0,
                     "gold_error_type": "must never be sent"}]
    before = deepcopy(observations)
    result = verifier(candidate=[Sentence(id="s1", text="Right lung opacity.")],
                      observations=observations, strategies=["Check presence"])
    assert observations == before
    assert len(calls) == 1
    assert "gold_error_type" not in calls[0]["observations"][0]
    return result


def test_clear_toy_contradiction_accepted():
    result = run()
    assert result.verdict.decision == "error"
    assert result.verdict.findings[0].sentence_id == "s1"
    assert result.gated_findings[0]["accepted"] is True
    assert result.proposed_verdict.decision == "error"


@pytest.mark.parametrize("text", [
    "No obvious opacity.", "Cannot determine presence.", "Possible opacity.",
    "There may be opacity.", "There might be opacity.",
    "Single view evaluation is limited.",
])
def test_uncertainty_quote_cannot_become_error(text):
    result = run(text)
    assert result.verdict.decision == "uncertain"
    assert result.verdict.findings == []
    assert result.gated_findings[0]["status"] == "unresolved"
    assert result.proposed_verdict.decision == "error"


def test_source_qualification_cannot_be_hidden_by_short_quote():
    result = run("No obvious opacity.", quote="opacity")
    assert result.verdict.decision == "uncertain"


def test_limited_source_blocks_clear_sounding_quote():
    assert run(limitations="Single view is limited.").verdict.decision == "uncertain"


@pytest.mark.parametrize("status", ["uncertain", "not_assessable"])
def test_status_blocks_confident_proposal(status):
    assert run(status=status).verdict.decision == "uncertain"


@pytest.mark.parametrize("kwargs", [
    {"quote": "The left lung is clear."}, {"quote": ""},
    {"tool_id": "invented"}, {"sentence_id": "invented"},
])
def test_invalid_provenance_rejects_output(kwargs):
    with pytest.raises(ValueError):
        run(**kwargs)


def test_no_findings_error_is_invalid_and_clean_verdict_preserved():
    verifier = FrozenEvidenceVerifier()
    observations = [{"tool_call_id": "v1", "observation": "Toy evidence", "limitations": ""}]
    candidate = [Sentence(id="s1", text="Toy report")]
    for decision in ("error", "no_error_detected", "uncertain"):
        verifier.assess = lambda **kw: SimpleNamespace(verdict={
            "decision": decision, "findings": [], "limitations": ""})
        if decision == "error":
            with pytest.raises(ValueError):
                verifier(candidate=candidate, observations=observations)
        else:
            assert verifier(candidate=candidate, observations=observations).verdict.decision == decision


def test_missing_or_duplicate_observations_rejected_before_assessment():
    verifier = FrozenEvidenceVerifier()
    verifier.assess = lambda **kw: pytest.fail("Must reject before LLM call")
    record = {"tool_call_id": "v1", "observation": "Evidence", "limitations": ""}
    for observations in ([], [record, record], [{"tool_call_id": "v1"}]):
        with pytest.raises(ValueError):
            verifier(candidate=[Sentence(id="s1", text="Report")], observations=observations)


def test_neutral_prompt_does_not_include_candidate_or_suggested_side():
    assert "whole chest" in NEUTRAL_QUESTION
    assert "left" not in NEUTRAL_QUESTION.lower()
    assert "right" not in NEUTRAL_QUESTION.lower()
