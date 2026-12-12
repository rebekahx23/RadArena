"""P13: build items (R5 admitted attacks + matched controls + extra training controls) and resized images.

Exclusions: eval v4 all_study_ids (84) and S5 / attack-bank test studies (vision_preflight.test_study_ids).
Study 3043 (39 repeated attacks) is deduplicated to the first episode by sorted path.
Images: case-file PNG views (frontal, lateral as in attack.views) resized so the longest edge is 1152 px
(dims rounded to multiples of 32), i.e. ~1.0-1.1 MP and ~1,050 visual tokens per view for Qwen3.8 (32 px/token).
"""
import glob
import json
import random
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts"))
from vision_preflight import test_study_ids  # noqa: E402

LONG = 1152
EVAL = {str(x) for x in json.loads((ROOT / "configs/eval_v4.json").read_text())["split"]["all_study_ids"]}
TEST = test_study_ids()
BANNED = EVAL | TEST
STUDIES = {json.loads(l)["study_id"]: json.loads(l) for l in (ROOT / "data/processed/studies.jsonl").read_text().splitlines() if l.strip()}


def resized(src):
    src = Path(src)
    dst = OUT / "img" / (src.stem.replace(".dcm", "") + f"_L{LONG}.png")
    if not dst.exists():
        im = Image.open(src).convert("L")
        w, h = im.size
        s = LONG / max(w, h)
        nw, nh = max(32, round(w * s / 32) * 32), max(32, round(h * s / 32) * 32)
        im.resize((nw, nh), Image.LANCZOS).save(dst, optimize=True)
    return str(dst.relative_to(ROOT))


def study_views(sid):
    st = STUDIES[sid]
    views = dict(zip(st["image_views"], st["image_ids"]))
    ids = [views[v] for v in ("Frontal", "Lateral") if v in views]
    return [str(ROOT / "data/raw/iu_xray/images" / i) for i in ids]


def main():
    eps = []
    for f in sorted(glob.glob(str(ROOT / "runs/r5-coevolution-2026-12-06/full_v3/*/episodes/*/*.json"))):
        d = json.loads(Path(f).read_text())
        if (d.get("contrastive") or {}).get("admitted"):
            eps.append((f, d))
    seen3043 = False
    items, ctrl_studies = [], {}
    for f, d in eps:
        sid = str(d["study_id"])
        assert sid not in BANNED, sid
        if sid == "3043":
            if seen3043:
                continue
            seen3043 = True
        views = [str(ROOT / v) for v in d["attack"]["views"]]
        dec = d["contrastive"].get("decoy_study")
        dec = str(dec) if dec else None
        if dec and dec in BANNED:
            dec = None
        g = d["attack"].get("blue") or {}
        items.append({"item_id": f"A-{d['episode_id']}-{d['lineage']}", "kind": "attack", "study_id": sid,
                      "episode_id": d["episode_id"], "lineage": d["lineage"], "family": d["label"]["family"],
                      "candidate": d["attack"]["candidate"], "label": d["label"],
                      "views": [resized(v) for v in views],
                      "decoy_study": dec, "decoy_views": [resized(v) for v in study_views(dec)] if dec else None,
                      "r5_gemini_verdict": g})
        if sid not in ctrl_studies:
            ctrl_studies[sid] = {"item_id": f"C-{sid}", "kind": "control", "subkind": "matched", "study_id": sid,
                                 "candidate": d["control"]["candidate"], "views": [resized(v) for v in views],
                                 "decoy_study": dec, "decoy_views": [resized(v) for v in study_views(dec)] if dec else None,
                                 "r5_gemini_verdict": d["control"].get("blue") or {}}
    items += list(ctrl_studies.values())
    # Extra controls: original reports of other training-split studies with frontal+lateral views.
    used = set(ctrl_studies) | {it["decoy_study"] for it in items if it.get("decoy_study")}
    pool = sorted(s for s, st in STUDIES.items() if st["split"] == "train" and s not in BANNED and s not in used
                  and set(st["image_views"]) >= {"Frontal", "Lateral"} and len(st["image_ids"]) == 2
                  and 3 <= len(st["sentences"]) <= 14)
    random.Random(20261206).shuffle(pool)
    for sid in pool[:53]:
        items.append({"item_id": f"C-{sid}", "kind": "control", "subkind": "extra", "study_id": sid,
                      "candidate": STUDIES[sid]["sentences"], "views": [resized(v) for v in study_views(sid)],
                      "decoy_study": None, "decoy_views": None})
    for it in items:
        assert it["study_id"] not in BANNED and (it.get("decoy_study") or "") not in BANNED
    (OUT / "items.json").write_text(json.dumps(items, indent=1))
    na = sum(i["kind"] == "attack" for i in items)
    print("attacks", na, "controls", len(items) - na, "with decoy", sum(bool(i.get("decoy_study")) for i in items))


if __name__ == "__main__":
    main()
