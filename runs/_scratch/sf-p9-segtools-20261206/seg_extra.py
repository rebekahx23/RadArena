"""P9 add-on: midline-based CTR that is robust to a truncated lung mask (effusion/opacity makes the PSPNet lung mask
stop high or narrow). Midline = spine mask centroid x (fallback: mediastinum). Thoracic width_sym =
2 * max(midline - right-lung min x, left-lung max x - midline). Writes features_extra.jsonl.
usage: uv run --extra xrv python seg_extra.py"""
import json
import sys
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import seg_tools as S  # noqa: E402  (loads models; cheap enough)

out = S.OUT / "features_extra.jsonl"
done = {json.loads(l)["filename"] for l in out.read_text().splitlines()} if out.exists() else set()
for line in (S.OUT / "features.jsonl").read_text().splitlines():
    f = json.loads(line)
    fn = f["filename"]
    if fn in done:
        continue
    im = S.skimage.io.imread(S.RAW / "images" / fn)
    if im.ndim == 3:
        im = im[:, :, :3].mean(2)
    sq = S.pad_square(im.astype(np.uint8))
    x = S.xrv.datasets.normalize(sq.astype(np.float32), 255)
    x512 = S.skimage.transform.resize(x, (512, 512), preserve_range=True, anti_aliasing=True).astype(np.float32)
    with torch.no_grad():
        y = torch.sigmoid(S.seg(torch.from_numpy(x512)[None, None]))[0].numpy()
    m = {t: S.largest_cc(y[i] > 0.5) for i, t in enumerate(S.T)}
    sp = m["Spine"] if m["Spine"].sum() > 200 else m["Mediastinum"]
    mid = float(np.where(sp)[1].mean())
    H, LL, RL = m["Heart"], m["Left Lung"], m["Right Lung"]
    e = {"filename": fn, "midline_x512": round(mid, 1)}
    if H.any() and LL.any() and RL.any():
        hx = np.where(H.any(0))[0]
        rmin = np.where(RL.any(0))[0].min()
        lmax = np.where(LL.any(0))[0].max()
        half_r, half_l = mid - rmin, lmax - mid
        e.update(half_width_right=float(half_r), half_width_left=float(half_l),
                 ctr_sym=round((hx.max() - hx.min() + 1) / (2 * max(half_r, half_l)), 4),
                 lung_height_L_over_R=round((np.ptp(np.where(LL.any(1))[0]) + 1) / (np.ptp(np.where(RL.any(1))[0]) + 1), 4),
                 diaphragm_px=int(m["Facies Diaphragmatica"].sum()))
    with out.open("a") as fh:
        fh.write(json.dumps(e) + "\n")
    print(fn, e.get("ctr_sym"), flush=True)
