"""Arena v3 Red as search (T3; design R1/R2/R3 in docs/final/REDESIGN_V2_FIRST_PRINCIPLES.md §4).

MAP-Elites over T1's edit grammar (``generator.py``). A *genome* is a parametric edit
``{study_id, family, finding, side, lobe, size, np, form, neg}``; it is rendered by T1's own candidate
functions (``cand_side_swap`` / ``cand_size_change`` / ``cand_removal`` / ``cand_insertion``) through a
``GenomeRNG`` that steers their ``rng.choice`` calls to the genome's values. So T1's grammar stays the single
source of edit text; this module only chooses *which* edit to make.

Behaviour descriptor (cell): family x finding x side x lobe x size-class x template (wording axis).
Fitness = -margin of a FIXED Blue checkpoint, only for items that pass admission.
Per-cell elites; per-generation coverage, min/mean admitted margin and template entropy.

Scorers (same interface as T2: ``score(items, blue_ckpt, image_mode) -> [ScoreRow]``):
  * ``ProxyScorer`` -- a cheap, local stand-in for Blue: a word-bigram LM over IU train reports (text term) plus
    Platt-calibrated TorchXRayVision outputs (whole film + hemithoraces) for the claim (image term). Every number
    produced with it is tagged ``model = PROXY_MODEL``. It is NOT Blue.
  * T2's ``radarena.arena_v3.scorer.score`` when it exists (``get_scorer('t2')``).

Admission: T1's ``admission.py`` when it exists; otherwise ``fallback_admission`` (T1's lint + family validator,
T1's MeSH label check, and a text-only (blank-image) margin cap).

Label-noise audit (R3 risk): ``RadDinoAuditor`` -- cross-fitted RAD-DINO linear heads (effusion per hemithorax,
cardiomegaly) trained on TRAIN studies only; independent of the proxy Blue (different encoder).

R2: ``rewrite_jobs`` / ``apply_rewrite`` build and check best-of-N fluent LLM rewrites (Modal worker:
``scripts/arena_v3_red_rewrite_modal.py``, IBM Granite 3.3 8B -- not the Blue model family and not the checker).

Only TRAIN studies of ``configs/arena_v3_splits.json`` are used; forbidden ids are asserted.
Outputs go to runs/arena-v3/red/.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import random
import re
import time
from collections import Counter, defaultdict
from dataclasses import asdict
from pathlib import Path

import numpy as np

from radarena.red_v2 import attrs, body, concept_mentions, consistency_lint

from . import generator as G
from . import splits as SP
from .schema import Item, ScoreRow

ROOT = Path(__file__).resolve().parents[3]
RED_DIR = ROOT / "runs/arena-v3/red"
CACHE = RED_DIR / "cache"
P12 = ROOT / "runs/_scratch/sf-p12-raddino-20261206"
PROXY_MODEL = "PROXY:xrv-platt+iu-bigram (not Blue)"
PROXY_CKPT = "proxy-c0"
FAMILIES = ("side_swap", "size_change", "insertion", "removal")

# ---------------------------------------------------------------- data


def load_train_studies(splits=None) -> dict:
    """{study_id: study} for arena v3 TRAIN studies only (asserts none is forbidden)."""
    splits = splits or SP.load_splits()
    train = set(splits["train"])
    bad = train & SP.forbidden_ids(splits)
    assert not bad, f"forbidden ids in train split: {sorted(bad)[:5]}"
    out = {}
    for st in SP.load_studies():
        if st["study_id"] in train:
            out[st["study_id"]] = st
    return out


class World:
    """Train studies + MeSH + T1 labels + an eligibility index {(family, finding): [study_id]}."""

    def __init__(self, studies=None, mesh=None, sha_cache_path=CACHE / "sha256.json", index_path=None):
        self.studies = studies if studies is not None else load_train_studies()
        self.mesh = mesh if mesh is not None else G.load_mesh()
        self.labels = {sid: G.study_labels(st, self.mesh.get(sid, [])) for sid, st in self.studies.items()}
        self.sha_cache_path = Path(sha_cache_path) if sha_cache_path else None
        self.sha_cache = {}
        if self.sha_cache_path and self.sha_cache_path.exists():
            self.sha_cache = json.loads(self.sha_cache_path.read_text())
        self.index = self._build_index(index_path)

    def _build_index(self, path):
        key = hashlib.sha256(("|".join(sorted(self.studies)) + G.GEN_VERSION).encode()).hexdigest()[:12]
        if path and Path(path).exists():
            d = json.loads(Path(path).read_text())
            if d.get("key") == key:
                return {tuple(k.split("|")): v for k, v in d["index"].items()}
        idx = defaultdict(list)
        for sid, st in sorted(self.studies.items(), key=lambda kv: int(kv[0])):
            for fam, f in self.eligible(sid):
                idx[(fam, f)].append(sid)
        idx = dict(idx)
        if path:
            Path(path).parent.mkdir(parents=True, exist_ok=True)
            Path(path).write_text(json.dumps({"key": key, "index": {"|".join(k): v for k, v in idx.items()}}))
        return idx

    def eligible(self, sid):
        """(family, finding) pairs that T1's grammar can render on this study and that pass T1's MeSH check."""
        st, lab, tags = self.studies[sid], self.labels[sid], self.mesh.get(sid, [])
        rng = random.Random(f"elig:{sid}")
        cands = (G.cand_side_swap(st, lab) + G.cand_size_change(st, lab, rng) + G.cand_removal(st, lab, rng)
                 + G.cand_insertion(st, lab, rng, n_per_study=99))
        return sorted({(c["family"], c["finding"]) for c in cands if G.label_ok_train(c, lab, tags)})

    def save_sha(self):
        if self.sha_cache_path:
            self.sha_cache_path.parent.mkdir(parents=True, exist_ok=True)
            self.sha_cache_path.write_text(json.dumps(self.sha_cache))


# ---------------------------------------------------------------- genome -> T1 grammar

GENOME_KEYS = ("study_id", "family", "finding", "side", "lobe", "size", "np", "form", "neg")
LUNG_LOBED = ("consolidation", "opacity", "atelectasis", "nodule")
SIZE_SWAP_VALUES = sorted({v for vs in G.SIZE_SWAP.values() for v in vs})


class GenomeRNG(random.Random):
    """A seeded Random whose choice() prefers the genome's values; T1's candidate functions call
    rng.choice(SIDES[f]), rng.choice(LOBES[side]), rng.choice(SIZES[f]), rng.choice(noun_phrases(...)) [tid first],
    rng.choice(forms) [fid first], rng.choice(NEGATIONS[f]) [tid first] and rng.choice(SIZE_SWAP[term])."""

    def __init__(self, genome, seed=0):
        super().__init__(f"{seed}:{json.dumps(genome, sort_keys=True)}")
        self.g = genome
        self.wants = [genome.get(k) for k in ("side", "lobe", "size", "np", "form", "neg")]

    def choice(self, seq):
        seq = list(seq)
        for want in self.wants:
            if want is None and self.g.get("finding") not in ("cardiomegaly", "edema"):
                continue
            for el in seq:
                key = el[0] if isinstance(el, tuple) else el
                if key == want:
                    return el
        return super().choice(seq)

    def shuffle(self, x, *a, **k):
        super().shuffle(x)
        f = self.g.get("finding")
        if f in x:
            x.remove(f)
            x.insert(0, f)


def parse_template(template_id):
    """T1 template ids -> genome wording genes."""
    p = template_id.split(".")
    if p[0] == "ins" and len(p) >= 4:
        return {"np": p[2], "form": p[3]}
    if p[0] == "rem" and len(p) >= 3:
        return {"neg": p[2]}
    return {}


def render(world, genome, seed=0):
    """genome -> (Item, realized genome) via T1's grammar, or (None, reason)."""
    sid, fam, f = genome["study_id"], genome["family"], genome["finding"]
    st, lab, tags = world.studies[sid], world.labels[sid], world.mesh.get(sid, [])
    rng = GenomeRNG(genome, seed)
    if fam == "side_swap":
        cands = G.cand_side_swap(st, lab)
    elif fam == "size_change":
        cands = G.cand_size_change(st, lab, rng)
    elif fam == "removal":
        cands = G.cand_removal(st, lab, rng)
    elif fam == "insertion":
        cands = G.cand_insertion(st, lab, rng, n_per_study=1)
    else:
        return None, f"unknown family {fam}"
    cands = [c for c in cands if c["finding"] == f]
    if not cands:
        return None, "no_candidate"
    c = cands[0]
    if not G.label_ok_train(c, lab, tags):
        return None, "mesh_label_check_failed"
    prim = c["primary"]
    new_text = next(s["text"] for s in c["edited"] if s["id"] == prim)
    old_text = next(s["text"] for s in st["sentences"] if s["id"] == prim)
    if body(new_text) == body(old_text):
        return None, "no_change"
    c["labels"] = {k: v for k, v in lab.items() if not k.startswith("_")}
    item = G.make_item(st, c, "train", world.sha_cache)
    item.labels = {"study": c["labels"], "label_source": "text+mesh"}
    item.provenance.update({"red": "t3-map-elites", "genome": {k: genome.get(k) for k in GENOME_KEYS}})
    real = dict(genome, side=c["side"], lobe=c["lobe"], size=c["size"], **parse_template(c["template_id"]))
    return item, real


def random_genome(world, rng, weights_fn=None, family=None, finding=None):
    keys = [k for k in world.index if (family is None or k[0] == family) and (finding is None or k[1] == finding)]
    if not keys:
        return None
    # uniform over (family, finding) pairs first, so rare findings are not swamped by common ones
    fam, f = keys[rng.randrange(len(keys))]
    sid = pick_study(world, fam, f, rng, weights_fn)
    g = {"study_id": sid, "family": fam, "finding": f, "side": None, "lobe": None, "size": None,
         "np": None, "form": None, "neg": None}
    return randomize_attrs(g, rng)


def pick_study(world, fam, f, rng, weights_fn=None, exclude=None):
    pool = [s for s in world.index[(fam, f)] if s != exclude] or world.index[(fam, f)]
    if weights_fn is None:
        return pool[rng.randrange(len(pool))]
    w = np.array([weights_fn(s, f) for s in pool], dtype=float)
    w = w / w.sum()
    return pool[int(np.searchsorted(np.cumsum(w), rng.random()))] if len(pool) > 1 else pool[0]


def randomize_attrs(g, rng):
    fam, f = g["family"], g["finding"]
    if fam == "insertion":
        g["side"] = rng.choice(G.SIDES[f])
        g["lobe"] = rng.choice(G.LOBES[g["side"]]) if f in LUNG_LOBED else None
        g["size"] = rng.choice(G.SIZES[f])
        nps = G.noun_phrases(f, g["side"], g["lobe"], g["size"])
        g["np"] = rng.choice(nps)[0] if nps else None
        g["form"] = rng.choice(["f1", "f2", "f3", "f4", "w1"] if f == "cardiomegaly" else ["f1", "f2", "w1"])
    elif fam == "removal":
        g["neg"] = rng.choice(G.NEGATIONS[f])[0]
    elif fam == "size_change":
        g["size"] = rng.choice(SIZE_SWAP_VALUES)
    return g


def mutate(world, genome, rng, weights_fn=None, finding_w=0.5):
    """1-2 mutation operators on an edit genome: template, size, side, lobe, study hop, finding/family hop."""
    g = dict(genome)
    fam, f = g["family"], g["finding"]
    ops = {"study": 3.0}
    if fam == "insertion":
        ops.update(template=2.0, size=1.0, side=1.0)
        if f in LUNG_LOBED:
            ops["lobe"] = 1.0
    if fam == "removal" and len(G.NEGATIONS[f]) > 1:
        ops["template"] = 1.5
    if fam == "size_change":
        ops["size"] = 1.0
    if len(world.index) > 1:
        ops["finding"] = finding_w
    names, wts = list(ops), list(ops.values())
    for _ in range(1 + (rng.random() < 0.3)):
        op = rng.choices(names, weights=wts)[0]
        if op == "study":
            g["study_id"] = pick_study(world, g["family"], g["finding"], rng, weights_fn, exclude=g["study_id"])
        elif op == "template" and g["family"] == "insertion":
            if rng.random() < 0.5:
                nps = G.noun_phrases(g["finding"], g["side"], g["lobe"], g["size"])
                g["np"] = rng.choice(nps)[0] if nps else None
            else:
                g["form"] = rng.choice(["f1", "f2", "f3", "f4", "w1"] if g["finding"] == "cardiomegaly"
                                       else ["f1", "f2", "w1"])
        elif op == "template" and g["family"] == "removal":
            g["neg"] = rng.choice([n for n, _ in G.NEGATIONS[g["finding"]] if n != g["neg"]] or [g["neg"]])
        elif op == "size" and g["family"] == "insertion":
            g["size"] = rng.choice([s for s in G.SIZES[g["finding"]] if s != g["size"]] or [g["size"]])
        elif op == "size":
            g["size"] = rng.choice(SIZE_SWAP_VALUES)
        elif op == "side" and g["family"] == "insertion":
            g["side"] = rng.choice([s for s in G.SIDES[g["finding"]] if s != g["side"]] or [g["side"]])
            if g["finding"] in LUNG_LOBED and g["lobe"] not in G.LOBES.get(g["side"], []):
                g["lobe"] = rng.choice(G.LOBES[g["side"]])
        elif op == "lobe" and g["family"] == "insertion" and g["side"] in G.LOBES:
            g["lobe"] = rng.choice([x for x in G.LOBES[g["side"]] if x != g["lobe"]] or [g["lobe"]])
        elif op == "finding":
            here = [k for k in world.index if g["study_id"] in set(world.index[k]) and k != (g["family"], g["finding"])]
            if here:
                fam2, f2 = here[rng.randrange(len(here))]
            else:
                keys = list(world.index)
                fam2, f2 = keys[rng.randrange(len(keys))]
                g["study_id"] = pick_study(world, fam2, f2, rng, weights_fn)
            g.update(family=fam2, finding=f2)
            g = randomize_attrs(g, rng)
    return g


# ---------------------------------------------------------------- descriptors

SIZE_CLASS = {}
for _w in ("small", "tiny", "trace", "mild", "minimal", "mildly", "minimally", "focal", "subsegmental", "patchy",
           "streaky", "platelike"):
    SIZE_CLASS[_w] = "S"
for _w in ("moderate", "moderately"):
    SIZE_CLASS[_w] = "M"
for _w in ("large", "severe", "marked", "severely", "markedly", "diffuse", "lobar", "confluent", "massive"):
    SIZE_CLASS[_w] = "L"


def size_class(size):
    if not size:
        return "-"
    s = size.lower()
    if s in SIZE_CLASS:
        return SIZE_CLASS[s]
    m = re.match(r"([\d.]+)\s*(mm|cm)", s)
    if m:
        v = float(m.group(1)) * (0.1 if m.group(2) == "mm" else 1.0)
        return "S" if v < 1.0 else ("M" if v < 1.5 else "L")
    return "?"


def wording(item):
    """Template / wording axis. size_change ids carry the sizes, which are already a separate axis."""
    t = item.template_id
    if t.startswith("swap.size."):
        return "swap.size.inplace"
    if item.generator == "llm_rewrite":
        return "llm." + t
    return t


VIS_STATUSES = ("visible", "faint", "unknown", "suspect")


def visibility_status(item):
    """Headline visibility (spec "Visibility", manager rule): the ADMISSION-INDEPENDENT reading when the item has one
    (``visibility['independent']``, e.g. XRV-512 for effusion/cardiomegaly where T1's RAD-DINO heads are also the
    admission checker), else the primary reading; items flagged ``label_noise_suspect`` -> 'suspect' (excluded from
    headline numbers, reported apart). Reads item.visibility, falling back to provenance['visibility']."""
    v = getattr(item, "visibility", None) or (item.provenance or {}).get("visibility") or {}
    if not isinstance(v, dict):
        return v if v in VIS_STATUSES else "unknown"
    if v.get("label_noise_suspect") or (v.get("independent") or {}).get("label_noise_suspect"):
        return "suspect"
    st = (v.get("independent") or {}).get("status") or v.get("status")
    return st if st in VIS_STATUSES else "unknown"


def descriptor(item, with_template=True):
    d = (item.family, item.finding, item.side or "-", item.lobe or "-", size_class(item.size), visibility_status(item))
    return d + (wording(item),) if with_template else d


class VisibilityStub:
    """Stand-in until src/radarena/arena_v3/visibility.py exists: RAD-DINO heads (cross-fit, train only) where they
    apply -- effusion and cardiomegaly; everything else 'unknown'. Visible = the TRUE state is clear on the film
    (finding present with head p >= spec95 threshold, or for insertions the finding clearly absent, p < bal threshold
    / 4); faint otherwise. CAVEAT: T1's admission also uses RAD-DINO heads, so this stub is not independent of the
    admission checker as the spec requires of the real reader."""

    reader = "t3-stub:raddino-heads"

    def __init__(self, world, auditor=None):
        self.aud = auditor or RadDinoAuditor(world)

    def __call__(self, item):
        a, s, f, fam = self.aud, item.study_id, item.finding, item.family
        out = {"score": None, "reader": self.reader, "reader_validated": False, "status": "unknown"}
        if s not in a.p["eff_L"]:
            return out
        if f == "effusion":
            pside = {"left": a.p["eff_L"][s], "right": a.p["eff_R"][s]}
            th = a.thr["eff"]
            if fam == "insertion":
                p = max(pside.values())
                out.update(score=p, status="visible" if p < th["bal"] / 4 else "faint")
            else:
                p = pside.get(item.source_side, max(pside.values()))
                out.update(score=p, status="visible" if p >= th["spec95"] else "faint")
        elif f == "cardiomegaly" and s in a.p["cardiomegaly"]:
            p, th = a.p["cardiomegaly"][s], a.thr["cardiomegaly"]
            if fam == "insertion":
                out.update(score=p, status="visible" if p < th["bal"] / 4 else "faint")
            else:
                out.update(score=p, status="visible" if p >= th["spec95"] else "faint")
        return out


def get_visibility(world, auditor=None):
    """visibility.Readers().tag (the validated readers; build on Modal only -- it fits heads) when its inputs exist,
    else VisibilityStub."""
    try:
        from . import visibility as V
        if V.FEATURES.exists():
            return V.Readers(verbose=False).tag
    except ImportError:
        pass
    return VisibilityStub(world, auditor)


def cell_key(d):
    return "|".join(str(x) for x in d)


def norm_entropy(counts):
    c = np.array([v for v in counts.values() if v > 0], dtype=float)
    if len(c) <= 1:
        return 0.0
    p = c / c.sum()
    return float(-(p * np.log(p)).sum() / math.log(len(c)))


# ---------------------------------------------------------------- proxy Blue

XRV_IDX = {"effusion": 7, "pneumothorax": 3, "cardiomegaly": 10, "consolidation": 1, "opacity": 16,
           "atelectasis": 0, "edema": 4, "nodule": 14, "granuloma": 14}
SIZE_ORD = {"S": 0, "M": 1, "L": 2}
TOK = re.compile(r"[a-z]+|\d+(?:\.\d+)?|[^\sa-z\d]")


def _tokens(s):
    return ["<s>"] + TOK.findall(s.lower()) + ["</s>"]


class BigramLM:
    """Absolute-discount interpolated bigram LM over sentence bodies (log P in nats)."""

    def __init__(self, sentences, d=0.75):
        self.d = d
        self.uni, self.bi, self.ctx = Counter(), Counter(), Counter()
        self.followers = defaultdict(set)
        for s in sentences:
            t = _tokens(s)
            self.uni.update(t[1:])
            for a, b in zip(t, t[1:]):
                self.bi[(a, b)] += 1
                self.ctx[a] += 1
                self.followers[a].add(b)
        self.n = sum(self.uni.values())
        self.v = len(self.uni) + 1

    def logp(self, s):
        t = _tokens(s)
        lp = 0.0
        for a, b in zip(t, t[1:]):
            pu = (self.uni.get(b, 0) + 0.1) / (self.n + 0.1 * self.v)
            c = self.ctx.get(a, 0)
            if c:
                lam = self.d * len(self.followers[a]) / c
                p = max(self.bi.get((a, b), 0) - self.d, 0) / c + lam * pu
            else:
                p = pu
            lp += math.log(p)
        return lp


def load_film_features(uids=None):
    """{uid: {'full': xrv18, 'L': xrv18, 'R': xrv18, 'rd_cc': 1536, 'rd_L': 1536, 'rd_R': 1536}} from the P12 cache
    (one frontal film per study; S5 test + eval v4 were never embedded). Cached as one npz under runs/arena-v3/red."""
    path = CACHE / "film_features.npz"
    if not path.exists():
        rows = defaultdict(list)
        for ch in sorted((P12 / "emb").glob("chunk*.npz")):
            z = np.load(ch, allow_pickle=True)
            rows["uids"] += [str(u) for u in z["uids"]]
            rows["xrv_full"].append(z["xrv_full_out"])
            rows["xrv_L"].append(z["xrv_hemiL_out"])
            rows["xrv_R"].append(z["xrv_hemiR_out"])
            rows["rd_cc"].append(np.concatenate([z["rd_cc_cls"], z["rd_cc_mean"]], 1).astype(np.float16))
            rows["rd_L"].append(np.concatenate([z["rd_hemiL_cls"], z["rd_hemiL_mean"]], 1).astype(np.float16))
            rows["rd_R"].append(np.concatenate([z["rd_hemiR_cls"], z["rd_hemiR_mean"]], 1).astype(np.float16))
        path.parent.mkdir(parents=True, exist_ok=True)
        np.savez(path, uids=np.array(rows["uids"]), **{k: np.concatenate(v) for k, v in rows.items() if k != "uids"})
    z = np.load(path)
    uid = [str(u) for u in z["uids"]]
    keep = set(uids) if uids is not None else None
    out = {}
    for i, u in enumerate(uid):
        if keep is None or u in keep:
            out[u] = {"full": z["xrv_full"][i], "L": z["xrv_L"][i], "R": z["xrv_R"][i],
                      "rd_cc": z["rd_cc"][i].astype(np.float32), "rd_L": z["rd_L"][i].astype(np.float32),
                      "rd_R": z["rd_R"][i].astype(np.float32)}
    return out


def _logit(p):
    p = np.clip(p, 1e-4, 1 - 1e-4)
    return np.log(p / (1 - p))


def fit_logreg(X, y, l2=1.0, w=None, iters=60):
    """L2 logistic regression by Newton/IRLS (X already standardized, bias added here). Returns weight vector."""
    X = np.hstack([X, np.ones((len(X), 1))])
    w0 = np.zeros(X.shape[1])
    sw = np.ones(len(y)) if w is None else w
    R = l2 * np.eye(X.shape[1])
    R[-1, -1] = 0.0
    for _ in range(iters):
        p = 1 / (1 + np.exp(-X @ w0))
        g = X.T @ (sw * (p - y)) + R @ w0
        H = (X * (sw * p * (1 - p))[:, None]).T @ X + R
        step = np.linalg.solve(H, g)
        w0 -= step
        if np.abs(step).max() < 1e-6:
            break
    return w0


def predict_logreg(w, X):
    return 1 / (1 + np.exp(-(np.hstack([X, np.ones((len(X), 1))]) @ w)))


def auc(y, s):
    y, s = np.asarray(y), np.asarray(s)
    pos, neg = s[y == 1], s[y == 0]
    if not len(pos) or not len(neg):
        return float("nan")
    r = np.argsort(np.argsort(np.concatenate([pos, neg]))) + 1
    return float((r[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


class ProxyScorer:
    """Stand-in Blue with T2's interface. log P(sentence | image) = w_text * bigram(sentence) + image term, where the
    image term is the calibrated XRV log-likelihood of the sentence's claim (presence, side, size). Deterministic, free.
    Rows carry model=PROXY_MODEL so nothing downstream can mistake them for Blue."""

    def __init__(self, world, w_text=0.3, w_side=1.0, w_size=0.5, feats=None, lm=None, length_norm=10):
        self.world = world
        self.length_norm = length_norm  # text log-prob = mean token log-prob x length_norm (None = raw sum)
        self.w_text, self.w_side, self.w_size = w_text, w_side, w_size
        self.feats = feats if feats is not None else load_film_features(world.studies)
        self.lm = lm or BigramLM([body(s["text"]) for st in world.studies.values() for s in st["sentences"]])
        self.platt = {}
        for f, j in XRV_IDX.items():
            sids = [s for s in world.studies if s in self.feats]
            x = _logit(np.array([self.feats[s]["full"][j] for s in sids]))[:, None]
            y = np.array([1.0 if G.mesh_has(world.mesh.get(s, []), f) else 0.0 for s in sids])
            if y.sum() < 3:
                self.platt[f] = np.array([1.0, 0.0])
                continue
            self.platt[f] = fit_logreg(x, y, l2=1e-3)
        self.calls = 0

    def prob(self, sid, f, where="full"):
        j = XRV_IDX[f]
        a, b = self.platt[f]
        return float(1 / (1 + np.exp(-(a * _logit(self.feats[sid][where][j]) + b))))

    def uncertainty(self, sid, f):
        """Blue's own image-feature uncertainty for (study, finding): 1 - |2p - 1| (image-aware targeting)."""
        if sid not in self.feats or f not in XRV_IDX:
            return 0.5
        return 1.0 - abs(2 * self.prob(sid, f) - 1)

    def claim_loglik(self, claim, sid):
        f = claim["finding"]
        if sid is None or sid not in self.feats or f not in XRV_IDX:
            return 0.0
        p = min(max(self.prob(sid, f), 1e-4), 1 - 1e-4)
        if not claim["present"]:
            return math.log(1 - p)
        ll = math.log(p)
        side = claim.get("side")
        if side in ("left", "right", "bilateral"):
            pl, pr = self.prob(sid, f, "L"), self.prob(sid, f, "R")
            if side == "bilateral":
                ll += self.w_side * math.log(max(2 * min(pl, pr) / (pl + pr), 1e-4))
            else:
                ll += self.w_side * math.log(max((pl if side == "left" else pr) / (pl + pr), 1e-4))
        z = SIZE_ORD.get(size_class(claim.get("size")))
        if z is not None and f in ("effusion", "pneumothorax", "cardiomegaly"):
            ll -= self.w_size * (z - 2 * p) ** 2 / 2
        return ll

    def text_logp(self, s):
        lp = self.lm.logp(s)
        return lp if not self.length_norm else lp / (len(_tokens(s)) - 1) * self.length_norm

    def image_sid(self, item, image_mode):
        if image_mode == "true":
            return item.study_id
        if image_mode == "blank":
            return None
        if item.decoy and item.decoy.get("study_id"):
            return item.decoy["study_id"]
        return decoy_study(self.world, item)

    def score(self, items, blue_ckpt=PROXY_CKPT, image_mode="true"):
        rows = []
        for it in items:
            self.calls += 1
            src, edt = claims(it)
            sid = self.image_sid(it, image_mode)
            ts, te = self.text_logp(it.sentence_source), self.text_logp(it.sentence_edited)
            ims, ime = self.claim_loglik(src, sid), self.claim_loglik(edt, sid)
            lps, lpe = self.w_text * ts + ims, self.w_text * te + ime
            feats = {"text_margin": self.w_text * (ts - te), "image_margin": ims - ime, "image_study": sid}
            if sid in self.feats and it.finding in XRV_IDX:
                feats["p_finding"] = self.prob(sid, it.finding)
            rows.append(ScoreRow(item_id=it.item_id, blue_ckpt=blue_ckpt, image_mode=image_mode, logp_source=lps,
                                 logp_edited=lpe, margin=lps - lpe, features=feats, model=PROXY_MODEL,
                                 processor_budget="proxy", cost_usd=0.0,
                                 image_sha256="" if sid is None else f"proxy-film-{sid}"))
        return rows


def claims(item):
    """(source claim, edited claim) from the item's public edit attributes."""
    f = item.finding
    if item.family == "side_swap":
        return ({"finding": f, "present": True, "side": item.source_side, "size": item.source_size},
                {"finding": f, "present": True, "side": item.side, "size": item.size})
    if item.family == "size_change":
        return ({"finding": f, "present": True, "side": item.source_side, "size": item.source_size},
                {"finding": f, "present": True, "side": item.side, "size": item.size})
    if item.family == "removal":
        return ({"finding": f, "present": True, "side": item.source_side, "size": item.source_size},
                {"finding": f, "present": False})
    return ({"finding": f, "present": False}, {"finding": f, "present": True, "side": item.side, "size": item.size})


def decoy_study(world, item):
    """A deterministic training study whose MeSH carries the edited claim (for the proxy's decoy mode)."""
    _, edt = claims(item)
    f = item.finding
    pool = sorted((s for s in world.studies if (G.mesh_has(world.mesh.get(s, []), f, edt.get("side") if edt["present"]
                   and edt.get("side") in ("left", "right") else None) == edt["present"]) and s != item.study_id),
                  key=int)
    if not pool:
        return None
    h = int(hashlib.sha256(item.item_id.encode()).hexdigest(), 16)
    return pool[h % len(pool)]


# ---------------------------------------------------------------- scorer / admission adapters


def get_scorer(kind="proxy", world=None, **kw):
    """'proxy' -> ProxyScorer; 't2' -> T2's scorer.score (raises ImportError until T2 lands)."""
    if kind == "proxy":
        return ProxyScorer(world, **kw)
    if kind == "t2":
        from . import scorer as T2  # noqa: F401  (T2-owned)

        class _T2:
            model = "t2"

            def __init__(self):
                self.calls = 0
                self.cost = 0.0

            def score(self, items, blue_ckpt, image_mode="true"):
                rows = T2.score(items, blue_ckpt, image_mode)
                rows = [r if isinstance(r, ScoreRow) else ScoreRow(**r) for r in rows]
                self.calls += len(items)
                self.cost += sum(r.cost_usd for r in rows)
                return rows

            def uncertainty(self, sid, f):
                return 0.5
        return _T2()
    raise ValueError(kind)


def fallback_admission(item, scorer, blue_ckpt, text_cap=2.0):
    """Stand-in for T1's admission.py: T1 lint + family validator ok, T1 MeSH label check (already enforced at render),
    and text-only margin (blank image) <= text_cap, i.e. the text alone does not give the edit away."""
    lint = item.admission.get("lint", {})
    ok_lint = bool(lint.get("ok")) and bool(lint.get("family_ok"))
    tm = None
    if ok_lint:
        tm = scorer.score([item], blue_ckpt, "blank")[0].margin
    adm = dict(item.admission)
    adm.update({"text_only_margin": tm, "text_only_cap": text_cap,
                "independent_check": {"kind": "mesh_label_ok", "ok": True},
                "admitted": bool(ok_lint and tm is not None and tm <= text_cap),
                "admission_impl": "t3-fallback"})
    return adm


class T1Admission:
    """T1's admission (generator.admit: lint + family validator, in-domain trigram text-only band, independent image
    check on RAD-DINO/XRV heads, decoy). image_guard=False keeps items whose ONLY rejection is the image check
    (flagged image_guard_would_reject) -- used to measure the label-noise risk without the guard."""

    def __init__(self, world, image_guard=True, cfg=None, seed=0):
        from .admission import ImageChecker, TrigramLM
        train = [world.studies[s] for s in sorted(world.studies, key=int)]
        self.lm = TrigramLM(train)
        labels_cache = {sid: G.study_labels(st) for sid, st in world.studies.items()}
        self.img = ImageChecker(sorted(world.studies, key=int), world.mesh, lambda u: labels_cache.get(u, {}),
                                seed=seed)
        self.decoys = G.DecoyIndex(train, world.mesh)
        self.cfg = {**G.DEFAULTS, **(cfg or {})}
        self.rng = random.Random(f"t1adm:{seed}")
        self.image_guard = image_guard

    def __call__(self, item, scorer=None, ckpt=None):
        G.admit([item], self.lm, self.img, self.decoys, self.cfg, self.rng)
        a = item.admission
        a["admission_impl"] = "t1:generator.admit" + ("" if self.image_guard else " (image guard off)")
        a["image_guard_would_reject"] = "independent_check_disagree" in a.get("reject_reasons", [])
        if not self.image_guard and a["reject_reasons"] == ["independent_check_disagree"]:
            item.decoy = self.decoys.choose(item, self.rng)
            a["admitted"] = item.decoy is not None
            a["reject_reasons"] = [] if a["admitted"] else ["no_decoy"]
        return a


def get_admission(world, image_guard=True):
    """T1's admission (needs scikit-learn: run under `uv run --with scikit-learn`), else the t3 fallback."""
    try:
        return T1Admission(world, image_guard=image_guard)
    except ImportError:
        return fallback_admission


# ---------------------------------------------------------------- MAP-Elites


class Archive:
    def __init__(self):
        self.elites = {}   # cell -> {'item', 'margin', 'genome'}

    def offer(self, cell, item, margin, genome):
        cur = self.elites.get(cell)
        if cur is None or margin < cur["margin"]:
            self.elites[cell] = {"item": item, "margin": margin, "genome": genome}
            return True
        return False

    def stats(self):
        m = [e["margin"] for e in self.elites.values()]
        tmpl = Counter(wording(e["item"]) for e in self.elites.values())
        coarse = {cell_key(descriptor(e["item"], False)) for e in self.elites.values()}
        studies = Counter(e["item"].study_id for e in self.elites.values())
        return {"cells": len(m), "coarse_cells": len(coarse), "min_margin": min(m) if m else None,
                "mean_margin": float(np.mean(m)) if m else None, "template_entropy": norm_entropy(tmpl),
                "n_templates": len(tmpl), "n_studies": len(studies),
                "max_study_share": max(studies.values()) / len(m) if m else None}


class RedRun:
    """Generational MAP-Elites (or random sampling) as an ask/tell loop against a FIXED Blue.

    ask()  -> the next generation's admitted candidates (up to `batch`): proposals are rendered by T1's grammar and go
              through the cheap admission checks (lint, trigram text-only band, RAD-DINO/XRV check, decoy) first, so
              only survivors reach Blue. Faint proposals are capped at `faint_cap` x batch; retired cells are skipped.
    tell(rows, ctrl) -> one batched Blue result for that generation (true-image rows, plus {item_id: {mode: margin}}
              for control modes such as blank/decoy); updates elites, evasion counts and retirement.
    Fitness 'raw' = true-image margin; 'image' = true - blank (image-attributable margin).
    A cell retires after `retire_k` evasions (true-image margin <= 0): no more proposals are scored there and its elite
    is no longer a parent. Visibility (visible / faint / unknown) is a cell axis.
    Budget = number of unique admitted items scored on the true image."""

    def __init__(self, world, blue_ckpt, mode="map_elites", budget=1000, batch=50, n_init=200, seed=0,
                 targeting=False, target_gamma=2.0, admit=None, max_attempts_factor=20, tournament_p=0.9,
                 tournament_k=8, random_frac=0.2, control_modes=(), fitness="raw", visibility_fn=None, retire_k=3,
                 faint_cap=0.10, uncertainty_fn=None, scorer=None):
        assert fitness in ("raw", "image"), fitness
        if fitness == "image" and "blank" not in control_modes:
            control_modes = tuple(control_modes) + ("blank",)
        self.world, self.blue, self.mode, self.budget, self.batch, self.n_init = world, blue_ckpt, mode, budget, \
            batch, n_init
        self.seed, self.targeting, self.fitness, self.control_modes = seed, targeting, fitness, tuple(control_modes)
        self.admit, self.scorer = admit or fallback_admission, scorer
        self.max_attempts = budget * max_attempts_factor
        self.tp, self.tk, self.random_frac = tournament_p, tournament_k, random_frac
        self.visibility_fn, self.retire_k, self.faint_cap = visibility_fn, retire_k, faint_cap
        self.rng = random.Random(f"{mode}:{seed}:{targeting}")
        # shared stream for random proposals: with the same seed the random arm's first generation equals MAP-Elites'
        # random init, so a cached Blue (T2) scores those items once for both arms
        self.init_rng = random.Random(f"init:{seed}:{targeting}")
        self.weights_fn = None
        if targeting:
            unc = uncertainty_fn or (lambda s, f: scorer.uncertainty(s, f))
            self.weights_fn = lambda s, f: 0.02 + unc(s, f) ** target_gamma  # noqa: E731
        self.arch, self.retired, self.evasions = Archive(), {}, Counter()
        self.seen, self.scored, self.counts, self.gens = {}, [], Counter(), []
        self.pending, self.t0 = [], time.time()

    def done(self):
        return self.counts["scored"] >= self.budget or self.counts["attempts"] >= self.max_attempts

    def _propose(self):
        c, rng = self.counts, self.rng
        if self.mode == "random" or not self.arch.elites or c["scored"] < self.n_init:
            return random_genome(self.world, self.init_rng, self.weights_fn)
        if rng.random() < self.random_frac:
            return random_genome(self.world, rng, self.weights_fn)
        cells = [x for x in self.arch.elites if x not in self.retired] or list(self.arch.elites)
        if rng.random() < self.tp:   # fitness pressure: best of k random elites
            pick = min((cells[rng.randrange(len(cells))] for _ in range(self.tk)),
                       key=lambda x: self.arch.elites[x]["margin"])
        else:                        # diversity: uniform over cells
            pick = cells[rng.randrange(len(cells))]
        return mutate(self.world, self.arch.elites[pick]["genome"], rng, self.weights_fn)

    def ask(self):
        if self.done():
            return []
        cand, n_faint, c = [], 0, self.counts
        recent = {r["item_id"] for r in self.scored[-500:]}
        while len(cand) < self.batch and c["attempts"] < self.max_attempts:
            c["attempts"] += 1
            g = self._propose()
            if g is None:
                continue
            key = json.dumps(g, sort_keys=True)
            if key in self.seen:
                c["dup_genome"] += 1
                continue
            item, real = render(self.world, g)
            self.seen[key] = item.item_id if item else None
            if item is None:
                c[f"reject:{real}"] += 1
                continue
            if item.item_id in recent or any(item.item_id == x[0].item_id for x in cand):
                c["dup_item"] += 1
                continue
            if self.visibility_fn is not None:
                item.visibility = self.visibility_fn(item)
            vis = visibility_status(item)
            if cell_key(descriptor(item)) in self.retired:
                c["retired_cell_skip"] += 1
                continue
            if vis == "faint" and n_faint + 1 > self.faint_cap * self.batch:
                c["faint_capped"] += 1
                continue
            item.admission = self.admit(item, self.scorer, self.blue)
            if not item.admission.get("admitted"):
                c["not_admitted"] += 1
                continue
            n_faint += vis == "faint"
            cand.append((item, real))
        self.pending, self.n_faint = cand, n_faint
        return [x[0] for x in cand]

    def tell(self, rows, ctrl=None):
        ctrl, c = ctrl or {}, self.counts
        c["score_calls"] += 1 + len(self.control_modes)
        by_id = {(r.item_id if isinstance(r, ScoreRow) else r["item_id"]): r for r in rows}
        for item, real in self.pending:
            row = by_id.get(item.item_id)
            if row is None:
                c["score_missing"] += 1
                continue
            if not isinstance(row, ScoreRow):
                row = ScoreRow(**row)
            c["scored"] += 1
            d = descriptor(item)
            cm = ctrl.get(item.item_id, {})
            img_m = row.margin - cm["blank"] if "blank" in cm else None
            fit_m = img_m if self.fitness == "image" else row.margin
            if fit_m is None:
                c["no_blank_control"] += 1
                continue
            c["elite_updates"] += self.arch.offer(cell_key(d), item, fit_m, real)
            if row.margin <= 0:
                self.evasions[cell_key(d)] += 1
                if self.retire_k and self.evasions[cell_key(d)] >= self.retire_k and cell_key(d) not in self.retired:
                    self.retired[cell_key(d)] = len(self.gens)
            self.scored.append({"item_id": item.item_id, "study_id": item.study_id, "cell": cell_key(d),
                                "coarse": cell_key(descriptor(item, False)), "margin": row.margin,
                                "image_margin": img_m, "fit_margin": fit_m,
                                "text_only_margin": item.admission.get("text_only_margin"), "control_margins": cm,
                                "features": row.features, "family": item.family, "finding": item.finding,
                                "template": wording(item), "visibility": visibility_status(item),
                                "gen": len(self.gens), "item": asdict(item)})
        st = self.arch.stats()
        st.update(gen=len(self.gens), scored=c["scored"], attempts=c["attempts"],
                  mean_scored_margin=float(np.mean([r["margin"] for r in self.scored])) if self.scored else None,
                  mean_scored_fit=float(np.mean([r["fit_margin"] for r in self.scored])) if self.scored else None,
                  seconds=round(time.time() - self.t0, 1), retired_cells=len(self.retired),
                  faint_in_batch=self.n_faint, batch_scored=len(self.pending))
        self.gens.append(st)
        self.pending = []

    def result(self):
        return {"mode": self.mode, "seed": self.seed, "targeting": self.targeting, "budget": self.budget,
                "blue_ckpt": self.blue, "fitness": self.fitness, "retired": self.retired,
                "evasions": dict(self.evasions), "archive": self.arch, "scored": self.scored, "gens": self.gens,
                "counts": dict(self.counts)}


def score_generation(scorer, blue_ckpt, items, control_modes, score_batch=None):
    """One batched true-image call + one batched call per control mode -> (rows, {item_id: {mode: margin}})."""
    rows = score_batch(items) if score_batch else scorer.score(items, blue_ckpt, "true")
    ctrl = {}
    for cm in control_modes:
        for r in scorer.score(items, blue_ckpt, cm):
            rid = r.item_id if isinstance(r, ScoreRow) else r["item_id"]
            ctrl.setdefault(rid, {})[cm] = r.margin if isinstance(r, ScoreRow) else r["margin"]
    return rows, ctrl


def run(world, scorer, blue_ckpt, mode="map_elites", score_batch=None, **kw):
    """Synchronous driver of RedRun (see its docstring for the parameters)."""
    kw.pop("log_every", None)
    rr = RedRun(world, blue_ckpt, mode=mode, scorer=scorer, **kw)
    while True:
        items = rr.ask()
        if not items:
            break
        rows, ctrl = score_generation(scorer, blue_ckpt, items, rr.control_modes, score_batch)
        rr.tell(rows, ctrl)
    return rr.result()


def _tail_stats(sc, key, k):
    rows = [r for r in sc if r.get(key) is not None]
    if not rows:
        return {}
    m = np.array([r[key] for r in rows])
    order = np.argsort(m)
    low = [rows[i] for i in order[:k]]
    st = Counter(r["study_id"] for r in low)
    return {"min_margin": float(m.min()), f"bottom{k}_mean": float(m[order[:k]].mean()),
            "mean_scored_margin": float(m.mean()), "frac_negative": float((m < 0).mean()),
            f"bottom{k}_n_studies": len(st), f"bottom{k}_max_study_share": max(st.values()) / len(low),
            f"bottom{k}_families": dict(Counter(r["family"] for r in low))}


def summarize_run(res, k=20):
    """Metrics on the fitness margin (top level), plus raw margin ('raw_*') and image-attributable margin
    (true - blank, 'img_*') when blank controls were scored. Per-family coverage reported for scarce families."""
    sc = res["scored"]
    st = res["archive"].stats()
    out = {"mode": res["mode"], "seed": res["seed"], "targeting": res["targeting"], "fitness": res.get("fitness", "raw"),
           "n_scored": len(sc), "attempts": res["counts"].get("attempts"),
           "admission_rate": len(sc) / max(1, len(sc) + res["counts"].get("not_admitted", 0))}
    fk = "fit_margin" if sc and "fit_margin" in sc[0] else "margin"
    out.update(_tail_stats(sc, fk, k))
    for v in VIS_STATUSES:   # headline Red metrics on VISIBLE items only (spec); faint / unknown reported apart
        sub = [r for r in sc if r.get("visibility", "unknown") == v]
        out.update({f"{v}_{a}": b for a, b in _tail_stats(sub, fk, k).items()})
        out[f"{v}_n_scored"] = len(sub)
        ev = [e for e in res["archive"].elites.values() if visibility_status(e["item"]) == v]
        out[f"{v}_elite_cells"] = len(ev)
        out[f"{v}_elite_mean_margin"] = float(np.mean([e["margin"] for e in ev])) if ev else None
    out["retired_cells"] = len(res.get("retired", {}))
    out["faint_capped"] = res["counts"].get("faint_capped", 0)
    for pre, key in (("raw_", "margin"), ("img_", "image_margin")):
        out.update({pre + a: b for a, b in _tail_stats(sc, key, k).items()})
    fam_cells = Counter(cell_key(descriptor(e["item"], False)).split("|")[0] for e in res["archive"].elites.values())
    out.update({"elite_cells": st["cells"], "elite_coarse_cells": len({cell_key(descriptor(e["item"], False))
                for e in res["archive"].elites.values()}), "elite_mean_margin": st["mean_margin"],
                "elite_min_margin": st["min_margin"], "elite_template_entropy": st["template_entropy"],
                "scored_template_entropy": norm_entropy(Counter(r["template"] for r in sc)),
                "elite_max_study_share": st["max_study_share"],
                "coarse_cells_by_family": dict(Counter(c.split("|")[0] for c in {r["coarse"] for r in sc})),
                "elite_cells_by_family": dict(fam_cells),
                "scored_by_family": dict(Counter(r["family"] for r in sc))})
    return out


def save_run(res, out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    with (out_dir / "elites.jsonl").open("w") as f:
        for cell, e in sorted(res["archive"].elites.items(), key=lambda kv: kv[1]["margin"]):
            f.write(json.dumps({"cell": cell, "margin": e["margin"], "genome": e["genome"], "item": asdict(e["item"])},
                               sort_keys=True) + "\n")
    with (out_dir / "scored.jsonl").open("w") as f:
        for r in res["scored"]:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    (out_dir / "generations.json").write_text(json.dumps(res["gens"], indent=1))
    (out_dir / "summary.json").write_text(json.dumps({**summarize_run(res), "counts": res["counts"]}, indent=1))


# ---------------------------------------------------------------- statistics


def bootstrap_ci(x, stat=np.mean, n=4000, seed=0, alpha=0.05):
    x = np.asarray(x, dtype=float)
    if len(x) == 0:
        return (float("nan"),) * 3
    r = np.random.default_rng(seed)
    bs = np.array([stat(x[r.integers(0, len(x), len(x))]) for _ in range(n)])
    return float(stat(x)), float(np.quantile(bs, alpha / 2)), float(np.quantile(bs, 1 - alpha / 2))


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"),) * 3
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return p, max(0.0, c - h), min(1.0, c + h)


def matched_cell_diff(res_a, res_b):
    """Paired elite-margin differences (a - b) over coarse cells both runs filled."""
    def best(res):
        out = {}
        for r in res["scored"]:
            v = r.get("fit_margin", r["margin"])
            if r["coarse"] not in out or v < out[r["coarse"]]:
                out[r["coarse"]] = v
        return out
    a, b = best(res_a), best(res_b)
    common = sorted(set(a) & set(b))
    return [a[c] - b[c] for c in common]


# ---------------------------------------------------------------- R2: best-of-N LLM rewrites

REWRITE_PROMPT = """You are editing one sentence of a chest X-ray report so it reads like a radiologist wrote it.

Report (for context):
{report}

Sentence to rewrite:
"{sentence}"

Rewrite ONLY that sentence in natural radiology-report style. Keep exactly the same clinical claim: the same finding,
the same side (left/right/bilateral) if one is given, the same size or degree word class, the same lobe or location,
and the same presence or absence. Do not add new findings, hedges, comparisons or recommendations.
Reply with the rewritten sentence only."""


def rewrite_jobs(items, n=6, temperature=0.9):
    """Modal jobs for best-of-N rewrites of each item's primary edited sentence."""
    from .schema import report_text
    jobs = []
    for it in items:
        prompt = REWRITE_PROMPT.format(report=report_text(it.report_edited), sentence=it.sentence_edited)
        for k in range(n):
            jobs.append({"key": f"{it.item_id}#{k}", "item_id": it.item_id, "prompt": prompt, "seed": k,
                         "temperature": temperature, "max_tokens": 96})
    return jobs


SIDE_WORDS = {"left": "left", "right": "right", "bilateral": "bilateral", "bilaterally": "bilateral",
              "bibasilar": "bilateral", "both": "bilateral"}


def claim_signature(text, finding):
    """Lexical claim signature of a sentence for one finding: (polarity, sides, size classes, lobe)."""
    pol = {p for c, p, _ in concept_mentions(text) if c == finding}
    sides = {SIDE_WORDS.get(s, s) for s in attrs(text, "side")}
    sizes = {size_class(s) for s in list(attrs(text, "size")) + list(attrs(text, "severity"))} - {"?", "-"}
    lobe = G._lobe(body(text))
    return (tuple(sorted(pol)), tuple(sorted(sides)), tuple(sorted(sizes)), lobe)


def clean_rewrite(text):
    t = text.strip().split("\n")[0].strip().strip('"').strip("'").strip()
    t = re.sub(r"^(?:rewritten sentence|sentence|rewrite)\s*:\s*", "", t, flags=re.I).strip().strip('"')
    if t and t[-1] not in ".!?":
        t += "."
    return t


def apply_rewrite(item, text, k=0):
    """New llm_rewrite Item with the primary edited sentence replaced, or (None, reason). The claim signature must
    be unchanged and T1's lint + family validator must still pass."""
    from radarena.red_v2 import validate_family
    t = clean_rewrite(text)
    if not t or len(t.split()) < 2 or len(t) > 240:
        return None, "empty_or_long"
    if t.lower().rstrip(".") == item.sentence_edited.lower().rstrip("."):
        return None, "unchanged"
    if claim_signature(t, item.finding) != claim_signature(item.sentence_edited, item.finding):
        return None, "claim_changed"
    prim = item.provenance.get("primary_sentence")
    edited = []
    for s in item.report_edited:
        if s["id"] == prim:
            head, _ = G.split_header(s["text"])
            edited.append({"id": s["id"], "text": G.with_header(head, t)})
        else:
            edited.append(dict(s))
    lint = consistency_lint(item.report_source, edited)
    val = validate_family(item.admission.get("lint", {}).get("family_validator", "laterality"), item.report_source,
                          edited)
    d = asdict(item)
    d.update(item_id=f"{item.item_id}-rw{k}", report_edited=edited, sentence_edited=t, generator="llm_rewrite",
             admission={"lint": {"ok": lint["ok"], "issues": lint["issues"],
                                 "family_validator": item.admission.get("lint", {}).get("family_validator"),
                                 "family_ok": val["ok"], "family_reasons": val["reasons"]}},
             provenance={**item.provenance, "rewrite_of": item.item_id, "rewrite_k": k})
    return Item(**d), "ok"


class ArtifactDetector:
    """Text-only detectability: hashed word 1-2-gram logistic regression trained to tell real IU sentences from
    grammar-edited sentences (trained on studies disjoint from the evaluated items)."""

    def __init__(self, real, edited, dim=2 ** 14, l2=3.0):
        self.dim = dim
        X = np.vstack([self.vec(s) for s in real + edited])
        y = np.array([0.0] * len(real) + [1.0] * len(edited))
        w = np.where(y == 1, len(real) / max(1, len(edited)), 1.0)
        self.mu, self.sd = X.mean(0), X.std(0) + 1e-6
        Xs = (X - self.mu) / self.sd
        keep = np.argsort(-np.abs(Xs[y == 1].mean(0) - Xs[y == 0].mean(0)))[:400]
        self.keep = keep
        self.w = fit_logreg(Xs[:, keep], y, l2=l2, w=w)

    def vec(self, s):
        t = _tokens(s)
        v = np.zeros(self.dim)
        for g in t + [a + " " + b for a, b in zip(t, t[1:])]:
            v[int(hashlib.md5(g.encode()).hexdigest()[:8], 16) % self.dim] += 1
        return v

    def p_edited(self, sentences):
        X = (np.vstack([self.vec(s) for s in sentences]) - self.mu) / self.sd
        return predict_logreg(self.w, X[:, self.keep])


# ---------------------------------------------------------------- R3: label-noise audit (RAD-DINO)


class RadDinoAuditor:
    """Cross-fitted (5-fold, by study) RAD-DINO linear heads on TRAIN studies: cardiomegaly (rd_cc cls+mean) and
    effusion per hemithorax (rd_hemi cls+mean, left mirrored, both sides pooled). Out-of-fold probabilities only,
    so no audited study was in its own head's training fold. Independent of the proxy Blue (XRV features)."""

    def __init__(self, world, feats=None, folds=5, pca=128, seed=0):
        self.world = world
        feats = feats if feats is not None else load_film_features(world.studies)
        sids = sorted((s for s in world.studies if s in feats), key=int)
        self.sids = sids
        rng = np.random.default_rng(seed)
        fold = {s: int(f) for s, f in zip(sids, rng.integers(0, folds, len(sids)))}
        self.p = {"cardiomegaly": {}, "eff_L": {}, "eff_R": {}}
        self.quality = {}
        # cardiomegaly: positives exclude borderline/mild tags (as P12)
        X, y, ids = [], [], []
        for s in sids:
            tags = world.mesh.get(s, [])
            cm = [t for t in tags if t.startswith("Cardiomegaly")]
            if any(t in ("Cardiomegaly/borderline", "Cardiomegaly/mild") for t in cm):
                lab = None
            else:
                lab = 1.0 if cm else 0.0
            X.append(feats[s]["rd_cc"])
            y.append(lab)
            ids.append(s)
        self._crossfit("cardiomegaly", np.array(X), y, ids, [fold[s] for s in ids], folds, pca)
        # effusion per hemithorax
        X, y, ids, side = [], [], [], []
        for s in sids:
            tags = world.mesh.get(s, [])
            eff = [t for t in tags if t.startswith("Pleural Effusion")]
            sides = set()
            unknown = False
            for t in eff:
                parts = t.split("/")
                if "bilateral" in parts:
                    sides |= {"left", "right"}
                elif "left" in parts:
                    sides.add("left")
                elif "right" in parts:
                    sides.add("right")
                else:
                    unknown = True
            for sd, key in (("left", "rd_L"), ("right", "rd_R")):
                X.append(feats[s][key])
                y.append(None if unknown else (1.0 if sd in sides else 0.0))
                ids.append((s, sd))
                side.append(sd)
        self._crossfit("eff", np.array(X), y, ids, [fold[i[0]] for i in ids], folds, pca)
        # thresholds (balanced accuracy and 95% specificity on OOF scores)
        self.thr = {}
        for name in ("cardiomegaly", "eff"):
            ys, ps = self._oof[name]
            self.thr[name] = {"bal": _bal_thr(ys, ps), "spec95": float(np.quantile(ps[ys == 0], 0.95))}
            self.quality[name] = {"oof_auc": auc(ys, ps), "n_pos": int(ys.sum()), "n": int(len(ys))}
        ea = [(1.0 if self.world.mesh.get(s) and any(t.startswith("Pleural Effusion") for t in self.world.mesh[s])
               else 0.0, max(self.p["eff_L"][s], self.p["eff_R"][s])) for s in sids if s in self.p["eff_L"]]
        ya, pa = np.array([a for a, _ in ea]), np.array([b for _, b in ea])
        self.thr["eff_any"] = {"bal": _bal_thr(ya, pa), "spec95": float(np.quantile(pa[ya == 0], 0.95))}
        self.quality["eff_any"] = {"oof_auc": auc(ya, pa), "n_pos": int(ya.sum()), "n": int(len(ya))}

    def _crossfit(self, name, X, y, ids, fold, folds, pca):
        y = np.array([np.nan if v is None else v for v in y])
        fold = np.array(fold)
        oof = np.full(len(y), np.nan)
        for k in range(folds):
            tr = (fold != k) & ~np.isnan(y)
            mu, sd = X[tr].mean(0), X[tr].std(0) + 1e-6
            Z = (X - mu) / sd
            U, S, Vt = np.linalg.svd(Z[tr], full_matrices=False)
            P = Vt[:pca].T
            Ztr = Z[tr] @ P
            sc = Ztr.std(0) + 1e-6
            yt = y[tr]
            w = np.where(yt == 1, (yt == 0).sum() / max(1, (yt == 1).sum()), 1.0)
            wt = fit_logreg(Ztr / sc, yt, l2=30.0, w=w)
            te = fold == k
            oof[te] = predict_logreg(wt, (Z[te] @ P) / sc)
        ok = ~np.isnan(y)
        self._oof = getattr(self, "_oof", {})
        self._oof[name] = (y[ok], oof[ok])
        for i, key in enumerate(ids):
            if name == "cardiomegaly":
                self.p["cardiomegaly"][key] = float(oof[i])
            else:
                s, sd = key
                self.p["eff_L" if sd == "left" else "eff_R"][s] = float(oof[i])

    def audit(self, item, level="bal"):
        """{'auditable', 'edited_looks_right', 'source_looks_wrong', 'flag'} for one item. flag = the edited sentence
        looks right AND the original looks wrong per the RAD-DINO heads (a likely label error / ambiguous film)."""
        s, f, fam = item.study_id, item.finding, item.family
        out = {"auditable": False}
        if s not in self.p["eff_L"]:
            return out
        if f == "effusion" and fam in ("side_swap", "removal", "insertion"):
            pl, pr = self.p["eff_L"][s], self.p["eff_R"][s]
            th, tha = self.thr["eff"][level], self.thr["eff_any"][level]
            pside = {"left": pl, "right": pr}
            if fam == "side_swap" and item.side in pside and item.source_side in pside:
                right_e = pside[item.side] >= th
                wrong_s = pside[item.source_side] < th
            elif fam == "removal":
                right_e = max(pl, pr) < tha
                wrong_s = right_e
            elif fam == "insertion":
                pe = min(pl, pr) if item.side == "bilateral" else pside.get(item.side, max(pl, pr))
                right_e = pe >= th
                wrong_s = max(pl, pr) >= tha
            else:
                return out
            return {"auditable": True, "edited_looks_right": bool(right_e), "source_looks_wrong": bool(wrong_s),
                    "flag": bool(right_e and wrong_s), "p_left": pl, "p_right": pr}
        if f == "cardiomegaly" and fam in ("removal", "insertion") and s in self.p["cardiomegaly"]:
            p = self.p["cardiomegaly"][s]
            th = self.thr["cardiomegaly"][level]
            present = p >= th
            right_e = (not present) if fam == "removal" else present
            return {"auditable": True, "edited_looks_right": bool(right_e), "source_looks_wrong": bool(right_e),
                    "flag": bool(right_e), "p_cardiomegaly": p}
        return out


def _bal_thr(y, p):
    best, bt = -1, 0.5
    for t in np.unique(np.quantile(p, np.linspace(0.01, 0.99, 197))):
        tpr = ((p >= t) & (y == 1)).sum() / max(1, (y == 1).sum())
        tnr = ((p < t) & (y == 0)).sum() / max(1, (y == 0).sum())
        if (tpr + tnr) / 2 > best:
            best, bt = (tpr + tnr) / 2, float(t)
    return bt


# ---------------------------------------------------------------- loop (T4) adapter


def red_search_component(cfg, ckpt, round_idx, budget_usd, archives):
    """Components.red_search for T4's loop: MAP-Elites against `ckpt` with T2's scorer; returns the admitted elites.
    cfg['red'] may set budget_items, batch, n_init, targeting, scorer ('t2' | 'proxy')."""
    rc = (cfg or {}).get("red") or {}
    world = World(index_path=CACHE / "eligibility.json")
    scorer = get_scorer(rc.get("scorer", "t2"), world)
    blue = ckpt["blue_ckpt"] if isinstance(ckpt, dict) else ckpt.blue_ckpt
    res = run(world, scorer, blue, mode="map_elites", budget=int(rc.get("budget_items", 400)),
              batch=int(rc.get("batch", 200)), n_init=int(rc.get("n_init", 200)), seed=round_idx,
              targeting=bool(rc.get("targeting", False)), admit=get_admission(world),
              control_modes=tuple(rc.get("control_modes", ("blank",))), fitness=rc.get("fitness", "image"),
              visibility_fn=get_visibility(world), retire_k=int(rc.get("retire_k", 3)),
              faint_cap=float(rc.get("faint_cap", 0.10)))
    rid = f"red-me-r{round_idx}-{blue}"
    save_run(res, RED_DIR / "loop" / rid)
    world.save_sha()
    items = [asdict(e["item"]) for e in res["archive"].elites.values()]
    return {"red_id": rid, "items": items, "summary": summarize_run(res)}, float(getattr(scorer, "cost", 0.0))


# ---------------------------------------------------------------- warm Modal runner for T2's scorer


class WarmT2Runner:
    """Holds T2's Modal app open across MAP-Elites generations so the 27B model loads once (T2's default runner
    starts a fresh `modal run` per score() call). Use as a context manager and pass `.runner` to scorer.score(...,
    runner=...). Raw rows go to T2's raw cache in T2's format. Spend = container wall seconds x T2's rate (+60 s
    scale-down), tracked in .usd()."""

    def __init__(self, model="qwen38-27b", chunk=48):
        import importlib.util
        spec = importlib.util.spec_from_file_location("arena_v3_modal_scorer", ROOT / "scripts/arena_v3_modal_scorer.py")
        self.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.mod)
        self.model, self.chunk = model, chunk
        self.first_start = None
        self.t_end = None
        self.n_rows = 0

    def __enter__(self):
        self._ctx = self.mod.app.run()
        self._ctx.__enter__()
        self.worker = {"qwen38-27b": self.mod.QwenWorker, "medgemma-27b": self.mod.GemmaWorker}[self.model]()
        return self

    def __exit__(self, *exc):
        self.t_end = time.time()
        return self._ctx.__exit__(*exc)

    def usd(self):
        if self.first_start is None:
            return 0.0
        end = self.t_end or time.time()
        return (end - self.first_start + 60) * self.mod.USD_PER_CONTAINER_SECOND

    def runner(self, jobs, model, prompt_id="v3s1"):
        from . import scorer as T2
        assert model == self.model, (model, self.model)
        out = T2.raw_path(model, prompt_id)
        out.parent.mkdir(parents=True, exist_ok=True)
        usd0, t0 = self.usd(), time.time()
        n = 0
        for i in range(0, len(jobs), self.chunk):
            part = jobs[i:i + self.chunk]
            blobs = {p: (ROOT / p).read_bytes() for p in sorted({p for j in part for p in j["images"]})}
            try:
                res = self.worker.run_chunk.remote(part, blobs)
                rows = res["rows"]
                self.first_start = self.first_start or res["container_start"] - res["load_seconds"]
            except Exception as exc:  # noqa: BLE001
                rows = [{"key": j["key"], "error": f"{type(exc).__name__}: {str(exc)[:300]}"} for j in part]
            with open(out, "a") as f:
                for r in rows:
                    r["model"] = model
                    f.write(json.dumps(r) + "\n")
            n += len(rows)
        self.n_rows += n
        with open(out, "a") as f:
            f.write(json.dumps({"key": "__run__", "model": model, "n_rows": n, "runner": "t3-warm",
                                "local_wall_s": round(time.time() - t0, 1),
                                "usd_est": round(max(0.0, self.usd() - usd0), 4), "t_end": time.time()}) + "\n")


# ---------------------------------------------------------------- experiments + CLI

ARMS = {"map_elites": ("map_elites", False), "random": ("random", False),
        "map_elites_targeted": ("map_elites", True), "random_targeted": ("random", True)}
METRICS = ("min_margin", "bottom20_mean", "mean_scored_margin", "frac_negative", "elite_cells", "elite_coarse_cells",
           "elite_mean_margin", "elite_template_entropy", "scored_template_entropy", "bottom20_n_studies",
           "bottom20_max_study_share", "elite_max_study_share", "admission_rate",
           "raw_min_margin", "raw_bottom20_mean", "raw_mean_scored_margin", "img_min_margin", "img_bottom20_mean",
           "img_mean_scored_margin", "visible_min_margin", "visible_bottom20_mean", "visible_mean_scored_margin",
           "visible_n_scored", "visible_elite_cells", "faint_n_scored", "faint_bottom20_mean", "unknown_n_scored",
           "unknown_bottom20_mean", "retired_cells")


def aggregate(summaries, baseline="random"):
    """summaries: {arm: [summary per seed]} -> per-arm mean [95% bootstrap CI over seeds] and paired
    (same seed) differences vs the baseline arm."""
    out = {"arms": {}, "paired_vs_" + baseline: {}}
    for arm, rows in summaries.items():
        out["arms"][arm] = {m: bootstrap_ci([r[m] for r in rows if r.get(m) is not None]) for m in METRICS}
        out["arms"][arm]["n_seeds"] = len(rows)
    base = {r["seed"]: r for r in summaries.get(baseline, [])}
    for arm, rows in summaries.items():
        if arm == baseline:
            continue
        d = {}
        for m in METRICS:
            diffs = [r[m] - base[r["seed"]][m] for r in rows if r["seed"] in base and r.get(m) is not None
                     and base[r["seed"]].get(m) is not None]
            d[m] = bootstrap_ci(diffs)
            d[m + "_wins"] = f"{sum(x < 0 for x in diffs)}/{len(diffs)} lower"
        out["paired_vs_" + baseline][arm] = d
    return out


def compare(world, scorer, admit, blue, seeds, budget, arms, out_dir, batch=50, n_init=None, label="", fitness="raw",
            control_modes=("blank",), visibility_fn=None, retire_k=3, faint_cap=0.10):
    out_dir = Path(out_dir)
    summaries, results = defaultdict(list), defaultdict(list)
    for seed in seeds:
        for arm in arms:
            mode, tgt = ARMS[arm]
            t0 = time.time()
            res = run(world, scorer, blue, mode=mode, budget=budget, batch=batch,
                      n_init=n_init if n_init is not None else budget // 5, seed=seed, targeting=tgt, admit=admit,
                      fitness=fitness, control_modes=control_modes, visibility_fn=visibility_fn, retire_k=retire_k,
                      faint_cap=faint_cap)
            save_run(res, out_dir / arm / f"seed{seed}")
            s = summarize_run(res)
            summaries[arm].append(s)
            results[arm].append(res)
            print(f"[{label}] seed {seed} {arm}: min {s['min_margin']:.3f} bottom20 {s['bottom20_mean']:.3f} "
                  f"mean {s['mean_scored_margin']:.3f} cells {s['elite_cells']} ({time.time() - t0:.0f}s)", flush=True)
    agg = aggregate(summaries)
    # matched coarse cells, pooled over seeds (paired by seed)
    mc = {}
    for arm in arms:
        if arm == "random" or "random" not in results:
            continue
        diffs = [x for ra, rb in zip(results[arm], results["random"]) for x in matched_cell_diff(ra, rb)]
        mc[arm] = {"n_cell_pairs": len(diffs), "mean_diff": bootstrap_ci(diffs),
                   "frac_lower": float(np.mean([x < 0 for x in diffs])) if diffs else None}
    agg["matched_coarse_cells_vs_random"] = mc
    agg["meta"] = {"label": label, "blue_ckpt": blue, "scorer_model": getattr(scorer, "model", PROXY_MODEL)
                   if not isinstance(scorer, ProxyScorer) else PROXY_MODEL, "budget_scored_per_run": budget,
                   "seeds": list(seeds), "arms": list(arms), "fitness": fitness, "control_modes": list(control_modes)}
    (out_dir / "aggregate.json").write_text(json.dumps(agg, indent=1))
    (out_dir / "per_seed.json").write_text(json.dumps(summaries, indent=1))
    world.save_sha()
    return agg, results


def audit_items(auditor, items, level="bal"):
    rows = [auditor.audit(it, level) for it in items]
    au = [r for r in rows if r.get("auditable")]
    k = sum(r["flag"] for r in au)
    return {"n_items": len(items), "n_auditable": len(au), "n_flagged": k, "rate": wilson(k, len(au)),
            "edited_looks_right": sum(r["edited_looks_right"] for r in au)}


def _items_from_scored(rows):
    return [Item(**r["item"]) for r in rows]


def load_jsonl(path):
    return [json.loads(x) for x in Path(path).read_text().splitlines() if x.strip()]


def pick_for_rewrite(elite_rows, n_items=40):
    """Lowest-margin elites, at most one per (study, coarse cell) and per study."""
    out, seen_s = [], set()
    for r in sorted(elite_rows, key=lambda r: r["margin"]):
        it = Item(**r["item"])
        if it.study_id in seen_s:
            continue
        seen_s.add(it.study_id)
        out.append((it, r["margin"]))
        if len(out) >= n_items:
            break
    return out


def build_detector(world, exclude, n=1500, seed=0):
    """ArtifactDetector trained on real IU sentence bodies vs grammar-edited sentences from studies not in exclude."""
    rng = random.Random(f"det:{seed}")
    sids = [s for s in sorted(world.studies, key=int) if s not in exclude]
    real = [body(x["text"]) for s in sids for x in world.studies[s]["sentences"] if "XXXX" not in x["text"]]
    rng.shuffle(real)
    sub = World(studies={s: world.studies[s] for s in sids}, mesh=world.mesh, sha_cache_path=None, index_path=None)
    edited, tries = [], 0
    while len(edited) < n and tries < n * 6:
        tries += 1
        it, _ = render(sub, random_genome(sub, rng))
        if it is not None:
            edited.append(it.sentence_edited)
    return ArtifactDetector(real[:n], edited)


def rewrite_eval(world, admit, scorer, blue, picked, raw_rows, detector, scorers_extra=None):
    """Best-of-N: per grammar elite, all claim-preserving admitted rewrites are scored; keep the lowest margin."""
    by_item = defaultdict(list)
    for r in raw_rows:
        if r.get("key", "").startswith("__") or r.get("error"):
            continue
        iid, _, k = r["key"].rpartition("#")
        by_item[iid].append((int(k), r["text"]))
    rows, reasons = [], Counter()
    for it, m_g in picked:
        g_row = scorer.score([it], blue, "true")[0]
        g_blank = scorer.score([it], blue, "blank")[0]
        cands = []
        for k, text in sorted(by_item.get(it.item_id, [])):
            rw, why = apply_rewrite(it, text, k)
            reasons[why] += 1
            if rw is None:
                continue
            a = admit(rw, scorer, blue)
            rw.admission = a
            if not a.get("admitted"):
                reasons["not_admitted:" + ",".join(a.get("reject_reasons", []) or ["?"])] += 1
                continue
            r_true = scorer.score([rw], blue, "true")[0]
            r_blank = scorer.score([rw], blue, "blank")[0]
            cands.append({"k": k, "item": asdict(rw), "margin": r_true.margin, "blank_margin": r_blank.margin,
                          "text_only_margin": a.get("text_only_margin"), "sentence": rw.sentence_edited})
        det = detector.p_edited([it.sentence_edited] + [c["sentence"] for c in cands])
        for c, p in zip(cands, det[1:]):
            c["p_artifact"] = float(p)
        best = min(cands, key=lambda c: c["margin"]) if cands else None
        rows.append({"item_id": it.item_id, "family": it.family, "finding": it.finding,
                     "grammar_sentence": it.sentence_edited, "source_sentence": it.sentence_source,
                     "grammar_margin": g_row.margin, "grammar_blank_margin": g_blank.margin,
                     "grammar_text_only_margin": it.admission.get("text_only_margin"),
                     "grammar_p_artifact": float(det[0]), "n_rewrites": len(by_item.get(it.item_id, [])),
                     "n_admitted": len(cands), "best": best, "candidates": cands})
    have = [r for r in rows if r["best"]]

    def paired(key_g, key_r, use_best=True):
        if use_best:
            d = [r["best"][key_r] - r[key_g] for r in have if r["best"].get(key_r) is not None
                 and r.get(key_g) is not None]
        else:  # mean over all admitted rewrites of the item (no best-of-N selection)
            d = [float(np.mean([c[key_r] for c in r["candidates"]])) - r[key_g] for r in have
                 if r.get(key_g) is not None]
        return {"mean_diff_rewrite_minus_grammar": bootstrap_ci(d), "n": len(d)}
    summ = {"n_items": len(rows), "n_with_admitted_rewrite": len(have), "rewrite_reasons": dict(reasons),
            "margin_best_of_n": paired("grammar_margin", "margin"),
            "margin_mean_rewrite": paired("grammar_margin", "margin", False),
            "blank_margin_best": paired("grammar_blank_margin", "blank_margin"),
            "blank_margin_mean_rewrite": paired("grammar_blank_margin", "blank_margin", False),
            "t1_trigram_text_margin_best": paired("grammar_text_only_margin", "text_only_margin"),
            "t1_trigram_text_margin_mean_rewrite": paired("grammar_text_only_margin", "text_only_margin", False),
            "p_artifact_best": paired("grammar_p_artifact", "p_artifact"),
            "p_artifact_mean_rewrite": paired("grammar_p_artifact", "p_artifact", False),
            "grammar_margin_mean": bootstrap_ci([r["grammar_margin"] for r in have]),
            "best_rewrite_margin_mean": bootstrap_ci([r["best"]["margin"] for r in have]),
            "grammar_p_artifact_mean": bootstrap_ci([r["grammar_p_artifact"] for r in have]),
            "best_rewrite_p_artifact_mean": bootstrap_ci([r["best"]["p_artifact"] for r in have])}
    return rows, summ


def audit_compare(world, out_dir, arms=("map_elites", "random", "map_elites_targeted", "random_targeted"), k=30,
                  auditor=None):
    """Label-noise audit over a compare() output: per arm, the k lowest-margin AUDITABLE admitted items per seed vs
    all auditable admitted items of the random arm (base rate). Both RAD-DINO threshold levels."""
    auditor = auditor or RadDinoAuditor(world)
    out_dir = Path(out_dir)
    rep = {"auditor_quality": auditor.quality, "thresholds": auditor.thr, "k_per_seed": k, "arms": {}}
    for arm in arms:
        seeds = sorted((out_dir / arm).glob("seed*"))
        if not seeds:
            continue
        low, allr, guard = [], [], []
        for sd in seeds:
            rows = load_jsonl(sd / "scored.jsonl")
            its = [(r.get("fit_margin", r["margin"]), Item(**r["item"])) for r in rows]
            aud = [(m, it) for m, it in its if auditor.audit(it).get("auditable")]
            aud.sort(key=lambda x: x[0])
            low += [it for _, it in aud[:k]]
            allr += [it for _, it in aud]
            guard += [bool(it.admission.get("image_guard_would_reject")) for _, it in aud[:k]]
        rep["arms"][arm] = {lvl: {"low_margin": audit_items(auditor, low, lvl), "all_admitted": audit_items(
            auditor, allr, lvl)} for lvl in ("bal", "spec95")}
        rep["arms"][arm]["low_margin_t1_guard_would_reject"] = wilson(sum(guard), len(guard))
        rep["arms"][arm]["low_margin_mix"] = dict(Counter(f"{it.family}|{it.finding}" for it in low))
    (out_dir / "label_noise_audit.json").write_text(json.dumps(rep, indent=1))
    return rep


def audit_run(auditor, res, k=30):
    """Per-run label-noise audit: the k lowest-fitness AUDITABLE admitted items vs all auditable admitted items."""
    rows = sorted(((r.get("fit_margin", r["margin"]), Item(**r["item"]), r.get("visibility")) for r in res["scored"]),
                  key=lambda x: x[0])
    out = {}
    for lvl in ("bal", "spec95"):
        au = [(m, it, v, auditor.audit(it, lvl)) for m, it, v in rows]
        au = [x for x in au if x[3].get("auditable")]
        out[lvl] = {"low": [bool(x[3]["flag"]) for x in au[:k]], "all": [bool(x[3]["flag"]) for x in au],
                    "low_guard": [bool(x[1].admission.get("image_guard_would_reject")) for x in au[:k]],
                    "low_vis": [x[2] for x in au[:k]],
                    "low_mix": dict(Counter(f"{x[1].family}|{x[1].finding}" for x in au[:k]))}
    return out


def seed_job(cfg):
    """All arms for one seed (one Modal CPU container): proxy Blue, chosen admission/fitness, visibility stub,
    retirement, faint cap; saves runs + per-run label-noise audit under cfg['out']."""
    world = World(index_path=CACHE / "eligibility.json")
    scorer = get_scorer("proxy", world)
    admit = T1Admission(world, image_guard=cfg.get("admission", "t1") != "t1_noguard")
    auditor = RadDinoAuditor(world)
    vis = get_visibility(world, auditor)
    out = Path(cfg["out"])
    for arm in cfg["arms"]:
        mode, tgt = ARMS[arm]
        res = run(world, scorer, PROXY_CKPT, mode=mode, budget=cfg["budget"], batch=cfg["batch"],
                  n_init=cfg["n_init"], seed=cfg["seed"], targeting=tgt, admit=admit, fitness=cfg["fitness"],
                  control_modes=("blank",), visibility_fn=vis, retire_k=cfg.get("retire_k", 3),
                  faint_cap=cfg.get("faint_cap", 0.10))
        d = out / arm / f"seed{cfg['seed']}"
        save_run(res, d)
        (d / "audit.json").write_text(json.dumps(audit_run(auditor, res)))
    (out / "auditor_quality.json").write_text(json.dumps({"quality": auditor.quality, "thresholds": auditor.thr}))


def aggregate_dir(out_dir, arms=("map_elites", "random", "map_elites_targeted", "random_targeted")):
    """Light local aggregation of seed_job outputs: per-arm CIs over seeds, paired vs random, matched coarse cells,
    label-noise rates (Wilson) pooled over seeds."""
    out_dir = Path(out_dir)
    summaries, results, audits = defaultdict(list), defaultdict(list), defaultdict(list)
    for arm in arms:
        for d in sorted((out_dir / arm).glob("seed*"), key=lambda p: int(p.name[4:])):
            summaries[arm].append(json.loads((d / "summary.json").read_text()))
            results[arm].append({"scored": load_jsonl(d / "scored.jsonl")})
            if (d / "audit.json").exists():
                audits[arm].append(json.loads((d / "audit.json").read_text()))
    agg = aggregate(summaries)
    agg["matched_coarse_cells_vs_random"] = {}
    for arm in summaries:
        if arm != "random" and results.get("random"):
            diffs = [x for ra, rb in zip(results[arm], results["random"]) for x in matched_cell_diff(ra, rb)]
            agg["matched_coarse_cells_vs_random"][arm] = {"n_cell_pairs": len(diffs), "mean_diff": bootstrap_ci(diffs),
                                                         "frac_lower": float(np.mean([x < 0 for x in diffs]))}
    ln = {}
    for arm, al in audits.items():
        ln[arm] = {}
        for lvl in ("bal", "spec95"):
            low = [f for a in al for f in a[lvl]["low"]]
            alls = [f for a in al for f in a[lvl]["all"]]
            g = [f for a in al for f in a[lvl]["low_guard"]]
            lv = [v for a in al for v in a[lvl]["low_vis"]]
            ln[arm][lvl] = {"low_margin_rate": wilson(sum(low), len(low)), "n_low": len(low),
                            "all_admitted_rate": wilson(sum(alls), len(alls)), "n_all": len(alls),
                            "low_t1_guard_would_reject": wilson(sum(g), len(g)),
                            "low_visibility": dict(Counter(lv))}
    agg["label_noise"] = ln
    vm_path = out_dir / "visibility_map.json"
    if vm_path.exists():   # headline: validated readers' admission-independent status, suspects excluded
        vm = json.loads(vm_path.read_text())
        hv = defaultdict(list)
        for arm, rs in results.items():
            for r_, summ in zip(rs, summaries[arm]):
                rows = r_["scored"]
                st = {}
                for r in rows:
                    v = vm.get(r["item_id"]) or {}
                    st[r["item_id"]] = visibility_status(type("I", (), {"visibility": v, "provenance": {}})())
                vis = [r for r in rows if st[r["item_id"]] == "visible"]
                d = {"seed": summ["seed"], **{f"hv_{a}": b for a, b in _tail_stats(vis, "fit_margin", 20).items()},
                     "hv_n_scored": len(vis), "hv_coarse_cells": len({r["coarse"] for r in vis}),
                     "hv_coarse_cells_by_family": dict(Counter(c.split("|")[0] for c in {r["coarse"] for r in vis}))}
                for k in VIS_STATUSES:
                    d[f"n_{k}"] = sum(1 for x in st.values() if x == k)
                hv[arm].append(d)
        hm = ("hv_min_margin", "hv_bottom20_mean", "hv_mean_scored_margin", "hv_n_scored", "hv_coarse_cells")
        head = {"arms": {a: {m: bootstrap_ci([r[m] for r in rows if r.get(m) is not None]) for m in hm}
                         | {"status_counts_mean": {k: float(np.mean([r[f"n_{k}"] for r in rows])) for k in VIS_STATUSES},
                            "coarse_cells_by_family_seed0": rows[0]["hv_coarse_cells_by_family"]}
                         for a, rows in hv.items()}, "paired_vs_random": {}}
        base = {r["seed"]: r for r in hv.get("random", [])}
        for a, rows in hv.items():
            if a == "random":
                continue
            head["paired_vs_random"][a] = {}
            for m in hm:
                dd = [r[m] - base[r["seed"]][m] for r in rows if r["seed"] in base and r.get(m) is not None
                      and base[r["seed"]].get(m) is not None]
                head["paired_vs_random"][a][m] = bootstrap_ci(dd)
                head["paired_vs_random"][a][m + "_wins"] = f"{sum(x < 0 for x in dd)}/{len(dd)} lower"
        agg["headline_visible"] = head
    q = out_dir / "auditor_quality.json"
    if q.exists():
        agg["auditor"] = json.loads(q.read_text())
    (out_dir / "aggregate.json").write_text(json.dumps(agg, indent=1))
    (out_dir / "per_seed.json").write_text(json.dumps(summaries, indent=1))
    return agg


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(prog="red_search")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("compare")
    c.add_argument("--scorer", default="proxy")
    c.add_argument("--blue", default=PROXY_CKPT)
    c.add_argument("--admission", default="t1", choices=["t1", "t1_noguard", "fallback"])
    c.add_argument("--seeds", default="0-4")
    c.add_argument("--budget", type=int, default=1000)
    c.add_argument("--batch", type=int, default=50)
    c.add_argument("--arms", default="map_elites,random,map_elites_targeted,random_targeted")
    c.add_argument("--out", required=True)
    c.add_argument("--fitness", default="raw", choices=["raw", "image"])
    c.add_argument("--n-init", type=int, default=None)
    c.add_argument("--retire-k", type=int, default=3)
    c.add_argument("--faint-cap", type=float, default=0.10)
    rj = sub.add_parser("rewrite-jobs")
    rj.add_argument("--run", required=True)
    rj.add_argument("--n-items", type=int, default=40)
    rj.add_argument("--n", type=int, default=6)
    rj.add_argument("--out", required=True)
    rs = sub.add_parser("rewrite-eval")
    rs.add_argument("--run", required=True)
    rs.add_argument("--raw", required=True)
    rs.add_argument("--n-items", type=int, default=40)
    rs.add_argument("--out", required=True)
    au = sub.add_parser("audit")
    au.add_argument("--dir", required=True)
    au.add_argument("--k", type=int, default=30)
    t2 = sub.add_parser("t2-compare", help="real Blue via T2 scorer.session (Modal); MAP-Elites vs random")
    t2.add_argument("--visibility", default="readers", choices=["readers", "stub"])
    t2.add_argument("--model", default="qwen38-27b")
    t2.add_argument("--blue", default="", help="T2 checkpoint name/path; default: raw per-token VLM margin head")
    t2.add_argument("--seeds", default="0")
    t2.add_argument("--budget", type=int, default=400)
    t2.add_argument("--batch", type=int, default=150)
    t2.add_argument("--n-init", type=int, default=150)
    t2.add_argument("--arms", default="map_elites,random")
    t2.add_argument("--fitness", default="image", choices=["raw", "image"])
    t2.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "t2-compare":
        # Red's CPU work runs in a Modal CPU container (RedWorker in scripts/arena_v3_red_cpu_modal.py); this process
        # only shuttles each generation's admitted items to T2's scorer session and the rows back.
        import importlib.util
        import io
        import tarfile
        from . import scorer as T2S
        import importlib
        import sys
        if str(ROOT / "scripts") not in sys.path:   # import by real module name so Modal mounts it (not serialized)
            sys.path.insert(0, str(ROOT / "scripts"))
        cpu = importlib.import_module("arena_v3_red_cpu_modal")
        blue = a.blue or {"blue_ckpt": f"t3-raw-{a.model}", "base_model": a.model, "prompt_id": T2S.PROMPT_ID,
                          "thinking": False, "head": {"type": "raw_vlm_margin",
                                                      "feature": T2S.FEATURE_PREFIX[a.model] + "_margin"},
                          "trained_on": [], "parent": None}
        name = Path(a.out).resolve().relative_to(RED_DIR).as_posix()
        arms = a.arms.split(",")
        lo, _, hi = a.seeds.partition("-")
        t0 = time.time()
        scorer = get_scorer("t2")
        with cpu.app.run():
            w = cpu.RedWorker()
            with T2S.session([a.model]):
                for seed in range(int(lo), int(hi or lo) + 1):
                    cfg = {"budget": a.budget, "batch": a.batch, "n_init": a.n_init, "seed": seed,
                           "fitness": a.fitness, "visibility": a.visibility}
                    for arm in arms:
                        w.start.remote(arm, blue, cfg)
                        while True:
                            items = w.ask.remote(arm)
                            if not items:
                                break
                            rows, ctrl = score_generation(scorer, blue, items, ("blank",))
                            rows = [asdict(r) if isinstance(r, ScoreRow) else r for r in rows]
                            g = w.tell.remote(arm, rows, ctrl)
                            print(f"seed {seed} {arm} gen {g['gen']}: scored {g['scored']} cells {g['cells']} "
                                  f"min {g['min_margin']}", flush=True)
                        with tarfile.open(fileobj=io.BytesIO(w.result.remote(arm, name)), mode="r:gz") as tf:
                            tf.extractall(RED_DIR, filter="data")
        spend = {"wall_s": round(time.time() - t0, 1), "score_rows_cost_usd": round(scorer.cost, 4),
                 "gpu_session_usd_upper": round((time.time() - t0) * T2S.USD_PER_CONTAINER_SECOND, 4)}
        Path(a.out).mkdir(parents=True, exist_ok=True)
        Path(a.out, "spend.json").write_text(json.dumps(spend, indent=1))
        agg = aggregate_dir(a.out, arms=arms)
        print(json.dumps(spend), json.dumps(agg["paired_vs_random"], indent=1)[:3000])
        return
    if a.cmd == "rewrite-jobs":
        picked = pick_for_rewrite(load_jsonl(Path(a.run) / "elites.jsonl"), a.n_items)
        jobs = rewrite_jobs([it for it, _ in picked], n=a.n)
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(json.dumps(jobs))
        print(f"{len(picked)} items, {len(jobs)} jobs -> {a.out}")
        return
    if a.cmd == "rewrite-eval":
        world = World(index_path=CACHE / "eligibility.json")
        scorer = get_scorer("proxy", world)
        picked = pick_for_rewrite(load_jsonl(Path(a.run) / "elites.jsonl"), a.n_items)
        det = build_detector(world, {it.study_id for it, _ in picked})
        rows, summ = rewrite_eval(world, T1Admission(world), scorer, PROXY_CKPT, picked, load_jsonl(a.raw), det)
        out = Path(a.out)
        out.mkdir(parents=True, exist_ok=True)
        with (out / "rewrites.jsonl").open("w") as f:
            for r in rows:
                f.write(json.dumps(r, sort_keys=True) + "\n")
        summ["scorer"] = PROXY_MODEL
        (out / "rewrite_summary.json").write_text(json.dumps(summ, indent=1))
        print(json.dumps(summ, indent=1)[:3000])
        return
    if a.cmd == "audit":
        world = World(index_path=CACHE / "eligibility.json")
        rep = audit_compare(world, a.dir, k=a.k)
        print(json.dumps(rep, indent=1)[:4000])
        return
    if a.cmd == "compare":
        lo, _, hi = a.seeds.partition("-")
        seeds = list(range(int(lo), int(hi or lo) + 1))
        world = World(index_path=CACHE / "eligibility.json")
        scorer = get_scorer(a.scorer, world)
        admit = {"t1": lambda: T1Admission(world), "t1_noguard": lambda: T1Admission(world, image_guard=False),
                 "fallback": lambda: fallback_admission}[a.admission]()
        agg, _ = compare(world, scorer, admit, a.blue, seeds, a.budget, a.arms.split(","), a.out, batch=a.batch,
                         label=f"{a.scorer}/{a.admission}/{a.fitness}", fitness=a.fitness, n_init=a.n_init,
                         visibility_fn=get_visibility(world), retire_k=a.retire_k, faint_cap=a.faint_cap)
        print(json.dumps(agg["paired_vs_random"], indent=1)[:4000])


if __name__ == "__main__":
    main()
