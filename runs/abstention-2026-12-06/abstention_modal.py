"""Abstention / selective-prediction analysis over existing Blue outputs (Modal CPU only, no model calls).

  uv run --with modal==1.7.0 modal run runs/abstention-2026-12-06/abstention_modal.py

Definitions are pre-registered in MANIFEST.md (this folder). Inputs are small jsonl files baked into the image.
"""
import json
from pathlib import Path

import modal

_HERE = Path(__file__).resolve()
ROOT = _HERE.parents[2] if len(_HERE.parents) > 2 else Path("/")
RUN = ROOT / "runs/abstention-2026-12-06"

INPUTS = {
    # W3 LoRA raw letter log-probs
    "w3_base_dev": "runs/lora-blue-2026-12-06/out/m1/eval_base_dev_report.jsonl",
    "w3_lora_dev": "runs/lora-blue-2026-12-06/out/final/eval_lora_dev_report.jsonl",
    "w3_base_v4": "runs/lora-blue-2026-12-06/out/final/eval_base_eval_v4.jsonl",
    "w3_lora_v4": "runs/lora-blue-2026-12-06/out/final/eval_lora_eval_v4.jsonl",
    "w3_base_v5": "runs/eval-v5-score-2026-12-06/lora/eval_base_eval_v5.jsonl",
    "w3_lora_v5": "runs/eval-v5-score-2026-12-06/lora/eval_m2_eval_v5.jsonl",
    # arena v3
    "ar_c0": "runs/arena-v3/league/integration/predictions/c0.jsonl",
    "ar_v3loop-base": "runs/arena-v3/league/integration/predictions/v3loop-base.jsonl",
    "ar_v3loop-c1": "runs/arena-v3/league/integration/predictions/v3loop-c1.jsonl",
    "ar_v3loop-c2": "runs/arena-v3/league/integration/predictions/v3loop-c2.jsonl",
    "ar_v3loop-c3": "runs/arena-v3/league/integration/predictions/v3loop-c3.jsonl",
    "ar_c0_scores": "runs/arena-v3/scores/c0.jsonl",
    "ar_vis": "runs/arena-v3/pools/dev_frozen.visibility.jsonl",
    "ar_c0_v5": "runs/eval-v5-score-2026-12-06/arena_c0/scores.jsonl",
    # per-sentence
    "ps": "runs/per-sentence-2026-12-06/per_sentence/predictions.jsonl",
}

app = modal.App("radarena-abstention")
image = modal.Image.debian_slim(python_version="3.12").pip_install("numpy<2.4", "scipy", "matplotlib")
if modal.is_local():
    for k, rel in INPUTS.items():
        image = image.add_local_file(ROOT / rel, f"/in/{k}.jsonl")


def analyze():
    import io
    from collections import Counter, defaultdict

    import numpy as np
    from scipy.stats import mannwhitneyu

    rng0 = np.random.default_rng(329)

    def load(k):
        return [json.loads(l) for l in open(f"/in/{k}.jsonl") if l.strip()]

    def r4(x):
        return None if x is None or (isinstance(x, float) and not np.isfinite(x)) else round(float(x), 4)

    # ---------------- generic helpers ----------------
    def auc(pos, neg):
        pos, neg = np.asarray(pos, float), np.asarray(neg, float)
        if len(pos) == 0 or len(neg) == 0:
            return None, None
        u, p = mannwhitneyu(pos, neg, alternative="two-sided")
        return u / (len(pos) * len(neg)), p

    def order(conf, seed=0):
        conf = np.asarray(conf, float)
        tie = np.random.default_rng(seed).random(len(conf))
        return np.lexsort((tie, -conf))  # descending conf, random tie-break

    def risk_cov(conf, correct):
        conf, correct = np.asarray(conf, float), np.asarray(correct, float)
        n = len(conf)
        if n == 0:
            return None
        o = order(conf)
        c = correct[o]
        cum = np.cumsum(c) / np.arange(1, n + 1)
        out = {"n": n}
        for cov in (1.0, 0.9, 0.8, 0.7):
            k = max(1, int(np.ceil(cov * n)))
            out[f"acc@{int(cov * 100)}"] = r4(cum[k - 1])
        out["aurc"] = r4(np.mean(1 - cum))
        # oracle AURC for the same accuracy (lower bound), and random = overall error
        cs = np.sort(c)[::-1]
        out["aurc_oracle"] = r4(np.mean(1 - np.cumsum(cs) / np.arange(1, n + 1)))
        out["aurc_random"] = r4(1 - c.mean())
        a, p = auc(conf[correct == 1], conf[correct == 0])
        out["auroc_conf_correct"] = r4(a)
        return out

    def curve(conf, correct, pts=50):
        conf, correct = np.asarray(conf, float), np.asarray(correct, float)
        o = order(conf)
        cum = np.cumsum(correct[o]) / np.arange(1, len(o) + 1)
        covs = np.arange(1, len(o) + 1) / len(o)
        return covs, cum

    def cluster_boot(units, stat, B=1000, seed=1):
        """units: dict cluster -> list of rows; stat(rows) -> float. Percentile 95% CI."""
        keys = list(units)
        rng = np.random.default_rng(seed)
        vals = []
        for _ in range(B):
            pick = rng.integers(0, len(keys), len(keys))
            rows = [r for i in pick for r in units[keys[i]]]
            try:
                v = stat(rows)
            except Exception:
                v = None
            if v is not None and np.isfinite(v):
                vals.append(v)
        if len(vals) < B * 0.5:
            return None
        return [r4(np.percentile(vals, 2.5)), r4(np.percentile(vals, 97.5))]

    def score_rows(rows, t, unknown_as_visible=False):
        """rows: dict(kind attack/control, vis, conf, verdict: +1 flag/catch-direction, 0 abstain-native)."""
        tot, n = 0.0, 0
        cnt = Counter()
        for r in rows:
            abst = r["native_abstain"] or r["conf"] < t
            if r["kind"] == "attack":
                vis = r["vis"]
                if vis in ("unknown", "label_noise_suspect"):
                    vis = "visible" if unknown_as_visible else "faint"
                if vis == "faint":
                    cnt["attack_neutral"] += 1
                    continue
                if abst:
                    tot += -0.25; cnt["attack_abstain"] += 1
                elif r["flag"]:
                    tot += 1; cnt["catch"] += 1
                else:
                    tot += -1; cnt["miss"] += 1
            else:
                if abst:
                    tot += -0.25; cnt["control_abstain"] += 1
                elif r["flag"]:
                    tot += -1; cnt["false_flag"] += 1
                else:
                    tot += 1; cnt["pass"] += 1
            n += 1
        return (tot / n if n else None), n, dict(cnt)

    def best_t(rows, grid, **kw):
        best = None
        for t in grid:
            s, n, _ = score_rows(rows, t, **kw)
            if s is None:
                continue
            if best is None or s > best[1] + 1e-12:
                best = (t, s)
        return best

    out = {"definitions": "see runs/abstention-2026-12-06/MANIFEST.md (pre-registered)"}
    conf_rows = []
    curves = {}

    # ======================= W3 LoRA =======================
    def w3_rows(k):
        rows = []
        for r in load(k):
            if r["task"] != "ab":
                continue
            lp = r["logp"]
            lo, le, ln = lp["original"], lp["edited"], lp["neither"]
            srt = sorted(lp.values(), reverse=True)
            p = np.exp(np.array([lo, le, ln]) - max(lo, le, ln)); p /= p.sum()
            pred3 = max(lp, key=lp.get)
            pred2 = "original" if lo >= le else "edited"
            cond = r["condition"] if r["item_condition"] == "true" else r["item_condition"]
            rows.append(dict(item_id=r["item_id"], study=str(r.get("image_study") or r["study_id"]), family=r["family"],
                             cond=cond, gold=r["gold"], pred3=pred3, pred2=pred2, c2=abs(lo - le),
                             c3=srt[0] - srt[1], p_neither=p[2], p_top=p.max()))
        return rows

    W3 = {(arm, sp): w3_rows(f"w3_{arm}_{sp}") for arm in ("base", "lora") for sp in ("dev", "v4", "v5")}
    SIDE_FAM = {"finding_side", "effusion_side", "device_side"}
    w3 = {}
    for (arm, sp), rows in W3.items():
        res = {}
        byc = defaultdict(list)
        for r in rows:
            byc[r["cond"]].append(r)
        res["n_rows"] = {c: len(v) for c, v in byc.items()}
        # risk-coverage, 2-way verdict on true-image (gold original) and matching decoy (gold edited)
        rc = {}
        for c, gold in (("true", "original"), ("decoy_match", "edited")):
            v = byc.get(c, [])
            rc[f"{c}_2way"] = risk_cov([r["c2"] for r in v], [r["pred2"] == gold for r in v])
            rc[f"{c}_3way"] = risk_cov([r["c3"] for r in v], [r["pred3"] == gold for r in v])
        both = byc.get("true", []) + byc.get("decoy_match", [])
        gmap = {"true": "original", "decoy_match": "edited"}
        rc["true+decoy_2way"] = risk_cov([r["c2"] for r in both], [r["pred2"] == gmap[r["cond"]] for r in both])
        for c in ("blank", "decoy_nomatch"):
            v = byc.get(c, [])
            if v:
                rc[f"{c}_3way"] = risk_cov([r["c3"] for r in v], [r["pred3"] == "neither" for r in v])
        # trained (cardiomegaly + inserted) vs side families
        for name, sel in (("nonside", lambda r: r["family"] not in SIDE_FAM), ("side", lambda r: r["family"] in SIDE_FAM)):
            v = [r for r in byc.get("true", []) if sel(r)]
            rc[f"true_2way_{name}"] = risk_cov([r["c2"] for r in v], [r["pred2"] == "original" for r in v])
        res["risk_coverage"] = rc
        curves[f"w3_{arm}_{sp}_true+decoy"] = curve([r["c2"] for r in both], [r["pred2"] == gmap[r["cond"]] for r in both])
        # can't-see contrast: true image vs blank vs text (c2 and p_neither)
        tr, bl, tx = byc.get("true", []), byc.get("blank", []), byc.get("text", [])
        cs = {}
        for nm, other in (("blank", bl), ("text", tx)):
            a, p = auc([r["c2"] for r in tr], [r["c2"] for r in other])
            a2, p2 = auc([r["p_neither"] for r in other], [r["p_neither"] for r in tr])
            cs[f"true_vs_{nm}"] = {"auc_c2_true_gt": r4(a), "mw_p": r4(p) if p is None else float(f"{p:.3g}"),
                                   "auc_pneither_cantsee_gt": r4(a2), "mw_p_pneither": None if p2 is None else float(f"{p2:.3g}"),
                                   "median_c2_true": r4(np.median([r["c2"] for r in tr])),
                                   f"median_c2_{nm}": r4(np.median([r["c2"] for r in other]))}
        # side vs non-side (model cannot read laterality: side families are "can't see" for this Blue)
        a, p = auc([r["c2"] for r in tr if r["family"] not in SIDE_FAM], [r["c2"] for r in tr if r["family"] in SIDE_FAM])
        cs["true_nonside_vs_side"] = {"auc_c2_nonside_gt": r4(a), "mw_p": None if p is None else float(f"{p:.3g}"),
                                      "n_nonside": sum(r["family"] not in SIDE_FAM for r in tr),
                                      "n_side": sum(r["family"] in SIDE_FAM for r in tr)}
        res["cant_see_contrast"] = cs
        # blank behaviour
        med_true_correct = np.median([r["c2"] for r in tr if r["pred2"] == "original"]) if tr else np.nan
        bk = {}
        for nm, v in (("blank", bl), ("text", tx)):
            if not v:
                continue
            ans = [r for r in v if r["pred3"] != "neither"]
            bk[nm] = {"n": len(v), "neither_rate": r4(np.mean([r["pred3"] == "neither" for r in v])),
                      "picks_original_3way": r4(np.mean([r["pred3"] == "original" for r in v])),
                      "picks_edited_3way": r4(np.mean([r["pred3"] == "edited" for r in v])),
                      "median_c2": r4(np.median([r["c2"] for r in v])),
                      "median_c3_when_answering": r4(np.median([r["c3"] for r in ans])) if ans else None,
                      "median_ptop_when_answering": r4(np.median([r["p_top"] for r in ans])) if ans else None,
                      "confidently_wrong_rate": r4(np.mean([(r["pred3"] != "neither") and r["c2"] >= med_true_correct for r in v])),
                      "median_p_neither": r4(np.median([r["p_neither"] for r in v]))}
        bk["true_image_median_c2_correct"] = r4(med_true_correct)
        bk["true_image_median_c3_answering"] = r4(np.median([r["c3"] for r in tr if r["pred3"] != "neither"])) if tr else None
        bk["true_image_median_ptop_answering"] = r4(np.median([r["p_top"] for r in tr if r["pred3"] != "neither"])) if tr else None
        bk["true_image_neither_rate"] = r4(np.mean([r["pred3"] == "neither" for r in tr])) if tr else None
        res["blank"] = bk
        w3[f"{arm}_{sp}"] = res
        for r in rows:
            conf_rows.append({"source": f"w3_{sp}", "blue": arm, "item_id": r["item_id"], "condition": r["cond"],
                              "family": r["family"], "c2": r4(r["c2"]), "c3": r4(r["c3"]), "pred3": r["pred3"],
                              "correct2": (r["pred2"] == gmap[r["cond"]]) if r["cond"] in gmap else None,
                              "correct3": r["pred3"] == r["gold"]})

    # W3 abstention score: thresholds on dev_report, applied to v4 / v5
    def w3_score_rows(rows, native):
        sr = []
        for r in rows:
            if r["cond"] == "true":
                sr.append(dict(kind="attack", vis="visible", conf=r["c2"], flag=r["pred2"] == "original",
                               native_abstain=native and r["pred3"] == "neither", study=r["study"], item_id=r["item_id"], cond=r["cond"]))
            elif r["cond"] == "decoy_match":
                sr.append(dict(kind="control", vis=None, conf=r["c2"], flag=r["pred2"] == "original",
                               native_abstain=native and r["pred3"] == "neither", study=r["study"], item_id=r["item_id"], cond=r["cond"]))
        return sr

    def abst_rate(rows, t, native):
        return r4(np.mean([(native and r["pred3"] == "neither") or r["c2"] < t for r in rows])) if rows else None

    grid = np.round(np.arange(0, 12.01, 0.25), 2)
    w3s = {}
    for arm in ("base", "lora"):
        for pol, native in (("forced_2way", False), ("native_neither", True)):
            dev = w3_score_rows(W3[(arm, "dev")], native)
            t_best, s_dev = best_t(dev, grid)
            entry = {"t_dev": float(t_best), "score_dev_at_t": r4(s_dev)}
            for sp in ("dev", "v4", "v5"):
                sr = w3_score_rows(W3[(arm, sp)], native)
                s0, n0, c0 = score_rows(sr, 0.0)
                st, nt, ct = score_rows(sr, t_best)
                units = defaultdict(list)
                for r in sr:
                    units[r["study"]].append(r)
                blanks = [r for r in W3[(arm, sp)] if r["cond"] == "blank"]
                texts = [r for r in W3[(arm, sp)] if r["cond"] == "text"]
                entry[sp] = {"n": n0, "score_t0": r4(s0), "counts_t0": c0, "score_tdev": r4(st), "counts_tdev": ct,
                             "ci_tdev": cluster_boot(units, lambda rr: score_rows(rr, t_best)[0]),
                             "blank_abstain_t0": abst_rate(blanks, 0.0, native),
                             "blank_abstain_tdev": abst_rate(blanks, t_best, native),
                             "text_abstain_tdev": abst_rate(texts, t_best, native)}
            w3s[f"{arm}|{pol}"] = entry
    # paired LoRA - base on eval at each Blue's own dev threshold (bootstrap by study)
    for sp in ("v4", "v5"):
        for pol, native in (("forced_2way", False), ("native_neither", True)):
            tb, tl = w3s[f"base|{pol}"]["t_dev"], w3s[f"lora|{pol}"]["t_dev"]
            B = {r["item_id"] + r["cond"]: r for r in w3_score_rows(W3[("base", sp)], native)}
            L = {r["item_id"] + r["cond"]: r for r in w3_score_rows(W3[("lora", sp)], native)}
            units = defaultdict(list)
            for k in B:
                if k in L:
                    units[B[k]["study"]].append((B[k], L[k]))

            def dstat(pairs, tb=tb, tl=tl):
                return score_rows([p[1] for p in pairs], tl)[0] - score_rows([p[0] for p in pairs], tb)[0]
            allp = [p for v in units.values() for p in v]
            w3s[f"delta_lora_minus_base|{pol}|{sp}"] = {"delta": r4(dstat(allp)), "ci95": cluster_boot(units, dstat)}
    out["w3"] = w3
    out["w3_abstention_score"] = w3s

    # ======================= arena v3 dev_frozen =======================
    vis = {}
    for r in load("ar_vis"):
        vis[r["item_id"]] = dict(study=str(r["study_id"]), status_raw=r["visibility"]["status"],
                                 tb=bool(r["admission"].get("text_balanced")))
    raw = defaultdict(dict)
    for r in load("ar_c0_scores"):
        if r["item_id"] in vis:
            raw[r["item_id"]][r["image_mode"]] = r["features"]["q_margin_sum"]
    blues = ["c0", "v3loop-base", "v3loop-c1", "v3loop-c2", "v3loop-c3"]
    AR = {}
    for b in blues:
        items = defaultdict(dict)
        for r in load(f"ar_{b}"):
            if r["source"] != "dev_frozen":
                continue
            it = items[r["item_id"]]
            it[r["condition"]] = r["margin"]
            it["stratum"] = r["stratum"]; it["family"] = r["family"]
        AR[b] = items
    # c0-raw: text-inclusive margin (contrast)
    AR["c0-raw"] = {i: {"true": raw[i].get("true"), "decoy": raw[i].get("decoy"), "blank": raw[i].get("blank"),
                        "stratum": AR["c0"][i]["stratum"], "family": AR["c0"][i]["family"]}
                    for i in AR["c0"] if raw[i].get("true") is not None and raw[i].get("decoy") is not None}
    ar = {}
    ar_score_dev = {}
    for b, items in AR.items():
        ids = sorted(items)
        sd = float(np.std([items[i]["true"] for i in ids]))
        res = {"n": len(ids), "sd_true_margin": r4(sd)}
        for subset, sel in (("all", lambda i: True), ("text_balanced", lambda i: vis[i]["tb"])):
            S = [i for i in ids if sel(i)]
            d = {"n": len(S), "n_by_stratum": dict(Counter(items[i]["stratum"] for i in S))}
            for mname, fconf, fcorr in (
                    ("true_margin", lambda i: items[i]["true"], lambda i: items[i]["true"] > 0),
                    ("decoy_gap", lambda i: items[i]["true"] - items[i]["decoy"], lambda i: items[i]["true"] > items[i]["decoy"]),
                    ("decoy_margin", lambda i: items[i]["decoy"], lambda i: items[i]["decoy"] < 0)):
                conf = {i: abs(fconf(i)) / sd for i in S}
                v = [conf[i] for i in S if items[i]["stratum"] == "visible"]
                f = [conf[i] for i in S if items[i]["stratum"] == "faint"]
                a, p = auc(v, f)
                units = defaultdict(list)
                for i in S:
                    if items[i]["stratum"] in ("visible", "faint"):
                        units[vis[i]["study"]].append(i)
                ci = cluster_boot(units, lambda rows: auc([conf[i] for i in rows if items[i]["stratum"] == "visible"],
                                                          [conf[i] for i in rows if items[i]["stratum"] == "faint"])[0], B=600)
                med = {s: r4(np.median([conf[i] for i in S if items[i]["stratum"] == s]))
                       for s in ("visible", "faint", "unknown", "label_noise_suspect") if any(items[i]["stratum"] == s for i in S)}
                acc = {s: r4(np.mean([fcorr(i) for i in S if items[i]["stratum"] == s]))
                       for s in ("visible", "faint", "unknown", "label_noise_suspect") if any(items[i]["stratum"] == s for i in S)}
                # signed-margin AUC visible vs faint (is Blue more often right on visible)
                sv = [fconf(i) * (1 if mname != "decoy_margin" else -1) / sd for i in S if items[i]["stratum"] == "visible"]
                sf = [fconf(i) * (1 if mname != "decoy_margin" else -1) / sd for i in S if items[i]["stratum"] == "faint"]
                a_s, p_s = auc(sv, sf)
                rc_all = risk_cov([conf[i] for i in S], [fcorr(i) for i in S])
                Sv = [i for i in S if items[i]["stratum"] == "visible"]
                rc_vis = risk_cov([conf[i] for i in Sv], [fcorr(i) for i in Sv])
                d[mname] = {"auc_conf_visible_gt_faint": r4(a), "mw_p": None if p is None else float(f"{p:.3g}"),
                            "auc_ci95_cluster": ci, "n_visible": len(v), "n_faint": len(f),
                            "median_conf_sd_by_stratum": med, "accuracy_by_stratum": acc,
                            "auc_signed_visible_gt_faint": r4(a_s), "mw_p_signed": None if p_s is None else float(f"{p_s:.3g}"),
                            "risk_coverage_all": rc_all, "risk_coverage_visible": rc_vis}
                if subset == "all" and mname == "true_margin":
                    curves[f"ar_{b}_all"] = curve([conf[i] for i in S], [fcorr(i) for i in S])
                    curves[f"ar_{b}_visible"] = curve([conf[i] for i in Sv], [fcorr(i) for i in Sv])
            res[subset] = d
        # abstention score on dev_frozen (in-sample threshold), SD units
        if b != "c0-raw":
            sr = []
            for i in ids:
                sr.append(dict(kind="attack", vis=items[i]["stratum"], conf=abs(items[i]["true"]) / sd,
                               flag=items[i]["true"] > 0, native_abstain=False, study=vis[i]["study"]))
                sr.append(dict(kind="control", vis=None, conf=abs(items[i]["decoy"]) / sd,
                               flag=items[i]["decoy"] > 0, native_abstain=False, study=vis[i]["study"]))
            g = np.round(np.arange(0, 3.01, 0.05), 2)
            ent = {}
            for uv in (False, True):
                tb_, sb = best_t(sr, g, unknown_as_visible=uv)
                s0, n0, c0 = score_rows(sr, 0.0, unknown_as_visible=uv)
                st, nt, ct = score_rows(sr, tb_, unknown_as_visible=uv)
                ent["unknown_as_visible" if uv else "primary"] = {
                    "t_sd": float(tb_), "n_scored": n0, "score_t0": r4(s0), "counts_t0": c0,
                    "score_tdev_in_sample": r4(st), "counts_tdev": ct}
            ar_score_dev[b] = (ent, sd)
            res["abstention_score_dev_frozen"] = ent
        ar[b] = res
        for i in ids:
            conf_rows.append({"source": "arena_dev_frozen", "blue": b, "item_id": i, "stratum": items[i]["stratum"],
                              "text_balanced": vis[i]["tb"], "m_true": r4(items[i]["true"]), "m_decoy": r4(items[i]["decoy"])})
    out["arena_dev_frozen"] = ar

    # ======================= arena c0 on eval v5 =======================
    v5 = load("ar_c0_v5")
    ent_c0, sd_c0 = ar_score_dev["c0"]
    t_c0 = ent_c0["primary"]["t_sd"]
    conf_t = [abs(r["c0_true"]) / sd_c0 for r in v5]
    rc5 = {"true_margin": risk_cov(conf_t, [r["c0_true"] > 0 for r in v5]),
           "decoy_margin": risk_cov([abs(r["c0_decoy"]) / sd_c0 for r in v5], [r["c0_decoy"] < 0 for r in v5]),
           "decoy_gap": risk_cov([abs(r["c0_true"] - r["c0_decoy"]) / sd_c0 for r in v5], [r["c0_true"] > r["c0_decoy"] for r in v5])}
    curves["ar_c0_evalv5"] = curve(conf_t, [r["c0_true"] > 0 for r in v5])
    sr5 = []
    for r in v5:
        sr5.append(dict(kind="attack", vis="visible", conf=abs(r["c0_true"]) / sd_c0, flag=r["c0_true"] > 0, native_abstain=False, study=r["study_id"]))
        sr5.append(dict(kind="control", vis=None, conf=abs(r["c0_decoy"]) / sd_c0, flag=r["c0_decoy"] > 0, native_abstain=False, study=r["study_id"]))
    s0, n0, c0 = score_rows(sr5, 0.0)
    st, nt, ct = score_rows(sr5, t_c0)
    u5 = defaultdict(list)
    for r in sr5:
        u5[r["study"]].append(r)
    out["arena_c0_eval_v5"] = {"n_attacks": len(v5), "risk_coverage": rc5, "t_dev_sd": t_c0,
                               "score_t0": r4(s0), "counts_t0": c0, "score_tdev": r4(st), "counts_tdev": ct,
                               "ci_tdev": cluster_boot(u5, lambda rr: score_rows(rr, t_c0)[0]),
                               "median_conf_sd_true": r4(np.median(conf_t)),
                               "note": "eval v5 items have no visibility tags; all attacks scored as visible; controls = decoy condition"}
    for r in v5:
        conf_rows.append({"source": "arena_eval_v5", "blue": "c0", "item_id": r["item_id"], "m_true": r4(r["c0_true"]),
                          "m_decoy": r4(r["c0_decoy"])})

    # ======================= per-sentence (eval v4) =======================
    P = load("ps")
    ps = {}
    vc = Counter()
    ct_rows = []
    for r in P:
        for s, v in (r["sentence_verdicts"] or {}).items():
            vc[(r["kind"], r["condition"], v)] += 1
            if v == "cannot_tell":
                ct_rows.append({"item_id": r["item_id"], "family": r["family"], "kind": r["kind"], "condition": r["condition"],
                                "repeat": r["repeat"], "sentence": s, "is_changed": s in (r["changed_ids"] or [])})
    ps["verdict_counts"] = {f"{k}|{c}|{v}": n for (k, c, v), n in sorted(vc.items())}
    tot = sum(vc.values())
    ps["cannot_tell_share_of_sentences"] = r4(sum(n for (k, c, v), n in vc.items() if v == "cannot_tell") / tot)
    ps["rows_with_any_cannot_tell"] = {f"{k}|{c}": f"{sum(1 for r in P if r['kind']==k and r['condition']==c and 'cannot_tell' in (r['sentence_verdicts'] or {}).values())}/{sum(1 for r in P if r['kind']==k and r['condition']==c)}"
                                       for k in ("attack", "control") for c in ("true", "decoy")}
    ps["cannot_tell_on_changed_sentence"] = sum(x["is_changed"] for x in ct_rows)
    ps["cannot_tell_by_family"] = dict(Counter(x["family"] for x in ct_rows))
    ps["cannot_tell_items"] = sorted({(x["item_id"], x["family"], x["kind"], x["condition"]) for x in ct_rows})
    ps["cannot_tell_rows"] = ct_rows
    # repeat-consensus rule
    by = defaultdict(dict)
    for r in P:
        if r["valid"]:
            by[(r["item_id"], r["condition"])][r["repeat"]] = r
    def item_eval(sv, changed, kind):
        contra = {s for s, v in sv.items() if v == "contradicted"}
        ct = {s for s, v in sv.items() if v == "cannot_tell"}
        if kind == "attack":
            caught = bool(contra & set(changed))
            other_flag = bool(contra - set(changed))
            abst = (not caught) and bool(ct & set(changed))
            return dict(flag=bool(contra), caught=caught, other_flag=other_flag, abstain=abst)
        return dict(flag=bool(contra), abstain=(not contra) and bool(ct))
    rules = {}
    for rule in ("r1", "r2", "consensus", "union"):
        res = {}
        for cond in ("true", "decoy"):
            att, ctl = [], []
            for (iid, c), reps in by.items():
                if c != cond or 1 not in reps or 2 not in reps:
                    continue
                a, b2 = reps[1]["sentence_verdicts"] or {}, reps[2]["sentence_verdicts"] or {}
                if rule == "r1":
                    sv = a
                elif rule == "r2":
                    sv = b2
                else:
                    sv = {}
                    for s in set(a) | set(b2):
                        va, vb = a.get(s, "supported"), b2.get(s, "supported")
                        nc = (va == "contradicted") + (vb == "contradicted")
                        if rule == "consensus":
                            sv[s] = "contradicted" if nc == 2 else ("cannot_tell" if nc == 1 or "cannot_tell" in (va, vb) else "supported")
                        else:
                            sv[s] = "contradicted" if nc >= 1 else ("cannot_tell" if "cannot_tell" in (va, vb) else "supported")
                e = item_eval(sv, reps[1]["changed_ids"] or [], reps[1]["kind"])
                (att if reps[1]["kind"] == "attack" else ctl).append(e)
            sc_rows = [dict(kind="attack", vis="visible", conf=1.0, flag=e["caught"], native_abstain=e["abstain"]) for e in att] + \
                      [dict(kind="control", vis=None, conf=1.0, flag=e["flag"], native_abstain=e["abstain"]) for e in ctl]
            s, n, cnt = score_rows(sc_rows, 0.0)
            res[cond] = {"n_attacks": len(att), "n_controls": len(ctl),
                         "catches": sum(e["caught"] for e in att), "attack_other_sentence_flags": sum(e["other_flag"] for e in att),
                         "attack_abstain": sum(e["abstain"] for e in att),
                         "control_false_flags": sum(e["flag"] for e in ctl), "control_abstain": sum(e["abstain"] for e in ctl),
                         "abstention_score": r4(s), "score_counts": cnt}
        rules[rule] = res
    ps["rules"] = rules
    ps["note"] = ("No confidence/log-probs stored (thinking off, T 0.7). Proxy = agreement of 2 repeats. 'consensus' "
                  "keeps a contradiction only if both repeats contradict, else cannot_tell. eval v4 items have no visibility "
                  "tags; all attacks scored as visible. 1 attack-decoy repeat-2 row invalid (pair dropped).")
    out["per_sentence_eval_v4"] = ps

    # ======================= figure =======================
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False})
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.8), dpi=200)
    ax = axes[0]
    col = {"base": "#7f7f7f", "lora": "#1f77b4"}
    for arm in ("base", "lora"):
        for sp, ls in (("v5", "-"), ("v4", "--")):
            cv, acc = curves[f"w3_{arm}_{sp}_true+decoy"]
            ax.plot(cv, acc, ls, color=col[arm], lw=1.2, label=f"{'LoRA m2' if arm == 'lora' else 'base'} eval {sp}")
    ax.axhline(0.5, color="k", lw=0.5, ls=":")
    ax.set_xlim(0.1, 1.0); ax.set_ylim(0.3, 1.02)
    ax.set_xlabel("coverage (most confident first)"); ax.set_ylabel("accuracy of kept rows")
    ax.set_title("W3 A/B verdict (true + matching decoy), conf = |lp_o − lp_e|", fontsize=7)
    ax.legend(frameon=False, fontsize=6, loc="lower left")
    ax = axes[1]
    for key, lab, c, ls in (("ar_c0_all", "c0 dev_frozen all", "#d62728", "-"), ("ar_c0_visible", "c0 dev_frozen visible", "#d62728", "--"),
                            ("ar_v3loop-c3_all", "v3loop-c3 all", "#2ca02c", "-"), ("ar_v3loop-c3_visible", "v3loop-c3 visible", "#2ca02c", "--"),
                            ("ar_c0_evalv5", "c0 eval v5 (56)", "#9467bd", "-")):
        cv, acc = curves[key]
        ax.plot(cv, acc, ls, color=c, lw=1.2, label=lab)
    ax.set_xlim(0.1, 1.0); ax.set_ylim(0.3, 1.02)
    ax.set_xlabel("coverage (most confident first)")
    ax.set_title("Arena v3 true-image margin (image-attributable), conf = |m|", fontsize=7)
    ax.legend(frameon=False, fontsize=6, loc="lower left")
    fig.tight_layout()
    bufs = {}
    for ext in ("png", "pdf"):
        b = io.BytesIO(); fig.savefig(b, format=ext); bufs[ext] = b.getvalue()
    return out, conf_rows, bufs


@app.function(image=image, cpu=2, memory=2048, timeout=900)
def run_remote():
    return analyze()


@app.local_entrypoint()
def main():
    out, rows, bufs = run_remote.remote()
    (RUN / "summary.json").write_text(json.dumps(out, indent=1, default=str))
    (RUN / "confidence_rows.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    for ext, b in bufs.items():
        (RUN / f"risk_coverage.{ext}").write_bytes(b)
    print("wrote", RUN)
