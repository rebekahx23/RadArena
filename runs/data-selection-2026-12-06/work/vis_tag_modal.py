"""Tag R5 attacks with the existing arena v3 visibility readers, on Modal CPU (no local reader runs).
Reuses the visibility agent's volume (read only) and precomputed film features. App: radarena-teacher-vis."""
import json
from pathlib import Path
import modal
ROOT = Path(__import__("os").environ.get("RADARENA_ROOT", "."))
EMB = "runs/_scratch/sf-p12-raddino-20261206"
app = modal.App("radarena-teacher-vis")
vol = modal.Volume.from_name("radarena-arena-v3-visibility-data")
image = (modal.Image.debian_slim(python_version="3.12")
         .pip_install("scikit-learn==1.7.2", "scipy", "numpy<2.4", "pillow", "dspy[litellm]==3.4.0", "python-dotenv")
         .add_local_dir(ROOT / "src", "/repo/src")
         .add_local_file(ROOT / "configs/arena_v3_splits.json", "/repo/configs/arena_v3_splits.json")
         .add_local_file(ROOT / "data/processed/studies.jsonl", "/repo/data/processed/studies.jsonl")
         .add_local_file(ROOT / "data/raw/iu_xray/indiana_reports.csv", "/repo/data/raw/iu_xray/indiana_reports.csv")
         .add_local_file(ROOT / f"{EMB}/images.json", f"/repo/{EMB}/images.json")
         .add_local_file(ROOT / "runs/arena-v3/pools/manifest.json", "/repo/runs/arena-v3/pools/manifest.json")
         .add_local_file(ROOT / "runs/arena-v3/visibility/film_features.jsonl",
                         "/repo/runs/arena-v3/visibility/film_features.jsonl"))

@app.function(image=image, cpu=4.0, memory=8192, timeout=1500, volumes={"/data": vol})
def tag(items: list):
    import os, sys
    sys.path.insert(0, "/repo/src"); os.chdir("/repo")
    link = Path(f"/repo/{EMB}/emb")
    if not link.exists():
        os.symlink("/data/emb", link)
    from radarena.arena_v3 import visibility as v
    rd = v.Readers(verbose=False)
    out = {it["item_id"]: rd.tag(it) for it in items}
    # sanity: re-tag 40 train pool items to confirm we reproduce the stored tags
    return {"tags": out, "picked": {f"{a}|{b}": r for (a, b), r in rd.pick.items()}}

@app.local_entrypoint()
def main():
    d = ROOT / "runs/_scratch/adversary-vs-teacher"
    rows = json.loads((d / "r5_episodes.json").read_text())
    items = [r["vis_item"] for r in rows if r["vis_item"]]
    pool = [json.loads(l) for l in (ROOT / "runs/arena-v3/pools/train.visibility.jsonl").read_text().splitlines()[:60]]
    chk = [{k: p.get(k) for k in ("study_id", "family", "finding", "side", "source_side", "size", "source_size")}
           | {"item_id": "CHK/" + p["item_id"]} for p in pool]
    res = tag.remote(items + chk)
    (d / "r5_visibility.json").write_text(json.dumps(res, indent=0))
    stored = {"CHK/" + p["item_id"]: p["visibility"] for p in pool}
    same = sum(stored[k].get("score") == res["tags"][k].get("score") for k in stored)
    print("reproduced stored pool tags:", same, "/", len(stored))
