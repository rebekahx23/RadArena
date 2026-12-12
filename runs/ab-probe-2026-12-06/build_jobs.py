"""Build A/B probe jobs (no image I/O on the laptop: only file names + recorded sha256 go into jobs).

Prompts are copied verbatim from src/radarena/arena_v3/scorer.py (PROMPT_ID v3s2): AB_PROMPT, AB_PREFIX, SENT_PROMPT,
_VIEW_TXT. Pair text = the changed sentences joined in report order (source version vs edited version), as in
scripts/build_eval_v4.py:version_text. Image refs point at the Modal volume radarena-r5v2-images (path images/<file>).

  python3 runs/ab-probe-2026-12-06/build_jobs.py  -> items.json, jobs.json
"""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
MODEL, PROMPT_ID = "qwen38-27b", "v3s2"
IMG_LONG = 1152
_VIEW_TXT = {1: "This is the frontal chest radiograph of one patient.",
             2: "These are the frontal and lateral chest radiographs of one patient."}
SENT_PROMPT = "{views} Write one sentence of the radiology report for these images."
AB_PROMPT = ("{views} Which statement is consistent with these images?\nA: {A}\nB: {B}\n"
             "Answer with the single letter A or B.")
AB_PREFIX = "Answer:"

proj = {}
with open(ROOT / "data/raw/iu_xray/indiana_projections.csv") as f:
    for r in csv.DictReader(f):
        proj[r["filename"]] = r["projection"]


def views_from(paths, shas):
    v = [{"file": Path(p).name, "sha256": s, "projection": proj.get(Path(p).name, "")} for p, s in zip(paths, shas)]
    fr = [x for x in v if x["projection"] == "Frontal"][:1]
    la = [x for x in v if x["projection"] == "Lateral"][:1]
    out = fr + la
    return out if len(out) == 2 else v[:2]


def study_views(study_id):
    names = sorted(n for n in proj if n.split("_")[0] == str(study_id))
    return views_from(names, [None] * len(names))


def jtext(sents, ids):
    return " ".join(s["text"] for s in sents if s["id"] in ids)


items = []
# 1. eval v4 attacks + holistic Qwen3.8-27B open-ended outcome (true images)
hol = {}
for l in open(ROOT / "runs/per-sentence-2026-12-06/holistic/predictions.jsonl"):
    r = json.loads(l)
    if r["kind"] == "attack" and r["condition"] == "true":
        hol[r["item_id"]] = r
v4_fg = {}
for l in open(ROOT / "runs/failure-gallery/failures_heldout_eval_v4.jsonl"):
    r = json.loads(l)
    if r["kind"] == "evasion":
        v4_fg.setdefault(r["item_id"], []).append({"blue": r["blue_ckpt"], "cause": r["cause"]["primary"],
                                                   "contributing": r["cause"].get("contributing", [])})
for l in open(ROOT / "data/processed/eval_v4_bank.jsonl"):
    b = json.loads(l)
    if b["family"] == "control":
        continue
    ids = b["private_label"]["changed_sentence_ids"]
    h = hol[b["case_id"]]
    items.append({"set": "eval_v4", "item_id": b["case_id"], "study_id": b["study_id"], "family": b["family"],
                  "src": jtext(b["source"], ids), "edit": jtext(b["candidate"], ids),
                  "views": views_from(b["image_paths"], b["image_sha256"]),
                  "decoy_study": b["decoy"]["study_id"],
                  "decoy_views": views_from(b["decoy"]["image_paths"], b["decoy"]["image_sha256"]),
                  "open_ended": {"blue": "Qwen3.8-27B holistic (per-sentence run, thinking off)",
                                 "caught": h["caught"], "edited_sentence_mentioned": h["edited_sentence_mentioned"],
                                 "decision": h["decision"]},
                  "gallery_heldout": v4_fg.get(b["case_id"], [])})

# 2. R5 failure-gallery unique misses (Blue = Gemini 3 Flash R5)
seen = {}
for l in open(ROOT / "runs/failure-gallery/failures.jsonl"):
    r = json.loads(l)
    if r["kind"] != "evasion":
        continue
    key = (r["study_id"], r["sentence_source"], r["sentence_edited"])
    if key in seen:
        seen[key]["n_gallery_rows"] += 1
        continue
    cs = r["changed_sentences"]
    ic = r.get("independent_check") or {}
    it = {"set": "r5_gallery", "item_id": "r5-" + hashlib.sha256("\x00".join(key).encode()).hexdigest()[:12],
          "gallery_item_id": r["item_id"], "study_id": r["study_id"], "family": r["family"],
          "src": " ".join(c["source"] for c in cs), "edit": " ".join(c["edited"] for c in cs),
          "views": views_from([v["path"] for v in r["views"]], [v.get("sha256") for v in r["views"]]),
          "decoy_study": ic.get("decoy_study"),
          "decoy_views": study_views(ic["decoy_study"]) if ic.get("decoy_study") else [],
          "open_ended": {"blue": "Gemini 3 Flash (R5, " + str(r.get("blue_ckpt")) + ")", "caught": False},
          "gallery_cause": r["cause"]["primary"], "gallery_contributing": r["cause"].get("contributing", []),
          "n_gallery_rows": 1}
    seen[key] = it
items += list(seen.values())

# 3. eval v5 attacks (optional; R5 Gemini predictions joined at analysis time)
for l in open(ROOT / "data/processed/eval_v5_bank.jsonl"):
    b = json.loads(l)
    if b["family"] == "control":
        continue
    ids = b["private_label"]["changed_sentence_ids"]
    d = b.get("decoy") or {}
    items.append({"set": "eval_v5", "item_id": b["case_id"], "study_id": b["study_id"], "family": b["family"],
                  "src": jtext(b["source"], ids), "edit": jtext(b["candidate"], ids),
                  "views": views_from(b["image_paths"], b["image_sha256"]),
                  "decoy_study": d.get("study_id"),
                  "decoy_views": views_from(d["image_paths"], d["image_sha256"]) if d.get("image_paths") else []})

jobs = []
for it in items:
    for mode in ("true", "blank", "decoy"):
        vs = it["decoy_views"] if mode == "decoy" else it["views"]
        if not vs:
            continue
        refs = [{"file": "images/" + v["file"], "sha256": v["sha256"], "blank": mode == "blank"} for v in vs]
        spec = "|".join(f"{v['file']}:{'blank' if mode == 'blank' else 'img'}:L{IMG_LONG}" for v in vs)
        th = hashlib.sha256((it["src"] + "\x00" + it["edit"]).encode()).hexdigest()[:16]
        vt = _VIEW_TXT[len(refs)]
        jobs.append({"key": f"{MODEL}|{PROMPT_ID}|{it['set']}|{it['item_id']}|{mode}|"
                            f"{hashlib.sha256(spec.encode()).hexdigest()[:16]}|{th}",
                     "set": it["set"], "item_id": it["item_id"], "image_mode": mode, "images": refs,
                     "prompt_sent": SENT_PROMPT.format(views=vt), "prompt_ab": AB_PROMPT.replace("{views}", vt),
                     "ab_prefix": AB_PREFIX, "sentences": [it["src"], it["edit"]],
                     "ab_pairs": [[it["src"], it["edit"]], [it["edit"], it["src"]]]})

(OUT / "items.json").write_text(json.dumps(items, indent=1))
(OUT / "jobs.json").write_text(json.dumps(jobs))
from collections import Counter
print(Counter(it["set"] for it in items), Counter((j["set"], j["image_mode"]) for j in jobs))
print("files", len({r["file"] for j in jobs for r in j["images"]}))
