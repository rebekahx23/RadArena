#!/usr/bin/env python3
"""Severity-weighted detection rate per arm from S5 analyzer JSON. Offline only: no model calls.

Input is the --output-json written by scripts/analyze_heldout_eval.py, which carries
result["arms"][arm]["family:<name>"][verdict_kind]["detection"] = {"k", "n", "rate"}.

Per arm and verdict kind (accepted / current_gate / proposed) this reports:
  weighted_detection  = sum_f w_f * k_f / sum_f w_f * n_f   (case-weighted; primary)
  macro_weighted      = sum_f w_f * rate_f / sum_f w_f      (each family counts once)
  unweighted_detection= sum_f k_f / sum_f n_f               (same families, for reference)
  control_flag        = passthrough of the analyzer's control false-flag rate
Families with zero weight or n == 0 drop out of the denominators. The "control" family
is never weighted. Default weights follow docs/final/ERROR_TAXONOMY_MAPPING.md (CRIMSON
clinical-significance tiers); override with --weights '{"omission": 0.5}' or a JSON file.
"""
import argparse
import json
from pathlib import Path

DEFAULT_WEIGHTS = {"presence_absence": 1.0, "laterality": 0.5, "severity": 0.5, "omission": 0.25}
VERDICT_KINDS = ("accepted", "current_gate", "proposed")


def load_weights(spec):
    if not spec:
        return dict(DEFAULT_WEIGHTS)
    path = Path(spec)
    extra = json.loads(path.read_text() if path.exists() else spec)
    if any(not isinstance(v, (int, float)) or v < 0 for v in extra.values()):
        raise ValueError("Weights must be non-negative numbers")
    return {**DEFAULT_WEIGHTS, **extra}


def score_arm(groups, weights, kind):
    num = den = macro_num = macro_den = k_all = n_all = 0.0
    families, unweighted, flags = {}, [], {}
    for gname, g in groups.items():
        if not gname.startswith("family:"):
            continue
        fam = gname.split(":", 1)[1]
        if fam == "control" or kind not in g:
            continue
        det = g[kind].get("detection") or {}
        k, n = det.get("k", 0) or 0, det.get("n", 0) or 0
        if "flag" in g:
            flags[fam] = g["flag"]
        if fam not in weights:
            unweighted.append(fam)
            continue
        w = weights[fam]
        families[fam] = {"weight": w, "k": k, "n": n, "rate": (k / n) if n else None}
        if n == 0 or w == 0:
            continue
        num += w * k
        den += w * n
        macro_num += w * k / n
        macro_den += w
        k_all += k
        n_all += n
    ctl = (groups.get("controls", {}).get(kind) or {}).get("control_flag") or {}
    return {"weighted_detection": num / den if den else None,
            "macro_weighted_detection": macro_num / macro_den if macro_den else None,
            "unweighted_detection": k_all / n_all if n_all else None,
            "weighted_n": den, "control_flag": ctl.get("rate"), "control_n": ctl.get("n"),
            "families": families, "families_without_weight": sorted(unweighted), "flags": flags}


def score(analyzer, weights=None):
    weights = dict(DEFAULT_WEIGHTS) if weights is None else weights
    return {"weights": weights,
            "arms": {arm: {kind: score_arm(groups, weights, kind) for kind in VERDICT_KINDS}
                     for arm, groups in analyzer.get("arms", {}).items()}}


def render(result):
    pct = lambda x: "—" if x is None else f"{100 * x:.1f}%"  # noqa: E731
    lines = ["# Severity-weighted detection", "",
             "Weights: " + ", ".join(f"{f}={w}" for f, w in result["weights"].items()), "",
             "| arm | verdict | weighted | macro-weighted | unweighted | control flag |", "|---|---|---|---|---|---|"]
    for arm, kinds in result["arms"].items():
        for kind, r in kinds.items():
            lines.append(f"| {arm} | {kind} | {pct(r['weighted_detection'])} | {pct(r['macro_weighted_detection'])} | "
                         f"{pct(r['unweighted_detection'])} | {pct(r['control_flag'])} |")
    return "\n".join(lines) + "\n"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("analyzer_json", type=Path)
    p.add_argument("--weights", help="JSON object or path to a JSON file; merged over the defaults")
    p.add_argument("--output-json", type=Path)
    p.add_argument("--output-md", type=Path)
    a = p.parse_args(argv)
    result = score(json.loads(a.analyzer_json.read_text()), load_weights(a.weights))
    if a.output_json:
        a.output_json.write_text(json.dumps(result, indent=2) + "\n")
    if a.output_md:
        a.output_md.write_text(render(result))
    print(render(result))
    return result


if __name__ == "__main__":
    main()
