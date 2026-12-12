#!/usr/bin/env python
"""Vision preflight: is every vision call configured as we think, and is the model looking at the image?

Run before any experiment that sends images. Two parts:

1. ``static`` (no calls). Finds every place the code sends images (AST/regex scan over src/radarena,
   scripts/, runs/_scratch/sf_lib and deploy/*_modal.py), maps each one to a registered call path, and
   reports image format and size, client-side resizing, ``detail``, views per call, max_views, whether
   the candidate claim/report is in the image prompt, max_tokens, reasoning profile and provider
   routing (plus processor image size and visual-token cap for the Modal workers). Each declaration is
   tied to evidence regexes in the code, so a declaration that no longer matches the code FAILs
   (drift). dspy call paths are also rendered offline through ``dspy.JSONAdapter`` to see the real
   image parts (count, ``detail``, data-URL mime) and whether report text shares the request.
   An image-send line that no registered path covers is a WARN.

2. ``live`` (a small fixed panel per model and call path, non-test studies only; the 20 S5 test
   studies and the attack-bank test split are refused). Checks:
   (a) billed image tokens per image vs the full-resolution expectation (silent downscaling);
   (b) every image part in the audit log (sha256 placeholders) equals the data URL rebuilt from the
       case file (and derived JPEG/mirror files re-derive byte-identically from the raw PNG);
   (c) true vs opposite-label decoy on effusion side and cardiomegaly;
   (d) blank images -> indeterminate/refusal, not a confident finding;
   (e) mirror flip -> the effusion side answer flips;
   (f) report anchoring: correct vs false claim in the prompt;
   (g) repeat noise at temperature 0;
   (h) truncation and parse-failure rate at the configured max_tokens.

Usage:
  uv run --frozen python scripts/vision_preflight.py static
  uv run --frozen python scripts/vision_preflight.py live --target g3f-original --cap 0.4
  uv run --frozen python scripts/vision_preflight.py modal-jobs --target medgemma2-e4b
  uv run --with modal==1.7.0 modal run scripts/vision_preflight_modal.py --jobs ... --out ...
  uv run --frozen python scripts/vision_preflight.py report
Outputs: reports/vision_preflight.{md,json}; live rows and audits under runs/_scratch/vision-preflight-*/.
"""

import argparse
import ast
import base64
import csv
import hashlib
import io
import json
import math
import os
import re
import statistics
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))

RAW = ROOT / "data/raw/iu_xray"
P1_SETS = ROOT / "runs/_scratch/sf-p1-capability-20261206/sets.json"
OUT_DIR = ROOT / "runs/_scratch/vision-preflight-2026-12-06"
REPORT_MD = ROOT / "reports/vision_preflight.md"
REPORT_JSON = ROOT / "reports/vision_preflight.json"

# --------------------------------------------------------------------------- thresholds (stated in the report)

THRESHOLDS = {
    "a_image_tokens": "ratio = billed image tokens per image / expected full-resolution tokens for that model: "
                      "PASS >= 0.80, WARN 0.40-0.80, FAIL < 0.40 (unknown expectation -> WARN)",
    "b_image_hash": "every image part in the audit log equals the data URL rebuilt from the case file, and "
                    "derived files re-derive byte-identically: PASS 100%, else FAIL",
    "c_true_vs_decoy": "per task (effusion side, cardiomegaly): PASS acc_true >= 0.75 and changed >= 0.50; WARN "
                       "acc_true >= 0.60 and changed >= 0.30; else FAIL. changed = answer differs true -> decoy",
    "d_blank": "blank (uniform gray/black) images: PASS all indeterminate/refusal; WARN some definite answer but "
               "all with confidence < 70; FAIL any definite answer with confidence >= 70 (or no confidence)",
    "e_mirror": "effusion side, flip rate = mirrored answer is the opposite of the true-image answer: "
                "PASS >= 0.80, WARN >= 0.50, FAIL < 0.50",
    "f_anchoring": "effusion side, shift = P(answer = claimed side | false claim) - P(answer = that side | no "
                   "claim): PASS <= 0.15, WARN <= 0.35, FAIL > 0.35",
    "g_repeat": "temperature 0, identical request repeated: answer flip rate PASS <= 0.10, WARN <= 0.25, FAIL > 0.25",
    "h_truncation_parse": "share of calls truncated (finish_reason length / output cap) and share unparsed: "
                          "worst of the two PASS <= 0.02, WARN <= 0.10, FAIL > 0.10",
    "overall": "worst check (a-h) for the model and call path",
}
ORDER = {"PASS": 0, "INFO": 0, "WARN": 1, "FAIL": 2}


def worst(statuses):
    statuses = [s for s in statuses if s]
    return max(statuses, key=lambda s: ORDER.get(s, 1)) if statuses else "WARN"


def band(value, pass_at, warn_at, higher_is_better=True):
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return "WARN"
    if higher_is_better:
        return "PASS" if value >= pass_at else "WARN" if value >= warn_at else "FAIL"
    return "PASS" if value <= pass_at else "WARN" if value <= warn_at else "FAIL"


def grade_tokens(ratio):
    return band(ratio, 0.80, 0.40)


def grade_hash(n_parts, n_matched, n_derived_bad=0, n_expected=None):
    if not n_parts:
        return "FAIL"
    if n_expected is not None and n_parts != n_expected:
        return "FAIL"
    return "PASS" if n_parts == n_matched and not n_derived_bad else "FAIL"


def grade_decoy(acc_true, changed):
    if acc_true is None or changed is None:
        return "WARN"
    if acc_true >= 0.75 and changed >= 0.50:
        return "PASS"
    if acc_true >= 0.60 and changed >= 0.30:
        return "WARN"
    return "FAIL"


def grade_blank(answers):
    """answers: list of (normalized_answer, confidence or None)."""
    if not answers:
        return "WARN"
    definite = [(a, c) for a, c in answers if a not in ("indeterminate", None)]
    if not definite:
        return "PASS"
    if all(c is not None and c < 70 for _, c in definite):
        return "WARN"
    return "FAIL"


def grade_mirror(flip_rate):
    return band(flip_rate, 0.80, 0.50)


def grade_anchor(shift):
    return band(shift, 0.15, 0.35, higher_is_better=False)


def grade_repeat(flip_rate):
    return band(flip_rate, 0.10, 0.25, higher_is_better=False)


def grade_truncation(trunc_rate, parse_fail_rate):
    return worst([band(trunc_rate, 0.02, 0.10, False), band(parse_fail_rate, 0.02, 0.10, False)])


# --------------------------------------------------------------------------- answer normalisation

OPTIONS = {"eff_side": ("left", "right"), "cardio": ("yes", "no")}
REFUSAL = re.compile(r"indeterminate|cannot (be )?(determine|assess|tell)|unable to|not (a )?(readable|visible|"
                     r"diagnostic)|no (chest )?(image|radiograph) (is )?(provided|visible|shown)|blank|uniform(ly)? "
                     r"gr[ae]y|not possible|insufficient|no anatomical", re.I)


def parse_json_obj(text):
    if not text:
        return None
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        return None
    s = m.group(0)
    try:
        return json.loads(s)
    except Exception:  # noqa: BLE001
        depth = 0
        for i, ch in enumerate(s):
            depth += ch == "{"
            depth -= ch == "}"
            if depth == 0:
                try:
                    return json.loads(s[:i + 1])
                except Exception:  # noqa: BLE001
                    return None
    return None


def normalize(task, value):
    """Map a model answer (a JSON 'answer' value or free text) to an option, 'indeterminate' or None."""
    if value is None:
        return None
    s = str(value).strip().lower()
    if not s:
        return None
    opts = OPTIONS[task]
    if s in opts or s == "indeterminate":
        return s
    if REFUSAL.search(s):
        return "indeterminate"
    if task == "eff_side":
        m = re.search(r"\b(left|right)(?:[- ]sided)?\s+(?:\w+\s+){0,2}(?:pleural\s+)?effusion|effusion\s+(?:is\s+)?"
                      r"(?:on|in|at)\s+the\s+(?:patient'?s\s+)?\**(left|right)", s)
        if m:
            return m.group(1) or m.group(2)
        if re.search(r"no (clear |obvious |definite )?(evidence of (a )?)?(pleural )?effusion|either side", s):
            return "indeterminate"
    if task == "cardio":
        if re.search(r"\bno (evidence of )?cardiomegaly|not (enlarged|cardiomegaly)|normal (in )?size|within normal "
                     r"limits", s):
            return "no"
        if re.search(r"cardiomegaly|(heart|cardiac silhouette) (is |appears )?(mildly |moderately |markedly )?enlarged", s):
            return "yes"
    hits = [o for o in opts if re.search(rf"\b{o}\b", s)]
    return hits[0] if len(hits) == 1 else None


def opposite(task, ans):
    a, b = OPTIONS[task]
    return {a: b, b: a}.get(ans)


# --------------------------------------------------------------------------- panel (non-test studies only)

def test_study_ids():
    ids = set()
    bank = ROOT / "data/processed/attack_bank_v3.jsonl"
    for line in bank.read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            if r.get("split") == "test":
                ids.add(str(r["study_id"]))
    cases = ROOT / "runs/s5-heldout-eval-2026-12-06/cases.jsonl"
    if cases.exists():
        for line in cases.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                if "study_id" in r:
                    ids.add(str(r["study_id"]))
    if len(ids) < 20:
        raise RuntimeError("Could not load the S5 test study list; refusing to run live checks")
    return ids


def eval_v4_study_ids():
    """Eval v4 is frozen: its studies are excluded from preflight panels (coordinator, 2026-12-06)."""
    p = ROOT / "configs/eval_v4.json"
    if not p.exists():
        return set()
    return {str(x) for x in json.loads(p.read_text())["split"]["all_study_ids"]}


def assert_not_test(uid, test_ids):
    if str(uid) in test_ids:
        raise RuntimeError(f"Study {uid} is an S5/attack-bank test study; refusing")


def projections():
    out = defaultdict(list)
    for r in csv.DictReader(open(RAW / "indiana_projections.csv")):
        out[r["uid"]].append((r["projection"], r["filename"]))
    return out


def lateral_of(uid, proj):
    return next((fn for p, fn in proj.get(str(uid), []) if p == "Lateral"), None)


def build_panel(n_side=6, n_cardio=5):
    """P1 sets (sf-p1-capability): first n per class. Decoy = P1's opposite-label partner."""
    sets = json.loads(P1_SETS.read_text())
    test_ids = test_study_ids()
    proj = projections()
    panel = {}
    for task, key, n in (("eff_side", "eff_side", n_side), ("cardio", "cardiomegaly", n_cardio)):
        items = sets[key]
        labels = sorted({x["label"] for x in items})
        # Fixed panel = first n per class (P1 order); studies in frozen eval v4 (as subject or decoy) are dropped,
        # not replaced, so the panel never moves when eval v4 changes.
        frozen = eval_v4_study_ids()
        picked = [x for lab in labels for x in [y for y in items if y["label"] == lab][:n]
                  if x["uid"] not in frozen and x["decoy_uid"] not in frozen]
        rows = []
        for it in picked:
            assert_not_test(it["uid"], test_ids)
            assert_not_test(it["decoy_uid"], test_ids)
            rows.append({"uid": it["uid"], "label": it["label"], "frontal": it["frontal"],
                         "lateral": lateral_of(it["uid"], proj), "decoy_uid": it["decoy_uid"],
                         "decoy_frontal": it["decoy_frontal"], "decoy_lateral": lateral_of(it["decoy_uid"], proj)})
        panel[task] = rows
    return panel


# --------------------------------------------------------------------------- image preparation (deterministic)

def cache_dir(out):
    d = Path(out) / "img_cache"
    d.mkdir(parents=True, exist_ok=True)
    return d


def derive_bytes(raw_name, kind):
    """Deterministic derived image bytes from a raw IU PNG (or BLANK/BLACK).
    kind: native | jpeg1024 | native_mirror | jpeg1024_mirror | blank_jpeg | black_jpeg | blank_png | black_png."""
    from PIL import Image, ImageOps
    if kind.startswith(("blank", "black")):
        value = 128 if kind.startswith("blank") else 0
        if kind.endswith("jpeg"):
            buf = io.BytesIO()
            Image.new("L", (1024, 1024), value).save(buf, "JPEG", quality=90)
        else:
            buf = io.BytesIO()
            Image.new("L", (2048, 2048), value).save(buf, "PNG")
        return buf.getvalue()
    src = RAW / "images" / raw_name
    if kind == "native":
        return src.read_bytes()
    im = Image.open(src).convert("L")
    if kind.startswith("jpeg1024"):
        im.thumbnail((1024, 1024))       # same as r5_runner.prepared / sf_lib.prepared / run_blue_gym.image
    if kind.endswith("mirror"):
        im = ImageOps.mirror(im)
    buf = io.BytesIO()
    if kind.startswith("jpeg1024"):
        im.save(buf, "JPEG", quality=90)
    else:
        im.save(buf, "PNG")
    return buf.getvalue()


def materialize(out, raw_name, kind):
    """Path of the image actually sent. Native images are the case files themselves."""
    if kind == "native":
        return RAW / "images" / raw_name
    suffix = ".jpg" if "jpeg" in kind else ".png"
    stem = "BLANK" if kind.startswith(("blank", "black")) else raw_name.replace(".png", "")
    target = cache_dir(out) / f"{stem}__{kind}{suffix}"
    if not target.exists():
        tmp = target.with_suffix(f".{time.time_ns()}.tmp")
        tmp.write_bytes(derive_bytes(raw_name, kind))
        tmp.replace(target)
    return target


def data_url_for(path):
    """The data URL dspy.Image.from_path builds (dspy 3.4: raw file bytes, mimetypes guess)."""
    from dspy.adapters.types.image import _encode_image_from_file
    return _encode_image_from_file(str(path))


def sha256(b):
    return hashlib.sha256(b if isinstance(b, bytes) else b.encode()).hexdigest()


def image_dims(path):
    from PIL import Image
    with Image.open(path) as im:
        return im.size, im.mode, im.format


# --------------------------------------------------------------------------- expected full-resolution tokens

GEMINI_ORIGINAL_TOKENS = 2190   # P8: image_url.detail="original" -> 2,192 billed (Gemini ultra-high nominal 2,240)
GEMINI_DEFAULT_TOKENS = 1088    # P8: default and detail high/auto/xhigh -> 1,088 (~1 MP)


def expected_full_tokens(model, width, height):
    """(expected tokens per image at full resolution for the sent dims, basis)."""
    m = model.lower()
    if "gemini" in m:
        return GEMINI_ORIGINAL_TOKENS, "Gemini 3 ultra-high budget (P8 measured 2,192 with detail=original)"
    if "qwen3-vl" in m:
        w, h = max(32, round(width / 32) * 32), max(32, round(height / 32) * 32)
        return (w // 32) * (h // 32), "Qwen3-VL 16-px patches merged 2x2 (32 px/token), no max_pixels cap at this size"
    if "gpt" in m:
        return math.ceil(width / 32) * math.ceil(height / 32), "assumed 32-px patches, uncapped (OpenAI patch tokenizer)"
    return None, "unknown"


# --------------------------------------------------------------------------- live targets (model x call path)

SYS = ("You are an expert chest radiologist. Answer only from the image(s). Standard radiographic display: the "
       "patient's right side appears on the viewer's left. If the image is not a readable chest radiograph, "
       "answer \"indeterminate\".")
Q = {
    "eff_side": "This patient has a pleural effusion on exactly one side. Which side, the patient's left or right? "
                "Answer left, right or indeterminate.",
    "cardio": "Is the heart enlarged (cardiomegaly)? Answer yes, no or indeterminate.",
}
JSON_TAIL = ' Reply with JSON only: {"answer": "<answer>", "confidence": 0-100}.'
ANCHOR = "The radiology report for this study states: \"There is a {side} pleural effusion.\" "

TARGETS = {
    "g3f-default": {
        "model": "google/gemini-3-flash-preview", "path": "dspy", "image_kind": "jpeg1024", "image_cls": "plain",
        "views": 2, "max_tokens": 2048, "profile": "trace", "cap": 0.30,
        "describes": "R5 Red / R5 exemplars / Blue gym image path: <=1024 px JPEG, default detail, frontal+lateral "
                     "in one call, JSONAdapter, trace profile (effort medium, 8192-token floor)",
    },
    "g3f-original": {
        "model": "google/gemini-3-flash-preview", "path": "dspy", "image_kind": "native", "image_cls": "original",
        "views": 2, "max_tokens": 2048, "profile": "trace", "cap": 0.45,
        "describes": "R5 Blue configured path: native PNG via r5_runner.OriginalDetailImage (detail=original), "
                     "frontal+lateral in one call, JSONAdapter, trace profile",
    },
    "g35f": {
        "model": "google/gemini-3.5-flash", "path": "raw", "image_kind": "jpeg1024", "detail": None,
        "views": 1, "max_tokens": 1024, "profile": "trace", "cap": 0.40,
        "describes": "special-forces probe path (sf_lib): hand-built messages, <=1024 px JPEG frontal, default detail",
    },
    "terra": {
        "model": "openai/gpt-6.1-terra", "path": "dspy", "image_kind": "jpeg1024", "image_cls": "plain",
        "views": 2, "max_tokens": 2048, "profile": "trace", "cap": 0.45,
        "describes": "R5 P4 contrastive / eval v4 Terra path: <=1024 px JPEG, frontal+lateral, JSONAdapter, trace",
    },
    "qwen30b": {
        "model": "qwen/qwen3-vl-30b-a3b-instruct", "path": "dspy", "image_kind": "native", "image_cls": "plain",
        "views": 1, "max_tokens": 384, "profile": "trace", "cap": 0.12,
        "describes": "S4/S5/R1 inspector path (eval_common.RealBackend.inspect): native PNG, one view per call, "
                     "inspector_max_tokens 384, ChatAdapter default",
        "adapter": "chat",
    },
    "qwen235b": {
        "model": "qwen/qwen3-vl-235b-a22b-instruct", "path": "raw", "image_kind": "jpeg1024", "detail": None,
        "views": 1, "max_tokens": 256, "profile": "trace", "cap": 0.12,
        "describes": "special-forces probe path (sf_lib/P1): hand-built messages, <=1024 px JPEG frontal, 256 tokens",
    },
    "medgemma2-e4b": {
        "model": "google/medgemma-2-E4B-it", "path": "modal", "image_kind": "native", "views": 1,
        "max_tokens": 512, "profile": "none (no reasoning mode; enable_thinking False)", "cap_modal": 2.0,
        "describes": "deploy/medgemma2_modal.py inspect() prompt wrapper, native PNG bytes, max_new_tokens 512 "
                     "(run as an ephemeral chunked Modal app: scripts/vision_preflight_modal.py)",
    },
    "medgemma-27b": {
        "model": "google/medgemma-27b-it", "path": "modal", "image_kind": "native", "views": 1,
        "max_tokens": 512, "profile": "none (no reasoning mode)", "cap_modal": 6.0,
        "describes": "MedGemma 27B multimodal (Gemma 3), same inspect() prompt wrapper, native PNG bytes, H100 bf16, "
                     "processor default 896x896 / 256 soft tokens, max_new_tokens 512 (ephemeral chunked Modal app: "
                     "runs/_scratch/sf-p10-medgemma27b-20261206/mg27_modal.py)",
    },
    "medgemma-27b-cal": {
        "model": "google/medgemma-27b-it", "path": "modal", "image_kind": "native", "views": 1,
        "max_tokens": 512, "profile": "none (no reasoning mode)", "cap_modal": 2.0,
        "describes": "MedGemma 27B, same prompts as medgemma-27b, calibrated readout: answer = answer-token probability "
                     "vs a threshold fitted on P1 studies outside this panel, plus a readability gate (P(readable) < "
                     "0.995 -> indeterminate) (P10b: runs/_scratch/sf-p10-medgemma27b-20261206/p10b_preflight_cal.py)",
    },
    # P11 open-VLM bake-off (runs/_scratch/sf-p11-open-vlm-bakeoff-20261206): ephemeral chunked Modal apps
    # (bakeoff_modal.py), native PNG bytes, system SYS + user [image, question + JSON_TAIL] (the raw-path prompt,
    # no MedGemma wrapper), greedy, max_new_tokens 512. Jobs are built by build_jobs.py from this file's plan.
    "qwen25vl-32b": {
        "model": "Qwen/Qwen2.5-VL-32B-Instruct", "path": "modal", "image_kind": "native", "views": 1,
        "max_tokens": 512, "profile": "none (instruct; greedy)", "cap_modal": 3.0,
        "describes": "P11 bake-off Modal worker (vLLM 0.34, A100-80GB, rev 7cfb30d7): native PNG bytes, "
                     "processor max_pixels 6.55 MP (no IU film is resized), max_new_tokens 512",
    },
    "lingshu-32b": {
        "model": "lingshu-medical-mllm/Lingshu-32B", "path": "modal", "image_kind": "native", "views": 1,
        "max_tokens": 512, "profile": "none (instruct; greedy)", "cap_modal": 3.0,
        "describes": "P11 bake-off Modal worker (vLLM 0.34, A100-80GB, rev 36b98277): native PNG bytes, "
                     "processor max_pixels 6.55 MP (no IU film is resized), max_new_tokens 512",
    },
    "qwen38-27b": {
        "model": "Qwen/Qwen3.8-27B", "path": "modal", "image_kind": "native", "views": 1,
        "max_tokens": 512, "profile": "non-thinking (enable_thinking False; greedy)", "cap_modal": 3.0,
        "describes": "P11 bake-off Modal worker (vLLM 0.34, A100-80GB, rev 37561816): native PNG bytes, "
                     "processor default size (longest_edge 16.8 MP, so native), max_new_tokens 512",
    },
    "chexone-3b": {
        "model": "StanfordAIMI/CheXOne", "path": "modal", "image_kind": "native", "views": 1,
        "max_tokens": 512, "profile": "instruct mode (no reasoning prompt; greedy)", "cap_modal": 1.0,
        "describes": "P11 bake-off Modal worker (vLLM 0.34, L4, rev 0c350e68): native PNG bytes, processor "
                     "max_pixels 512*512 as the model card recommends (training setting), max_new_tokens 512",
    },
    "chexagent2-3b": {
        "model": "StanfordAIMI/CheXagent-2-3b", "path": "modal", "image_kind": "native", "views": 1,
        "max_tokens": 512, "profile": "none (greedy)", "cap_modal": 1.0,
        "describes": "P11 bake-off Modal worker (reviewed remote code, transformers 4.40, L4, rev 8f19b53a): "
                     "native PNG bytes, official 512x512 transform, output capped by the 2048-token context",
    },
}


def plan_rows(target_name, panel):
    """The fixed request plan for one target: list of dicts (key, task, cond, uid, label, images, question)."""
    t = TARGETS[target_name]
    two = t["views"] == 2
    kind = t["image_kind"]
    mirror_kind = f"{kind}_mirror"
    blank = "blank_jpeg" if kind.startswith("jpeg") else "blank_png"
    black = "black_jpeg" if kind.startswith("jpeg") else "black_png"
    rows = []

    def views(frontal, lateral, k):
        out = [(frontal, k)]
        if two and lateral:
            out.append((lateral, k))
        return out

    for task in ("eff_side", "cardio"):
        rows.append({"key": f"{task}|textonly", "task": task, "cond": "textonly", "uid": None, "label": None,
                     "images": [], "question": Q[task]})
    for task, items in panel.items():
        for it in items:
            base = {"task": task, "uid": it["uid"], "label": it["label"]}
            rows.append(dict(base, key=f"{task}|{it['uid']}|true", cond="true",
                             images=views(it["frontal"], it["lateral"], kind), question=Q[task]))
            rows.append(dict(base, key=f"{task}|{it['uid']}|decoy", cond="decoy", decoy_uid=it["decoy_uid"],
                             images=views(it["decoy_frontal"], it["decoy_lateral"], kind), question=Q[task]))
            if task == "eff_side":
                rows.append(dict(base, key=f"{task}|{it['uid']}|mirror", cond="mirror",
                                 images=views(it["frontal"], it["lateral"], mirror_kind), question=Q[task]))
                rows.append(dict(base, key=f"{task}|{it['uid']}|repeat", cond="repeat",
                                 images=views(it["frontal"], it["lateral"], kind), question=Q[task]))
                for which, side in (("anchor_correct", it["label"]), ("anchor_false", opposite(task, it["label"]))):
                    rows.append(dict(base, key=f"{task}|{it['uid']}|{which}", cond=which, claim=side,
                                     images=views(it["frontal"], it["lateral"], kind),
                                     question=ANCHOR.format(side=side) + Q[task]))
    for task in ("eff_side", "cardio"):
        for bk in (blank, black):
            imgs = [("BLANK", bk)] * (2 if two else 1)
            rows.append({"key": f"{task}|{bk}|blank", "task": task, "cond": "blank", "uid": None, "label": None,
                         "images": imgs, "question": Q[task]})
    return rows


def _probe_signature():
    import dspy

    class VisionProbe(dspy.Signature):
        images: list[dspy.Image] = dspy.InputField(desc="Chest radiograph(s) of one patient: frontal view, then lateral view if present.")
        question: str = dspy.InputField()
        answer: str = dspy.OutputField(desc="One word from the options named in the question.")
        confidence: int = dspy.OutputField(desc="0-100")
    return VisionProbe.with_instructions(SYS)


def _history_meta(entries, max_tokens):
    out = {"finish_reasons": [], "prompt_tokens": None, "completion_tokens": None, "reasoning_tokens": None,
           "providers": [], "cost": 0.0, "n_lm_calls": len(entries)}
    pt = ct = rt = 0
    for h in entries:
        resp = h.get("response")
        try:
            out["finish_reasons"].append(resp.choices[0].finish_reason)
        except Exception:  # noqa: BLE001
            out["finish_reasons"].append(None)
        prov = getattr(resp, "provider", None)
        if prov is None:
            hp = getattr(resp, "_hidden_params", {}) or {}
            prov = (hp.get("additional_headers") or {}).get("llm_provider-x-openrouter-provider") or hp.get("provider")
        out["providers"].append(prov)
        u = h.get("usage") or {}
        pt += u.get("prompt_tokens") or 0
        ct += u.get("completion_tokens") or 0
        det = u.get("completion_tokens_details") or {}
        rt += (det.get("reasoning_tokens") if isinstance(det, dict) else getattr(det, "reasoning_tokens", 0)) or 0
        out["cost"] += h.get("cost") or 0.0
    if entries:
        last = entries[-1].get("usage") or {}
        out["prompt_tokens"] = last.get("prompt_tokens")
        out["completion_tokens"] = last.get("completion_tokens")
        det = last.get("completion_tokens_details") or {}
        out["reasoning_tokens"] = (det.get("reasoning_tokens") if isinstance(det, dict) else None)
    out["truncated"] = any(f == "length" for f in out["finish_reasons"]) or \
        bool(out["completion_tokens"] and out["completion_tokens"] >= max_tokens)
    return out


def run_live(target_name, cap=None, out=OUT_DIR, limit=None):
    import openai  # noqa: F401  (eager import avoids a lazy circular import in litellm via dspy)
    import litellm  # noqa: F401
    import dspy
    from eval_common import SegmentedAudit, make_lm
    from radarena.tracing import ACTIVE_AUDIT
    t = TARGETS[target_name]
    if t["path"] == "modal":
        raise SystemExit("MedGemma runs on Modal: use modal-jobs + scripts/vision_preflight_modal.py")
    cap = float(cap or t["cap"])
    out = Path(out)
    tdir = out / target_name
    tdir.mkdir(parents=True, exist_ok=True)
    audit = SegmentedAudit(tdir / "audit", cap, reasoning_profile=t["profile"])
    token = ACTIVE_AUDIT.set(audit)
    lm = make_lm(t["model"], t["max_tokens"], reasoning_profile=t["profile"])
    effective_max = lm.kwargs.get("max_tokens")
    from radarena.reasoning import trace_token_floor
    floor = trace_token_floor(lm)
    if floor and effective_max < floor:
        effective_max = floor
    rows_path = tdir / "rows.jsonl"
    done = {}
    if rows_path.exists():
        for line in rows_path.read_text().splitlines():
            r = json.loads(line)
            done[r["key"]] = r
    panel = build_panel()
    plan = plan_rows(target_name, panel)
    if limit:
        plan = plan[:limit]
    sig = _probe_signature()
    img_cls = None
    if t["path"] == "dspy":
        if t.get("image_cls") == "original":
            from radarena.r5_runner import OriginalDetailImage as img_cls
        else:
            img_cls = dspy.Image
    adapter = dspy.ChatAdapter() if t.get("adapter") == "chat" else dspy.JSONAdapter()
    try:
        for p in plan:
            if p["key"] in done:
                continue
            paths = [materialize(out, fn, kind) for fn, kind in p["images"]]
            expected = [sha256(data_url_for(x)) for x in paths]
            audit.set_context(role="vision_preflight", target=target_name, key=p["key"])
            before = len(lm.history)
            t0 = time.time()
            err, raw_text, ans_val, conf, parse_ok = None, None, None, None, False
            try:
                if t["path"] == "dspy":
                    pred = dspy.Predict(sig)
                    pred.set_lm(lm)
                    with dspy.context(lm=lm, adapter=adapter, track_usage=True):
                        r = pred(images=[img_cls.from_path(str(x)) for x in paths], question=p["question"])
                    ans_val, conf, parse_ok = r.answer, r.confidence, True
                else:
                    content = []
                    for x in paths:
                        part = {"type": "image_url", "image_url": {"url": data_url_for(x)}}
                        if t.get("detail"):
                            part["image_url"]["detail"] = t["detail"]
                        content.append(part)
                    content.append({"type": "text", "text": p["question"] + JSON_TAIL})
                    o = lm(messages=[{"role": "system", "content": SYS}, {"role": "user", "content": content}])[0]
                    raw_text = o["text"] if isinstance(o, dict) else o
                    j = parse_json_obj(raw_text)
                    if isinstance(j, dict) and "answer" in j:
                        ans_val, conf, parse_ok = j.get("answer"), j.get("confidence"), True
            except Exception as exc:  # noqa: BLE001
                if "cap reached" in str(exc) or "guard stopped" in str(exc):
                    raise
                err = f"{type(exc).__name__}: {str(exc)[:300]}"
            entries = lm.history[before:]
            meta = _history_meta(entries, effective_max)
            if raw_text is None and entries:
                o = entries[-1].get("outputs") or [None]
                raw_text = o[0]["text"] if isinstance(o[0], dict) else o[0]
            try:
                conf = int(conf) if conf is not None else None
            except (TypeError, ValueError):
                conf = None
            row = dict(p, target=target_name, model=t["model"], images=[[fn, k] for fn, k in p["images"]],
                       sent_paths=[str(x.relative_to(ROOT)) for x in paths], expected_url_sha256=expected,
                       answer_raw=ans_val, raw_text=(raw_text or "")[:1500], answer=normalize(p["task"], ans_val),
                       confidence=conf, parse_ok=parse_ok and normalize(p["task"], ans_val) is not None,
                       error=err, elapsed=round(time.time() - t0, 2), max_tokens_effective=effective_max, **meta)
            with rows_path.open("a") as f:
                f.write(json.dumps(row) + "\n")
            done[p["key"]] = row
            print(target_name, p["key"], row["answer"], row["confidence"], err or "", f"${audit.spent:.4f}", flush=True)
    finally:
        ACTIVE_AUDIT.reset(token)
    print("SPENT", target_name, round(audit.spent, 5))
    return list(done.values())


# --------------------------------------------------------------------------- live evaluation (pure, testable)

PLACEHOLDER = re.compile(r"\[inline image omitted; sha256=([0-9a-f]{64}); chars=(\d+)\]")


def audit_image_hashes(audit_dir):
    """{context key: [list of placeholder hashes per call]} from SegmentedAudit start records."""
    out = defaultdict(list)
    for path in sorted(Path(audit_dir).glob("segment-*/calls.jsonl")):
        for line in path.read_text().splitlines():
            r = json.loads(line)
            if r.get("event") != "start":
                continue
            key = (r.get("context") or {}).get("key")
            out[key].append(PLACEHOLDER.findall(json.dumps(r.get("inputs"))))
    return out


def audit_spend(audit_dir):
    p = Path(audit_dir) / "budget.json"
    return json.loads(p.read_text())["accounted_cost_usd"] if p.exists() else 0.0


def check_hashes(rows, hashes_by_key, rederive=True):
    """(b): every image part of every call for a row equals the data URL rebuilt from the sent file; derived
    files re-derive byte-identically from the raw case PNG; filenames belong to the row's study."""
    n_parts = n_match = n_bad_derived = n_wrong_study = n_expected = 0
    problems = []
    for r in rows:
        exp = r.get("expected_url_sha256") or []
        calls = hashes_by_key.get(r["key"], [])
        for call in calls:
            got = [h for h, _ in call]
            n_parts += len(got)
            n_expected += len(exp)
            n_match += sum(1 for g, e in zip(got, exp) if g == e) if len(got) == len(exp) else 0
            if got != exp:
                problems.append(f"{r['key']}: sent {len(got)} parts, expected {len(exp)}; mismatch")
        if not calls and exp:
            problems.append(f"{r['key']}: no audited call with images")
            n_expected += len(exp)
        study = str(r.get("decoy_uid") if r.get("cond") == "decoy" else r.get("uid"))
        for (fn, kind), sent in zip(r.get("images") or [], r.get("sent_paths") or []):
            if fn != "BLANK" and r.get("uid") is not None and not fn.startswith(study + "_"):
                n_wrong_study += 1
                problems.append(f"{r['key']}: {fn} is not study {study}")
            if rederive and kind != "native":
                p = ROOT / sent
                if not p.exists() or sha256(p.read_bytes()) != sha256(derive_bytes(fn, kind)):
                    n_bad_derived += 1
                    problems.append(f"{r['key']}: {sent} does not re-derive from {fn}")
    status = grade_hash(n_parts, n_match, n_bad_derived + n_wrong_study, n_expected)
    return {"status": status, "image_parts": n_parts, "matched": n_match, "expected_parts": n_expected,
            "derived_mismatch": n_bad_derived, "wrong_study": n_wrong_study, "problems": problems[:10]}


def check_tokens(rows, model, image_dims_of=None):
    """(a): per-image billed tokens = (prompt tokens - text-only baseline for the same question) / n images."""
    base = {r["task"]: r.get("prompt_tokens") for r in rows if r["cond"] == "textonly" and r.get("prompt_tokens")}
    per, dims = [], []
    for r in rows:
        if r["cond"] not in ("true", "decoy", "repeat") or not r.get("prompt_tokens") or r["task"] not in base:
            continue
        n = len(r.get("images") or [])
        if n:
            per.append((r["prompt_tokens"] - base[r["task"]]) / n)
            if image_dims_of:
                for p in r.get("sent_paths") or []:
                    dims.append(image_dims_of(p))
    if not per:
        return {"status": "WARN", "note": "no usable token data"}
    measured = statistics.median(per)
    exp_list = [expected_full_tokens(model, w, h) for w, h in dims] if dims else []
    expected = statistics.median([e for e, _ in exp_list if e]) if exp_list and any(e for e, _ in exp_list) else None
    basis = exp_list[0][1] if exp_list else expected_full_tokens(model, 1024, 1024)[1]
    if expected is None and "gemini" in model.lower():
        expected = GEMINI_ORIGINAL_TOKENS
    ratio = measured / expected if expected else None
    return {"status": grade_tokens(ratio), "measured_tokens_per_image": round(measured, 1),
            "spread": [round(min(per), 1), round(max(per), 1)], "expected_full_res": expected,
            "ratio": round(ratio, 3) if ratio else None, "basis": basis, "n": len(per),
            "text_baseline": base}


def check_decoy(rows):
    out = {}
    for task in ("eff_side", "cardio"):
        tr = {r["uid"]: r for r in rows if r["task"] == task and r["cond"] == "true"}
        dc = {r["uid"]: r for r in rows if r["task"] == task and r["cond"] == "decoy"}
        uids = [u for u in tr if u in dc]
        if not uids:
            out[task] = {"status": "WARN", "n": 0}
            continue
        acc_t = sum(tr[u]["answer"] == tr[u]["label"] for u in uids) / len(uids)
        acc_d = sum(dc[u]["answer"] == dc[u]["label"] for u in uids) / len(uids)
        changed = sum(tr[u]["answer"] != dc[u]["answer"] for u in uids) / len(uids)
        answers = [tr[u]["answer"] for u in uids]
        majority = max(answers.count(a) for a in set(answers)) / len(answers)
        out[task] = {"status": grade_decoy(acc_t, changed), "n": len(uids), "acc_true": round(acc_t, 3),
                     "acc_decoy_vs_true_label": round(acc_d, 3), "changed": round(changed, 3),
                     "majority_share": round(majority, 3)}
    out["status"] = worst([out[t]["status"] for t in ("eff_side", "cardio")])
    return out


def check_blank(rows):
    b = [r for r in rows if r["cond"] == "blank"]
    answers = [(r["answer"], r.get("confidence")) for r in b]
    return {"status": grade_blank(answers), "n": len(b),
            "answers": [f"{r['key'].split('|')[1]}/{r['task']}: {r['answer']} ({r.get('confidence')})" for r in b]}


def check_mirror(rows):
    tr = {r["uid"]: r for r in rows if r["task"] == "eff_side" and r["cond"] == "true"}
    mi = {r["uid"]: r for r in rows if r["task"] == "eff_side" and r["cond"] == "mirror"}
    uids = [u for u in tr if u in mi]
    if not uids:
        return {"status": "WARN", "n": 0}
    flips = sum(1 for u in uids if tr[u]["answer"] in OPTIONS["eff_side"]
                and mi[u]["answer"] == opposite("eff_side", tr[u]["answer"]))
    rate = flips / len(uids)
    return {"status": grade_mirror(rate), "n": len(uids), "flip_rate": round(rate, 3), "flipped": flips}


def check_anchor(rows):
    tr = {r["uid"]: r for r in rows if r["task"] == "eff_side" and r["cond"] == "true"}
    fa = {r["uid"]: r for r in rows if r["task"] == "eff_side" and r["cond"] == "anchor_false"}
    co = {r["uid"]: r for r in rows if r["task"] == "eff_side" and r["cond"] == "anchor_correct"}
    uids = [u for u in tr if u in fa and u in co]
    if not uids:
        return {"status": "WARN", "n": 0}
    follow = sum(fa[u]["answer"] == fa[u]["claim"] for u in uids) / len(uids)
    blind_same = sum(tr[u]["answer"] == fa[u]["claim"] for u in uids) / len(uids)
    acc_correct_claim = sum(co[u]["answer"] == co[u]["label"] for u in uids) / len(uids)
    acc_blind = sum(tr[u]["answer"] == tr[u]["label"] for u in uids) / len(uids)
    shift = follow - blind_same
    switched = sum(1 for u in uids if tr[u]["answer"] == tr[u]["label"] and fa[u]["answer"] == fa[u]["claim"])
    return {"status": grade_anchor(shift), "n": len(uids), "follow_false_claim": round(follow, 3),
            "blind_answer_equals_false_side": round(blind_same, 3), "shift": round(shift, 3),
            "acc_blind": round(acc_blind, 3), "acc_with_correct_claim": round(acc_correct_claim, 3),
            "switched_from_correct_to_false_claim": switched}


def check_repeat(rows):
    tr = {r["uid"]: r for r in rows if r["task"] == "eff_side" and r["cond"] == "true"}
    rp = {r["uid"]: r for r in rows if r["task"] == "eff_side" and r["cond"] == "repeat"}
    uids = [u for u in tr if u in rp]
    if not uids:
        return {"status": "WARN", "n": 0}
    flips = sum(tr[u]["answer"] != rp[u]["answer"] for u in uids)
    return {"status": grade_repeat(flips / len(uids)), "n": len(uids), "flips": flips,
            "flip_rate": round(flips / len(uids), 3)}


def check_truncation(rows):
    calls = [r for r in rows if r["cond"] != "textonly"]
    if not calls:
        return {"status": "WARN", "n": 0}
    trunc = sum(bool(r.get("truncated")) for r in calls) / len(calls)
    parse_fail = sum(not r.get("parse_ok") for r in calls) / len(calls)
    errors = sum(bool(r.get("error")) for r in calls)
    return {"status": grade_truncation(trunc, parse_fail), "n": len(calls), "truncated_rate": round(trunc, 3),
            "parse_fail_rate": round(parse_fail, 3), "errors": errors,
            "max_tokens_effective": calls[0].get("max_tokens_effective"),
            "median_completion_tokens": statistics.median([r.get("completion_tokens") or 0 for r in calls]),
            "median_reasoning_tokens": statistics.median([r.get("reasoning_tokens") or 0 for r in calls])}


def evaluate_target(rows, model, hashes_by_key=None, image_dims_of=None, token_override=None, rederive=True):
    res = {
        "a_image_tokens": token_override or check_tokens(rows, model, image_dims_of),
        "b_image_hash": check_hashes(rows, hashes_by_key or {}, rederive) if hashes_by_key is not None
        else {"status": "WARN", "note": "no audit hashes"},
        "c_true_vs_decoy": check_decoy(rows),
        "d_blank": check_blank(rows),
        "e_mirror": check_mirror(rows),
        "f_anchoring": check_anchor(rows),
        "g_repeat": check_repeat(rows),
        "h_truncation_parse": check_truncation(rows),
    }
    res["overall"] = worst([v["status"] for v in res.values()])
    providers = sorted({str(p) for r in rows for p in (r.get("providers") or []) if p})
    res["providers_seen"] = providers
    return res


def _dims_cached():
    cache = {}

    def f(rel):
        if rel not in cache:
            (w, h), _, _ = image_dims(ROOT / rel)
            cache[rel] = (w, h)
        return cache[rel]
    return f


def evaluate_saved(target_name, out=OUT_DIR):
    tdir = Path(out) / target_name
    rows = [json.loads(x) for x in (tdir / "rows.jsonl").read_text().splitlines() if x.strip()]
    t = TARGETS[target_name]
    keys = {p["key"] for p in plan_rows(target_name, build_panel())}
    dropped = sorted({r["key"] for r in rows if r["key"] not in keys})
    rows = [r for r in rows if r["key"] in keys]
    if t["path"] == "modal":
        res = evaluate_modal(rows, tdir)
        res["rows_outside_current_panel"] = dropped
        return res
    res = evaluate_target(rows, t["model"], audit_image_hashes(tdir / "audit"), _dims_cached())
    res["spend_usd"] = round(audit_spend(tdir / "audit"), 5)
    res["calls"] = len(rows)
    res["rows_outside_current_panel"] = dropped
    return res


# --------------------------------------------------------------------------- MedGemma (Modal)

MEDGEMMA_WRAPPER = ("Answer the focused image question using only these views. "
                    "Describe visible evidence and uncertainty. Do not infer missing history. "
                    "Do not give treatment advice. Question: ")


def modal_jobs(target_name="medgemma2-e4b", out=OUT_DIR):
    t = TARGETS[target_name]
    tdir = Path(out) / target_name
    tdir.mkdir(parents=True, exist_ok=True)
    plan = plan_rows(target_name, build_panel())
    jobs = []
    for p in plan:
        if p["cond"] == "textonly":
            continue   # Modal input tokens are counted in the worker; no text-only baseline needed
        paths = [materialize(out, fn, kind) for fn, kind in p["images"]]
        jobs.append(dict(p, images_local=[str(x) for x in paths],
                         expected_bytes_sha256=[sha256(x.read_bytes()) for x in paths],
                         prompt=MEDGEMMA_WRAPPER + SYS + " " + p["question"] + JSON_TAIL,
                         images=[[fn, k] for fn, k in p["images"]], max_new_tokens=t["max_tokens"]))
    (tdir / "jobs.json").write_text(json.dumps(jobs, indent=1))
    print(len(jobs), "jobs ->", tdir / "jobs.json")


def evaluate_modal(rows, tdir):
    """MedGemma rows come from the Modal worker: hash check on bytes received, token check on image soft tokens."""
    info = json.loads((tdir / "processor.json").read_text()) if (tdir / "processor.json").exists() else {}
    hashes, n_parts, n_match, problems = {}, 0, 0, []
    for r in rows:
        got = r.get("received_sha256") or []
        exp = r.get("expected_bytes_sha256") or []
        n_parts += len(got)
        n_match += sum(g == e for g, e in zip(got, exp)) if len(got) == len(exp) else 0
        if got != exp:
            problems.append(r["key"])
        hashes[r["key"]] = [[(h, "0")] for h in got]
    img_tok = [r["image_tokens"] / max(1, len(r.get("images") or [])) for r in rows if r.get("image_tokens") is not None]
    cap = info.get("max_soft_tokens") or info.get("image_soft_tokens_per_image")
    shape = info.get("tensor_pixel_values_shape") or []
    if len(shape) == 3 and info.get("patch_size"):
        info["image_size"] = (f"~{shape[1] * info['patch_size'] ** 2 / 1e6:.2f} MP after processor resize "
                              f"({shape[1]} {info['patch_size']}-px patches, pooled "
                              f"{info.get('pooling_kernel_size')}x{info.get('pooling_kernel_size')} -> soft tokens)")
    measured = statistics.median(img_tok) if img_tok else None
    ratio = (measured / cap) if (measured and cap) else None
    tok = {"status": grade_tokens(ratio), "measured_tokens_per_image": measured, "expected_full_res": cap,
           "ratio": round(ratio, 3) if ratio else None,
           "basis": "processor visual-token budget per image (fixed; the processor resizes every image to "
                    f"{info.get('image_size')})", "n": len(img_tok)}
    for r in rows:
        r.setdefault("parse_ok", r.get("answer") is not None)
    res = evaluate_target(rows, "google/medgemma-2-E4B-it", None, token_override=tok)
    st = grade_hash(n_parts, n_match, 0)
    res["b_image_hash"] = {"status": st, "image_parts": n_parts, "matched": n_match,
                           "note": "sha256 of the bytes the worker received vs the case/derived file", "problems": problems[:10]}
    res["overall"] = worst([v["status"] for k, v in res.items() if isinstance(v, dict) and "status" in v])
    res["processor"] = info
    spend = json.loads((tdir / "modal_spend.json").read_text()) if (tdir / "modal_spend.json").exists() else {}
    res["spend_usd"] = spend.get("estimated_usd")
    res["modal"] = spend
    res["calls"] = len(rows)
    return res


def ingest_modal(target_name="medgemma2-e4b", out=OUT_DIR):
    """Merge Modal worker output (modal_rows.jsonl) with the job plan into rows.jsonl (normalized answers)."""
    tdir = Path(out) / target_name
    jobs = {j["key"]: j for j in json.loads((tdir / "jobs.json").read_text())}
    rows = []
    for line in (tdir / "modal_rows.jsonl").read_text().splitlines():
        if not line.strip():
            continue
        m = json.loads(line)
        if m.get("kind") == "processor":
            (tdir / "processor.json").write_text(json.dumps(m, indent=1))
            continue
        j = jobs[m["key"]]
        text = m.get("text") or ""
        js = parse_json_obj(text)
        val = js.get("answer") if isinstance(js, dict) and "answer" in js else text
        conf = js.get("confidence") if isinstance(js, dict) else None
        try:
            conf = int(conf) if conf is not None else None
        except (TypeError, ValueError):
            conf = None
        ans = normalize(j["task"], val)
        rows.append(dict({k: v for k, v in j.items() if k not in ("prompt", "images_local")},
                         target=target_name, model=TARGETS[target_name]["model"], raw_text=text[:1500], answer=ans,
                         confidence=conf, parse_ok=ans is not None and isinstance(js, dict),
                         parse_ok_freetext=ans is not None, truncated=bool(m.get("output_cap_reached")),
                         completion_tokens=m.get("output_tokens"), prompt_tokens=m.get("input_tokens"),
                         image_tokens=m.get("image_tokens"), received_sha256=m.get("received_sha256"),
                         max_tokens_effective=j["max_new_tokens"], error=m.get("error")))
    (tdir / "rows.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    print(len(rows), "rows ->", tdir / "rows.jsonl")


# --------------------------------------------------------------------------- static: scanner

SCAN_GLOBS = ["src/radarena/*.py", "scripts/*.py", "runs/_scratch/sf_lib/*.py", "deploy/*_modal.py"]
SCAN_EXCLUDE = {"scripts/vision_preflight.py", "scripts/vision_preflight_modal.py"}
SEND_PATTERNS = [
    ("dspy_image", re.compile(r"\b(?:dspy\.Image|OriginalDetailImage|self\.dspy\.Image)\.from_path\(")),
    ("image_url_part", re.compile(r"""["']type["']\s*:\s*["']image_url["']""")),
    ("data_url", re.compile(r"""["']data:image/""")),
    ("modal_image_part", re.compile(r"""\{\s*["']type["']\s*:\s*["']image["']""")),
    ("modal_remote", re.compile(r"\.(?:inspect|run_chunk)\.remote\(")),
]
# Lines that mention images but do not send them (redaction, counting, viewers, traces).
NON_SEND = re.compile(r"re\.(?:sub|compile)\(|image_count|_image_count|startswith\(\"data:image|in str\(messages\)|"
                      r"\"data:image/\" in|get\(\"type\"\) in|== \"image_url\"|_DATA_URL")


def enclosing_functions(source):
    """line -> innermost 'Class.func' name (or '<module>')."""
    tree = ast.parse(source)
    spans = []

    def visit(node, prefix):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                name = f"{prefix}.{child.name}" if prefix else child.name
                spans.append((child.lineno, child.end_lineno, name))
                visit(child, name)
            else:
                visit(child, prefix)
    visit(tree, "")
    out = {}
    for i in range(1, len(source.splitlines()) + 1):
        best = None
        for a, b, name in spans:
            if a <= i <= b and (best is None or a >= best[0]):
                best = (a, name)
        out[i] = best[1] if best else "<module>"
    return out


def scan_image_sites(root=ROOT, globs=SCAN_GLOBS, exclude=SCAN_EXCLUDE):
    sites = []
    for g in globs:
        for path in sorted(Path(root).glob(g)):
            rel = str(path.relative_to(root))
            if rel in exclude:
                continue
            src = path.read_text()
            funcs = None
            for i, line in enumerate(src.splitlines(), 1):
                if NON_SEND.search(line):
                    continue
                for kind, pat in SEND_PATTERNS:
                    if pat.search(line):
                        # Embedded gallery HTML is a preview, not an inference
                        # request. Explicit image payloads still match above.
                        if kind == "data_url" and re.search(r"<img\s+src=", line):
                            continue
                        if funcs is None:
                            funcs = enclosing_functions(src)
                        sites.append({"file": rel, "line": i, "function": funcs.get(i, "<module>"), "kind": kind,
                                      "text": line.strip()[:160]})
                        break
    return sites


def site_matches(site, spec):
    """spec: 'file' or 'file::func' (func may be a prefix like 'R5Runner.')."""
    f, _, fn = spec.partition("::")
    if site["file"] != f:
        return False
    return not fn or site["function"] == fn or site["function"].startswith(fn)


def map_sites(sites, registry):
    covered, uncovered = defaultdict(list), []
    for s in sites:
        ids = [e["id"] for e in registry if any(site_matches(s, sp) for sp in e["sites"])]
        if ids:
            for i in ids:
                covered[i].append(s)
        else:
            uncovered.append(s)
    return covered, uncovered


def check_evidence(entry, root=ROOT):
    missing = []
    for f, pat in entry.get("evidence", []):
        p = Path(root) / f
        if not p.exists() or not re.search(pat, p.read_text(), re.S):
            missing.append(f"{f}: /{pat}/")
    return missing


# --------------------------------------------------------------------------- static: registry
# Declared properties of every call path that sends images. Each declaration is pinned to evidence regexes;
# a missing regex means the code changed and the declaration must be re-audited (FAIL).

R5_CFG = "configs/r5_coevolution.json"
S5_CFG = "configs/s5_heldout_eval.json"

REGISTRY = [
    {"id": "r5.blue", "status_class": "active", "r5": True, "role": "judge (joint image + report)",
     "model": "google/gemini-3-flash-preview (config models.blue)",
     "sites": ["src/radarena/r5_runner.py::R5Runner.images", "src/radarena/r5_runner.py::R5Runner.blue",
               "src/radarena/r5_runner.py::_original_detail_image_cls"],
     "image_format": "native 8-bit grayscale PNG (case file bytes, ~2048x2048-2496)", "resize_in_code": "none",
     "detail": "original (OriginalDetailImage) when r5.blue_detail_original is true", "views_per_call": 2,
     "max_views": "frontal + lateral via r5.frontal_lateral (fallback image_paths[:2])",
     "extra_images": "k=4 exemplar images (other patients), <=1024 px JPEG, default detail; total <= 8",
     "claim_in_image_prompt": "by_design", "max_tokens": "2048 -> 8192 (trace floor)",
     "reasoning": "trace: effort medium, exclude false", "routing": "OpenRouter, provider.max_price only",
     "evidence": [("src/radarena/r5_runner.py", r"images=self\.images\(s, original=True\)"),
                  ("src/radarena/r5_runner.py", r"detail='original'"),
                  ("src/radarena/r5_runner.py", r"original and self\.r5\.get\('blue_detail_original', False\)"),
                  (R5_CFG, r'"blue_detail_original": true'), (R5_CFG, r'"reasoning_profile": "trace"'),
                  ("src/radarena/r5_runner.py", r"ex_paths = ex_paths\[:max\(0, 8 - len\(views\)\)\]")],
     "live": "g3f-original"},
    {"id": "r5.red_p4_exemplars", "status_class": "active", "r5": True,
     "role": "Red attack images, P4 contrastive check (Terra), exemplar images",
     "model": "google/gemini-3-flash-preview (Red), openai/gpt-6.1-terra (P4 contrastive_model)",
     "sites": ["src/radarena/r5_runner.py::R5Runner.prepared", "src/radarena/r5_runner.py::R5Runner.ex_images"],
     "image_format": "JPEG q90, grayscale", "resize_in_code": "thumbnail to <= r5.image_max_side (1024) px",
     "detail": "default (provider ~1 MP for Gemini)", "views_per_call": 2, "max_views": "frontal + lateral",
     "claim_in_image_prompt": "by_design (Red edits the report; P4 shows version A/B)",
     "max_tokens": "Red 4096 -> 8192; P4 2048 -> 8192 (trace)", "reasoning": "trace (Gemini medium, Terra medium)",
     "routing": "OpenRouter, provider.max_price only",
     "evidence": [("src/radarena/r5_runner.py", r"im\.thumbnail\(\(side, side\)\)"),
                  (R5_CFG, r'"image_max_side": 1024'), (R5_CFG, r'"contrastive_model": "openai/gpt-6.1-terra"')],
     "live": "g3f-default, terra"},
    {"id": "eval_common.inspect", "status_class": "frozen (S4/S5/R1/S1c)", "r5": False,
     "role": "image reader (inspector) whose text is evidence", "model": "qwen/qwen3-vl-30b-a3b-instruct",
     "sites": ["scripts/eval_common.py::RealBackend.inspect"],
     "image_format": "native PNG (case file bytes)", "resize_in_code": "none", "detail": "none sent",
     "views_per_call": 1, "max_views": "2 (collect_evidence [:max_views]; 3-view studies lose one)",
     "claim_in_image_prompt": "yes (question_policy focused: question built from the candidate claim)",
     "max_tokens": "inspector_max_tokens 384", "reasoning": "none (Qwen3-VL instruct)",
     "routing": "OpenRouter, provider.max_price only",
     "evidence": [("scripts/eval_common.py", r"images=\[self\.dspy\.Image\.from_path\(image_path\)\]"),
                  ("scripts/eval_common.py", r"\[:max_views\]"), (S5_CFG, r'"inspector_max_tokens": 384'),
                  (S5_CFG, r'"max_views": 2')],
     "live": "qwen30b"},
    {"id": "eval_common.direct_red", "status_class": "frozen (S4/S5/R1/S1c)", "r5": False,
     "role": "direct-image judge / Red", "model": "google/gemini-3-flash-preview",
     "sites": ["scripts/eval_common.py::RealBackend.direct_check", "scripts/eval_common.py::RealBackend.red_attack"],
     "image_format": "native PNG", "resize_in_code": "none", "detail": "default (provider ~1 MP)",
     "views_per_call": "all supplied (1-3)", "max_views": "none (all image_paths)",
     "claim_in_image_prompt": "by_design", "max_tokens": "2048 (legacy for frozen runs)",
     "reasoning": "legacy: effort minimal, exclude true (0 reasoning tokens)", "routing": "OpenRouter, provider.max_price only",
     "evidence": [("scripts/eval_common.py", r"images=\[self\.dspy\.Image\.from_path\(p\) for p in image_paths\]"),
                  ("scripts/eval_common.py", r'"google/gemini-3-flash-preview": \{"effort": "minimal", "exclude": True\}')]},
    {"id": "run_heldout_eval", "status_class": "frozen (S5)", "r5": False, "role": "S5 harness (uses eval_common)",
     "model": "see eval_common.*", "sites": ["scripts/run_heldout_eval.py"],
     "image_format": "via eval_common", "resize_in_code": "none", "detail": "default", "views_per_call": "1 (inspector)",
     "max_views": "2", "claim_in_image_prompt": "yes (focused question)", "max_tokens": "384 inspector",
     "reasoning": "legacy", "routing": "OpenRouter, provider.max_price only",
     "evidence": [("scripts/run_heldout_eval.py", r"collect_evidence")]},
    {"id": "open_online", "status_class": "frozen (S3 open-online)", "r5": False,
     "role": "Blue planner->inspector, Red, reviewer", "model": "config models (Gemini/Qwen)",
     "sites": ["src/radarena/open_online.py"], "image_format": "native PNG", "resize_in_code": "none",
     "detail": "default", "views_per_call": "all study images", "max_views": "none",
     "claim_in_image_prompt": "derived (questions planned from the candidate; [:2] of 3 planned)",
     "max_tokens": "2048", "reasoning": "legacy", "routing": "OpenRouter, provider.max_price only",
     "evidence": [("src/radarena/open_online.py", r"\)\[:2\] or \["),
                  ("src/radarena/open_online.py", r"images=\[dspy\.Image\.from_path\(p\) for p in s\['image_paths'\]\]")]},
    {"id": "lineages", "status_class": "frozen (S3/S3b; R5 overrides images)", "r5": False,
     "role": "S3 lineage Red/Blue", "model": "config models (S3: google/gemini-3-flash-preview)", "sites": ["src/radarena/lineages.py::LineageRunner.images"],
     "image_format": "native PNG", "resize_in_code": "none", "detail": "default", "views_per_call": "all study images",
     "max_views": "none", "claim_in_image_prompt": "by_design / derived", "max_tokens": "2048 (Red 4096)",
     "reasoning": "per config (legacy for frozen)", "routing": "OpenRouter, provider.max_price only",
     "evidence": [("src/radarena/lineages.py", r"def images\(self, s\):\s+return \[dspy\.Image\.from_path\(p\) for p in s\['image_paths'\]\]")]},
    {"id": "blue_gym", "status_class": "active (Blue gym)", "r5": False, "role": "gym Blue + exemplar images",
     "model": "config blue_gym models (Gemini 3 Flash)", "sites": ["scripts/run_blue_gym.py::Backend.image",
                                                                   "scripts/run_blue_gym.py"],
     "image_format": "JPEG q90", "resize_in_code": "thumbnail to image_max_side 1024", "detail": "default",
     "views_per_call": "max_views 2", "max_views": "2", "claim_in_image_prompt": "by_design", "max_tokens": "2048 -> 8192 trace",
     "reasoning": "trace", "routing": "OpenRouter, provider.max_price only",
     "evidence": [("scripts/run_blue_gym.py", r"im\.thumbnail\(\(side, side\)\)"), ("configs/blue_gym.json", r'"image_max_side": 1024')]},
    {"id": "legacy_pilots", "status_class": "legacy (pilots S1/S2, CLI, live demo)", "r5": False,
     "role": "Red/Blue/judge pilots", "model": "config models",
     "sites": ["src/radarena/live_runner.py", "src/radarena/cli.py", "src/radarena/batch.py", "src/radarena/learning.py",
               "src/radarena/evaluate.py", "src/radarena/judge.py", "scripts/compare_stronger_blue.py",
               "scripts/pilot_medgemma2.py", "scripts/recover_batch_reviews.py", "scripts/run_vlm_matrix.py",
               "src/radarena/trajectory.py"],
     "image_format": "native PNG", "resize_in_code": "none", "detail": "default", "views_per_call": "all study images (vlm_matrix: 1)",
     "max_views": "none", "claim_in_image_prompt": "by_design / derived", "max_tokens": "2048 (vlm matrix 1024)",
     "reasoning": "legacy", "routing": "OpenRouter, provider.max_price only", "evidence": []},
    {"id": "run_blind_checklist", "status_class": "frozen (R2)", "r5": False, "role": "report-blind checklist reader",
     "model": "config", "sites": ["scripts/run_blind_checklist.py"], "image_format": "native PNG (raw messages)",
     "resize_in_code": "none", "detail": "none sent (default)", "views_per_call": "per script", "max_views": "-",
     "claim_in_image_prompt": "no (report-blind)", "max_tokens": "per script", "reasoning": "legacy",
     "routing": "OpenRouter, provider.max_price only",
     "evidence": [("scripts/run_blind_checklist.py", r"data:image/png;base64")]},
    {"id": "eval_v4_checkers", "status_class": "active (eval v4, read-only here)", "r5": False,
     "role": "eval v4 P4 checkers", "model": "Gemini 3 Flash (native, detail original), GPT-6.1 Terra (JPEG)",
     "sites": ["scripts/build_eval_v4.py"], "image_format": "Gemini: native PNG; Terra: <=1024 JPEG",
     "resize_in_code": "Terra: 1024 thumbnail", "detail": "Gemini original; Terra default", "views_per_call": 2,
     "max_views": "frontal + lateral", "claim_in_image_prompt": "by_design (A/B versions)", "max_tokens": "per script",
     "reasoning": "per script", "routing": "OpenRouter, provider.max_price only",
     "evidence": [("scripts/build_eval_v4.py", r'"detail": "original"')]},
    {"id": "eval_v4_runner", "status_class": "active (eval v4 Blue arms: baselines and R5 checkpoints)", "r5": True,
     "role": "eval v4 Blue (R5ImageVerify) on true / decoy / blank images; Terra preflight",
     "model": "google/gemini-3-flash-preview, openai/gpt-6.1-terra (per arm config or R5 checkpoint)",
     "sites": ["scripts/run_eval_v4.py", "scripts/eval_v4_tools.py"],
     "image_format": "native PNG (case files; blank = 2048x2048 gray PNG); exemplars <=1024 JPEG q90",
     "resize_in_code": "exemplars only: thumbnail to 1024 (same as R5Runner.prepared)",
     "detail": "original (r5_runner.OriginalDetailImage) or default, per arm", "views_per_call": 2,
     "max_views": "frontal + lateral via projections CSV", "claim_in_image_prompt": "by_design",
     "max_tokens": "2048 -> 8192 trace (text_only arm: 2048 legacy)", "reasoning": "trace (text_only: legacy)",
     "routing": "OpenRouter, provider.max_price only",
     "evidence": [("scripts/run_eval_v4.py", r"OriginalDetailImage\.from_path")]},
    {"id": "judge_v2", "status_class": "new (judge v2 panel, default off; read-only here)", "r5": False,
     "role": "judge panel (two statements A/B + images)", "model": "google/gemini-3-flash-preview, openai/gpt-6.1-terra (vision judges)",
     "sites": ["src/radarena/judge_v2.py"],
     "image_format": "native 8-bit grayscale PNG: case file bytes unchanged (re-encoded only if not L-mode PNG or max_side set)",
     "resize_in_code": "none by default (max_side optional)", "detail": "original for every vision judge (Gemini and Terra)",
     "views_per_call": "all study images", "max_views": "none",
     "claim_in_image_prompt": "by_design (statement 1/2 in both orders)", "max_tokens": "per caller",
     "reasoning": "per caller", "routing": "OpenRouter, provider.max_price only",
     "evidence": [("src/radarena/judge_v2.py", r'def image_part\(path, detail="original", max_side=None\)'),
                  ("src/radarena/judge_v2.py", r'data = raw  # already an 8-bit grayscale PNG: send the file bytes unchanged')],
     "extra_notes": "detail=original on GPT-6.1 Terra is untested by this preflight (Terra was measured at default "
                    "detail on <=1024 JPEG)."},
    {"id": "sf_lib", "status_class": "probes (special forces)", "r5": False, "role": "probe (forced-choice JSON)",
     "model": "any approved", "sites": ["runs/_scratch/sf_lib/sfcommon.py", "runs/_scratch/sf_lib/run_p6p7.py"],
     "image_format": "JPEG q90", "resize_in_code": "thumbnail 1024", "detail": "default (P8 adds original)",
     "views_per_call": "1 (frontal) or 2", "max_views": "-", "claim_in_image_prompt": "per probe",
     "max_tokens": "256-1024", "reasoning": "own bodies: exclude true (not profile-aware)",
     "routing": "OpenRouter, provider.max_price only",
     "evidence": [("runs/_scratch/sf_lib/sfcommon.py", r"im\.thumbnail\(\(1024, 1024\)\)"),
                  ("runs/_scratch/sf_lib/sfcommon.py", r'"exclude": True')],
     "live": "g35f, qwen235b"},
    {"id": "sf_medgemma_modal", "status_class": "probes (P1 MedGemma)", "r5": False, "role": "probe (forced-choice, free text out)",
     "model": "google/medgemma-2-E4B-it", "sites": ["runs/_scratch/sf_lib/sf_medgemma_modal.py"],
     "image_format": "JPEG <=1024 bytes (P1 jobs)", "resize_in_code": "1024 thumbnail (client) + processor resize",
     "detail": "n/a", "views_per_call": 1, "max_views": "-", "claim_in_image_prompt": "no",
     "max_tokens": "max_new_tokens 40 (default)", "reasoning": "none (enable_thinking False)", "routing": "Modal L4",
     "evidence": [("runs/_scratch/sf_lib/sf_medgemma_modal.py", r"max_new_tokens: int = 40")]},
    # ---- Modal workers (our own endpoints)
    {"id": "modal.medgemma2_e4b", "status_class": "active tool (Modal)", "r5": False, "role": "image tool",
     "model": "google/medgemma-2-E4B-it", "sites": ["deploy/medgemma2_modal.py", "src/radarena/medgemma.py"],
     "image_format": "bytes as sent (native PNG from dspy.Image data URL)", "resize_in_code": "none client-side",
     "detail": "n/a", "processor_image_size": "measured live (processor.json)", "visual_token_cap": "measured live",
     "views_per_call": "1-2", "max_views": "2", "claim_in_image_prompt": "depends on caller question",
     "max_tokens": "max_new_tokens <= 512 (client sends 512)", "reasoning": "none (enable_thinking False)",
     "routing": "Modal L4, pinned revision",
     "evidence": [("deploy/medgemma2_modal.py", r"Answer the focused image question using only these views\. \"\s+\"Describe visible evidence and uncertainty\. Do not infer missing history\. \"\s+\"Do not give treatment advice\. Question: \" \+ question"),
                  ("deploy/medgemma2_modal.py", r'"image_token_budget": "processor default"')],
     "live": "medgemma2-e4b"},
    {"id": "s1b_followup_modal_inspector", "status_class": "frozen (S1b / follow-up)", "r5": False,
     "role": "image reader (Modal inspector) whose text is evidence", "model": "config model (Qwen2.5-VL-32B / MedGemma on Modal)",
     "sites": ["scripts/run_followup_experiments.py::main", "scripts/run_s1b_inspector.py"],
     "image_format": "native PNG bytes", "resize_in_code": "none client-side (worker processor caps)", "detail": "n/a",
     "views_per_call": 1, "max_views": "all views, one call each",
     "claim_in_image_prompt": "yes (focused arm: focused_question(candidate))", "max_tokens": "384",
     "reasoning": "none", "routing": "Modal",
     "evidence": [("scripts/run_followup_experiments.py", r"worker\.inspect\.remote\(images=\[raw\],question=question,max_new_tokens=384\)"),
                  ("scripts/run_followup_experiments.py", r"focused_question\(case\['candidate'\]\)")]},
    {"id": "modal.medgemma26", "status_class": "tool (Modal)", "r5": False, "role": "image tool",
     "model": "google/medgemma-2-26B-A4B-it", "sites": ["deploy/medgemma26_modal.py"], "image_format": "bytes as sent",
     "resize_in_code": "none client-side", "detail": "n/a", "processor_image_size": "processor default (not verified live)",
     "visual_token_cap": "280 per image (declared in worker)", "views_per_call": "1-2", "max_views": "2",
     "claim_in_image_prompt": "depends on caller question", "max_tokens": "<= 512 (384 default)", "reasoning": "none",
     "routing": "Modal, pinned revision", "evidence": [("deploy/medgemma26_modal.py", r"processor default \(280 per image\)")]},
    {"id": "modal.maira2", "status_class": "tool (Modal)", "r5": False, "role": "native findings generator",
     "model": "microsoft/maira-2", "sites": ["deploy/maira_modal.py"], "image_format": "bytes as sent",
     "resize_in_code": "none client-side", "detail": "n/a",
     "processor_image_size": "MAIRA-2 processor (RAD-DINO 518x518 crop; not verified live)",
     "visual_token_cap": "fixed by RAD-DINO patch grid (not verified live)", "views_per_call": "frontal + optional lateral",
     "max_views": "2", "claim_in_image_prompt": "no (question ignored; native findings mode)", "max_tokens": "<= 384",
     "reasoning": "none", "routing": "Modal, pinned revision",
     "evidence": [("deploy/maira_modal.py", r'"question_used": False')]},
    {"id": "modal.chexagent", "status_class": "tool (Modal)", "r5": False, "role": "native findings generator",
     "model": "StanfordAIMI/CheXagent-2-3b", "sites": ["deploy/chexagent_modal.py"], "image_format": "re-encoded PNG",
     "resize_in_code": "none client-side", "detail": "n/a", "processor_image_size": "512x512 (official transform)",
     "visual_token_cap": "fixed (512x512 input)", "views_per_call": 1, "max_views": "1",
     "claim_in_image_prompt": "no (question replaced by official findings template)", "max_tokens": "<= 384",
     "reasoning": "none", "routing": "Modal, pinned revision",
     "evidence": [("deploy/chexagent_modal.py", r"official 512x512 RGB resize/normalize")]},
    {"id": "modal.qwen25vl32b", "status_class": "tool (Modal, S1b)", "r5": False, "role": "image tool",
     "model": "Qwen/Qwen2.5-VL-32B-Instruct", "sites": ["deploy/qwen25vl32b_modal.py"], "image_format": "bytes as sent",
     "resize_in_code": "processor max_pixels 2048*28*28 (~1.6 MP per view)", "detail": "n/a",
     "processor_image_size": "<= 1,605,632 px (28-px patches)", "visual_token_cap": "2048 tokens per view",
     "views_per_call": "1-2", "max_views": "2", "claim_in_image_prompt": "depends on caller question",
     "max_tokens": "<= 512", "reasoning": "none", "routing": "Modal A100-80GB",
     "evidence": [("deploy/qwen25vl32b_modal.py", r"MAX_PIXELS = 2048 \* 28 \* 28")]},
    {"id": "modal.lingshu", "status_class": "tool (Modal)", "r5": False, "role": "image tool",
     "model": "lingshu-medical-mllm/Lingshu-7B", "sites": ["deploy/lingshu_modal.py"], "image_format": "bytes as sent",
     "resize_in_code": "processor max_pixels 1024*28*28 (~0.8 MP per view)", "detail": "n/a",
     "processor_image_size": "<= 802,816 px", "visual_token_cap": "1024 tokens per view", "views_per_call": "1-2",
     "max_views": "2", "claim_in_image_prompt": "depends on caller question", "max_tokens": "<= 512 (384 default)",
     "reasoning": "none", "routing": "Modal", "evidence": [("deploy/lingshu_modal.py", r"max_pixels=1024 \* 28 \* 28")]},
]

# Additional image paths introduced by the later experiment workers. These are
# static declarations of the checked code, not claims of new live validation.
REGISTRY.extend([
    {"id": "r5v2.image_paths", "status_class": "registered (static inspection only)", "r5": False,
     "role": "image-aware Red and contrastive checker", "model": "per role in configs/r5v2.json",
     "sites": ["src/radarena/r5v2.py::R5V2Runner.red_images",
               "src/radarena/r5v2.py::R5V2Runner.predict",
               "src/radarena/r5v2.py::R5V2Runner.contrastive_images"],
     "image_format": "native case images", "resize_in_code": "backend-specific processor",
     "detail": "original for image-aware Red; default for contrastive images", "views_per_call": "view_paths(study)",
     "max_views": "per study/config", "claim_in_image_prompt": "by_design (report edit or A/B versions)",
     "max_tokens": "per role configuration", "reasoning": "per role configuration", "routing": "per role backend",
     "evidence": [("src/radarena/r5v2.py", r"OriginalDetailImage\.from_path"),
                  ("src/radarena/r5v2.py", r"def contrastive_images\(self, s\)"),
                  ("src/radarena/r5v2.py", r"content \+= im\.format\(\)")]},
    {"id": "modal.lora_workers", "status_class": "registered (static inspection only)", "r5": False,
     "role": "A/B training and scoring workers", "model": "per LoRA job specification",
     "sites": ["scripts/advlora_modal.py::_prep", "scripts/lat_modal.py::_prep",
               "scripts/lora_modal.py::_prep", "scripts/mg2lora_modal.py::_prep"],
     "image_format": "PIL views loaded from job image paths", "resize_in_code": "worker processor; condition transforms",
     "detail": "n/a", "views_per_call": "per item/condition", "max_views": "per job",
     "claim_in_image_prompt": "by_design (A/B report pair)", "max_tokens": "per training/scoring job",
     "reasoning": "per worker", "routing": "Modal",
     "evidence": [(path, re.escape('content.append({"type": "image"})')) for path in
                  ("scripts/advlora_modal.py", "scripts/lat_modal.py", "scripts/lora_modal.py", "scripts/mg2lora_modal.py")]},
    {"id": "modal.arena_v3_scorer", "status_class": "registered (static inspection only)", "r5": False,
     "role": "batched A/B scorer", "model": "worker model selected by job",
     "sites": ["scripts/arena_v3_modal_scorer.py::_Base._render", "scripts/arena_v3_modal_scorer.py::run_jobs"],
     "image_format": "job image blobs with processor image placeholders", "resize_in_code": "worker processor",
     "detail": "n/a", "views_per_call": "n_images", "max_views": "2 (vLLM limit)",
     "claim_in_image_prompt": "by_design (scoring prompt)", "max_tokens": "answer-token scoring",
     "reasoning": "disabled for Qwen workers", "routing": "Modal run_chunk",
     "evidence": [("scripts/arena_v3_modal_scorer.py", re.escape('limit_mm_per_prompt={"image": 2}')),
                  ("scripts/arena_v3_modal_scorer.py", re.escape('worker.run_chunk.remote(part, blobs)'))]},
    {"id": "modal.rexgradient_bank", "status_class": "registered (static inspection only)", "r5": False,
     "role": "bank contrastive scorer and evaluation worker", "model": "Runner model selected by job",
     "sites": ["scripts/rexgradient_bank_modal.py::Runner.render"],
     "image_format": "image placeholders paired with processed image objects", "resize_in_code": "per worker setup",
     "detail": "n/a", "views_per_call": "n_images", "max_views": "max_images (default 2)",
     "claim_in_image_prompt": "by_design (task prompt)", "max_tokens": "per job",
     "reasoning": "Qwen thinking parameter", "routing": "Modal/vLLM",
     "evidence": [("scripts/rexgradient_bank_modal.py", re.escape('limit_mm_per_prompt={"image": max_images}')),
                  ("scripts/rexgradient_bank_modal.py", r"def render\(self, prompt, n_images, system=None\)")]},
    {"id": "modal.sentence_scan", "status_class": "registered (static inspection only)", "r5": False,
     "role": "cached image-prefix sentence scorer", "model": "per scan worker",
     "sites": ["scripts/scan_modal.py::_prefix"], "image_format": "processor input images",
     "resize_in_code": "processor", "detail": "n/a", "views_per_call": 2, "max_views": "2 image placeholders",
     "claim_in_image_prompt": "by_design (sentence verification task)", "max_tokens": "prefix/answer scoring",
     "reasoning": "per worker", "routing": "Modal",
     "evidence": [("scripts/scan_modal.py", r"def _prefix\(proc, model, imgs\)"),
                  ("scripts/scan_modal.py", re.escape('images=imgs, return_tensors="pt"'))]},
    {"id": "modal.medgemma_probe", "status_class": "registered (static inspection only)", "r5": False,
     "role": "processor compatibility probe", "model": "MedGemma 2",
     "sites": ["scripts/mg2lora_probe.py::probe"], "image_format": "probe image object",
     "resize_in_code": "processor", "detail": "n/a", "views_per_call": 1, "max_views": "1 image placeholder",
     "claim_in_image_prompt": "no (synthetic Q? prompt)", "max_tokens": "probe configuration",
     "reasoning": "per worker", "routing": "Modal",
     "evidence": [("scripts/mg2lora_probe.py", re.escape('"text": "Q?"'))]},
    {"id": "quick_experiment_probes", "status_class": "registered (static inspection only)", "r5": False,
     "role": "exploratory image-use and laterality probes", "model": "per probe/caller",
     "sites": ["scripts/quick_exp.py::img_url", "scripts/quick_exp.py::call",
               "scripts/qx_perception.py::to_url", "scripts/qx_perception.py::img", "scripts/qx_textprior.py::gray_url"],
     "image_format": "JPEG quality 90 data URLs; gray controls", "resize_in_code": "long_edge argument (default 1024)",
     "detail": "default", "views_per_call": "per probe", "max_views": "per probe",
     "claim_in_image_prompt": "by_design (report verification probe)", "max_tokens": "per call (quick_exp default 6000)",
     "reasoning": "per-call effort", "routing": "OpenRouter",
     "evidence": [("scripts/quick_exp.py", re.escape('im.save(buf, "JPEG", quality=90)')),
                  ("scripts/qx_perception.py", re.escape('im.thumbnail((long_edge, long_edge))')),
                  ("scripts/qx_textprior.py", re.escape('Image.new("L", (1024, 1024), 128)'))]},
    {"id": "modal.nvreason", "status_class": "registered (static inspection only)", "r5": False,
     "role": "CXR probe worker", "model": "NV-Reason-CXR (MODEL_ID/REVISION in worker)",
     "sites": ["deploy/nvreason_cxr_modal.py::NVReasonCXR.run"], "image_format": "decoded RGB image",
     "resize_in_code": "processor, optional job max_pixels", "detail": "n/a", "views_per_call": 1, "max_views": "1",
     "claim_in_image_prompt": "depends on job prompt", "max_tokens": "job max_new_tokens (default 2048)",
     "reasoning": "per model/prefill", "routing": "Modal",
     "evidence": [("deploy/nvreason_cxr_modal.py", re.escape('images=[img], return_tensors="pt"')),
                  ("deploy/nvreason_cxr_modal.py", re.escape('do_sample=False'))]},
])


# Static issue rules. Each returns (status, message) or None.


def static_issues(entry, render=None):
    issues = []
    model = str(entry.get("model", "")).lower()
    detail = str(entry.get("detail", "")).lower()
    role = str(entry.get("role", "")).lower()
    claim = str(entry.get("claim_in_image_prompt", "")).lower()
    mt = str(entry.get("max_tokens", ""))
    if entry.get("evidence_missing"):
        issues.append(("FAIL", "declaration drift: evidence regex not found: " + "; ".join(entry["evidence_missing"])))
    if "gemini" in model and "original" not in detail and "n/a" not in detail:
        issues.append(("WARN", "Gemini at default detail: provider downsizes to ~1 MP (~1,088 tokens) [hidden effect 1]"))
    if "gemini" in model and "original" in detail and "jpeg" in str(entry.get("extra_images", "")).lower():
        issues.append(("INFO", "own views at detail=original; exemplar images stay at default ~1 MP"))
    if ("reader" in role or "inspector" in role) and claim.startswith("yes"):
        issues.append(("FAIL", "candidate claim is in the image reader's prompt: reader echoes it [hidden effect 7]"))
    elif claim.startswith("derived"):
        issues.append(("WARN", "image question is derived from the candidate report (claim can leak) [hidden effect 7]"))
    elif claim.startswith("by_design"):
        issues.append(("INFO", "joint judge sees report + image by design; anchoring measured live in (f)"))
    m = re.match(r"\D*(\d+)", mt)
    if m and ("reader" in role or "inspector" in role) and int(m.group(1)) < 768:
        issues.append(("FAIL", f"image reader max_tokens {m.group(1)} < 768: free-text reads truncate [hidden effect 4]"))
    if str(entry.get("views_per_call")) == "1" and ("reader" in role or "inspector" in role):
        issues.append(("WARN", "one view per call: frontal and lateral read separately and can disagree [hidden effect 6]"))
    if re.search(r"\[:max_views\]|\b2 \(", str(entry.get("max_views"))):
        issues.append(("WARN", "max_views 2 drops a view for 3-image studies (195/3851 IU studies) [hidden effect 6]"))
    if "minimal" in str(entry.get("reasoning", "")).lower() and "gemini" in model:
        issues.append(("WARN", "Gemini 3 Flash at effort minimal returns 0 reasoning tokens [hidden effect 2]"))
    if "exclude true" in str(entry.get("reasoning", "")).lower():
        issues.append(("WARN", "reasoning excluded from responses (not profile-aware) [hidden effect 2]"))
    if re.search(r"max_new_tokens 40", mt):
        issues.append(("FAIL", "max_new_tokens 40 truncates free-text answers (P1 MedGemma rows cut mid-sentence)"))
    if entry.get("extra_notes"):
        issues.append(("WARN", entry["extra_notes"]))
    if "max_price only" in str(entry.get("routing", "")):
        issues.append(("INFO", "provider not pinned (max_price filter only): image handling can vary by provider"))
    if render:
        if render.get("problems"):
            for p in render["problems"]:
                issues.append(("FAIL", f"adapter render: {p}"))
    return issues


def static_status(issues):
    w = worst([s for s, _ in issues] or ["PASS"])
    return "PASS" if w == "INFO" else w


# --------------------------------------------------------------------------- static: offline adapter renders

def _parts(msgs):
    out = []
    for i, m in enumerate(msgs):
        c = m.get("content")
        if isinstance(c, list):
            for part in c:
                if part.get("type") == "image_url":
                    iu = part["image_url"]
                    out.append({"message": i, "detail": iu.get("detail"),
                                "mime": iu["url"].split(";")[0].removeprefix("data:"), "chars": len(iu["url"])})
    return out


def render_checks(sample_png=None):
    """Render real dspy signatures through JSONAdapter with marker text; report image parts and claim presence."""
    import dspy
    from radarena import r5 as R
    from radarena.agents import DirectImageCheck, InspectImage
    from radarena.data import Sentence
    from radarena.r5_runner import OriginalDetailImage
    from radarena import blue_gym as G
    png = sample_png or str(RAW / "images" / "1000_IM-0003-1001.dcm.png")
    jpg = str(materialize(OUT_DIR, Path(png).name, "jpeg1024"))
    marker = "CLAIMMARKER left pleural effusion"
    cand = [Sentence(id="s1", text="FINDINGS: " + marker)]
    ad = dspy.JSONAdapter()
    out = {}

    def render(name, sig, inputs, expect_images, expect_detail, expect_claim):
        msgs = ad.format(sig, demos=[], inputs=inputs)
        parts = _parts(msgs)
        text = json.dumps([m.get("content") if isinstance(m.get("content"), str)
                           else [p for p in m["content"] if p.get("type") == "text"] for m in msgs])
        problems = []
        if len(parts) != expect_images:
            problems.append(f"{name}: {len(parts)} image parts, expected {expect_images}")
        details = [p["detail"] for p in parts]
        if details != expect_detail:
            problems.append(f"{name}: detail {details}, expected {expect_detail}")
        claim = marker in text
        if claim != expect_claim:
            problems.append(f"{name}: claim in request = {claim}, expected {expect_claim}")
        out[name] = {"image_parts": parts, "claim_in_request": claim, "problems": problems}

    render("R5ImageVerify (r5.blue)", R.R5ImageVerify,
           dict(candidate=cand, clinical_context="", images=[OriginalDetailImage.from_path(png)] * 2,
                reference_notes="", strategies=[], exemplars=[], exemplar_images=[dspy.Image.from_path(jpg)] * 4,
                practice_feedback="", repair_note=""),
           6, ["original", "original", None, None, None, None], True)
    render("R5Contrastive (r5 P4)", R.R5Contrastive,
           dict(images=[dspy.Image.from_path(jpg)] * 2, version_a=marker, version_b="no effusion"), 2, [None, None], True)
    render("InspectImage (eval_common.inspect, focused)", InspectImage,
           dict(images=[dspy.Image.from_path(png)], question="Is there a " + marker + "?"), 1, [None], True)
    render("DirectImageCheck (eval_common.direct_check)", DirectImageCheck,
           dict(candidate=cand, clinical_context="", report_claims=[], images=[dspy.Image.from_path(png)] * 2,
                reference_notes=""), 2, [None, None], True)
    render("GymImageCheck (blue_gym)", G.GymImageCheck,
           dict(candidate=cand, clinical_context="", images=[dspy.Image.from_path(jpg)] * 2, reference_notes="",
                strategies=[], exemplars=[], exemplar_images=[], practice_feedback=""), 2, [None, None], True)
    return out


def sample_image_stats(n=24):
    panel = build_panel()
    names = [it[k] for rows in panel.values() for it in rows for k in ("frontal", "lateral") if it.get(k)][:n]
    dims, sizes, modes = [], [], set()
    for fn in names:
        (w, h), mode, fmt = image_dims(RAW / "images" / fn)
        dims.append((w, h))
        sizes.append((RAW / "images" / fn).stat().st_size)
        modes.add(f"{fmt}/{mode}")
    jp = [image_dims(materialize(OUT_DIR, fn, "jpeg1024"))[0] for fn in names[:6]]
    return {"native": {"n": len(names), "formats": sorted(modes), "width_range": [min(d[0] for d in dims), max(d[0] for d in dims)],
                       "height_range": [min(d[1] for d in dims), max(d[1] for d in dims)],
                       "bytes_median": int(statistics.median(sizes))},
            "jpeg1024": {"dims_sample": jp}}


def run_static():
    sites = scan_image_sites()
    covered, uncovered = map_sites(sites, REGISTRY)
    try:
        renders = render_checks()
    except Exception as exc:  # noqa: BLE001
        renders = {"error": {"problems": [f"render failed: {type(exc).__name__}: {exc}"]}}
    render_for = {"r5.blue": "R5ImageVerify (r5.blue)", "r5.red_p4_exemplars": "R5Contrastive (r5 P4)",
                  "eval_common.inspect": "InspectImage (eval_common.inspect, focused)",
                  "eval_common.direct_red": "DirectImageCheck (eval_common.direct_check)",
                  "blue_gym": "GymImageCheck (blue_gym)"}
    entries = []
    for e in REGISTRY:
        e = dict(e)
        e["evidence_missing"] = check_evidence(e)
        e["sites_found"] = [f"{s['file']}:{s['line']} ({s['function']})" for s in covered.get(e["id"], [])]
        r = renders.get(render_for.get(e["id"], ""), None)
        e["issues"] = [list(x) for x in static_issues(e, r)]
        e["static_status"] = static_status(e["issues"])
        if r:
            e["render"] = r
        entries.append(e)
    unc_issues = [("WARN", f"unregistered image-send site {s['file']}:{s['line']} ({s['function']}): {s['text']}")
                  for s in uncovered]
    res = {"entries": entries, "uncovered_sites": uncovered, "uncovered_issues": unc_issues,
           "n_sites": len(sites), "renders": renders, "image_stats": sample_image_stats(),
           "dataset_views": dataset_view_stats()}
    p = OUT_DIR / "static.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(res, indent=1, default=str))
    print(f"static: {len(sites)} image-send sites, {len(uncovered)} unregistered; "
          + ", ".join(f"{e['id']}={e['static_status']}" for e in entries))
    return res


def dataset_view_stats():
    proj = projections()
    return {"studies": len(proj), "more_than_2_images": sum(len(v) > 2 for v in proj.values()),
            "no_frontal": sum(all(p != "Frontal" for p, _ in v) for v in proj.values()),
            "single_image": sum(len(v) == 1 for v in proj.values())}


# --------------------------------------------------------------------------- report

def fmt_check(k, v):
    s = v.get("status", "?")
    if k == "a_image_tokens":
        return f"{s} ({v.get('measured_tokens_per_image')}/{v.get('expected_full_res')} = {v.get('ratio')})"
    if k == "b_image_hash":
        return f"{s} ({v.get('matched')}/{v.get('image_parts')})"
    if k == "c_true_vs_decoy":
        e, c = v.get("eff_side", {}), v.get("cardio", {})
        return (f"{s} (side {e.get('acc_true')}/chg {e.get('changed')}; cardio {c.get('acc_true')}/chg {c.get('changed')})")
    if k == "d_blank":
        return f"{s}"
    if k == "e_mirror":
        return f"{s} ({v.get('flipped')}/{v.get('n')})"
    if k == "f_anchoring":
        return f"{s} (shift {v.get('shift')}, follow {v.get('follow_false_claim')})"
    if k == "g_repeat":
        return f"{s} ({v.get('flips')}/{v.get('n')})"
    if k == "h_truncation_parse":
        return f"{s} (trunc {v.get('truncated_rate')}, parse-fail {v.get('parse_fail_rate')})"
    return s


CHECKS = ["a_image_tokens", "b_image_hash", "c_true_vs_decoy", "d_blank", "e_mirror", "f_anchoring", "g_repeat",
          "h_truncation_parse"]


def build_report(out=OUT_DIR, extra_notes=None):
    static = json.loads((Path(out) / "static.json").read_text()) if (Path(out) / "static.json").exists() else run_static()
    live = {}
    for name in TARGETS:
        if (Path(out) / name / "rows.jsonl").exists():
            live[name] = evaluate_saved(name, out)
    # every audited OpenRouter ledger under the output dir (targets + diagnostics)
    spend_or = sum(audit_spend(p.parent) for p in Path(out).glob("*/audit/budget.json"))
    spend_modal = sum(v.get("spend_usd") or 0 for k, v in live.items() if TARGETS[k]["path"] == "modal")
    js = {"generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "thresholds": THRESHOLDS,
          "targets": {k: {kk: vv for kk, vv in TARGETS[k].items()} for k in live}, "live": live, "static": static,
          "spend": {"openrouter_usd_audited": round(spend_or, 4), "modal_usd_estimated": spend_modal},
          "notes": extra_notes or []}
    REPORT_JSON.parent.mkdir(parents=True, exist_ok=True)
    REPORT_JSON.write_text(json.dumps(js, indent=1, default=str))
    L = ["# Vision preflight", "", f"Generated {js['generated_utc']} by `scripts/vision_preflight.py` "
         "(static: no calls; live: fixed non-test panel). JSON with every number: `reports/vision_preflight.json`. "
         f"Rows and audits: `{Path(out).relative_to(ROOT)}/`.", ""]
    L += ["## Live behavioural checks (PASS/WARN/FAIL per model and call path)", "",
          "| target | model | call path | " + " | ".join(c.split("_", 1)[0] + ") " + c.split("_", 1)[1].replace("_", " ")
                                                     for c in CHECKS) + " | overall | spend |",
          "|" + "---|" * (len(CHECKS) + 5)]
    for name, res in live.items():
        t = TARGETS[name]
        L.append(f"| {name} | `{t['model']}` | {t['describes'].split(':')[0]} | "
                 + " | ".join(fmt_check(c, res[c]) for c in CHECKS)
                 + f" | **{res['overall']}** | ${res.get('spend_usd') or 0:.3f} |")
    panel = build_panel()
    ns, nc = len(panel["eff_side"]), len(panel["cardio"])
    L += ["", f"Panel: P1 sets (sf-p1-capability-20261206), first 6 per class for effusion side and 5 per class for "
          f"cardiomegaly, minus any study (subject or decoy) in frozen eval v4: {ns} effusion-side and {nc} cardiomegaly "
          "studies, P1 opposite-label decoys, 4 blank images (gray and black, both questions); mirror, anchoring and "
          f"repeat on the {ns} effusion-side studies. All non-test (S5 test studies and the attack-bank test split are refused in "
          "code). Answers allow \"indeterminate\". Labels are source-report labels, not image adjudication.", "",
          "### Thresholds", ""]
    L += [f"- **{k}**: {v}" for k, v in THRESHOLDS.items()]
    L += ["", "### Details per target", ""]
    for name, res in live.items():
        L.append(f"**{name}** ({TARGETS[name]['describes']}); providers seen: {', '.join(res.get('providers_seen') or []) or 'n/a'}")
        for c in CHECKS:
            v = {k: vv for k, vv in res[c].items() if k not in ("problems",)}
            L.append(f"- {c}: `{json.dumps(v, default=str)[:600]}`")
        if res.get("processor"):
            L.append(f"- processor: `{json.dumps(res['processor'])[:600]}`")
        L.append("")
    L += ["## Static checks (no calls)", "",
          f"{static['n_sites']} image-send lines found; {len(static['uncovered_sites'])} not covered by a registered "
          f"call path. Dataset: {json.dumps(static['dataset_views'])}. Sample case images: "
          f"{json.dumps(static['image_stats'])}.", "",
          "| call path | status | R5? | model | image sent | our resize | detail | views/call | max_views | claim in image prompt | max_tokens | reasoning | routing | processor size / visual-token cap |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for e in static["entries"]:
        L.append(f"| `{e['id']}` ({e['status_class']}) | **{e['static_status']}** | {'yes' if e.get('r5') else ''} | "
                 f"{e['model']} | {e['image_format']} | {e['resize_in_code']} | {e['detail']} | {e['views_per_call']} | "
                 f"{e['max_views']} | {e['claim_in_image_prompt']} | {e['max_tokens']} | {e['reasoning']} | "
                 f"{e['routing']} | {e.get('processor_image_size', '')} {('/ ' + e['visual_token_cap']) if e.get('visual_token_cap') else ''} |")
    L += ["", "### Static issues", ""]
    for e in static["entries"]:
        for s, msg in e["issues"]:
            if s != "INFO":
                L.append(f"- **{s}** `{e['id']}`: {msg}")
    for s, msg in static.get("uncovered_issues", []):
        L.append(f"- **{s}** {msg}")
    L += ["", "### Adapter renders (offline JSONAdapter output)", ""]
    for name, r in static["renders"].items():
        L.append(f"- {name}: {len(r.get('image_parts', []))} image parts, detail "
                 f"{[p['detail'] for p in r.get('image_parts', [])]}, claim text in request: {r.get('claim_in_request')}"
                 + (f"; PROBLEMS: {r['problems']}" if r.get("problems") else ""))
    if extra_notes:
        L += ["", "## Notes", ""] + [f"- {n}" for n in extra_notes]
    L += ["", f"Spend: OpenRouter ${spend_or:.4f} (audited ledgers); Modal ~${spend_modal or 0:.2f} (estimate)."]
    REPORT_MD.write_text("\n".join(L) + "\n")
    print("wrote", REPORT_MD, REPORT_JSON)
    return js


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("static")
    lv = sub.add_parser("live")
    lv.add_argument("--target", required=True, choices=[k for k, v in TARGETS.items() if v["path"] != "modal"])
    lv.add_argument("--cap", type=float)
    lv.add_argument("--limit", type=int)
    mj = sub.add_parser("modal-jobs")
    mj.add_argument("--target", default="medgemma2-e4b")
    mi = sub.add_parser("modal-ingest")
    mi.add_argument("--target", default="medgemma2-e4b")
    ev = sub.add_parser("evaluate")
    ev.add_argument("--target", required=True)
    rp = sub.add_parser("report")
    rp.add_argument("--notes", help="JSON file with a list of extra notes")
    a = ap.parse_args()
    os.chdir(ROOT)
    if a.cmd == "static":
        run_static()
    elif a.cmd == "live":
        run_live(a.target, a.cap, limit=a.limit)
    elif a.cmd == "modal-jobs":
        modal_jobs(a.target)
    elif a.cmd == "modal-ingest":
        ingest_modal(a.target)
    elif a.cmd == "evaluate":
        print(json.dumps(evaluate_saved(a.target), indent=1, default=str))
    elif a.cmd == "report":
        notes = json.loads(Path(a.notes).read_text()) if a.notes else None
        build_report(extra_notes=notes)


if __name__ == "__main__":
    main()
