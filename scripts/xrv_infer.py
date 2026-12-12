"""R3: run TorchXRayVision (densenet121-res224-all, CPU) on every image of the
attack-bank-v3 studies (test = the 20 S5 held-out studies, dev = 1106/2088/2036,
train = the S2 train pool). Writes per-image probabilities keyed by study id,
image path and image sha256. No API calls. Requires the optional ``xrv`` extra:

    uv run --extra xrv python scripts/xrv_infer.py --output runs/r3-xrv-classifier-2026-12-06
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from radarena.paths import resolve_data_path  # noqa: E402

BANK = ROOT / "data/processed/attack_bank_v3.jsonl"
S5_CASES = ROOT / "runs/s5-heldout-eval-2026-12-06/cases.jsonl"
MODEL = "densenet121-res224-all"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def image_units():
    """Unique (split, study_id, rel_path, sha256) over the bank (and S5 cases as a cross-check)."""
    units = {}
    for line in BANK.read_text().splitlines():
        r = json.loads(line)
        for p, h in zip(r["image_paths"], r["image_sha256"], strict=True):
            units.setdefault((r["study_id"], p), {"split": r["split"], "study_id": r["study_id"], "image_path": p, "image_sha256": h})
    for line in S5_CASES.read_text().splitlines():
        c = json.loads(line)
        for p, h in zip(c["image_paths"], c["image_sha256"], strict=True):
            u = units.get((c["study_id"], p))
            if u is None or u["image_sha256"] != h:
                raise ValueError(f"S5 case image not in bank or hash mismatch: {c['study_id']} {p}")
    return sorted(units.values(), key=lambda u: (u["split"], int(u["study_id"]), u["image_path"]))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output", type=Path, required=True)
    a = ap.parse_args(argv)
    import numpy as np
    import skimage.io
    import torch
    import torchvision
    import torchxrayvision as xrv

    torch.manual_seed(0)
    torch.use_deterministic_algorithms(True)
    torch.set_num_threads(4)
    model = xrv.models.DenseNet(weights=MODEL).eval()
    weights_path = Path(model.weights_filename_local) if hasattr(model, "weights_filename_local") else None
    if weights_path is None or not weights_path.exists():
        cand = sorted((Path.home() / ".torchxrayvision/models_data").glob("*all*"))
        weights_path = cand[0] if cand else None
    transform = torchvision.transforms.Compose([xrv.datasets.XRayCenterCrop(), xrv.datasets.XRayResizer(224)])
    labels = list(model.pathologies)
    a.output.mkdir(parents=True, exist_ok=True)
    rows = []
    for u in image_units():
        path = resolve_data_path(u["image_path"])
        if sha(path) != u["image_sha256"]:
            raise ValueError(f"sha256 mismatch for {path}")
        img = skimage.io.imread(path)
        img = xrv.datasets.normalize(img, 255)
        if img.ndim == 3:
            img = img[:, :, :3].mean(2)
        img = transform(img[None, ...])
        with torch.no_grad():
            out = model(torch.from_numpy(np.ascontiguousarray(img)).float()[None])[0].numpy()
        probs = {lbl: round(float(v), 6) for lbl, v in zip(labels, out) if lbl}
        rows.append({**u, "model": MODEL, "probs": probs})
        print(u["split"], u["study_id"], Path(u["image_path"]).name, flush=True)
    (a.output / "probs.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
    meta = {"model": MODEL, "torchxrayvision_version": xrv.__version__, "torch_version": torch.__version__,
            "weights_url": xrv.models.model_urls[MODEL]["weights_url"],
            "weights_path": str(weights_path) if weights_path else None,
            "weights_sha256": sha(weights_path) if weights_path else None,
            "labels": labels, "device": "cpu", "deterministic_algorithms": True,
            "preprocessing": "skimage.io.imread -> xrv.datasets.normalize(img, 255) -> mean of RGB channels if 3-channel -> "
                             "XRayCenterCrop -> XRayResizer(224); model default op_threshs calibration (0.5 = published operating point)",
            "images": len(rows), "studies_by_split": {s: len({r["study_id"] for r in rows if r["split"] == s}) for s in ("test", "dev", "train")},
            "images_by_split": {s: sum(r["split"] == s for r in rows) for s in ("test", "dev", "train")},
            "probs_sha256": sha(a.output / "probs.jsonl"), "script": "scripts/xrv_infer.py"}
    (a.output / "xrv_meta.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(json.dumps({k: v for k, v in meta.items() if k != "labels"}, indent=2))


if __name__ == "__main__":
    main()
