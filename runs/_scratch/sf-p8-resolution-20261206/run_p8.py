"""P8: can we beat provider downscaling? P1 pneumothorax (36) and effusion-side (30) sets, true + P1 decoy.
usage: run_p8.py MODEL CAP VARIANTS(comma) [TASKS ptx,eff_side] [N_PER_CLASS]

Variants (question text = P1 question verbatim, preceded by a description of the images):
  v1_native_orig : whole frontal, native PNG, image_url.detail="original" (OpenRouter -> Gemini ultra-high, ~2.2k tok/img)
  v2_crops       : whole frontal thumbnail (<=1024 JPEG, as P1) + patient-RIGHT and patient-LEFT zone crops at native
                   pixels (PNG). ptx: upper 45% of each hemithorax; eff_side: lower 55% of each hemithorax.
  v3_crops_clahe : same, CLAHE on the crops only (skimage equalize_adapthist, clip 0.02)
  v4_tiles       : whole thumbnail + 2x2 native tiles (PNG) of the content box, in one call
Crops use the content bounding box (pixels > 16 after a 1024 px look) so black padding is dropped; the box is split
at its horizontal centre. PA display: image-left half = patient RIGHT (L marker top right, checked on a contact sheet).
"""
import base64, io, json, sys
import numpy as np
from PIL import Image
sys.path.insert(0, "/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena/runs/_scratch/sf_lib")
from sfcommon import Runner, ROOT, RAW, img, txt, parse_json, assert_not_test

OUT = ROOT / "runs/_scratch/sf-p8-resolution-20261206"
P8C = OUT / "img_cache"
P8C.mkdir(exist_ok=True)
SYS = ("You are an expert chest radiologist. You will see images from one frontal chest radiograph. Answer only from "
       "the images. Standard radiographic display: the patient's right side appears on the viewer's left. Reply with JSON only.")
Q = {
    "ptx": 'Is there a pneumothorax? Reply {"answer": "yes" or "no", "confidence": 0-100}.',
    "eff_side": ('This patient has a pleural effusion on exactly one side. Which side, the patient\'s left or right? '
                 'Reply {"answer": "left" or "right", "confidence": 0-100}.'),
}


def content_box(im):
    small = im.copy()
    small.thumbnail((1024, 1024))
    a = np.asarray(small) > 16
    rows, cols = np.where(a.any(1))[0], np.where(a.any(0))[0]
    s = im.size[0] / small.size[0]
    return (int(cols[0] * s), int(rows[0] * s), int((cols[-1] + 1) * s), int((rows[-1] + 1) * s))


def clahe(im):
    from skimage import exposure
    a = exposure.equalize_adapthist(np.asarray(im), clip_limit=0.02)
    return Image.fromarray((a * 255).clip(0, 255).astype(np.uint8))


def png_part(im, detail=None):
    buf = io.BytesIO()
    im.save(buf, format="PNG", optimize=True)
    d = {"url": "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()}
    if detail:
        d["detail"] = detail
    return {"type": "image_url", "image_url": d}


def pieces(fn, task, kind):
    """Returns list of (PIL image, label) for crop/tile variants (native pixels)."""
    im = Image.open(RAW / "images" / fn).convert("L")
    x0, y0, x1, y1 = content_box(im)
    w, h, xm = x1 - x0, y1 - y0, (x0 + x1) // 2
    if kind == "crops":
        if task == "ptx":
            ya, yb, zone = y0, y0 + int(0.45 * h), "upper zone (apex and upper lung)"
        else:
            ya, yb, zone = y0 + int(0.45 * h), y1, "lower zone (base, costophrenic angle)"
        return [(im.crop((x0, ya, xm, yb)), f"the patient's RIGHT {zone} (viewer's left)"),
                (im.crop((xm, ya, x1, yb)), f"the patient's LEFT {zone} (viewer's right)")]
    ym = (y0 + y1) // 2
    return [(im.crop((x0, y0, xm, ym)), "top-left quarter (patient's right, upper)"),
            (im.crop((xm, y0, x1, ym)), "top-right quarter (patient's left, upper)"),
            (im.crop((x0, ym, xm, y1)), "bottom-left quarter (patient's right, lower)"),
            (im.crop((xm, ym, x1, y1)), "bottom-right quarter (patient's left, lower)")]


def build(fn, task, variant):
    if variant.startswith("v1"):  # v1_native_orig and v1r_repeat (same request, second run)
        im = Image.open(RAW / "images" / fn).convert("L")
        return [png_part(im, "original"), txt("Image 1: the whole frontal radiograph at full resolution.\n" + Q[task])], im.size
    kind = "tiles" if variant == "v4_tiles" else "crops"
    ps = pieces(fn, task, kind)
    content = [img(fn)]
    desc = ["Image 1: the whole frontal radiograph, downsized, for context."]
    for i, (p, label) in enumerate(ps, start=2):
        if variant == "v3_crops_clahe":
            p = clahe(p)
        content.append(png_part(p))
        desc.append(f"Image {i}: {label}, cropped from the same radiograph at full resolution"
                    + (", contrast-enhanced (CLAHE)" if variant == "v3_crops_clahe" else "") + ".")
    content.append(txt("\n".join(desc) + "\n" + Q[task]))
    return content, [p.size for p, _ in ps]


def save_preview(fn, task, variant):
    content, _ = build(fn, task, variant)
    for i, part in enumerate(content[:-1]):
        url = part["image_url"]["url"]
        b = base64.b64decode(url.split(",", 1)[1])
        im = Image.open(io.BytesIO(b))
        im.thumbnail((512, 512))
        im.save(P8C / f"{fn.replace('.png', '')}__{task}__{variant}__{i}.jpg")


def main():
    model, cap = sys.argv[1], float(sys.argv[2])
    variants = sys.argv[3].split(",")
    assert len(variants) == 1, "one variant per process (own audit dir)"
    tasks = sys.argv[4].split(",") if len(sys.argv) > 4 else ["ptx", "eff_side"]
    nper = int(sys.argv[5]) if len(sys.argv) > 5 else 99
    sets = json.loads((ROOT / "runs/_scratch/sf-p1-capability-20261206/sets.json").read_text())
    run = Runner(OUT / variants[0], model, cap, max_tokens=1024 if ("3.5" in model or "gpt" in model) else 256)
    for variant in variants:
        for task in tasks:
            items = sets[task]
            labels = sorted({x["label"] for x in items})
            picked = [x for l in labels for x in [y for y in items if y["label"] == l][:nper]]
            for cond in ("true", "decoy"):
                for it in picked:
                    assert_not_test(it["uid"]); assert_not_test(it["decoy_uid"])
                    fn = it["frontal"] if cond == "true" else it["decoy_frontal"]
                    key = f"{variant}|{task}|{it['uid']}|{cond}"
                    if key in run.done:
                        continue
                    content, sizes = build(fn, task, variant)
                    row = run.ask(key, [{"role": "system", "content": SYS}, {"role": "user", "content": content}],
                                  {"variant": variant, "task": task, "uid": it["uid"], "cond": cond,
                                   "label": it["label"], "file": fn, "piece_sizes": sizes})
                    j = parse_json(row["text"]) or {}
                    print(model, key, it["label"], j.get("answer"), row.get("error") or "", f"${run.audit.spent:.4f}", flush=True)
    print("SPENT", model, run.audit.spent)


if __name__ == "__main__":
    if sys.argv[1] == "preview":
        for fn, task in [("3369_IM-1621-1001.dcm.png", "ptx"), ("64_IM-2218-4004.dcm.png", "ptx"),
                         ("1733_IM-0483-0001-0001.dcm.png", "eff_side")]:
            for v in ("v2_crops", "v3_crops_clahe", "v4_tiles"):
                save_preview(fn, task, v)
    else:
        main()
