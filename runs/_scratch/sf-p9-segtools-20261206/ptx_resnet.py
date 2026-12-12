"""P9b (lead request): TorchXRayVision resnet50-res512-all as a pneumothorax tool (CPU, free).
Sets (non-test, frontal only):
  pos      = every IU study with a MeSH Pneumothorax/Hydropneumothorax tag (text-negated ones kept, flagged)
  neg_norm = MeSH 'normal' + report says no pneumothorax (P1 negatives + seeded extra, 40 total)
  neg_dev  = no pneumothorax tag, MeSH has a device tag (Tube, Inserted / Catheters, Indwelling / Implanted Medical
             Device / Medical Device), up to 60 seeded; chest-tube subset flagged from report text
Also scores DenseNet 'all' and 'chex' on the same images for comparison, and the P1 ptx set true vs decoy.
NB: resnet50-res512-all was trained on data including OpenI (= IU X-ray): leakage, treat as an upper bound.
usage: uv run --extra xrv python ptx_resnet.py"""
import json
import random
import re
import sys
from pathlib import Path

import numpy as np
import skimage.io
import skimage.transform
import torch
import torchxrayvision as xrv

sys.path.insert(0, "/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena/runs/_scratch/sf_lib")
from sfcommon import ROOT, RAW, TEST_IDS, reports, projections, frontal, assert_not_test  # noqa: E402

OUT = Path(__file__).resolve().parent
torch.manual_seed(0)
torch.set_num_threads(6)
R, P = reports(), projections()
rng = random.Random(9)
txt = lambda r: (r["findings"] + " " + r["impression"]).lower()  # noqa: E731
ok = lambda u: u not in TEST_IDS and frontal(u, P)  # noqa: E731
TUBE = re.compile(r"chest tube|thoracostomy|pleural (drain|catheter)|pigtail|\bdrains?\b")
DEV = re.compile(r"Tube, Inserted|Catheters, Indwelling|Implanted Medical Device|Medical Device")
NEG_PTX = re.compile(r"no (evidence of |visible |definite |residual |right |left )?(\w+ )?pneumothora|without pneumothora")

pos = [u for u, r in R.items() if ok(u) and re.search(r"pneumothorax", r["MeSH"], re.I)]
p1 = json.loads((ROOT / "runs/_scratch/sf-p1-capability-20261206/sets.json").read_text())["ptx"]
p1neg = [x["uid"] for x in p1 if x["label"] == "no"]
pool = [u for u, r in R.items() if ok(u) and r["MeSH"].strip() == "normal" and NEG_PTX.search(txt(r)) and u not in p1neg]
neg_norm = p1neg + rng.sample(pool, 40 - len(p1neg))
dev_pool = [u for u, r in R.items() if ok(u) and DEV.search(r["MeSH"]) and not re.search("pneumothorax", r["MeSH"], re.I)]
neg_dev = sorted(dev_pool) if len(dev_pool) <= 60 else rng.sample(dev_pool, 60)
for u in pos + neg_norm + neg_dev:
    assert_not_test(u)

models = {"resnet50-res512-all": (xrv.models.ResNet(weights="resnet50-res512-all").eval(), 512),
          "densenet-all": (xrv.models.DenseNet(weights="densenet121-res224-all").eval(), 224),
          "densenet-chex": (xrv.models.DenseNet(weights="densenet121-res224-chex").eval(), 224)}


def score(fn):
    im = skimage.io.imread(RAW / "images" / fn)
    if im.ndim == 3:
        im = im[:, :, :3].mean(2)
    x = xrv.datasets.normalize(im.astype(np.float32), 255)[None]
    x = xrv.datasets.XRayCenterCrop()(x)
    res = {}
    with torch.no_grad():
        for k, (m, s) in models.items():
            xi = skimage.transform.resize(x[0], (s, s), preserve_range=True, anti_aliasing=True).astype(np.float32)
            o = m(torch.from_numpy(xi)[None, None])[0].numpy()
            res[k] = round(float(o[list(m.pathologies).index("Pneumothorax")]), 4)
    return res


rows = []
seen = {}
groups = [("pos", pos), ("neg_norm", neg_norm), ("neg_dev", neg_dev)]
p1imgs = {x["frontal"]: x["uid"] for x in p1} | {x["decoy_frontal"]: x["decoy_uid"] for x in p1}
for g, us in groups:
    for u in us:
        fn = frontal(u, P)
        r = R[u]
        if fn not in seen:
            seen[fn] = score(fn)
        rows.append({"group": g, "uid": u, "filename": fn, "mesh": r["MeSH"],
                     "chest_tube_text": bool(TUBE.search(txt(r))), "device_mesh": bool(DEV.search(r["MeSH"])),
                     "text_negated_ptx": bool(NEG_PTX.search(txt(r))) and g == "pos",
                     "size": next((s for s in ("small", "moderate", "large") if s in r["MeSH"].lower()), "unstated"),
                     "probs": seen[fn]})
        print(g, u, seen[fn], flush=True)
for fn, u in p1imgs.items():
    if fn not in seen:
        seen[fn] = score(fn)
(OUT / "ptx_resnet_rows.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
(OUT / "ptx_resnet_p1imgs.json").write_text(json.dumps({fn: seen[fn] for fn in p1imgs}, indent=1))
print("done", len(rows), len(seen))
