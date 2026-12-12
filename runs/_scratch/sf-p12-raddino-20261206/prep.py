"""P12 prep: list IU frontal images (excluding S5 test + eval v4 studies entirely), downsample to longest side
1036 px JPEG q95 with content bbox, for upload to Modal. Writes images.json (uid, filename, bbox) and a pack dir.
usage: uv run --extra xrv python prep.py PACKDIR"""
import json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, "/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena/runs/_scratch/sf_lib")
from sfcommon import ROOT, RAW, TEST_IDS, reports, projections, frontal  # noqa: E402

OUT = Path(__file__).resolve().parent
PACK = Path(sys.argv[1])
PACK.mkdir(parents=True, exist_ok=True)
EVAL = set(json.loads((ROOT / "configs/eval_v4.json").read_text())["split"]["all_study_ids"])
EXCL = TEST_IDS | EVAL


def one(args):
    uid, fn = args
    im = Image.open(RAW / "images" / fn).convert("L")
    a = np.asarray(im)
    rows = np.where(a.max(1) > 12)[0]; cols = np.where(a.max(0) > 12)[0]
    bbox = [int(cols[0]), int(rows[0]), int(cols[-1]) + 1, int(rows[-1]) + 1] if len(rows) and len(cols) else [0, 0, im.width, im.height]
    s = 1036 / max(im.size)
    small = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    small.save(PACK / (uid + ".jpg"), quality=95)
    return {"uid": uid, "filename": fn, "orig_size": list(im.size), "size": list(small.size),
            "bbox": [round(v * s) for v in bbox]}


if __name__ == "__main__":
    R, P = reports(), projections()
    items = [(u, frontal(u, P)) for u in R if u not in EXCL and frontal(u, P)]
    with ProcessPoolExecutor(8) as ex:
        rows = list(ex.map(one, items, chunksize=16))
    json.dump(rows, open(OUT / "images.json", "w"))
    print(len(rows), "images; excluded studies:", len(EXCL), "eval", len(EVAL), "test", len(TEST_IDS))
