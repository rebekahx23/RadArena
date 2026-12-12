"""Eval v5 results: R5 c0 vs c_last (binary, paired, + pooled with eval v4 repeat 1), W3 LoRA base vs m2 and arena v3 c0
(graded margins). Light stats only. Usage: python3 analyze_v5.py OUT.json"""
import json, math, random, sys, collections
from math import comb
from pathlib import Path
import numpy as np
from statistics import NormalDist

ROOT = Path(__import__("os").environ.get("RADARENA_ROOT", "."))
D = ROOT / "runs/eval-v5-score-2026-12-06"
K = NormalDist().inv_cdf(0.975) + NormalDist().inv_cdf(0.8)
out = {}


def exact_mcnemar(b, c):
    n = b + c
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n)


def boot(units, fn, B=2000, seed=20261206):
    r = random.Random(seed); keys = sorted(units); v = []
    for _ in range(B):
        s = [x for k in (r.choice(keys) for _ in keys) for x in units[k]]
        v.append(fn(s))
    return float(np.std(v, ddof=1)), [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]


def outcome(r):
    v = r.get("verdict") or {}
    lab = r["private_label"]
    ch = set(lab.get("changed_sentence_ids") or [])
    dec = v.get("decision") == "error"
    return int(dec and any(f.get("sentence_id") in ch for f in (v.get("findings") or []))), int(dec)


def r5_block(path, a_arm, b_arm, repeat=1):
    U = collections.defaultdict(dict)
    for line in open(path):
        r = json.loads(line)
        if r.get("status") != "ok" or r.get("image_condition", "true") != "true" or r["repeat"] != repeat:
            continue
        if not r["private_label"].get("has_error"):
            continue
        U[r["arm"]][r["case_id"]] = (outcome(r), r["study_id"])
    A, B = U.get(a_arm, {}), U.get(b_arm, {})
    ids = sorted(set(A) & set(B))
    return [(A[i][0][0], B[i][0][0], A[i][1]) for i in ids], {a_arm: len(A), b_arm: len(B)}


def summarize_pairs(pairs):
    n = len(pairs)
    if not n:
        return {"n": 0}
    a = sum(p[0] for p in pairs); b = sum(p[1] for p in pairs)
    b_only = sum(1 for p in pairs if p[1] and not p[0]); a_only = sum(1 for p in pairs if p[0] and not p[1])
    units = collections.defaultdict(list)
    for p in pairs:
        units[p[2]].append(p[1] - p[0])
    se, ci = boot(units, lambda s: float(np.mean(s)))
    return {"n": n, "c0_hits": a, "final_hits": b, "c0_rate": a / n, "final_rate": b / n, "diff": (b - a) / n,
            "final_only": b_only, "c0_only": a_only, "exact_mcnemar_p": exact_mcnemar(b_only, a_only),
            "study_bootstrap_ci95": ci, "se": se}


p5 = ROOT / "runs/eval-v5-r5-2026-12-06/predictions.jsonl"
if p5.exists():
    v5, counts = r5_block(p5, "r5_c0", "r5_arena_gym_clast")
    v4, _ = r5_block(ROOT / "runs/eval-v4-r5-2026-12-06/combined/predictions.jsonl", "gemini_original_k4", "r5_arena_gym")
    out["r5_eval_v5"] = dict(summarize_pairs(v5), rows_per_arm=counts)
    out["r5_eval_v4_r1"] = summarize_pairs(v4)
    out["r5_pooled_v4_v5"] = summarize_pairs(v4 + [(a, b, "v5-" + s) for a, b, s in v5])
    for k in ("r5_eval_v5", "r5_eval_v4_r1", "r5_pooled_v4_v5"):
        print(k, {x: (round(y, 3) if isinstance(y, float) else y) for x, y in out[k].items()})


def graded(d, clusters):
    d = np.asarray(d, float)
    units = collections.defaultdict(list)
    for x, c in zip(d, clusters):
        units[c].append(x)
    se, ci = boot(units, lambda s: float(np.mean(s)))
    return {"n": len(d), "n_studies": len(units), "mean_diff": float(d.mean()), "sd_diff": float(d.std(ddof=1)),
            "se": se, "ci95": ci, "t": float(d.mean() / se) if se else None, "mde80": K * se}


def lora_rows(path):
    P = collections.defaultdict(lambda: collections.defaultdict(list))
    meta = {}
    acc = collections.defaultdict(list)
    for line in open(path):
        r = json.loads(line)
        lp = r["logp"]
        P[r["pair_key"]][r["condition"]].append(lp["original"] - lp["edited"])
        meta[r["pair_key"]] = (r["study_id"], r["family"], r["item_condition"])
        if r["condition"] == "true":
            acc[r["pair_key"]].append(r.get("pred2"))
    return {k: {c: float(np.mean(v)) for c, v in d.items()} for k, d in P.items()}, meta, acc


lb, lm = D / "lora/eval_base_eval_v5.jsonl", D / "lora/eval_m2_eval_v5.jsonl"
if lb.exists() and lm.exists():
    B_, meta, accB = lora_rows(lb)
    M_, _, accM = lora_rows(lm)
    trues = sorted(k for k in B_ if meta[k][2] == "true")
    res = {}
    for name, f in (("true_margin", lambda P, k: P[k]["true"]),
                    ("image_dependence_true_minus_decoy", lambda P, k: P[k]["true"] - P[f"ev5{int(k[3:]) + 1:04d}"]["true"]),
                    ("image_gain_true_minus_text", lambda P, k: P[k]["true"] - P[k]["text"]),
                    ("decoy_margin", lambda P, k: P[f"ev5{int(k[3:]) + 1:04d}"]["true"])):
        res[name] = graded([f(M_, k) - f(B_, k) for k in trues], [meta[k][0] for k in trues])
        res[name]["base_mean"] = float(np.mean([f(B_, k) for k in trues]))
        res[name]["m2_mean"] = float(np.mean([f(M_, k) for k in trues]))
    # binary: picks original in both orders on the true film; picks edited in both orders on the decoy
    def both(acc, k, want):
        return int(all(x == want for x in acc[k]) and len(acc[k]) == 2)
    pb = [(both(accB, k, "original"), both(accM, k, "original"), meta[k][0]) for k in trues]
    res["binary_true_both_orders"] = summarize_pairs(pb)
    pd_ = [(both(accB, f"ev5{int(k[3:]) + 1:04d}", "edited"), both(accM, f"ev5{int(k[3:]) + 1:04d}", "edited"), meta[k][0]) for k in trues]
    res["binary_decoy_picks_edited_both_orders"] = summarize_pairs(pd_)
    fam = collections.defaultdict(list)
    for k in trues:
        fam[meta[k][1]].append((M_[k]["true"] - M_[f"ev5{int(k[3:]) + 1:04d}"]["true"]) - (B_[k]["true"] - B_[f"ev5{int(k[3:]) + 1:04d}"]["true"]))
    res["image_dependence_diff_by_family"] = {f: {"n": len(v), "mean": float(np.mean(v))} for f, v in fam.items()}
    out["lora_eval_v5"] = res
    for k, v in res.items():
        print("lora", k, {x: (round(y, 3) if isinstance(y, float) else y) for x, y in v.items() if not isinstance(y, (list, dict))})

ac = D / "arena_c0/scores.jsonl"
if ac.exists():
    rows = [json.loads(l) for l in open(ac)]
    t = np.array([r["c0_true"] for r in rows]); d = np.array([r["c0_decoy"] for r in rows])
    sd = float(np.std(np.concatenate([t, -t]))) or 1.0
    units = collections.defaultdict(list)
    for r in rows:
        units[r["study_id"]].append((r["c0_true"] - r["c0_decoy"]) / sd)
    se, ci = boot(units, lambda s: float(np.mean(s)))
    out["arena_c0_eval_v5"] = {"n": len(rows), "acc_true_margin_gt0": float((t > 0).mean()),
                               "decoy_edited_wins": float((d < 0).mean()), "pair_true_gt_decoy": float((t > d).mean()),
                               "decoy_gap_std": float(((t - d) / sd).mean()), "decoy_gap_std_se": se, "decoy_gap_std_ci95": ci,
                               "single_ckpt_mde80_decoy_gap_std": K * se,
                               "by_family": {f: {"n": sum(r["family"] == f for r in rows),
                                                 "acc_true": float(np.mean([r["c0_true"] > 0 for r in rows if r["family"] == f])),
                                                 "pair_true_gt_decoy": float(np.mean([r["c0_true"] > r["c0_decoy"] for r in rows if r["family"] == f]))}
                                             for f in sorted({r["family"] for r in rows})}}
    print("arena_c0", {x: (round(y, 3) if isinstance(y, float) else y) for x, y in out["arena_c0_eval_v5"].items() if not isinstance(y, (dict, list))})
json.dump(out, open(sys.argv[1], "w"), indent=1)
