"""Offline S1b comparison: larger inspector vs MedGemma-2 E4B vs source-reference arm.

OFFLINE ONLY (no model/API calls). Replays saved proposals through the frozen S1 gate
policies by importing scripts/audit_claim_specific_gate.py unchanged:
claim_specific (primary) and current (secondary). Descriptive only.
"""
import argparse
import hashlib
import json
from pathlib import Path

import audit_claim_specific_gate as gate

EXPECTED_GATE_SHA256 = "af240d6dc79440823cb2a1508ab7393c9e8668b935767af1c83be6cebc0055eb"


def spec(root, name, kind):
    d = Path(root) / name
    cfg = json.loads((d / "config.json").read_text())
    planned = len(gate.read(d / "cases.jsonl")) * int(cfg.get("repeats", 2))
    return dict(run=name, kind=kind, dir=d, planned=planned)


def rows(result, label):
    out = []
    for arm, m in result["arms"].items():
        for policy in ("claim_specific", "current"):
            x = m[policy]
            out.append({"source": label, "arm": arm, "policy": policy, "saved": m["saved"], "valid": m["valid"],
                        "attacks": m["attacks"], "controls": m["controls"],
                        "exact": x["attack_exact_sentence_category_hits"], "any_flag": x["attack_any_flag"],
                        "control_flags": x["control_flags"], "uncertain": x["uncertain"],
                        "invalid": m["saved"] - m["valid"]})
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--runs-root", default="runs")
    ap.add_argument("--run", required=True)
    ap.add_argument("--label", required=True)
    ap.add_argument("--output-json", required=True)
    a = ap.parse_args(argv)
    got = hashlib.sha256(Path(gate.__file__).read_bytes()).hexdigest()
    if got != EXPECTED_GATE_SHA256:
        raise SystemExit("claim-specific gate script changed since S1 freeze")
    results = [gate.audit_run(spec(a.runs_root, a.run, "followup_image")),
               gate.audit_run(spec(a.runs_root, "followup-focused-resume-02", "followup_image")),
               gate.audit_run(spec(a.runs_root, "followup-source-reference-2026-12-05", "source_reference_text"))]
    labels = [a.label, "MedGemma-2 E4B (followup-focused-resume-02)", "Source report as evidence (text oracle)"]
    table = [r for res, lab in zip(results, labels) for r in rows(res, lab)]
    out = {"scope": "Offline replay; 3 dev studies x 2 repeats; repeats not independent; source-relative labels.",
           "gate_script_sha256": got, "table": table,
           "replay_errors": {lab: res["replay_errors"] for res, lab in zip(results, labels)},
           "statuses": {lab: res["statuses"] for res, lab in zip(results, labels)},
           "inputs": {lab: res["inputs"] for res, lab in zip(results, labels)},
           "changed_findings_new_run": results[0]["changed_findings"]}
    Path(a.output_json).write_text(json.dumps(out, indent=2, default=str) + "\n")
    print("| Source | Arm | Gate | Exact /A | Any-flag /A | Controls flagged /C | Uncertain | Invalid |")
    print("|---|---|---|---:|---:|---:|---:|---:|")
    for r in table:
        print(f"| {r['source']} | {r['arm']} | {r['policy']} | {r['exact']}/{r['attacks']} | {r['any_flag']}/{r['attacks']} | "
              f"{r['control_flags']}/{r['controls']} | {r['uncertain']} | {r['invalid']} |")
    print("replay errors:", {k: len(v) for k, v in out["replay_errors"].items()})


if __name__ == "__main__":
    main()
