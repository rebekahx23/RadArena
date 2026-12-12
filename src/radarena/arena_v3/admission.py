"""Arena v3 admission checks (T1), all independent of the Blue model. CPU only, $0.

1. lint      red_v2.consistency_lint + family validator (done in generator.make_item).
2. text-only an in-domain interpolated trigram LM over TRAIN-split IU report sentences (leave-own-study-out).
             text_only_margin = log P(true changed sentences) - log P(edited changed sentences), in nats.
             Why this detector: the realistic text-only shortcut for this generator is *wording frequency* (real
             IU phrasing vs templated phrasing, common vs rare size words). An in-domain n-gram LM measures exactly
             that, is exact/deterministic, costs $0 and needs no network. It is weaker than an LLM at semantic
             plausibility; T2's blank-image Blue scoring is the stronger text-only check (see caveats).
             Admission: |margin| <= band; pools are then sign-balanced per family so the LM is at chance.
3. image     independent image checkers on the item's own frontal film (precomputed P12 embeddings, no Modal):
             - RAD-DINO (microsoft/rad-dino) linear heads trained here on TRAIN studies only (MeSH labels):
               cardiomegaly (rd_cc cls+mean) and per-hemithorax effusion (rd_hemi cls+mean). Train items get
               5-fold out-of-fold scores, dev_frozen items get the full-train model.
             - TorchXRayVision densenet121-res224-chex outputs (CheXpert-trained, no IU exposure) for the other
               findings (presence) and hemithorax crops (side), used only where their train AUC / side accuracy
               clears a bar.
             - P9 segmentation CTR where it exists (93 films).
             status: agree | disagree | uncertain | unavailable. Items whose check *disagrees* with the
             report-derived label are not admitted (label noise guard).
"""
from __future__ import annotations

import glob
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from radarena.red_v2 import body

ROOT = Path(__file__).resolve().parents[3]
EMB_DIR = ROOT / "runs/_scratch/sf-p12-raddino-20261206/emb"
EMB_IMAGES = ROOT / "runs/_scratch/sf-p12-raddino-20261206/images.json"
P9_FEATURES = ROOT / "runs/_scratch/sf-p9-segtools-20261206/features.jsonl"
XRV_IDX = {"atelectasis": 0, "consolidation": 1, "pneumothorax": 3, "edema": 4, "effusion": 7, "cardiomegaly": 10,
           "nodule": 14, "granuloma": 14, "opacity": 16}

TOK = re.compile(r"[a-z]+|\d+(?:\.\d+)?|[^\sa-z\d]")


def tokens(text):
    return ["<s>", "<s>"] + TOK.findall(body(text).lower()) + ["</s>"]


# ---------------------------------------------------------------- text-only LM

class TrigramLM:
    """Interpolated trigram LM with absolute discounting-style add-k smoothing; leave-one-study-out scoring."""

    def __init__(self, studies, lambdas=(0.6, 0.3, 0.1), k=0.1):
        self.l3, self.l2, self.l1 = lambdas
        self.k = k
        self.c3, self.c2, self.c1 = Counter(), Counter(), Counter()
        self.h2, self.h1 = Counter(), Counter()
        self.per_study = {}
        for s in studies:
            loc = (Counter(), Counter(), Counter(), Counter(), Counter())
            for t in s["sentences"]:
                tk = tokens(t["text"])
                for i in range(2, len(tk)):
                    loc[0][(tk[i - 2], tk[i - 1], tk[i])] += 1
                    loc[1][(tk[i - 1], tk[i])] += 1
                    loc[2][tk[i]] += 1
                    loc[3][(tk[i - 2], tk[i - 1])] += 1
                    loc[4][tk[i - 1]] += 1
            self.c3.update(loc[0]); self.c2.update(loc[1]); self.c1.update(loc[2])
            self.h2.update(loc[3]); self.h1.update(loc[4])
            self.per_study[s["study_id"]] = loc + (sum(loc[2].values()),)
        self.N = sum(self.c1.values())
        self.V = len(self.c1) + 1

    def logp_tokens(self, tk, exclude=None):
        loc = self.per_study.get(exclude) if exclude else None
        lp = 0.0
        for i in range(2, len(tk)):
            a, b, w = tk[i - 2], tk[i - 1], tk[i]
            c3, h2 = self.c3[(a, b, w)], self.h2[(a, b)]
            c2, h1 = self.c2[(b, w)], self.h1[b]
            c1, N = self.c1[w], self.N
            if loc:
                c3 -= loc[0][(a, b, w)]; h2 -= loc[3][(a, b)]; c2 -= loc[1][(b, w)]; h1 -= loc[4][b]
                c1 -= loc[2][w]; N -= loc[5]
            p1 = (c1 + 1) / (N + self.V)
            p2 = c2 / h1 if h1 > 0 else p1
            p3 = c3 / h2 if h2 > 0 else p2
            lp += math.log(self.l3 * p3 + self.l2 * p2 + self.l1 * p1)
        return lp

    def logp(self, text, exclude=None):
        return self.logp_tokens(tokens(text), exclude)


def text_only_check(item, lm):
    old = {s["id"]: s["text"] for s in item.report_source}
    new = {s["id"]: s["text"] for s in item.report_edited}
    ex = item.study_id
    src = sum(lm.logp(old[i], ex) for i in item.changed_ids if i in old)
    edt = sum(lm.logp(new[i], ex) for i in item.changed_ids if i in new)
    ps, pe = lm.logp(item.sentence_source, ex), lm.logp(item.sentence_edited, ex)
    ns, ne = len(tokens(item.sentence_source)) - 2, len(tokens(item.sentence_edited)) - 2
    return {"detector": "iu_train_trigram_lm_v1", "margin_changed": round(src - edt, 3),
            "margin_sentence": round(ps - pe, 3), "margin_sentence_per_token": round(ps / ns - pe / ne, 4)}


# ---------------------------------------------------------------- image checks

def load_embeddings(uids=None):
    keys = ("rd_cc_cls", "rd_cc_mean", "rd_hemiR_cls", "rd_hemiR_mean", "rd_hemiL_cls", "rd_hemiL_mean",
            "xrv_full_out", "xrv_hemiR_out", "xrv_hemiL_out")
    out = {k: [] for k in keys}
    ids = []
    files = sorted(glob.glob(str(EMB_DIR / "*.npz")))
    if not files:
        raise FileNotFoundError(
            f"RAD-DINO embedding cache missing at {EMB_DIR}; rebuild it with "
            "runs/_scratch/sf-p12-raddino-20261206/embed_modal.py before image admission."
        )
    for f in files:
        d = np.load(f)
        u = [str(x) for x in d["uids"]]
        m = np.array([uids is None or x in uids for x in u])
        ids += [x for x, k in zip(u, m) if k]
        for k in keys:
            out[k].append(d[k][m].astype(np.float32))
    out = {k: np.concatenate(v) for k, v in out.items()}
    films = {r["uid"]: r["filename"] for r in json.loads(EMB_IMAGES.read_text())}
    return ids, out, films


def _auc(pos, neg):
    pos, neg = np.asarray(pos), np.asarray(neg)
    if not len(pos) or not len(neg):
        return float("nan")
    allv = np.concatenate([pos, neg])
    ranks = allv.argsort().argsort() + 1
    return float((ranks[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


class ImageChecker:
    def __init__(self, train_ids, mesh, labels_fn, seed=0):
        from sklearn.linear_model import LogisticRegression
        from sklearn.model_selection import GroupKFold, StratifiedKFold
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import StandardScaler
        self.ids, E, self.films = load_embeddings()
        self.row = {u: i for i, u in enumerate(self.ids)}
        self.E = E
        train = [u for u in train_ids if u in self.row]
        self.train_set = set(train)
        self.report = {}

        def lr():
            return make_pipeline(StandardScaler(), LogisticRegression(C=0.01, class_weight="balanced", max_iter=2000))

        # --- cardiomegaly head
        Xcm = np.concatenate([E["rd_cc_cls"], E["rd_cc_mean"]], 1)
        y, rows = [], []
        for u in train:
            lab = cm_label(mesh.get(u, []))
            if lab is not None:
                y.append(lab); rows.append(self.row[u])
        y, rows = np.array(y), np.array(rows)
        self.cm_oof = {}
        oof = np.zeros(len(rows))
        for tr, te in StratifiedKFold(5, shuffle=True, random_state=seed).split(rows, y):
            m = lr().fit(Xcm[rows[tr]], y[tr])
            oof[te] = m.predict_proba(Xcm[rows[te]])[:, 1]
        for r, p in zip(rows, oof):
            self.cm_oof[self.ids[r]] = float(p)
        self.cm_model = lr().fit(Xcm[rows], y)
        self.Xcm = Xcm
        self.cm_thr = {"neg_median": float(np.median(oof[y == 0])), "pos_median": float(np.median(oof[y == 1])),
                       "neg_q75": float(np.quantile(oof[y == 0], 0.75))}
        self.report["raddino_cardiomegaly"] = {"n_pos": int(y.sum()), "n_neg": int((1 - y).sum()),
                                               "oof_auc": round(_auc(oof[y == 1], oof[y == 0]), 3), **self.cm_thr}
        # --- effusion hemithorax head (rows = (study, side))
        XR = np.concatenate([E["rd_hemiR_cls"], E["rd_hemiR_mean"]], 1)
        XL = np.concatenate([E["rd_hemiL_cls"], E["rd_hemiL_mean"]], 1)
        X, y, g, keys = [], [], [], []
        for u in train:
            sides = eff_sides(mesh.get(u, []), labels_fn(u))
            if sides is None:
                continue
            r = self.row[u]
            for side, XX in (("right", XR), ("left", XL)):
                X.append(XX[r]); y.append(int(side in sides)); g.append(u); keys.append((u, side))
        X, y = np.array(X), np.array(y)
        oof = np.zeros(len(y))
        for tr, te in GroupKFold(5).split(X, y, g):
            m = lr().fit(X[tr], y[tr])
            oof[te] = m.predict_proba(X[te])[:, 1]
        self.eff_oof = {k: float(p) for k, p in zip(keys, oof)}
        self.eff_model = lr().fit(X, y)
        self.XR, self.XL = XR, XL
        self.eff_thr = {"neg_median": float(np.median(oof[y == 0])), "pos_median": float(np.median(oof[y == 1]))}
        # side accuracy on unilateral train effusions (OOF)
        acc = []
        for u in {k[0] for k in keys}:
            s = eff_sides(mesh.get(u, []), labels_fn(u))
            if s and len(s) == 1:
                (side,) = s
                other = "left" if side == "right" else "right"
                acc.append(self.eff_oof[(u, side)] > self.eff_oof[(u, other)])
        self.report["raddino_effusion_hemi"] = {"n_rows": int(len(y)), "n_pos_rows": int(y.sum()),
                                                "oof_auc": round(_auc(oof[y == 1], oof[y == 0]), 3),
                                                "unilateral_side_acc": f"{sum(acc)}/{len(acc)}", **self.eff_thr}
        # --- XRV presence + side calibration on train
        self.xrv = {}
        for f, j in XRV_IDX.items():
            pos = [E["xrv_full_out"][self.row[u], j] for u in train if _mesh_pos(mesh.get(u, []), f)]
            neg = [E["xrv_full_out"][self.row[u], j] for u in train if mesh.get(u) == ["normal"]]
            side_ok = []
            for u in train:
                sides = _mesh_sides(mesh.get(u, []), f)
                if sides and len(sides) == 1:
                    (side,) = sides
                    r = self.row[u]
                    d = E["xrv_hemiR_out"][r, j] - E["xrv_hemiL_out"][r, j]
                    side_ok.append((d > 0) == (side == "right"))
            auc = _auc(pos, neg)
            self.xrv[f] = {"auc": round(auc, 3), "n_pos": len(pos), "neg_median": float(np.median(neg)),
                           "pos_median": float(np.median(pos)) if pos else None,
                           "side_acc": round(float(np.mean(side_ok)), 3) if side_ok else None, "n_side": len(side_ok),
                           "use_presence": bool(len(pos) >= 15 and auc >= 0.75),
                           "use_side": bool(len(side_ok) >= 10 and np.mean(side_ok) >= 0.7)}
        self.report["xrv_chex"] = self.xrv
        self.ctr = {}
        if P9_FEATURES.exists():
            for line in P9_FEATURES.read_text().splitlines():
                r = json.loads(line)
                if r.get("seg_ok") and r.get("ctr"):
                    self.ctr[r["filename"].split("_")[0]] = r["ctr"]

    # scores ------------------------------------------------------
    def p_cm(self, u):
        if u in self.cm_oof:
            return self.cm_oof[u]
        return float(self.cm_model.predict_proba(self.Xcm[self.row[u]][None])[0, 1])

    def p_eff(self, u, side):
        if (u, side) in self.eff_oof:
            return self.eff_oof[(u, side)]
        X = (self.XR if side == "right" else self.XL)[self.row[u]][None]
        return float(self.eff_model.predict_proba(X)[0, 1])

    def presence(self, u, f):
        """(score, neg_median, pos_median, tool) or None."""
        if f == "cardiomegaly":
            return self.p_cm(u), self.cm_thr["neg_median"], self.cm_thr["pos_median"], "raddino_cm_lr"
        if f == "effusion":
            p = max(self.p_eff(u, "left"), self.p_eff(u, "right"))
            return p, self.eff_thr["neg_median"], self.eff_thr["pos_median"], "raddino_hemi_lr(max)"
        x = self.xrv.get(f)
        if x and x["use_presence"]:
            return float(self.E["xrv_full_out"][self.row[u], XRV_IDX[f]]), x["neg_median"], x["pos_median"], "xrv_chex"
        return None

    def side_diff(self, u, f, true_side, edit_side):
        if f == "effusion":
            return self.p_eff(u, true_side) - self.p_eff(u, edit_side), 0.05, "raddino_hemi_lr"
        x = self.xrv.get(f)
        if x and x["use_side"]:
            j = XRV_IDX[f]
            r = self.row[u]
            v = {"right": self.E["xrv_hemiR_out"][r, j], "left": self.E["xrv_hemiL_out"][r, j]}
            return float(v[true_side] - v[edit_side]), 0.02, "xrv_chex_hemi"
        return None

    def check(self, item):
        u = item.study_id
        if u not in self.row:
            return {"status": "unavailable", "reason": "no embedded frontal film"}
        out = {"film": self.films.get(u), "in_sample": u in self.train_set}
        f = item.finding
        if item.family in ("insertion", "removal"):
            pr = self.presence(u, f)
            if pr is None:
                return {**out, "status": "unavailable", "reason": f"no validated presence checker for {f}"}
            s, nm, pm, tool = pr
            out.update(tool=tool, score=round(s, 4), neg_median=round(nm, 4), pos_median=round(pm, 4))
            if item.family == "insertion":     # truth: absent
                out["status"] = "disagree" if s >= pm else "agree" if s <= nm else "uncertain"
            else:                              # truth: present
                out["status"] = "disagree" if s <= nm else "agree" if s >= pm else "uncertain"
            if f == "cardiomegaly" and u in self.ctr:
                out["ctr"] = self.ctr[u]
            return out
        if item.family == "side_swap" and item.source_side in ("left", "right") and item.side in ("left", "right"):
            sd = self.side_diff(u, f, item.source_side, item.side)
            if sd is None:
                return {**out, "status": "unavailable", "reason": f"no validated side checker for {f}"}
            d, delta, tool = sd
            out.update(tool=tool, side_diff=round(d, 4), delta=delta)
            out["status"] = "agree" if d >= delta else "disagree" if d <= -delta else "uncertain"
            return out
        if item.family == "size_change" and f == "cardiomegaly" and u in self.ctr:
            return {**out, "status": "uncertain", "ctr": self.ctr[u], "reason": "CTR logged; no size rule"}
        return {**out, "status": "unavailable", "reason": f"no checker for {item.family}/{f}"}


# label helpers (MeSH, training studies only) -------------------------

def cm_label(tags):
    if any(t in ("Cardiomegaly/borderline", "Cardiomegaly/mild") for t in tags):
        return None
    if any(t in ("Cardiomegaly", "Cardiomegaly/moderate", "Cardiomegaly/severe") for t in tags):
        return 1
    if any(t.startswith("Cardiomegaly") for t in tags):
        return None
    return 0


def eff_sides(tags, text_labels):
    eff = [t for t in tags if t.startswith("Pleural Effusion")]
    if not eff:
        return None if text_labels.get("effusion", {}).get("aff") else set()
    s = set()
    for t in eff:
        p = t.split("/")
        if "bilateral" in p:
            s |= {"left", "right"}
        elif "left" in p:
            s.add("left")
        elif "right" in p:
            s.add("right")
        else:
            return None
    return s


_MP = {"atelectasis": ("Pulmonary Atelectasis",), "consolidation": ("Consolidation", "Pneumonia", "Airspace Disease"),
       "pneumothorax": ("Pneumothorax",), "edema": ("Pulmonary Edema", "Edema"), "effusion": ("Pleural Effusion",),
       "cardiomegaly": ("Cardiomegaly",), "nodule": ("Nodule", "Mass"), "granuloma": ("Granuloma", "Calcified Granuloma"),
       "opacity": ("Opacity", "Airspace Disease", "Infiltrate", "Consolidation")}


def _mesh_pos(tags, f):
    return any(t.split("/")[0] in _MP[f] for t in tags)


def _mesh_sides(tags, f):
    s = set()
    for t in tags:
        p = t.split("/")
        if p[0] in _MP[f]:
            if "bilateral" in p:
                return {"left", "right"}
            s |= {x for x in ("left", "right") if x in p}
    return s
