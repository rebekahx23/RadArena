"""Graded paired margins: arena v3 dev_frozen decoy gap / text-balanced (c0,c1,c1both) and W3 LoRA base vs m2 on dev_select."""
import json, math, random, sys, collections
import numpy as np
from statistics import NormalDist
ROOT = __import__("os").environ.get("RADARENA_ROOT", ".")
K = NormalDist().inv_cdf(0.975) + NormalDist().inv_cdf(0.8)
out = {}

def boot_se(units, fn, B=2000, seed=1):
    """units: dict cluster->list of values (tuples); fn(list)->stat. cluster bootstrap SE."""
    r = random.Random(seed); keys = sorted(units); vals = []
    for _ in range(B):
        s = [x for k in (r.choice(keys) for _ in keys) for x in units[k]]
        vals.append(fn(s))
    return float(np.std(vals, ddof=1))

def mde_block(d, clusters):
    d = np.asarray(d, float); n = len(d)
    units = collections.defaultdict(list)
    for x, c in zip(d, clusters):
        units[c].append(x)
    se = boot_se(units, lambda s: float(np.mean(s)))
    sd = float(d.std(ddof=1))
    return {"n": n, "n_clusters": len(units), "mean_diff": float(d.mean()), "sd_diff": sd, "se_cluster": se,
            "mde80": K * se, "mde80_in_sd_units_of_diff": K * se / sd if sd else None,
            "t_stat": float(d.mean() / se) if se else None,
            "mde80_projected": {m: K * se * math.sqrt(n / m) for m in (100, 200, 300, 500)}}

# ---------------------------------------------------------------- arena v3
def headline_visible(v):
    if not v or v.get("label_noise_suspect"):
        return False
    ind = v.get("independent")
    if ind:
        return ind.get("status") == "visible"
    return v.get("status") == "visible" and v.get("shares_admission_model") is False

items = {}
for l in open(f"{ROOT}/runs/arena-v3/pools/dev_frozen.visibility.jsonl"):
    r = json.loads(l)
    items[r["item_id"]] = dict(study=str(r["study_id"]), vis=headline_visible(r.get("visibility") or {}),
                               tb=bool((r.get("admission") or {}).get("text_balanced")))
M = collections.defaultdict(dict)
for ck in ("c0", "c1", "c1both"):
    for l in open(f"{ROOT}/runs/arena-v3/scores/{ck}.jsonl"):
        r = json.loads(l)
        M[(ck, r["image_mode"])][r["item_id"]] = r["margin"]
ar = {}
for subset, sel in (("all", lambda i: True), ("text_balanced", lambda i: items[i]["tb"]), ("headline_visible", lambda i: items[i]["vis"])):
    ids = [i for i in items if sel(i) and all(i in M[(ck, mo)] for ck in ("c0", "c1", "c1both") for mo in ("true", "decoy"))]
    cl = [items[i]["study"] for i in ids]
    blk = {"n": len(ids)}
    sd = {}
    for ck in ("c0", "c1", "c1both"):
        t = np.array([M[(ck, "true")][i] for i in ids]); dcy = np.array([M[(ck, "decoy")][i] for i in ids])
        sd[ck] = float(np.std(np.concatenate([t, -t]))) or 1.0
        g = (t - dcy) / sd[ck]
        blk[f"{ck}_decoy_gap_std"] = float(g.mean())
        blk[f"{ck}_pair_true_gt_decoy"] = float((t > dcy).mean())
        blk[f"{ck}_true_margin_std"] = float((t / sd[ck]).mean())
    for x, y in (("c0", "c1"), ("c0", "c1both"), ("c1", "c1both")):
        gx = (np.array([M[(x, "true")][i] for i in ids]) - np.array([M[(x, "decoy")][i] for i in ids])) / sd[x]
        gy = (np.array([M[(y, "true")][i] for i in ids]) - np.array([M[(y, "decoy")][i] for i in ids])) / sd[y]
        tx = np.array([M[(x, "true")][i] for i in ids]) / sd[x]; ty = np.array([M[(y, "true")][i] for i in ids]) / sd[y]
        blk[f"{y}-{x}"] = {"decoy_gap_std": mde_block(gy - gx, cl), "true_margin_std": mde_block(ty - tx, cl)}
    ar[subset] = blk
out["arena_v3_dev_frozen_graded"] = ar

# ---------------------------------------------------------------- W3 LoRA base vs m2 (dev_select)
def lora_pairs(path):
    R = [json.loads(l) for l in open(path)]
    P = collections.defaultdict(lambda: collections.defaultdict(list))
    fam, study = {}, {}
    for r in R:
        if r["task"] != "ab":
            continue
        lp = r["logp"]
        m = lp["original"] - lp["edited"]
        key = (r["condition"], r["item_condition"])
        P[r["pair_key"]][key].append(m)
        fam[r["pair_key"]] = r["family"]; study[r["pair_key"]] = r["study_id"]
    P = {k: {kk: float(np.mean(v)) for kk, v in d.items()} for k, d in P.items()}
    # decoy_match rows carry their own pair_key: link them to the true pair of the same study + family
    byk = collections.defaultdict(lambda: collections.defaultdict(list))
    for k, d in P.items():
        for kk in d:
            byk[(study[k], fam[k])][kk].append(k)
    for (s_, f_), d in byk.items():
        tk, dk = d.get(("true", "true"), []), d.get(("true", "decoy_match"), [])
        if len(tk) == 1 and len(dk) == 1:
            P[tk[0]][("true", "decoy_match")] = P[dk[0]][("true", "decoy_match")]
    return P, fam, study

base, fam, study = lora_pairs(f"{ROOT}/runs/lora-blue-2026-12-06/out/m1/eval_base_dev_select.jsonl")
m2, _, _ = lora_pairs(f"{ROOT}/runs/lora-blue-2026-12-06/out/m2/eval_lr3e-4_epoch1.jsonl")
lo = {"note": "dev_select was used to pick m2 (lr/epoch), so m2-base here is optimistic; used for variance only."}
T, D, X = ("true", "true"), ("true", "decoy_match"), ("text", "true")
for name, need, f in (("true_margin", (T,), lambda p: p[T]),
                      ("image_dependence_true_minus_decoy", (T, D), lambda p: p[T] - p[D]),
                      ("image_gain_true_minus_text", (T, X), lambda p: p[T] - p[X])):
    ks = [k for k in base if k in m2 and all(c in base[k] and c in m2[k] for c in need)]
    d = [f(m2[k]) - f(base[k]) for k in ks]
    lo[name] = mde_block(d, [study[k] for k in ks])
    lo[name]["base_mean"] = float(np.mean([f(base[k]) for k in ks])); lo[name]["m2_mean"] = float(np.mean([f(m2[k]) for k in ks]))
out["lora_w3_dev_select_graded"] = lo
json.dump(out, open(sys.argv[1], "w"), indent=1)
for k, v in ar.items():
    print("arena", k, v["n"], {kk: round(vv, 3) for kk, vv in v.items() if not isinstance(vv, dict) and kk != "n"})
    for p in ("c1-c0", "c1both-c0"):
        for mtr in ("decoy_gap_std", "true_margin_std"):
            b = v[p][mtr]; print("   ", p, mtr, "diff", round(b["mean_diff"], 3), "se", round(b["se_cluster"], 3), "mde", round(b["mde80"], 3))
for k, v in lo.items():
    if isinstance(v, dict):
        print("lora", k, v["n"], "base", round(v["base_mean"], 3), "m2", round(v["m2_mean"], 3), "diff", round(v["mean_diff"], 3), "sd", round(v["sd_diff"], 3), "mde", round(v["mde80"], 3), {m: round(x, 3) for m, x in v["mde80_projected"].items()})
