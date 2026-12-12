"""ReXGradient-160K loader (second dataset). Stdlib only, so it can be shipped as one file to Modal.

Design (user requirements, December 6):
- The four report sections stay separate fields: indication, comparison, findings, impression. They are never
  merged into one text.
- Red edits Findings and Impression and must keep them consistent. Blue verifies only Findings + Impression:
  `verifiable_sentences()` returns those two sections only, with ids F1.. / I1..
- Indication is clinical history: stored, never shown to Blue's image read by default (P14: a false history harms).
  `blue_payload(case)` omits it unless `include_indication=True` (explicit history arms only).
- Comparison is stored but excluded from what Blue verifies (we do not have the prior films).
- Official ReXGradient splits are kept (train / valid / test). The image-hard bank is built from `test` only and is a
  held-out test set; nothing is tuned on it.

Column names are resolved through alias lists because the metadata schema was not inspected before this was written
(no local download; see docs/final/REXGRADIENT_PLAN.md). `load_studies` raises with the actual column list if a
required column is missing, so the first Modal metadata run will tell us which aliases to fix.
"""
from __future__ import annotations

import ast
import csv
import hashlib
import json
import os
import re
from dataclasses import asdict, dataclass, field

csv.field_size_limit(1 << 30)

ALIASES = {
    "study_id": ["id", "study_id", "StudyInstanceUid", "StudyInstanceUID", "study_uid", "AccessionNumber"],
    "patient_id": ["PatientID", "patient_id", "PatientId"],
    "accession": ["AccessionNumber", "accession_number", "accession"],
    "indication": ["Indication", "indication", "History", "ClinicalHistory"],
    "comparison": ["Comparison", "comparison"],
    "findings": ["Findings", "findings"],
    "impression": ["Impression", "impression"],
    "image_paths": ["ImagePath", "image_path", "image_paths", "ImagePaths", "images"],
    "views": ["ImageViewPosition", "ViewPosition", "view_position", "views"],
    "sex": ["PatientSex", "sex"],
    "age": ["PatientAge", "age"],
    "manufacturer": ["Manufacturer", "manufacturer"],
    "institution": ["InstitutionName", "institution"],
}
REQUIRED = ["study_id", "findings", "impression", "image_paths"]
FRONTAL = {"PA", "AP", "FRONTAL", "AP SUPINE", "AP ERECT", "PA ERECT", "POSTEROANTERIOR", "ANTEROPOSTERIOR"}
LATERAL = {"LATERAL", "LL", "RL", "LAT", "LEFT LATERAL", "RIGHT LATERAL", "XTABLE LATERAL"}
EMPTY = {"", "nan", "none", "n/a", "na", "null"}
_SENT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9])")


@dataclass
class RexCase:
    study_id: str
    split: str                      # official split: train | valid | test
    images: list[dict]              # [{"path": relpath inside the tar, "view": "frontal"|"lateral"|"other", "raw_view": ...}]
    indication: str = ""            # clinical history: stored, hidden from Blue by default
    comparison: str = ""            # stored, never verified
    findings: str = ""              # verified, editable by Red
    impression: str = ""            # verified, editable by Red
    meta: dict = field(default_factory=dict)  # sex, age, manufacturer, institution (never shown to Blue)

    # -- views
    def frontal(self) -> list[dict]:
        return [i for i in self.images if i["view"] == "frontal"]

    def lateral(self) -> list[dict]:
        return [i for i in self.images if i["view"] == "lateral"]

    # -- text
    def verifiable_sentences(self) -> list[dict]:
        """Findings + Impression only, split into sentences. ids F1.., I1.. (stable within a study)."""
        out = []
        for tag, sec, text in (("F", "findings", self.findings), ("I", "impression", self.impression)):
            for k, s in enumerate(split_sentences(text), 1):
                out.append({"id": f"{tag}{k}", "section": sec, "text": s})
        return out

    def to_dict(self) -> dict:
        return asdict(self)


def split_sentences(text: str) -> list[str]:
    text = " ".join((text or "").split())
    if text.lower() in EMPTY:
        return []
    # numbered impressions ("1. ... 2. ...") become separate sentences; the enumerators are dropped
    text = re.sub(r"(?:^|\s)\d{1,2}[.)]\s+(?=[A-Za-z])", "\n", text)
    parts = []
    for chunk in text.split("\n"):
        parts.extend(p.strip() for p in _SENT.split(chunk) if p.strip())
    return parts


def blue_payload(case: RexCase, include_indication: bool = False, image_root: str = "") -> dict:
    """What Blue sees: images + Findings/Impression sentences. No comparison, no metadata, no indication unless asked."""
    p = {"study_id": case.study_id,
         "images": [{"path": os.path.join(image_root, i["path"]), "view": i["view"]} for i in case.images
                    if i["view"] in ("frontal", "lateral")],
         "sentences": case.verifiable_sentences()}
    if include_indication:
        p["indication"] = case.indication
    return p


def to_study_dict(case: RexCase, image_root: str = "") -> dict:
    """Map to the fields of radarena.data.Study (sentences = Findings + Impression only, IU-style prefixes) so the
    existing Blue/Red code can run unchanged. Indication and comparison travel in `sections` for history arms."""
    sents = [{"id": s["id"], "text": f"{s['section'].upper()}: {s['text']}"} for s in case.verifiable_sentences()]
    imgs = [i for i in case.images if i["view"] in ("frontal", "lateral")]
    return {"study_id": case.study_id, "split": f"rexgradient-{case.split}",
            "image_ids": [os.path.basename(i["path"]) for i in imgs],
            "image_paths": [os.path.join(image_root, i["path"]) for i in imgs],
            "image_views": [i["view"] for i in imgs],
            "sentences": sents, "source_csv": f"rexgradient:{case.split}",
            "sections": {"indication": case.indication, "comparison": case.comparison,
                         "findings": case.findings, "impression": case.impression},
            "dataset": "rexgradient-160k"}


# ---------------------------------------------------------------- parsing
def _resolve(columns: list[str]) -> dict:
    low = {c.lower(): c for c in columns}
    out = {}
    for key, names in ALIASES.items():
        for n in names:
            if n.lower() in low:
                out[key] = low[n.lower()]
                break
    missing = [k for k in REQUIRED if k not in out]
    if missing:
        raise KeyError(f"ReXGradient metadata: no column for {missing}; columns are {columns}")
    return out


def _listish(v) -> list:
    if isinstance(v, list):
        return v
    s = ("" if v is None else str(v)).strip()
    if s.lower() in EMPTY:
        return []
    if s[:1] in "[(":
        try:
            return list(ast.literal_eval(s))
        except (ValueError, SyntaxError):
            try:
                return list(json.loads(s))
            except ValueError:
                pass
    return [x.strip() for x in re.split(r"[;|]", s) if x.strip()]


def norm_view(v) -> str:
    s = " ".join(str(v or "").upper().replace("_", " ").split())
    if s in FRONTAL or s.startswith(("PA", "AP")):
        return "frontal"
    if s in LATERAL or "LAT" in s:
        return "lateral"
    return "other"


def _clean(v) -> str:
    s = " ".join(("" if v is None else str(v)).split())
    return "" if s.lower().rstrip(".") in EMPTY else s  # "None." (common in Comparison) counts as empty


def _view_json(meta_dir: str, split: str) -> dict:
    """Optional {image relpath -> view} map from <split>_metadata_view_position.json (structure unverified; tolerant)."""
    p = os.path.join(meta_dir, f"{split}_metadata_view_position.json")
    if not os.path.exists(p):
        return {}
    d = json.load(open(p))
    out = {}
    rows = d.values() if isinstance(d, dict) else d
    for r in rows:
        if not isinstance(r, dict):
            continue
        paths = _listish(r.get("ImagePath") or r.get("image_path") or r.get("ImagePaths"))
        views = _listish(r.get("ImageViewPosition") or r.get("ViewPosition") or r.get("view_position"))
        for pth, v in zip(paths, views):
            out[str(pth)] = v
    return out


def _rows(meta_dir: str, fname: str):
    """Rows + column names. The CSV has no image paths (checked Dec 6: id, AccessionNumber, StudyInstanceUid,
    PatientSex, PatientAge, StudyDate, StudyDescription, Indication, Comparison, Findings, Impression), so the
    <split>_metadata_view_position.json (dict keyed by study id; same fields + PatientID, ImagePath,
    ImageViewPosition, ImageShape, ...) is the primary source when present."""
    vp = os.path.join(meta_dir, f"{fname}_metadata_view_position.json")
    if os.path.exists(vp):
        d = json.load(open(vp))
        rows = []
        for k, r in (d.items() if isinstance(d, dict) else enumerate(d)):
            r = dict(r)
            r.setdefault("id", k)
            rows.append(r)
        cols = sorted({c for r in rows[:50] for c in r})
        return rows, cols
    f = open(os.path.join(meta_dir, f"{fname}_metadata.csv"), newline="", encoding="utf-8-sig")
    reader = csv.DictReader(f)
    return list(reader), list(reader.fieldnames or [])


def load_studies(meta_dir: str, split: str = "test") -> list[RexCase]:
    fname = {"valid": "valid", "validation": "valid"}.get(split, split)
    rows, cols = _rows(meta_dir, fname)
    if True:
        col = _resolve(cols)
        vj = {}
        cases, seen = [], set()
        for row in rows:
            sid = _clean(row[col["study_id"]])
            if not sid or sid in seen:
                continue
            seen.add(sid)
            paths = [str(p) for p in _listish(row[col["image_paths"]])]
            raw = _listish(row[col["views"]]) if "views" in col else [vj.get(p, "") for p in paths]
            raw = raw + [""] * (len(paths) - len(raw))
            imgs = [{"path": _relpath(p), "view": norm_view(v), "raw_view": v} for p, v in zip(paths, raw)]
            cases.append(RexCase(
                study_id=sid, split="valid" if fname == "valid" else fname, images=imgs,
                indication=_clean(row.get(col.get("indication", ""), "")),
                comparison=_clean(row.get(col.get("comparison", ""), "")),
                findings=_clean(row[col["findings"]]), impression=_clean(row[col["impression"]]),
                meta={k: _clean(row.get(col[k], "")) for k in ("sex", "age", "manufacturer", "institution",
                                                             "patient_id", "accession") if k in col}))
    return cases


def _relpath(p: str) -> str:
    """Normalise to the path inside the image tar (strip any leading ../, ./ or 'deid_png/')."""
    p = p.replace("\\", "/").lstrip("./")
    return p.split("deid_png/", 1)[-1]


# ---------------------------------------------------------------- selection
def eligible(c: RexCase, min_sentences: int = 2) -> bool:
    return bool(c.findings) and bool(c.frontal()) and bool(c.lateral()) and \
        len(c.verifiable_sentences()) >= min_sentences


def select_studies(cases: list[RexCase], n: int = 4000, seed: int = 0, one_per_patient: bool = True) -> list[dict]:
    """Deterministic hash-ordered subset of eligible studies. One study per patient by default (independence for the
    study-level bootstrap). Keeps the first frontal and first lateral; returns dicts with image_paths for extraction."""
    keyed = sorted((hashlib.sha256(f"rexg:{seed}:{c.study_id}".encode()).hexdigest(), c)
                   for c in cases if eligible(c))
    out, patients = [], set()
    for _, c in keyed:
        pid = c.meta.get("patient_id")
        if one_per_patient and pid:
            if pid in patients:
                continue
            patients.add(pid)
        imgs = [c.frontal()[0], c.lateral()[0]]
        d = c.to_dict()
        d["images"] = imgs
        d["image_paths"] = [i["path"] for i in imgs]
        out.append(d)
        if len(out) >= n:
            break
    return out


# ---------------------------------------------------------------- stats
def section_stats(cases: list[RexCase]) -> dict:
    """Share non-empty and mean/median words per section; indication specificity proxy (share with a symptom or
    clinical term beyond a bare reason code). Compare with IU indications (~5 words)."""
    def words(s):
        return len(s.split())
    out = {"studies": len(cases)}
    for sec in ("indication", "comparison", "findings", "impression"):
        vals = [getattr(c, sec) for c in cases]
        ne = [v for v in vals if v]
        w = sorted(words(v) for v in ne)
        out[sec] = {"nonempty_share": round(len(ne) / max(1, len(vals)), 4),
                    "mean_words": round(sum(w) / max(1, len(w)), 1),
                    "median_words": w[len(w) // 2] if w else 0}
    views = [tuple(sorted({i["view"] for i in c.images})) for c in cases]
    out["frontal_and_lateral_share"] = round(sum(("frontal" in v and "lateral" in v) for v in views) /
                                             max(1, len(views)), 4)
    out["eligible_share"] = round(sum(eligible(c) for c in cases) / max(1, len(cases)), 4)
    return out


# ---------------------------------------------------------------- report-derived labels (for decoys and families)
_SIDE = r"(left|right|bilateral)"
_NEG = re.compile(r"\b(no|without|negative for|free of|resolved|clear)\b[^.]{0,40}$", re.I)


def _affirmed(sentences: list[str], pat: str) -> list[str]:
    hits = []
    for s in sentences:
        for m in re.finditer(pat, s, re.I):
            if not _NEG.search(s[:m.start()]):
                hits.append(s)
                break
    return hits


def report_labels(c: RexCase) -> dict:
    """Coarse labels from Findings + Impression (not image truth). Used only to pick family sources and decoys;
    the bank still requires the contrastive true-vs-decoy check. Reuse red_v2.report_facts on Modal where possible."""
    sents = [s["text"] for s in c.verifiable_sentences()]
    eff = _affirmed(sents, r"\beffusions?\b")
    sides = {m.lower() for s in eff for m in re.findall(_SIDE, s, re.I)}
    cardio = _affirmed(sents, r"\b(cardiomegaly|heart (size )?is enlarged|enlarged (cardiac silhouette|heart))\b")
    normal_heart = [s for s in sents if re.search(r"\b(heart|cardiac)[^.]{0,30}\b(normal|within normal)", s, re.I)]
    devices = _affirmed(sents, r"\b(pacemaker|aicd|icd|port|picc|catheter|central line|endotracheal|ng tube)\b")
    dev_sides = {m.lower() for s in devices for m in re.findall(r"(left|right)", s, re.I)}
    focal = _affirmed(sents, r"\b(consolidation|pneumonia|airspace (disease|opacity)|infiltrate|atelectasis)\b")
    focal_sides = {m.lower() for s in focal for m in re.findall(r"(left|right)", s, re.I)}
    return {"effusion": bool(eff), "effusion_sides": sorted(sides), "cardiomegaly": bool(cardio),
            "normal_heart": bool(normal_heart) and not cardio, "device_sides": sorted(dev_sides),
            "focal_sides": sorted(focal_sides),
            "normal": not (eff or cardio or devices or focal) and bool(normal_heart)}
