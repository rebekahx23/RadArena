"""Laterality fix (Experiment 1) analysis: graded A/B margins per family, side families as the primary metric.

argv: out.json  then groups  SET:MODEL=path[,path...]   (rows from scripts/lat_modal.py / lora_modal.py)
Per A/B pair (pair_key; two orders): margin = logp(original) - logp(edited), averaged over the two orders.
  true margin mT (true images; higher = prefers the true sentence), decoy margin mD (matching decoy), blank mB,
  mirror mM (flipped true images; for side-swap families the edit becomes the matching sentence).
  image dependence = mT - mD;  mirror dependence (side families) = mT - mM;  blank dependence = mT - mB.
Binary: both_orders = original picked in both orders on true images (A-vs-B readout, pred2);
  decoy_both = edited picked in both orders on the decoy; mirror_pick_edited = share of mirror rows picking edited.
Paired model differences per pair: study-cluster bootstrap CI (2,000) and exact sign test (two-sided) on the
per-pair difference; McNemar on both_orders.
"""
import json
import math
import random
import sys
from collections import defaultdict
from pathlib import Path

B = 2000
SEED = 20261206
SIDE = {"finding_side", "effusion_side", "device_side"}
GROUPS = {"side": SIDE, "cardiomegaly": {"cardiomegaly"}, "inserted_finding": {"inserted_finding"},
          "finding_side": {"finding_side"}, "effusion_side": {"effusion_side"}, "device_side": {"device_side"},
          "effusion_size": {"effusion_size"}, "all": None}


def load(paths):
    rows = []
    for p in paths:
        rows += [json.loads(x) for x in Path(p).read_text().splitlines() if x.strip()]
    return rows


def pairs_of(rows):
    """pair_key -> per-pair stats; A/B rows only. True and decoy items have distinct pair keys: link them by
    (study_id, family, original/edited text is not in rows) -> use the item order: decoy pair = true pair + 1."""
    by = defaultdict(lambda: defaultdict(list))
    meta = {}
    for r in rows:
        if r["task"] != "ab":
            continue
        k = r["pair_key"]
        by[k][(r["item_condition"], r["condition"])].append(r)
        meta[k] = (r["study_id"], r["family"], r["item_condition"])
    return by, meta


def margin(r):
    return r["logp"]["original"] - r["logp"]["edited"] if "logp" in r else r["margin"]


def summarize(rows):
    by, meta = pairs_of(rows)
    # link true pair to its decoy pair: same study + family, decoy_match item condition, next key in order
    keys = sorted(by)
    out = {}
    for i, k in enumerate(keys):
        st, fam, ic = meta[k]
        if ic != "true":
            continue
        d = by[k]
        rec = {"study": st, "family": fam}
        tr = d.get(("true", "true"), [])
        if len(tr) != 2:
            continue
        rec["mT"] = sum(map(margin, tr)) / 2
        rec["both"] = int(all(r["pred2"] == "original" for r in tr))
        for cond, key in (("blank", "mB"), ("mirror", "mM"), ("text", "mX")):
            rr = d.get(("true", cond), [])
            if len(rr) == 2:
                rec[key] = sum(map(margin, rr)) / 2
                if cond == "mirror":
                    rec["mirror_edited"] = sum(r["pred2"] == "edited" for r in rr) / 2
                if cond == "blank":
                    rec["blank_neither"] = sum(r["pred"] == "neither" for r in rr) / 2
        if i + 1 < len(keys) and meta[keys[i + 1]][2] == "decoy_match" and meta[keys[i + 1]][:2] == (st, fam):
            dd = by[keys[i + 1]].get(("decoy_match", "true"), [])
            if len(dd) == 2:
                rec["mD"] = sum(map(margin, dd)) / 2
                rec["decoy_both"] = int(all(r["pred2"] == "edited" for r in dd))
        if "mD" in rec:
            rec["img_dep"] = rec["mT"] - rec["mD"]
        if "mM" in rec:
            rec["mirror_dep"] = rec["mT"] - rec["mM"]
        if "mB" in rec:
            rec["blank_dep"] = rec["mT"] - rec["mB"]
        out[k] = rec
    return out


METRICS = ["mT", "mD", "img_dep", "both", "decoy_both", "mirror_dep", "mirror_edited", "blank_dep", "blank_neither"]


def ci(xs):
    xs = sorted(xs)
    return [round(xs[int(0.025 * len(xs))], 4), round(xs[min(len(xs) - 1, int(0.975 * len(xs)))], 4)] if xs else None


def boot_mean(vals_by_study, rng):
    studies = sorted(vals_by_study)
    res = []
    for _ in range(B):
        s = [v for st in (rng.choice(studies) for _ in studies) for v in vals_by_study[st]]
        if s:
            res.append(sum(s) / len(s))
    return ci(res)


def sign_test(d):
    pos, neg = sum(x > 1e-9 for x in d), sum(x < -1e-9 for x in d)
    n = pos + neg
    if n == 0:
        return {"pos": 0, "neg": 0, "p": 1.0}
    k = min(pos, neg)
    return {"pos": pos, "neg": neg, "p": round(min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n), 4)}


def main():
    out_p = sys.argv[1]
    data = defaultdict(dict)  # set -> model -> pair stats
    for g in sys.argv[2:]:
        lhs, paths = g.split("=", 1)
        se, mk = lhs.split(":")
        data[se][mk] = summarize(load(paths.split(",")))
    rng = random.Random(SEED)
    res = {"per": {}, "paired": {}}
    for se, models in data.items():
        for mk, P in models.items():
            for gname, fams in GROUPS.items():
                sel = [r for r in P.values() if fams is None or r["family"] in fams]
                if not sel:
                    continue
                d = {"n_pairs": len(sel)}
                for m in METRICS:
                    v = [r[m] for r in sel if m in r]
                    if not v:
                        continue
                    by = defaultdict(list)
                    for r in sel:
                        if m in r:
                            by[r["study"]].append(r[m])
                    d[m] = round(sum(v) / len(v), 4)
                    d[m + "_n"] = len(v)
                    if m in ("img_dep", "mirror_dep", "both", "mirror_edited", "mT"):
                        d[m + "_ci"] = boot_mean(by, rng)
                res["per"][f"{se}|{mk}|{gname}"] = d
        names = list(models)
        for a in names:
            for b in names:
                if a == b or not (b.startswith("lat") or (a == "base" and b == "m2")):
                    continue
                PA, PB = models[a], models[b]
                common = sorted(set(PA) & set(PB))
                for gname, fams in GROUPS.items():
                    ks = [k for k in common if fams is None or PA[k]["family"] in fams]
                    if not ks:
                        continue
                    rec = {"n_pairs": len(ks)}
                    for m in ("img_dep", "mirror_dep", "mT", "both"):
                        kk = [k for k in ks if m in PA[k] and m in PB[k]]
                        if not kk:
                            continue
                        diffs = [PB[k][m] - PA[k][m] for k in kk]
                        by = defaultdict(list)
                        for k, x in zip(kk, diffs):
                            by[PA[k]["study"]].append(x)
                        rec[m] = {"diff": round(sum(diffs) / len(diffs), 4), "ci": boot_mean(by, rng), "n": len(kk)}
                        if m == "both":
                            n10 = sum(1 for k in kk if PA[k]["both"] and not PB[k]["both"])
                            n01 = sum(1 for k in kk if PB[k]["both"] and not PA[k]["both"])
                            n = n10 + n01
                            p = 1.0 if n == 0 else min(1.0, 2 * sum(math.comb(n, i) for i in range(min(n10, n01) + 1)) / 2 ** n)
                            rec[m]["mcnemar"] = {"a_only": n10, "b_only": n01, "p": round(p, 4)}
                        else:
                            rec[m]["sign_test"] = sign_test(diffs)
                    res["paired"][f"{se}|{b}-{a}|{gname}"] = rec
    Path(out_p).write_text(json.dumps(res, indent=1))
    for k, v in res["per"].items():
        if k.split("|")[2] in ("side", "cardiomegaly", "inserted_finding", "all", "finding_side", "effusion_side", "device_side"):
            print(k, {m: v.get(m) for m in ("n_pairs", "img_dep", "img_dep_ci", "both", "mirror_dep", "mirror_edited", "blank_neither")})
    for k, v in res["paired"].items():
        print(k, v)


if __name__ == "__main__":
    main()
