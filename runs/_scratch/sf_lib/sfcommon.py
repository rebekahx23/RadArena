"""Special-forces rapid-probe helpers.

All model calls go through the audited harness: scripts/eval_common.SegmentedAudit
(global cap, prompt-bounded reserve, provider max_price filter from
radarena.tracing.MODEL_BOUNDS) and radarena.tracing.AuditedLM.

Images are downscaled to <=1024 px (longest side) JPEG q90 for every model, so
all models see the same pixels. Blank = uniform gray 1024x1024.
The 20 S5 test studies are hard-excluded (assert_not_test).
"""
import openai  # noqa: F401  (eager import avoids a lazy circular-import bug in litellm via dspy)
import litellm  # noqa: F401
import base64
import csv
import json
import os
import re
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path("/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena")
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))
os.chdir(ROOT)

RAW = ROOT / "data/raw/iu_xray"
CACHE = ROOT / "runs/_scratch/sf_lib/img_cache"
CACHE.mkdir(parents=True, exist_ok=True)


def _test_ids():
    ids = set()
    for line in (ROOT / "data/processed/attack_bank_v3.jsonl").read_text().splitlines():
        r = json.loads(line)
        if r.get("split") == "test":
            ids.add(str(r["study_id"]))
    p = ROOT / "runs/s5-heldout-eval-2026-12-06/cases.jsonl"
    if p.exists():
        for line in p.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                if "study_id" in r:
                    ids.add(str(r["study_id"]))
    return ids


TEST_IDS = _test_ids()
assert len(TEST_IDS) >= 20, TEST_IDS


def assert_not_test(study_id):
    if str(study_id) in TEST_IDS:
        raise RuntimeError(f"Study {study_id} is an S5 test study; refusing")


def reports():
    return {r["uid"]: r for r in csv.DictReader(open(RAW / "indiana_reports.csv"))}


def projections():
    out = defaultdict(list)
    for r in csv.DictReader(open(RAW / "indiana_projections.csv")):
        out[r["uid"]].append((r["projection"], r["filename"]))
    return out


def frontal(uid, proj=None):
    proj = proj or projections()
    f = [fn for p, fn in proj[uid] if p == "Frontal"]
    return f[0] if f else None


def lateral(uid, proj=None):
    proj = proj or projections()
    f = [fn for p, fn in proj[uid] if p == "Lateral"]
    return f[0] if f else None


def prepared(filename):
    """Path to a <=1024px JPEG copy of the raw PNG (cached)."""
    from PIL import Image
    if filename == "BLANK":
        out = CACHE / "blank_gray_1024.jpg"
        if not out.exists():
            Image.new("L", (1024, 1024), 128).save(out, quality=90)
        return out
    out = CACHE / (filename.replace(".png", "") + ".jpg")
    if not out.exists():
        im = Image.open(RAW / "images" / filename).convert("L")
        im.thumbnail((1024, 1024))
        im.save(out, quality=90)
    return out


def data_uri(filename):
    return "data:image/jpeg;base64," + base64.b64encode(prepared(filename).read_bytes()).decode()


def img(filename):
    return {"type": "image_url", "image_url": {"url": data_uri(filename)}}


def txt(s):
    return {"type": "text", "text": s}


REASONING = {
    "google/gemini-3-flash-preview": {"effort": "minimal", "exclude": True},
    "google/gemini-3.5-flash": {"effort": "low", "exclude": True},
    "google/gemini-4-argon": {"effort": "low", "exclude": True},
    "openai/gpt-6.1-terra": {"effort": "low", "exclude": True},
}


def make_lm(model, max_tokens=512):
    from radarena.runtime import load_environment
    from radarena.tracing import ACTIVE_AUDIT, MODEL_BOUNDS, AuditedLM
    load_environment()
    key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if not key or ACTIVE_AUDIT.get() is None:
        raise ValueError("needs OPENROUTER_API_KEY and an active audit")
    if model not in MODEL_BOUNDS:
        raise ValueError(f"{model} not in MODEL_BOUNDS")
    body = {"provider": {"max_price": MODEL_BOUNDS[model]["price_caps"]}}
    if model in REASONING:
        body["reasoning"] = REASONING[model]
    return AuditedLM("openrouter/" + model, api_key=key, api_base="https://openrouter.ai/api/v1", engine="litellm",
                     max_tokens=max_tokens, temperature=0.0, cache=False, num_retries=0,
                     timeout=120, extra_body=body)


class Runner:
    """One audited session per (probe dir, model). Sequential calls."""

    def __init__(self, out_dir, model, cap_usd, max_tokens=512):
        from eval_common import SegmentedAudit
        from radarena.tracing import ACTIVE_AUDIT
        self.out = Path(out_dir)
        self.out.mkdir(parents=True, exist_ok=True)
        safe = model.replace("/", "__")
        self.audit = SegmentedAudit(self.out / f"audit-{safe}", cap_usd)
        self._tok = ACTIVE_AUDIT.set(self.audit)
        self.model = model
        self.lm = make_lm(model, max_tokens)
        self.rows_path = self.out / f"rows-{safe}.jsonl"
        self.done = {}
        if self.rows_path.exists():
            for line in self.rows_path.read_text().splitlines():
                r = json.loads(line)
                self.done[r["key"]] = r

    def ask(self, key, messages, context=None):
        """Returns row dict with 'text'. Cached by key in rows file."""
        if key in self.done:
            return self.done[key]
        self.audit.set_context(role="probe", key=key, **(context or {}))
        t0 = time.time()
        err, text = None, None
        try:
            out = self.lm(messages=messages)
            o = out[0]
            text = o["text"] if isinstance(o, dict) else o
        except Exception as e:  # noqa: BLE001
            if "cap reached" in str(e) or "guard stopped" in str(e):
                raise
            err = f"{type(e).__name__}: {str(e)[:300]}"
        row = {"key": key, "model": self.model, "text": text, "error": err, "elapsed": round(time.time() - t0, 2),
               "context": context or {}, "spent_after": round(self.audit.spent, 5)}
        with self.rows_path.open("a") as f:
            f.write(json.dumps(row) + "\n")
        self.done[key] = row
        return row


def parse_json(text):
    if not text:
        return None
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        return None
    s = m.group(0)
    try:
        return json.loads(s)
    except Exception:  # noqa: BLE001
        # take the first balanced object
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


def total_spend():
    """Sum accounted cost over every sf-* probe audit (all models)."""
    total = 0.0
    for p in (ROOT / "runs/_scratch").glob("sf-*/**/audit-*/budget.json"):
        total += json.loads(p.read_text())["accounted_cost_usd"]
    return total
