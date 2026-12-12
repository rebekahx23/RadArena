"""Arena v3 visibility readers (docs/final/ARENA_V3_SPEC.md § Visibility).

For each item: ``visibility = {score, reader, reader_validated, status, ...}`` where status is
``visible | faint | unknown`` for the claimed finding at the claimed side/size, read by models that are
independent of Blue (Qwen3.8-27B, MedGemma 27B) and trained on no IU/OpenI data.

``score`` is in [0, 1] and is the image evidence for the TRUE sentence over the edited one, expressed as an
empirical percentile against TRAIN-study reference films (so a threshold on it is a train-only threshold):
- removal   (true: present)  score = share of train normal films the reader scores below this film.
- insertion (true: absent)   score = share of train positive films the reader scores above this film.
- side_swap (true side S)    score = share of train normal films whose |p(R) - p(L)| is below p(S) - p(S'),
                             0 if the reader prefers the edited side.
- size_change (cardiomegaly) score = share of train films carrying the edited severity whose measurement lies
                             on the far side of this film's (e.g. claim "severe": share of severe films with
                             a larger heart-width ratio).
status = visible if score >= VISIBLE_AT[family] (0.95 removal/side, 0.90 insertion/size), faint otherwise,
unknown when no reader for (family, finding) passed validation, or the film has no features.

Readers (all checked for IU/OpenI exposure, see READER_CARDS):
- ``raddino_t1``: T1's RAD-DINO heads (cardiomegaly; per-hemithorax effusion), rebuilt bit-for-bit from
  ``admission.ImageChecker`` (train items get the same 5-fold out-of-fold scores, dev items the full-train
  model). NOTE: the same heads are T1's admission checker for effusion/cardiomegaly (user instruction to reuse
  them); for those cells visibility is not independent of admission (recorded per item as
  ``shares_admission_model``).
- ``raddino_hemi_v``: new per-hemithorax linear heads on the same RAD-DINO hemithorax embeddings for the other
  sided findings (trained here on TRAIN MeSH labels; train items get out-of-fold scores).
- ``raddino_cc_v``: new whole-film linear presence heads on RAD-DINO embeddings (same protocol).
- ``xrv512``: TorchXRayVision ``resnet50-res512-all`` at 512 px (trained on PadChest, NIH, RSNA, SIIM, VinDr
  per the package model card -- no OpenI; the earlier P9b "OpenI-leaky" label was wrong: the OpenI-trained
  model is ``densenet121-res224-all``). Whole film, and patient-right / patient-left lung crops for side.
- ``pspnet_ctr``: TorchXRayVision ChestX-Det PSPNet (NIH-derived ChestX-Det) lung/heart masks -> heart width
  / thoracic width (CTR).

Validation (non-eval panel only: TRAIN studies, cross-fit where a head is trained, and DEV studies held out;
never eval v4, S5 test, LoRA held-out or the reserved hash-test split). A reader is used for a cell only if it
passes the gate in ``GATE``; otherwise the cell is ``unknown``. Nodules are ``unknown`` by spec.

CLI (CPU/MPS, $0):
  uv run --extra xrv python -m radarena.arena_v3.visibility features   # xrv512 + PSPNet on train/dev films
  uv run --extra xrv python -m radarena.arena_v3.visibility fit        # validate readers, thresholds -> readers.json
  uv run --extra xrv python -m radarena.arena_v3.visibility tag        # tag pools -> *.visibility.jsonl + coverage
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = ROOT / "runs/arena-v3/visibility"
FEATURES = OUT_DIR / "film_features.jsonl"
READERS_JSON = OUT_DIR / "readers.json"
POOLS = ROOT / "runs/arena-v3/pools"
IMAGES = ROOT / "data/raw/iu_xray/images"
VERSION = "arena-v3-visibility-1"

STATUSES = ("visible", "faint", "unknown")
VISIBLE_AT = {"removal": 0.95, "insertion": 0.90, "side_swap": 0.95, "size_change": 0.90}
# validation gate: presence AUC (pos vs MeSH-normal) and side accuracy (unilateral MeSH tags)
# Small-panel rule (fixed before any xrv512 pneumothorax number was seen): with 10-14 train positives a
# presence reader needs train AUC >= 0.85 instead of 0.75 (IU train has 11 pneumothorax films, dev has 0).
GATE = {"min_pos_train": 15, "min_auc_train": 0.75, "min_pos_dev": 5, "min_auc_dev": 0.70,
        "small_min_pos_train": 10, "small_min_auc_train": 0.85,
        "min_side_train": 10, "min_side_acc_train": 0.75, "min_side_dev": 5, "min_side_acc_dev": 0.70,
        "min_size_each": 8, "min_size_auc": 0.70}
ALWAYS_UNKNOWN = {"nodule": "spec: nodules are 'unknown' (no validated reader; small, often occult on film)"}

XRV_TARGETS = ['Atelectasis', 'Consolidation', 'Infiltration', 'Pneumothorax', 'Edema', 'Emphysema', 'Fibrosis',
               'Effusion', 'Pneumonia', 'Pleural_Thickening', 'Cardiomegaly', 'Nodule', 'Mass', 'Hernia',
               'Lung Lesion', 'Fracture', 'Lung Opacity', 'Enlarged Cardiomediastinum']
XRV_FOR = {"atelectasis": "Atelectasis", "consolidation": "Consolidation", "pneumothorax": "Pneumothorax",
           "edema": "Edema", "effusion": "Effusion", "cardiomegaly": "Cardiomegaly", "nodule": "Nodule",
           "granuloma": "Nodule", "opacity": "Lung Opacity"}

READER_CARDS = {
    "raddino_t1": "microsoft/rad-dino (MIMIC-CXR, CheXpert, NIH, PadChest, BRAX; training_images.csv lists no "
                  "OpenI) + T1 linear heads trained on arena-v3 TRAIN studies (IU MeSH labels; reused from admission)",
    "raddino_hemi_v": "microsoft/rad-dino hemithorax embeddings + linear heads trained here on TRAIN studies",
    "raddino_cc_v": "microsoft/rad-dino embeddings + linear presence heads trained here on TRAIN studies",
    "xrv512": "torchxrayvision resnet50-res512-all, model card: 'trained on the datasets pc-nih-rsna-siim-vin at "
              "a 512x512 resolution' (no OpenI)",
    "pspnet_ctr": "torchxrayvision baseline_models.chestx_det.PSPNet (ChestX-Det, an NIH ChestX-ray14 subset)",
    "excluded": "densenet121-res224-all (trained incl. OpenI); Lingshu (trained on IU-Xray); "
                "CheXagent-2 (training data undocumented; not run, see report); SIIM segmenters (Kaggle terms)",
}


# ================================================================ film features (xrv512 + PSPNet)

def _pad_square(im):
    h, w = im.shape
    s = max(h, w)
    out = np.zeros((s, s), dtype=im.dtype)
    out[(s - h) // 2:(s - h) // 2 + h, (s - w) // 2:(s - w) // 2 + w] = im
    return out


def _largest_cc(m):
    import skimage.measure
    lab = skimage.measure.label(m)
    if lab.max() == 0:
        return m
    sizes = np.bincount(lab.ravel())
    sizes[0] = 0
    return lab == sizes.argmax()


class FilmReader:
    """Loads the two TorchXRayVision models once; ``read(path)`` returns a JSON-able feature dict."""

    def __init__(self, device=None):
        import torch
        import torchxrayvision as xrv
        self.torch, self.xrv = torch, xrv
        if device is None:
            device = "mps" if torch.backends.mps.is_available() else "cpu"
        self.device = device
        self.clf = xrv.models.ResNet(weights="resnet50-res512-all").eval().to(device)
        assert list(self.clf.targets) == XRV_TARGETS
        self.seg = xrv.baseline_models.chestx_det.PSPNet().eval().to(device)

    def _prep(self, sq_u8):
        import skimage.transform
        x = self.xrv.datasets.normalize(sq_u8.astype(np.float32), 255)
        return skimage.transform.resize(x, (512, 512), preserve_range=True, anti_aliasing=True).astype(np.float32)

    def _clf(self, crops):
        t = self.torch.from_numpy(np.stack([self._prep(_pad_square(c)) for c in crops]))[:, None].to(self.device)
        with self.torch.no_grad():
            o = self.clf(t).float().cpu().numpy()
        return [[round(float(v), 5) for v in row] for row in o]

    def read(self, path):
        import skimage.io
        im = skimage.io.imread(path)
        if im.ndim == 3:
            im = im[:, :, :3].mean(2)
        im = im.astype(np.uint8)
        sq = _pad_square(im)
        S = sq.shape[0]
        f = {"size": list(im.shape)}
        with self.torch.no_grad():
            y = self.torch.sigmoid(self.seg(self.torch.from_numpy(self._prep(sq))[None, None].to(self.device)))
        y = y[0].float().cpu().numpy()
        T = self.seg.targets
        m = {t: _largest_cc(y[T.index(t)] > 0.5) for t in ("Heart", "Left Lung", "Right Lung")}
        H, LL, RL = m["Heart"], m["Left Lung"], m["Right Lung"]
        cx = lambda a: float(np.where(a)[1].mean()) if a.any() else None  # noqa: E731
        f["areas"] = {"heart": int(H.sum()), "left_lung": int(LL.sum()), "right_lung": int(RL.sum())}
        ok = H.sum() > 500 and LL.sum() > 1000 and RL.sum() > 1000
        # PA display: patient's right lung is on the viewer's left (smaller x)
        ok = ok and cx(RL) < cx(LL)
        f["seg_ok"] = bool(ok)
        crops = {}
        if ok:
            hx = np.where(H.any(0))[0]
            lx = np.where((LL | RL).any(0))[0]
            f["ctr"] = round((hx.max() - hx.min() + 1) / (lx.max() - lx.min() + 1), 4)
            f["heart_area_over_lungs"] = round(float(H.sum() / (LL.sum() + RL.sum())), 4)
            sc = S / 512.0
            for side, mm in (("right", RL), ("left", LL)):
                ys, xs = np.where(mm)
                y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
                h, w = y1 - y0, x1 - x0
                X0, X1 = max(0, x0 - 0.10 * w), min(511, x1 + 0.10 * w)
                a, b = max(0, y0 - 0.05 * h), min(511, y1 + 0.12 * h)
                f[f"{side}_lung_bbox512"] = [int(y0), int(y1), int(x0), int(x1)]
                crops[side] = sq[int(a * sc):int(b * sc), int(X0 * sc):int(X1 * sc)]
            f["lung_area_ratio_L_over_R"] = round(float(LL.sum() / RL.sum()), 4)
        else:   # midline split of the padded film
            crops = {"right": sq[:, :S // 2], "left": sq[:, S // 2:]}
        f["crop_source"] = "seg" if ok else "midline"
        full, r, l = self._clf([sq, crops["right"], crops["left"]])
        f["xrv512_full"], f["xrv512_hemiR"], f["xrv512_hemiL"] = full, r, l
        return f


def panel_films():
    """uid -> frontal filename for every TRAIN / DEV study (the only studies this module touches)."""
    from .splits import forbidden_ids, load_splits
    sp = load_splits()
    bad = forbidden_ids(sp)
    films = {r["uid"]: r["filename"] for r in json.loads(
        (ROOT / "runs/_scratch/sf-p12-raddino-20261206/images.json").read_text())}
    out = {}
    for split in ("train", "dev_frozen"):
        for u in sp[split]:
            assert u not in bad, u
            if u in films:
                out[u] = (films[u], split)
    return out


def extract_features(limit=None, out=FEATURES):
    out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        done = {json.loads(l)["uid"] for l in out.read_text().splitlines() if l.strip()}
    todo = [(u, fn, sp) for u, (fn, sp) in sorted(panel_films().items(), key=lambda x: int(x[0])) if u not in done]
    if limit:
        todo = todo[:limit]
    rd = FilmReader()
    t0 = time.time()
    with out.open("a") as fh:
        for i, (u, fn, sp) in enumerate(todo):
            try:
                f = rd.read(IMAGES / fn)
            except Exception as e:  # noqa: BLE001
                f = {"error": repr(e)[:200]}
            f.update(uid=u, filename=fn, split=sp)
            fh.write(json.dumps(f) + "\n")
            if i % 100 == 0:
                print(f"{i}/{len(todo)} {time.time() - t0:.0f}s", flush=True)
    print(f"features: {len(todo)} films in {time.time() - t0:.0f}s on {rd.device}", flush=True)


def load_features(path=FEATURES):
    out = {}
    if Path(path).exists():
        for line in Path(path).read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                if "error" not in r:
                    out[r["uid"]] = r
    return out


# ================================================================ labels (MeSH; TRAIN/DEV only)

SIZE_ORD = {"normal": 0, "borderline": 1, "minimal": 1, "mild": 1, "mildly": 1, "slight": 1, "slightly": 1,
            "trace": 1, "tiny": 1, "small": 1, "moderate": 2, "moderately": 2, "large": 3, "marked": 3,
            "markedly": 3, "severe": 3, "severely": 3, "massive": 3}


def mesh_presence(tags, finding):
    from .admission import _mesh_pos
    return _mesh_pos(tags, finding)


def is_normal(tags):
    return tags == ["normal"]


def mesh_sides(tags, finding):
    """set of sides for a finding, or None if tagged without a side. Empty set = not tagged."""
    from .admission import _MP
    s, tagged, unsided = set(), False, False
    for t in tags:
        p = t.split("/")
        if p[0] in _MP[finding]:
            tagged = True
            if "bilateral" in p:
                s |= {"left", "right"}
            elif "left" in p or "right" in p:
                s |= {x for x in ("left", "right") if x in p}
            else:
                unsided = True
    if not tagged:
        return set()
    return None if (unsided and not s) else s


def cm_severity(tags):
    """Ordinal heart-size label from MeSH: 0 normal film, 1 mild/borderline, 2 moderate, 3 severe; None other."""
    if is_normal(tags):
        return 0
    cm = [t for t in tags if t.startswith("Cardiomegaly")]
    if not cm:
        return None
    sev = set()
    for t in cm:
        for p in t.split("/")[1:]:
            if p in SIZE_ORD:
                sev.add(SIZE_ORD[p])
    return max(sev) if sev else None


def eff_severity(tags):
    eff = [t for t in tags if t.startswith("Pleural Effusion")]
    if not eff:
        return None
    sev = {SIZE_ORD[p] for t in eff for p in t.split("/")[1:] if p in SIZE_ORD}
    return max(sev) if sev else None


# ================================================================ stats helpers

def auc(pos, neg):
    pos, neg = np.asarray(pos, float), np.asarray(neg, float)
    if not len(pos) or not len(neg):
        return float("nan")
    from scipy.stats import rankdata
    r = rankdata(np.concatenate([pos, neg]))
    return float((r[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def ecdf_below(ref, x):
    """share of ref strictly below x (ties count half)."""
    ref = np.asarray(ref, float)
    if not len(ref):
        return float("nan")
    return float(((ref < x).sum() + 0.5 * (ref == x).sum()) / len(ref))


def _r(x, n=4):
    return None if x is None or (isinstance(x, float) and np.isnan(x)) else round(float(x), n)


# ================================================================ readers

class Readers:
    """Builds every candidate reader, validates it on TRAIN (cross-fit) + DEV (held out), picks one validated
    reader per (task, finding) on TRAIN numbers, and tags items. Deterministic (seed 0)."""

    def __init__(self, seed=0, features=None, verbose=True):
        from sklearn.linear_model import LogisticRegression
        from sklearn.model_selection import GroupKFold, StratifiedKFold
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import StandardScaler

        from .admission import ImageChecker, load_embeddings
        from .generator import load_mesh, study_labels
        from .splits import forbidden_ids, load_splits, load_studies
        self.say = print if verbose else (lambda *a, **k: None)
        sp = load_splits()
        bad = forbidden_ids(sp)
        self.train_ids, self.dev_ids = list(sp["train"]), list(sp["dev_frozen"])
        assert not (set(self.train_ids + self.dev_ids) & bad)
        self.split_of = {**{u: "train" for u in self.train_ids}, **{u: "dev_frozen" for u in self.dev_ids}}
        self.mesh = load_mesh()
        self.feat = load_features() if features is None else features
        # --- T1's RAD-DINO heads, rebuilt exactly as generator.build_pools does
        S = {s["study_id"]: s for s in load_studies()}
        labels_cache = {u: study_labels(S[u]) for u in self.train_ids}
        self.t1 = ImageChecker(self.train_ids, self.mesh, lambda u: labels_cache.get(u, {}), seed=seed)
        self.say("T1 heads:", json.dumps({k: self.t1.report[k] for k in ("raddino_cardiomegaly",
                                                                          "raddino_effusion_hemi")}))
        ids, E, _ = self.t1.ids, self.t1.E, None
        row = self.t1.row
        panel = [u for u in self.train_ids + self.dev_ids if u in row]
        tr = [u for u in self.train_ids if u in row]

        def lr():
            return make_pipeline(StandardScaler(), LogisticRegression(C=0.01, class_weight="balanced", max_iter=3000))

        # --- new RAD-DINO hemithorax heads (sided findings other than effusion) and presence heads
        XR = np.concatenate([E["rd_hemiR_cls"], E["rd_hemiR_mean"]], 1)
        XL = np.concatenate([E["rd_hemiL_cls"], E["rd_hemiL_mean"]], 1)
        Xcc = np.concatenate([E["rd_cc_cls"], E["rd_cc_mean"]], 1)
        self.hemi_v, self.cc_v = {}, {}
        for f in ("atelectasis", "opacity", "consolidation", "granuloma", "pneumothorax", "nodule"):
            X, y, g, keys = [], [], [], []
            for u in tr:
                s = mesh_sides(self.mesh.get(u, []), f)
                if s is None:
                    continue
                for side, XX in (("right", XR), ("left", XL)):
                    X.append(XX[row[u]]); y.append(int(side in s)); g.append(u); keys.append((u, side))
            X, y = np.array(X), np.array(y)
            if y.sum() < 10:
                continue
            oof = np.zeros(len(y))
            for a, b in GroupKFold(5).split(X, y, g):
                oof[b] = lr().fit(X[a], y[a]).predict_proba(X[b])[:, 1]
            model = lr().fit(X, y)
            sc = {k: float(p) for k, p in zip(keys, oof)}
            for u in panel:
                for side, XX in (("right", XR), ("left", XL)):
                    if (u, side) not in sc:
                        sc[(u, side)] = float(model.predict_proba(XX[row[u]][None])[0, 1])
            self.hemi_v[f] = sc
        for f in ("atelectasis", "opacity", "consolidation", "edema", "pneumothorax", "granuloma", "nodule"):
            y = np.array([int(mesh_presence(self.mesh.get(u, []), f)) for u in tr])
            if y.sum() < 10:
                continue
            rows = np.array([row[u] for u in tr])
            oof = np.zeros(len(y))
            for a, b in StratifiedKFold(5, shuffle=True, random_state=seed).split(rows, y):
                oof[b] = lr().fit(Xcc[rows[a]], y[a]).predict_proba(Xcc[rows[b]])[:, 1]
            model = lr().fit(Xcc[rows], y)
            sc = {u: float(p) for u, p in zip(tr, oof)}
            for u in panel:
                if u not in sc:
                    sc[u] = float(model.predict_proba(Xcc[row[u]][None])[0, 1])
            self.cc_v[f] = sc
        self.rows = row
        self._validate()

    # ---------------- raw reader scores (None if unavailable)
    def presence_score(self, reader, u, f):
        if reader == "raddino_t1":
            if u not in self.rows:
                return None
            if f == "cardiomegaly":
                return self.t1.p_cm(u)
            if f == "effusion":
                return max(self.t1.p_eff(u, "left"), self.t1.p_eff(u, "right"))
        if reader == "raddino_cc_v":
            return self.cc_v.get(f, {}).get(u)
        if reader == "raddino_hemi_v" and f in self.hemi_v:
            v = [self.hemi_v[f].get((u, s)) for s in ("left", "right")]
            return None if None in v else max(v)
        if reader == "xrv512" and u in self.feat and f in XRV_FOR:
            return self.feat[u]["xrv512_full"][XRV_TARGETS.index(XRV_FOR[f])]
        if reader == "pspnet_ctr" and f == "cardiomegaly" and self.feat.get(u, {}).get("seg_ok"):
            return self.feat[u]["ctr"]
        return None

    def side_scores(self, reader, u, f):
        """(p_right, p_left) or None."""
        if reader == "raddino_t1" and f == "effusion" and u in self.rows:
            return self.t1.p_eff(u, "right"), self.t1.p_eff(u, "left")
        if reader == "raddino_hemi_v" and f in self.hemi_v and (u, "right") in self.hemi_v[f]:
            return self.hemi_v[f][(u, "right")], self.hemi_v[f][(u, "left")]
        if reader == "xrv512" and u in self.feat and f in XRV_FOR:
            j = XRV_TARGETS.index(XRV_FOR[f])
            return self.feat[u]["xrv512_hemiR"][j], self.feat[u]["xrv512_hemiL"][j]
        return None

    def side_presence(self, reader, u, f, side):
        """presence score at one hemithorax (for sided insertion/removal), or None if the reader has no sides."""
        s = self.side_scores(reader, u, f)
        if s is None:
            return None
        return s[0] if side == "right" else s[1]

    # ---------------- validation
    def _ids(self, split):
        return self.train_ids if split == "train" else self.dev_ids

    def _presence_sets(self, reader, f, split, side=None):
        pos, neg = [], []
        for u in self._ids(split):
            tags = self.mesh.get(u, [])
            if side is None:
                x = self.presence_score(reader, u, f)
                lab = 1 if mesh_presence(tags, f) else (0 if is_normal(tags) else None)
            else:
                x = self.side_presence(reader, u, f, side)
                s = mesh_sides(tags, f)
                lab = None if s is None else (1 if side in s else (0 if is_normal(tags) else None))
            if x is None or lab is None:
                continue
            (pos if lab else neg).append(x)
        return pos, neg

    def _side_cases(self, reader, f, split):
        out = []
        for u in self._ids(split):
            s = mesh_sides(self.mesh.get(u, []), f)
            if s and len(s) == 1:
                sc = self.side_scores(reader, u, f)
                if sc is not None:
                    (side,) = s
                    pr, pl = sc
                    out.append((pr - pl) if side == "right" else (pl - pr))   # >0 = correct side preferred
        return out

    def _validate(self):
        V = {"presence": {}, "side": {}, "size": {}}
        cand_p = {"cardiomegaly": ["raddino_t1", "xrv512", "pspnet_ctr"], "effusion": ["raddino_t1", "xrv512"],
                  "pneumothorax": ["xrv512", "raddino_cc_v"]}
        for f in ("atelectasis", "consolidation", "edema", "opacity", "granuloma", "nodule"):
            cand_p[f] = ["xrv512", "raddino_cc_v"]
        self.ref = {}   # train reference distributions for scoring
        for f, cands in cand_p.items():
            for rd in cands:
                tp, tn = self._presence_sets(rd, f, "train")
                dp, dn = self._presence_sets(rd, f, "dev_frozen")
                if not tp and not tn:
                    continue
                a_tr, a_dv = auc(tp, tn), auc(dp, dn)
                big = len(tp) >= GATE["min_pos_train"] and a_tr >= GATE["min_auc_train"]
                small = (GATE["small_min_pos_train"] <= len(tp) < GATE["min_pos_train"]
                         and a_tr >= GATE["small_min_auc_train"])
                ok = (big or small) and (len(dp) < GATE["min_pos_dev"] or a_dv >= GATE["min_auc_dev"])
                rec = {"n_pos_train": len(tp), "n_neg_train": len(tn), "auc_train": _r(a_tr, 3),
                       "n_pos_dev": len(dp), "n_neg_dev": len(dn), "auc_dev": _r(a_dv, 3), "validated": bool(ok),
                       "cross_fit_train": rd in ("raddino_t1", "raddino_cc_v")}
                if tp and tn:
                    # thresholds (train) and how the status rule behaves on DEV labelled films
                    t_vis_pos = float(np.quantile(tn, VISIBLE_AT["removal"]))
                    t_vis_abs = float(np.quantile(tp, 1 - VISIBLE_AT["insertion"]))
                    rec.update(t_visible_present=_r(t_vis_pos, 5), t_visible_absent=_r(t_vis_abs, 5),
                               dev_pos_visible=_r(np.mean(np.array(dp) >= t_vis_pos), 3) if dp else None,
                               dev_neg_visible_present_FP=_r(np.mean(np.array(dn) >= t_vis_pos), 3) if dn else None,
                               dev_neg_visible_absent=_r(np.mean(np.array(dn) <= t_vis_abs), 3) if dn else None,
                               dev_pos_visible_absent_FN=_r(np.mean(np.array(dp) <= t_vis_abs), 3) if dp else None)
                    self.ref[("presence", rd, f, None)] = (np.array(tp), np.array(tn))
                V["presence"][f"{f}|{rd}"] = rec
            # per-hemithorax presence references (for sided insertion/removal)
            for rd in cands + (["raddino_hemi_v"] if f in self.hemi_v else []):
                for side in ("left", "right"):
                    tp, tn = self._presence_sets(rd, f, "train", side)
                    if len(tp) >= GATE["small_min_pos_train"] and len(tn) >= 20:
                        self.ref[("presence", rd, f, side)] = (np.array(tp), np.array(tn))
        cand_s = {"effusion": ["raddino_t1", "xrv512"]}
        for f in ("atelectasis", "opacity", "consolidation", "granuloma", "pneumothorax", "nodule"):
            cand_s[f] = (["raddino_hemi_v"] if f in self.hemi_v else []) + ["xrv512"]
        for f, cands in cand_s.items():
            for rd in cands:
                ct, cd = self._side_cases(rd, f, "train"), self._side_cases(rd, f, "dev_frozen")
                acc_t = float(np.mean(np.array(ct) > 0)) if ct else float("nan")
                acc_d = float(np.mean(np.array(cd) > 0)) if cd else float("nan")
                ok = (len(ct) >= GATE["min_side_train"] and acc_t >= GATE["min_side_acc_train"]
                      and (len(cd) < GATE["min_side_dev"] or acc_d >= GATE["min_side_acc_dev"]))
                # null for side visibility: |pR - pL| on train MeSH-normal films
                null = []
                for u in self.train_ids:
                    if is_normal(self.mesh.get(u, [])):
                        sc = self.side_scores(rd, u, f)
                        if sc is not None:
                            null.append(abs(sc[0] - sc[1]))
                rec = {"n_unilateral_train": len(ct), "side_acc_train": _r(acc_t, 3), "n_unilateral_dev": len(cd),
                       "side_acc_dev": _r(acc_d, 3), "validated": bool(ok),
                       "cross_fit_train": rd in ("raddino_t1", "raddino_hemi_v")}
                if null:
                    t = float(np.quantile(null, VISIBLE_AT["side_swap"]))
                    rec["t_visible_diff"] = _r(t, 5)
                    rec["train_unilateral_visible_correct"] = _r(np.mean(np.array(ct) >= t), 3) if ct else None
                    rec["train_unilateral_visible_wrong"] = _r(np.mean(np.array(ct) <= -t), 3) if ct else None
                    rec["dev_unilateral_visible_correct"] = _r(np.mean(np.array(cd) >= t), 3) if cd else None
                    rec["dev_unilateral_visible_wrong"] = _r(np.mean(np.array(cd) <= -t), 3) if cd else None
                    self.ref[("side", rd, f, None)] = np.array(null)
                V["side"][f"{f}|{rd}"] = rec
        # size: cardiomegaly (mild vs moderate/severe on MeSH), effusion (small vs moderate/large)
        for f, sev_fn, cands in (("cardiomegaly", cm_severity, ["pspnet_ctr", "raddino_t1", "xrv512"]),
                                 ("effusion", eff_severity, ["raddino_t1", "xrv512"])):
            for rd in cands:
                by = {"train": defaultdict(list), "dev_frozen": defaultdict(list)}
                for split in by:
                    for u in self._ids(split):
                        s = sev_fn(self.mesh.get(u, []))
                        x = self.presence_score(rd, u, f)
                        if s is not None and x is not None:
                            by[split][s].append(x)
                lo_t, hi_t = by["train"][1], by["train"][2] + by["train"][3]
                lo_d, hi_d = by["dev_frozen"][1], by["dev_frozen"][2] + by["dev_frozen"][3]
                a_t, a_d = auc(hi_t, lo_t), auc(hi_d, lo_d)
                ok = (min(len(lo_t), len(hi_t)) >= GATE["min_size_each"] and a_t >= GATE["min_size_auc"]
                      and (min(len(lo_d), len(hi_d)) < 3 or a_d >= 0.6))
                V["size"][f"{f}|{rd}"] = {
                    "n_by_severity_train": {str(k): len(v) for k, v in sorted(by["train"].items())},
                    "median_by_severity_train": {str(k): _r(np.median(v)) for k, v in sorted(by["train"].items())},
                    "auc_mild_vs_modsev_train": _r(a_t, 3), "n_by_severity_dev": {
                        str(k): len(v) for k, v in sorted(by["dev_frozen"].items())},
                    "auc_mild_vs_modsev_dev": _r(a_d, 3), "validated": bool(ok)}
                for k, v in by["train"].items():
                    self.ref[("size", rd, f, k)] = np.array(v)
        self.validation = V
        # pick one validated reader per (task, finding), on TRAIN numbers; T1 heads pinned where they pass
        pick, second = {}, {}   # second: best validated reader that is NOT the admission model
        for task, key in (("presence", "auc_train"), ("side", "side_acc_train"), ("size", "auc_mild_vs_modsev_train")):
            by_f = defaultdict(list)
            for k, rec in V[task].items():
                f, rd = k.split("|")
                if rec["validated"]:
                    by_f[f].append((rd == "raddino_t1", rec[key], rd))
            for f, lst in by_f.items():
                if f in ALWAYS_UNKNOWN:
                    continue
                pick[(task, f)] = max(lst)[2]
                indep = [x for x in lst if x[2] != "raddino_t1"]
                if pick[(task, f)] == "raddino_t1" and indep:
                    second[(task, f)] = max(indep)[2]
        self.pick, self.second = pick, second

    # ---------------- tagging
    def _sided(self, rd, f, sides):
        """per-hemithorax references exist (>= 10 train positives) for every claimed side."""
        return bool(sides) and all(("presence", rd, f, s) in self.ref for s in sides)

    def tag(self, item) -> dict:
        it = item if isinstance(item, dict) else item.__dict__
        u, fam, f = it["study_id"], it["family"], it["finding"]
        base = {"version": VERSION, "score": None, "reader": None, "reader_validated": False, "status": "unknown"}
        if f in ALWAYS_UNKNOWN:
            return {**base, "reason": ALWAYS_UNKNOWN[f]}
        if self.split_of.get(u) is None:
            return {**base, "reason": "study not in arena-v3 train/dev_frozen"}
        task = {"insertion": "presence", "removal": "presence", "side_swap": "side", "size_change": "size"}[fam]
        rd = self.pick.get((task, f))
        if rd is None:
            return {**base, "reason": f"no validated reader for {task}/{f}"}
        out = self._read(it, rd, task, base)
        rd2 = getattr(self, "second", {}).get((task, f))
        if rd2:   # primary is T1's admission head: also record an admission-independent reading
            o2 = self._read(it, rd2, task, base)
            out["independent"] = {k: o2.get(k) for k in ("reader", "score", "status", "raw")}
        return out

    def _read(self, it, rd, task, base):
        u, fam, f = it["study_id"], it["family"], it["finding"]
        out = {**base, "reader": rd, "reader_validated": True, "task": task,
               "shares_admission_model": rd == "raddino_t1"}
        if task == "presence":
            side = it.get("side")
            sides = ["left", "right"] if side == "bilateral" else [side] if side in ("left", "right") else []
            x, key = None, ("presence", rd, f, None)
            if self._sided(rd, f, sides):
                xs = [self.side_presence(rd, u, f, s) for s in sides]
                if None not in xs:
                    if fam == "insertion":      # claimed finding at these sides; evidence against = highest side
                        k = int(np.argmax(xs))
                    else:                       # removal of a finding present at these sides: weakest side
                        k = int(np.argmin(xs))
                    x, key = xs[k], ("presence", rd, f, sides[k])
                    out["at_side"] = sides[k]
            if x is None:
                x = self.presence_score(rd, u, f)
            if x is None or key not in self.ref:
                return {**out, "status": "unknown", "reader_validated": False, "reason": "no reader output for film"}
            pos, neg = self.ref[key]
            p_neg = ecdf_below(neg, x)                       # how far into positive land
            score = p_neg if fam == "removal" else 1.0 - ecdf_below(pos, x)
            out["raw"] = _r(x, 5)
            out["label_noise_suspect"] = bool(fam == "insertion" and p_neg >= VISIBLE_AT["removal"]) or bool(
                fam == "removal" and 1.0 - ecdf_below(pos, x) >= VISIBLE_AT["insertion"])
        elif task == "side":
            ts, es = it.get("source_side"), it.get("side")
            sc = self.side_scores(rd, u, f)
            if ts not in ("left", "right") or es not in ("left", "right") or sc is None:
                return {**out, "status": "unknown", "reader_validated": False, "reason": "side not left/right or no output"}
            pr, pl = sc
            d = (pr - pl) if ts == "right" else (pl - pr)
            score = 0.0 if d <= 0 else ecdf_below(self.ref[("side", rd, f, None)], d)
            out["raw"] = {"p_right": _r(pr, 5), "p_left": _r(pl, 5), "diff_true_minus_edited": _r(d, 5)}
            out["label_noise_suspect"] = bool(d < 0 and ecdf_below(self.ref[("side", rd, f, None)], -d)
                                              >= VISIBLE_AT["side_swap"])
        else:   # size
            so, eo = SIZE_ORD.get(str(it.get("source_size") or "").lower()), SIZE_ORD.get(str(it.get("size") or "").lower())
            x = self.presence_score(rd, u, f)
            if so is None or eo is None or so == eo or x is None:
                return {**out, "status": "unknown", "reader_validated": False, "reason": "size words unmapped or no output"}
            if eo > so:   # claim larger: share of films with >= edited severity that measure larger than this one
                ref = np.concatenate([self.ref.get(("size", rd, f, k), np.array([])) for k in range(eo, 4)])
                score = 1.0 - ecdf_below(ref, x)
            else:         # claim smaller: share of films with <= edited severity that measure smaller
                ref = np.concatenate([self.ref.get(("size", rd, f, k), np.array([])) for k in range(0, eo + 1)])
                score = ecdf_below(ref, x)
            if len(ref) < 5:
                return {**out, "status": "unknown", "reader_validated": False, "reason": "too few reference films"}
            out["raw"] = _r(x, 5)
            out["n_reference"] = int(len(ref))
        out["score"] = _r(score, 4)
        out["status"] = "visible" if score >= VISIBLE_AT[fam] else "faint"
        out["visible_at"] = VISIBLE_AT[fam]
        return out

    def summary(self):
        return {"version": VERSION, "gate": GATE, "visible_at": VISIBLE_AT, "always_unknown": ALWAYS_UNKNOWN,
                "reader_cards": READER_CARDS,
                "picked": {f"{t}|{f}": rd for (t, f), rd in sorted(self.pick.items())},
                "independent_second": {f"{t}|{f}": rd for (t, f), rd in sorted(self.second.items())},
                "validation": self.validation,
                "t1_report": {k: self.t1.report[k] for k in ("raddino_cardiomegaly", "raddino_effusion_hemi")},
                "n_films_with_features": len(self.feat)}


# ================================================================ pool tagging + IO

def sha256_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def tag_pools(readers=None, pools=("train", "dev_frozen"), out_dir=POOLS):
    rd = readers or Readers()
    manifest = {"version": VERSION, "readers_json": str(READERS_JSON.relative_to(ROOT)), "files": {}}
    coverage = {}
    for name in pools:
        src = out_dir / f"{name}.jsonl"
        dst = out_dir / f"{name}.visibility.jsonl"
        rows = [json.loads(l) for l in src.read_text().splitlines() if l.strip()]
        cov, cov_ind = defaultdict(Counter), defaultdict(Counter)
        with dst.open("w") as fh:
            for r in rows:
                v = rd.tag(r)
                fh.write(json.dumps({**r, "visibility": v}, sort_keys=True, ensure_ascii=False) + "\n")
                cov[f"{r['family']}|{r['finding']}"][v["status"]] += 1
                cov[f"{r['family']}|*"][v["status"]] += 1
                cov["*|*"][v["status"]] += 1
                si = (v.get("independent") or {}).get("status", "unknown") if v.get("shares_admission_model") \
                    else v["status"]
                for k in (f"{r['family']}|{r['finding']}", f"{r['family']}|*", "*|*"):
                    cov_ind[k][si] += 1
        manifest["files"][dst.name] = {"source": src.name, "source_sha256": sha256_file(src),
                                       "sha256": sha256_file(dst), "n": len(rows)}
        coverage[name] = {k: dict(c) for k, c in sorted(cov.items())}
        coverage[name + "|admission_independent"] = {k: dict(c) for k, c in sorted(cov_ind.items())}
    manifest["coverage"] = coverage
    (OUT_DIR / "tag_manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")
    return manifest


def load_visibility(path) -> dict:
    """item_id -> visibility dict, from a *.visibility.jsonl file (for Red search / league)."""
    out = {}
    for line in Path(path).read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            out[r["item_id"]] = r["visibility"]
    return out


def read_items_with_visibility(path):
    """[(Item, visibility)] -- schema.Item has no visibility field yet (proposed), so it is split off here."""
    from .schema import item_from_dict
    out = []
    for line in Path(path).read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            v = r.pop("visibility", None)
            out.append((item_from_dict(r), v))
    return out


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "tag"
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if cmd == "features":
        extract_features(limit=int(argv[2]) if len(argv) > 2 else None)
        return
    rd = Readers()
    READERS_JSON.write_text(json.dumps(rd.summary(), indent=1) + "\n")
    print(json.dumps({"picked": rd.summary()["picked"]}, indent=1))
    if cmd == "tag":
        m = tag_pools(rd)
        print(json.dumps(m, indent=1))


if __name__ == "__main__":
    main(sys.argv)
