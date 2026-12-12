"""Label-noise check for the failure gallery: out-of-fold RAD-DINO head scores per study (offline, $0).

Reuses the cached RAD-DINO embeddings and labels from P12 (runs/_scratch/sf-p12-raddino-20261206, read only)
and the heads P12 selected by CV: cardiomegaly = rd_cc_cm + LR(C=0.001), effusion side = per-hemithorax
rd_hemi_cm + LR(C=0.001). Labelled pool studies get 5-fold out-of-fold scores (the head never saw their label);
every other embedded study (P1 panel studies, unlabelled ones) is scored by a head fit on the whole pool.
Eval v4 and S5 test studies are not in the embedding set, so they get no score.

    uv run --offline --frozen --with scikit-learn python scripts/failure_gallery_raddino_check.py

Writes runs/failure-gallery/raddino_check.json only. No model calls, no network.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
P12 = ROOT / "runs/_scratch/sf-p12-raddino-20261206"
OUT = ROOT / "runs/failure-gallery/raddino_check.json"
sys.path.insert(0, str(P12))

from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold  # noqa: E402
from sklearn.pipeline import make_pipeline  # noqa: E402
from sklearn.preprocessing import StandardScaler  # noqa: E402

import labels as L  # noqa: E402  (P12 label rules: IU MeSH + report text)


def load_emb():
    E = {}
    for d in ("emb", "emb_eval"):
        for f in sorted((P12 / d).glob("chunk*.npz")):
            z = np.load(f)
            for i, u in enumerate(z["uids"]):
                E[str(u)] = {k: z[k][i].astype(np.float32) for k in ("rd_cc_cls", "rd_cc_mean", "rd_hemiL_cls",
                                                                      "rd_hemiL_mean", "rd_hemiR_cls", "rd_hemiR_mean")}
    return E


def head():
    return make_pipeline(StandardScaler(), LogisticRegression(C=0.001, class_weight="balanced", max_iter=3000))


def best_thr(y, p):
    best = (0.0, 0.5)
    for t in np.unique(p):
        pr = p >= t
        ba = (pr[y == 1].mean() + (~pr[y == 0]).mean()) / 2
        if ba > best[0]:
            best = (float(ba), float(t))
    return best[1], best[0]


def main():
    E = load_emb()
    pool, _held = L.pools()
    eval_ids = {str(u) for u in L.EVAL}
    out = {"source": str(P12.relative_to(ROOT)), "heads": {}, "studies": {}}

    # cardiomegaly
    cm = lambda u: np.concatenate([E[u]["rd_cc_cls"], E[u]["rd_cc_mean"]])
    us = [u for u in pool if u in E and L.cm_label(u) is not None]
    y = np.array([L.cm_label(u) for u in us]); X = np.stack([cm(u) for u in us])
    oof = np.zeros(len(y))
    for tr, te in StratifiedKFold(5, shuffle=True, random_state=0).split(X, y):
        oof[te] = head().fit(X[tr], y[tr]).predict_proba(X[te])[:, 1]
    thr, ba = best_thr(y, oof)
    full = head().fit(X, y)
    out["heads"]["cardiomegaly"] = {"feat": "rd_cc_cm", "head": "LR(C=0.001)", "n": int(len(y)), "pos": int(y.sum()),
                                    "oof_threshold": round(thr, 4), "oof_bal_acc": round(ba, 3)}
    oof_map = dict(zip(us, oof))
    for u in E:
        if u in eval_ids:
            continue
        p = oof_map.get(u)
        mode = "oof"
        if p is None:
            p = float(full.predict_proba(cm(u)[None])[0, 1]); mode = "full_pool_head"
        lab = L.cm_label(u) if u in L.R else None
        out["studies"].setdefault(u, {})["cardiomegaly"] = {"p": round(float(p), 4), "pred": int(p >= thr),
                                                            "report_label": lab, "mode": mode}

    # effusion side, per hemithorax
    hf = lambda u, s: np.concatenate([E[u][f"rd_hemi{s}_cls"], E[u][f"rd_hemi{s}_mean"]])
    cu, cs, cy = [], [], []
    for u in pool:
        if u not in E:
            continue
        s = L.eff_sides(u)
        if s is None:
            continue
        for side, name in (("R", "right"), ("L", "left")):
            cu.append(u); cs.append(side); cy.append(int(name in s))
    cy = np.array(cy); X = np.stack([hf(u, s) for u, s in zip(cu, cs)])
    oof = np.zeros(len(cy))
    for tr, te in StratifiedGroupKFold(5, shuffle=True, random_state=0).split(X, cy, np.array(cu)):
        oof[te] = head().fit(X[tr], cy[tr]).predict_proba(X[te])[:, 1]
    full = head().fit(X, cy)
    byu = {}
    for u, s, p in zip(cu, cs, oof):
        byu.setdefault(u, {})[s] = float(p)
    out["heads"]["effusion_side"] = {"feat": "rd_hemi_cm", "head": "LR(C=0.001)", "crops": int(len(cy)),
                                     "pos": int(cy.sum()), "rule": "side = argmax(P(effusion | hemithorax))"}
    for u in E:
        if u in eval_ids:
            continue
        d = byu.get(u)
        mode = "oof"
        if d is None:
            d = {s: float(full.predict_proba(hf(u, s)[None])[0, 1]) for s in ("L", "R")}; mode = "full_pool_head"
        sides = L.eff_sides(u) if u in L.R else None
        out["studies"].setdefault(u, {})["effusion_side"] = {
            "p_left": round(d["L"], 4), "p_right": round(d["R"], 4),
            "pred_side": "left" if d["L"] > d["R"] else "right",
            "report_sides": sorted(sides) if sides is not None else None, "mode": mode}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=0))
    print(f"wrote {OUT.relative_to(ROOT)}: {len(out['studies'])} studies; heads {out['heads']}")


if __name__ == "__main__":
    main()
