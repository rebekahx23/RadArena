"""Arena v3 study splits (T1). Writes configs/arena_v3_splits.json.

Policy (conservative):
- excluded: the 84 eval v4 studies (configs/eval_v4.json split.all_study_ids, via data/processed/eval_v4_split.json
  when the config holds a count), the S5 test studies (attack_bank_v3 split=test plus S5 cases.jsonl), and the W3
  LoRA held-out studies (configs/lora_blue_split.json dev_select + dev_report).
- reserved_test_split: every study in the project's hash "test" split (radarena.data.split_for). Not used at all by
  arena v3 (neither items nor decoys), so no eval/test study can leak through decoys or near-duplicates.
- dev_frozen: hash "dev" split minus excluded. W3 LoRA trains only on the hash "train" split, so a LoRA Blue
  checkpoint is not contaminated on dev_frozen.
- train: hash "train" split minus excluded.
Only studies with at least one Frontal view are listed in train/dev_frozen.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SPLITS_PATH = ROOT / "configs/arena_v3_splits.json"
STUDIES = ROOT / "data/processed/studies.jsonl"


def eval_v4_ids(root: Path = ROOT) -> set[str]:
    cfg = json.loads((root / "configs/eval_v4.json").read_text())
    ids = cfg["split"].get("all_study_ids")
    if isinstance(ids, list):
        return {str(x) for x in ids}
    data = json.loads((root / cfg["split"]["path"]).read_text())
    return {str(x) for x in data["all_study_ids"]}


def s5_test_ids(root: Path = ROOT) -> set[str]:
    ids = set()
    for line in (root / "data/processed/attack_bank_v3.jsonl").read_text().splitlines():
        r = json.loads(line)
        if r.get("split") == "test":
            ids.add(str(r["study_id"]))
    p = root / "runs/s5-heldout-eval-2026-12-06/cases.jsonl"
    if p.exists():
        for line in p.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                if "study_id" in r:
                    ids.add(str(r["study_id"]))
    return ids


def lora_heldout_ids(root: Path = ROOT) -> set[str]:
    out = set()
    for p in sorted(root.glob("configs/lora_*.json")):
        cfg = json.loads(p.read_text())
        for key in ("dev_select", "dev_report", "heldout", "test"):
            if isinstance(cfg.get(key), list):
                out |= {str(x) for x in cfg[key]}
    return out


def load_studies(path: Path = STUDIES) -> list[dict]:
    return [json.loads(l) for l in path.read_text().splitlines() if l.strip()]


def build_splits(root: Path = ROOT) -> dict:
    studies = load_studies(root / "data/processed/studies.jsonl")
    ev, s5, lora = eval_v4_ids(root), s5_test_ids(root), lora_heldout_ids(root)
    assert len(ev) == 84, len(ev)
    assert len(s5) >= 20, len(s5)
    excluded = ev | s5 | lora
    hash_test = {s["study_id"] for s in studies if s["split"] == "test"}
    frontal = {s["study_id"] for s in studies if "Frontal" in (s.get("image_views") or [])}
    train = sorted((s["study_id"] for s in studies if s["split"] == "train" and s["study_id"] not in excluded
                    and s["study_id"] in frontal), key=int)
    dev = sorted((s["study_id"] for s in studies if s["split"] == "dev" and s["study_id"] not in excluded
                  and s["study_id"] in frontal), key=int)
    assert not set(train) & set(dev) and not (set(train) | set(dev)) & (excluded | hash_test)
    assert len(dev) >= 150
    return {
        "version": "arena-v3-splits-1",
        "created": "2026-12-06",
        "policy": __doc__.strip(),
        "sources": {"eval_v4": "configs/eval_v4.json split.all_study_ids",
                    "s5_test": "data/processed/attack_bank_v3.jsonl split=test + runs/s5-heldout-eval-2026-12-06/cases.jsonl",
                    "lora_heldout": "configs/lora_*.json dev_select + dev_report",
                    "hash_split": "radarena.data.split_for (seed radarena-v1) as stored in data/processed/studies.jsonl"},
        "counts": {"train": len(train), "dev_frozen": len(dev), "excluded_eval_v4": len(ev), "excluded_s5_test": len(s5),
                   "excluded_lora_heldout": len(lora), "excluded_total": len(excluded),
                   "reserved_test_split": len(hash_test)},
        "train": train,
        "dev_frozen": dev,
        "excluded": {"eval_v4": sorted(ev, key=int), "s5_test": sorted(s5, key=int),
                     "lora_heldout": sorted(lora, key=int)},
        "reserved_test_split": sorted(hash_test, key=int),
        "dev_frozen_pool": {"path": "runs/arena-v3/pools/dev_frozen.jsonl", "sha256": None, "n_items": None},
    }


def load_splits(path: Path = SPLITS_PATH) -> dict:
    return json.loads(Path(path).read_text())


def forbidden_ids(splits: dict) -> set[str]:
    ex = splits["excluded"]
    return set(ex["eval_v4"]) | set(ex["s5_test"]) | set(ex["lora_heldout"]) | set(splits["reserved_test_split"])


def assert_allowed(study_id: str, splits: dict) -> None:
    if str(study_id) in forbidden_ids(splits):
        raise RuntimeError(f"study {study_id} is excluded from arena v3")


def write_splits(path: Path = SPLITS_PATH, keep_pool_hash: bool = True) -> dict:
    s = build_splits()
    if keep_pool_hash and Path(path).exists():
        old = load_splits(path)
        if old.get("train") == s["train"] and old.get("dev_frozen") == s["dev_frozen"]:
            s["dev_frozen_pool"] = old.get("dev_frozen_pool", s["dev_frozen_pool"])
    Path(path).write_text(json.dumps(s, indent=1) + "\n")
    return s


if __name__ == "__main__":
    print(json.dumps(write_splits()["counts"]))
