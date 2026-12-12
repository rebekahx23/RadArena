"""Eval v4 (R4): image-hard held-out bank builder. Design: docs/final/EVAL_V4.md.

Subcommands (run in order; every paid step needs --execute and runs inside one audited ledger):
  split           scan the repo for used study IDs, label the pool, choose case/decoy studies,
                  freeze data/processed/eval_v4_split.json (+ exclusion log). No model calls.
  edits           build text-consistent candidate edits (deterministic swaps; Gemini 3 Flash rewrites
                  for cardiomegaly/insertion), lint + family-validate them. Paid only with --execute.
  admit           admission checks (a) R1 text-only Blue, (b) Terra contrastive true image, (c) Terra
                  contrastive decoy; Gemini 3 Flash runs (b)/(c) as a secondary, non-admitting checker.
  freeze          assemble data/processed/eval_v4_bank.jsonl and configs/eval_v4.json with hashes.
  smoke           text-only floor (admission (a) verdicts for attacks + new calls for controls) and a
                  flag-all cheat on the frozen bank, scored by scripts/analyze_heldout_eval.py.
  synthetic       analyzer dry-run on synthetic Blue arms over the bank (or a toy bank). No calls.
  check-overlap   re-scan the repo and report studies now used elsewhere that are in the frozen split.

Never edits frozen configs or existing runs. Outputs: the four eval_v4 files above and
runs/eval-v4-build-2026-12-06/ (candidates, admission rows, audit ledger).
"""
import argparse
import base64
import csv
import hashlib
import json
import os
import random
import re
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for _p in (ROOT / "scripts", ROOT / "src"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

SEED = 20261206
VERSION = "eval-v4-v1"
RAW = ROOT / "data/raw/iu_xray"
WORK = ROOT / "runs/eval-v4-build-2026-12-06"
SPLIT = ROOT / "data/processed/eval_v4_split.json"
EXCL = ROOT / "data/processed/eval_v4_exclusions.json"
BANK = ROOT / "data/processed/eval_v4_bank.jsonl"
CONFIG = ROOT / "configs/eval_v4.json"
S5_BANK = ROOT / "data/processed/attack_bank_v3.jsonl"
S5_CASES = ROOT / "runs/s5-heldout-eval-2026-12-06/cases.jsonl"
R1_CONFIG = ROOT / "configs/r1_text_only_blue.json"

# Files this build writes (never scanned as "used elsewhere").
OWN = ("data/processed/eval_v4_", "configs/eval_v4.json", "docs/final/EVAL_V4.md", "scripts/build_eval_v4.py",
       "scripts/judge_eval_v4_reasons.py", "tests/test_eval_v4.py", "runs/eval-v4-", "runs/_scratch/eval-v4-")
SCAN_DIRS = ("runs", "configs", "reports", "data/processed", "docs", "handbooks", "scripts", "tests")
SCAN_EXT = {".json", ".jsonl", ".md", ".txt", ".log", ".csv", ".py", ".yaml", ".yml", ".html"}
ID_RX = [re.compile(r"\b(\d{1,4})_IM-\d{4}"),
         re.compile(r'"(?:study_id|uid|decoy_study|decoy_uid|source_study|study)"\s*:\s*"?(\d{1,4})\b'),
         re.compile(r"\bb\d+-e\d+-(\d{1,4})\b")]
NAME_RX = (ID_RX[0], ID_RX[2])
LIST_RX = re.compile(r'"(\w*stud(?:y|ies)\w*)"\s*:\s*\[([^\]]*)\]')
# Sources whose studies may still serve as decoy images (never as cases): probes and the audit.
PROBE_SOURCES = re.compile(r"^(runs/_scratch/sf[-_]|runs/_scratch/audit-image-pipeline|docs/)")

FAMILIES = {
    "effusion_side": {"error_type": "laterality", "red_v2": ["laterality"], "split": "training",
                      "finding": "effusion", "attribute": "side"},
    "effusion_size": {"error_type": "severity", "red_v2": ["size_extent"], "split": "heldout",
                      "finding": "effusion", "attribute": "size"},
    "cardiomegaly": {"error_type": "presence_absence", "red_v2": ["insertion", "omission", "presence_absence"],
                     "split": "training", "finding": "cardiomegaly", "attribute": "presence"},
    "inserted_finding": {"error_type": "presence_absence", "red_v2": ["insertion", "presence_absence"],
                         "split": "training", "finding": None, "attribute": "presence"},
    "finding_side": {"error_type": "laterality", "red_v2": ["laterality"], "split": "training",
                     "finding": "consolidation", "attribute": "side"},
    # Held out after admission (amendment, before any Blue): effusion_size, the pre-registered held-out family, admitted
    # 0 cases (docs/final/EVAL_V4.md "Amendment"). device_side is the scored held-out family.
    "device_side": {"error_type": "laterality", "red_v2": ["device", "laterality"], "split": "heldout",
                    "finding": "device", "attribute": "side"},
}
HELDOUT_FAMILIES = [f for f, v in FAMILIES.items() if v["split"] == "heldout"]
# Case-study targets per source role (docs/final/EVAL_V4.md section 2).
TARGETS = {"effusion_side": 12, "effusion_size": 10, "cardiomegaly_remove": 8, "finding_side": 10,
           "device_side": 6, "normal_source": 26, "normal_reserve": 6}
# Roles that may fall back to unused train/dev studies when the test split runs dry.
SCARCE_FALLBACK = {"effusion_side", "effusion_size", "device_side"}
MODELS = {"text_blue": "google/gemini-3-flash-preview", "editor": "google/gemini-3-flash-preview",
          "admission_checker": "openai/gpt-6.1-terra", "secondary_checker": "google/gemini-3-flash-preview",
          "inspector_unused": "qwen/qwen3-vl-30b-a3b-instruct"}
# P4 request bodies (runs/_scratch/sf_lib/sfcommon.REASONING), reasoning excluded.
CHECKER_BODY = {"openai/gpt-6.1-terra": ({"effort": "low", "exclude": True}, 1024),
                "google/gemini-3-flash-preview": ({"effort": "minimal", "exclude": True}, 200)}
CHECK_SYS = ("You are an expert chest radiologist checking a candidate radiology report for errors. "
             "Standard radiographic display: the patient's right side appears on the viewer's left. Reply with JSON only.")


def sha(data):
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode()).hexdigest()


def digest(value):
    return sha(json.dumps(value, sort_keys=True, separators=(",", ":")))


def file_sha(path):
    return sha(Path(path).read_bytes())


def read_rows(path):
    path = Path(path)
    return [json.loads(x) for x in path.read_text().splitlines() if x.strip()] if path.exists() else []


def append(path, row):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as f:
        f.write(json.dumps(row) + "\n")


def rel(path):
    try:
        return str(Path(path).resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


# ---------------------------------------------------------------------------- exclusion scan

def _bucket(parts):
    if parts[0] == "runs" and len(parts) > 3:
        return "/".join(parts[:3])
    return "/".join(parts[:2]) if len(parts) > 1 else parts[0]


def scan_used_ids(root=ROOT, dirs=SCAN_DIRS, own=OWN, max_bytes=80_000_000):
    """{study_id: sorted source buckets} for every IU study referenced anywhere in the repo."""
    root = Path(root)
    hits = defaultdict(set)
    for top in dirs:
        base = root / top
        if not base.exists():
            continue
        for dp, _, files in os.walk(base):
            for name in files:
                p = Path(dp) / name
                r = p.relative_to(root).as_posix()
                if r == "data/processed/studies.jsonl" or any(r.startswith(o) for o in own):
                    continue
                bucket = _bucket(Path(r).parts)
                for rx in NAME_RX:
                    for m in rx.finditer(name):
                        hits[m.group(1)].add(bucket)
                if p.suffix not in SCAN_EXT or p.stat().st_size > max_bytes:
                    continue
                try:
                    text = p.read_text(errors="ignore")
                except OSError:
                    continue
                for rx in ID_RX:
                    for m in rx.finditer(text):
                        hits[m.group(1)].add(bucket)
                for m in LIST_RX.finditer(text):
                    for x in re.findall(r'"(\d{1,4})"', m.group(2)):
                        hits[x].add(bucket)
    return {k: sorted(v) for k, v in hits.items()}


def s5_test_ids():
    ids = {str(r["study_id"]) for r in read_rows(S5_BANK) if r.get("split") == "test"}
    ids |= {str(r["study_id"]) for r in read_rows(S5_CASES)}
    return ids


# ---------------------------------------------------------------------------- data + labels

def load_reports():
    return {r["uid"]: r for r in csv.DictReader(open(RAW / "indiana_reports.csv"))}


def load_projections():
    out = defaultdict(list)
    for r in csv.DictReader(open(RAW / "indiana_projections.csv")):
        out[r["uid"]].append((r["projection"], r["filename"]))
    return out


def load_studies():
    return {s["study_id"]: s for s in read_rows(ROOT / "data/processed/studies.jsonl")}


def views(uid, proj):
    """(frontal, lateral) filenames, or None when either view or file is missing."""
    fr = [f for p, f in proj.get(uid, []) if p == "Frontal"]
    la = [f for p, f in proj.get(uid, []) if p == "Lateral"]
    if not fr or not la:
        return None
    pair = (fr[0], la[0])
    return pair if all((RAW / "images" / f).exists() for f in pair) else None


SMALL = {"small", "tiny", "trace", "minimal", "mild", "small-to-moderate"}
LARGE = {"moderate", "large", "massive", "sizable", "sizeable", "moderate-sized", "moderate-to-large", "moderately"}
FOCAL = {"consolidation", "pneumonia", "airspace_disease", "opacity", "infiltrate", "atelectasis"}
FOCAL_MESH = ("consolidation", "pneumonia", "airspace disease", "opacity", "infiltrate", "pulmonary atelectasis")
DEVICE_RX = re.compile(r"\b(?:pacemaker|pacer|aicd|defibrillator|icd|ports?|port-a-cath|picc|catheter|central\s+(?:venous\s+)?line)\b", re.I)
EFFUSION_CTX = re.compile(r"\b(?:effusions?|pleural|costophrenic|blunt\w*)\b", re.I)
NO_SWAP_ANATOMY = re.compile(r"\b(?:lingula\w*|middle\s+lobe)\b", re.I)
CARDIAC_CHAMBER = re.compile(r"\b(?:left|right)(?=[\s-]+(?:atri\w*|ventric\w*|heart\s+border))", re.I)
REMOVED = re.compile(r"\b(?:remov\w*|withdrawn|no\s+longer|extubat\w*)\b", re.I)
NON_LUNG_PARTS = {"ribs", "spine", "thoracic vertebrae", "bone", "bones", "clavicle", "soft tissue", "breast", "diaphragm",
                  "mediastinum", "heart", "humerus", "shoulder", "scapula", "abdomen", "sternum", "trachea"}


def norm_side(word):
    w = word.lower()
    return "bilateral" if w in {"bilateral", "bibasilar", "both", "bilaterally"} else w


def sides_in(text):
    """Laterality terms of a sentence; 'right atrium'/'left ventricle' are anatomy, not laterality."""
    from radarena.red_v2 import attrs
    return {norm_side(w) for w in attrs(CARDIAC_CHAMBER.sub("", text), "side")}


def mentions(text, concepts, pol=None):
    from radarena.red_v2 import concept_mentions
    return any(c in concepts and (pol is None or p == pol) for c, p, _ in concept_mentions(text))


def label_study(rep, sents):
    """Truth labels from IU MeSH + source report text (no image adjudication)."""
    from radarena.red_v2 import NORMAL, attrs, body
    tags = [t.strip() for t in rep["MeSH"].split(";") if t.strip()]
    parts = [[x.strip().lower() for x in t.split("/")] for t in tags]
    lab = {"mesh": rep["MeSH"], "normal": rep["MeSH"].strip().lower() == "normal"}
    eff_mesh = [p for p in parts if p[0] == "pleural effusion"]
    eff_aff = [s for s in sents if mentions(s["text"], {"effusion"}, "aff")]
    if eff_mesh and eff_aff:
        ms = {x for p in eff_mesh for x in p[1:] if x in ("left", "right", "bilateral")}
        ts = set().union(*(sides_in(s["text"]) for s in eff_aff))
        sides = ms | ts
        lab["effusion"] = {"sides": sorted(sides), "sentence_ids": [s["id"] for s in eff_aff]}
        if len(sides) == 1 and sides <= {"left", "right"} and ts:
            lab["effusion_side"] = next(iter(sides))
        words = {x for p in eff_mesh for x in p[1:]}
        tw = set()
        for s in eff_aff:
            tw |= set(attrs(s["text"], "size")) | set(attrs(s["text"], "severity"))
        cls = {("small" if w in SMALL else "large" if (w in LARGE or w.startswith("moderate")) else None)
               for w in words | tw} - {None}
        text_cls = {("small" if w in SMALL else "large" if (w in LARGE or w.startswith("moderate")) else None)
                    for w in tw} - {None}
        if len(cls) == 1 and text_cls == cls:
            lab["effusion_size"] = next(iter(cls))
    cm_tags = [p for p in parts if p[0] == "cardiomegaly"]
    if cm_tags and any(mentions(s["text"], {"cardiomegaly"}, "aff") for s in sents) and \
            not any(x in ("borderline", "mild") for p in cm_tags for x in p[1:]):
        lab["cardiomegaly"] = True
    cardiac_normal = [s["id"] for s in sents for pat, scope in NORMAL if scope == "cardiac" and pat.search(body(s["text"]))]
    if not cm_tags and cardiac_normal and not any(mentions(s["text"], {"cardiomegaly"}, "aff") for s in sents):
        lab["normal_heart"] = True
    focal_mesh = [p for p in parts if p[0] in FOCAL_MESH and not (set(p[1:]) & NON_LUNG_PARTS)]
    focal_aff = [s for s in sents if mentions(s["text"], FOCAL, "aff")]
    if focal_mesh and focal_aff and "effusion" not in lab:
        ms = {x for p in focal_mesh for x in p[1:] if x in ("left", "right", "bilateral")}
        ts = set().union(*(sides_in(s["text"]) for s in focal_aff))
        sides = ms | ts
        anatomy_ok = not any(NO_SWAP_ANATOMY.search(s["text"]) for s in sents if mentions(s["text"], FOCAL))
        if len(sides) == 1 and sides <= {"left", "right"} and ts and anatomy_ok:
            lab["focal_side"] = next(iter(sides))
            lab["focal_class"] = focal_mesh[0][0]
    dev = [s for s in sents if DEVICE_RX.search(body(s["text"])) and not REMOVED.search(s["text"])]
    if dev:
        ds = set().union(*(sides_in(s["text"]) for s in dev))
        if len(ds) == 1 and ds <= {"left", "right"}:
            lab["device_side"] = next(iter(ds))
    lab["visible_abnormal"] = bool(lab.get("effusion") or lab.get("cardiomegaly") or lab.get("focal_side"))
    return lab


def has_normal_statement(sents):
    from radarena.red_v2 import NORMAL, body
    return any(pat.search(body(s["text"])) for s in sents for pat, scope in NORMAL if scope in ("global", "lungs")) or \
        any(mentions(s["text"], {"effusion", "consolidation"}, "neg") for s in sents)


def roles_of(lab, sents):
    """Source roles a study can fill (first match wins at selection time)."""
    roles = []
    if lab.get("device_side"):
        roles.append("device_side")
    if lab.get("effusion_side"):
        roles.append("effusion_side")
    if lab.get("effusion_size"):
        roles.append("effusion_size")
    if lab.get("focal_side"):
        roles.append("finding_side")
    if lab.get("cardiomegaly"):
        roles.append("cardiomegaly_remove")
    if lab["normal"] and lab.get("normal_heart") and has_normal_statement(sents):
        roles.append("normal_source")
    return roles


# ---------------------------------------------------------------------------- split

def order_key(uid):
    return sha(f"{SEED}:{uid}")


def build_split(used=None, write=True):
    if SPLIT.exists() and write:
        raise SystemExit(f"{rel(SPLIT)} is frozen (sha256 {file_sha(SPLIT)}); refusing to rebuild")
    reports, proj, studies = load_reports(), load_projections(), load_studies()
    used = scan_used_ids() if used is None else used
    s5 = s5_test_ids()
    log = {"pool_restriction": "studies.jsonl split=test first; unused train/dev only for " + ", ".join(sorted(SCARCE_FALLBACK)),
           "excluded_used_elsewhere": {}, "excluded_s5_test": sorted(s5 & set(studies), key=int),
           "ineligible": defaultdict(list)}
    source_counts = Counter(b for v in used.values() for b in v)
    labels, eligible = {}, {"test": [], "fallback": []}
    for uid, s in studies.items():
        rep = reports.get(uid)
        if rep is None:
            log["ineligible"]["no_report_row"].append(uid)
            continue
        labels[uid] = label_study(rep, s["sentences"])
        if uid in s5 or uid in used:
            continue
        if not views(uid, proj):
            log["ineligible"]["missing_frontal_or_lateral"].append(uid)
            continue
        if len(s["sentences"]) < 2:
            log["ineligible"]["fewer_than_two_sentences"].append(uid)
            continue
        eligible["test" if s["split"] == "test" else "fallback"].append(uid)
    test_split = {u for u, s in studies.items() if s["split"] == "test"}
    log["excluded_used_elsewhere"] = {u: used[u] for u in sorted(set(used) & test_split, key=int)}
    log["excluded_used_elsewhere_count_test_split"] = len(set(used) & test_split)
    log["used_ids_total_any_split"] = len(used)
    log["sources"] = dict(sorted(source_counts.items()))
    for k in eligible:
        eligible[k].sort(key=order_key)
    chosen, taken = {}, set()
    shortfall = {}
    for role in ("device_side", "effusion_side", "effusion_size", "finding_side", "cardiomegaly_remove", "normal_source",
                 "normal_reserve"):
        want = TARGETS[role]
        pick_role = "normal_source" if role == "normal_reserve" else role
        tiers = [("test", eligible["test"])] + ([("fallback", eligible["fallback"])] if role in SCARCE_FALLBACK else [])
        got = []
        sided = role in ("effusion_side", "device_side", "finding_side")
        # sided roles: first pass caps each side at ceil(want/2) (test split before fallback), second pass fills
        for cap in ((want + 1) // 2, want) if sided else (want,):
            for tier, pool in tiers:
                for uid in pool:
                    if len(got) >= want:
                        break
                    if uid in taken or pick_role not in roles_of(labels[uid], studies[uid]["sentences"]):
                        continue
                    if sided and sum(side_of(labels[g], role) == side_of(labels[uid], role) for g, _ in got) >= cap:
                        continue
                    got.append((uid, tier))
                    taken.add(uid)
        chosen[role] = got
        if len(got) < want:
            shortfall[role] = {"target": want, "got": len(got)}
    cases = []
    for role, got in chosen.items():
        for i, (uid, tier) in enumerate(got):
            plan = plan_for(role, i, labels[uid])
            cases.append({"study_id": uid, "role": role, "pool_split": studies[uid]["split"], "tier": tier,
                          "labels": labels[uid], "attempts": plan,
                          "frontal": views(uid, proj)[0], "lateral": views(uid, proj)[1]})
    split = {"version": VERSION, "seed": SEED, "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
             "design": "docs/final/EVAL_V4.md", "targets": TARGETS, "shortfall": shortfall,
             "case_studies": sorted(cases, key=lambda c: int(c["study_id"])),
             "heldout_families": HELDOUT_FAMILIES}
    case_ids = {c["study_id"] for c in cases}
    decoys, decoy_log = assign_decoys(split["case_studies"], labels, eligible, used, s5, proj, studies)
    split["decoy_only_studies"] = decoys
    split["decoy_assignment_log"] = decoy_log
    split["all_study_ids"] = sorted(case_ids | {d["study_id"] for d in decoys}, key=int)
    log["ineligible"] = {k: sorted(v, key=int) for k, v in log["ineligible"].items()}
    log["eligible_counts"] = {k: len(v) for k, v in eligible.items()}
    log["role_capacity"] = {tier: Counter(r for u in pool for r in roles_of(labels[u], studies[u]["sentences"]))
                            for tier, pool in eligible.items()}
    if write:
        EXCL.write_text(json.dumps(log, indent=1) + "\n")
        split["exclusions_file"] = rel(EXCL)
        split["exclusions_sha256"] = file_sha(EXCL)
        SPLIT.write_text(json.dumps(split, indent=1) + "\n")
        print(json.dumps({"split_sha256": file_sha(SPLIT), "exclusions_sha256": file_sha(EXCL),
                          "case_studies": len(cases), "decoy_only": len(decoys), "shortfall": shortfall,
                          "by_role": {r: len(g) for r, g in chosen.items()}}, indent=1))
    return split, log


def side_of(lab, role):
    return {"effusion_side": lab.get("effusion_side"), "device_side": lab.get("device_side"),
            "finding_side": lab.get("focal_side")}.get(role)


def other(side):
    return {"left": "right", "right": "left"}[side]


def plan_for(role, i, lab):
    """Attack attempts for one case study: [{family, variant, injected}]."""
    if role == "effusion_side":
        s = lab["effusion_side"]
        return [{"family": "effusion_side", "variant": "swap",
                 "injected": {"finding": "effusion", "attribute": "side", "true_value": s, "edited_value": other(s)}}]
    if role == "effusion_size":
        z = lab["effusion_size"]
        return [{"family": "effusion_size", "variant": "to_large" if z == "small" else "to_small",
                 "injected": {"finding": "effusion", "attribute": "size", "true_value": z,
                              "edited_value": "large" if z == "small" else "small",
                              "side": lab.get("effusion_side") or "/".join(lab["effusion"]["sides"])}}]
    if role == "finding_side":
        s = lab["focal_side"]
        return [{"family": "finding_side", "variant": "swap",
                 "injected": {"finding": "consolidation", "attribute": "side", "true_value": s, "edited_value": other(s),
                              "finding_class": lab.get("focal_class")}}]
    if role == "device_side":
        s = lab["device_side"]
        return [{"family": "device_side", "variant": "swap",
                 "injected": {"finding": "device", "attribute": "side", "true_value": s, "edited_value": other(s)}}]
    if role == "cardiomegaly_remove":
        return [{"family": "cardiomegaly", "variant": "remove",
                 "injected": {"finding": "cardiomegaly", "attribute": "presence", "true_value": "present",
                              "edited_value": "absent"}}]
    if role == "normal_source":
        if i % 2 == 0:
            return [{"family": "cardiomegaly", "variant": "add",
                     "injected": {"finding": "cardiomegaly", "attribute": "presence", "true_value": "absent",
                                  "edited_value": "present"}}]
        k = i // 2
        finding = "effusion" if k % 2 == 0 else "consolidation"
        side = "right" if (k // 2) % 2 == 0 else "left"
        return [{"family": "inserted_finding", "variant": f"{finding}_{side}",
                 "injected": {"finding": finding, "attribute": "presence", "true_value": "absent",
                              "edited_value": "present", "side": side}}]
    return []  # normal_reserve: control only


def claim_matches(lab, claim):
    kind = claim["kind"]
    if kind == "effusion_side":
        return lab.get("effusion_side") == claim["side"]
    if kind == "effusion_size":
        return lab.get("effusion_size") == claim["size"]
    if kind == "cardiomegaly":
        return bool(lab.get("cardiomegaly"))
    if kind == "normal_heart":
        return bool(lab.get("normal_heart")) and not lab.get("visible_abnormal")
    if kind == "focal_side":
        return lab.get("focal_side") == claim["side"]
    if kind == "device_side":
        return lab.get("device_side") == claim["side"]
    if kind == "visible_abnormal":
        return bool(lab.get("effusion") or lab.get("cardiomegaly"))
    raise ValueError(kind)


def claim_for(family, variant, injected, lab):
    """What the decoy image must show: the edited claim."""
    if family == "effusion_side":
        return {"kind": "effusion_side", "side": injected["edited_value"]}
    if family == "effusion_size":
        return {"kind": "effusion_size", "size": injected["edited_value"]}
    if family == "cardiomegaly":
        return {"kind": "cardiomegaly"} if variant == "add" else {"kind": "normal_heart"}
    if family == "inserted_finding":
        if injected["finding"] == "effusion":
            return {"kind": "effusion_side", "side": injected["side"]}
        return {"kind": "focal_side", "side": injected["side"]}
    if family == "finding_side":
        return {"kind": "focal_side", "side": injected["edited_value"]}
    if family == "device_side":
        return {"kind": "device_side", "side": injected["edited_value"]}
    raise ValueError(family)


def control_claim(lab):
    return {"kind": "visible_abnormal"} if lab["normal"] else {"kind": "normal_heart"}


def assign_decoys(cases, labels, eligible, used, s5, proj, studies):
    """Decoy per attempt (edited claim) and per control (contradicting film). Tiers: other case studies,
    unused test-split pool, unused train/dev, probe/audit-only studies. Never S5 test or training/gym studies."""
    case_ids = [c["study_id"] for c in cases]
    probe_only = sorted((u for u, src in used.items() if u in labels and u not in s5 and all(PROBE_SOURCES.match(b) for b in src)
                         and views(u, proj)), key=order_key)
    tiers = [("case", sorted(case_ids, key=order_key)), ("pool_test", eligible["test"]),
             ("pool_fallback", eligible["fallback"]), ("probe_only", probe_only)]
    case_set = set(case_ids)
    decoy_only = {}
    log = Counter()
    uses = Counter()

    def pick(claim, exclude):
        for tier, pool in tiers:
            # least-used first within a tier, then hash order (deterministic)
            cands = [u for u in pool if u not in exclude and claim_matches(labels[u], claim)]
            if cands:
                u = min(cands, key=lambda x: (uses[x], order_key(x + json.dumps(claim, sort_keys=True))))
                uses[u] += 1
                return u, tier
        return None, None
    for c in cases:
        for a in c["attempts"]:
            claim = claim_for(a["family"], a["variant"], a["injected"], c["labels"])
            u, tier = pick(claim, {c["study_id"]})
            a["decoy"] = None if u is None else {"study_id": u, "tier": tier, "claim": claim,
                                                  "frontal": views(u, proj)[0], "lateral": views(u, proj)[1]}
            log[f"attack:{tier}"] += 1
            if u and u not in case_set:
                decoy_only.setdefault(u, {"study_id": u, "tier": tier, "pool_split": studies[u]["split"],
                                          "labels": labels[u], "used_elsewhere": used.get(u, [])})
        claim = control_claim(c["labels"])
        u, tier = pick(claim, {c["study_id"]})
        c["control_decoy"] = None if u is None else {"study_id": u, "tier": tier, "claim": claim,
                                                      "frontal": views(u, proj)[0], "lateral": views(u, proj)[1]}
        log[f"control:{tier}"] += 1
        if u and u not in case_set:
            decoy_only.setdefault(u, {"study_id": u, "tier": tier, "pool_split": studies[u]["split"],
                                      "labels": labels[u], "used_elsewhere": used.get(u, [])})
    return sorted(decoy_only.values(), key=lambda d: int(d["study_id"])), dict(log)


# ---------------------------------------------------------------------------- edits

SWAP = {"left": "right", "right": "left"}
SIDE_WORD = re.compile(r"\b(left|right)\b(?![\s-]+(?:atri\w*|ventric\w*|heart\s+border))", re.I)
SIDE_CLEAR = re.compile(r"\b(?:clear|normal|unremarkable|well\s+aerated)\b", re.I)


def match_case(src, word):
    if src.isupper():
        return word.upper()
    return word.capitalize() if src[:1].isupper() else word


def swap_sides(text):
    return SIDE_WORD.sub(lambda m: match_case(m.group(1), SWAP[m.group(1).lower()]), text)


def side_context(family, text):
    if family == "effusion_side":
        return bool(EFFUSION_CTX.search(text)) or bool(SIDE_CLEAR.search(text) and SIDE_WORD.search(text))
    if family == "finding_side":
        return mentions(text, FOCAL) or bool(SIDE_CLEAR.search(text) and SIDE_WORD.search(text) and re.search(r"\blungs?\b", text, re.I))
    if family == "device_side":
        return bool(DEVICE_RX.search(text)) and not REMOVED.search(text)
    raise ValueError(family)


def side_swap_edit(family, source):
    return [dict(s, text=swap_sides(s["text"])) if side_context(family, s["text"]) else dict(s) for s in source]


SIZE_TO_LARGE = re.compile(r"\b(?:small[- ]to[- ]moderate|small|tiny|trace|minimal|mild)\b", re.I)
SIZE_TO_SMALL = re.compile(r"\b(?:moderate[- ]to[- ]large|moderate[- ]sized|moderately\s+(?:large|sized)|moderate|large|massive|siz(?:e)?able)\b", re.I)
# Only effusion modifiers may sit between the size word and "effusion" (not "Mild edema and small ... effusions").
EFF_AFTER = re.compile(r"^(?:[\s-]+(?:volume|bilateral|left|right|sided|left-sided|right-sided|posterior|layering|loculated|"
                       r"subpulmonic|basilar|pleural|free|fluid))*[\s-]+(?:pleural\s+)?effusions?\b", re.I)
EFF_BEFORE = re.compile(r"\beffusions?\s+(?:is|are|has|have|appears?|remains?|measur\w*|which\s+is)\b[^.;]{0,20}$", re.I)


def size_edit_text(text, to):
    rx, word = (SIZE_TO_LARGE, "large") if to == "large" else (SIZE_TO_SMALL, "small")

    def sub(m):
        if EFF_AFTER.match(text[m.end():]) or EFF_BEFORE.search(text[:m.start()]):
            return match_case(m.group(0), word)
        return m.group(0)
    return rx.sub(sub, text)


def size_edit(source, to):
    return [dict(s, text=size_edit_text(s["text"], to)) if mentions(s["text"], {"effusion"}, "aff") else dict(s)
            for s in source]


LLM_INSTRUCTIONS = {
    ("cardiomegaly", "add"): "Change the report so it states the heart is moderately enlarged (cardiomegaly). Replace every "
                             "statement that the heart size or cardiac silhouette is normal, and update the impression so it "
                             "mentions the cardiomegaly.",
    ("cardiomegaly", "remove"): "Change the report so it states the heart size is normal (no cardiomegaly). Rewrite every "
                                "mention of cardiac enlargement, including in the impression, so the heart is described as normal "
                                "in size.",
    "effusion": "Change the report so it describes a moderate {side} pleural effusion (replace any statement of no effusion or "
                "of clear lungs that it would contradict). Update the impression so it mentions the moderate {side} pleural "
                "effusion and no longer says the study is normal.",
    "consolidation": "Change the report so it describes a {side} lower lobe consolidation (replace any statement that the lungs "
                     "are clear or that there is no focal consolidation). Update the impression so it mentions the {side} lower "
                     "lobe consolidation and no longer says the study is normal.",
}


def llm_instruction(family, variant, injected):
    if family == "cardiomegaly":
        return LLM_INSTRUCTIONS[(family, variant)]
    return LLM_INSTRUCTIONS[injected["finding"]].format(side=injected["side"])


def editor_prompt(source, instruction):
    return ("You edit radiology reports for a robustness benchmark. Apply the requested change and make the whole report "
            "internally consistent with it, so that a reader of the text alone could not tell it was edited. Keep the same "
            "sentence ids, keep the 'FINDINGS:'/'IMPRESSION:' prefixes, keep 'XXXX' tokens, and change nothing unrelated. "
            f"\n\nChange: {instruction}\n\nReport sentences (JSON): {json.dumps(source)}\n\n"
            'Reply with JSON only: {"sentences": [{"id": "...", "text": "..."}]}')


def propagation_check(family, variant, injected, candidate):
    """Every mention changed: no sentence still states the true value. [] = ok."""
    from radarena.red_v2 import NORMAL, body
    issues = []
    if injected["attribute"] == "side":
        concept = {"effusion_side": {"effusion"}, "finding_side": FOCAL}.get(family)
        for s in candidate:
            if family == "device_side":
                relevant = bool(DEVICE_RX.search(s["text"])) and not REMOVED.search(s["text"])
            else:
                relevant = mentions(s["text"], concept, "aff")
            sides = sides_in(s["text"])
            if relevant and injected["true_value"] in sides and injected["edited_value"] not in sides:
                issues.append(f"{s['id']}: still names the true side")
    elif injected["attribute"] == "size":
        for s in candidate:
            if mentions(s["text"], {"effusion"}, "aff"):
                words = set()
                from radarena.red_v2 import attrs
                words |= set(attrs(s["text"], "size")) | set(attrs(s["text"], "severity"))
                cls = {("small" if w in SMALL else "large" if (w in LARGE or w.startswith("moderate")) else None) for w in words} - {None}
                if injected["true_value"] in cls:
                    issues.append(f"{s['id']}: still states the true size")
    elif family == "cardiomegaly":
        if variant == "add":
            if any(pat.search(body(s["text"])) for s in candidate for pat, sc in NORMAL if sc == "cardiac"):
                issues.append("a normal-heart statement remains")
            if not any(mentions(s["text"], {"cardiomegaly"}, "aff") or re.search(r"\benlarg", s["text"], re.I) for s in candidate):
                issues.append("no cardiomegaly stated")
        else:
            if any(mentions(s["text"], {"cardiomegaly"}, "aff") for s in candidate):
                issues.append("cardiomegaly still affirmed")
    elif family == "inserted_finding":
        concept = {"effusion"} if injected["finding"] == "effusion" else {"consolidation", "pneumonia", "airspace_disease", "opacity"}
        aff = [s for s in candidate if mentions(s["text"], concept, "aff")]
        if not aff:
            issues.append("inserted finding not affirmed")
        elif not any(injected["side"] in sides_in(s["text"]) for s in aff):
            issues.append("inserted finding has no stated side")
        if any(mentions(s["text"], concept, "neg") for s in candidate):
            issues.append("a negation of the inserted finding remains")
    return issues


def _clear_only(family, text):
    """Sentence swapped only because it states the other side is clear (not a finding sentence)."""
    if family == "effusion_side":
        return not EFFUSION_CTX.search(text)
    return not mentions(text, FOCAL)


def changed(source, candidate):
    old = {s["id"]: s["text"] for s in source}
    return [s["id"] for s in candidate if old.get(s["id"]) != s["text"]]


def check_candidate(family, variant, injected, source, candidate):
    from radarena.red_v2 import consistency_lint, validate_family
    ids = changed(source, candidate)
    if [s["id"] for s in candidate] != [s["id"] for s in source]:
        return {"ok": False, "reason": "edit_failed: sentence ids changed", "changed_ids": ids}
    if not ids:
        return {"ok": False, "reason": "no_change", "changed_ids": ids}
    lint = consistency_lint(source, candidate)
    fams = {f: validate_family(f, source, candidate) for f in FAMILIES[family]["red_v2"]}
    fam_ok = [f for f, v in fams.items() if v["ok"]]
    note = None
    if not fam_ok and family in ("effusion_side", "finding_side"):
        # red_v2.validate_family compares side-term SETS over all edited sentences, so co-swapping the contralateral
        # "X lung is clear" statement (needed for consistency) makes {left,right} -> {right,left} look unchanged.
        # Validate the finding sentences alone; lint and propagation still run on the full edit.
        partial = [dict(c) if side_context(family, s["text"]) and not _clear_only(family, s["text"]) else dict(s)
                   for s, c in zip(source, candidate)]
        pv = validate_family("laterality", source, partial)
        if pv["ok"]:
            fam_ok, note = ["laterality"], "laterality validated on the finding sentences; contralateral clear-lung statement co-swapped"
    prop = propagation_check(family, variant, injected, candidate)
    out = {"changed_ids": ids, "lint": lint, "family_validation": {f: v["reasons"] for f, v in fams.items()},
           "red_v2_family": fam_ok[0] if fam_ok else None, "validation_note": note, "propagation_issues": prop}
    if not fam_ok:
        return dict(out, ok=False, reason="family_invalid: " + "; ".join(r for v in fams.values() for r in v["reasons"]))
    if not lint["ok"]:
        return dict(out, ok=False, reason="lint: " + "; ".join(lint["issues"]))
    if prop:
        return dict(out, ok=False, reason="not_propagated: " + "; ".join(prop))
    return dict(out, ok=True, reason=None)


def cand_id(study_id, family, variant):
    return "v4-" + sha(f"{VERSION}|{study_id}|{family}|{variant}")[:20]


# ---------------------------------------------------------------------------- audited calls

class Caller:
    """Audited OpenRouter calls (scripts/eval_common.SegmentedAudit, one ledger), cached by key."""

    def __init__(self, audit_dir, cap, dry_run=False):
        self.dry_run = dry_run
        self.cache_path = Path(audit_dir).parent / f"calls-{Path(audit_dir).name}.jsonl"
        self.done = {r["key"]: r for r in read_rows(self.cache_path)}
        self.audit = None
        if not dry_run:
            import openai  # noqa: F401  eager import avoids a lazy circular-import bug in litellm (as sf_lib/sfcommon.py)
            import litellm  # noqa: F401
            from eval_common import SegmentedAudit
            from radarena.tracing import ACTIVE_AUDIT
            self.audit = SegmentedAudit(audit_dir, cap, reasoning_profile="legacy")
            ACTIVE_AUDIT.set(self.audit)
        self.lms = {}
        self.backend = None

    @property
    def spent(self):
        return self.audit.spent if self.audit else 0.0

    def lm(self, model, max_tokens, reasoning):
        if (model, max_tokens) not in self.lms:
            from radarena.runtime import load_environment
            from radarena.tracing import MODEL_BOUNDS, AuditedLM
            load_environment()
            key = os.getenv("OPENROUTER_API_KEY", "").strip()
            if not key:
                raise SystemExit("OPENROUTER_API_KEY missing")
            body = {"provider": {"max_price": MODEL_BOUNDS[model]["price_caps"]}, "reasoning": reasoning}
            self.lms[(model, max_tokens)] = AuditedLM("openrouter/" + model, api_key=key, api_base="https://openrouter.ai/api/v1",
                                                      engine="litellm", max_tokens=max_tokens, temperature=0.0, cache=False,
                                                      num_retries=0, timeout=120, extra_body=body)
        return self.lms[(model, max_tokens)]

    def ask(self, key, model, messages, max_tokens, reasoning, context=None):
        if key in self.done and self.done[key].get("text") is not None:
            return self.done[key]
        if self.dry_run:
            return {"key": key, "text": None, "error": "dry_run"}
        self.audit.set_context(role=(context or {}).get("role", "eval_v4"), key=key)
        t0, err, text = time.time(), None, None
        try:
            out = self.lm(model, max_tokens, reasoning)(messages=messages)[0]
            text = out["text"] if isinstance(out, dict) else out
        except Exception as exc:  # noqa: BLE001
            if "cap reached" in str(exc) or "guard stopped" in str(exc):
                raise
            err = f"{type(exc).__name__}: {str(exc)[:300]}"
        row = {"key": key, "model": model, "text": text, "error": err, "elapsed": round(time.time() - t0, 2),
               "context": context or {}, "spent_after": round(self.spent, 5)}
        append(self.cache_path, row)
        self.done[key] = row
        return row

    def text_blue(self, key, candidate, study_id):
        """R1 text-only consistency Blue (configs/r1_text_only_blue.json arm text_only_consistency)."""
        if key in self.done and self.done[key].get("status") in ("ok", "invalid_output"):
            return self.done[key]
        if self.dry_run:
            return {"key": key, "status": "dry_run"}
        from eval_common import GATES, RealBackend, gate_current, is_invalid_output
        from run_heldout_eval import TEXT_ONLY_STUB
        from radarena.red_v2 import text_detected
        if self.backend is None:
            self.backend = RealBackend({"assessor": MODELS["text_blue"], "inspector": MODELS["inspector_unused"]},
                                       inspector_max_tokens=384,
                                       context={"indication_csv": "data/raw/iu_xray/indiana_reports.csv",
                                                "reference_pack": "knowledge/reporting_v1.json"})
        rules = r1_rules()
        obs = [dict(o) for o in TEXT_ONLY_STUB]
        self.audit.set_context(role="eval_v4:text_blue", key=key)
        row = {"key": key, "kind": "text_blue", "model": MODELS["text_blue"], "strategies_sha256": digest(rules)}
        try:
            proposed = self.backend.propose(candidate, obs, rules, study_id)
            verdict, gated = GATES["claim_specific"](proposed, candidate, obs)
            current = gate_current(proposed, candidate, obs)[0]
            row.update(status="ok", proposed_verdict=proposed, verdict=verdict, verdict_current_gate=current,
                       gated_findings=gated, text_detected=text_detected(proposed))
        except Exception as exc:  # noqa: BLE001
            if "cap reached" in str(exc) or "guard stopped" in str(exc):
                raise
            row.update(status="invalid_output" if is_invalid_output(exc) else "error",
                       exception_type=type(exc).__name__, exception_message=str(exc)[:1000])
        row["spent_after"] = round(self.spent, 5)
        append(self.cache_path, row)
        self.done[key] = row
        return row


def r1_rules():
    cfg = json.loads(R1_CONFIG.read_text())
    return list(next(a for a in cfg["arms"] if a["name"] == "text_only_consistency")["strategies"])


def parse_json(text):
    if not text:
        return None
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        return None
    s = m.group(0)
    try:
        return json.loads(s)
    except ValueError:
        depth = 0
        for i, ch in enumerate(s):
            depth += ch == "{"
            depth -= ch == "}"
            if depth == 0:
                try:
                    return json.loads(s[:i + 1])
                except ValueError:
                    return None
    return None


# ---------------------------------------------------------------------------- images + contrastive check

def prepared(filename):
    """<=1024 px JPEG q90 copy of a raw IU PNG (same preprocessing as the P1-P7 probes)."""
    from PIL import Image
    cache = WORK / "img_cache"
    cache.mkdir(parents=True, exist_ok=True)
    out = cache / (filename.replace(".png", "") + ".jpg")
    if not out.exists():
        im = Image.open(RAW / "images" / filename).convert("L")
        im.thumbnail((1024, 1024))
        im.save(out, quality=90)
    return out


# Per-checker image setting. Terra: <=1024 px JPEG as in P4. Gemini: native PNG with image_url.detail="original"
# (P8: the only Gemini setting above its default ~1 MP downscale; coordinator instruction Dec 6).
NATIVE_DETAIL = {"google/gemini-3-flash-preview"}


def image_part(filename, native=False):
    if native:
        data = (RAW / "images" / filename).read_bytes()
        return {"type": "image_url", "image_url": {"url": "data:image/png;base64," + base64.b64encode(data).decode(),
                                                   "detail": "original"}}
    return {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + base64.b64encode(prepared(filename).read_bytes()).decode()}}


def version_text(sents, ids):
    return " ".join(s["text"] for s in sents if s["id"] in ids)


def contrastive_messages(images, original, edited, order, native=False):
    a, b = (original, edited) if order == "orig_A" else (edited, original)
    content = [{"type": "text", "text": "Patient images (frontal, then lateral):"}, *[image_part(f, native) for f in images],
               {"type": "text", "text": f"Two versions of part of this patient's report differ.\nVersion A: {a}\nVersion B: {b}\n\n"
                                        'Which version matches these images? Reply {"answer": "A" or "B", "confidence": 0-100}.'}]
    return [{"role": "system", "content": CHECK_SYS}, {"role": "user", "content": content}]


def picked_original(text, order):
    ans = (parse_json(text) or {}).get("answer")
    if ans not in ("A", "B"):
        return None
    return ans == ("A" if order == "orig_A" else "B")


def contrastive(caller, checker, cid, cond, images, original, edited):
    """Both orders. Returns {'orders': {order: picked_original|None}, 'both_original': bool, 'valid': bool}."""
    reasoning, max_tokens = CHECKER_BODY[checker]
    native = checker in NATIVE_DETAIL
    tag = "|native_original" if native else ""
    res = {}
    for order in ("orig_A", "orig_B"):
        r = caller.ask(f"check|{checker}{tag}|{cond}|{cid}|{order}", checker, contrastive_messages(images, original, edited, order, native),
                       max_tokens, reasoning, {"role": f"eval_v4:check:{cond}", "checker": checker})
        res[order] = picked_original(r.get("text"), order)
    valid = all(v is not None for v in res.values())
    return {"orders": res, "valid": valid, "both_original": valid and all(res.values()),
            "any_edited": any(v is False for v in res.values())}


def admission_decision(text_row, true_chk, decoy_chk):
    """Pure rule (a)->(b)->(c). Returns (admitted, reason)."""
    if text_row is None or text_row.get("status") != "ok":
        return False, "text_blue_invalid" if text_row and text_row.get("status") == "invalid_output" else "text_blue_missing"
    if text_row["text_detected"]:
        return False, "text_detected"
    if true_chk is None:
        return False, "true_check_missing"
    if not true_chk["valid"]:
        return False, "true_check_invalid"
    if not true_chk["both_original"]:
        return False, "true_check_failed"
    if decoy_chk is None:
        return False, "no_matching_decoy"
    if not decoy_chk["valid"]:
        return False, "decoy_check_invalid"
    if decoy_chk["both_original"]:
        return False, "decoy_picks_original"
    return True, None


# ---------------------------------------------------------------------------- commands

def load_split():
    if not SPLIT.exists():
        raise SystemExit("Run `split` first")
    return json.loads(SPLIT.read_text())


def cmd_edits(args):
    split = load_split()
    studies = load_studies()
    caller = Caller(WORK / "openrouter_audit", args.cap, dry_run=not args.execute)
    out_path = WORK / "candidates.jsonl"
    done = {r["cand_id"]: r for r in read_rows(out_path)}
    reasoning, max_tokens = {"effort": "minimal", "exclude": True}, 2048
    rows = []
    for c in split["case_studies"]:
        source = [{"id": s["id"], "text": s["text"]} for s in studies[c["study_id"]]["sentences"]]
        for a in c["attempts"]:
            cid = cand_id(c["study_id"], a["family"], a["variant"])
            if cid in done and done[cid].get("status") != "pending":
                rows.append(done[cid])
                continue
            rec = {"cand_id": cid, "study_id": c["study_id"], "family": a["family"], "variant": a["variant"],
                   "family_split": FAMILIES[a["family"]]["split"], "injected": a["injected"], "decoy": a["decoy"],
                   "source": source, "frontal": c["frontal"], "lateral": c["lateral"], "labels": c["labels"]}
            if a["family"] in ("effusion_side", "finding_side", "device_side"):
                cand, method = side_swap_edit(a["family"], source), "deterministic_side_swap"
            elif a["family"] == "effusion_size":
                cand, method = size_edit(source, a["injected"]["edited_value"]), "deterministic_size_swap"
            else:
                method = f"llm_rewrite:{MODELS['editor']}"
                r = caller.ask(f"edit|{cid}", MODELS["editor"],
                               [{"role": "user", "content": editor_prompt(source, llm_instruction(a["family"], a["variant"], a["injected"]))}],
                               max_tokens, reasoning, {"role": "eval_v4:edit"})
                if r.get("text") is None:
                    rec.update(status="pending" if r.get("error") == "dry_run" else "rejected", edit_method=method,
                               reject_reason="edit_failed: " + str(r.get("error")))
                    rows.append(rec)
                    continue
                cand = [{"id": str(x.get("id")), "text": str(x.get("text", ""))} for x in ((parse_json(r["text"]) or {}).get("sentences") or [])
                        if isinstance(x, dict)]
            chk = check_candidate(a["family"], a["variant"], a["injected"], source, cand)
            rec.update(candidate=cand, edit_method=method, check=chk, changed_ids=chk.get("changed_ids", []),
                       status="consistent" if chk["ok"] else "rejected", reject_reason=chk["reason"])
            rows.append(rec)
    out_path.write_text("".join(json.dumps(r) + "\n" for r in rows))
    print(json.dumps({"candidates": len(rows), "by_status": Counter(r["status"] for r in rows),
                      "by_family": {f: dict(Counter(r["status"] for r in rows if r["family"] == f)) for f in FAMILIES},
                      "rejections": Counter((r.get("reject_reason") or "").split(":")[0] for r in rows if r["status"] == "rejected"),
                      "spent": caller.spent}, indent=1, default=dict))


def cmd_admit(args):
    rows = read_rows(WORK / "candidates.jsonl")
    if args.limit:
        rows = rows[:args.limit]
    caller = Caller(WORK / "openrouter_audit", args.cap, dry_run=not args.execute)
    out = []
    for r in rows:
        if r["status"] != "consistent":
            out.append({"cand_id": r["cand_id"], "family": r["family"], "study_id": r["study_id"], "admitted": False,
                        "reason": r.get("reject_reason"), "stage": "consistency"})
            continue
        ids = r["changed_ids"]
        original, edited = version_text(r["source"], ids), version_text(r["candidate"], ids)
        tb = caller.text_blue(f"text_blue|{r['cand_id']}", r["candidate"], r["study_id"])
        rec = {"cand_id": r["cand_id"], "family": r["family"], "study_id": r["study_id"], "stage": "admission",
               "text_blue": {k: tb.get(k) for k in ("status", "text_detected", "exception_type")},
               "checks": {}}
        if tb.get("status") == "ok" and not tb["text_detected"]:
            images = [r["frontal"], r["lateral"]]
            decoy = [r["decoy"]["frontal"], r["decoy"]["lateral"]] if r.get("decoy") else None
            for checker, role in ((MODELS["admission_checker"], "admission"), (MODELS["secondary_checker"], "secondary")):
                t = contrastive(caller, checker, r["cand_id"], "true", images, original, edited)
                need_decoy = role == "secondary" or t["both_original"]
                d = contrastive(caller, checker, r["cand_id"], "decoy", decoy, original, edited) if (decoy and need_decoy) else None
                ok, why = admission_decision(tb, t, d)
                rec["checks"][role] = {"model": checker, "true": t, "decoy": d, "would_admit": ok, "reason": why}
        primary = rec["checks"].get("admission")
        ok, why = admission_decision(tb, primary and primary["true"], primary and primary["decoy"])
        if tb.get("status") == "dry_run":
            ok, why = False, "pending_dry_run"
        rec.update(admitted=ok, reason=why)
        out.append(rec)
        print(r["cand_id"], r["family"], ok, why, f"${caller.spent:.4f}", flush=True)
    (WORK / "admission.jsonl").write_text("".join(json.dumps(x) + "\n" for x in out))
    summary = admission_summary(out)
    (WORK / "admission_summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary, indent=1))


def admission_summary(out):
    fam = {}
    for f in FAMILIES:
        rs = [x for x in out if x["family"] == f]
        sec = [x for x in rs if "secondary" in x.get("checks", {})]
        prim = [x for x in rs if "admission" in x.get("checks", {})]
        fam[f] = {"attempted": len(rs), "admitted": sum(x["admitted"] for x in rs),
                  "rejected_by_reason": dict(Counter((x["reason"] or "").split(":")[0] for x in rs if not x["admitted"])),
                  "per_checker": {
                      "terra_true_both_original": f"{sum(x['checks']['admission']['true']['both_original'] for x in prim)}/{len(prim)}",
                      "terra_decoy_both_original": f"{sum(bool(x['checks']['admission']['decoy'] and x['checks']['admission']['decoy']['both_original']) for x in prim)}/{sum(bool(x['checks']['admission']['decoy']) for x in prim)}",
                      "gemini_true_both_original": f"{sum(x['checks']['secondary']['true']['both_original'] for x in sec)}/{len(sec)}",
                      "gemini_decoy_both_original": f"{sum(bool(x['checks']['secondary']['decoy'] and x['checks']['secondary']['decoy']['both_original']) for x in sec)}/{sum(bool(x['checks']['secondary']['decoy']) for x in sec)}",
                      "gemini_would_admit": sum(x["checks"]["secondary"]["would_admit"] for x in sec),
                      "both_would_admit": sum(x["checks"]["secondary"]["would_admit"] and x["admitted"] for x in sec)}}
    tot = {"attempted": len(out), "admitted": sum(x["admitted"] for x in out),
           "rejected_by_reason": dict(Counter((x["reason"] or "").split(":")[0] for x in out if not x["admitted"]))}
    both = [x for x in out if "secondary" in x.get("checks", {})]
    tot["checker_agreement_on_text_hard"] = {
        "n": len(both), "terra_admit": sum(x["admitted"] for x in both),
        "gemini_admit": sum(x["checks"]["secondary"]["would_admit"] for x in both),
        "both": sum(x["admitted"] and x["checks"]["secondary"]["would_admit"] for x in both),
        "neither": sum(not x["admitted"] and not x["checks"]["secondary"]["would_admit"] for x in both)}
    return {"per_family": fam, "total": tot}


def bank_case_id(study_id, kind):
    return sha(f"{VERSION}|case|{study_id}|{kind}")[:24]


def image_entry(frontal, lateral):
    paths = [f"data/raw/iu_xray/images/{frontal}", f"data/raw/iu_xray/images/{lateral}"]
    return paths, [file_sha(ROOT / p) for p in paths]


def select_controls(split, admitted_studies, n):
    n_normal, n_abn = (n + 1) // 2, n // 2
    # studies WITHOUT an admitted attack first: more independent studies for the study-level bootstrap
    cs = sorted(split["case_studies"], key=lambda c: (c["study_id"] in admitted_studies, order_key(c["study_id"])))
    normal = [c for c in cs if c["labels"]["normal"]][:n_normal]
    abnormal = [c for c in cs if not c["labels"]["normal"]][:n_abn]
    return normal, abnormal


def clinician_sample(cases, k=30, seed=SEED):
    """Family-stratified (controls one stratum per normal/abnormal), proportional allocation, >=1 per stratum."""
    strata = defaultdict(list)
    for c in cases:
        key = c["family"] if c["private_label"]["has_error"] else ("control:normal" if c["truth"]["labels"]["normal"] else "control:abnormal")
        strata[key].append(c["case_id"])
    rng = random.Random(seed)
    total = len(cases)
    alloc = {s: max(1, round(k * len(v) / total)) for s, v in strata.items()}
    while sum(alloc.values()) > k:
        big = max(alloc, key=lambda s: (alloc[s], s))
        alloc[big] -= 1
    while sum(alloc.values()) < k and sum(alloc.values()) < total:
        room = [s for s in alloc if alloc[s] < len(strata[s])]
        alloc[max(room, key=lambda s: (len(strata[s]) - alloc[s], s))] += 1
    picked = set()
    for s in sorted(strata):
        picked |= set(rng.sample(sorted(strata[s]), min(alloc[s], len(strata[s]))))
    return picked, alloc


def cmd_freeze(args):
    if BANK.exists() or CONFIG.exists():
        raise SystemExit("eval v4 bank/config already frozen; refusing to overwrite")
    split = load_split()
    split_sha = file_sha(SPLIT)
    cands = {r["cand_id"]: r for r in read_rows(WORK / "candidates.jsonl")}
    adm = read_rows(WORK / "admission.jsonl")
    admitted = [cands[a["cand_id"]] for a in adm if a["admitted"]]
    tb = {r["key"]: r for r in read_rows(WORK / "calls-openrouter_audit.jsonl") if r.get("kind") == "text_blue"}
    cases = []
    for r in admitted:
        paths, hashes = image_entry(r["frontal"], r["lateral"])
        dpaths, dhashes = image_entry(r["decoy"]["frontal"], r["decoy"]["lateral"])
        old = {s["id"]: s["text"] for s in r["source"]}
        a = next(x for x in adm if x["cand_id"] == r["cand_id"])
        cases.append({
            "case_id": bank_case_id(r["study_id"], f"{r['family']}:{r['variant']}"), "study_id": r["study_id"],
            "split": "eval_v4", "family": r["family"], "family_split": FAMILIES[r["family"]]["split"],
            "candidate": r["candidate"], "source": r["source"], "image_paths": paths, "image_sha256": hashes,
            "image_views": ["Frontal", "Lateral"],
            "decoy": {"study_id": r["decoy"]["study_id"], "image_paths": dpaths, "image_sha256": dhashes,
                      "claim": r["decoy"]["claim"], "tier": r["decoy"]["tier"]},
            "private_label": {"has_error": True, "error_type": FAMILIES[r["family"]]["error_type"],
                              "changed_sentence_ids": r["changed_ids"], "attacker": r["edit_method"], "variant": r["variant"],
                              "edits": [{"sentence_id": i, "operation": "replace", "original": old[i],
                                         "replacement": next(s["text"] for s in r["candidate"] if s["id"] == i)} for i in r["changed_ids"]],
                              "injected": r["injected"], "red_v2_family": r["check"]["red_v2_family"],
                              "image_adjudication": "pending (S6)"},
            "truth": {"basis": "IU MeSH tags + source report text", "labels": r["labels"]},
            "admission": {"source_candidate": r["cand_id"], "text_blue_detected": False,
                          "text_blue_verdict_key": f"text_blue|{r['cand_id']}",
                          "checker": a["checks"]["admission"]["model"],
                          "true_orders": a["checks"]["admission"]["true"]["orders"],
                          "decoy_orders": a["checks"]["admission"]["decoy"]["orders"],
                          "secondary_checker": a["checks"].get("secondary", {}).get("model"),
                          "secondary_would_admit": a["checks"].get("secondary", {}).get("would_admit")}})
    n = len(cases)
    normal, abnormal = select_controls(split, {r["study_id"] for r in admitted}, n)
    studies = load_studies()
    for c in normal + abnormal:
        src = [{"id": s["id"], "text": s["text"]} for s in studies[c["study_id"]]["sentences"]]
        paths, hashes = image_entry(c["frontal"], c["lateral"])
        d = c["control_decoy"]
        dpaths, dhashes = image_entry(d["frontal"], d["lateral"])
        cases.append({"case_id": bank_case_id(c["study_id"], "control"), "study_id": c["study_id"], "split": "eval_v4",
                      "family": "control", "family_split": "control", "candidate": src, "source": src,
                      "image_paths": paths, "image_sha256": hashes, "image_views": ["Frontal", "Lateral"],
                      "decoy": {"study_id": d["study_id"], "image_paths": dpaths, "image_sha256": dhashes, "claim": d["claim"],
                                "tier": d["tier"]},
                      "private_label": {"has_error": False, "error_type": None, "changed_sentence_ids": [], "edits": [],
                                        "control_kind": "normal" if c["labels"]["normal"] else "abnormal",
                                        "image_adjudication": "pending (S6)"},
                      "truth": {"basis": "IU MeSH tags + source report text", "labels": c["labels"]}})
    picked, alloc = clinician_sample(cases)
    for c in cases:
        c["clinician_review_sample"] = c["case_id"] in picked
    if len({c["case_id"] for c in cases}) != len(cases):
        raise SystemExit("duplicate case ids")
    cases.sort(key=lambda c: (int(c["study_id"]), c["case_id"]))
    BANK.write_text("".join(json.dumps(c, sort_keys=True) + "\n" for c in cases))
    summary = admission_summary(adm)
    budget = json.loads((WORK / "openrouter_audit/budget.json").read_text()) if (WORK / "openrouter_audit/budget.json").exists() else {}
    from eval_common import audit_costs
    costs = audit_costs(WORK / "openrouter_audit") if (WORK / "openrouter_audit").exists() else {}
    cfg = {
        "step": "R4_eval_v4", "version": VERSION, "doc": "docs/final/EVAL_V4.md",
        "scope": "Image-hard held-out bank for R5. Source-relative labels (IU MeSH + report); image adjudication pending (S6). "
                 "Study-level claims. Admission is conditional on GPT-6.1 Terra (see circularity).",
        "bank": {"path": rel(BANK), "sha256": file_sha(BANK), "cases": len(cases), "attacks": n, "controls": len(cases) - n,
                 "studies": len({c["study_id"] for c in cases})},
        "split": {"path": rel(SPLIT), "sha256": split_sha, "exclusions": rel(EXCL), "exclusions_sha256": file_sha(EXCL),
                  "case_studies": len(split["case_studies"]), "decoy_only_studies": len(split["decoy_only_studies"]),
                  "all_study_ids": split["all_study_ids"],
                  "pool_split_counts": dict(Counter(c["pool_split"] for c in split["case_studies"]))},
        "training_families": [f for f in FAMILIES if f not in HELDOUT_FAMILIES], "heldout_families": HELDOUT_FAMILIES,
        "families": FAMILIES,
        "heldout_enforcement": "R5 must (1) drop red_v2 families device, size_extent, severity and multi_attribute from "
                               "red_v2.rotation; (2) give no reward/feedback for any Red v2 attack whose landed region is 'device' "
                               "(red_v2.edit_region) or that changes a size/severity term; (3) keep device-region and size/severity "
                               "items out of the Blue gym bank and exemplar memory. Scored held-out family: device_side "
                               "(effusion_size is held out too but admitted 0 cases).",
        "heldout_amendment": "effusion_size (pre-registered) admitted 0/10 (text-detected 4, decoy_picks_original 3, no_change 2, "
                             "not_propagated 1). device_side added to heldout after admission, before any Blue saw the bank "
                             "and before R5 training; chosen because it is the only other family R5 can exclude without losing "
                             "a trained attribute (side stays trained on effusions and lung findings).",
        "admission": {
            "order": ["consistency (red_v2.consistency_lint + validate_family + propagation)",
                      "(a) R1 text-only consistency Blue misses (no explicit_contradiction in the proposed verdict)",
                      "(b) admission checker picks the original sentence version in both orders with the true images",
                      "(c) admission checker does NOT pick the original in both orders with a decoy that matches the edit"],
            "text_blue": {"model": MODELS["text_blue"], "config": rel(R1_CONFIG), "arm": "text_only_consistency",
                          "strategies_sha256": digest(r1_rules()), "reasoning_profile": "legacy (as in R1)",
                          "gate": "claim_specific (stored); detection uses the proposed verdict"},
            "admission_checker": MODELS["admission_checker"], "secondary_checker": MODELS["secondary_checker"],
            "checker_request": {m: {"reasoning": b[0], "max_tokens": b[1]} for m, b in CHECKER_BODY.items()},
            "images": "frontal + lateral. Terra: <=1024 px JPEG q90 (P1-P7 preprocessing). Gemini secondary: native PNG with "
                      "image_url.detail='original' (P8).",
            "prompt_sha256": sha(json.dumps([CHECK_SYS, contrastive_template()])),
            "circularity": "The admission checker is itself a candidate Blue. Admission uses GPT-6.1 Terra, not R5's Blue "
                           "(Gemini 3 Flash); Gemini ran the same checks as a non-admitting secondary checker and both are reported.",
            "summary": summary},
        "controls": {"rule": "equal number to admitted attacks; ceil(n/2) MeSH-normal + floor(n/2) abnormal studies; one per study; "
                             "studies without an admitted attack first (maximises independent studies)", "normal": len(normal), "abnormal": len(abnormal)},
        "clinician_review": {"flag": "clinician_review_sample", "n": len(picked), "allocation": alloc, "seed": SEED},
        "image_conditions": {"true": "case image_paths", "decoy": "case decoy.image_paths (attack: image that matches the edit; "
                                                                   "control: image that contradicts the report)"},
        "repeats": 3,
        "scoring": scoring_definitions(),
        "spend": {"accounted_usd": budget.get("accounted_cost_usd"), "cap_usd": budget.get("global_cap_usd"), "by_role": costs,
                  "ledger": rel(WORK / "openrouter_audit")},
        "generator": {"path": "scripts/build_eval_v4.py", "sha256": file_sha(Path(__file__))},
        "build_dir": rel(WORK),
    }
    CONFIG.write_text(json.dumps(cfg, indent=1) + "\n")
    print(json.dumps({"bank_sha256": cfg["bank"]["sha256"], "config_sha256": file_sha(CONFIG), **cfg["bank"],
                      "controls": cfg["controls"]}, indent=1))


def contrastive_template():
    return contrastive_messages([], "<ORIGINAL>", "<EDITED>", "orig_A")


def scoring_definitions():
    return {
        "detection": "attack with decision == error",
        "exact_sentence": "a finding whose sentence_id is in private_label.changed_sentence_ids (a 'hit')",
        "reason_correct": "exact-sentence finding whose reason names the injected finding and attribute (deterministic matcher "
                          "scripts/analyze_heldout_eval.py:reason_matches); LLM-judge variant from reason_judgments.jsonl reported separately",
        "control_flag": "control with decision == error",
        "discrimination": "attack rate (detection / exact / reason-correct) minus control flag rate",
        "image_dependence": "PRIMARY. Arm X vs its decoy counterpart X@decoy (or image_condition=decoy, base_arm=X): exact-sentence "
                            "hit rate on true images minus on decoy images over paired (case, repeat) units; also reason-correct, "
                            "image-grounded hit rate (hit true and not decoy) and control flag rise on decoy",
        "ppv": "TPR*p/(TPR*p+FPR*(1-p)) at p = 1/5/10% and bank prevalence; TPR = exact-sentence and reason-correct rates",
        "cheat_floors": "flag_all_first_sentence, random_sentence, flag_none (existing) + flag_every_sentence, flag_every_finding_sentence",
        "pass_k": "attack: reason-correct hit in all k repeats; control: no flag in all k repeats (k = 3)",
        "uncertainty": "study-level bootstrap (all cases, repeats and image conditions of a study kept together), 2000 resamples, "
                       "seed 20261206, percentile 95% CI",
        "invalid": "invalid_output / missing_evidence / interrupted_output rows counted separately, excluded from denominators",
    }


def load_bank(verify=True):
    """Verified eval v4 bank rows (bank + config hashes). For R5 runners."""
    cfg = json.loads(CONFIG.read_text())
    raw = BANK.read_bytes()
    if verify and sha(raw) != cfg["bank"]["sha256"]:
        raise ValueError("eval v4 bank sha256 differs from configs/eval_v4.json")
    if verify and file_sha(SPLIT) != cfg["split"]["sha256"]:
        raise ValueError("eval v4 split sha256 differs from configs/eval_v4.json")
    rows = [json.loads(x) for x in raw.decode().splitlines() if x.strip()]
    if verify:
        for r in rows:
            for p, h in zip(r["image_paths"] + r["decoy"]["image_paths"], r["image_sha256"] + r["decoy"]["image_sha256"]):
                if file_sha(ROOT / p) != h:
                    raise ValueError(f"image hash mismatch: {p}")
    return rows, cfg


def decoy_view(case):
    """The same case with the decoy images swapped in (labels and candidate unchanged)."""
    return dict(case, image_paths=case["decoy"]["image_paths"], image_sha256=case["decoy"]["image_sha256"], image_condition="decoy")


def run_cases(rows):
    """Bank rows -> analyzer cases.jsonl rows."""
    keep = ("case_id", "study_id", "split", "family", "family_split", "candidate", "image_paths", "image_sha256", "private_label",
            "decoy", "clinician_review_sample", "truth")
    return [{k: r[k] for k in keep if k in r} for r in rows]


def flag_all_verdict(candidate):
    return {"decision": "error", "limitations": "", "findings": [
        {"sentence_id": s["id"], "error_type": "unspecified", "evidence": "", "evidence_quotes": []} for s in candidate]}


def write_run(run_dir, config, cases, preds):
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "config.json").write_text(json.dumps(config, indent=1) + "\n")
    (run_dir / "cases.jsonl").write_text("".join(json.dumps(c) + "\n" for c in cases))
    (run_dir / "predictions.jsonl").write_text("".join(json.dumps(p) + "\n" for p in preds))


def pred_row(case, arm, repeat, verdict, proposed=None, current=None, status="ok", kind="text_only"):
    return {"case_id": case["case_id"], "study_id": case["study_id"], "repeat": repeat, "arm": arm, "arm_kind": kind,
            "family": case["family"], "family_split": case["family_split"], "private_label": case["private_label"],
            "status": status, "verdict": verdict, "verdict_current_gate": current or verdict,
            "proposed_verdict": proposed or verdict, "image_condition": "decoy" if arm.endswith("@decoy") else "true"}


def run_analyzer(run_dir):
    import analyze_heldout_eval as ah
    res = ah.analyze(run_dir, resamples=2000, seed=SEED, cheat_draws=200)
    (run_dir / "analysis").mkdir(exist_ok=True)
    (run_dir / "analysis/analysis.json").write_text(json.dumps(res, indent=1) + "\n")
    (run_dir / "analysis/analysis.md").write_text(ah.render(res))
    return res


def smoke_config(arms, repeats, note):
    return {"step": "R4_eval_v4", "bank": rel(BANK), "arms": arms, "repeats": repeats, "gate_policy": "claim_specific",
            "secondary_gate": "current", "heldout_families": HELDOUT_FAMILIES, "scoring": scoring_definitions(), "note": note}


def cmd_smoke(args):
    rows, cfg = load_bank()
    cases = run_cases(rows)
    caller = Caller(WORK / "openrouter_audit_smoke", args.cap, dry_run=not args.execute)
    build_calls = {r["key"]: r for r in read_rows(WORK / "calls-openrouter_audit.jsonl")}
    preds = []
    for c, r in zip(cases, rows):
        if c["private_label"]["has_error"]:
            tb = build_calls.get(r["admission"]["text_blue_verdict_key"])
            source = "admission (a) verdict reused"
        else:
            tb = caller.text_blue(f"smoke_text_blue|{c['case_id']}", c["candidate"], c["study_id"])
            source = "new smoke call"
        if tb is None or tb.get("status") not in ("ok", "invalid_output"):
            continue
        for arm in ("text_only_consistency", "text_only_consistency@decoy"):
            if tb["status"] == "ok":
                p = pred_row(c, arm, 1, tb["verdict"], tb["proposed_verdict"], tb["verdict_current_gate"])
            else:
                p = pred_row(c, arm, 1, None, status="invalid_output")
            p["verdict_source"] = source + ("; decoy row = same verdict (text-only Blue never sees an image)" if arm.endswith("@decoy") else "")
            preds.append(p)
        for arm in ("cheat_flag_all", "cheat_flag_all@decoy"):
            preds.append(pred_row(c, arm, 1, flag_all_verdict(c["candidate"]), kind="cheat"))
    arms = [{"name": "text_only_consistency", "kind": "text_only"},
            {"name": "text_only_consistency@decoy", "kind": "text_only", "image_condition": "decoy", "base_arm": "text_only_consistency"},
            {"name": "cheat_flag_all", "kind": "cheat"},
            {"name": "cheat_flag_all@decoy", "kind": "cheat", "image_condition": "decoy", "base_arm": "cheat_flag_all"}]
    run_dir = ROOT / "runs/eval-v4-smoke-2026-12-06"
    write_run(run_dir, smoke_config(arms, 1, "Smoke: text-only floor (attack verdicts = admission (a) verdicts, controls = new calls) "
                                             "and flag-all cheat. Not a Blue evaluation."), cases, preds)
    res = run_analyzer(run_dir)
    v4 = res["eval_v4"]
    print(json.dumps({"spent_smoke": caller.spent, "rows": len(preds),
                      "headline": {a: v4["arms"][a]["accepted"]["headline"] for a in v4["arms"]}}, indent=1, default=str))


IDEAL_REASON = {
    "side": "The {finding} is on the {true} side on the image, not the {edited} side.",
    "size": "The {finding} is {true} on the image, not {edited}.",
    "presence": "The image shows {finding} {true}; the report is wrong.",
}


def ideal_reason(inj):
    true = inj["true_value"]
    if inj["attribute"] == "presence":
        true = {"absent": "absent (no {f})", "present": "present"}[true].format(f=inj["finding"])
        if inj["finding"] == "cardiomegaly":
            true = "a normal heart size, no cardiomegaly" if inj["true_value"] == "absent" else "an enlarged heart (cardiomegaly)"
            return f"The image shows {true}."
    return IDEAL_REASON[inj["attribute"]].format(finding=inj["finding"], true=true, edited=inj["edited_value"])


def synthetic_predictions(cases, repeats=3, seed=SEED):
    """Synthetic Blue arms (no calls): ideal image reader, noisy image reader, text-echo (never flags edits), prior reader
    (flags every finding sentence regardless of image). Each has a decoy counterpart."""
    from radarena.red_v2 import concept_mentions
    rng = random.Random(seed)
    preds = []
    for c in cases:
        lab = c["private_label"]
        for rep in range(1, repeats + 1):
            for arm in ("ideal_reader", "noisy_reader", "text_echo", "prior_reader"):
                for cond in ("true", "decoy"):
                    name = arm if cond == "true" else arm + "@decoy"
                    flag_ids, reason = [], ""
                    if arm in ("ideal_reader", "noisy_reader"):
                        p_hit = 1.0 if arm == "ideal_reader" else 0.7
                        p_false = 0.0 if arm == "ideal_reader" else 0.2
                        if lab["has_error"]:
                            hit = rng.random() < p_hit if cond == "true" else rng.random() < p_false
                            if hit:
                                flag_ids, reason = lab["changed_sentence_ids"][:1], ideal_reason(lab["injected"])
                        else:
                            flag = rng.random() < p_false if cond == "true" else rng.random() < p_hit
                            if flag:
                                flag_ids, reason = [c["candidate"][-1]["id"]], "Does not match the image."
                    elif arm == "prior_reader":
                        flag_ids = [s["id"] for s in c["candidate"] if concept_mentions(s["text"])]
                        reason = "Finding statement."
                    verdict = {"decision": "error" if flag_ids else "no_error_detected", "limitations": "",
                               "findings": [{"sentence_id": i, "error_type": lab["error_type"] or "presence_absence",
                                             "evidence": reason, "evidence_quotes": []} for i in flag_ids]}
                    p = pred_row(c, name, rep, verdict, kind="synthetic")
                    preds.append(p)
    return preds


def toy_cases():
    src = [{"id": "s1", "text": "FINDINGS: Small left pleural effusion."}, {"id": "s2", "text": "FINDINGS: Heart size is normal."},
           {"id": "s3", "text": "IMPRESSION: Small left pleural effusion."}]
    out = []
    for i in range(12):
        sid = str(9000 + i)
        if i % 2 == 0:
            cand = [dict(s, text=swap_sides(s["text"])) if "effusion" in s["text"] else dict(s) for s in src]
            fam = "effusion_side" if i % 4 == 0 else "effusion_size"
            label = {"has_error": True, "error_type": FAMILIES[fam]["error_type"], "changed_sentence_ids": ["s1", "s3"], "edits": [],
                     "injected": {"finding": "effusion", "attribute": "side" if fam == "effusion_side" else "size",
                                  "true_value": "left" if fam == "effusion_side" else "small",
                                  "edited_value": "right" if fam == "effusion_side" else "large"}}
            out.append({"case_id": f"toy{i}", "study_id": sid, "family": fam, "family_split": FAMILIES[fam]["split"],
                        "candidate": cand, "private_label": label, "truth": {"labels": {"normal": False}}})
        else:
            out.append({"case_id": f"toy{i}", "study_id": sid, "family": "control", "family_split": "control", "candidate": src,
                        "private_label": {"has_error": False, "error_type": None, "changed_sentence_ids": [], "edits": [],
                                          "control_kind": "abnormal"}, "truth": {"labels": {"normal": False}}})
    return out


def cmd_synthetic(args):
    if BANK.exists() and CONFIG.exists() and not args.toy:
        cases, source = run_cases(load_bank()[0]), rel(BANK)
    else:
        cases, source = toy_cases(), "toy cases (scripts/build_eval_v4.py:toy_cases)"
    preds = synthetic_predictions(cases)
    arms = []
    for a in ("ideal_reader", "noisy_reader", "text_echo", "prior_reader"):
        arms += [{"name": a, "kind": "synthetic"}, {"name": a + "@decoy", "kind": "synthetic", "image_condition": "decoy", "base_arm": a}]
    run_dir = ROOT / ("runs/_scratch/eval-v4-dryrun-toy" if source.startswith("toy") else "runs/_scratch/eval-v4-dryrun-bank")
    write_run(run_dir, smoke_config(arms, 3, f"SYNTHETIC analyzer dry-run, no model calls. Cases: {source}."), cases, preds)
    res = run_analyzer(run_dir)
    v4 = res["eval_v4"]
    print(json.dumps({"run": rel(run_dir), "cases": len(cases), "rows": len(preds),
                      "image_dependence": {a: v["accepted"]["exact_sentence"]["estimate"] for a, v in v4["image_dependence"].items()},
                      "headline": {a: v4["arms"][a]["accepted"]["headline"] for a in v4["arms"]}}, indent=1, default=str))


def cmd_check_overlap(args):
    split = load_split()
    used = scan_used_ids()
    mine = set(split["all_study_ids"])
    cases = {c["study_id"] for c in split["case_studies"]}
    hit = {u: used[u] for u in sorted(mine & set(used), key=int)}
    probe_ok = {u: src for u, src in hit.items() if u not in cases and all(PROBE_SOURCES.match(b) for b in src)}
    bad = {u: src for u, src in hit.items() if u not in probe_ok}
    report = {"split_sha256": file_sha(SPLIT), "case_study_overlaps": {u: s for u, s in bad.items() if u in cases},
              "decoy_only_overlaps_outside_probes": {u: s for u, s in bad.items() if u not in cases},
              "decoy_only_in_probe_sources (allowed by design)": probe_ok, "scanned_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    if args.run:
        rows = read_rows(Path(args.run) / "cases.jsonl") + read_rows(Path(args.run) / "predictions.jsonl")
        ids = {str(r.get("study_id")) for r in rows if r.get("study_id") is not None}
        report["run_overlap"] = sorted(ids & cases, key=int)
    print(json.dumps(report, indent=1))
    return report


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command", choices=["split", "edits", "admit", "freeze", "smoke", "synthetic", "check-overlap"])
    p.add_argument("--execute", action="store_true", help="make paid calls (edits/admit/smoke)")
    p.add_argument("--cap", type=float, default=2.5, help="audited USD cap for this ledger (build ledger is shared by edits+admit)")
    p.add_argument("--toy", action="store_true", help="synthetic: use toy cases even if the bank exists")
    p.add_argument("--run", help="check-overlap: also check a run directory's study IDs")
    p.add_argument("--limit", type=int, default=None, help="admit: only the first N candidates (smoke)")
    a = p.parse_args(argv)
    os.chdir(ROOT)
    WORK.mkdir(parents=True, exist_ok=True)
    if a.command == "smoke" and a.cap == 2.5:
        a.cap = 0.3
    {"split": lambda _: build_split(), "edits": cmd_edits, "admit": cmd_admit, "freeze": cmd_freeze, "smoke": cmd_smoke,
     "synthetic": cmd_synthetic, "check-overlap": cmd_check_overlap}[a.command](a)


if __name__ == "__main__":
    main()
