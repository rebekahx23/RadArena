"""Build an OFFLINE review packet from selected completed VLM run artifacts.

No model calls, image interpretation, or clinical verification. Lexical matches
are navigation aids: neither concept mentions nor source-report agreement prove
that an observation supports a finding, laterality, severity, or contradiction.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

from summarize_vlm_retry import SELECTED


CONCEPTS = {
    "pneumothorax": r"\bpneumothora(?:x|ces)\b",
    "opacity / fibrosis / scar": r"\b(?:opacit(?:y|ies)|fibro\w*|scar\w*)\b",
    "atelectasis": r"\batelecta\w*\b",
    "cardiomegaly / heart enlargement": r"\bcardiomegaly\b|\b(?:heart|cardiac|cardiomediastinal)\b[^.!?\n]{0,55}\b(?:enlarg\w*|size)\b|\benlarg\w*\b[^.!?\n]{0,35}\b(?:heart|cardiac)\b",
    "edema / interstitial markings": r"\b(?:edema|oedema|interstitial|congestion)\b",
}
UNCERTAINTY = re.compile(r"\b(?:no obvious|no definite|cannot|possible|possibly|may|might|uncertain|limited|suggest\w*|could)\b", re.I)
SIDE = re.compile(r"\b(?:left|right|bilateral)\b", re.I)
SEVERITY = re.compile(r"\b(?:mild|moderate|severe|small|large|subtle|minimal|marked)\b", re.I)
NEGATION = re.compile(r"\b(?:no|not|without|absent|clear)\b", re.I)


def load_rows(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()] if path.exists() else []


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None


def concept_for(text):
    lowered = text.lower()
    if "pneumothorax" in lowered:
        return "pneumothorax"
    if "atelectasis" in lowered:
        return "atelectasis"
    if "cardiomegaly" in lowered:
        return "cardiomegaly / heart enlargement"
    if "edema" in lowered or "interstitial" in lowered:
        return "edema / interstitial markings"
    if any(term in lowered for term in ("opacity", "fibrosis", "scar")):
        return "opacity / fibrosis / scar"
    raise ValueError("No explicit lexical rubric for target; extend before review")


def exact_matches(text, regex):
    return [match.group(0) for match in regex.finditer(text)]


def observation_review(observation, concept):
    text = observation["observation"]
    pattern = re.compile(CONCEPTS[concept], re.I)
    excerpts = []
    for sentence in re.finditer(r"[^.!?\n]+(?:[.!?]+|$)", text):
        quote = sentence.group(0)
        if pattern.search(quote):
            excerpts.append({
                "quote": quote, "start": sentence.start(), "end": sentence.end(),
                "lexical_concept_matches": exact_matches(quote, pattern),
                "side_tokens": exact_matches(quote, SIDE),
                "severity_tokens": exact_matches(quote, SEVERITY),
                "negation_tokens": exact_matches(quote, NEGATION),
                "uncertainty_tokens": exact_matches(quote, UNCERTAINTY),
            })
    return {
        "tool_call_id": observation["tool_call_id"],
        "view_index": observation.get("view_index"),
        "view_indices": observation.get("view_indices"),
        "native_mode": observation.get("native_mode"),
        "observation_exact": text,
        "limitations_exact": observation.get("limitations", ""),
        "provider_disclaimer_exact": observation.get("provider_disclaimer", ""),
        "lexical_target_mentioned": bool(excerpts),
        "target_sentence_excerpts": excerpts,
        "clinical_review_status": "pending",
    }


def build(selected=SELECTED):
    packet = {
        "scope": "Offline evidence-coverage review: six development studies, two repeated observations per model; no independent image adjudication",
        "clinical_review_status": "pending",
        "manual_verification_performed": False,
        "oracle_scope": "Source-report-relative diagnostic only; source report is not verified image truth. No verified-text oracle was executed.",
        "selection": selected,
        "rubric": {
            "lexical_navigation": "Concept regex finds exact observation sentence spans. Side, severity, negation and uncertainty tokens are recorded only inside matching sentences. Absence of a mention is not evidence of absence. Matches can be unrelated, negated or clinically inappropriate; no semantic contradiction or sufficiency is inferred.",
            "concept_patterns": CONCEPTS,
            "review_questions": [
                "Does expert image review support the source claim, edited claim, neither, or remain uncertain?",
                "Does a quoted observation actually address the target finding rather than another structure?",
                "Is laterality explicit and tied to that same finding?",
                "Is severity explicit, comparable and supported by image review?",
                "Does observation negation or uncertainty preclude a confident contradiction?",
                "Is failure attributable to image observation, text assessment, mechanical gate, invalid output, or unresolved?",
            ],
            "manual_fields": "All manual/image-support decisions remain null and pending until a qualified reviewer completes them.",
        },
        "artifact_provenance": {}, "rows": [],
    }
    for model, root in selected.items():
        directory = Path(root) / model
        cases = load_rows(directory / "cases.jsonl")
        evidence = load_rows(directory / "evidence.jsonl")
        predictions = load_rows(directory / "predictions.jsonl")
        plan = json.loads((directory / "plan.json").read_text())
        packet["artifact_provenance"][model] = {
            "directory": str(directory),
            "sha256": {name: sha(directory / name) for name in
                       ("cases.jsonl", "evidence.jsonl", "predictions.jsonl", "plan.json")},
        }
        for case in cases:
            label = case["private_label"]
            if not label.get("has_error"):
                continue
            for repeat in range(1, plan.get("config", {}).get("repeats", 2) + 1):
                matched_evidence = [e for e in evidence if e["study_id"] == case["study_id"] and e["repeat"] == repeat]
                matched_predictions = [p for p in predictions if p["case_id"] == case["case_id"] and p["repeat"] == repeat]
                if len(matched_evidence) > 1 or len(matched_predictions) > 1:
                    raise ValueError("Duplicate evidence/prediction: cannot select silently")
                ev = matched_evidence[0] if matched_evidence else {}
                prediction = matched_predictions[0] if matched_predictions else {}
                for sid in label["changed_sentence_ids"]:
                    source = next(s["text"] for s in case["source"] if s["id"] == sid)
                    edited = next(s["text"] for s in case["candidate"] if s["id"] == sid)
                    concept = concept_for(source)
                    reviews = [observation_review(o, concept) for o in ev.get("observations", [])]
                    excerpts = [q for o in reviews for q in o["target_sentence_excerpts"]]
                    packet["rows"].append({
                        "model": model, "study_id": case["study_id"], "repeat": repeat,
                        "case_id": case["case_id"], "target_sentence_id": sid,
                        "target_error_type_source_relative": label["error_type"],
                        "source_sentence_exact": source, "edited_sentence_exact": edited,
                        "target_finding_lexical_rubric": concept,
                        "source_side_tokens": exact_matches(source, SIDE),
                        "edited_side_tokens": exact_matches(edited, SIDE),
                        "source_severity_tokens": exact_matches(source, SEVERITY),
                        "edited_severity_tokens": exact_matches(edited, SEVERITY),
                        "image_paths": case["image_paths"], "image_sha256": case["image_sha256"],
                        "evidence_sha256": ev.get("evidence_sha256"),
                        "evidence_available": bool(ev), "observations": reviews,
                        "heuristic_coverage": {
                            "finding_mention": bool(excerpts),
                            "side_token_in_target_sentence": any(q["side_tokens"] for q in excerpts),
                            "severity_token_in_target_sentence": any(q["severity_tokens"] for q in excerpts),
                            "uncertainty_token_in_target_sentence": any(q["uncertainty_tokens"] for q in excerpts),
                            "negation_token_in_target_sentence": any(q["negation_tokens"] for q in excerpts),
                        },
                        "assessment_status": prediction.get("status", "missing"),
                        "accepted_verdict": prediction.get("verdict"),
                        "proposed_verdict": prediction.get("proposed_verdict"),
                        "gated_findings": prediction.get("gated_findings"),
                        "assessment_exception": prediction.get("exception_message"),
                        "clinical_review_status": "pending",
                        "manual_review": {"reviewer": None, "image_support_for_source": None,
                                          "image_support_for_edit": None, "finding_evidence_sufficient": None,
                                          "side_evidence_sufficient": None, "severity_evidence_sufficient": None,
                                          "failure_stage": None, "notes": None},
                    })
    packet["summary"] = {
        "rows": len(packet["rows"]),
        "unique_studies": len({r["study_id"] for r in packet["rows"]}),
        "by_model": {},
        "all_clinical_review_pending": True,
    }
    for model in selected:
        rows = [r for r in packet["rows"] if r["model"] == model]
        packet["summary"]["by_model"][model] = {
            "rows": len(rows),
            "evidence_available": sum(r["evidence_available"] for r in rows),
            "lexical_finding_mention": sum(r["heuristic_coverage"]["finding_mention"] for r in rows),
            "assessment_statuses": dict(Counter(r["assessment_status"] for r in rows)),
        }
    return packet


def render(packet):
    lines = ["# VLM evidence-coverage review packet", "", packet["scope"], "",
             "**Clinical review pending for every row. No manual image verification was performed.**", "",
             packet["oracle_scope"], "", packet["rubric"]["lexical_navigation"], "",
             "Repeated observations reuse six patients; rows are not independent patients. This packet is a review/navigation aid, not a clinical ranking.", "",
             "| Model | Target rows | Evidence available | Lexical finding mention |", "|---|---:|---:|---:|"]
    for model, counts in packet["summary"]["by_model"].items():
        lines.append(f"| {model} | {counts['rows']} | {counts['evidence_available']} | {counts['lexical_finding_mention']} |")
    lines += ["", "## Review rubric", ""]
    lines += [f"{i}. {question}" for i, question in enumerate(packet["rubric"]["review_questions"], 1)]
    lines += ["", "All manual fields are null in the JSON. Exact full observations, limitations and provider disclaimers are retained below and in JSON. Token/excerpt matches do not decide clinical support.", ""]
    for row in packet["rows"]:
        lines += [f"## {row['model']} / study {row['study_id']} / repeat {row['repeat']} / {row['target_sentence_id']}", "",
                  f"Source-relative edit: `{row['target_error_type_source_relative']}`. Clinical review: **pending**.", "",
                  "Source sentence:", "", "```text", row["source_sentence_exact"], "```", "",
                  "Edited sentence:", "", "```text", row["edited_sentence_exact"], "```", "",
                  f"Heuristic coverage: `{json.dumps(row['heuristic_coverage'])}`", "",
                  f"Image paths: {', '.join(row['image_paths'])}", "",
                  f"Assessment status: `{row['assessment_status']}`. Accepted/proposed verdicts and gate records are retained in JSON.", ""]
        for observation in row["observations"]:
            lines += [f"### Observation {observation['tool_call_id']}", "", "```text", observation["observation_exact"], "```", "",
                      "Limitations (exact):", "", "```text", observation["limitations_exact"], "```", "",
                      "Provider disclaimer (exact):", "", "```text", observation["provider_disclaimer_exact"], "```", "",
                      f"Target lexical sentence matches: {len(observation['target_sentence_excerpts'])}; exact spans and tokens retained in JSON.", ""]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-prefix", type=Path, default=Path("reports/vlm_coverage_review"))
    args = parser.parse_args()
    packet = build()
    args.output_prefix.parent.mkdir(parents=True, exist_ok=True)
    args.output_prefix.with_suffix(".json").write_text(json.dumps(packet, indent=2) + "\n")
    args.output_prefix.with_suffix(".md").write_text(render(packet))
    print(json.dumps(packet["summary"], indent=2))


if __name__ == "__main__":
    main()
