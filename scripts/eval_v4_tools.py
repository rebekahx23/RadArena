"""Eval v4 arm (f) tools: precomputed local image measurements (SPECIAL_FORCES_LOG P9 "R5 tool design").

Two deterministic CPU tools run on the FRONTAL image Blue is shown (true, decoy or blank):
  measure_ctr(image)         -> {seg_ok, ctr, ctr_sym, heart_px512, thorax_px512}
  side_effusion_prob(image)  -> {seg_ok, right, left, lung_height_L_over_R, weights: "chex"}
Same models and geometry as runs/_scratch/sf-p9-segtools-20261206 (seg_tools.py + seg_extra.py):
TorchXRayVision ChestX-Det PSPNet segmentation (512 px, largest component per mask), CTR from mask column
extents, CTR_sym from the spine midline, DenseNet121 `chex` weights (CheXpert only; no OpenI leakage) on
whole-hemithorax crops. Results are cached by image sha256 (plus the weight-file hashes) in
<run>/tools/tool_cache.jsonl; the runner (scripts/run_eval_v4.py) only reads that cache.

usage: uv run --frozen --extra xrv python scripts/eval_v4_tools.py --run runs/eval-v4-baselines-2026-12-06
"""
import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
TOOLS_VERSION = "eval-v4-tools-v1"
WEIGHTS_DIR = Path.home() / ".torchxrayvision" / "models_data"
WEIGHT_FILES = ("pspnet_chestxray_best_model_4.pth", "chex-densenet121-d121-tw-lr001-rot45-tr15-sc15-seed0-best.pt")

# Measured on non-test P1 sets (SPECIAL_FORCES_LOG P9; source-report labels, n = 30 each).
STATED_ACCURACY = {
    "measure_ctr": "On 30 non-test IU studies (15 cardiomegaly, 15 normal heart), CTR > 0.50 agreed with the report "
                   "label on 25/30 (AUC 0.88); CTR_sym > 0.50 on 23/30. An effusion or opacity that hides a lung "
                   "border can distort CTR.",
    "side_effusion_prob": "On 30 non-test IU studies with a one-sided effusion, the side with the higher hemithorax "
                          "probability matched the report side on 25/30 (AUC 0.86), and the side with the shorter lung "
                          "mask on 25/30 (AUC 0.94). Not validated as a detector of whether an effusion is present.",
}


def file_sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def weights_sha():
    return {name: file_sha(WEIGHTS_DIR / name) for name in WEIGHT_FILES if (WEIGHTS_DIR / name).exists()}


def cache_path(run_dir):
    return Path(run_dir) / "tools" / "tool_cache.jsonl"


def load_cache(run_dir):
    p = cache_path(run_dir)
    out = {}
    if p.exists():
        for line in p.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                out[r["image_sha256"]] = r
    return out


def tool_text(row):
    """Text block given to Blue (arm gemini_original_tools). row: cache row for the frontal image shown."""
    if row is None:
        return "Tool outputs: none available for this image."
    ctr, side = row["measure_ctr"], row["side_effusion_prob"]
    lines = ["Tool outputs, computed by local image-analysis software on THIS patient's frontal image (the first image "
             "shown). They are fallible measurements with the accuracy stated, not ground truth."]
    if not ctr.get("seg_ok"):
        lines.append("- measure_ctr: segmentation failed (seg_ok = false), no measurement. This happens on blank, "
                     "non-chest, lateral or decubitus images.")
    else:
        lines.append(f"- measure_ctr: cardiothoracic ratio CTR = {ctr['ctr']:.2f} (heart width / outer width of both lung "
                     f"masks); CTR_sym = {ctr['ctr_sym']:.2f} (twice the larger half-width from the spine midline). "
                     f"Conventional threshold for cardiomegaly on a PA film: CTR > 0.50. Accuracy: {STATED_ACCURACY['measure_ctr']}")
    if not side.get("seg_ok"):
        lines.append("- side_effusion_prob: segmentation failed (seg_ok = false), no measurement.")
    else:
        lines.append(f"- side_effusion_prob (DenseNet121, CheXpert weights, on each whole-hemithorax crop; 0.50 = calibrated "
                     f"operating point): patient RIGHT hemithorax P(effusion) = {side['right']:.2f}, patient LEFT hemithorax "
                     f"P(effusion) = {side['left']:.2f}; left/right lung-mask height ratio = {side['lung_height_L_over_R']:.2f} "
                     f"(a shorter mask can mean fluid or opacity at that base). Accuracy: {STATED_ACCURACY['side_effusion_prob']}")
    return "\n".join(lines)


class Tools:
    def __init__(self):
        import torch
        import torchxrayvision as xrv
        torch.manual_seed(0)
        torch.set_num_threads(6)
        self.torch, self.xrv = torch, xrv
        self.seg = xrv.baseline_models.chestx_det.PSPNet().eval()
        self.T = self.seg.targets
        self.clf = xrv.models.DenseNet(weights="densenet121-res224-chex").eval()

    @staticmethod
    def largest_cc(m):
        import numpy as np
        import skimage.measure
        lab = skimage.measure.label(m)
        if lab.max() == 0:
            return m
        sizes = np.bincount(lab.ravel())
        sizes[0] = 0
        return lab == sizes.argmax()

    @staticmethod
    def pad_square(im):
        import numpy as np
        h, w = im.shape
        s = max(h, w)
        out = np.zeros((s, s), dtype=im.dtype)
        y0, x0 = (s - h) // 2, (s - w) // 2
        out[y0:y0 + h, x0:x0 + w] = im
        return out

    def effusion_prob(self, arr_u8):
        import numpy as np
        import skimage.transform
        sq = self.pad_square(arr_u8)
        x = self.xrv.datasets.normalize(sq.astype(np.float32), 255)
        x = skimage.transform.resize(x, (224, 224), preserve_range=True, anti_aliasing=True).astype(np.float32)
        with self.torch.no_grad():
            o = self.clf(self.torch.from_numpy(x)[None, None])[0].numpy()
        return round(float(dict(zip(self.clf.pathologies, o))["Effusion"]), 4)

    def run(self, path):
        import numpy as np
        import skimage.io
        import skimage.transform
        im = skimage.io.imread(path)
        if im.ndim == 3:
            im = im[:, :, :3].mean(2)
        im = im.astype(np.uint8)
        sq = self.pad_square(im)
        S = sq.shape[0]
        x = self.xrv.datasets.normalize(sq.astype(np.float32), 255)
        x512 = skimage.transform.resize(x, (512, 512), preserve_range=True, anti_aliasing=True).astype(np.float32)
        with self.torch.no_grad():
            y = self.torch.sigmoid(self.seg(self.torch.from_numpy(x512)[None, None]))[0].numpy()
        m = {t: self.largest_cc(y[i] > 0.5) for i, t in enumerate(self.T)}
        H, LL, RL = m["Heart"], m["Left Lung"], m["Right Lung"]
        ok = bool(H.sum() > 500 and LL.sum() > 1000 and RL.sum() > 1000)
        areas = {"heart": int(H.sum()), "left_lung": int(LL.sum()), "right_lung": int(RL.sum())}
        if not ok:
            return {"measure_ctr": {"seg_ok": False, "areas512": areas},
                    "side_effusion_prob": {"seg_ok": False, "weights": "chex"}}
        hx = np.where(H.any(0))[0]
        lx = np.where((LL | RL).any(0))[0]
        heart_w, thorax_w = int(hx.max() - hx.min() + 1), int(lx.max() - lx.min() + 1)
        sp = m["Spine"] if m["Spine"].sum() > 200 else m["Mediastinum"]
        mid = float(np.where(sp)[1].mean())
        half_r, half_l = mid - np.where(RL.any(0))[0].min(), np.where(LL.any(0))[0].max() - mid
        ctr = {"seg_ok": True, "ctr": round(heart_w / thorax_w, 4), "ctr_sym": round(heart_w / (2 * max(half_r, half_l)), 4),
               "heart_px512": heart_w, "thorax_px512": thorax_w, "areas512": areas}
        sc = S / 512.0
        probs = {}
        for side, mask in (("left", LL), ("right", RL)):   # PSPNet masks are patient-side (P9 centroid check)
            ys, xs = np.where(mask)
            y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
            h, w = y1 - y0, x1 - x0
            X0, X1 = max(0, x0 - 0.10 * w), min(511, x1 + 0.10 * w)
            a, b = max(0, y0 - 0.05 * h), min(511, y1 + 0.12 * h)       # P9 "lung" (whole-hemithorax) crop
            crop = sq[int(a * sc):int(b * sc), int(X0 * sc):int(X1 * sc)]
            probs[side] = self.effusion_prob(crop)
        height = (np.ptp(np.where(LL.any(1))[0]) + 1) / (np.ptp(np.where(RL.any(1))[0]) + 1)
        side = {"seg_ok": True, "right": probs["right"], "left": probs["left"],
                "lung_height_L_over_R": round(float(height), 4), "weights": "chex"}
        return {"measure_ctr": ctr, "side_effusion_prob": side}


def needed_images(run_dir):
    """Frontal images Blue can be shown in eval v4: true and decoy frontal views plus the blank image."""
    import build_eval_v4 as B
    import run_eval_v4 as R4
    rows, _ = B.load_bank()
    proj = R4.projections()
    out = {}
    for r in rows:
        for cond in ("true", "decoy"):
            paths = r["image_paths"] if cond == "true" else r["decoy"]["image_paths"]
            fr = R4.ordered_views(r["study_id"] if cond == "true" else r["decoy"].get("study_id"), paths, proj)[0]
            out[str(ROOT / fr)] = None
    out[str(R4.blank_image(run_dir))] = None
    return list(out)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--run", type=Path, required=True)
    a = p.parse_args(argv)
    run_dir = a.run if a.run.is_absolute() else ROOT / a.run
    wsha = weights_sha()
    if len(wsha) != len(WEIGHT_FILES):
        raise SystemExit(f"missing xrv weights in {WEIGHTS_DIR}")
    cache = load_cache(run_dir)
    tools = Tools()
    cp = cache_path(run_dir)
    cp.parent.mkdir(parents=True, exist_ok=True)
    t0, n = time.time(), 0
    for path in needed_images(run_dir):
        h = file_sha(path)
        if h in cache and cache[h].get("weights_sha256") == wsha:
            continue
        t1 = time.time()
        res = tools.run(path)
        row = {"image_sha256": h, "image": str(Path(path).relative_to(ROOT)) if str(path).startswith(str(ROOT)) else str(path),
               "tools_version": TOOLS_VERSION, "weights_sha256": wsha, "seconds": round(time.time() - t1, 2), **res}
        with cp.open("a") as f:
            f.write(json.dumps(row) + "\n")
        cache[h] = row
        n += 1
        print(row["image"], res["measure_ctr"].get("ctr"), res["side_effusion_prob"].get("right"),
              res["side_effusion_prob"].get("left"), row["seconds"], flush=True)
    print(json.dumps({"computed": n, "cached_total": len(cache), "seconds": round(time.time() - t0, 1)}))


if __name__ == "__main__":
    main()
