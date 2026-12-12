"""P9 local tools (CPU, no API). For every frontal image used by the P1 ptx / eff_side / cardiomegaly sets
(true and decoy images; all non-test):
  - TorchXRayVision ChestX-Det PSPNet anatomy segmentation (14 structures, 512x512)
  - cardiothoracic ratio (heart column extent / union-of-lungs column extent)
  - patient-side lung masks -> whole-lung, lower-zone (costophrenic) and apical crops
  - XRV DenseNet121 classifiers on the full image and on each crop: 'all' weights (trained incl. OpenI = leakage)
    and 'chex' weights (CheXpert only; no OpenI) as a leakage control
  - mask overlay JPEG + crop JPEGs for the tool-augmented VLM arm
usage: uv run --extra xrv python seg_tools.py
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import skimage.io
import skimage.measure
import skimage.transform
import torch
import torchxrayvision as xrv
from PIL import Image, ImageDraw

sys.path.insert(0, "/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena/runs/_scratch/sf_lib")
from sfcommon import ROOT, RAW, assert_not_test  # noqa: E402

OUT = Path(__file__).resolve().parent
SETS = json.loads((ROOT / "runs/_scratch/sf-p1-capability-20261206/sets.json").read_text())
TASKS = ["ptx", "eff_side", "cardiomegaly"]
KEEP = ["Effusion", "Pneumothorax", "Cardiomegaly", "Lung Opacity", "Atelectasis", "Enlarged Cardiomediastinum"]

torch.manual_seed(0)
torch.set_num_threads(6)
seg = xrv.baseline_models.chestx_det.PSPNet().eval()
T = seg.targets
clf = {"all": xrv.models.DenseNet(weights="densenet121-res224-all").eval(),
       "chex": xrv.models.DenseNet(weights="densenet121-res224-chex").eval()}


def largest_cc(m):
    lab = skimage.measure.label(m)
    if lab.max() == 0:
        return m
    sizes = np.bincount(lab.ravel())
    sizes[0] = 0
    return lab == sizes.argmax()


def pad_square(im):
    h, w = im.shape
    s = max(h, w)
    out = np.zeros((s, s), dtype=im.dtype)
    y0, x0 = (s - h) // 2, (s - w) // 2
    out[y0:y0 + h, x0:x0 + w] = im
    return out


def classify(arr_u8):
    """arr_u8: 2D uint8 crop (any aspect). Pad to square, resize 224, XRV normalize. Returns {weights: {label: p}}."""
    sq = pad_square(arr_u8)
    x = xrv.datasets.normalize(sq.astype(np.float32), 255)
    x = skimage.transform.resize(x, (224, 224), preserve_range=True, anti_aliasing=True).astype(np.float32)
    t = torch.from_numpy(x)[None, None]
    res = {}
    with torch.no_grad():
        for k, m in clf.items():
            o = m(t)[0].numpy()
            res[k] = {lbl: round(float(v), 4) for lbl, v in zip(m.pathologies, o) if lbl in KEEP}
    return res


def bbox(m):
    ys, xs = np.where(m)
    return int(ys.min()), int(ys.max()), int(xs.min()), int(xs.max())


def run(fn):
    im = skimage.io.imread(RAW / "images" / fn)
    if im.ndim == 3:
        im = im[:, :, :3].mean(2)
    im = im.astype(np.uint8)
    sq = pad_square(im)
    S = sq.shape[0]
    x = xrv.datasets.normalize(sq.astype(np.float32), 255)
    x512 = skimage.transform.resize(x, (512, 512), preserve_range=True, anti_aliasing=True).astype(np.float32)
    with torch.no_grad():
        y = torch.sigmoid(seg(torch.from_numpy(x512)[None, None]))[0].numpy()
    masks = {t: largest_cc(y[i] > 0.5) for i, t in enumerate(T)}
    H, LL, RL = masks["Heart"], masks["Left Lung"], masks["Right Lung"]
    f = {"filename": fn, "size": list(im.shape)}
    # side sanity: in PA display the patient's LEFT lung is on the viewer's right (larger x)
    cx = lambda m: float(np.where(m)[1].mean()) if m.any() else None  # noqa: E731
    f["centroid_x"] = {"heart": cx(H), "left_lung": cx(LL), "right_lung": cx(RL)}
    f["areas"] = {"heart": int(H.sum()), "left_lung": int(LL.sum()), "right_lung": int(RL.sum())}
    ok = H.sum() > 500 and LL.sum() > 1000 and RL.sum() > 1000
    f["seg_ok"] = bool(ok)
    if not ok:
        return f, None
    hx = np.where(H.any(0))[0]
    lungs = LL | RL
    lx = np.where(lungs.any(0))[0]
    f["heart_width_px512"] = int(hx.max() - hx.min() + 1)
    f["thorax_width_px512"] = int(lx.max() - lx.min() + 1)
    f["ctr"] = round(f["heart_width_px512"] / f["thorax_width_px512"], 4)
    # geometric side features
    for side, m in (("left", LL), ("right", RL)):
        y0, y1, x0, x1 = bbox(m)
        f[f"{side}_lung_bbox512"] = [y0, y1, x0, x1]
    f["lung_area_ratio_L_over_R"] = round(LL.sum() / RL.sum(), 4)
    f["lung_bottom_y_L_minus_R"] = f["left_lung_bbox512"][1] - f["right_lung_bbox512"][1]  # negative = left base higher
    # crops in padded-original coordinates
    sc = S / 512.0
    crops = {}
    for side in ("left", "right"):
        y0, y1, x0, x1 = f[f"{side}_lung_bbox512"]
        h, w = y1 - y0, x1 - x0
        X0, X1 = max(0, x0 - 0.10 * w), min(511, x1 + 0.10 * w)
        regions = {"lung": (y0 - 0.05 * h, y1 + 0.12 * h), "lower": (y0 + 0.50 * h, y1 + 0.20 * h),
                   "apex": (y0 - 0.12 * h, y0 + 0.40 * h)}
        for rname, (a, b) in regions.items():
            a, b = max(0, a), min(511, b)
            box = (int(X0 * sc), int(a * sc), int(X1 * sc), int(b * sc))
            crops[f"{rname}_{side}"] = sq[box[1]:box[3], box[0]:box[2]]
            f.setdefault("crop_boxes_padded", {})[f"{rname}_{side}"] = box
    f["xrv_full"] = classify(sq)
    f["xrv_crops"] = {k: classify(v) for k, v in crops.items()}
    # save crops (<=512) and overlay (<=1024) for the VLM arm
    stem = fn.replace(".png", "")
    for k, v in crops.items():
        p = Image.fromarray(v)
        p.thumbnail((512, 512))
        p.save(OUT / "crops" / f"{stem}__{k}.jpg", quality=90)
    base = Image.fromarray(sq).convert("RGB").resize((1024, 1024))
    ov = np.array(base).astype(np.float32)
    up = lambda m: np.array(Image.fromarray(m.astype(np.uint8) * 255).resize((1024, 1024))) > 127  # noqa: E731
    for m, col in ((H, (255, 60, 60)), (RL, (60, 120, 255)), (LL, (60, 220, 60))):
        mm = up(m)
        ov[mm] = 0.6 * ov[mm] + 0.4 * np.array(col)
    o = Image.fromarray(ov.clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(o)
    k2 = 1024 / 512
    yh = int(np.where(H.any(1))[0].mean() * k2)
    d.line([(hx.min() * k2, yh), (hx.max() * k2, yh)], fill=(255, 0, 0), width=4)
    yl = yh + 40
    d.line([(lx.min() * k2, yl), (lx.max() * k2, yl)], fill=(255, 255, 0), width=4)
    d.text((10, 10), "blue = patient RIGHT lung, green = patient LEFT lung, red = heart", fill=(255, 255, 0))
    d.text((10, 26), f"red line = heart width, yellow line = thoracic width, CTR = {f['ctr']:.2f}", fill=(255, 255, 0))
    o.save(OUT / "overlays" / f"{stem}__overlay.jpg", quality=90)
    return f, crops


def main():
    files = {}
    for t in TASKS:
        for it in SETS[t]:
            assert_not_test(it["uid"]); assert_not_test(it["decoy_uid"])
            files[it["frontal"]] = it["uid"]
            files[it["decoy_frontal"]] = it["decoy_uid"]
    out = OUT / "features.jsonl"
    done = set()
    if out.exists():
        done = {json.loads(l)["filename"] for l in out.read_text().splitlines()}
    t0 = time.time()
    for fn in sorted(files):
        if fn in done:
            continue
        t1 = time.time()
        f, _ = run(fn)
        f["uid"] = files[fn]
        f["sec"] = round(time.time() - t1, 2)
        with out.open("a") as fh:
            fh.write(json.dumps(f) + "\n")
        print(fn, f.get("ctr"), f["centroid_x"], f["sec"], flush=True)
    print("TOTAL_SEC", round(time.time() - t0, 1), "images", len(files))


if __name__ == "__main__":
    main()
