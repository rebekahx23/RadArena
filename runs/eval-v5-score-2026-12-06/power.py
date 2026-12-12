"""Power analysis for eval v4 (binary catches / false alarms) and arena v3 dev_frozen (graded margins).
Light stats only. Writes JSON to argv[1]."""
import json, math, random, sys, collections
from statistics import NormalDist
import numpy as np

ROOT = __import__("os").environ.get("RADARENA_ROOT", ".")
Z = NormalDist()
ZA, ZB = Z.inv_cdf(0.975), Z.inv_cdf(0.80)
rng = np.random.default_rng(20261206)
out = {"alpha": 0.05, "power": 0.80, "two_sided": True}

# ------------------------------------------------------------ eval v4 per-unit outcomes
rows = [json.loads(l) for l in open(f"{ROOT}/runs/eval-v4-r5-2026-12-06/combined/predictions.jsonl")]

def outcome(r):
    v = r.get("verdict") or {}
    lab = r["private_label"]
    dec = v.get("decision") == "error"
    if lab.get("has_error"):
        ch = set(lab.get("changed_sentence_ids") or [])
        hit = any(f.get("sentence_id") in ch for f in (v.get("findings") or []))
        return "attack", int(dec and hit)
    return "control", int(dec)

U = collections.defaultdict(dict)  # (arm, repeat) -> case -> (kind, y)
for r in rows:
    if r.get("status") != "ok" or r.get("image_condition") != "true":
        continue
    U[(r["arm"], r["repeat"])][r["case_id"]] = outcome(r)

def paired(a, b, kind):
    A, B = U[a], U[b]
    ids = [i for i in A if i in B and A[i][0] == kind]
    n10 = sum(1 for i in ids if B[i][1] == 1 and A[i][1] == 0)
    n01 = sum(1 for i in ids if B[i][1] == 0 and A[i][1] == 1)
    return dict(n=len(ids), rate_a=sum(A[i][1] for i in ids) / len(ids), rate_b=sum(B[i][1] for i in ids) / len(ids),
                b_only=n10, a_only=n01, discordance=(n10 + n01) / len(ids))

emp = {}
emp["repeat_gemini_original_r1_vs_r2"] = {k: paired(("gemini_original", 1), ("gemini_original", 2), k) for k in ("attack", "control")}
for arm in ("r5_arena_only", "r5_gym_only", "r5_arena_gym"):
    emp[f"{arm}_vs_c0"] = {k: paired(("gemini_original_k4", 1), (arm, 1), k) for k in ("attack", "control")}
emp["c0_vs_gemini_original"] = {k: paired(("gemini_original", 1), ("gemini_original_k4", 1), k) for k in ("attack", "control")}
out["eval_v4_empirical"] = emp

# ------------------------------------------------------------ analytic McNemar MDE
def mcnemar_mde(n, psi0, cond=False):
    """Smallest delta (= p10 - p01) with 80% power. cond=False: discordance grows with delta, psi = psi0 + delta
    (noise discordance psi0 split evenly, improvement adds one-way discordant pairs)."""
    for d100 in range(1, 1001):
        d = d100 / 1000
        psi = psi0 if cond else psi0 + d
        if d * d >= psi:
            continue
        if math.sqrt(n) * d >= ZA * math.sqrt(psi) + ZB * math.sqrt(psi - d * d):
            return d
    return None

# ------------------------------------------------------------ Monte Carlo: beta-Bernoulli item model, k repeats
def beta_conc(m, disc):
    """Concentration c of Beta(mean m) so that two calls disagree with prob disc: disc = 2 m(1-m) c/(c+1)... inverted:
    E[p(1-p)] = m(1-m) * c/(c+1)."""
    q = disc / (2 * m * (1 - m))
    q = min(max(q, 1e-3), 0.999)
    return q / (1 - q)

def exact_mcnemar_p(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    from math import comb
    p = sum(comb(n, i) for i in range(0, k + 1)) / 2 ** n
    return min(1.0, 2 * p)

def sim_power(n, m, disc, delta, k=1, sims=1500):
    c = beta_conc(m, disc)
    a, b = m * c, (1 - m) * c
    hits = 0
    for _ in range(sims):
        p = rng.beta(a, b, n)
        # improvement: convert a fraction of misses into catches, same for every item (mean rises by delta)
        p2 = np.clip(p + delta * (1 - p) / (1 - m), 0, 1)
        ya = rng.binomial(k, p) / k
        yb = rng.binomial(k, p2) / k
        if k == 1:
            bb = int(((yb == 1) & (ya == 0)).sum()); cc = int(((yb == 0) & (ya == 1)).sum())
            sig = exact_mcnemar_p(bb, cc) < 0.05 and bb > cc
        else:
            d = yb - ya
            sd = d.std(ddof=1)
            sig = sd > 0 and d.mean() / (sd / math.sqrt(n)) > ZA
        hits += sig
    return hits / sims

def sim_mde(n, m, disc, k=1, step=0.01):
    lo = step
    d = lo
    while d < (1 - m) - 1e-9:
        if sim_power(n, m, disc, d, k) >= 0.8:
            return round(d, 3)
        d += step
    return None

rep = emp["repeat_gemini_original_r1_vs_r2"]
psi_att = rep["attack"]["discordance"]   # 25 attacks
psi_ctl = rep["control"]["discordance"]  # 21 controls
psi_all = 0.13
m_att, m_ctl = 24 / 34, 6 / 34

mde = {"inputs": {"repeat_discordance_attack": psi_att, "repeat_discordance_control": psi_ctl,
                  "repeat_decision_change_all": psi_all, "c0_catch_rate": m_att, "c0_fa_rate": m_ctl,
                  "observed_ckpt_discordance_attack": [emp[f"{a}_vs_c0"]["attack"]["discordance"] for a in ("r5_arena_only", "r5_gym_only", "r5_arena_gym")]}}
ns = [34, 68, 100, 150, 200, 300, 500]
for kind, m, psi in (("catches", m_att, max(psi_att, psi_all)), ("false_alarms", m_ctl, max(psi_ctl, psi_all))):
    tab = {}
    for n in ns:
        tab[n] = {"analytic_mcnemar_k1": mcnemar_mde(n, psi),
                  "analytic_mcnemar_k1_conditional_psi": mcnemar_mde(n, psi, cond=True),
                  "sim_k1": sim_mde(n, m, psi, 1) if kind == "catches" else sim_mde(n, 1 - m, psi, 1),
                  "sim_k3": sim_mde(n, m, psi, 3) if kind == "catches" else sim_mde(n, 1 - m, psi, 3)}
        print(kind, n, tab[n], flush=True)
    mde[kind] = {"psi0_used": psi, "by_n": tab}
# required n for the observed and target effects (catches)
need = {}
for delta in (0.03, 0.05, 0.10, 0.15):
    rq = {}
    for k in (1, 3):
        n_ok = None
        for n in (34, 50, 68, 100, 150, 200, 300, 400, 600, 800, 1200, 2000):
            if sim_power(n, m_att, max(psi_att, psi_all), delta, k, sims=800) >= 0.8:
                n_ok = n; break
        rq[f"k{k}"] = n_ok
    need[str(delta)] = rq
    print("need", delta, rq, flush=True)
mde["catches_required_attacks_n"] = need
out["eval_v4_mde"] = mde

# ------------------------------------------------------------ arena v3 dev_frozen
def auc(pos, neg):
    pos = np.asarray(pos, float); neg = np.asarray(neg, float)
    allv = np.concatenate([pos, neg]); order = allv.argsort(kind="mergesort")
    ranks = np.empty(len(allv)); sv = allv[order]; i = 0
    while i < len(sv):
        j = i
        while j + 1 < len(sv) and sv[j + 1] == sv[i]:
            j += 1
        ranks[order[i:j + 1]] = (i + j) / 2 + 1; i = j + 1
    return float((ranks[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))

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
                               tb=bool((r.get("admission") or {}).get("text_balanced")), family=r["family"])
M = {}
for ck in ("c0", "c1", "c1both"):
    M[ck] = {}
    for l in open(f"{ROOT}/runs/arena-v3/scores/{ck}.jsonl"):
        r = json.loads(l)
        if r["image_mode"] == "true":
            M[ck][r["item_id"]] = r["margin"]

def arena_block(ids, label):
    blk = {"n": len(ids), "n_studies": len({items[i]["study"] for i in ids})}
    by_s = collections.defaultdict(list)
    for i in ids:
        by_s[items[i]["study"]].append(i)
    studies = sorted(by_s)
    for ck in M:
        m = np.array([M[ck][i] for i in ids]); blk[f"auc_{ck}"] = auc(m, -m); blk[f"acc_{ck}"] = float((m > 0).mean())
    # single-checkpoint AUC SE (study bootstrap), paired delta-AUC SE for each pair, standardized paired margin diff
    B = 1000; r2 = random.Random(7)
    boots = collections.defaultdict(list)
    sd = {ck: float(np.std(np.concatenate([np.array([M[ck][i] for i in ids]), -np.array([M[ck][i] for i in ids])]))) for ck in M}
    for _ in range(B):
        s = [i for st in (r2.choice(studies) for _ in studies) for i in by_s[st]]
        a = {ck: np.array([M[ck][i] for i in s]) for ck in M}
        au = {ck: auc(a[ck], -a[ck]) for ck in M}
        for ck in M:
            boots[f"auc_{ck}"].append(au[ck])
        for x, y in (("c0", "c1"), ("c0", "c1both"), ("c1", "c1both")):
            boots[f"dauc_{y}-{x}"].append(au[y] - au[x])
            boots[f"dstd_{y}-{x}"].append(float((a[y] / sd[y] - a[x] / sd[x]).mean()))
            boots[f"dacc_{y}-{x}"].append(float((a[y] > 0).mean() - (a[x] > 0).mean()))
    se = {k: float(np.std(v, ddof=1)) for k, v in boots.items()}
    blk["se_study_bootstrap"] = se
    blk["mde_80"] = {k: (ZA + ZB) * v for k, v in se.items()}
    for x, y in (("c0", "c1"), ("c0", "c1both"), ("c1", "c1both")):
        a = np.array([M[x][i] for i in ids]); b = np.array([M[y][i] for i in ids])
        blk[f"obs_{y}-{x}"] = {"dauc": auc(b, -b) - auc(a, -a), "dstd_mean_margin": float((b / sd[y] - a / sd[x]).mean()),
                               "dacc": float((b > 0).mean() - (a > 0).mean()),
                               "corr_margins": float(np.corrcoef(a, b)[0, 1]),
                               "acc_discordance": float(((a > 0) != (b > 0)).mean())}
    return blk

all_ids = [i for i in items if all(i in M[ck] for ck in M)]
ar = {"note": "Margins from logprob scoring with thinking off are deterministic given model/input: no repeat-noise term (none measured).",
      "all": arena_block(all_ids, "all"),
      "headline_visible": arena_block([i for i in all_ids if items[i]["vis"]], "vis"),
      "text_balanced": arena_block([i for i in all_ids if items[i]["tb"]], "tb"),
      "text_balanced_and_visible": arena_block([i for i in all_ids if items[i]["tb"] and items[i]["vis"]], "tbv")}
out["arena_v3_dev_frozen"] = ar
for k, v in ar.items():
    if isinstance(v, dict):
        print(k, v["n"], {kk: round(vv, 3) for kk, vv in v["mde_80"].items()}, flush=True)
json.dump(out, open(sys.argv[1], "w"), indent=1, default=str)
