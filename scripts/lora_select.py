"""W3: apply the pre-registered checkpoint selection rule (configs/lora_blue.json) on dev_select rows only.

Usage: uv run python scripts/lora_select.py --base base.jsonl --cand name=rows.jsonl [--cand ...]
Metric: A/B balanced accuracy on trained families = mean(true_pick_original, decoy_pick_edited);
constraint: decoy_drop >= base decoy_drop; tiebreak: mean per-question blind balanced accuracy.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lora_analyze import load, rates, unit_metrics  # noqa: E402


def summary(path):
    rows = load(path)
    per = unit_metrics(rows)
    r, _ = rates(per, sorted({x["study_id"] for x in rows}))
    g = "ab_trained_families"
    bal = (r[f"{g}|true_pick_original"] + r[f"{g}|decoy_pick_edited"]) / 2
    blind = [r[k] for k in r if k.startswith("blind_") and k.endswith("|balanced_acc")]
    return {"ab_balanced": round(bal, 4), "decoy_drop": round(r[f"{g}|decoy_drop"], 4),
            "true_pick_original": round(r[f"{g}|true_pick_original"], 4),
            "decoy_pick_edited": round(r[f"{g}|decoy_pick_edited"], 4),
            "text_pick_original": round(r.get(f"{g}|text_pick_original", float("nan")), 4),
            "blind_balanced_mean": round(sum(blind) / len(blind), 4)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--cand", action="append", required=True)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    base = summary(a.base)
    cands = {c.split("=", 1)[0]: summary(c.split("=", 1)[1]) for c in a.cand}
    ok = {k: v for k, v in cands.items() if v["decoy_drop"] >= base["decoy_drop"]}
    pick = max(ok, key=lambda k: (ok[k]["ab_balanced"], ok[k]["blind_balanced_mean"])) if ok else None
    res = {"base": base, "candidates": cands, "eligible": sorted(ok), "selected": pick}
    print(json.dumps(res, indent=1))
    if a.out:
        Path(a.out).write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
