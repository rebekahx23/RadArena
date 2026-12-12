"""Read fixed follow-up artifacts; no model calls or outcome-based root selection."""
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path


SELECTED = {
    "source_reference": ("runs/followup-source-reference-2026-12-05", "configs/followup_source_reference.json"),
    "focused": ("runs/followup-focused-execute-01", "configs/followup_focused.json"),
    "memory": ("runs/followup-memory-transfer-2026-12-05", "configs/followup_memory_preregistered.json"),
}


def read_rows(path, warnings):
    if not path.exists():
        return []
    raw = path.read_bytes()
    result = []
    lines = raw.splitlines()
    for index, line in enumerate(lines):
        if not line.strip():
            continue
        try:
            result.append(json.loads(line))
        except json.JSONDecodeError:
            if index == len(lines) - 1 and not raw.endswith(b"\n"):
                warnings.append(f"Pending incomplete trailing JSON record: {path}")
            else:
                raise
    return result


def exact_hit(row, verdict):
    """Localization mention only; this alone is NOT a confident detection."""
    label = row["private_label"]
    return bool(label["has_error"] and any(
        finding.get("sentence_id") in label["changed_sentence_ids"]
        and finding.get("error_type") == label["error_type"]
        for finding in verdict.get("findings", [])
    ))


def confirmed_proposed_hit(row, verdict):
    label = row["private_label"]
    return bool(label["has_error"] and verdict.get("decision") == "error" and any(
        finding.get("sentence_id") in label["changed_sentence_ids"]
        and finding.get("error_type") == label["error_type"]
        and finding.get("evidence_status") == "explicit_contradiction"
        for finding in verdict.get("findings", [])
    ))


def counted_hit(row, verdict_key):
    if verdict_key == "proposed_verdict":
        return confirmed_proposed_hit(row, row[verdict_key])
    return exact_hit(row, row[verdict_key])


def metrics(rows, expected_cases, repeats, verdict_key):
    eligible = [r for r in rows if r.get("status") == "ok" and isinstance(r.get(verdict_key), dict)]
    attacks = [r for r in eligible if r["private_label"]["has_error"]]
    controls = [r for r in eligible if not r["private_label"]["has_error"]]
    return {
        "expected": len(expected_cases) * repeats,
        "planned_attacks": sum(c["private_label"]["has_error"] for c in expected_cases) * repeats,
        "planned_controls": sum(not c["private_label"]["has_error"] for c in expected_cases) * repeats,
        "records_present": len(rows), "valid": len(eligible),
        "pending_missing": len(expected_cases) * repeats - len(rows),
        "invalid_outputs": sum(r.get("status") == "invalid_output" for r in rows),
        "other_statuses": dict(Counter(r.get("status") for r in rows if r.get("status") not in {"ok", "invalid_output"})),
        "attacks_valid": len(attacks), "controls_valid": len(controls),
        "exact_sentence_and_category_hits": sum(counted_hit(r, verdict_key) for r in attacks),
        "proposed_localization_mentions": sum(exact_hit(r, r[verdict_key]) for r in attacks) if verdict_key == "proposed_verdict" else None,
        "confirmed_proposed_exact_hits": sum(confirmed_proposed_hit(r, r[verdict_key]) for r in attacks) if verdict_key == "proposed_verdict" else None,
        "attack_flags": sum(r[verdict_key].get("decision") == "error" for r in attacks),
        "control_flags": sum(r[verdict_key].get("decision") == "error" for r in controls),
        "uncertain": sum(r[verdict_key].get("decision") == "uncertain" for r in eligible),
        "proposals_from_invalid_outputs": sum(r.get("status") != "ok" and isinstance(r.get("proposed_verdict"), dict) for r in rows),
    }


def paired(rows, cases, repeats, baseline, comparator, verdict_key):
    index = {(r["case_id"], r["repeat"], r["arm"]): r for r in rows}
    repeated, studies = [], []
    for study in dict.fromkeys(c["study_id"] for c in cases):
        study_cases = [c for c in cases if c["study_id"] == study]
        local = []
        for repeat in range(1, repeats + 1):
            group = [index.get((c["case_id"], repeat, arm)) for c in study_cases for arm in (baseline, comparator)]
            complete = len(study_cases) == 2 and all(
                r and r.get("status") == "ok" and isinstance(r.get(verdict_key), dict) for r in group)
            row = {"study_id": study, "repeat": repeat, "complete_valid_pair": complete,
                   "exact_hit_difference_comparator_minus_baseline": None,
                   "control_flag_difference_comparator_minus_baseline": None}
            if complete:
                by_arm = {arm: [index[c["case_id"], repeat, arm] for c in study_cases] for arm in (baseline, comparator)}
                values = {}
                for arm, arm_rows in by_arm.items():
                    values[arm] = {
                        "exact_hits": sum(counted_hit(r, verdict_key) for r in arm_rows),
                        "control_flags": sum(not r["private_label"]["has_error"] and r[verdict_key]["decision"] == "error" for r in arm_rows),
                    }
                row.update(values=values,
                           exact_hit_difference_comparator_minus_baseline=values[comparator]["exact_hits"] - values[baseline]["exact_hits"],
                           control_flag_difference_comparator_minus_baseline=values[comparator]["control_flags"] - values[baseline]["control_flags"])
            repeated.append(row)
            local.append(row)
        complete_rows = [r for r in local if r["complete_valid_pair"]]
        studies.append({
            "study_id": study, "complete_repeats": len(complete_rows), "planned_repeats": repeats,
            "all_repeats_complete": len(complete_rows) == repeats,
            "summed_exact_hit_difference_on_complete_repeats": sum(r["exact_hit_difference_comparator_minus_baseline"] for r in complete_rows) if complete_rows else None,
            "summed_control_flag_difference_on_complete_repeats": sum(r["control_flag_difference_comparator_minus_baseline"] for r in complete_rows) if complete_rows else None,
        })
    return {"baseline": baseline, "comparator": comparator,
            "hit_definition": "decision=error and matching finding evidence_status=explicit_contradiction" if verdict_key == "proposed_verdict" else "accepted matching sentence/category finding",
            "per_study_repeat": repeated, "per_study": studies}


def summarize_experiment(root, fallback):
    warnings = []
    config_path = root / "config.json"
    frozen = config_path.exists()
    config = json.loads((config_path if frozen else fallback).read_text())
    cases = read_rows(root / "cases.jsonl", warnings)
    if not cases:
        manifest = Path(config["benchmark"])
        if hashlib.sha256(manifest.read_bytes()).hexdigest() != config["benchmark_sha256"]:
            raise ValueError("Planning benchmark hash mismatch")
        cases = [c for c in read_rows(manifest, warnings) if c["study_id"] in config["study_ids"]]
    repeats, arms = config["repeats"], config["arms"]
    rows = read_rows(root / "predictions.jsonl", warnings)
    evidence = read_rows(root / "evidence.jsonl", warnings)
    valid_keys = {(c["case_id"], repeat, arm) for c in cases for repeat in range(1, repeats + 1) for arm in arms}
    keys = [(r["case_id"], r["repeat"], r["arm"]) for r in rows]
    if len(keys) != len(set(keys)) or not set(keys) <= valid_keys:
        raise ValueError("Duplicate or out-of-plan follow-up prediction")
    labels = {c["case_id"]: c["private_label"] for c in cases}
    if any(r["private_label"] != labels[r["case_id"]] for r in rows):
        raise ValueError("Prediction/source case provenance mismatch")
    result = {
        "root": str(root), "config_frozen_in_run": frozen,
        "config_source": str(config_path if frozen else fallback),
        "status": "complete" if len(rows) == len(valid_keys) else "pending_or_partial",
        "scope": config.get("scope"), "interpretation": config.get("interpretation"),
        "study_ids": config["study_ids"], "repeats": repeats,
        "warnings": warnings, "evidence_records": len(evidence), "arms": {},
        "artifact_links": {name: str(root / name) for name in
                           ("config.json", "cases.jsonl", "evidence.jsonl", "predictions.jsonl", "attempts.jsonl", "openrouter_audit/budget.json")},
        "case_coverage": [], "paired_comparisons": {},
    }
    for arm in arms:
        subset = [r for r in rows if r["arm"] == arm]
        result["arms"][arm] = {
            "accepted": metrics(subset, cases, repeats, "verdict"),
            "proposed_valid_outputs_only": metrics(subset, cases, repeats, "proposed_verdict"),
            "per_repeat": {str(repeat): {
                "accepted": metrics([r for r in subset if r["repeat"] == repeat], cases, 1, "verdict"),
                "proposed_valid_outputs_only": metrics([r for r in subset if r["repeat"] == repeat], cases, 1, "proposed_verdict"),
            } for repeat in range(1, repeats + 1)},
            "blocked_flag_reasons": dict(Counter(f.get("reason", "unspecified") for r in subset for f in r.get("gated_findings", []) if not f.get("accepted"))),
            "invalid_output_proposals": [{"case_id": r["case_id"], "repeat": r["repeat"], "proposal": r.get("proposed_verdict"), "exception": r.get("exception_message")} for r in subset if r.get("status") != "ok"],
        }
    for case in cases:
        result["case_coverage"].append({
            "case_id": case["case_id"], "study_id": case["study_id"],
            "is_source_relative_edit": case["private_label"]["has_error"],
            "target_error_type": case["private_label"]["error_type"],
            "changed_sentence_ids": case["private_label"]["changed_sentence_ids"],
            "image_review_status": "pending",
            "per_arm": {arm: {"prediction_records": sum(r["case_id"] == case["case_id"] and r["arm"] == arm for r in rows),
                              "evidence_records": sum(r.get("case_id") == case["case_id"] and r.get("arm") == arm for r in evidence),
                              "expected_prediction_records": repeats} for arm in arms},
        })
    comparisons = [("neutral", "focused")] if arms == ["neutral", "focused"] else [
        ("no_memory", arm) for arm in arms if arm != "no_memory"] if "no_memory" in arms else []
    for baseline, comparator in comparisons:
        result["paired_comparisons"][f"{comparator}_minus_{baseline}"] = {
            key: paired(rows, cases, repeats, baseline, comparator, verdict_key)
            for key, verdict_key in (("accepted", "verdict"), ("proposed_valid_outputs_only", "proposed_verdict"))}
    return result


def build(selected=SELECTED):
    return {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "scope": "Source-relative follow-up diagnostics; clinical review pending. No image-truth oracle or clinical ranking.",
        "independence": "Repeat and arm outputs reuse the same patients. Study-level paired differences are descriptive; no independence, significance or generalization claim.",
        "gate_interpretation": "Accepted flags pass a conservative lexical/provenance heuristic. Abstention or fewer flags does not establish improved accuracy. Proposed results on invalid outputs are retained separately and excluded from valid-output counts.",
        "proposed_hit_definition": "Proposed localization mentions include uncertain/not_assessable findings and are NOT detections. Confirmed proposed exact hits require verdict decision=error AND the SAME matching sentence/category finding evidence_status=explicit_contradiction. Proposed exact-hit metrics and paired differences use this confirmed definition; this still does not establish clinical truth.",
        "source_reference_interpretation": "The source report is an unverified textual reference, not verified image evidence. This arm measures report consistency; no verified-text clinical oracle was run.",
        "memory_interpretation": "Historical memory prompt transfer changes text assessment over fixed evidence; no learning in this run, joint co-evolution, held-out-family, or clinical validity claim.",
        "experiments": {name: summarize_experiment(Path(root), Path(config)) for name, (root, config) in selected.items()},
    }


def render(result):
    lines = ["# Follow-up experiment results", "", result["scope"], "", result["independence"], "", result["gate_interpretation"], "", result["proposed_hit_definition"], "", result["source_reference_interpretation"], "", result["memory_interpretation"], "",
             "Counts are snapshots of fixed selected roots. Pending/missing outputs remain explicit; rerun this script after active experiments finish.", "",
             "| Experiment / arm | Status | Valid / planned | Accepted exact hits / planned attacks | Confirmed proposed exact hits / planned attacks | Proposed localization mentions (not detections) | Accepted / proposed control flags | Accepted / proposed uncertain | Invalid | Pending |",
             "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for experiment, data in result["experiments"].items():
        for arm, values in data["arms"].items():
            a, p = values["accepted"], values["proposed_valid_outputs_only"]
            accepted_hits = f"{a['exact_sentence_and_category_hits']}/{a['planned_attacks']}" if a["valid"] else "pending"
            proposed_hits = f"{p['exact_sentence_and_category_hits']}/{p['planned_attacks']}" if p["valid"] else "pending"
            control_flags = f"{a['control_flags']} / {p['control_flags']}" if a["valid"] else "pending"
            uncertain = f"{a['uncertain']} / {p['uncertain']}" if a["valid"] else "pending"
            mentions = str(p["proposed_localization_mentions"]) if p["valid"] else "pending"
            lines.append(f"| {experiment} / {arm} | {data['status']} | {a['valid']}/{a['expected']} | {accepted_hits} | {proposed_hits} | {mentions} | {control_flags} | {uncertain} | {a['invalid_outputs']} | {a['pending_missing']} |")
    for experiment, data in result["experiments"].items():
        lines += ["", f"## {experiment}", "", f"Run: `{data['root']}`. Status: **{data['status']}**. Frozen run config present: `{data['config_frozen_in_run']}`. Evidence records: {data['evidence_records']}.", "",
                  "Artifacts: " + ", ".join(f"[{name}](../{path})" for name, path in data["artifact_links"].items()), "",
                  "Per-repeat results and per-case coverage, missing outputs, blocked-flag reasons and invalid proposals are preserved in [the JSON packet](followup_experiments_results.json).", ""]
        for name, comparison in data["paired_comparisons"].items():
            lines += [f"### Paired difference: {name}", "", "Positive hit differences mean more source-relative exact hits; positive control differences mean more unchanged reports flagged. Incomplete pairs are pending, not zero effects.", "",
                      "| Verdict | Study | Complete repeats | Sum exact-hit difference | Sum control-flag difference |", "|---|---|---:|---:|---:|"]
            for kind, value in comparison.items():
                for study in value["per_study"]:
                    hit = study["summed_exact_hit_difference_on_complete_repeats"]
                    control = study["summed_control_flag_difference_on_complete_repeats"]
                    lines.append(f"| {kind} | {study['study_id']} | {study['complete_repeats']}/{study['planned_repeats']} | {hit if hit is not None else 'pending'} | {control if control is not None else 'pending'} |")
    return "\n".join(lines) + "\n"


def main():
    result = build()
    output = Path("reports/followup_experiments_results")
    output.with_suffix(".json").write_text(json.dumps(result, indent=2) + "\n")
    output.with_suffix(".md").write_text(render(result))
    print(json.dumps({name: {"status": exp["status"], "evidence_records": exp["evidence_records"]} for name, exp in result["experiments"].items()}, indent=2))


if __name__ == "__main__":
    main()
