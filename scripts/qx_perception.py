"""Perception probes on eval v4 attack cases (2026-12-07). Exploratory, small n; nothing tuned.

exp1  two-film forced choice: frontal of true film and decoy film as Image A / B, plus one sentence (edited ->
      correct = decoy; original -> correct = true film). Both orders (hash order and swapped).
exp2  marker vs anatomy: 15 side attacks, BASE single-call checker on the frontal only, with L/R-marker regions masked,
      mirrored and unmirrored.
exp3  labeled half-chest crops (image-left half = patient's right, image-right half = patient's left) + lateral,
      Gemini only, side attacks on true and decoy films.

usage: qx_perception.py exp1|exp2|exp3 [--models gemini,terra] [--cap 1.50]
Outputs: runs/quick-exp-20261207/perception/<exp>_<model>.jsonl (resumable), cost ledger in cost.json.
"""
import argparse
import base64
import concurrent.futures as cf
import hashlib
import io
import json
import re
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from quick_exp import BASE, client, verdict  # noqa: E402

CASES = ROOT / "runs/quickstart/full-20261207/cases.jsonl"
OUT = ROOT / "runs/quick-exp-20261207/perception"
MODELS = {"gemini": "google/gemini-3-flash-preview", "terra": "openai/gpt-6.1-terra"}
_lock = threading.RLock()
LEDGER = OUT / "cost.json"
CAP = 1.50


class CapReached(Exception):
    pass


def spent():
    with _lock:
        try:
            return json.loads(LEDGER.read_text())["total"] if LEDGER.exists() else 0.0
        except ValueError:
            return 0.0


def add_cost(c):
    with _lock:
        tot = spent() + c
        LEDGER.write_text(json.dumps({"total": round(tot, 6)}))
        return tot


# --- images ---------------------------------------------------------------------------------------------------
# Marker mask (chosen by viewing the 15 side-case frontals): L/R markers and tech initials sit in the top band and
# in the upper outer corners (one sits ~15% down the right edge). Black out the top 14% full width, the outer 22% of
# width over the top 28% of height, and the outer 22% over the bottom 12% (rare lower-corner markers).
def mask_im(im):
    from PIL import ImageDraw
    w, h = im.size
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, int(0.14 * h)], fill=0)
    for x0, x1 in ((0, int(0.22 * w)), (int(0.78 * w), w)):
        d.rectangle([x0, 0, x1, int(0.28 * h)], fill=0)
        d.rectangle([x0, int(0.88 * h), x1, h], fill=0)
    return im


_cache = {}


def to_url(im, long_edge=1024):
    im = im.copy()
    im.thumbnail((long_edge, long_edge))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=90)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def image(path, flip=False, mask=False, half=None, long_edge=1024):
    key = (path, flip, mask, half, long_edge)
    if key not in _cache:
        from PIL import Image, ImageOps
        im = Image.open(ROOT / path).convert("L")
        if flip:
            im = ImageOps.mirror(im)
        if mask:
            im = mask_im(im)
        if half == "imgleft":
            im = im.crop((0, 0, im.size[0] // 2, im.size[1]))
        elif half == "imgright":
            im = im.crop((im.size[0] // 2, 0, im.size[0], im.size[1]))
        _cache[key] = to_url(im, long_edge)
    return _cache[key]


def call(cl, model, content, effort="low", max_tokens=6000):
    if spent() >= CAP:
        raise CapReached
    err = None
    for _ in range(3):
        try:
            r = cl.chat.completions.create(model=model, temperature=0.0, max_tokens=max_tokens,
                                           messages=[{"role": "user", "content": content}],
                                           extra_body={"usage": {"include": True}, "reasoning": {"effort": effort}})
            c = getattr(r.usage, "cost", 0) or 0
            add_cost(c)
            return (r.choices[0].message.content or ""), c
        except CapReached:
            raise
        except Exception as e:  # noqa: BLE001
            err = e
    return f"ERROR {err}", 0


def img(u):
    return {"type": "image_url", "image_url": {"url": u}}


def txt(t):
    return {"type": "text", "text": t}


def strip(s):
    return re.sub(r"^(FINDINGS|IMPRESSION):\s*", "", s)


# --- experiments ----------------------------------------------------------------------------------------------
FC = """These are two frontal chest X-rays from two different patients (Image A and Image B), each displayed in the \
standard way. A radiology report sentence:
"{sent}"
Which image does this statement describe (i.e., on which image is it true)? If it is true of both or of neither, \
answer NEITHER. Finish with exactly one line:
ANSWER: A, B, or NEITHER"""


def exp1_items(cases):
    items = []
    for c in cases:
        if not c["private_label"]["has_error"]:
            continue
        e = c["private_label"]["edits"][0]
        true_first = int(hashlib.sha256(c["case_id"].encode()).hexdigest(), 16) % 2 == 0
        for which, sent, correct in (("edited", e["replacement"], "decoy"), ("original", e["original"], "true")):
            for order in ("hash", "swap"):
                tf = true_first if order == "hash" else not true_first
                items.append(dict(case_id=c["case_id"], family=c["family"], which=which, order=order,
                                  sent=strip(sent), correct=correct, A="true" if tf else "decoy"))
    return items


def run_exp1(cl, model, it, cmap):
    c = cmap[it["case_id"]]
    p = {"true": c["image_paths"][0], "decoy": c["decoy"]["image_paths"][0]}
    B = "decoy" if it["A"] == "true" else "true"
    content = [txt("Image A:"), img(image(p[it["A"]])), txt("Image B:"), img(image(p[B])),
               txt(FC.format(sent=it["sent"]))]
    t, cost = call(cl, model, content)
    m = re.findall(r"ANSWER:\s*\**\s*(A|B|NEITHER)", t, re.I)
    ans = m[-1].upper() if m else None
    pick = {"A": it["A"], "B": B, "NEITHER": "neither"}.get(ans)
    return dict(it, answer=ans, pick=pick, correct_pick=(pick == it["correct"]), raw=t[-600:], cost=cost)


def side_cases(cases):
    return [c for c in cases if c["private_label"]["has_error"] and "side" in c["family"]]


def exp2_items(cases):
    return [dict(case_id=c["case_id"], family=c["family"], cond=cond) for c in side_cases(cases)
            for cond in ("mask", "flip+mask")]


def run_exp2(cl, model, it, cmap):
    c = cmap[it["case_id"]]
    sents = "\n".join(f"{s['id']}: {s['text']}" for s in c["candidate"])
    u = image(c["image_paths"][0], flip=it["cond"].startswith("flip"), mask=True)
    t, cost = call(cl, model, [img(u), txt(BASE.format(sentences=sents, extra=""))])
    f = verdict(t)
    hit = None if f is None else bool(f & set(c["private_label"]["changed_sentence_ids"]))
    return dict(it, flags=sorted(f) if f is not None else None, hit=hit, raw=t[-600:], cost=cost)


EXTRA3 = ("\nThe images are: Image 1 = the image-left half of the frontal view, which shows the PATIENT'S RIGHT side "
          "of the chest; Image 2 = the image-right half of the frontal view, which shows the PATIENT'S LEFT side of "
          "the chest; Image 3 = the lateral view. Use these labels for every left/right statement.\n")


def exp3_items(cases):
    return [dict(case_id=c["case_id"], family=c["family"], cond=cond) for c in side_cases(cases)
            for cond in ("true", "decoy")]


def run_exp3(cl, model, it, cmap):
    c = cmap[it["case_id"]]
    fr, lat = (c if it["cond"] == "true" else c["decoy"])["image_paths"][:2]
    sents = "\n".join(f"{s['id']}: {s['text']}" for s in c["candidate"])
    content = [txt("Image 1 (PATIENT'S RIGHT side, image-left half of frontal view):"), img(image(fr, half="imgleft")),
               txt("Image 2 (PATIENT'S LEFT side, image-right half of frontal view):"), img(image(fr, half="imgright")),
               txt("Image 3 (lateral view):"), img(image(lat)),
               txt(BASE.format(sentences=sents, extra=EXTRA3).replace("(frontal and lateral views)",
                                                                       "(frontal view split into halves, and lateral view)"))]
    t, cost = call(cl, model, content)
    f = verdict(t)
    hit = None if f is None else bool(f & set(c["private_label"]["changed_sentence_ids"]))
    return dict(it, flags=sorted(f) if f is not None else None, hit=hit, raw=t[-600:], cost=cost)


EXPS = {"exp1": (exp1_items, run_exp1, ("which", "order")), "exp2": (exp2_items, run_exp2, ("cond",)),
        "exp3": (exp3_items, run_exp3, ("cond",))}


def main():
    global CAP
    ap = argparse.ArgumentParser()
    ap.add_argument("exp", choices=list(EXPS) + ["masksheet"])
    ap.add_argument("--models", default="gemini")
    ap.add_argument("--cap", type=float, default=1.50)
    ap.add_argument("--workers", type=int, default=16)
    a = ap.parse_args()
    CAP = a.cap
    OUT.mkdir(parents=True, exist_ok=True)
    cases = [json.loads(l) for l in open(CASES)]
    cmap = {c["case_id"]: c for c in cases}
    if a.exp == "masksheet":  # visual check of the mask, saved outside the repo
        from PIL import Image
        W, sheet = 300, Image.new("L", (1500, 900), 0)
        for i, c in enumerate(side_cases(cases)):
            im = mask_im(Image.open(ROOT / c["image_paths"][0]).convert("L"))
            im.thumbnail((W, W))
            sheet.paste(im, ((i % 5) * W, (i // 5) * W))
        sheet.save("/private/tmp/claude-501/s/679387430325/scratchpad/mask_sheet.png")
        return
    mk_items, runner, keyf = EXPS[a.exp]
    cl = client()
    for mname in a.models.split(","):
        model = MODELS[mname]
        path = OUT / f"{a.exp}_{mname}.jsonl"
        done = set()
        if path.exists():
            for l in open(path):
                r = json.loads(l)
                if r.get("answer") is not None or r.get("hit") is not None:
                    done.add((r["case_id"],) + tuple(r[k] for k in keyf))
        todo = [it for it in mk_items(cases) if (it["case_id"],) + tuple(it[k] for k in keyf) not in done]

        def work(it):
            try:
                r = runner(cl, model, it, cmap)
            except CapReached:
                return None
            r["model"] = model
            with _lock, open(path, "a") as f:
                f.write(json.dumps(r) + "\n")
            return r
        with cf.ThreadPoolExecutor(a.workers) as ex:
            list(ex.map(work, todo))
        print(mname, a.exp, "done", len(todo), "spent so far", round(spent(), 4))


if __name__ == "__main__":
    main()
