"""P12: linear / small-MLP probes on cached RAD-DINO (and XRV-chex) embeddings; P1 true-vs-decoy test.
usage: uv run --extra xrv --with scikit-learn python probe.py
Model selection = CV on the training pool only (labels.pools()). P1 sets are the test set.
Pneumothorax (5 pool positives) and effusion size (0 large in pool) also get a pair-closed cross-fit on P1
(secondary): P1 items in 6 folds; each fold's model is trained on pool + P1 items outside the fold and outside the
fold's decoys, then scores the fold's true and decoy images."""
import json, sys, warnings
from math import comb
from pathlib import Path
import numpy as np
import torch
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold, StratifiedGroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import labels as L  # noqa: E402

torch.manual_seed(0); np.random.seed(0); torch.set_num_threads(8)

# ---------- embeddings ----------
E = {}
for d in ("emb", "emb_eval"):
    for f in sorted((HERE / d).glob("chunk*.npz")):
        z = np.load(f)
        for i, u in enumerate(z["uids"]):
            E[str(u)] = {k: z[k][i].astype(np.float32) for k in z.files if k != "uids"}


def feat(u, name):
    e = E[u]
    if name.endswith("_cm"):
        b = name[:-3]; return np.concatenate([e[b + "_cls"], e[b + "_mean"]])
    if name.endswith("_gridflat"):
        return e[name.replace("_gridflat", "_grid")].ravel()
    if name.endswith("_apex"):  # top two rows of the 6x6 grid
        return e[name.replace("_apex", "_grid")][:2].ravel()
    return e[name]


def hemi_feat(u, side, name):
    """per-hemithorax features, patient side R or L, left side mirrored."""
    e = E[u]
    if name == "rd_hemi_cm": return np.concatenate([e[f"rd_hemi{side}_cls"], e[f"rd_hemi{side}_mean"]])
    if name == "rd_hemi_gridflat": return e[f"rd_hemi{side}_grid"].ravel()
    if name == "xrv_hemi_feat": return e[f"xrv_hemi{side}_feat"]
    if name == "rd_full_halfgrid":  # 6x6 grid of the whole film: cols 0-2 = image left = patient right
        g = e["rd_full_grid"]; return (g[:, :3] if side == "R" else g[:, 5:2:-1]).ravel()
    if name == "rd_hi_halfgrid":
        g = e["rd_hi_grid"]; return (g[:, :3] if side == "R" else g[:, 5:2:-1]).ravel()
    raise KeyError(name)


# ---------- heads ----------
class LR:
    def __init__(self, C, pca=None): self.C, self.pca = C, pca
    def fit(self, X, y):
        steps = [StandardScaler()] + ([PCA(self.pca, random_state=0)] if self.pca and X.shape[1] > self.pca and X.shape[0] > 2 * self.pca else [])
        steps.append(LogisticRegression(C=self.C, class_weight="balanced", max_iter=3000))
        self.m = make_pipeline(*steps).fit(X, y); return self
    def predict(self, X): return self.m.predict_proba(X)[:, 1]
    def __repr__(self): return f"LR(C={self.C}{',pca'+str(self.pca) if self.pca else ''})"


class MLP:
    def __init__(self, hidden=256, pca=None, epochs=150, wd=1e-2): self.h, self.pca, self.ep, self.wd = hidden, pca, epochs, wd
    def fit(self, X, y):
        steps = [StandardScaler()] + ([PCA(self.pca, random_state=0)] if self.pca and X.shape[1] > self.pca and X.shape[0] > 2 * self.pca else [])
        self.pre = make_pipeline(*steps).fit(X)
        Xt = torch.tensor(self.pre.transform(X), dtype=torch.float32); yt = torch.tensor(y, dtype=torch.float32)
        torch.manual_seed(0)
        self.net = torch.nn.Sequential(torch.nn.Dropout(0.2), torch.nn.Linear(Xt.shape[1], self.h), torch.nn.GELU(),
                                       torch.nn.Dropout(0.3), torch.nn.Linear(self.h, 1))
        pw = torch.tensor((len(y) - y.sum()) / max(y.sum(), 1), dtype=torch.float32)
        opt = torch.optim.AdamW(self.net.parameters(), lr=1e-3, weight_decay=self.wd)
        lossf = torch.nn.BCEWithLogitsLoss(pos_weight=pw)
        self.net.train()
        for _ in range(self.ep):
            perm = torch.randperm(len(yt))
            for i in range(0, len(yt), 256):
                b = perm[i:i + 256]; opt.zero_grad(); lossf(self.net(Xt[b])[:, 0], yt[b]).backward(); opt.step()
        self.net.eval(); return self
    def predict(self, X):
        with torch.no_grad():
            return torch.sigmoid(self.net(torch.tensor(self.pre.transform(X), dtype=torch.float32))[:, 0]).numpy()
    def __repr__(self): return f"MLP(h={self.h}{',pca'+str(self.pca) if self.pca else ''})"


def heads_for(name, small):
    big = name.endswith("gridflat") or name.endswith("apex") or "halfgrid" in name
    p = 256 if big else None
    hs = [LR(0.001, p), LR(0.01, p), LR(0.1, p)]
    if not small: hs.append(MLP(256, p))
    return hs


def cv_oof(X, y, head, groups=None, folds=5, reps=1):
    oof = np.zeros((reps, len(y)))
    for r in range(reps):
        sk = (StratifiedGroupKFold(folds, shuffle=True, random_state=r) if groups is not None
              else StratifiedKFold(folds, shuffle=True, random_state=r))
        for tr, te in sk.split(X, y, groups):
            oof[r, te] = type(head)(**{k: v for k, v in head.__dict__.items() if k in head.__init__.__code__.co_varnames}).fit(X[tr], y[tr]).predict(X[te])
    return oof.mean(0)


def best_thr(y, p):
    best = (0, 0.5)
    for t in np.unique(p):
        pr = p >= t; ba = (pr[y == 1].mean() + (~pr[y == 0]).mean()) / 2
        if ba > best[0]: best = (ba, float(t))
    return best[1], best[0]


def binom_p(k, n):  # two-sided vs 0.5
    tail = sum(comb(n, i) for i in range(0, n + 1) if comb(n, i) <= comb(n, k)) / 2 ** n
    return min(1.0, tail)


def p1_metrics(items, pt, pd, thr, pos_label):
    """items: P1 items; pt/pd: scores (higher = pos_label) on true/decoy image."""
    y = np.array([x["label"] == pos_label for x in items], int)
    at, ad = (pt >= thr).astype(int), (pd >= thr).astype(int)
    acc_t, acc_d = int((at == y).sum()), int((ad == y).sum())
    changed = int((at != ad).sum()); maj = int(max(at.sum(), len(at) - at.sum()))
    pair = int(sum((pt[i] > pd[i]) if y[i] else (pt[i] < pd[i]) for i in range(len(y))))
    auc = roc_auc_score(y, pt) if 0 < y.sum() < len(y) else float("nan")
    return {"n": len(y), "acc_true": acc_t, "acc_decoy": acc_d, "changed": changed, "majority": maj, "pair_rank": pair,
            "auc_true": round(float(auc), 3), "p_vs_0.5": round(binom_p(acc_t, len(y)), 4), "thr": round(thr, 4),
            "sens": f"{int(((at == 1) & (y == 1)).sum())}/{int(y.sum())}", "spec": f"{int(((at == 0) & (y == 0)).sum())}/{int((1 - y).sum())}"}


POOL, HELD_DEV = L.pools()
P1 = L.P1
OUT = {"pool_n": len(POOL), "held_dev_n": len(HELD_DEV)}
WHOLE = ["rd_cc_cls", "rd_cc_cm", "rd_full_cm", "rd_hi_cm", "rd_full_gridflat", "rd_hi_gridflat", "xrv_full_feat"]


def run_binary(task, lab_fn, p1key, pos_label, feats, small=False, reps=1, extra_feats=()):
    us = [u for u in POOL if lab_fn(u) is not None]
    y = np.array([lab_fn(u) for u in us])
    print(f"\n== {task}: pool n={len(y)} pos={y.sum()}", flush=True)
    res = []
    for fn in list(feats) + list(extra_feats):
        X = np.stack([feat(u, fn) for u in us])
        for h in heads_for(fn, small):
            folds = min(5, int(y.sum())) if y.sum() < 5 else 5
            oof = cv_oof(X, y, h, folds=max(folds, 2), reps=reps)
            auc = roc_auc_score(y, oof); thr, ba = best_thr(y, oof)
            m = type(h)(**{k: v for k, v in h.__dict__.items() if k in h.__init__.__code__.co_varnames}).fit(X, y)
            items = P1[p1key]
            pt = m.predict(np.stack([feat(x["uid"], fn) for x in items]))
            pd = m.predict(np.stack([feat(x["decoy_uid"], fn) for x in items]))
            r = {"feat": fn, "head": repr(h), "cv_auc": round(auc, 3), "cv_bal_acc": round(ba, 3), "test": p1_metrics(items, pt, pd, thr, pos_label),
                 "scores_true": pt.round(4).tolist(), "scores_decoy": pd.round(4).tolist(), "oof": oof.round(4).tolist(), "uids": us}
            r["_model"] = m
            res.append(r)
            print(f"  {fn:18s} {repr(h):18s} cvAUC={auc:.3f} | P1 {r['test']['acc_true']}/{r['test']['n']} decoy {r['test']['acc_decoy']} chg {r['test']['changed']} pair {r['test']['pair_rank']} AUC {r['test']['auc_true']}", flush=True)
    best = max(res, key=lambda r: r["cv_auc"])
    print(f"  SELECTED by CV: {best['feat']} {best['head']}")
    return res, best


def strip(res):
    return [{k: v for k, v in r.items() if k not in ("_model", "oof", "uids")} for r in res]


# ---------- A. cardiomegaly ----------
cm_res, cm_best = run_binary("cardiomegaly", L.cm_label, "cardiomegaly", "yes", WHOLE)
OUT["cardiomegaly"] = {"selected": strip([cm_best])[0], "all": strip(cm_res)}

# ---------- B. pneumothorax, strict hold-out (pool only: 5 positives) ----------
ptx_feats = WHOLE + ["rd_hi_apex", "rd_full_apex"]
ptx_res, ptx_best = run_binary("ptx_strict", L.ptx_label, "ptx", "yes", ptx_feats, small=True, reps=5)
OUT["ptx_strict"] = {"selected": strip([ptx_best])[0], "all": strip(ptx_res)}


def device_check(model, fn, items):
    pos = [x["uid"] for x in items if x["label"] == "yes"]; neg = [x["uid"] for x in items if x["label"] == "no"]
    s = lambda us: model.predict(np.stack([feat(u, fn) for u in us]))
    sp, sn, sd = s(pos), s(neg), s(HELD_DEV)
    a = lambda a1, a0: round(float(roc_auc_score(np.r_[np.ones(len(a1)), np.zeros(len(a0))], np.r_[a1, a0])), 3)
    return {"auc_pos_vs_normal": a(sp, sn), "auc_pos_vs_device": a(sp, sd), "auc_device_vs_normal": a(sd, sn),
            "mean_pos": round(float(sp.mean()), 4), "mean_normal": round(float(sn.mean()), 4), "mean_device": round(float(sd.mean()), 4),
            "n_pos": len(sp), "n_normal": len(sn), "n_device": len(sd)}


OUT["ptx_strict"]["device"] = device_check(ptx_best["_model"], ptx_best["feat"], P1["ptx"])
# pool OOF: positives vs device-tagged negatives
us = ptx_best["uids"]; oof = np.array(ptx_best["oof"]); yy = np.array([L.ptx_label(u) for u in us])
dmask = np.array([bool(L.DEV.search(L.R[u]["MeSH"])) for u in us])
OUT["ptx_strict"]["device"]["pool_oof_auc_pos_vs_devneg"] = round(float(roc_auc_score(np.r_[np.ones((yy == 1).sum()), np.zeros(((yy == 0) & dmask).sum())], np.r_[oof[yy == 1], oof[(yy == 0) & dmask]])), 3)
OUT["ptx_strict"]["device"]["pool_oof_auc_pos_vs_nondevneg"] = round(float(roc_auc_score(np.r_[np.ones((yy == 1).sum()), np.zeros(((yy == 0) & ~dmask).sum())], np.r_[oof[yy == 1], oof[(yy == 0) & ~dmask]])), 3)
print("  device:", OUT["ptx_strict"]["device"])


# ---------- C. pair-closed cross-fit on P1 (ptx, eff_size) ----------
def crossfit(task_key, lab_fn, pos_label, fn, head_proto, pool_filter=None, nfold=6, seed=0, thr_mode="cv"):
    items = P1[task_key]
    rng = np.random.RandomState(seed)
    pos_i = [i for i, x in enumerate(items) if x["label"] == pos_label]; neg_i = [i for i, x in enumerate(items) if x["label"] != pos_label]
    rng.shuffle(pos_i); rng.shuffle(neg_i)
    fold_of = {}
    for k, i in enumerate(pos_i): fold_of[i] = k % nfold
    for k, i in enumerate(neg_i): fold_of[i] = k % nfold
    p1lab = {x["uid"]: int(x["label"] == pos_label) for x in items}
    pool_us = [u for u in POOL if lab_fn(u) is not None and (pool_filter is None or pool_filter(u))]
    pt, pd = np.zeros(len(items)), np.zeros(len(items)); thrs = []
    devs = []
    for f in range(nfold):
        te = [i for i in range(len(items)) if fold_of[i] == f]
        excl = {items[i]["uid"] for i in te} | {items[i]["decoy_uid"] for i in te}
        extra = [u for u in p1lab if u not in excl]
        us = pool_us + extra
        y = np.array([lab_fn(u) if u in set(pool_us) else p1lab[u] for u in us])
        X = np.stack([feat(u, fn) for u in us])
        mk = lambda: type(head_proto)(**{k: v for k, v in head_proto.__dict__.items() if k in head_proto.__init__.__code__.co_varnames})
        oof = cv_oof(X, y, mk(), folds=5, reps=1)
        thr, _ = best_thr(y, oof); thrs.append(thr)
        m = mk().fit(X, y)
        pt[te] = m.predict(np.stack([feat(items[i]["uid"], fn) for i in te]))
        pd[te] = m.predict(np.stack([feat(items[i]["decoy_uid"], fn) for i in te]))
        if task_key == "ptx": devs.append(m.predict(np.stack([feat(u, fn) for u in HELD_DEV])))
    # per-fold thresholds applied per item
    thr_item = np.array([thrs[fold_of[i]] for i in range(len(items))])
    met = p1_metrics(items, pt - thr_item + 0.5, pd - thr_item + 0.5, 0.5, pos_label)
    met["thr"] = [round(t, 4) for t in thrs]
    out = {"feat": fn, "head": repr(head_proto), "test": met, "scores_true": pt.round(4).tolist(), "scores_decoy": pd.round(4).tolist()}
    if task_key == "ptx":
        sd = np.mean(devs, 0)
        sp = pt[[i for i in range(len(items)) if items[i]["label"] == "yes"]]; sn = pt[[i for i in range(len(items)) if items[i]["label"] == "no"]]
        a = lambda a1, a0: round(float(roc_auc_score(np.r_[np.ones(len(a1)), np.zeros(len(a0))], np.r_[a1, a0])), 3)
        out["device"] = {"auc_pos_vs_normal": a(sp, sn), "auc_pos_vs_device": a(sp, sd), "auc_device_vs_normal": a(sd, sn),
                         "mean_pos": round(float(sp.mean()), 4), "mean_normal": round(float(sn.mean()), 4), "mean_device": round(float(sd.mean()), 4)}
    print(f"  crossfit {task_key} {fn} {head_proto!r}: {met['acc_true']}/{met['n']} decoy {met['acc_decoy']} chg {met['changed']} pair {met['pair_rank']} AUC {met['auc_true']} sens {met['sens']} spec {met['spec']} {out.get('device', '')}", flush=True)
    return out


print("\n== ptx cross-fit (pool + out-of-fold P1)")
OUT["ptx_crossfit"] = {"primary": None, "all": []}
prim = (ptx_best["feat"], [h for h in heads_for(ptx_best["feat"], True) if repr(h) == ptx_best["head"]][0])
for fn in ["rd_cc_cm", "rd_full_cm", "rd_hi_cm", "rd_hi_gridflat", "rd_hi_apex", "xrv_full_feat"]:
    for h in heads_for(fn, True):
        r = crossfit("ptx", L.ptx_label, "yes", fn, h)
        OUT["ptx_crossfit"]["all"].append(r)
        if fn == prim[0] and repr(h) == repr(prim[1]): OUT["ptx_crossfit"]["primary"] = r
if OUT["ptx_crossfit"]["primary"] is None:
    OUT["ptx_crossfit"]["primary"] = crossfit("ptx", L.ptx_label, "yes", prim[0], prim[1])

print("\n== eff size cross-fit (pool small effusions + out-of-fold P1)")
OUT["eff_size_crossfit"] = {"all": []}
for fn in ["rd_full_cm", "rd_hi_cm", "rd_full_gridflat", "xrv_full_feat"]:
    for h in heads_for(fn, True):
        OUT["eff_size_crossfit"]["all"].append(crossfit("eff_size", L.eff_size, "moderate_or_large", fn, h))

# ---------- D. effusion side: per-hemithorax head ----------
print("\n== effusion hemithorax head")
crop_us, crop_side, crop_y = [], [], []
for u in POOL:
    s = L.eff_sides(u)
    if s is None: continue
    for side, name in (("R", "right"), ("L", "left")):
        crop_us.append(u); crop_side.append(side); crop_y.append(int(name in s))
crop_y = np.array(crop_y); groups = np.array(crop_us)
print(f"  crops {len(crop_y)} positive {crop_y.sum()}")
side_res = []
for fn in ["rd_hemi_cm", "rd_hemi_gridflat", "rd_full_halfgrid", "rd_hi_halfgrid", "xrv_hemi_feat"]:
    X = np.stack([hemi_feat(u, s, fn) for u, s in zip(crop_us, crop_side)])
    for h in heads_for(fn, False):
        oof = cv_oof(X, crop_y, h, groups=groups, folds=5)
        auc = roc_auc_score(crop_y, oof)
        # pool unilateral side accuracy from OOF
        byu = {}
        for u, s, p in zip(crop_us, crop_side, oof): byu.setdefault(u, {})[s] = p
        uni = [(u, "left" if L.eff_sides(u) == {"left"} else "right") for u in byu if L.eff_sides(u) in ({"left"}, {"right"})]
        pool_side_acc = sum((byu[u]["L"] > byu[u]["R"]) == (lab == "left") for u, lab in uni)
        m = type(h)(**{k: v for k, v in h.__dict__.items() if k in h.__init__.__code__.co_varnames}).fit(X, crop_y)
        items = P1["eff_side"]
        sc = lambda uid: (m.predict(hemi_feat(uid, "L", fn)[None])[0], m.predict(hemi_feat(uid, "R", fn)[None])[0])
        tl = np.array([sc(x["uid"]) for x in items]); dl = np.array([sc(x["decoy_uid"]) for x in items])
        pt, pd = tl[:, 0] - tl[:, 1], dl[:, 0] - dl[:, 1]  # >0 => left
        r = {"feat": fn, "head": repr(h), "cv_crop_auc": round(auc, 3), "pool_unilateral_side_acc": f"{pool_side_acc}/{len(uni)}",
             "test": p1_metrics(items, pt, pd, 0.0, "left"), "scores_true": pt.round(4).tolist(), "scores_decoy": pd.round(4).tolist(),
             "true_LR": tl.round(4).tolist(), "_model": m}
        side_res.append(r)
        print(f"  {fn:18s} {repr(h):18s} cropAUC={auc:.3f} poolside {pool_side_acc}/{len(uni)} | P1 {r['test']['acc_true']}/30 decoy {r['test']['acc_decoy']} chg {r['test']['changed']} pair {r['test']['pair_rank']} AUC {r['test']['auc_true']}", flush=True)
side_best = max(side_res, key=lambda r: r["cv_crop_auc"])
print(f"  SELECTED by CV: {side_best['feat']} {side_best['head']}")
OUT["eff_side"] = {"selected": strip([side_best])[0], "all": strip(side_res)}

# effusion size proxy: selected hemithorax head, max(L,R) probability as a size score (no size training)
m, fn = side_best["_model"], side_best["feat"]
items = P1["eff_size"]
mx = lambda uid: max(m.predict(hemi_feat(uid, "L", fn)[None])[0], m.predict(hemi_feat(uid, "R", fn)[None])[0])
pt = np.array([mx(x["uid"]) for x in items]); pd = np.array([mx(x["decoy_uid"]) for x in items])
y = np.array([x["label"] == "moderate_or_large" for x in items])
OUT["eff_size_proxy"] = {"feat": fn, "auc_true": round(float(roc_auc_score(y, pt)), 3),
                         "pair_rank": int(sum((pt[i] > pd[i]) if y[i] else (pt[i] < pd[i]) for i in range(len(y)))), "n": len(y)}
print("  size proxy (max hemithorax effusion prob):", OUT["eff_size_proxy"])

# effusion present (CV only, info)
ep_res, ep_best = run_binary("eff_present", L.eff_present, "eff_side", "left", ["rd_full_cm", "rd_hi_cm", "xrv_full_feat"])
OUT["eff_present_cv"] = [{"feat": r["feat"], "head": r["head"], "cv_auc": r["cv_auc"]} for r in ep_res]

# P1 items that are eval-v4 studies (test-only images): report subset metrics for the selected heads
OUT["eval_v4_in_p1"] = sorted(L.P1_UIDS & L.EVAL)
json.dump(OUT, open(HERE / "probe_results.json", "w"), indent=1, default=float)
print("\nwrote probe_results.json")
