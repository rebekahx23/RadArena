"""Laterality fix (Experiment 1): flip-and-swap augmented training items for scripts/lat_modal.py.

Starts from the W3 training items (runs/lora-blue-2026-12-06/train_items.jsonl; train-pool studies only, so no dev,
eval v4, eval v5 or S5 study is touched). Every item of a side family gets a mirrored copy:
  - A/B items of finding_side, effusion_side, r5_finding_side, r5_effusion_side (all image conditions: true,
    matching decoy, non-matching decoy): image flipped horizontally, left<->right swapped in both sentences; the gold
    role (original / edited / neither) is unchanged, because the swapped true sentence describes the flipped image.
  - blind effusion / opacity questions whose answer is left or right: image flipped, gold side swapped.
The mirrored copies carry "flip": true (lat_modal._prep flips the images at load time; no new image files).
To keep W3's step count (263 optimizer steps at micro-batch 4 x accumulation 4, one epoch) the union of originals
and mirrors is shuffled with a fixed seed and cut to W3's 4,210 items.
Caveat: a flipped chest film shows the heart on the right (situs inversus look).
"""
import hashlib
import json
import random
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
W3 = ROOT / "runs/lora-blue-2026-12-06"
OUT = ROOT / "runs/lora-laterality-2026-12-06"
SEED = 20261206
MIRROR_FAMS = {"finding_side", "effusion_side", "r5_finding_side", "r5_effusion_side"}
SIDE = re.compile(r"\b(left|right|Left|Right|LEFT|RIGHT)\b")
FLIP = {"left": "right", "right": "left", "Left": "Right", "Right": "Left", "LEFT": "RIGHT", "RIGHT": "LEFT"}


def side_flip(t):
    return SIDE.sub(lambda m: FLIP[m.group(1)], t)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    items = [json.loads(x) for x in (W3 / "train_items.jsonl").read_text().splitlines() if x.strip()]
    n_target = len(items)
    mirrors = []
    for it in items:
        if it["task"] == "ab" and it["family"] in MIRROR_FAMS:
            o, e = side_flip(it["original"]), side_flip(it["edited"])
            if o == it["original"] and e == it["edited"]:
                continue
            mirrors.append(dict(it, original=o, edited=e, flip=True, item_id=it["item_id"] + "_m"))
        elif it["task"] == "blind" and it["question"] in ("effusion", "opacity") and it["answer"] in ("left", "right"):
            mirrors.append(dict(it, answer=FLIP[it["answer"]], flip=True, item_id=it["item_id"] + "_m"))
    pool = items + mirrors
    random.Random(SEED).shuffle(pool)
    keep = pool[:n_target]
    p = OUT / "train_items_flip.jsonl"
    p.write_text("".join(json.dumps(x) + "\n" for x in keep))
    summ = {"w3_items": len(items), "mirrors": len(mirrors), "pool": len(pool), "kept": len(keep),
            "kept_mirrors": sum(bool(x.get("flip")) for x in keep),
            "kept_by_family": dict(Counter((x["family"], bool(x.get("flip"))) for x in keep).most_common()),
            "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
    summ["kept_by_family"] = {f"{k[0]}{'|flip' if k[1] else ''}": v for k, v in summ["kept_by_family"].items()}
    (OUT / "data_summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
