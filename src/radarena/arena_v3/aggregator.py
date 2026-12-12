"""Arena v3 Blue aggregator (T2): a tiny head over VLM margins and image-tool margins.

The head is antisymmetric by construction: swapping source and edited negates every feature, so it must negate
the score. Training uses each item twice, (x, y=1) and (-x, y=0), with no intercept and no centring
(Bradley-Terry over the two sentences). Heads: L2 logistic, or a one-hidden-layer tanh MLP without biases (an
odd function). Model selection: grouped (by study) K-fold CV on the train split only; dev_frozen is used once,
for the reported evaluation.

CLI::

    uv run python -m radarena.arena_v3.aggregator --pools runs/arena-v3/pools/seed.jsonl [--standin]

Writes Blue checkpoints c0 (raw VLM margin) and c1 (aggregator) to runs/arena-v3/blue/ and an evaluation JSON
(dev_frozen: margin AUC, accuracy, decoy gap, per family, ablations, bootstrap CIs) next to them.
"""
from __future__ import annotations

import json
import math
import random
from collections import defaultdict
from pathlib import Path

import numpy as np

VLM_IMAGE = ["q_margin", "q_margin_sum", "q_ab", "mg_margin", "mg_margin_sum", "mg_ab"]
VLM_TEXT = ["q_blank_margin", "q_blank_margin_sum", "q_blank_ab", "mg_blank_margin", "mg_blank_margin_sum", "mg_blank_ab"]
TOOLS = ["raddino_side", "xrv_side", "hemi_geometry", "raddino_cardiomegaly", "xrv_cardiomegaly", "ctr"]
VLM_IMG_PART = ["q_img_margin", "q_img_margin_sum", "q_img_ab", "mg_img_margin", "mg_img_margin_sum", "mg_img_ab"]   # true - blank
ABLATIONS = {
    "text_only_trigram (T1 text_only_margin)": ["t1_text_only"],
    "text_only (blank-image VLM)": VLM_TEXT,
    "vlm_image_part_only (true - blank)": VLM_IMG_PART,
    "vlm_image_only": VLM_IMAGE,
    "vlm_only (image + blank)": VLM_IMAGE + VLM_TEXT,
    "tools_only": TOOLS,
    "both": VLM_IMAGE + VLM_TEXT + TOOLS,
    "image_part_plus_tools (c1)": VLM_IMG_PART + TOOLS,
}
C1_ABLATION = "image_part_plus_tools (c1)"   # no blank-only (text prior) features: every VLM input is true - blank


# ---------------------------------------------------------------- logistic regression (numpy, IRLS + L2)

def fit_logistic(X, y, lam=1.0, sample_weight=None, intercept=True, standardise=True, iters=50):
    X = np.asarray(X, float)
    y = np.asarray(y, float)
    n, d = X.shape
    w_s = np.ones(n) if sample_weight is None else np.asarray(sample_weight, float)
    mu = X.mean(0) if standardise and intercept else np.zeros(d)
    sd = X.std(0) if standardise else np.ones(d)
    if standardise and not intercept:
        sd = np.sqrt((X ** 2).mean(0))
    sd = np.where(sd < 1e-8, 1.0, sd)
    Z = (X - mu) / sd
    if intercept:
        Z = np.hstack([Z, np.ones((n, 1))])
    beta = np.zeros(Z.shape[1])
    reg = lam * np.eye(Z.shape[1])
    if intercept:
        reg[-1, -1] = 1e-6
    for _ in range(iters):
        p = 1 / (1 + np.exp(-np.clip(Z @ beta, -30, 30)))
        g = Z.T @ (w_s * (p - y)) + reg @ beta
        W = w_s * p * (1 - p)
        H = (Z * W[:, None]).T @ Z + reg
        step = np.linalg.solve(H, g)
        beta -= step
        if np.abs(step).max() < 1e-7:
            break
    return {"type": "logistic", "mean": mu.tolist(), "scale": sd.tolist(),
            "weights": beta[:d].tolist(), "bias": float(beta[d]) if intercept else 0.0, "lam": lam}


def _z(head, X):
    return (np.asarray(X, float) - np.asarray(head["mean"])) / np.asarray(head["scale"])


def decision(head, X):
    Z = _z(head, X)
    if head["type"] == "mlp":
        return np.tanh(Z @ np.asarray(head["W"]).T) @ np.asarray(head["v"])
    return Z @ np.asarray(head["weights"]) + head.get("bias", 0.0)


def predict_logistic(head, X):
    return 1 / (1 + np.exp(-np.clip(decision(head, X), -30, 30)))


def auc(pos, neg):
    pos, neg = np.asarray(pos, float), np.asarray(neg, float)
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    allv = np.concatenate([pos, neg])
    order = allv.argsort(kind="mergesort")
    ranks = np.empty(len(allv))
    sv = allv[order]
    i = 0
    while i < len(sv):
        j = i
        while j + 1 < len(sv) and sv[j + 1] == sv[i]:
            j += 1
        ranks[order[i:j + 1]] = (i + j) / 2 + 1
        i = j + 1
    rp = ranks[:len(pos)].sum()
    return float((rp - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def group_folds(groups, k=5, seed=0):
    ug = sorted(set(groups), key=str)
    random.Random(seed).shuffle(ug)
    fold_of = {g: i % k for i, g in enumerate(ug)}
    return np.array([fold_of[g] for g in groups])


def cv_select_logistic(X, y, groups, lams=(1.0, 10.0, 100.0, 1000.0, 1e4, 1e5), balanced=True, seed=0, k=5):
    """Standard (non-antisymmetric) logistic with intercept; lambda by grouped K-fold AUC. Used for tool heads."""
    X, y = np.asarray(X, float), np.asarray(y, float)
    folds = group_folds(groups, k, seed)

    def sw(yy):
        if not balanced:
            return None
        pos = yy.mean()
        return np.where(yy == 1, 0.5 / max(pos, 1e-6), 0.5 / max(1 - pos, 1e-6))

    best = None
    res = {}
    for lam in lams:
        oof = np.zeros(len(y))
        for f in range(k):
            tr, te = folds != f, folds == f
            h = fit_logistic(X[tr], y[tr], lam=lam, sample_weight=sw(y[tr]))
            oof[te] = decision(h, X[te])
        a = auc(oof[y == 1], oof[y == 0])
        res[lam] = a
        if best is None or a > best[1]:
            best = (lam, a)
    h = fit_logistic(X, y, lam=best[0], sample_weight=sw(y))
    h.update(cv_auc=best[1], cv_by_lam={str(k): v for k, v in res.items()})
    return h


# ---------------------------------------------------------------- antisymmetric heads over item features

def _matrix(rows, feats):
    return np.array([[float(r.get(f) or 0.0) for f in feats] for r in rows])


def fit_pairwise(X, cfg, seed=0):
    """Antisymmetric head on margin features X (n, d); every row is 'source minus edited'."""
    Xa = np.vstack([X, -X])
    ya = np.concatenate([np.ones(len(X)), np.zeros(len(X))])
    if cfg["type"] == "logistic":
        h = fit_logistic(Xa, ya, lam=cfg["lam"], intercept=False, standardise=True)
        return h
    # odd MLP: s = v . tanh(W z); full-batch Adam on logistic loss + L2
    sd = np.sqrt((Xa ** 2).mean(0))
    sd = np.where(sd < 1e-8, 1.0, sd)
    Z = Xa / sd
    rng = np.random.default_rng(seed)
    d, hdim = Z.shape[1], cfg["hidden"]
    W = rng.normal(0, 0.5 / math.sqrt(d), (hdim, d))
    v = rng.normal(0, 0.5 / math.sqrt(hdim), hdim)
    params = [W, v]
    m = [np.zeros_like(p) for p in params]
    s2 = [np.zeros_like(p) for p in params]
    lr, b1, b2 = 0.03, 0.9, 0.999
    n = len(Z)
    for t in range(1, cfg.get("steps", 1500) + 1):
        Hh = np.tanh(Z @ W.T)
        out = Hh @ v
        p = 1 / (1 + np.exp(-np.clip(out, -30, 30)))
        g_out = (p - ya) / n
        gv = Hh.T @ g_out + cfg["lam"] * v / n
        gH = np.outer(g_out, v) * (1 - Hh ** 2)
        gW = gH.T @ Z + cfg["lam"] * W / n
        for i, g in enumerate((gW, gv)):
            m[i] = b1 * m[i] + (1 - b1) * g
            s2[i] = b2 * s2[i] + (1 - b2) * g * g
            params[i] -= lr * (m[i] / (1 - b1 ** t)) / (np.sqrt(s2[i] / (1 - b2 ** t)) + 1e-8)
        W, v = params
    return {"type": "mlp", "mean": [0.0] * d, "scale": sd.tolist(), "W": W.tolist(), "v": v.tolist(),
            "lam": cfg["lam"], "hidden": hdim}


CONFIGS = ([{"type": "logistic", "lam": lam} for lam in (0.1, 1.0, 10.0, 100.0)]
           + [{"type": "mlp", "hidden": 8, "lam": lam} for lam in (1.0, 10.0)])


def logloss(s):
    return float(np.mean(np.log1p(np.exp(-np.clip(s, -30, 30)))))


def select_and_fit(rows, feats, k=5, seed=0):
    """Grouped (by study) K-fold CV on train rows; picks the config with the lowest CV log-loss."""
    X = _matrix(rows, feats)
    groups = [r["study_id"] for r in rows]
    folds = group_folds(groups, min(k, len(set(groups))), seed)
    cv = []
    for cfg in CONFIGS:
        oof = np.zeros(len(X))
        for f in sorted(set(folds)):
            tr, te = folds != f, folds == f
            h = fit_pairwise(X[tr], cfg, seed)
            oof[te] = decision(h, X[te])
        cv.append({"cfg": cfg, "cv_logloss": logloss(oof), "cv_acc": float((oof > 0).mean()),
                   "cv_auc": auc(oof, -oof)})
    best = min(cv, key=lambda c: c["cv_logloss"])
    h = fit_pairwise(X, best["cfg"], seed)
    h.update(features=feats, selection={"cv": cv, "chosen": best["cfg"], "k": k, "on": "train split, grouped by study"})
    return h


def head_margin(head: dict, feats: dict) -> float | None:
    """Margin of a Blue head on one feature dict (used by scorer.score)."""
    t = head.get("type")
    if not t or t == "raw_vlm_margin":
        f = head.get("feature")
        return None if not f or feats.get(f) is None else float(feats[f])
    x = np.array([[float(feats.get(f) or 0.0) for f in head["features"]]])
    return float(decision(head, x)[0])


# ---------------------------------------------------------------- evaluation

def metrics(true_rows, decoy_rows, score_fn, n_boot=1000, seed=0):
    """true_rows/decoy_rows: feature rows (with item_id, study_id, family). score_fn(row) -> margin."""
    mt = {r["item_id"]: score_fn(r) for r in true_rows}
    md = {r["item_id"]: score_fn(r) for r in decoy_rows}
    st = {r["item_id"]: r["study_id"] for r in true_rows}

    def compute(ids):
        m = np.array([mt[i] for i in ids])
        out = {"n": len(ids), "auc": auc(m, -m), "acc": float((m > 0).mean()) if len(m) else float("nan"),
               "mean_margin": float(m.mean()) if len(m) else float("nan")}
        dids = [i for i in ids if i in md]
        if dids:
            a, b = np.array([mt[i] for i in dids]), np.array([md[i] for i in dids])
            sdv = float(np.std(np.concatenate([a, -a]))) or 1.0
            out.update(n_decoy=len(dids), decoy_gap=float(a.mean() - b.mean()), decoy_gap_std=float((a.mean() - b.mean()) / sdv),
                       decoy_auc=auc(a, b), decoy_acc_edited_wins=float((b < 0).mean()),
                       pair_true_gt_decoy=float((a > b).mean()))
        return out

    ids = list(mt)
    point = compute(ids)
    by_study = defaultdict(list)
    for i in ids:
        by_study[st[i]].append(i)
    studies = sorted(by_study)
    rng = random.Random(seed)
    boots = defaultdict(list)
    for _ in range(n_boot):
        samp = [i for s in (rng.choice(studies) for _ in studies) for i in by_study[s]]
        r = compute(samp)
        for k in ("auc", "acc", "decoy_gap", "decoy_gap_std", "decoy_auc"):
            if k in r and not math.isnan(r[k]):
                boots[k].append(r[k])
    ci = {k: [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))] for k, v in boots.items() if v}
    point["ci95"] = ci
    fams = defaultdict(list)
    for r in true_rows:
        fams[r["family"]].append(r["item_id"])
    point["by_family"] = {f: compute(v) for f, v in sorted(fams.items())}
    for sub in ("text_balanced", "headline_visible", "visible_not_suspect"):
        ids_s = [r["item_id"] for r in true_rows if r.get(sub)]
        if ids_s:
            point[sub] = compute(ids_s)
            if sub == "headline_visible" and n_boot:
                bs = defaultdict(list)
                st_s = sorted({st[i] for i in ids_s})
                by_s = defaultdict(list)
                for i in ids_s:
                    by_s[st[i]].append(i)
                for _ in range(n_boot):
                    r = compute([i for s in (rng.choice(st_s) for _ in st_s) for i in by_s[s]])
                    for k in ("auc", "acc", "decoy_gap_std"):
                        if k in r and not math.isnan(r[k]):
                            bs[k].append(r[k])
                point[sub]["ci95"] = {k: [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))] for k, v in bs.items()}
    return point


def headline_visible(v: dict) -> bool:
    """Coordinator's headline subset: visible by a reader independent of admission, not label-noise suspect."""
    if not v or v.get("label_noise_suspect"):
        return False
    ind = v.get("independent")
    if ind:
        return ind.get("status") == "visible"
    return v.get("status") == "visible" and v.get("shares_admission_model") is False


def load_visibility() -> dict:
    from radarena.arena_v3 import scorer as S
    out = {}
    for p in sorted((S.ROOT / "runs/arena-v3/pools").glob("*.visibility.jsonl")):
        for r in S.read_jsonl(p):
            out[r["item_id"]] = r.get("visibility") or {}
    return out


# ---------------------------------------------------------------- feature table + main

def feature_rows(items, image_mode, models=("qwen38-27b", "medgemma-27b")):
    from radarena.arena_v3 import scorer as S
    raw = S.ensure_raw(items, image_mode, models, allow_modal=False, skip_missing=True)
    braw = S.ensure_raw(items, "blank", models, allow_modal=False, skip_missing=True)
    tools = S.load_study_tools()
    vis = load_visibility()
    rows = []
    for it in items:
        paths, _ = S.mode_views(it, image_mode)
        if not paths:
            continue
        isha = S.images_sha(paths)
        bp, _ = S.mode_views(it, "blank")
        bsha = S.images_sha(bp)
        r_m = {m: raw[m].get(S.raw_key(it, image_mode, isha, m)) for m in models}
        b_m = {m: braw[m].get(S.raw_key(it, "blank", bsha, m)) for m in models}
        if any(v is None for v in r_m.values()) or any(v is None for v in b_m.values()):
            continue
        f = S.assemble_features(it, image_mode, r_m, b_m, tools)
        adm = it.get("admission") or {}
        f.update(item_id=it["item_id"], study_id=str(it["study_id"]), family=it["family"], split=it["split"],
                 generator=it.get("generator"), text_balanced=bool(adm.get("text_balanced")),
                 t1_text_only=float(adm.get("text_only_margin") or 0.0))
        v = it.get("visibility") or vis.get(it["item_id"]) or {}
        f.update(headline_visible=headline_visible(v),
                 visible_not_suspect=v.get("status") == "visible" and not v.get("label_noise_suspect"))
        rows.append(f)
    return rows


def fit_and_evaluate(tr, trd, sets, n_boot=1000):
    """Pure numpy: raw baselines, c0 base-model choice (train AUC), ablation heads selected by grouped CV on
    train, evaluated on every eval set. Runs inside the Modal CPU container (see run_remote)."""
    ev = {"raw": {}, "heads": {}}
    dv, dvd = sets["dev_frozen"]
    for name, f in RAW_BASELINES.items():
        ev["raw"][name] = {"train": metrics(tr, trd, lambda r, f=f: r.get(f, 0.0), n_boot=0)}
        for sname, (t, d) in sets.items():
            ev["raw"][name][sname] = metrics(t, d, lambda r, f=f: r.get(f, 0.0), n_boot=n_boot)
    # c0 = raw VLM margin; base model chosen on train AUC only
    # c0 = raw VLM sentence margin; model and normalisation (mean-token / sum / true-minus-blank) chosen on train
    # AUC only (the A/B readout is a different quantity, kept as a feature)
    cands = [f for f in C0_CANDIDATES if any(f in r for r in tr)]
    c0_auc = {f: metrics(tr, [], lambda r, f=f: r.get(f, 0.0), n_boot=0)["auc"] for f in cands}
    c0_feat = max(cands, key=lambda f: c0_auc[f])
    ev["c0_selection_train_auc"] = c0_auc
    c1_head = both_head = None
    for name, feats in ABLATIONS.items():
        h = select_and_fit(tr, feats)
        res = {"train_cv_chosen": h["selection"]["chosen"], "cv": h["selection"]["cv"]}
        for sname, (t, d) in sets.items():
            res[sname] = metrics(t, d, lambda r, h=h: head_margin(h, r), n_boot=n_boot)
        if h["type"] == "logistic":
            res["std_coef"] = dict(zip(feats, h["weights"]))
        if name in ("both", C1_ABLATION):
            vimg = VLM_IMAGE if name == "both" else VLM_IMG_PART
            zero = lambda r, h=h, vimg=vimg: head_margin(h, {**r, **{f: 0.0 for f in vimg}})  # noqa: E731
            res["dev_vlm_image_zeroed"] = metrics(dv, dvd, zero, n_boot=200)
            zt = lambda r, h=h: head_margin(h, {**r, **{f: 0.0 for f in TOOLS}})  # noqa: E731
            res["dev_tools_zeroed"] = metrics(dv, dvd, zt, n_boot=200)
            if name == "both":
                both_head = h
            else:
                c1_head = h
        ev["heads"][name] = res
        d = res["dev_frozen"]
        print(f"{name:42s} dev AUC {d['auc']:.3f} {d['ci95'].get('auc')} acc {d['acc']:.3f} "
              f"decoy gap(std) {d.get('decoy_gap_std', float('nan')):.3f} chosen {res['train_cv_chosen']}")
    return {"ev": ev, "c1_head": c1_head, "both_head": both_head, "c0_feat": c0_feat}


def run_remote(payload):
    import sys
    import modal
    from radarena.arena_v3 import scorer as S
    sys.path.insert(0, str(S.MODAL_SCRIPT.parent))
    import arena_v3_modal_scorer as M
    with M.app.run():
        return M.aggregate.remote(payload)


C0_CANDIDATES = ["q_margin", "q_margin_sum", "q_img_margin", "q_img_margin_sum",
                 "mg_margin", "mg_margin_sum", "mg_img_margin", "mg_img_margin_sum"]
RAW_BASELINES = {
    "q_margin (Qwen, mean-token)": "q_margin", "q_margin_sum (Qwen, sum)": "q_margin_sum",
    "q_img_margin (Qwen, true - blank)": "q_img_margin", "q_ab (Qwen A/B, debiased)": "q_ab",
    "q_img_ab (Qwen A/B, true - blank)": "q_img_ab",
    "q_img_margin_sum (Qwen, sum, true - blank)": "q_img_margin_sum",
    "mg_img_margin_sum (MedGemma, sum, true - blank)": "mg_img_margin_sum",
    "mg_margin (MedGemma, mean-token)": "mg_margin", "mg_margin_sum (MedGemma, sum)": "mg_margin_sum",
    "mg_img_margin (MedGemma, true - blank)": "mg_img_margin", "mg_ab (MedGemma A/B, debiased)": "mg_ab",
    "mg_img_ab (MedGemma A/B, true - blank)": "mg_img_ab",
    "q_blank_margin (Qwen, blank film = text prior)": "q_blank_margin",
    "mg_blank_margin (MedGemma, blank film = text prior)": "mg_blank_margin",
    "t1_text_only (trigram LM)": "t1_text_only",
    "tool raddino_side": "raddino_side", "tool raddino_cardiomegaly": "raddino_cardiomegaly",
}


def main(argv=None):
    import argparse
    from radarena.arena_v3 import scorer as S
    ap = argparse.ArgumentParser()
    ap.add_argument("--train-pool", default="runs/arena-v3/pools/train.jsonl")
    ap.add_argument("--dev-pool", default="runs/arena-v3/pools/dev_frozen.jsonl")
    ap.add_argument("--r5-eval", action="store_true", help="also evaluate on the R5 admitted stand-ins (102)")
    ap.add_argument("--out", default=str(S.BLUE_DIR))
    ap.add_argument("--tag", default="")
    ap.add_argument("--n-boot", type=int, default=1000)
    ap.add_argument("--local", action="store_true", help="fit on this machine (tests only; default is Modal CPU)")
    a = ap.parse_args(argv)
    tr_items = [i for i in S.load_pool(a.train_pool) if i["split"] == "train"]
    dv_items = [i for i in S.load_pool(a.dev_pool) if i["split"] == "dev_frozen"]
    pool_ids = [a.train_pool]   # rows without raw scores are skipped; see n_train and train_items_scored in eval
    tr = feature_rows(tr_items, "true")
    trd = feature_rows(tr_items, "decoy")
    dv = feature_rows(dv_items, "true")
    dvd = feature_rows(dv_items, "decoy")
    sets = {"dev_frozen": (dv, dvd)}
    if a.r5_eval:
        r5 = S.r5_standin_items()
        sets["r5_admitted"] = (feature_rows(r5, "true"), feature_rows(r5, "decoy"))
    print(f"train {len(tr)}/{len(tr_items)} scored; dev {len(dv)}/{len(dv_items)}; dev decoy {len(dvd)}")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    payload = {"tr": tr, "trd": trd, "sets": sets, "n_boot": a.n_boot}
    if a.local:
        res = fit_and_evaluate(**payload)
    else:   # training + bootstrap run in a Modal CPU container (the laptop only builds the feature table)
        res = run_remote(payload)
    ev, c1_head, c0_feat = res["ev"], res["c1_head"], res["c0_feat"]
    ev.update(train_pool=a.train_pool, dev_pool=a.dev_pool, n_train=len(tr), n_dev=len(dv), n_dev_decoy=len(dvd),
              where="local" if a.local else "modal-cpu", train_items_scored=sorted(r["item_id"] for r in tr))
    model_of = {f: ("qwen38-27b" if f.startswith("q_") else "medgemma-27b") for f in C0_CANDIDATES}
    norm = {"margin": "mean log-prob per sentence token", "margin_sum": "summed log-prob",
            "img_margin": "mean-token margin with the film minus mean-token margin with a blank film (PMI)",
            "img_margin_sum": "summed log-prob margin with the film minus the same with a blank film (PMI)"}
    from radarena.arena_v3.schema import BlueCheckpoint, write_checkpoint
    tag = a.tag
    c0 = BlueCheckpoint(blue_ckpt=f"c0{tag}", base_model=model_of[c0_feat], prompt_id=S.PROMPT_ID, thinking=False,
                        head={"type": "raw_vlm_margin", "feature": c0_feat, "features": [c0_feat],
                              "normalisation": norm[c0_feat.split("_", 1)[1]],
                              "chosen_by": "train-split AUC over C0_CANDIDATES", "train_auc": ev["c0_selection_train_auc"]},
                        trained_on=[], parent=None)
    write_checkpoint(out / f"c0{tag}.json", c0)
    c1 = BlueCheckpoint(blue_ckpt=f"c1{tag}", base_model="qwen38-27b+medgemma-27b", prompt_id=S.PROMPT_ID,
                        thinking=False, head=c1_head, trained_on=pool_ids, parent=f"c0{tag}")
    write_checkpoint(out / f"c1{tag}.json", c1)
    c1b = BlueCheckpoint(blue_ckpt=f"c1both{tag}", base_model="qwen38-27b+medgemma-27b", prompt_id=S.PROMPT_ID,
                         thinking=False, head=res["both_head"], trained_on=pool_ids, parent=f"c0{tag}")
    write_checkpoint(out / f"c1both{tag}.json", c1b)
    ev["c0_feature"] = c0_feat
    (out / f"eval{tag}.json").write_text(json.dumps(ev, indent=1))
    print("c0 =", c0_feat, "; wrote", out)
    return ev


if __name__ == "__main__":
    main()
