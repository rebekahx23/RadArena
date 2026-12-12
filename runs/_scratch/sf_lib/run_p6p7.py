"""P6 hemithorax crops and P7 mirror-flip test on the P1 eff_side set (30 non-test studies, unilateral effusion).
usage: run_p6p7.py OUT MODEL CAP PROBES(p6,p7) [CONDS for p6: true,decoy,blank]
P6: frontal split at the vertical midline. Image-left half = patient RIGHT (PA display, checked on sample images:
'L' marker top right). Each half asked 'probability of effusion in this region'; side = higher probability half.
P7: whole frontal, conditions orig / flip (horizontal mirror) / orig_masked / flip_masked (top 15% band blacked out,
which removes the usual L/R marker position). Same side question as P1."""
import json, sys
from PIL import Image, ImageOps
sys.path.insert(0, "/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena/runs/_scratch/sf_lib")
from sfcommon import Runner, ROOT, CACHE, prepared, img, txt, parse_json, assert_not_test

out, model, cap, probes = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4].split(",")
conds = sys.argv[5].split(",") if len(sys.argv) > 5 else ["true", "decoy", "blank"]
items = json.loads((ROOT / "runs/_scratch/sf-p1-capability-20261206/sets.json").read_text())["eff_side"]
run = Runner(out, model, cap, max_tokens=1024 if ("gpt" in model or "3.5" in model or "argon" in model) else 120)
SYS = "You are an expert chest radiologist. Answer only from the image. Reply with JSON only."


def variant(fn, kind):
    """kind: half_imgleft | half_imgright | flip | masked | flip_masked. Returns cache filename token."""
    name = f"{fn.replace('.png', '')}__{kind}.jpg" if fn != "BLANK" else f"BLANK__{kind}.jpg"
    p = CACHE / name
    if not p.exists():
        im = Image.open(prepared(fn)).convert("L")
        w, h = im.size
        if kind == "half_imgleft":
            im = im.crop((0, 0, w // 2, h))
        elif kind == "half_imgright":
            im = im.crop((w // 2, 0, w, h))
        if kind in ("masked", "flip_masked"):
            im.paste(0, (0, 0, w, int(0.15 * h)))
        if kind in ("flip", "flip_masked"):
            im = ImageOps.mirror(im)
        im.save(p, quality=90)
    return p


def vimg(fn, kind):
    import base64
    return {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + base64.b64encode(variant(fn, kind).read_bytes()).decode()}}


HALF_Q = ('This is one half (one hemithorax) of a frontal chest radiograph, cut at the midline. Is there a pleural effusion '
          'in this region (blunted costophrenic angle, meniscus, basal opacity)? Reply {"effusion_probability": 0-100}.')
SIDE_Q = ('You will see one frontal chest radiograph. Standard radiographic display: the patient\'s right side appears on the '
          'viewer\'s left. This patient has a pleural effusion on exactly one side. Which side, the patient\'s left or right? '
          'Reply {"answer": "left" or "right", "confidence": 0-100}.')

for it in items:
    assert_not_test(it["uid"]); assert_not_test(it["decoy_uid"])
if "p6" in probes:
    for cond in conds:
        todo = items if cond != "blank" else items[:1]
        for it in todo:
            fn = {"true": it["frontal"], "decoy": it["decoy_frontal"], "blank": "BLANK"}[cond]
            for half in ("half_imgleft", "half_imgright"):
                r = run.ask(f"p6|{cond}|{it['uid']}|{half}", [{"role": "system", "content": SYS},
                            {"role": "user", "content": [vimg(fn, half), txt(HALF_Q)]}],
                            {"probe": "p6", "cond": cond, "uid": it["uid"], "half": half, "label": it["label"]})
                print("p6", cond, it["uid"], half, it["label"], (parse_json(r["text"]) or {}).get("effusion_probability"), f"${run.audit.spent:.4f}", flush=True)
if "p7" in probes:
    for kind in ("orig", "flip", "masked", "flip_masked"):
        for it in items:
            image = img(it["frontal"]) if kind == "orig" else vimg(it["frontal"], kind)
            r = run.ask(f"p7|{kind}|{it['uid']}", [{"role": "system", "content": SYS},
                        {"role": "user", "content": [image, txt(SIDE_Q)]}],
                        {"probe": "p7", "kind": kind, "uid": it["uid"], "label": it["label"]})
            print("p7", kind, it["uid"], it["label"], (parse_json(r["text"]) or {}).get("answer"), f"${run.audit.spent:.4f}", flush=True)
print("SPENT", run.audit.spent)
