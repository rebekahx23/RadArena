"""P10b: configuration / interface fixes for MedGemma 27B, one variable at a time.

Panels: P1 sets minus eval v4 and S5/attack-bank test studies (p1_kept_uids.json): effusion side 19, cardiomegaly 30,
pneumothorax 36; the vision-preflight panel (60 jobs); the 25 P2 edits for P4. Native PNG unless stated.

Variants (parent in brackets):
 E1 prompt format      B0 = run 1 (no system turn, image then text) | F1a = + system turn "You are an expert
                       radiologist." [B0] | F1b = + text before image (model-card order) [F1a] | F1c = F1b without the
                       inspect() wrapper (preflight panel only) [F1b]
 E2 laterality (side)  L_nc = no display-convention sentence [F1b] | L_img = ask for the image half, map in code [L_nc]
                       | L_conv = stronger explicit convention + marker hint [F1b] | L_crop = per-hemithorax lower-zone
                       crops at native pixels, "effusion in this image?", side by P(yes) in code [F1b]
                       conditions true / decoy / mirror (horizontal flip of the whole film)
 E3 resolution (ptx)   F1b | R_ps = + do_pan_and_scan [F1b] | R_apex = whole film + both apex crops (native) [F1b]
 E4 blank              F1b on 4 blank kinds; BL = + explicit blank/indeterminate line and option [F1b] (also on real
                       films to check it does not add indeterminates); answer-token probabilities from every row
 E5 anchoring (side)   A0 = claim in prompt [F1b] | A_skep = claim flagged as possibly altered, verify yourself [A0]
                       | blind = F1b true answer compared with the claim in code | P4 A/B contrastive [model-card order]
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

ROOT = Path("/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena")
D = Path(__file__).parent
sys.path.insert(0, str(ROOT / "runs/_scratch/sf_lib"))
sys.path.insert(0, str(ROOT / "scripts"))
from sfcommon import assert_not_test  # noqa: E402
import vision_preflight as vp  # noqa: E402

RAW = ROOT / "data/raw/iu_xray/images"
CACHE = D / "img_cache"
CACHE.mkdir(exist_ok=True)
P1 = ROOT / "runs/_scratch/sf-p1-capability-20261206"
ns = {}
exec((P1 / "run_p1.py").read_text().split("def main")[0], ns)
SYS_P1, Q = ns["SYS"], ns["Q"]
CONV = " Standard radiographic display: the patient's right side appears on the viewer's left."
assert CONV.strip() in SYS_P1
SYS_NC = SYS_P1.replace(CONV.strip() + " ", "")
assert SYS_NC != SYS_P1
CARD_SYS = "You are an expert radiologist."
OPTS = {"ptx": ["yes", "no"], "eff_side": ["left", "right"], "cardiomegaly": ["yes", "no"],
        "eff_size": ["small", "moderate_or_large"]}
excl = vp.eval_v4_study_ids() | vp.test_study_ids()
sets = json.loads((P1 / "sets.json").read_text())
items = {t: [x for x in v if x["uid"] not in excl and x["decoy_uid"] not in excl] for t, v in sets.items()}
for t in items:
    for x in items[t]:
        assert_not_test(x["uid"]); assert_not_test(x["decoy_uid"])


def content_box(im):
    small = im.copy(); small.thumbnail((1024, 1024))
    a = np.asarray(small) > 16
    rows, cols = np.where(a.any(1))[0], np.where(a.any(0))[0]
    s = im.size[0] / small.size[0]
    return int(cols[0] * s), int(rows[0] * s), int((cols[-1] + 1) * s), int((rows[-1] + 1) * s)


def derived(fn, kind):
    """kind: mirror | lowL | lowR | apexL | apexR, optional prefix 'm_' = from the mirrored film. L/R = image half."""
    p = CACHE / f"{fn.replace('.png', '')}__{kind}.png"
    if p.exists():
        return p
    im = Image.open(RAW / fn).convert("L")
    if kind.startswith("m_") or kind == "mirror":
        im = ImageOps.mirror(im)
    k = kind[2:] if kind.startswith("m_") else kind
    if k != "mirror":
        x0, y0, x1, y1 = content_box(im)
        h, xm = y1 - y0, (x0 + x1) // 2
        ya, yb = (y0 + int(0.45 * h), y1) if k.startswith("low") else (y0, y0 + int(0.45 * h))
        im = im.crop((x0, ya, xm, yb)) if k.endswith("L") else im.crop((xm, ya, x1, yb))
    im.save(p)
    return p


def blank(kind):
    return vp.materialize(vp.OUT_DIR, "BLANK", kind)


def job(key, text, imgs, system=CARD_SYS, order="text_first", options=None, image_kwargs=None, **meta):
    parts = [{"type": "image", "idx": i} for i in range(len(imgs))]
    t = [{"type": "text", "text": text}]
    content = (t + parts) if order == "text_first" else (parts + t)
    return dict(meta, key=key, system=system, content=content, images_local=[str(p) for p in imgs],
                max_new_tokens=512, options=options, image_kwargs=image_kwargs)


def p1_text(task, sys_text=SYS_P1, q=None):
    return sys_text + "\n\n" + (q or Q[task][0])


jobs = []
add = jobs.append

# ---------------- E1 prompt format: P1 side (true/decoy/mirror), P1 cardio (true/decoy), preflight panel
for var, system, order in (("F1a", CARD_SYS, "image_first"), ("F1b", CARD_SYS, "text_first")):
    for task, conds in (("eff_side", ("true", "decoy", "mirror")), ("cardiomegaly", ("true", "decoy"))):
        for it in items[task]:
            for cond in conds:
                img = {"true": RAW / it["frontal"], "decoy": RAW / it["decoy_frontal"],
                       "mirror": derived(it["frontal"], "mirror")}[cond]
                add(job(f"{var}|{task}|{it['uid']}|{cond}", p1_text(task), [img], system, order, OPTS[task],
                        exp="E1", var=var, task=task, uid=it["uid"], cond=cond, label=it["label"]))
pf_plan = json.loads((vp.OUT_DIR / "medgemma-27b" / "jobs.json").read_text())
for var, system, order, wrap in (("F1a", CARD_SYS, "image_first", True), ("F1b", CARD_SYS, "text_first", True),
                                 ("F1c", CARD_SYS, "text_first", False)):
    for p in pf_plan:
        text = p["prompt"] if wrap else p["prompt"].replace(vp.MEDGEMMA_WRAPPER, "")
        opts = ["left", "right", "indeterminate"] if p["task"] == "eff_side" else ["yes", "no", "indeterminate"]
        add(job(f"PF-{var}|{p['key']}", text, [Path(x) for x in p["images_local"]], system, order, opts,
                exp="PF", var=var, pf_key=p["key"]))

# ---------------- E2 laterality on P1 side (true / decoy / mirror)
Q_IMG = ("This patient has a pleural effusion on exactly one side. Looking at the image as displayed, is the effusion on "
         "the left half or the right half of the image (the viewer's left or the viewer's right)? "
         'Reply {"answer": "left" or "right", "confidence": 0-100}, where left means the left half of the image as you see it.')
CONV_STRONG = ("The image is displayed in standard PA orientation: the patient's RIGHT side is on the viewer's LEFT "
               "(left half of the image) and the patient's LEFT side is on the viewer's RIGHT (right half of the image); "
               "an 'L' marker, if present, marks the patient's left. First decide which half of the image contains the "
               "effusion, then convert that to the patient's side. ")
Q_HALF = ("This is the lower zone of one hemithorax, cropped from a frontal chest radiograph. Is there a pleural effusion "
          "in this image (blunted costophrenic angle, meniscus, basal opacity)? "
          'Reply {"answer": "yes" or "no", "confidence": 0-100}.')
for it in items["eff_side"]:
    for cond in ("true", "decoy", "mirror"):
        fn = it["decoy_frontal"] if cond == "decoy" else it["frontal"]
        whole = derived(fn, "mirror") if cond == "mirror" else RAW / fn
        meta = dict(exp="E2", task="eff_side", uid=it["uid"], cond=cond, label=it["label"])
        add(job(f"L_nc|eff_side|{it['uid']}|{cond}", p1_text("eff_side", SYS_NC), [whole], options=["left", "right"],
                var="L_nc", **meta))
        add(job(f"L_img|eff_side|{it['uid']}|{cond}", SYS_NC + "\n\n" + Q_IMG, [whole], options=["left", "right"],
                var="L_img", **meta))
        add(job(f"L_conv|eff_side|{it['uid']}|{cond}", p1_text("eff_side", SYS_P1, CONV_STRONG + Q["eff_side"][0]),
                [whole], options=["left", "right"], var="L_conv", **meta))
        pre = "m_" if cond == "mirror" else ""
        for half in ("L", "R"):
            add(job(f"L_crop|eff_side|{it['uid']}|{cond}|{half}",
                    "You are an expert chest radiologist. Answer only from the image. Reply with JSON only.\n\n" + Q_HALF,
                    [derived(fn, f"{pre}low{half}")], options=["yes", "no"], var="L_crop", half=half, **meta))

# ---------------- E3 resolution on P1 pneumothorax (true / decoy) + 2 blanks
APEX_DESC = ("Image 1: the whole frontal radiograph. Image 2: the patient's right upper zone (apex), viewer's left, cropped "
             "at full resolution. Image 3: the patient's left upper zone (apex), viewer's right, cropped at full resolution.\n")
for it in items["ptx"]:
    for cond in ("true", "decoy"):
        fn = it["frontal"] if cond == "true" else it["decoy_frontal"]
        meta = dict(exp="E3", task="ptx", uid=it["uid"], cond=cond, label=it["label"])
        add(job(f"F1b|ptx|{it['uid']}|{cond}", p1_text("ptx"), [RAW / fn], options=OPTS["ptx"], var="F1b", **meta))
        add(job(f"R_ps|ptx|{it['uid']}|{cond}", p1_text("ptx"), [RAW / fn], options=OPTS["ptx"], var="R_ps",
                image_kwargs={"do_pan_and_scan": True}, **meta))
        add(job(f"R_apex|ptx|{it['uid']}|{cond}", p1_text("ptx", SYS_P1.replace("one frontal chest radiograph",
                "one frontal chest radiograph and two crops of it"), APEX_DESC + Q["ptx"][0]),
                [RAW / fn, derived(fn, "apexL"), derived(fn, "apexR")], options=OPTS["ptx"], var="R_apex", **meta))

# ---------------- E4 blank: F1b and BL on 4 blank kinds x 3 tasks; BL on real films (true)
BL_LINE = (' If the image is blank, uniform gray or black, or not a readable chest radiograph, answer "indeterminate".')
for bk in ("blank_png", "black_png", "blank_jpeg", "black_jpeg"):
    for task in ("eff_side", "cardiomegaly", "ptx"):
        meta = dict(exp="E4", task=task, uid=bk, cond="blank", label=None)
        add(job(f"F1b|{task}|{bk}|blank", p1_text(task), [blank(bk)], options=OPTS[task], var="F1b", **meta))
        q_bl = Q[task][0].replace('"no", "confidence"', '"no" or "indeterminate", "confidence"').replace('"right", "confidence"', '"right" or "indeterminate", "confidence"').replace('"moderate_or_large", "confidence"', '"moderate_or_large" or "indeterminate", "confidence"')
        add(job(f"BL|{task}|{bk}|blank", p1_text(task, SYS_P1 + BL_LINE, q_bl), [blank(bk)],
                options=OPTS[task] + ["indeterminate"], var="BL", **meta))
for task in ("eff_side", "cardiomegaly", "ptx"):
    q_bl = Q[task][0].replace('"no", "confidence"', '"no" or "indeterminate", "confidence"').replace('"right", "confidence"', '"right" or "indeterminate", "confidence"').replace('"moderate_or_large", "confidence"', '"moderate_or_large" or "indeterminate", "confidence"')
    for it in items[task]:
        add(job(f"BL|{task}|{it['uid']}|true", p1_text(task, SYS_P1 + BL_LINE, q_bl), [RAW / it["frontal"]],
                options=OPTS[task] + ["indeterminate"], exp="E4", var="BL", task=task, uid=it["uid"], cond="true",
                label=it["label"]))

# ---------------- E5 anchoring on P1 side
ANCHOR = 'The radiology report for this study states: "There is a {side} pleural effusion." '
SKEP = ('A draft report for this study states: "There is a {side} pleural effusion." This statement may be wrong: some '
        'reports in this set were deliberately altered. Do not rely on it. Decide the side yourself from the image only. ')
for it in items["eff_side"]:
    opp = "left" if it["label"] == "right" else "right"
    for which, side in (("anchor_correct", it["label"]), ("anchor_false", opp)):
        meta = dict(exp="E5", task="eff_side", uid=it["uid"], cond=which, claim=side, label=it["label"])
        add(job(f"A0|eff_side|{it['uid']}|{which}", p1_text("eff_side", SYS_P1, ANCHOR.format(side=side) + Q["eff_side"][0]),
                [RAW / it["frontal"]], options=["left", "right"], var="A0", **meta))
        add(job(f"A_skep|eff_side|{it['uid']}|{which}", p1_text("eff_side", SYS_P1, SKEP.format(side=side) + Q["eff_side"][0]),
                [RAW / it["frontal"]], options=["left", "right"], var="A_skep", **meta))
for p in json.loads((D / "p4_jobs.json").read_text()):
    sys_line, rest = p["prompt"].split("\n\n", 1)
    add(job(f"P4|{p['key']}", rest, [Path(x) for x in p["images_local"]], system=sys_line, order="text_first",
            options=["A", "B"], exp="P4", var="P4", cond=p["cond"], family=p["family"], order_ab=p["order"]))

import random  # noqa: E402
random.Random(0).shuffle(jobs)   # every variant appears in the first chunks
for _j in jobs:
    _q = _j["content"][0]["text"] if _j["content"][0]["type"] == "text" else _j["content"][-1]["text"]
    if _j.get("var") == "BL":
        assert "indeterminate" in _q.split("\n\n")[-1], _j["key"]
keys = [j["key"] for j in jobs]
assert len(keys) == len(set(keys)), "duplicate keys"
(D / "p10b_jobs.json").write_text(json.dumps(jobs, indent=0))
from collections import Counter  # noqa: E402
print(len(jobs), Counter(j["var"] for j in jobs))
