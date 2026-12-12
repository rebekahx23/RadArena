"""Sentence scan analysis (runs in a Modal CPU container via scripts/scan_modal.py::analyze).

argv: cases.jsonl out.json scan_<model>.jsonl [...]
Scores per sentence s (lower = more suspicious; trivial fragments are never ranked):
  T_mean   = lp_true / n                       (true-image likelihood alone, reference)
  B_mean   = lp_blank / n                      (image-free text prior, reference)
  IA_sum   = lp_true - lp_blank                (image-attributable log-prob)
  IA_mean  = (lp_true - lp_blank) / n
  CON_sum  = min over rule variants v of (lp_true(s) - lp_true(v)) - (lp_blank(s) - lp_blank(v)); 0 if no variant
  CON_mean = same with per-token means
  CON0_sum / CON0_mean = without the blank correction: min_v lp_true(s) - lp_true(v)
Metrics per set: top1 (edited sentence ranked lowest), top2, random-ranking expectation, report-level AUC
(attack report's minimum sentence score below a control report's). Settings are chosen on the dev set only:
IA family {IA_sum, IA_mean}, contrastive family {CON_sum, CON_mean, CON0_sum, CON0_mean}; rule = dev top1,
tiebreak dev AUC. Bootstrap over cases (2,000; attacks and controls resampled separately); paired model
differences use the same resamples; exact McNemar for paired top1.
"""
import json
import math
import random
import sys
from collections import defaultdict
from pathlib import Path

B = 2000
SEED = 20261206
METHODS = ["T_mean", "B_mean", "IA_sum", "IA_mean", "CON_sum", "CON_mean", "CON0_sum", "CON0_mean", "CONB_sum", "CONB_mean"]
FAMS = {"IA": ["IA_sum", "IA_mean"], "CON": ["CON_sum", "CON_mean", "CON0_sum", "CON0_mean"]}


def load(p):
    return [json.loads(x) for x in Path(p).read_text().splitlines() if x.strip()]


def sent_scores(lp_rows):
    per = defaultdict(lambda: {"vars": []})
    for sid, vi, t, b, n in lp_rows:
        if vi < 0:
            per[sid].update(T=t, B=b, n=n)
        else:
            per[sid]["vars"].append((t, b, n))
    out = {}
    for sid, d in per.items():
        T, Bk, n = d["T"], d["B"], d["n"]
        sc = {"T_mean": T / n, "B_mean": Bk / n, "IA_sum": T - Bk, "IA_mean": (T - Bk) / n}
        if d["vars"]:
            sc["CON_sum"] = min((T - t) - (Bk - b) for t, b, m in d["vars"])
            sc["CON_mean"] = min((T / n - t / m) - (Bk / n - b / m) for t, b, m in d["vars"])
            sc["CON0_sum"] = min(T - t for t, b, m in d["vars"])
            sc["CON0_mean"] = min(T / n - t / m for t, b, m in d["vars"])
            sc["CONB_sum"] = min(Bk - b for t, b, m in d["vars"])  # same contrast on gray images: text prior only
            sc["CONB_mean"] = min(Bk / n - b / m for t, b, m in d["vars"])
        else:
            sc.update(CON_sum=0.0, CON_mean=0.0, CON0_sum=0.0, CON0_mean=0.0, CONB_sum=0.0, CONB_mean=0.0)
        out[sid] = sc
    return out


def case_stats(case, sc, method):
    rank = [s["id"] for s in case["sentences"] if s["rank"] and s["id"] in sc]
    vals = sorted(rank, key=lambda i: sc[i][method])
    st = {"min": sc[vals[0]][method] if vals else 0.0, "flag": vals[0] if vals else None}
    if case["is_attack"]:
        ed = set(case["edited_ids"]) & set(rank)
        m, k = len(rank), len(ed)
        st["top1"] = int(bool(vals) and vals[0] in ed)
        st["top2"] = int(any(v in ed for v in vals[:2]))
        st["rand1"] = k / m if m else 0
        st["rand2"] = (1 - (math.comb(m - k, 2) / math.comb(m, 2))) if m >= 2 else st["rand1"]
        st["best_rank"] = min((vals.index(e) + 1 for e in ed), default=None)
        withv = [s["id"] for s in case["sentences"] if s["rank"] and s["id"] in sc and s["variants"]]
        kv = len(ed & set(withv))
        st["rand1_var"] = kv / len(withv) if withv else st["rand1"]  # random pick among sentences that have a variant
        st["m"] = m
    return st


def auc(att, ctl):
    """P(attack min < control min) + 0.5 ties, via midranks (Mann-Whitney)."""
    if not att or not ctl:
        return None
    allv = sorted([(-a, 0) for a in att] + [(-c, 1) for c in ctl])
    ranks, i = {}, 0
    rk = [0.0] * len(allv)
    while i < len(allv):
        j = i
        while j + 1 < len(allv) and allv[j + 1][0] == allv[i][0]:
            j += 1
        for k in range(i, j + 1):
            rk[k] = (i + j) / 2 + 1
        i = j + 1
    ra = sum(r for r, (v, g) in zip(rk, allv) if g == 0)
    na, nc = len(att), len(ctl)
    return (ra - na * (na + 1) / 2) / (na * nc)


def metrics(stats_att, stats_ctl):
    n = len(stats_att)
    return {"n_attacks": n, "n_controls": len(stats_ctl),
            "top1": sum(s["top1"] for s in stats_att) / n, "top2": sum(s["top2"] for s in stats_att) / n,
            "top1_k": sum(s["top1"] for s in stats_att), "top2_k": sum(s["top2"] for s in stats_att),
            "rand_top1": sum(s["rand1"] for s in stats_att) / n, "rand_top2": sum(s["rand2"] for s in stats_att) / n,
            "rand_top1_among_variant_sentences": sum(s["rand1_var"] for s in stats_att) / n,
            "auc": auc([s["min"] for s in stats_att], [s["min"] for s in stats_ctl])}


def ci(xs):
    xs = sorted(x for x in xs if x is not None)
    if not xs:
        return None
    return [round(xs[int(0.025 * len(xs))], 4), round(xs[min(len(xs) - 1, int(0.975 * len(xs)))], 4)]


def mcnemar(a, b):
    n01 = sum(1 for x, y in zip(a, b) if x == 0 and y == 1)
    n10 = sum(1 for x, y in zip(a, b) if x == 1 and y == 0)
    n = n01 + n10
    if n == 0:
        return {"b_only": n01, "a_only": n10, "p": 1.0}
    k = min(n01, n10)
    p = min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)
    return {"a_only": n10, "b_only": n01, "p": round(p, 4)}


def main():
    cases_p, out_p, files = sys.argv[1], sys.argv[2], sys.argv[3:]
    cases = {c["case_id"]: c for c in load(cases_p)}
    scores = {}  # model -> case_id -> sid -> method -> score
    for f in files:
        for r in load(f):
            scores.setdefault(r["model"], {})[r["case_id"]] = sent_scores(r["lp"])
    models = list(scores)
    sets = [se for se in ("dev", "ev4", "ev5", "ev4d", "ev5d") if any(c["set"] == se and any(cid in scores[m] for m in models) for cid, c in cases.items())]
    res = {"models": models, "methods": METHODS, "per": {}, "selected": {}, "paired": {}, "per_family": {}}
    st = {}  # (model, method, set) -> (att stats list, ctl stats list, att case ids)
    for mk in models:
        for me in METHODS:
            for se in sets:
                ids = [cid for cid, c in cases.items() if c["set"] == se and cid in scores[mk]]
                if not ids:
                    continue
                att = [(cid, case_stats(cases[cid], scores[mk][cid], me)) for cid in ids if cases[cid]["is_attack"]]
                ctl = [case_stats(cases[cid], scores[mk][cid], me) for cid in ids if not cases[cid]["is_attack"]]
                st[(mk, me, se)] = ([s for _, s in att], ctl, [cid for cid, _ in att])
                res["per"][f"{mk}|{me}|{se}"] = metrics(st[(mk, me, se)][0], ctl)
    # dev selection per model and method family
    FIXED = {"IA": "IA_sum", "CON": "CON0_sum"}  # m2's dev choices; used for models scanned without dev
    res["selection_note"] = {}
    for mk in models:
        for fam, ms in FAMS.items():
            if f"{mk}|IA_sum|dev" not in res["per"]:
                res["selected"][f"{mk}|{fam}"] = FIXED[fam]
                res["selection_note"][mk] = "no dev scan: fixed to the dev-selected W3 m2 variants (IA_sum, CON0_sum)"
                continue
            best = max(ms, key=lambda m: (res["per"][f"{mk}|{m}|dev"]["top1"], res["per"][f"{mk}|{m}|dev"]["auc"] or 0))
            res["selected"][f"{mk}|{fam}"] = best
    rng = random.Random(SEED)
    # bootstrap CIs for selected methods and the references
    boot = {}
    for se in sets:
        mods = [mk for mk in models if (mk, "IA_sum", se) in st]
        na = len(st[(mods[0], "IA_sum", se)][0])
        nc = len(st[(mods[0], "IA_sum", se)][1])
        draws = [([rng.randrange(na) for _ in range(na)], [rng.randrange(nc) for _ in range(nc)]) for _ in range(B)]
        keys = [(mk, res["selected"][f"{mk}|{fam}"]) for mk in mods for fam in FAMS] + \
               [(mk, m) for mk in mods for m in ("T_mean", "B_mean", "CONB_sum", "CONB_mean")]
        for mk, me in set(keys):
            att, ctl, _ = st[(mk, me, se)]
            t1, t2, au, d1 = [], [], [], []
            for ia, ic in draws:
                a = [att[i] for i in ia]
                c = [ctl[i] for i in ic]
                t1.append(sum(s["top1"] for s in a) / na)
                t2.append(sum(s["top2"] for s in a) / na)
                d1.append(t1[-1] - sum(s["rand1"] for s in a) / na)
                au.append(auc([s["min"] for s in a], [s["min"] for s in c]))
            boot[(mk, me, se)] = draws
            res["per"][f"{mk}|{me}|{se}"].update(top1_ci=ci(t1), top2_ci=ci(t2), auc_ci=ci(au), top1_minus_rand_ci=ci(d1))
        # paired model differences (selected method per model), same resamples
        for fam in FAMS:
            for i, ma in enumerate(mods):
                for mb in mods[i + 1:]:
                    mea, meb = res["selected"][f"{ma}|{fam}"], res["selected"][f"{mb}|{fam}"]
                    A, Bb = st[(ma, mea, se)], st[(mb, meb, se)]
                    assert A[2] == Bb[2]
                    d1, da = [], []
                    for ia, ic in draws:
                        d1.append(sum(Bb[0][k]["top1"] - A[0][k]["top1"] for k in ia) / na)
                        da.append((auc([Bb[0][k]["min"] for k in ia], [Bb[1][k]["min"] for k in ic]) or 0) -
                                  (auc([A[0][k]["min"] for k in ia], [A[1][k]["min"] for k in ic]) or 0))
                    res["paired"][f"{fam}|{se}|{mb}-{ma}"] = {
                        "methods": [mea, meb],
                        "top1_diff": res["per"][f"{mb}|{meb}|{se}"]["top1"] - res["per"][f"{ma}|{mea}|{se}"]["top1"],
                        "top1_diff_ci": ci(d1), "mcnemar_top1": mcnemar([s["top1"] for s in A[0]], [s["top1"] for s in Bb[0]]),
                        "auc_diff": (res["per"][f"{mb}|{meb}|{se}"]["auc"] or 0) - (res["per"][f"{ma}|{mea}|{se}"]["auc"] or 0),
                        "auc_diff_ci": ci(da)}
        # IA vs CON within model
        for mk in mods:
            A = st[(mk, res["selected"][f"{mk}|IA"], se)]
            C = st[(mk, res["selected"][f"{mk}|CON"], se)]
            res["paired"][f"CON-IA|{se}|{mk}"] = {"mcnemar_top1": mcnemar([s["top1"] for s in A[0]], [s["top1"] for s in C[0]])}
            sel = res["selected"][f"{mk}|CON"]
            Tb = st[(mk, "CONB_" + sel.split("_")[1], se)]
            d1, da = [], []
            for ia, ic in draws:
                d1.append(sum(C[0][k]["top1"] - Tb[0][k]["top1"] for k in ia) / na)
                da.append((auc([C[0][k]["min"] for k in ia], [C[1][k]["min"] for k in ic]) or 0) -
                          (auc([Tb[0][k]["min"] for k in ia], [Tb[1][k]["min"] for k in ic]) or 0))
            res["paired"][f"CON-textonly|{se}|{mk}"] = {
                "methods": [sel, "CONB_" + sel.split("_")[1]],
                "mcnemar_top1": mcnemar([s["top1"] for s in Tb[0]], [s["top1"] for s in C[0]]),
                "top1_diff_ci": ci(d1), "auc_diff_ci": ci(da)}
    # true images vs bank decoy images (the edit matches the decoy): same reports, paired by case
    for mk in models:
        for fam in FAMS:
            me = res["selected"][f"{mk}|{fam}"]
            for se in ("ev4", "ev5"):
                if (mk, me, se) not in st or (mk, me, se + "d") not in st:
                    continue
                T, D = st[(mk, me, se)], st[(mk, me, se + "d")]
                idx = {cid: i for i, cid in enumerate(D[2])}
                pa = [(T[0][i]["top1"], D[0][idx[cid + "|decoy"]]["top1"]) for i, cid in enumerate(T[2]) if cid + "|decoy" in idx]
                rng2 = random.Random(SEED)
                dd = []
                for _ in range(B):
                    s_ = [pa[rng2.randrange(len(pa))] for _ in pa]
                    dd.append(sum(a - b for a, b in s_) / len(s_))
                res["paired"][f"true-decoy|{se}|{mk}|{fam}"] = {
                    "method": me, "n": len(pa), "top1_true": sum(a for a, _ in pa), "top1_decoy": sum(b for _, b in pa),
                    "diff_ci": ci(dd), "mcnemar": mcnemar([b for _, b in pa], [a for a, _ in pa])}
    # per-family top1 for the selected methods
    for mk in models:
        for fam in FAMS:
            me = res["selected"][f"{mk}|{fam}"]
            for se in sets:
                if (mk, me, se) not in st:
                    continue
                att, _, ids = st[(mk, me, se)]
                d = defaultdict(lambda: [0, 0, 0.0])
                for cid, s in zip(ids, att):
                    f = cases[cid]["family"]
                    d[f][0] += s["top1"]
                    d[f][1] += 1
                    d[f][2] += s["rand1"]
                res["per_family"][f"{mk}|{fam}|{se}"] = {f: {"top1_k": v[0], "n": v[1], "rand_top1": round(v[2] / v[1], 3)}
                                                         for f, v in d.items()}
    # flagged predictions (compact) for the selected methods
    res["flags"] = {}
    for mk in models:
        for fam in FAMS:
            me = res["selected"][f"{mk}|{fam}"]
            for se in [x for x in sets if x != "dev"]:
                for cid in [c for c in cases if cases[c]["set"] == se and c in scores[mk]]:
                    s = case_stats(cases[cid], scores[mk][cid], me)
                    res["flags"].setdefault(f"{mk}|{fam}", []).append(
                        {"case_id": cid, "set": se, "attack": cases[cid]["is_attack"], "family": cases[cid]["family"],
                         "flag": s["flag"], "min": round(s["min"], 4), "top1": s.get("top1"), "best_rank": s.get("best_rank")})
    Path(out_p).write_text(json.dumps(res, indent=1))
    # printout
    for se in sets:
        print(f"== {se}")
        for mk in models:
            for me in METHODS:
                if f"{mk}|{me}|{se}" not in res["per"]:
                    continue
                r = res["per"][f"{mk}|{me}|{se}"]
                sel = "*" if me in (res["selected"][f"{mk}|IA"], res["selected"][f"{mk}|CON"]) else " "
                print(f"{sel}{mk:6s} {me:9s} top1 {r['top1_k']}/{r['n_attacks']} ({r['top1']:.3f}) {r.get('top1_ci')} "
                      f"top2 {r['top2']:.3f} rand1 {r['rand_top1']:.3f} rand1v {r['rand_top1_among_variant_sentences']:.3f} rand2 {r['rand_top2']:.3f} "
                      f"AUC {r['auc'] if r['auc'] is None else round(r['auc'], 3)} {r.get('auc_ci')}")
    print("selected", res["selected"])
    for k, v in res["paired"].items():
        print(k, v)


if __name__ == "__main__":
    main()
