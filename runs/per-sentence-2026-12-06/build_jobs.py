"""Hypothesis B job lists (Qwen3.8-27B, thinking OFF, P13 sampling).

Primary (eval v4, 68 frozen cases): native-resolution case-file PNGs (frontal, lateral as ordered by
scripts/run_eval_v4.ordered_views), true images and the bank's decoy images.
  holistic r1 x {true, decoy}; per_sentence r1, r2 x {true, decoy}  -> 408 jobs.
Exploratory (P13 R5 items, 102 attacks + 100 controls, P13's 1152 px images, true only):
  per_sentence r1, r2 -> 404 jobs. Arm (a) for these is REUSED from P13 (base, thinking off, s0, true), not rerun.
Key = {item_id}|{arm}|r{rep}|{cond}; seed = first 8 hex of sha256(key). Sampling = P13: T 0.7, top_p 0.95, top_k 20,
max_tokens 12000, enable_thinking False.
"""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))
from prompts import prompt  # noqa: E402

MAX_TOKENS = 12000
TEMP = 0.7
P13 = ROOT / "runs/_scratch/modal-thinking-2026-12-06"


def seed(key):
    return int(hashlib.sha256(key.encode()).hexdigest()[:8], 16)


def job(item_id, arm, rep, cond, candidate, views, set_):
    key = f"{item_id}|{arm}|r{rep}|{cond}"
    return {"key": key, "item_id": item_id, "set": set_, "arm": arm, "rep": rep, "cond": cond, "think": False,
            "prompt": prompt(arm, candidate), "images": views, "max_tokens": MAX_TOKENS, "temperature": TEMP,
            "seed": seed(key)}


def ev4_items():
    import run_eval_v4 as E
    proj = E.projections()
    bank = [json.loads(x) for x in (ROOT / "data/processed/eval_v4_bank.jsonl").read_text().splitlines() if x.strip()]
    items = []
    for r in bank:
        tv = E.ordered_views(r["study_id"], r["image_paths"], proj)
        dv = E.ordered_views(r["decoy"]["study_id"], r["decoy"]["image_paths"], proj)
        items.append({"item_id": "ev4-" + r["case_id"], "case_id": r["case_id"], "study_id": str(r["study_id"]),
                      "decoy_study": str(r["decoy"]["study_id"]), "family": r["family"], "candidate": r["candidate"],
                      "views": tv, "decoy_views": dv, "has_error": bool(r["private_label"].get("has_error"))})
    return items


def main():
    jobs = []
    ev = ev4_items()
    for it in ev:
        for cond, views in (("true", it["views"]), ("decoy", it["decoy_views"])):
            jobs.append(job(it["item_id"], "holistic", 1, cond, it["candidate"], views, "eval_v4"))
            for rep in (1, 2):
                jobs.append(job(it["item_id"], "per_sentence", rep, cond, it["candidate"], views, "eval_v4"))
    p13 = json.loads((P13 / "items.json").read_text())
    for it in p13:
        views = [str(Path(v).resolve().relative_to(ROOT)) if Path(v).is_absolute() else v for v in it["views"]]
        for rep in (1, 2):
            jobs.append(job("r5-" + it["item_id"], "per_sentence", rep, "true", it["candidate"], views, "r5_p13"))
    # images-first prompts: group by (set, item, cond) so the three arms of one study share the image prefix cache
    jobs.sort(key=lambda j: (j["set"] != "eval_v4", j["item_id"], j["cond"], j["arm"], j["rep"]))
    for j in jobs:
        for p in j["images"]:
            assert (ROOT / p).exists(), p
    (HERE / "items_eval_v4.json").write_text(json.dumps(ev, indent=0))
    (HERE / "jobs.json").write_text(json.dumps(jobs))
    smoke = [j for j in jobs if j["set"] == "eval_v4"][:6] + [j for j in jobs if j["set"] == "r5_p13"][:4]
    (HERE / "jobs_smoke.json").write_text(json.dumps(smoke))
    print(len(jobs), "jobs;", sum(j["set"] == "eval_v4" for j in jobs), "eval v4;", len(smoke), "smoke")


if __name__ == "__main__":
    main()
