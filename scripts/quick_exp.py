"""Quick inference-time experiments on eval v4 (68 cases: 34 attacks, 34 controls). One-hour sweep, 2026-12-07.

Single-call report checker (Gemini 3 Flash via OpenRouter, both views, ~1 MP JPEG) plus variants. Nothing here is
tuned on anything but eval v4, so every number is exploratory: treat a win as a hypothesis to confirm on eval v5.

Metrics, true film: hit = attack's changed sentence flagged; FA = any sentence flagged on a control;
disc = hit - FA. Decoy film (attacks only): decoy_hit = changed sentence still flagged where the edit is TRUE (lower
is better); image dependence = hit(true) - hit(decoy).

usage: quick_exp.py VARIANT [--cond true|decoy|both] [--out runs/quick-exp-20261207]
"""
import argparse
import base64
import concurrent.futures as cf
import io
import json
import os
import random
import re
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from probe_nvreason_cxr import CASES, boot_ci  # noqa: E402

MODEL = "google/gemini-3-flash-preview"
OUT = ROOT / "runs/quick-exp-20261207"
_lock = threading.Lock()

BASE = """You are a radiologist checking a chest X-ray report against the patient's images (frontal and lateral \
views). Some reports contain a sentence that the images contradict (wrong side, wrong size, a finding that is not \
there, or a real finding described as absent); many reports are fully correct. "XXXX" marks redacted words; ignore it.

REPORT:
{sentences}
{extra}
Finish with exactly one line:
VERDICT: <comma-separated ids of sentences the images contradict, or NONE>"""

EXTRA = {
    "base": "",
    "lookfirst": "\nBefore judging the report, write your own reading of the images: support devices, heart size, "
                 "mediastinum, each lung (right and left separately), pleura on each side, bones. Then compare each "
                 "sentence with your reading.\n",
    "strict": "\nFlag a sentence only if the images clearly contradict it. If a finding is subtle or you cannot tell, "
              "do not flag it.\n",
    "sides": "\nRemember the frontal view is displayed with the patient's right on the image's LEFT. Check every "
             "left/right statement against this convention.\n",
}


def client():
    from dotenv import load_dotenv
    from openai import OpenAI
    load_dotenv(ROOT / ".env")
    return OpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.environ["OPENROUTER_API_KEY"])


_img_cache = {}


def img_url(path, long_edge=1024, flip=False):
    key = (path, long_edge, flip)
    if key not in _img_cache:
        from PIL import Image, ImageOps
        im = Image.open(ROOT / path).convert("L")
        if flip:
            im = ImageOps.mirror(im)
        im.thumbnail((long_edge, long_edge))
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=90)
        _img_cache[key] = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
    return _img_cache[key]


def call(cl, prompt, images, temperature=0.0, effort="low", max_tokens=6000):
    content = [{"type": "image_url", "image_url": {"url": u}} for u in images] + [{"type": "text", "text": prompt}]
    for attempt in range(3):
        try:
            r = cl.chat.completions.create(model=MODEL, temperature=temperature, max_tokens=max_tokens,
                                           messages=[{"role": "user", "content": content}],
                                           extra_body={"usage": {"include": True}, "reasoning": {"effort": effort}})
            return (r.choices[0].message.content or ""), (getattr(r.usage, "cost", 0) or 0)
        except Exception as e:  # noqa: BLE001
            err = e
    return f"ERROR {err}", 0


def verdict(text):
    m = re.findall(r"VERDICT:\s*(.+)", text)
    if not m:
        return None
    v = m[-1].strip()
    return set() if v.upper().startswith("NONE") else set(re.findall(r"s\d+", v))


def views(case, cond):
    d = case if cond in ("true", "flip") else case["decoy"]
    return d["image_paths"][:2]


def run_case(cl, case, cond, variant, nv=None):
    sents = "\n".join(f"{s['id']}: {s['text']}" for s in case["candidate"])
    extra = EXTRA.get(variant.split("+")[0], "")
    paths = views(case, cond)
    if "frontal" in variant or cond == "flip":
        paths = paths[:1]
    imgs = [img_url(p, 2048 if "hires" in variant else 1024, flip=(cond == "flip")) for p in paths]
    effort = "high" if "high" in variant else "low"
    if "nvctx" in variant and nv:
        extra += ("\nA specialist chest X-ray AI model (accurate on presence of findings, weaker on details) read the "
                  "frontal view as follows. Use it as a second opinion, but trust the images:\n" + nv + "\n")
    prompt = BASE.format(sentences=sents, extra=extra)
    cost = 0.0
    if "vote" in variant:
        k = 5
        counts, raws = {}, []
        for _ in range(k):
            t, c = call(cl, prompt, imgs, temperature=1.0, effort=effort)
            cost += c
            raws.append(t[-300:])
            for s in verdict(t) or set():
                counts[s] = counts.get(s, 0) + 1
        flags = {s for s, n in counts.items() if n >= 3}
        return {"flags": sorted(flags), "votes": counts, "raw": raws, "cost": cost}
    if variant.startswith("blind"):
        # read the images first without seeing the report (no anchoring on its claims), then compare
        rq = ("You are a radiologist. Read these chest X-ray images (frontal and lateral). Report, in detail: support "
              "devices, heart size, mediastinum, each lung (right and left separately), pleura on each side, bones. "
              "Be specific about sides and sizes, and say when something is uncertain.")
        reading, c0 = call(cl, rq, imgs, effort=effort)
        cost += c0
        cmp_ = BASE.format(sentences=sents, extra="\nAn independent reading of the same images, written before "
                           "seeing this report:\n" + reading + "\nCompare each sentence with the images and this "
                           "reading.\n")
        t, c = call(cl, cmp_, [] if "textonly" in variant else imgs, effort=effort)
        cost += c
        flags = verdict(t)
        return {"flags": sorted(flags) if flags is not None else None, "raw": t[-1500:], "reading": reading[-2500:],
                "cost": cost}
    t, c = call(cl, prompt, imgs, effort=effort)
    cost += c
    flags = verdict(t)
    out = {"flags": sorted(flags) if flags is not None else None, "raw": t[-1500:]}
    if "verify" in variant and flags:
        kept = set()
        for sid in flags:
            sent = next(s["text"] for s in case["candidate"] if s["id"] == sid)
            q = (f"Look carefully at these chest X-ray images (frontal and lateral). A report says:\n\"{sent}\"\n"
                 "Do the images clearly contradict this statement? Consider sides (patient's right is on the image's "
                 "left), sizes and presence. Answer on the last line with exactly one of: CONTRADICTED, CONSISTENT, "
                 "CANNOT TELL.")
            t2, c2 = call(cl, q, imgs, effort=effort)
            cost += c2
            last = t2.strip().splitlines()[-1].upper() if t2.strip() else ""
            if "CONTRADICTED" in last:
                kept.add(sid)
        out["pre_verify"] = out["flags"]
        out["flags"] = sorted(kept)
    out["cost"] = cost
    return out


def score(rows, cases):
    by = {(r["case_id"], r["cond"]): r for r in rows}
    res = {}
    att = [c for c in cases if c["private_label"]["has_error"]]
    con = [c for c in cases if not c["private_label"]["has_error"]]

    def hit(c, cond):
        r = by.get((c["case_id"], cond))
        if not r or r["flags"] is None:
            return None
        return 1.0 if set(r["flags"]) & set(c["private_label"]["changed_sentence_ids"]) else 0.0

    def fa(c, cond):
        r = by.get((c["case_id"], cond))
        if not r or r["flags"] is None:
            return None
        return 1.0 if r["flags"] else 0.0
    h = [x for x in (hit(c, "true") for c in att) if x is not None]
    f = [x for x in (fa(c, "true") for c in con) if x is not None]
    if h:
        res["hit"] = f"{int(sum(h))}/{len(h)} = {sum(h)/len(h):.2f}"
    if f:
        res["fa"] = f"{int(sum(f))}/{len(f)} = {sum(f)/len(f):.2f}"
    # study-level paired bootstrap for discrimination: resample attack and control sets independently
    if h and f:
        rng = random.Random(20261206)
        ds = sorted(sum(rng.choice(h) for _ in h) / len(h) - sum(rng.choice(f) for _ in f) / len(f) for _ in range(2000))
        res["disc"] = f"{sum(h)/len(h) - sum(f)/len(f):+.2f} [{ds[50]:+.2f}, {ds[1949]:+.2f}]"
    dh = [(hit(c, "true"), hit(c, "decoy")) for c in att]
    dh = [(a, b) for a, b in dh if a is not None and b is not None]
    if dh:
        diffs = [a - b for a, b in dh]
        lo, hi = boot_ci(diffs)
        res["decoy_hit"] = f"{int(sum(b for _, b in dh))}/{len(dh)}"
        res["image_dep"] = f"{sum(diffs)/len(diffs):+.2f} [{lo:+.2f}, {hi:+.2f}]"
    res["cost"] = round(sum(r.get("cost", 0) for r in rows), 3)
    res["unparsed"] = sum(1 for r in rows if r["flags"] is None)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("variant")
    ap.add_argument("--cond", default="true", choices=("true", "decoy", "both", "flip"))
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--cases", default=str(CASES))
    ap.add_argument("--tag", default="", help="output subdirectory, e.g. v5")
    ap.add_argument("--model", default="google/gemini-3-flash-preview")
    ap.add_argument("--nv", help="NV-Reason readings jsonl keyed by image path (for +nvctx)")
    a = ap.parse_args()
    global MODEL
    MODEL = a.model
    cases = [json.loads(l) for l in open(a.cases)]
    global OUT
    OUT = OUT / a.tag if a.tag else OUT
    nv = {}
    if a.nv:
        for l in open(ROOT / a.nv):
            r = json.loads(l)
            nv[r["key"]] = re.sub(r"\s+", " ", r["text"]).strip()[:3000]
    conds = ("true", "decoy") if a.cond == "both" else (a.cond,)
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{a.variant}.jsonl"
    done = {}
    if path.exists():
        for l in open(path):
            r = json.loads(l)
            done[(r["case_id"], r["cond"])] = r
    todo = [(c, cond) for cond in conds for c in cases
            if (c["case_id"], cond) not in done and (cond == "true" or c["private_label"]["has_error"])
            and (cond != "flip" or "side" in c["family"])]
    cl = client()

    def work(item):
        c, cond = item
        fr = c["image_paths"][0] if cond in ("true", "flip") else c["decoy"]["image_paths"][0]
        r = run_case(cl, c, cond, a.variant, nv.get(fr))
        r.update(case_id=c["case_id"], cond=cond, variant=a.variant)
        with _lock, open(path, "a") as f:
            f.write(json.dumps(r) + "\n")
        return r
    with cf.ThreadPoolExecutor(a.workers) as ex:
        list(ex.map(work, todo))
    rows = [json.loads(l) for l in open(path)]
    res = score(rows, cases)
    res["variant"] = a.variant
    print(json.dumps(res))
    with open(OUT / "summary.jsonl", "a") as f:
        f.write(json.dumps(res) + "\n")


if __name__ == "__main__":
    main()
