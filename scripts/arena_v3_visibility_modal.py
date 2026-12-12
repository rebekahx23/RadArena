"""Arena v3 visibility readers on Modal CPU containers (no GPU). Owner: visibility agent.

Everything heavy runs remotely; the laptop only uploads inputs once and writes the small results back.
  uv run --with modal==1.7.0 modal run scripts/arena_v3_visibility_modal.py --mode upload    # images + RAD-DINO emb -> volume
  uv run --with modal==1.7.0 modal run scripts/arena_v3_visibility_modal.py --mode smoke     # 24 films
  uv run --with modal==1.7.0 modal run scripts/arena_v3_visibility_modal.py --mode features  # all train/dev films
  uv run --with modal==1.7.0 modal run scripts/arena_v3_visibility_modal.py --mode fit       # validate + tag pools
Inputs touched: TRAIN / DEV_FROZEN studies of configs/arena_v3_splits.json only (eval v4, S5, LoRA held-out and the
reserved hash-test split are never uploaded or read). XRV weights come from the local ~/.torchxrayvision cache.
"""
import json
import time
from pathlib import Path

import modal

ROOT = Path(__file__).resolve().parents[1]
VOL_NAME = "radarena-arena-v3-visibility-data"
XRV_CACHE = Path.home() / ".torchxrayvision/models_data"
W_RES = "pc-nih-rsna-siim-vin-resnet50-test512-e400-state.pt"
W_SEG = "pspnet_chestxray_best_model_4.pth"
EMB = "runs/_scratch/sf-p12-raddino-20261206"
OUT = ROOT / "runs/arena-v3/visibility"

app = modal.App("radarena-arena-v3-visibility")
vol = modal.Volume.from_name(VOL_NAME, create_if_missing=True)
image = (modal.Image.debian_slim(python_version="3.12")
         .pip_install("torch==2.9.1", "torchvision==0.24.1", extra_index_url="https://download.pytorch.org/whl/cpu")
         .pip_install("torchxrayvision==1.5.7", "scikit-learn==1.7.2", "scipy", "scikit-image", "numpy<2.4",
                      "pillow", "dspy[litellm]==3.4.0", "python-dotenv")
         .add_local_file(XRV_CACHE / W_RES, f"/root/.torchxrayvision/models_data/{W_RES}", copy=True)
         .add_local_file(XRV_CACHE / W_SEG, f"/root/.torchxrayvision/models_data/{W_SEG}", copy=True)
         .add_local_dir(ROOT / "src", "/repo/src")
         .add_local_file(ROOT / "configs/arena_v3_splits.json", "/repo/configs/arena_v3_splits.json")
         .add_local_file(ROOT / "data/processed/studies.jsonl", "/repo/data/processed/studies.jsonl")
         .add_local_file(ROOT / "data/raw/iu_xray/indiana_reports.csv", "/repo/data/raw/iu_xray/indiana_reports.csv")
         .add_local_file(ROOT / f"{EMB}/images.json", f"/repo/{EMB}/images.json")
         .add_local_file(ROOT / "runs/arena-v3/pools/train.jsonl", "/repo/runs/arena-v3/pools/train.jsonl")
         .add_local_file(ROOT / "runs/arena-v3/pools/dev_frozen.jsonl", "/repo/runs/arena-v3/pools/dev_frozen.jsonl")
         .add_local_file(ROOT / "runs/arena-v3/pools/manifest.json", "/repo/runs/arena-v3/pools/manifest.json"))


def _setup():
    import os
    import sys
    sys.path.insert(0, "/repo/src")
    os.chdir("/repo")
    for link, target in (("/repo/data/raw/iu_xray/images", "/data/images"), (f"/repo/{EMB}/emb", "/data/emb")):
        Path(link).parent.mkdir(parents=True, exist_ok=True)
        if not Path(link).exists():
            os.symlink(target, link)


@app.function(image=image, cpu=4.0, memory=6144, timeout=1800, volumes={"/data": vol}, max_containers=20, retries=1)
def features(films: list):
    import torch
    torch.set_num_threads(4)
    _setup()
    from radarena.arena_v3.visibility import FilmReader
    rd = FilmReader(device="cpu")
    out, t0 = [], time.time()
    for u, fn, sp in films:
        try:
            f = rd.read(f"/data/images/{fn}")
        except Exception as e:  # noqa: BLE001
            f = {"error": repr(e)[:200]}
        f.update(uid=u, filename=fn, split=sp)
        out.append(f)
    return {"rows": out, "sec": time.time() - t0}


@app.function(image=image, cpu=4.0, memory=8192, timeout=1800, volumes={"/data": vol})
def fit_tag(features_jsonl: str):
    _setup()
    from radarena.arena_v3 import visibility as v
    v.OUT_DIR.mkdir(parents=True, exist_ok=True)
    v.FEATURES.write_text(features_jsonl)
    rd = v.Readers()
    summary = rd.summary()
    v.READERS_JSON.write_text(json.dumps(summary, indent=1) + "\n")
    man = v.tag_pools(rd)
    return {"readers.json": v.READERS_JSON.read_text(),
            "tag_manifest.json": (v.OUT_DIR / "tag_manifest.json").read_text(),
            "train.visibility.jsonl": (v.POOLS / "train.visibility.jsonl").read_text(),
            "dev_frozen.visibility.jsonl": (v.POOLS / "dev_frozen.visibility.jsonl").read_text(),
            "picked": summary["picked"], "coverage": man["coverage"]}


def panel():
    sp = json.loads((ROOT / "configs/arena_v3_splits.json").read_text())
    ex = sp["excluded"]
    bad = set(ex["eval_v4"]) | set(ex["s5_test"]) | set(ex["lora_heldout"]) | set(sp["reserved_test_split"])
    films = {r["uid"]: r["filename"] for r in json.loads((ROOT / f"{EMB}/images.json").read_text())}
    out = []
    for split in ("train", "dev_frozen"):
        for u in sp[split]:
            assert u not in bad
            out.append((u, films[u], split))
    return out


@app.local_entrypoint()
def main(mode: str = "smoke", chunk: int = 60):
    OUT.mkdir(parents=True, exist_ok=True)
    films = panel()
    if mode == "upload":
        with vol.batch_upload(force=True) as b:
            for _, fn, _ in films:
                b.put_file(str(ROOT / "data/raw/iu_xray/images" / fn), f"/images/{fn}")
            for p in sorted((ROOT / EMB / "emb").glob("*.npz")):
                b.put_file(str(p), f"/emb/{p.name}")
        print(f"uploaded {len(films)} films + embeddings to {VOL_NAME}")
        return
    if mode in ("smoke", "features"):
        todo = films[:24] if mode == "smoke" else films
        chunks = [todo[i:i + chunk] for i in range(0, len(todo), chunk)]
        dst = OUT / ("film_features_smoke.jsonl" if mode == "smoke" else "film_features.jsonl")
        t0, n, secs = time.time(), 0, 0.0
        with dst.open("w") as fh:
            for res in features.map(chunks, order_outputs=False):
                for r in res["rows"]:
                    fh.write(json.dumps(r) + "\n")
                n += len(res["rows"])
                secs += res["sec"]
                print(f"{n}/{len(todo)} films, wall {time.time() - t0:.0f}s", flush=True)
        errs = sum("error" in json.loads(l) for l in dst.read_text().splitlines())
        print(f"done: {n} films, {errs} errors, container-seconds {secs:.0f} (4 vCPU each)")
        return
    if mode == "fit":
        res = fit_tag.remote((OUT / "film_features.jsonl").read_text())
        (OUT / "readers.json").write_text(res["readers.json"])
        (OUT / "tag_manifest.json").write_text(res["tag_manifest.json"])
        for k in ("train.visibility.jsonl", "dev_frozen.visibility.jsonl"):
            (ROOT / "runs/arena-v3/pools" / k).write_text(res[k])
        print(json.dumps({"picked": res["picked"], "coverage": res["coverage"]}, indent=1))
