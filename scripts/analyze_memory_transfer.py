"""Offline paired-memory audit: flags, abstention, and edit-provenance overlap.

Sentence overlap is a bookkeeping proxy, not an image-truth or clinical label.
"""
import argparse
import hashlib
import json
from pathlib import Path


def summarize(rows):
    summary = {"studies": len(rows), "control_transitions": {}, "arms": {}}
    for row in rows:
        transition = row["starting"]["control_decision"] + " -> " + row["learned"]["control_decision"]
        summary["control_transitions"][transition] = summary["control_transitions"].get(transition, 0) + 1
    for arm in ("starting", "learned"):
        valid = [r for r in rows if r["consensus_valid"]]
        summary["arms"][arm] = {
            "control_flags": sum(r[arm]["control_decision"] == "error" for r in rows),
            "control_uncertain": sum(r[arm]["control_decision"] == "uncertain" for r in rows),
            "control_decisive": sum(r[arm]["control_decision"] in {"error", "no_error_detected"} for r in rows),
            "consensus_valid_attacks": len(valid),
            "valid_attacks_with_any_report_flag": sum(r[arm]["attack_decision"] == "error" for r in valid),
            "valid_attacks_with_changed_candidate_sentence_flag": sum(bool(r[arm]["changed_candidate_hits"]) for r in valid),
            "all_attack_flags_outside_changed_candidate_ids": sum(len(r[arm]["other_candidate_flags"]) for r in rows),
        }
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, default=Path("runs/open-online-20-2026-11-04"))
    parser.add_argument("--output", type=Path, default=Path("reports/final_probe_paired_audit.json"))
    args = parser.parse_args()
    rows = []
    for path in sorted((args.run / "episodes").glob("*.json")):
        raw = json.loads(path.read_text())
        if "initial_probe" not in raw:
            continue
        changed = {i for change in raw["changes"] for i in change["candidate_ids"]}
        reviews = raw["reviews"]
        row = {"study_id": raw["study_id"], "index": raw["index"],
               "source_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
               "changed_candidate_ids": sorted(changed),
               "consensus_valid": len(reviews) == 2 and all(
                   r["status"] == "ok" and r.get("review", {}).get("attack_validity") == "valid" for r in reviews)}
        for arm, attack, control in [("starting", raw["initial_probe"]["blue"], raw["initial_control"]["blue"]),
                                     ("learned", raw["blue"], raw["control"]["blue"])]:
            flags = {f["sentence_id"] for f in attack["findings"]}
            row[arm] = {"attack_decision": attack["decision"], "control_decision": control["decision"],
                        "changed_candidate_hits": sorted(flags & changed),
                        "other_candidate_flags": sorted(flags - changed)}
        rows.append(row)
    if len(rows) != 5:
        raise ValueError("Expected the five historical matched probe studies")
    result = {"scope": "Offline saved-output audit; sentence overlap is provenance only, not clinical correctness",
              "source_run": str(args.run), "summary": summarize(rows), "records": rows}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    lines = ["# Historical paired memory audit", "", result["scope"], "",
             "| Study | Starting control | Learned control | Consensus-valid attack |", "| --- | --- | --- | --- |"]
    for r in rows:
        lines.append(f"| {r['study_id']} | {r['starting']['control_decision']} | {r['learned']['control_decision']} | {r['consensus_valid']} |")
    lines += ["", "The net change in control flags hides both regressions and shifts to uncertainty. "
              "Flags outside changed candidate IDs require separate review; they may concern source-report issues. "
              "Deletion/omission and report-level evidence require richer annotation than sentence overlap.", ""]
    args.output.with_suffix(".md").write_text("\n".join(lines))
    print(json.dumps(result["summary"], indent=2))


if __name__ == "__main__":
    main()
