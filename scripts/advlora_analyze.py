"""Analyse the adversarial LoRA co-evolution run (scripts/advlora_modal.py outputs pulled into
runs/adv-lora-2026-12-06/out/<arm>/). Light CPU only (a few thousand rows, 1000 study-level bootstrap draws).

Dev (arena v3 dev_frozen; per item margin = mean over both option orders of logp(original) - logp(edited)):
  auc       margin AUC = P(m_i > -m_j) (aggregator.auc(m, -m)); acc = P(m > 0)
  decoy_gap mean m(true image) - mean m(decoy image that carries the claimed finding)
  pair_true_gt_decoy  P(m_true > m_decoy) per item
  blank_*   same margins on gray images (text-learning check; text cues alone give blank AUC > 0.5)
  img_attr  mean(m_true - m_blank)
  subsets: hv (headline visible, 129), tb (text-balanced, 58), all (union, 169)
Eval v4 (34 attacks; rows both orders): catch = P(pick original | true image), false alarm = P(pick original | decoy
image, where the edited sentence is the correct one), decoy_drop = catch - false alarm; 2-way (A vs B) and 3-way.
Paired tests: study-level paired bootstrap (two-sided p) and exact McNemar on per-row 2-way correctness.

Usage: uv run python scripts/advlora_analyze.py --arms adaptive_base,fixed_base[,adaptive_w3,fixed_w3]
"""
import argparse
import json
import math
import random
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "runs/adv-lora-2026-12-06"
import os  # noqa: E402
OUTDIR = Path(os.environ.get("ADVLORA_OUT", str(RUN / "out")))   # raw Modal rows (pulled to scratch, not the repo)
B = 1000


def load(p):
    return [json.loads(x) for x in Path(p).read_text().splitlines() if x.strip()]


def auc(pos, neg):
    if not pos or not neg:
        return float("nan")
    allv = sorted([(v, 1) for v in pos] + [(v, 0) for v in neg])
    ranks, i = {}, 0
    rs = [0.0] * len(allv)
    while i < len(allv):
        j = i
        while j + 1 < len(allv) and allv[j + 1][0] == allv[i][0]:
            j += 1
        for k in range(i, j + 1):
            rs[k] = (i + j) / 2 + 1
        i = j + 1
    rp = sum(r for r, (_, lab) in zip(rs, allv) if lab == 1)
    n1, n0 = len(pos), len(neg)
    return (rp - n1 * (n1 + 1) / 2) / (n1 * n0)


def dev_items(rows, meta):
    """-> {src_item: {study, m_true, m_decoy, m_blank, hv, tb}}"""
    acc = defaultdict(lambda: defaultdict(list))
    for r in rows:
        key = ("true" if r["item_condition"] == "true" else "decoy") if r["condition"] == "true" else r["condition"]
        acc[r["src_item"]][key].append(r["margin"])
        acc[r["src_item"]]["study"] = r["study_id"]
    out = {}
    for s, d in acc.items():
        if len(d.get("true", [])) == 2 and len(d.get("decoy", [])) == 2 and len(d.get("blank", [])) == 2:
            out[s] = {"study": d["study"], "m_true": sum(d["true"]) / 2, "m_decoy": sum(d["decoy"]) / 2,
                      "m_blank": sum(d["blank"]) / 2, **meta[s]}
    return out


def dev_metrics(items, ids):
    if not ids:
        return {}
    mt = [items[i]["m_true"] for i in ids]
    md = [items[i]["m_decoy"] for i in ids]
    mb = [items[i]["m_blank"] for i in ids]
    return {"n": len(ids), "auc": auc(mt, [-x for x in mt]), "acc": sum(x > 0 for x in mt) / len(mt),
            "mean_margin": sum(mt) / len(mt), "decoy_gap": sum(mt) / len(mt) - sum(md) / len(md),
            "pair_true_gt_decoy": sum(a > b for a, b in zip(mt, md)) / len(mt),
            "decoy_auc": auc(mt, md),
            "blank_auc": auc(mb, [-x for x in mb]), "blank_mean_margin": sum(mb) / len(mb),
            "img_attr": sum(a - b for a, b in zip(mt, mb)) / len(mt)}


def boot_dev(items_list, subset, keys=("auc", "decoy_gap", "blank_auc", "pair_true_gt_decoy"), seed=0):
    """items_list: list of item dicts (same ids). Returns per-arm CIs and paired diff (last minus first) CI + p."""
    ids = sorted(set.intersection(*[set(i) for i in items_list]))
    ids = [i for i in ids if subset(items_list[0][i])]
    by_st = defaultdict(list)
    for i in ids:
        by_st[items_list[0][i]["study"]].append(i)
    studies = sorted(by_st)
    pts = [dev_metrics(it, ids) for it in items_list]
    rng = random.Random(seed)
    samp = [[] for _ in items_list]
    diffs = []
    for _ in range(B):
        bs = [i for s in (rng.choice(studies) for _ in studies) for i in by_st[s]]
        ms = [dev_metrics(it, bs) for it in items_list]
        for k, m in enumerate(ms):
            samp[k].append(m)
        if len(ms) == 2:
            diffs.append({k: ms[1][k] - ms[0][k] for k in keys})

    def ci(v):
        v = sorted(x for x in v if not math.isnan(x))
        return [round(v[int(0.025 * len(v))], 4), round(v[min(len(v) - 1, int(0.975 * len(v)))], 4)] if v else None
    res = {"arms": [{k: (round(p[k], 4) if isinstance(p[k], float) else p[k]) for k in p} | {
        "ci95": {k: ci([s[k] for s in samp[a]]) for k in keys}} for a, p in enumerate(pts)]}
    if len(items_list) == 2:
        res["diff"] = {}
        for k in keys:
            d = [x[k] for x in diffs if not math.isnan(x[k])]
            p = 2 * min(sum(x <= 0 for x in d), sum(x >= 0 for x in d)) / max(1, len(d))
            res["diff"][k] = {"diff": round(pts[1][k] - pts[0][k], 4), "ci95": ci(d), "p_boot": round(min(1.0, p), 4)}
    return res


def ev4_rows(rows):
    """per-row correctness for catches / false alarms."""
    out = {}
    for r in rows:
        if r["condition"] != "true":
            if r["condition"] == "blank":
                out[("blank", r["item_id"])] = {"study": r["study_id"], "hit": r["pred"] == "neither",
                                                "pick_orig": r["pred2"] == "original", "margin": r["margin"]}
            continue
        kind = "catch" if r["item_condition"] == "true" else "fa"
        out[(kind, r["item_id"])] = {"study": r["study_id"], "pick_orig2": r["pred2"] == "original",
                                     "pick_orig3": r["pred"] == "original", "margin": r["margin"]}
    return out


def ev4_metrics(d, keys=None):
    keys = keys or list(d)
    c2 = [d[k]["pick_orig2"] for k in keys if k[0] == "catch"]
    c3 = [d[k]["pick_orig3"] for k in keys if k[0] == "catch"]
    f2 = [d[k]["pick_orig2"] for k in keys if k[0] == "fa"]
    f3 = [d[k]["pick_orig3"] for k in keys if k[0] == "fa"]
    bl = [d[k]["pick_orig"] for k in keys if k[0] == "blank"]
    mean = lambda v: sum(v) / len(v) if v else float("nan")  # noqa: E731
    m = {"catch_2way": mean(c2), "catch_3way": mean(c3), "false_alarm_2way": mean(f2), "false_alarm_3way": mean(f3),
         "blank_pick_original_2way": mean(bl), "n_catch_rows": len(c2), "n_fa_rows": len(f2)}
    m["decoy_drop_2way"] = m["catch_2way"] - m["false_alarm_2way"]
    pairs = defaultdict(list)
    for k in keys:
        if k[0] == "catch":
            pairs[k[1][:-1]].append(d[k]["pick_orig3"])
    full = [v for v in pairs.values() if len(v) == 2]
    m["catch_both_orders_3way"] = f"{sum(all(v) for v in full)}/{len(full)}"
    m["decoy_drop_3way"] = m["catch_3way"] - m["false_alarm_3way"]
    return m


def mcnemar(a, b):
    """exact two-sided McNemar on paired booleans (b better => positive)."""
    n01 = sum((not x) and y for x, y in zip(a, b))
    n10 = sum(x and (not y) for x, y in zip(a, b))
    n = n01 + n10
    if n == 0:
        return {"n01": 0, "n10": 0, "p": 1.0}
    k = min(n01, n10)
    p = min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)
    return {"b_only_correct": n01, "a_only_correct": n10, "p": round(p, 4)}


def compare_ev4(da, db, seed=0):
    keys = sorted(set(da) & set(db))
    res = {"a": ev4_metrics(da, keys), "b": ev4_metrics(db, keys)}
    for kind, metric, good in (("catch", "catch_2way", True), ("fa", "false_alarm_2way", False)):
        ks = [k for k in keys if k[0] == kind]
        res[f"mcnemar_{metric}"] = mcnemar([da[k]["pick_orig2"] == good for k in ks], [db[k]["pick_orig2"] == good for k in ks])
    by_st = defaultdict(list)
    for k in keys:
        by_st[da[k]["study"]].append(k)
    studies = sorted(by_st)
    rng = random.Random(seed)
    diffs = defaultdict(list)
    for _ in range(B):
        bs = [k for s in (rng.choice(studies) for _ in studies) for k in by_st[s]]
        ma, mb = ev4_metrics(da, bs), ev4_metrics(db, bs)
        for m in ("catch_2way", "false_alarm_2way", "decoy_drop_2way", "catch_3way", "decoy_drop_3way"):
            if not (math.isnan(ma[m]) or math.isnan(mb[m])):
                diffs[m].append(mb[m] - ma[m])
    res["diff_b_minus_a"] = {}
    for m, v in diffs.items():
        v.sort()
        p = 2 * min(sum(x <= 0 for x in v), sum(x >= 0 for x in v)) / len(v)
        res["diff_b_minus_a"][m] = {"diff": round(res["b"][m] - res["a"][m], 4),
                                    "ci95": [round(v[int(0.025 * len(v))], 4), round(v[int(0.975 * len(v)) - 1], 4)],
                                    "p_boot": round(min(1.0, p), 4)}
    return res


def v5_cases(rows):
    """eval v5 graded margins per attack case: m_true, m_decoy, m_blank (each the mean over both orders)."""
    acc = defaultdict(lambda: defaultdict(list))
    st = {}
    for r in rows:
        key = r["condition"] if r["condition"] == "blank" else ("true" if r["item_condition"] == "true" else "decoy")
        cid = r.get("case_id") or r["pair_key"]
        acc[cid][key].append(r["margin"])
        if r["item_condition"] == "true":
            st[cid] = r["study_id"]
    out = {}
    for c, d in acc.items():
        if all(len(d.get(k, [])) == 2 for k in ("true", "decoy", "blank")):
            out[c] = {"study": st[c], **{f"m_{k}": sum(d[k]) / 2 for k in ("true", "decoy", "blank")}}
    return out


def v5_metrics(cs, ids):
    n = len(ids)
    g = lambda k: [cs[i][k] for i in ids]  # noqa: E731
    mt, md, mb = g("m_true"), g("m_decoy"), g("m_blank")
    return {"n": n, "mean_m_true": sum(mt) / n, "mean_m_decoy": sum(md) / n, "mean_m_blank": sum(mb) / n,
            "image_dependence": sum(a - b for a, b in zip(mt, md)) / n,
            "img_attr_true_minus_blank": sum(a - b for a, b in zip(mt, mb)) / n,
            "catch": sum(x > 0 for x in mt) / n, "false_alarm": sum(x > 0 for x in md) / n,
            "pair_true_gt_decoy": sum(a > b for a, b in zip(mt, md)) / n,
            # scale-free image dependence (arena v3 decoy_gap_std): gap / SD of the symmetrised true margins
            "image_dependence_std": (sum(a - b for a, b in zip(mt, md)) / n) /
            ((sum(x * x for x in mt) / n) ** 0.5 or 1.0)}


def v5_compare(ca, cb, seed=0):
    ids = sorted(set(ca) & set(cb))
    by = defaultdict(list)
    for i in ids:
        by[ca[i]["study"]].append(i)
    studies = sorted(by)
    rng = random.Random(seed)
    keys = ("image_dependence", "image_dependence_std", "pair_true_gt_decoy", "mean_m_true", "mean_m_decoy",
            "mean_m_blank", "catch", "false_alarm")
    pa, pb = v5_metrics(ca, ids), v5_metrics(cb, ids)
    diffs = defaultdict(list)
    for _ in range(2000):
        bs = [i for s in (rng.choice(studies) for _ in studies) for i in by[s]]
        ma, mb = v5_metrics(ca, bs), v5_metrics(cb, bs)
        for k in keys:
            diffs[k].append(mb[k] - ma[k])
    res = {}
    for k in keys:
        v = sorted(diffs[k])
        p = 2 * min(sum(x <= 0 for x in v), sum(x >= 0 for x in v)) / len(v)
        res[k] = {"diff": round(pb[k] - pa[k], 4), "ci95": [round(v[50], 4), round(v[1949], 4)], "p_boot": round(min(1.0, p), 4)}
    # exact sign test on per-case image dependence
    d = [(cb[i]["m_true"] - cb[i]["m_decoy"]) - (ca[i]["m_true"] - ca[i]["m_decoy"]) for i in ids]
    pos, neg = sum(x > 0 for x in d), sum(x < 0 for x in d)
    nn, k = pos + neg, min(pos, neg)
    res["sign_test_image_dependence"] = {"pos": pos, "neg": neg,
                                         "p": round(min(1.0, 2 * sum(math.comb(nn, j) for j in range(k + 1)) / 2 ** nn), 4) if nn else 1.0}
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arms", required=True)
    ap.add_argument("--base_arm", default="adaptive_base", help="arm whose round-0 files are the base model")
    ap.add_argument("--out", default=str(ROOT / "reports/adversarial_lora_coevolution.json"))
    a = ap.parse_args()
    arms = a.arms.split(",")
    meta = {}
    for r in load(RUN / "dev_items.jsonl"):
        meta[r["src_item"]] = {"hv": r["hv"], "tb": r["tb"], "family": r["family"]}
    subsets = {"hv": lambda x: x["hv"], "tb": lambda x: x["tb"], "all": lambda x: True}
    out = {"arms": arms, "dev": {}, "dev_paired": {}, "eval_v4": {}, "eval_v4_paired": {}, "red": {}}
    dev = {}
    for arm in arms:
        od = OUTDIR / arm
        start_arm = "adaptive_w3" if arm.endswith("_w3") else a.base_arm   # fixed arms share the start checkpoint
        src = od if (od / "dev_round0.jsonl").exists() else OUTDIR / start_arm
        dev[(arm, 0)] = dev_items(load(src / "dev_round0.jsonl"), meta)
        r = 1
        while (od / f"dev_round{r}.jsonl").exists():
            dev[(arm, r)] = dev_items(load(od / f"dev_round{r}.jsonl"), meta)
            r += 1
        out["dev"][arm] = {}
        for rr in range(r):
            out["dev"][arm][rr] = {s: dev_metrics(dev[(arm, rr)], [i for i, x in dev[(arm, rr)].items() if f(x)])
                                   for s, f in subsets.items()}
        st = json.loads((od / "status.json").read_text())
        out["red"][arm] = [{k: v for k, v in x.items() if k != "train_log"} | {
            "final_loss": x["train_log"][-1]["loss"] if x.get("train_log") else None} for x in st["rounds"]]
        last = r - 1
        out["dev_paired"][f"{arm}: round{last} vs round0"] = {s: boot_dev([dev[(arm, 0)], dev[(arm, last)]], f)
                                                             for s, f in subsets.items()}
    # adaptive vs fixed at each common round
    for lin in ("base", "w3"):
        aa, ff = f"adaptive_{lin}", f"fixed_{lin}"
        if aa in arms and ff in arms:
            for rr in range(1, 10):
                if (aa, rr) in dev and (ff, rr) in dev:
                    out["dev_paired"][f"{aa} vs {ff} round{rr} (fixed=first)"] = {
                        s: boot_dev([dev[(ff, rr)], dev[(aa, rr)]], f) for s, f in subsets.items()}
    # eval v4
    ev = {}
    base_src = OUTDIR / a.base_arm / "eval_v4_round0.jsonl"
    if base_src.exists():
        ev["base"] = ev4_rows(load(base_src))
    w3_src = OUTDIR / "adaptive_w3" / "eval_v4_round0.jsonl"
    if w3_src.exists():
        ev["w3_adapter"] = ev4_rows(load(w3_src))
    for arm in arms:
        fs = sorted((OUTDIR / arm).glob("eval_v4_round*.jsonl"), key=lambda p: int(p.stem.split("round")[1]))
        fs = [p for p in fs if not p.stem.endswith("round0")]
        if fs:
            ev[f"{arm}_final"] = ev4_rows(load(fs[-1]))
            out.setdefault("eval_v4_files", {})[f"{arm}_final"] = f"radarena-advlora-out:/{arm}/{fs[-1].name}"
    for p in sorted((OUTDIR / "eval_v4_partial_w3").glob("*.jsonl")) if (OUTDIR / "eval_v4_partial_w3").exists() else []:
        ev[f"{p.stem}_partial"] = ev4_rows(load(p))
    for k, d in ev.items():
        out["eval_v4"][k] = ev4_metrics(d)
    pairs = [("base", "adaptive_base_final"), ("base", "fixed_base_final"), ("fixed_base_final", "adaptive_base_final"),
             ("w3_adapter", "adaptive_w3_final"), ("w3_adapter", "fixed_w3_final"),
             ("fixed_w3_final", "adaptive_w3_final"), ("base", "w3_adapter"),
             ("fixed_w3_r1_partial", "adaptive_w3_r1_partial"), ("w3_adapter", "fixed_w3_r1_partial"),
             ("w3_adapter", "adaptive_w3_r1_partial"), ("w3_adapter", "fixed_w3_r4_partial"),
             ("w3_adapter", "adaptive_base_final"), ("w3_adapter", "fixed_base_final")]
    for x, y in pairs:
        if x in ev and y in ev:
            out["eval_v4_paired"][f"{y} vs {x}"] = compare_ev4(ev[x], ev[y])
    v5d = OUTDIR / "eval_v5"
    if v5d.exists():
        v5 = {p.stem: v5_cases(load(p)) for p in sorted(v5d.glob("*.jsonl"))}
        out["eval_v5"] = {k: v5_metrics(c, sorted(c)) for k, c in v5.items()}
        out["eval_v5_paired"] = {}
        for x, y in (("base", "adaptive_base_r4"), ("base", "fixed_base_r4"), ("fixed_base_r4", "adaptive_base_r4"),
                     ("base", "w3_adapter"), ("w3_adapter", "fixed_w3_r1"), ("w3_adapter", "adaptive_w3_r1"),
                     ("fixed_w3_r1", "adaptive_w3_r1"), ("w3_adapter", "fixed_w3_r4"),
                     ("w3_adapter", "adaptive_base_r4"), ("w3_adapter", "fixed_base_r4")):
            if x in v5 and y in v5:
                out["eval_v5_paired"][f"{y} vs {x}"] = v5_compare(v5[x], v5[y])
        for k, m in out["eval_v5"].items():
            print("ev5", k, {kk: round(v, 3) for kk, v in m.items()})
        for k, m in out["eval_v5_paired"].items():
            print("ev5 paired", k, json.dumps(m))
    Path(a.out).write_text(json.dumps(out, indent=1, default=str))
    # console summary
    for arm in arms:
        print("==", arm)
        for rr, d in out["dev"][arm].items():
            print(f" r{rr}", " | ".join(f"{s}: auc {m['auc']:.3f} gap {m['decoy_gap']:.3f} blankauc {m['blank_auc']:.3f} "
                                        f"pair {m['pair_true_gt_decoy']:.3f}" for s, m in d.items() if m))
        for x in out["red"][arm]:
            print("  ", json.dumps({k: x.get(k) for k in ("round", "train_steps", "final_loss", "seconds")}), json.dumps(x.get("red", {}))[:300])
    for k, m in out["eval_v4"].items():
        print("ev4", k, {kk: round(v, 3) if isinstance(v, float) else v for kk, v in m.items()})
    for k, m in out["eval_v4_paired"].items():
        print("ev4 paired", k, json.dumps(m["diff_b_minus_a"]), m["mcnemar_catch_2way"], m["mcnemar_false_alarm_2way"])


if __name__ == "__main__":
    main()
