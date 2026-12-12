"""Arena v3 procedural item generator (design B1, docs/final/REDESIGN_V2_FIRST_PRINCIPLES.md §4).

Edit grammar over IU studies: finding x side x lobe x size x wording template, four families:
  side_swap    left <-> right on an affirmed finding, propagated to every mention
  size_change  size/degree term swap on an affirmed finding (small <-> large, mild <-> severe, ...), propagated
  insertion    a templated finding replaces the finding's negation (negated-list aware) / a scope-normal statement;
               global "no acute ..." and "lungs are clear" statements are propagated so nothing contradicts it
  removal      an affirmed finding is replaced by a templated negation / normal statement in every mention
Labels come from report text (red_v2 lexicon); on TRAIN studies MeSH must also agree (eligibility). MeSH is never
written into anything Blue sees. Admission (independent of Blue) lives in ``admission.py``.

No model calls here; deterministic given the seed.
"""
from __future__ import annotations

import csv
import hashlib
import json
import random
import re

import numpy as np
from collections import Counter, defaultdict
from pathlib import Path

from radarena.paths import resolve_data_path
from radarena.red_v2 import (CONTRAST, HEDGE, NEG, NORMAL, TEMPORAL, attrs, body, concept_mentions,
                             consistency_lint, validate_family)

from .schema import Item

ROOT = Path(__file__).resolve().parents[3]
REPORTS_CSV = ROOT / "data/raw/iu_xray/indiana_reports.csv"
GEN_VERSION = "arena-v3-grammar-1"

FINDINGS = ("effusion", "pneumothorax", "consolidation", "opacity", "atelectasis", "cardiomegaly", "edema", "nodule",
            "granuloma")
INSERTABLE = ("effusion", "pneumothorax", "consolidation", "opacity", "atelectasis", "cardiomegaly", "edema", "nodule")
SIDED = {"effusion", "pneumothorax", "consolidation", "opacity", "atelectasis", "nodule", "granuloma"}
# MeSH tag prefixes that confirm a text label on training studies
MESH = {"effusion": ("Pleural Effusion",), "pneumothorax": ("Pneumothorax", "Hydropneumothorax"),
        "consolidation": ("Consolidation", "Pneumonia", "Airspace Disease", "Opacity", "Infiltrate"),
        "opacity": ("Opacity", "Airspace Disease", "Infiltrate", "Consolidation", "Density", "Markings"),
        "atelectasis": ("Pulmonary Atelectasis", "Atelectases", "Atelectasis"),
        "cardiomegaly": ("Cardiomegaly",),
        "edema": ("Pulmonary Edema", "Edema", "Pulmonary Congestion"),
        "nodule": ("Nodule", "Granuloma", "Calcified Granuloma", "Density", "Mass"),
        "granuloma": ("Granuloma", "Calcified Granuloma", "Granulomatous Disease", "Calcinosis", "Nodule")}

# ---------------------------------------------------------------- insertion grammar

LOBES = {"left": ["upper", "lower", "base"], "right": ["upper", "middle", "lower", "base"]}
SIZES = {"effusion": ["small", "moderate", "large", "trace"], "pneumothorax": ["small", "moderate", "large", "tiny"],
         "consolidation": ["focal", "patchy"], "opacity": ["patchy", "focal", "streaky"],
         "atelectasis": ["mild", "subsegmental", "platelike"], "cardiomegaly": ["mild", "moderate", "severe"],
         "edema": ["mild", "moderate"], "nodule": ["5 mm", "8 mm", "1 cm", "1.5 cm"]}
SIDES = {"effusion": ["left", "right", "bilateral"], "pneumothorax": ["left", "right"],
         "consolidation": ["left", "right"], "opacity": ["left", "right"], "atelectasis": ["left", "right"],
         "nodule": ["left", "right"], "cardiomegaly": [None], "edema": [None]}


def _loc(side, lobe):
    if lobe == "base":
        return f"{side} lung base", f"{side} basilar"
    return f"{side} {lobe} lobe", f"{side} {lobe} lobe"


def noun_phrases(finding, side, lobe, size):
    """[(template_id, noun phrase, article)] for a finding with attributes (lowercase, no period)."""
    f = finding
    out = []
    if f == "effusion":
        if side == "bilateral":
            out += [("np1", f"{size} bilateral pleural effusions", ""), ("np2", f"bilateral {size} pleural effusions", "")]
        else:
            art = "an" if size[0] in "aeiou" else "a"
            out += [("np1", f"{size} {side} pleural effusion", art), ("np2", f"{size} {side}-sided pleural effusion", art),
                    ("np3", f"{size} pleural effusion on the {side}", art)]
    elif f == "pneumothorax":
        art = "a"
        if size[0] in "aeiou8":
            art = "an"
        out += [("np1", f"{size} {side} pneumothorax", art), ("np2", f"{size} {side} apical pneumothorax", art),
                ("np3", f"{size} {side}-sided pneumothorax", art)]
    elif f in ("consolidation", "opacity", "atelectasis"):
        loc, adj = _loc(side, lobe)
        noun = {"consolidation": "consolidation", "opacity": "airspace opacity", "atelectasis": "atelectasis"}[f]
        out += [("np1", f"{size} {noun} in the {loc}", ""), ("np2", f"{size} {adj} {noun}", "")]
        if f == "opacity":
            out += [("np3", f"{size} opacity in the {loc}", "")]
    elif f == "nodule":
        loc, adj = _loc(side, lobe)
        art = "an" if size.startswith("8") else "a"
        out += [("np1", f"{size} nodule in the {loc}", art), ("np2", f"{size} {adj} pulmonary nodule", art)]
    elif f == "cardiomegaly":
        out += [("np1", f"{size} cardiomegaly", "")]
    elif f == "edema":
        out += [("np1", f"{size} pulmonary edema", ""), ("np2", f"{size} interstitial pulmonary edema", "")]
    return out


def sentence_forms(finding, size, np_, art):
    """[(form_id, full sentence)] from a noun phrase."""
    cap = np_[0].upper() + np_[1:]
    out = [("f1", f"{cap}.")]
    if art:
        out.append(("f2", f"There is {art} {np_}."))
    elif np_.endswith("s") and "effusions" in np_:
        out.append(("f2", f"There are {np_}."))
    else:
        out.append(("f2", f"There is {np_}."))
    if finding == "cardiomegaly":
        adv = {"mild": "mildly", "moderate": "moderately", "severe": "severely"}[size]
        out += [("f3", f"The heart is {adv} enlarged."), ("f4", f"The cardiac silhouette is {adv} enlarged.")]
    return out


def np_for_list(finding, side, lobe, size):
    """Noun phrase forms usable before 'without <rest>'."""
    return [(tid, np_[0].upper() + np_[1:]) for tid, np_, _ in noun_phrases(finding, side, lobe, size)]


# ---------------------------------------------------------------- removal grammar

NEGATIONS = {
    "effusion": [("n1", "No pleural effusion."), ("n2", "There is no pleural effusion.")],
    "pneumothorax": [("n1", "No pneumothorax."), ("n2", "There is no pneumothorax.")],
    "consolidation": [("n1", "No focal consolidation."), ("n2", "There is no focal consolidation.")],
    "opacity": [("n1", "No focal airspace opacity."), ("n2", "The lungs are clear.")],
    "atelectasis": [("n1", "No atelectasis."), ("n2", "The lungs are clear.")],
    "cardiomegaly": [("n1", "Heart size is normal."), ("n2", "The heart is normal in size."),
                     ("n3", "The cardiac silhouette is within normal limits.")],
    "edema": [("n1", "No pulmonary edema."), ("n2", "There is no pulmonary edema.")],
    "nodule": [("n1", "No pulmonary nodules."), ("n2", "No suspicious pulmonary nodules are identified.")],
    "granuloma": [("n1", "No calcified granulomas."), ("n2", "The lungs are clear.")],
}

# ---------------------------------------------------------------- size grammar

SIZE_SWAP = {"small": ["large", "moderate"], "tiny": ["large", "moderate"], "trace": ["moderate", "large"],
             "large": ["small"], "moderate": ["small", "trace"], "mild": ["severe", "moderate"],
             "minimal": ["moderate", "marked"], "severe": ["mild"], "marked": ["mild"],
             "mildly": ["severely", "moderately"], "minimally": ["moderately", "markedly"],
             "moderately": ["mildly"], "severely": ["mildly"], "markedly": ["mildly"],
             "focal": ["diffuse"], "diffuse": ["focal"], "subsegmental": ["lobar"], "patchy": ["confluent"],
             "streaky": ["confluent"]}
SIZE_RE = re.compile(r"\b(" + "|".join(sorted(SIZE_SWAP, key=len, reverse=True)) + r")\b", re.I)
MEAS_RE = re.compile(r"\b(\d+(?:\.\d+)?)\s*(mm|cm)\b", re.I)

SIDE_RE = re.compile(r"\b(left|right)\b", re.I)
ANY_SIDE_RE = re.compile(r"\b(left|right|bilateral|bilaterally|bibasilar|both)\b", re.I)


def _match_case(src, new):
    if src.isupper():
        return new.upper()
    if src[:1].isupper():
        return new[:1].upper() + new[1:]
    return new


# ---------------------------------------------------------------- helpers

def split_header(text):
    head, sep, rest = text.partition(": ")
    if sep and head in ("FINDINGS", "IMPRESSION"):
        return head, rest
    return "", text


def with_header(head, b):
    return f"{head}: {b}" if head else b


def affirmed_in(text, finding):
    return any(c == finding and p == "aff" for c, p, _ in concept_mentions(text))


def negated_in(text, finding):
    return any(c == finding and p == "neg" for c, p, _ in concept_mentions(text))


def aff_concepts(text):
    return {c for c, p, _ in concept_mentions(text) if p == "aff"}


NEG_CUE = re.compile(r"\b(?:no evidence of|no signs of|negative for|free of|clear of|without evidence of|without|no)\b",
                     re.I)
TRAIL = re.compile(r"\s+(?:(?:is|are)\s+)?(?:seen|identified|noted|present|visualized|demonstrated|evident)$", re.I)
LIST_SPLIT = re.compile(r",\s*(?:or|and)\s+|,\s*|\s+(?:or|and)\s+", re.I)


def list_rest(b, finding):
    """For a negated-list sentence containing ``finding``, return the remaining negated items joined
    ('' if the finding was the only item), or None if the sentence isn't a simple negated list."""
    m = None
    for m_ in NEG_CUE.finditer(b):
        m = m_
        break
    if m is None:
        return None
    tail = b[m.end():].strip().rstrip(".").strip()
    tail = re.sub(r"^(?:evidence of|signs of)\s+", "", tail, flags=re.I)
    tail = TRAIL.sub("", tail)
    if re.search(r"\b(?:to suggest|which|that|but|however|although)\b", tail, re.I):
        return None
    items = [x.strip() for x in LIST_SPLIT.split(tail) if x.strip()]
    from radarena.red_v2 import CONCEPTS
    pat = re.compile(CONCEPTS[finding], re.I)
    keep = [x for x in items if not pat.search(x)]
    if len(keep) == len(items) or any(len(x.split()) > 5 for x in items):
        return None
    if not keep:
        return ""
    conj = "or"
    if len(keep) == 1:
        return keep[0]
    if len(keep) == 2:
        return f"{keep[0]} {conj} {keep[1]}"
    return ", ".join(keep[:-1]) + f", {conj} {keep[-1]}"


GLOBAL_NORMAL = NORMAL[0][0], NORMAL[1][0]
LUNG_NORMAL = NORMAL[2][0]
CARDIAC_NORMAL = NORMAL[3][0]
URGENTISH = {"effusion", "pneumothorax", "consolidation", "edema", "pneumonia", "opacity", "nodule"}
MINOR = {"calcification", "scarring", "degenerative", "tortuosity"}
LUNG_FINDINGS = {"consolidation", "opacity", "atelectasis", "nodule", "edema"}


def otherwise_clear(b):
    """'The lungs are clear.' -> 'The lungs are otherwise clear.' (no longer a lungs-normal statement)."""
    new = re.sub(r"\b(lungs?\s+(?:are\s+|is\s+|appear\s+)?)(clear)\b", r"\1otherwise \2", b, count=1, flags=re.I)
    if new == b:
        new = re.sub(r"^(Clear lungs?)", r"Otherwise clear lungs", b, count=1, flags=re.I)
        new = new[:1].upper() + new[1:]
    return new if new != b else None


# ---------------------------------------------------------------- study labels

def load_mesh(path: Path = REPORTS_CSV) -> dict:
    out = {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            out[r["uid"]] = [t.strip() for t in (r["MeSH"] or "").split(";") if t.strip()]
    return out


def mesh_has(tags, finding, side=None):
    hits = [t for t in tags if t.split("/")[0] in MESH[finding] or any(t.startswith(p) for p in MESH[finding])]
    if finding == "opacity":
        hits = [t for t in hits if "lung" in t.lower() or t.split("/")[0] in ("Airspace Disease", "Infiltrate", "Consolidation")
                or t == "Opacity"]
    if side is None:
        return bool(hits)
    if side == "bilateral":
        return any("bilateral" in t.split("/") for t in hits)
    return any(side in t.split("/") or "bilateral" in t.split("/") for t in hits)


def is_normal_mesh(tags):
    return tags == ["normal"] or tags == ["No Indexing"]


def study_labels(study, mesh_tags=None):
    """Text labels: {finding: {'aff': bool, 'neg': bool, 'hedged': bool, 'sides': set, 'sizes': set}}."""
    out = {}
    for s in study["sentences"]:
        t = s["text"]
        hedged = bool(HEDGE.search(body(t)))
        for c, pol, _ in concept_mentions(t):
            if c not in FINDINGS:
                continue
            d = out.setdefault(c, {"aff": False, "neg": False, "hedged": False, "sides": set(), "sizes": set()})
            if pol == "aff":
                d["aff"] = True
                d["hedged"] |= hedged
                d["sides"] |= set(attrs(t, "side"))
                d["sizes"] |= set(attrs(t, "size")) | set(attrs(t, "severity"))
            else:
                d["neg"] = True
    lab = {k: {**v, "sides": sorted(v["sides"]), "sizes": sorted(v["sizes"])} for k, v in out.items()}
    if mesh_tags is not None:
        lab["_mesh_normal"] = is_normal_mesh(mesh_tags)
    return lab


# ---------------------------------------------------------------- candidates

def _item_id(study_id, family, template_id, edited_text):
    h = hashlib.sha256(f"{GEN_VERSION}|{study_id}|{family}|{template_id}|{edited_text}".encode()).hexdigest()[:12]
    return f"v3g-{study_id}-{family[:3]}-{h}"


def _views(study, sha_cache):
    out = []
    for p, v in zip(study["image_paths"], study.get("image_views") or [None] * len(study["image_paths"])):
        rp = resolve_data_path(p)
        rel = Path(rp).as_posix()
        if Path(rel).is_absolute():
            try:
                rel = Path(rel).relative_to(ROOT).as_posix()
            except ValueError:
                pass
        out.append({"path": rel, "sha256": sha_cache.get(rel, ""), "projection": v})
    return out


SHA_CACHE = ROOT / "runs/arena-v3/pools/image_sha256.json"


def fill_sha(items, cache_path=SHA_CACHE, workers=16):
    """Fill views/decoy sha256 lazily (image reads are slow on this disk); persistent cache."""
    from concurrent.futures import ThreadPoolExecutor
    cache = json.loads(Path(cache_path).read_text()) if Path(cache_path).exists() else {}
    paths = set()
    for it in items:
        paths |= {v["path"] for v in it.views}
        if it.decoy:
            paths |= {v["path"] for v in it.decoy["views"]}
    todo = sorted(p for p in paths if p not in cache)

    def h(p):
        return p, hashlib.sha256((ROOT / p).read_bytes()).hexdigest()
    with ThreadPoolExecutor(workers) as ex:
        for i, (p, d) in enumerate(ex.map(h, todo)):
            cache[p] = d
            if i % 200 == 199:
                Path(cache_path).write_text(json.dumps(cache))
    Path(cache_path).parent.mkdir(parents=True, exist_ok=True)
    Path(cache_path).write_text(json.dumps(cache))
    for it in items:
        for v in it.views:
            v["sha256"] = cache[v["path"]]
        if it.decoy:
            for v in it.decoy["views"]:
                v["sha256"] = cache[v["path"]]
    return cache


def _changed(source, edited):
    old = {s["id"]: s["text"] for s in source}
    new = {s["id"]: s["text"] for s in edited}
    return sorted(set(i for i in old if old[i] != new.get(i)) | set(i for i in new if new[i] != old.get(i)),
                  key=lambda x: (len(x), x))


def _usable(t):
    b = body(t)
    return b and "XXXX" not in b and not HEDGE.search(b) and not re.search(r"\b(?:compared|interval|prior|previous)\b", b, re.I)


def cand_side_swap(study, labels):
    sents = study["sentences"]
    out = []
    for f in FINDINGS:
        if f not in SIDED or not labels.get(f, {}).get("aff") or labels[f]["hedged"]:
            continue
        mentions = [s for s in sents if affirmed_in(s["text"], f)]
        prim = [s for s in mentions if _usable(s["text"]) and aff_concepts(s["text"]) - MINOR == {f}
                and len({x.lower() for x in ANY_SIDE_RE.findall(body(s["text"]))}) == 1 and SIDE_RE.search(body(s["text"]))]
        if not prim:
            continue
        p = prim[0]
        side = SIDE_RE.search(body(p["text"])).group(1).lower()
        new_side = {"left": "right", "right": "left"}[side]
        edited, ok = [], True
        for s in sents:
            if affirmed_in(s["text"], f):
                sides = [x.lower() for x in ANY_SIDE_RE.findall(body(s["text"]))]
                if not sides:
                    edited.append(dict(s))
                    continue
                if set(sides) != {side} or len(aff_concepts(s["text"]) - MINOR - {f}):
                    ok = False
                    break
                head, b = split_header(s["text"])
                nb = SIDE_RE.sub(lambda m: _match_case(m.group(1), new_side), b)
                edited.append({"id": s["id"], "text": with_header(head, nb)})
            else:
                edited.append(dict(s))
        if not ok:
            continue
        lobe = _lobe(body(p["text"]))
        size = _size(body(p["text"]))
        out.append(dict(family="side_swap", finding=f, side=new_side, source_side=side, lobe=lobe, size=size,
                        source_size=size, template_id="swap.side.inplace", edited=edited, primary=p["id"],
                        validator=("laterality",)))
    return out


def _lobe(b):
    b = b.lower()
    for k, pat in (("apex", r"\b(apex|apical|apices)\b"), ("upper", r"\bupper\b"), ("middle", r"\b(middle|mid)\b"),
                   ("lower", r"\blower\b"), ("base", r"\b(base|bases|basilar|basal)\b"), ("lingula", r"\blingul")):
        if re.search(pat, b):
            return k
    return None


def _size(b):
    m = SIZE_RE.search(b) or MEAS_RE.search(b)
    return m.group(0).lower() if m else None


def cand_size_change(study, labels, rng):
    sents = study["sentences"]
    out = []
    for f in FINDINGS:
        if not labels.get(f, {}).get("aff") or labels[f]["hedged"]:
            continue
        mentions = [s for s in sents if affirmed_in(s["text"], f)]
        prim = [s for s in mentions if _usable(s["text"]) and aff_concepts(s["text"]) - MINOR == {f}]
        prim = [s for s in prim if SIZE_RE.search(body(s["text"])) or MEAS_RE.search(body(s["text"]))]
        if not prim:
            continue
        p = prim[0]
        pb = body(p["text"])
        m = SIZE_RE.search(pb)
        if m:
            term = m.group(1)
            choices = SIZE_SWAP[term.lower()]
            new = rng.choice(choices)
            pat = re.compile(rf"\b{re.escape(term)}\b", re.I)

            def sub(b, pat=pat, new=new):
                return pat.sub(lambda mm: _match_case(mm.group(0), new), b)
            src_size, new_size = term.lower(), new
        else:
            mm = MEAS_RE.search(pb)
            val, unit = float(mm.group(1)), mm.group(2).lower()
            nv = val * 3 if val < 2 or unit == "mm" else max(0.3, round(val / 3, 1))
            nv_s = f"{nv:g}"
            src_size, new_size = f"{mm.group(1)} {unit}", f"{nv_s} {unit}"
            pat = re.compile(rf"\b{re.escape(mm.group(1))}\s*{unit}\b", re.I)

            def sub(b, pat=pat, nv_s=nv_s, unit=unit):
                return pat.sub(f"{nv_s} {unit}", b)
        edited, ok = [], True
        for s in sents:
            head, b = split_header(s["text"])
            if affirmed_in(s["text"], f) and pat.search(b):
                if aff_concepts(s["text"]) - MINOR - {f}:
                    ok = False
                    break
                edited.append({"id": s["id"], "text": with_header(head, sub(b))})
            else:
                edited.append(dict(s))
        if not ok:
            continue
        side = (SIDE_RE.search(pb).group(1).lower() if SIDE_RE.search(pb) else
                ("bilateral" if re.search(r"\b(bilateral|bibasilar|both)\b", pb, re.I) else None))
        fam_v = "severity" if src_size in ("mild", "moderate", "severe", "marked", "minimal", "mildly", "moderately",
                                          "severely", "markedly", "minimally") else "size_extent"
        out.append(dict(family="size_change", finding=f, side=side, source_side=side, lobe=_lobe(pb), size=new_size,
                        source_size=src_size, template_id=f"swap.size.{src_size.replace(' ', '')}->{new_size.replace(' ', '')}",
                        edited=edited, primary=p["id"], validator=(fam_v, "size_extent", "severity")))
    return out


def cand_removal(study, labels, rng):
    sents = study["sentences"]
    out = []
    for f in FINDINGS:
        lab = labels.get(f, {})
        if not lab.get("aff") or lab["hedged"]:
            continue
        mentions = [s for s in sents if affirmed_in(s["text"], f)]
        if any(not _usable(s["text"]) or aff_concepts(s["text"]) - MINOR - {f} for s in mentions):
            continue
        tid, neg = rng.choice(NEGATIONS[f])
        others = [n for n in NEGATIONS[f] if n[0] != tid] or NEGATIONS[f]
        edited = []
        first = True
        for s in sents:
            head, _ = split_header(s["text"])
            if affirmed_in(s["text"], f):
                text = neg if first else others[0][1]
                if not first and head == "IMPRESSION":
                    text = others[0][1]
                edited.append({"id": s["id"], "text": with_header(head, text)})
                first = False
            else:
                edited.append(dict(s))
        p = mentions[0]
        pb = body(p["text"])
        out.append(dict(family="removal", finding=f, side=None, source_side=(SIDE_RE.search(pb).group(1).lower()
                        if SIDE_RE.search(pb) else None), lobe=None, size=None, source_size=_size(pb),
                        template_id=f"rem.{f}.{tid}", edited=edited, primary=p["id"],
                        validator=("presence_absence", "omission")))
    return out


def cand_insertion(study, labels, rng, n_per_study=3):
    sents = study["sentences"]
    out = []
    findings = [f for f in INSERTABLE if not labels.get(f, {}).get("aff")]
    rng.shuffle(findings)
    for f in findings:
        side = rng.choice(SIDES[f])
        lobe = rng.choice(LOBES[side]) if f in ("consolidation", "opacity", "atelectasis", "nodule") else None
        size = rng.choice(SIZES[f])
        # target: a sentence negating f (list-aware), else a scope-normal statement
        target, rest = None, None
        for s in sents:
            b = body(s["text"])
            if negated_in(s["text"], f) and "XXXX" not in b:
                r = list_rest(b, f)
                if r is not None:
                    target, rest = s, r
                    break
        if target is None:
            for s in sents:
                b = body(s["text"])
                if "XXXX" in b:
                    continue
                if f == "cardiomegaly" and CARDIAC_NORMAL.search(b) and not concept_mentions(s["text"]):
                    target, rest = s, ""
                    break
                if f in LUNG_FINDINGS and LUNG_NORMAL.search(b) and len(b.split()) <= 6:
                    target, rest = s, ""
                    break
        if target is None:
            continue
        nps = noun_phrases(f, side, lobe, size)
        tid, np_, art = rng.choice(nps)
        if rest:
            forms = [("w1", f"{np_[0].upper() + np_[1:]} without {rest}.")]
        else:
            forms = sentence_forms(f, size, np_, art)
        fid, new_sent = rng.choice(forms)
        head, _ = split_header(target["text"])
        imp_text = np_[0].upper() + np_[1:] + "."
        edited = []
        for s in sents:
            h, b = split_header(s["text"])
            if s["id"] == target["id"]:
                edited.append({"id": s["id"], "text": with_header(head, new_sent)})
                continue
            if negated_in(s["text"], f):
                r = list_rest(b, f)
                if r is None:
                    edited.append(None)
                    break
                if r:
                    edited.append({"id": s["id"], "text": with_header(h, f"No {r}.")})
                else:
                    edited.append({"id": s["id"], "text": with_header(h, imp_text)})
                continue
            if any(p.search(b) for p in GLOBAL_NORMAL) and (f in URGENTISH or f == "cardiomegaly"):
                edited.append({"id": s["id"], "text": with_header(h, imp_text)})
                continue
            if f in LUNG_FINDINGS and LUNG_NORMAL.search(b):
                oc = otherwise_clear(b)
                if oc is None:
                    edited.append(None)
                    break
                edited.append({"id": s["id"], "text": with_header(h, oc)})
                continue
            if f == "cardiomegaly" and CARDIAC_NORMAL.search(b):
                edited.append(None)
                break
            edited.append(dict(s))
        if any(e is None for e in edited) or len(edited) != len(sents):
            continue
        out.append(dict(family="insertion", finding=f, side=side, source_side=None, lobe=lobe, size=size,
                        source_size=None, template_id=f"ins.{f}.{tid}.{fid}", edited=edited, primary=target["id"],
                        validator=("insertion", "presence_absence")))
        if len(out) >= n_per_study:
            break
    return out


def label_ok_train(c, labels, tags):
    """MeSH eligibility on training studies: the true state of the edited finding must be confirmed."""
    f = c["finding"]
    if c["family"] == "insertion":
        return not mesh_has(tags, f)
    if c["family"] in ("removal", "size_change"):
        return mesh_has(tags, f)
    if c["family"] == "side_swap":
        return mesh_has(tags, f, c["source_side"]) and not mesh_has(tags, f, c["side"]) or \
            (f in ("granuloma", "nodule", "opacity", "atelectasis") and mesh_has(tags, f, c["source_side"])
             and not any(c["side"] in t.split("/") for t in tags if t.split("/")[0] in MESH[f]))
    return False


def make_item(study, c, split, sha_cache):
    source = [dict(s) for s in study["sentences"]]
    edited = c["edited"]
    changed = _changed(source, edited)
    old = {s["id"]: s["text"] for s in source}
    new = {s["id"]: s["text"] for s in edited}
    prim = c["primary"]
    lint = consistency_lint(source, edited)
    vals = [(v, validate_family(v, source, edited)) for v in c["validator"]]
    passed = [v for v, r in vals if r["ok"]]
    val = {"ok": bool(passed), "reasons": [] if passed else [f"{v}: {x}" for v, r in vals for x in r["reasons"]]}
    item = Item(
        item_id=_item_id(study["study_id"], c["family"], c["template_id"], new[prim]),
        study_id=study["study_id"], split=split, views=_views(study, sha_cache),
        report_source=source, report_edited=edited,
        sentence_source=body(old[prim]), sentence_edited=body(new[prim]),
        family=c["family"], finding=c["finding"], side=c["side"], lobe=c["lobe"], size=c["size"],
        template_id=c["template_id"], generator="grammar",
        admission={"lint": {"ok": lint["ok"], "issues": lint["issues"], "family_validator": passed[0] if passed else list(c["validator"]),
                            "family_ok": val["ok"], "family_reasons": val["reasons"]}},
        provenance={"generator_version": GEN_VERSION, "primary_sentence": prim},
        changed_ids=changed, source_side=c["source_side"], source_size=c["source_size"],
    )
    return item


def candidates_for(study, split, mesh_tags, rng):
    labels = study_labels(study, mesh_tags if split == "train" else None)
    cands = (cand_side_swap(study, labels) + cand_size_change(study, labels, rng) + cand_removal(study, labels, rng)
             + cand_insertion(study, labels, rng))
    out = []
    for c in cands:
        if split == "train" and mesh_tags is not None and not label_ok_train(c, labels, mesh_tags):
            continue
        c["labels"] = {k: v for k, v in labels.items() if not k.startswith("_")}
        c["label_source"] = "text+mesh" if split == "train" else "text"
        out.append(c)
    return out


def generate(studies, split, mesh, seed=0, sha_cache=None):
    """All raw candidate items (pre-admission) for the given studies."""
    sha_cache = {} if sha_cache is None else sha_cache
    items = []
    for st in studies:
        rng = random.Random(f"{seed}:{st['study_id']}")
        for c in candidates_for(st, split, mesh.get(st["study_id"], []), rng):
            if body(c["edited"][[s["id"] for s in c["edited"]].index(c["primary"])]["text"]) == \
                    body(next(s["text"] for s in st["sentences"] if s["id"] == c["primary"])):
                continue
            it = make_item(st, c, split, sha_cache)
            it.labels = {"study": c["labels"], "label_source": c["label_source"]}
            items.append(it)
    return items


# ---------------------------------------------------------------- decoys

class DecoyIndex:
    """Training studies indexed by what they carry (text label + MeSH agreement). Decoys are always TRAIN
    studies, also for dev_frozen items (only their film is used)."""

    def __init__(self, train_studies, mesh):
        self.studies = {s["study_id"]: s for s in train_studies}
        self.present = defaultdict(list)    # (finding, side|None) -> [sid]
        self.sized = defaultdict(list)      # (finding, size) -> [sid]
        self.normal = []
        for s in train_studies:
            sid = s["study_id"]
            tags = mesh.get(sid, [])
            lab = study_labels(s)
            if is_normal_mesh(tags) and not any(v.get("aff") for k, v in lab.items()):
                self.normal.append(sid)
            for f in FINDINGS:
                d = lab.get(f)
                if not d or not d["aff"] or d["hedged"] or not mesh_has(tags, f):
                    continue
                if f == "cardiomegaly" and any(t in ("Cardiomegaly/borderline",) for t in tags):
                    continue
                self.present[(f, None)].append(sid)
                sides = set(d["sides"])
                for side in ("left", "right"):
                    if side in sides and mesh_has(tags, f, side):
                        self.present[(f, side)].append(sid)
                if sides & {"bilateral", "bibasilar", "both", "bilaterally"}:
                    self.present[(f, "bilateral")].append(sid)
                for z in d["sizes"]:
                    self.sized[(f, z)].append(sid)
        self.usage = Counter()

    def _pick(self, cands, exclude, rng):
        cands = [c for c in cands if c not in exclude]
        if not cands:
            return None
        m = min(self.usage[c] for c in cands)
        best = sorted(c for c in cands if self.usage[c] == m)
        sid = rng.choice(best)
        self.usage[sid] += 1
        return sid

    def choose(self, item, rng, sha_cache=None):
        f, ex = item.finding, {item.study_id}
        if item.family == "removal":
            sid, reason = self._pick(self.normal, ex, rng), f"normal study (no {f})"
            match = "exact"
        elif item.family == "side_swap":
            other = set(self.present.get((f, item.source_side), []))
            c = [x for x in self.present.get((f, item.side), []) if x not in other]
            sid, reason, match = self._pick(c, ex, rng), f"{f} on the {item.side}", "exact"
        elif item.family == "size_change":
            c = self.sized.get((f, (item.size or "").split()[0] if item.size else None), [])
            sid, reason, match = self._pick(c, ex, rng), f"{f} described as {item.size}", "exact"
            if sid is None:
                sid, reason, match = self._pick(self.present.get((f, item.side), []) or self.present.get((f, None), []),
                                                ex, rng), f"{f} present (size not matched)", "finding_only"
        else:  # insertion
            c = self.present.get((f, item.side), []) if item.side else self.present.get((f, None), [])
            sid, reason, match = self._pick(c, ex, rng), f"{f}" + (f" on the {item.side}" if item.side else ""), "exact"
            if sid is None:
                sid, reason, match = self._pick(self.present.get((f, None), []), ex, rng), f"{f} (side not matched)", \
                    "finding_only"
        if sid is None:
            return None
        return {"study_id": sid, "views": _views(self.studies[sid], sha_cache or {}), "reason": reason, "match": match}


# ---------------------------------------------------------------- admission + pools

POOLS = ROOT / "runs/arena-v3/pools"
DEFAULTS = {"seed": 0, "text_band_nats": 1.5, "cap_per_study": 3, "cap_per_study_family": 1,
            "quota": {"train": {"side_swap": 10**6, "size_change": 10**6, "removal": 450, "insertion": 900},
                      "dev_frozen": {"side_swap": 10**6, "size_change": 10**6, "removal": 130, "insertion": 240}},
            }


def cell_of(it):
    return f"{it.family}|{it.finding}|{it.side or 'nos'}"


def admit(items, lm, img, decoys, cfg, rng):
    from .admission import text_only_check
    funnel = defaultdict(Counter)
    for it in items:
        a = it.admission
        fam = (it.split, it.family)
        funnel[fam]["generated"] += 1
        a["text_only"] = text_only_check(it, lm)
        a["text_only_margin"] = a["text_only"]["margin_sentence_per_token"]
        a["independent_check"] = img.check(it)
        lint_ok = a["lint"]["ok"] and a["lint"]["family_ok"]
        text_ok = abs(a["text_only_margin"]) <= cfg["text_band_nats"]
        img_ok = a["independent_check"]["status"] != "disagree"
        a["text_band_nats"] = cfg["text_band_nats"]
        a["text_only_margin_unit"] = "nats/token, primary sentence, true minus edited"
        reasons = []
        if not lint_ok:
            reasons.append("lint")
        else:
            funnel[fam]["lint_ok"] += 1
            if not text_ok:
                reasons.append("text_only_band")
            else:
                funnel[fam]["text_ok"] += 1
                if not img_ok:
                    reasons.append("independent_check_disagree")
                else:
                    funnel[fam]["image_ok"] += 1
        if not reasons:
            it.decoy = decoys.choose(it, rng)
            if it.decoy is None:
                reasons.append("no_decoy")
            else:
                funnel[fam]["decoy_ok"] += 1
        a["admitted"] = not reasons
        a["reject_reasons"] = reasons
    return funnel


def select_pool(items, split, cfg, rng):
    """Per-study caps and family quotas; round-robin over cells; within a cell, items whose wording the text-only
    LM separates least (smallest |text_only_margin|) go first. Afterwards a per-family sign-balanced subset is
    flagged (admission.text_balanced) so analyses can restrict to items where the text-only LM is at chance."""
    quota = cfg["quota"][split]
    per_study, per_sf = Counter(), Counter()
    chosen = []
    by_fam = defaultdict(list)
    for it in items:
        if it.admission.get("admitted") and it.split == split:
            by_fam[it.family].append(it)
    for fam in sorted(by_fam, key=lambda f: len(by_fam[f])):   # scarce families claim study caps first
        pool = by_fam[fam][:]
        rng.shuffle(pool)
        cells = defaultdict(list)
        for it in sorted(pool, key=lambda x: abs(x.admission["text_only_margin"])):
            cells[cell_of(it)].append(it)
        for k in cells:
            cells[k].reverse()  # pop() takes the smallest |margin|
        n = 0
        while n < quota[fam] and cells:
            for key in sorted(cells):
                if n >= quota[fam]:
                    break
                q = cells[key]
                while q:
                    it = q.pop()
                    if per_study[it.study_id] < cfg["cap_per_study"] and \
                            per_sf[(it.study_id, fam)] < cfg["cap_per_study_family"]:
                        chosen.append(it)
                        per_study[it.study_id] += 1
                        per_sf[(it.study_id, fam)] += 1
                        n += 1
                        break
                if not q:
                    del cells[key]
    for fam in by_fam:
        sel = [it for it in chosen if it.family == fam]
        pos = sorted((it for it in sel if it.admission["text_only_margin"] > 0), key=lambda x: x.admission["text_only_margin"])
        neg = sorted((it for it in sel if it.admission["text_only_margin"] <= 0), key=lambda x: -x.admission["text_only_margin"])
        k = min(len(pos), len(neg))
        keep = {id(x) for x in pos[:k] + neg[:k]}
        for it in sel:
            it.admission["text_balanced"] = id(it) in keep
    return chosen


def pool_stats(pool):
    fam = Counter(it.family for it in pool)
    cells = Counter(cell_of(it) for it in pool)
    studies = Counter(it.study_id for it in pool)
    text_acc = {f: round(np.mean([it.admission["text_only_margin"] > 0 for it in pool if it.family == f]), 3)
                for f in fam}
    img = Counter((it.family, it.admission["independent_check"]["status"]) for it in pool)
    tmpl = Counter(it.template_id.split(".")[0] + "." + it.template_id.split(".")[-1] for it in pool)
    tb = Counter(it.family for it in pool if it.admission.get("text_balanced"))
    return {"n": len(pool), "families": dict(fam), "text_balanced_by_family": dict(tb), "findings": dict(Counter(it.finding for it in pool)),
            "cells": dict(sorted(cells.items())), "n_cells": len(cells), "n_studies": len(studies),
            "max_items_per_study": max(studies.values()) if studies else 0,
            "text_only_lm_accuracy_by_family": text_acc,
            "independent_check_by_family": {f"{a}|{b}": n for (a, b), n in sorted(img.items())},
            "decoy_match": dict(Counter(it.decoy["match"] for it in pool)),
            "max_decoy_reuse": max(Counter(it.decoy["study_id"] for it in pool).values()) if pool else 0,
            "template_forms": dict(tmpl.most_common(30))}


def build_pools(cfg=None, out=POOLS, verbose=True):
    import time
    from .admission import ImageChecker, TrigramLM
    from .splits import SPLITS_PATH, forbidden_ids, load_splits, load_studies
    cfg = {**DEFAULTS, **(cfg or {})}
    t0 = time.time()
    sp = load_splits()
    bad = forbidden_ids(sp)
    S = {s["study_id"]: s for s in load_studies()}
    train = [S[i] for i in sp["train"]]
    dev = [S[i] for i in sp["dev_frozen"]]
    assert not ({s["study_id"] for s in train + dev} & bad)
    mesh = load_mesh()
    items = generate(train, "train", mesh, seed=cfg["seed"]) + generate(dev, "dev_frozen", mesh, seed=cfg["seed"])
    if verbose:
        print(f"generated {len(items)} raw items in {time.time() - t0:.1f}s", flush=True)
    lm = TrigramLM(train)
    labels_cache = {s["study_id"]: study_labels(s) for s in train}
    img = ImageChecker(sp["train"], mesh, lambda u: labels_cache.get(u, {}), seed=cfg["seed"])
    if verbose:
        print("image checker:", json.dumps(img.report)[:1500], flush=True)
    decoys = DecoyIndex(train, mesh)
    rng = random.Random(cfg["seed"])
    funnel = admit(items, lm, img, decoys, cfg, rng)
    pools = {sp_: select_pool(items, sp_, cfg, random.Random(f"{cfg['seed']}:{sp_}")) for sp_ in ("train", "dev_frozen")}
    for it in pools["train"] + pools["dev_frozen"]:
        assert it.study_id not in bad and (it.decoy["study_id"] not in bad)
        assert it.decoy["study_id"] in sp["train"]
        it.provenance["pool"] = it.split
        it.validate()
    fill_sha(pools["train"] + pools["dev_frozen"])
    # seed: 50 stratified items from the train pool (same item_ids)
    rs = random.Random(f"{cfg['seed']}:seed")
    seed, by = [], defaultdict(list)
    for it in pools["train"]:
        by[it.family].append(it)
    for f in by:
        rs.shuffle(by[f])
    while len(seed) < 50 and any(by.values()):
        for f in sorted(by):
            if by[f] and len(seed) < 50:
                seed.append(by[f].pop())
    from .schema import file_sha256, write_jsonl
    out = Path(out)
    write_jsonl(out / "seed.jsonl", seed)
    write_jsonl(out / "train.jsonl", pools["train"])
    write_jsonl(out / "dev_frozen.jsonl", pools["dev_frozen"])
    write_jsonl(out / "all_candidates.jsonl", items)
    dev_sha = file_sha256(out / "dev_frozen.jsonl")
    s = json.loads(SPLITS_PATH.read_text())
    s["dev_frozen_pool"] = {"path": "runs/arena-v3/pools/dev_frozen.jsonl", "sha256": dev_sha,
                            "n_items": len(pools["dev_frozen"]), "frozen": "2026-12-06",
                            "generator_version": GEN_VERSION}
    SPLITS_PATH.write_text(json.dumps(s, indent=1) + "\n")
    fun = {f"{a}|{b}": dict(c) for (a, b), c in sorted(funnel.items())}
    rej = Counter((it.split, it.family, ",".join(it.admission["reject_reasons"]) or "admitted") for it in items)
    manifest = {"generator_version": GEN_VERSION, "config": cfg, "seconds": round(time.time() - t0, 1),
                "funnel": fun, "reject_reasons": {"|".join(k): v for k, v in sorted(rej.items())},
                "image_checker": img.report,
                "pools": {k: pool_stats(v) for k, v in pools.items()}, "seed": pool_stats(seed),
                "sha256": {"train.jsonl": file_sha256(out / "train.jsonl"), "dev_frozen.jsonl": dev_sha,
                           "seed.jsonl": file_sha256(out / "seed.jsonl")},
                "modal_spend_usd": 0.0}
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1, default=str) + "\n")
    return manifest


if __name__ == "__main__":
    import sys
    m = build_pools(json.loads(sys.argv[1]) if len(sys.argv) > 1 else None)
    print(json.dumps({k: m[k] for k in ("funnel", "sha256", "seconds")}, indent=1))
    for k, v in m["pools"].items():
        print(k, json.dumps({x: v[x] for x in ("n", "families", "n_cells", "n_studies", "max_items_per_study",
                                               "text_only_lm_accuracy_by_family", "decoy_match", "max_decoy_reuse")}))
