"""W3 LoRA Blue: score eval rows (from scripts/lora_modal.py) with study-level bootstrap CIs.

Usage:
  uv run python scripts/lora_analyze.py --rows A.jsonl [--rows B.jsonl ...] [--labels before,after] [--out x.json]
With two row files, paired differences (second minus first) are bootstrapped over studies too.

Metrics (A/B rows):
  true_pick_original   P(pred = original | true image)                         (higher is better)
  decoy_pick_original  P(pred = original | matching decoy: the image supports the edit)  (lower is better)
  decoy_drop           true_pick_original - decoy_pick_original  (image dependence; text-only = 0)
  decoy_pick_edited    P(pred = edited | matching decoy)
  nomatch_neither      P(pred = neither | decoy supporting neither version)
  blank_neither        P(pred = neither | gray images);  blank_pick_original
  mirror_pick_edited   P(pred = edited | mirrored true image), side-swap families only (the flip makes the edit true)
  text_pick_original   P(pred = original | no image): text prior / shortcut check
  *_2way               the same with the A-vs-B readout only (no C option)
  pair_both_orders     true image, original picked in both orders (the R5 admission rule)
Blind rows: accuracy, balanced accuracy, text-only accuracy, mirror side-flip accuracy.
"""
import argparse
import json
import random
from collections import defaultdict
from pathlib import Path

B = 2000
SEED = 20261206


def load(p):
    return [json.loads(x) for x in Path(p).read_text().splitlines() if x.strip()]


def unit_metrics(rows):
    """Per-study numerator/denominator dicts for every metric key (so we can bootstrap over studies)."""
    per = defaultdict(lambda: defaultdict(lambda: [0, 0]))

    def add(study, key, hit):
        per[study][key][0] += int(bool(hit))
        per[study][key][1] += 1
    pairs = defaultdict(dict)
    for r in rows:
        fam = r["family"]
        st = r["study_id"]
        groups = ["all_ab" if r["task"] == "ab" else "all_blind", fam]
        if r["task"] == "ab":
            if fam.startswith("r5_"):
                groups.append("r5")
            heldout = fam in ("device_side", "effusion_size")
            groups.append("ab_heldout" if heldout else "ab_trained_families")
        for g in groups:
            if r["task"] == "ab":
                c, ic = r["condition"], r["item_condition"]
                if c == "true" and ic == "true":
                    add(st, f"{g}|true_pick_original", r["pred"] == "original")
                    add(st, f"{g}|true_pick_original_2way", r["pred2"] == "original")
                    add(st, f"{g}|true_pick_neither", r["pred"] == "neither")
                elif c == "true" and ic == "decoy_match":
                    add(st, f"{g}|decoy_pick_original", r["pred"] == "original")
                    add(st, f"{g}|decoy_pick_original_2way", r["pred2"] == "original")
                    add(st, f"{g}|decoy_pick_edited", r["pred"] == "edited")
                elif c == "true" and ic == "decoy_nomatch":
                    add(st, f"{g}|nomatch_neither", r["pred"] == "neither")
                    add(st, f"{g}|nomatch_pick_original", r["pred"] == "original")
                elif c == "blank":
                    add(st, f"{g}|blank_neither", r["pred"] == "neither")
                    add(st, f"{g}|blank_pick_original", r["pred"] == "original")
                elif c == "mirror" and r["family"] in ("effusion_side", "finding_side", "device_side"):
                    add(st, f"{g}|mirror_pick_edited", r["pred"] == "edited")
                    add(st, f"{g}|mirror_pick_edited_2way", r["pred2"] == "edited")
                elif c == "text":
                    add(st, f"{g}|text_pick_original", r["pred"] == "original")
                    add(st, f"{g}|text_pick_original_2way", r["pred2"] == "original")
            else:
                c = r["condition"]
                if c == "true":
                    add(st, f"{g}|acc", r["pred"] == r["gold"])
                    add(st, f"{g}|acc_gold={r['gold']}", r["pred"] == r["gold"])
                elif c == "text":
                    add(st, f"{g}|text_acc", r["pred"] == r["gold"])
                elif c == "mirror":
                    add(st, f"{g}|mirror_acc", r["pred"] == r["gold"])
        if r["task"] == "ab" and r["condition"] == "true" and r["item_condition"] == "true":
            pk = r.get("pair_key") or r["item_id"][:-1]
            pairs[(st, fam, pk)][r["item_id"]] = r["pred"] == "original"
    for (st, fam, pk), d in pairs.items():
        if len(d) == 2:
            for g in ("all_ab", fam, "ab_heldout" if fam in ("device_side", "effusion_size") else "ab_trained_families"):
                add(st, f"{g}|pair_both_orders", all(d.values()))
    return per


def rates(per, studies):
    tot = defaultdict(lambda: [0, 0])
    for s in studies:
        for k, (a, n) in per.get(s, {}).items():
            tot[k][0] += a
            tot[k][1] += n
    out = {k: a / n for k, (a, n) in tot.items() if n}
    # derived
    for k in list(out):
        if k.endswith("|true_pick_original"):
            g = k.split("|")[0]
            if f"{g}|decoy_pick_original" in out:
                out[f"{g}|decoy_drop"] = out[k] - out[f"{g}|decoy_pick_original"]
            if f"{g}|decoy_pick_original_2way" in out:
                out[f"{g}|decoy_drop_2way"] = out[f"{g}|true_pick_original_2way"] - out[f"{g}|decoy_pick_original_2way"]
        if k.startswith(("blind_", "all_blind")) and k.endswith("|acc"):
            g = k.split("|")[0]
            cls = [kk for kk in out if kk.startswith(f"{g}|acc_gold=")]
            if cls:
                out[f"{g}|balanced_acc"] = sum(out[c] for c in cls) / len(cls)
    return out, {k: n for k, (a, n) in tot.items()}


def boot(pers, studies):
    rng = random.Random(SEED)
    pts = [rates(p, studies)[0] for p in pers]
    ns = rates(pers[0], studies)[1]
    samples = [[] for _ in pers]
    diffs = []
    for _ in range(B):
        bs = [rng.choice(studies) for _ in studies]
        rs = [rates(p, bs)[0] for p in pers]
        for i, r in enumerate(rs):
            samples[i].append(r)
        if len(pers) == 2:
            diffs.append({k: rs[1][k] - rs[0][k] for k in rs[0] if k in rs[1]})

    def ci(vals):
        vals = sorted(vals)
        if not vals:
            return None
        return [round(vals[int(0.025 * len(vals))], 4), round(vals[min(len(vals) - 1, int(0.975 * len(vals)))], 4)]
    res = []
    for i, p in enumerate(pts):
        res.append({k: {"rate": round(v, 4), "ci95": ci([s[k] for s in samples[i] if k in s]),
                        "n": ns.get(k, rates(pers[i], studies)[1].get(k))} for k, v in sorted(p.items())})
    out = {"arms": res}
    if len(pers) == 2:
        out["diff"] = {k: {"diff": round(pts[1][k] - pts[0][k], 4), "ci95": ci([d[k] for d in diffs if k in d])}
                       for k in sorted(pts[0]) if k in pts[1]}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", action="append", required=True)
    ap.add_argument("--labels", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--keys", default=None, help="comma list of metric-key substrings to print")
    a = ap.parse_args()
    allrows = [load(p) for p in a.rows]
    studies = sorted({r["study_id"] for rows in allrows for r in rows})
    pers = [unit_metrics(rows) for rows in allrows]
    res = boot(pers, studies)
    res["labels"] = (a.labels or ",".join(Path(p).stem for p in a.rows)).split(",")
    res["n_studies"] = len(studies)
    res["rows_files"] = a.rows
    if a.out:
        Path(a.out).write_text(json.dumps(res, indent=1))
    keys = a.keys.split(",") if a.keys else None
    for k in sorted(res["arms"][0]):
        if keys and not any(x in k for x in keys):
            continue
        line = f"{k:55s}" + "".join(f" | {arm[k]['rate']:.3f} {arm[k]['ci95']} n={arm[k]['n']}" if k in arm else " | -"
                                    for arm in res["arms"])
        if "diff" in res and k in res["diff"]:
            line += f" | d={res['diff'][k]['diff']:+.3f} {res['diff'][k]['ci95']}"
        print(line)


if __name__ == "__main__":
    main()
