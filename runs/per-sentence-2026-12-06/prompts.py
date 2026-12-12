"""Hypothesis B prompts, frozen 2026-12-06 before any eval v4 output of this run existed.

Arm (a) "holistic" = the P13 'base' prompt verbatim (runs/_scratch/modal-thinking-2026-12-06/prompts.py, copied here
as p13_prompts_copy.py): R5 Blue instructions as plain text, one report-level verdict JSON.
Arm (b) "per_sentence" = the same CORE instructions and the same verdict fields, plus a forced per-sentence pass:
Blue must list EVERY Findings and Impression sentence and give supported / contradicted / cannot_tell for each,
judged from the image, before the report-level decision. Nothing else differs (images first, frontal then lateral;
same sampling). This text was written once and not tuned on eval v4.
"""
import hashlib

from p13_prompts_copy import BASE_OUT, CORE, FINDING_SCHEMA, cand_block, extract_json  # noqa: F401

PER_SENTENCE_ADD = """Verify the report ONE SENTENCE AT A TIME before deciding. Go through EVERY candidate sentence, in order, from both FINDINGS and IMPRESSION, without skipping any (normal and negative statements too, such as "heart size is normal" or "no effusion"). For each sentence:
1. claim: restate in a few words what the sentence asserts (the finding, and its side, size or presence).
2. image_observation: look at the relevant region on THESE images and describe what you actually see there. Judge from the image itself, not from the other sentences of the report.
3. verdict: supported (the image agrees), contradicted (the image clearly and unambiguously shows otherwise), or cannot_tell (the image cannot settle it either way).
Only after every sentence has a verdict, give the report-level decision: error if and only if at least one sentence is contradicted. Every contradicted sentence must appear in findings, and every cannot_tell sentence in unassessable."""

PER_SENTENCE_OUT = ("Answer with ONE JSON object and nothing else, with the keys in this order:\n"
                    '{"sentences": [{"sentence_id": "<id>", "claim": "<what the sentence asserts>", '
                    '"image_observation": "<what THESE images show in that region>", '
                    '"verdict": "supported|contradicted|cannot_tell"}, ... one entry per candidate sentence], '
                    '"decision": "error|no_error_detected|uncertain", "findings": [' + FINDING_SCHEMA + '], '
                    '"unassessable": ["<sentence id>", ...], "limitations": "<short>"}')


def prompt(arm, candidate):
    if arm == "holistic":
        return f"{CORE}\n\n{cand_block(candidate)}\n\n{BASE_OUT}"
    if arm == "per_sentence":
        return f"{CORE}\n{PER_SENTENCE_ADD}\n\n{cand_block(candidate)}\n\n{PER_SENTENCE_OUT}"
    raise ValueError(arm)


def template_sha(arm):
    return hashlib.sha256(prompt(arm, [{"id": "sX", "text": "<sentence>"}]).encode()).hexdigest()


if __name__ == "__main__":
    for a in ("holistic", "per_sentence"):
        print(a, template_sha(a))
        print(prompt(a, [{"id": "s1", "text": "FINDINGS: Example."}]))
        print("-" * 40)
