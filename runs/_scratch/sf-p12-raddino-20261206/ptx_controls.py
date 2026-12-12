"""P12 pneumothorax controls on the pair-closed cross-fit (same folds/threshold rule as probe.py crossfit).
Extra held-out negative groups (never in any training set, since every P1 study is out of the pool):
  device  = 40 held-out device-tagged no-ptx studies
  abn_cm  = P1 cardiomegaly-set positives (no ptx tag); abn_eff = P1 effusion side/size studies (no ptx tag)
  normal  = P1 ptx-set negatives
Also: per-size sensitivity and overlap with Gemini 3 Flash detail=original (P8 v1) hits.
usage: uv run --extra xrv --with scikit-learn python ptx_controls.py"""
from pathlib import Path
src = (Path(__file__).resolve().parent / "probe.py").read_text()
exec(src.split("# ---------- A. cardiomegaly")[0])
import json
from collections import Counter

items = P1["ptx"]
ptx_uids = {x["uid"] for x in items} | {x["decoy_uid"] for x in items}
grp = {"device": HELD_DEV,
       "abn_cm": sorted({x["uid"] for x in P1["cardiomegaly"] if x["label"] == "yes"} - ptx_uids),
       "abn_eff": sorted(({x["uid"] for x in P1["eff_side"]} | {x["uid"] for x in P1["eff_size"]}) - ptx_uids)}
for g in grp: grp[g] = [u for u in grp[g] if L.ptx_label(u) == 0]
GEM_V1 = {"91", "1021", "1874", "2318", "3369", "3378", "3945", "2448", "1326"}


def run(fn, head_proto, nfold=6, seed=0):
    rng = np.random.RandomState(seed)
    pos_i = [i for i, x in enumerate(items) if x["label"] == "yes"]; neg_i = [i for i, x in enumerate(items) if x["label"] != "yes"]
    rng.shuffle(pos_i); rng.shuffle(neg_i)
    fold_of = {}
    for k, i in enumerate(pos_i): fold_of[i] = k % nfold
    for k, i in enumerate(neg_i): fold_of[i] = k % nfold
    p1lab = {x["uid"]: int(x["label"] == "yes") for x in items}
    pool_us = [u for u in POOL if L.ptx_label(u) is not None]
    pt = np.zeros(len(items)); thr_i = np.zeros(len(items)); gs = {g: [] for g in grp}; gthr = []
    for f in range(nfold):
        te = [i for i in range(len(items)) if fold_of[i] == f]
        excl = {items[i]["uid"] for i in te} | {items[i]["decoy_uid"] for i in te}
        us = pool_us + [u for u in p1lab if u not in excl]
        sp = set(pool_us)
        y = np.array([L.ptx_label(u) if u in sp else p1lab[u] for u in us])
        X = np.stack([feat(u, fn) for u in us])
        mk = lambda: type(head_proto)(**{k: v for k, v in head_proto.__dict__.items() if k in head_proto.__init__.__code__.co_varnames})
        thr, _ = best_thr(y, cv_oof(X, y, mk(), folds=5)); m = mk().fit(X, y)
        pt[te] = m.predict(np.stack([feat(items[i]["uid"], fn) for i in te])); thr_i[te] = thr
        for g, us_ in grp.items(): gs[g].append(m.predict(np.stack([feat(u, fn) for u in us_])) - thr)
    z = pt - thr_i  # >0 = "yes"
    pos = [i for i in range(len(items)) if items[i]["label"] == "yes"]; neg = [i for i in range(len(items)) if items[i]["label"] == "no"]
    a = lambda a1, a0: round(float(roc_auc_score(np.r_[np.ones(len(a1)), np.zeros(len(a0))], np.r_[a1, a0])), 3)
    out = {"feat": fn, "head": repr(head_proto), "n": {g: len(v) for g, v in grp.items()}}
    zp, zn = z[pos], z[neg]
    out["auc_pos_vs"] = {"normal": a(zp, zn)}
    out["flag_rate"] = {"pos": f"{int((zp > 0).sum())}/{len(zp)}", "normal": f"{int((zn > 0).sum())}/{len(zn)}"}
    for g in grp:
        zg = np.mean(gs[g], 0)
        out["auc_pos_vs"][g] = a(zp, zg)
        out["flag_rate"][g] = f"{int((zg > 0).sum())}/{len(zg)}"
    sizes = Counter(); hits = Counter()
    for i in pos:
        s = L.size_of(items[i]["uid"]); sizes[s] += 1; hits[s] += int(z[i] > 0)
    out["sens_by_size"] = {s: f"{hits[s]}/{sizes[s]}" for s in sizes}
    hit = {items[i]["uid"] for i in pos if z[i] > 0}
    out["overlap_gemini_v1"] = {"probe_hits": len(hit), "gemini_hits": len(GEM_V1 & {items[i]["uid"] for i in pos}),
                                "both": len(hit & GEM_V1), "probe_only": sorted(hit - GEM_V1), "gemini_only": sorted(GEM_V1 & {items[i]["uid"] for i in pos} - hit),
                                "union": len(hit | (GEM_V1 & {items[i]["uid"] for i in pos}))}
    out["hit_uids"] = sorted(hit)
    print(json.dumps(out), flush=True)
    return out


res = [run("rd_cc_cls", LR(0.001)), run("rd_cc_cm", LR(0.01)), run("rd_hi_cm", LR(0.01)), run("xrv_full_feat", LR(0.01))]
json.dump(res, open(HERE / "ptx_controls.json", "w"), indent=1)
