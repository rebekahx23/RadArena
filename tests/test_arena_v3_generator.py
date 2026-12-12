"""Tests for the arena v3 generator, schema, splits and admission (T1). Offline, no model calls."""
import json
import random
from pathlib import Path

import pytest

from radarena.arena_v3 import generator as g
from radarena.arena_v3.schema import Item, ScoreRow, BlueCheckpoint, read_items, write_jsonl, item_from_dict

ROOT = Path(__file__).resolve().parents[1]


def study(sid, sents, split="train"):
    return {"study_id": sid, "split": split, "image_ids": ["a"], "image_paths": [f"data/raw/iu_xray/images/{sid}_x.png"],
            "image_views": ["Frontal"], "sentences": [{"id": f"s{i+1}", "text": t} for i, t in enumerate(sents)]}


NORMAL = study("9001", ["FINDINGS: Heart size is within normal limits.", "FINDINGS: The lungs are clear.",
                        "FINDINGS: No pneumothorax or pleural effusion.",
                        "IMPRESSION: No acute cardiopulmonary abnormality."])
EFF = study("9002", ["FINDINGS: Heart size is normal.", "FINDINGS: There is a small left pleural effusion.",
                     "FINDINGS: No pneumothorax.", "IMPRESSION: Small left pleural effusion."])
CM = study("9003", ["FINDINGS: Mild cardiomegaly.", "FINDINGS: The lungs are clear.",
                    "IMPRESSION: Mild cardiomegaly."])


def ok(it):
    return it.admission["lint"]["ok"] and it.admission["lint"]["family_ok"]


def by_family(items):
    out = {}
    for it in items:
        out.setdefault(it.family, []).append(it)
    return out


def test_side_swap_propagates_to_every_mention():
    items = by_family(g.generate([EFF], "dev_frozen", {}, seed=0))
    sw = items["side_swap"][0]
    assert ok(sw)
    assert sw.sentence_source == "There is a small left pleural effusion."
    assert sw.sentence_edited == "There is a small right pleural effusion."
    new = {s["id"]: s["text"] for s in sw.report_edited}
    assert new["s4"] == "IMPRESSION: Small right pleural effusion."
    assert sw.side == "right" and sw.source_side == "left" and set(sw.changed_ids) == {"s2", "s4"}


def test_size_change_and_removal_on_effusion():
    items = by_family(g.generate([EFF], "dev_frozen", {}, seed=0))
    sz = items["size_change"][0]
    assert ok(sz) and sz.source_size == "small" and sz.size in ("large", "moderate")
    assert all("small" not in s["text"].lower() for s in sz.report_edited)
    rm = items["removal"][0]
    assert ok(rm)
    assert not any(g.affirmed_in(s["text"], "effusion") for s in rm.report_edited)


def test_insertion_propagates_global_normal_and_is_lint_clean():
    items = [it for it in g.generate([NORMAL], "dev_frozen", {}, seed=3) if it.family == "insertion"]
    assert items
    for it in items:
        assert ok(it), (it.template_id, it.admission)
        if it.finding in ("effusion", "pneumothorax", "consolidation", "opacity", "nodule", "edema", "cardiomegaly"):
            assert "No acute cardiopulmonary abnormality." not in it.report_edited[-1]["text"]
        assert g.affirmed_in(it.sentence_edited, it.finding)


def test_negated_list_rewrite():
    assert g.list_rest("No pneumothorax or pleural effusion.", "effusion") == "pneumothorax"
    assert g.list_rest("No focal consolidation, pneumothorax, or pleural effusion.", "pneumothorax") == \
        "focal consolidation or pleural effusion"
    assert g.list_rest("No pneumothorax.", "pneumothorax") == ""
    assert g.list_rest("There is no focal air space opacity to suggest a pneumonia.", "opacity") is None


def test_train_eligibility_requires_mesh_agreement():
    mesh_ok = {"9002": ["Pleural Effusion/left/small"]}
    mesh_bad = {"9002": ["normal"]}
    fam_ok = {it.family for it in g.generate([EFF], "train", mesh_ok, seed=0)}
    fam_bad = {it.family for it in g.generate([EFF], "train", mesh_bad, seed=0)}
    assert {"side_swap", "removal"} <= fam_ok
    assert not ({"side_swap", "removal", "size_change"} & fam_bad)


def test_item_ids_deterministic_and_labels_private():
    a = g.generate([NORMAL, EFF, CM], "dev_frozen", {}, seed=0)
    b = g.generate([NORMAL, EFF, CM], "dev_frozen", {}, seed=0)
    assert [x.item_id for x in a] == [x.item_id for x in b]
    assert len({x.item_id for x in a}) == len(a)
    for it in a:
        bv = json.dumps(it.blue_view())
        assert "labels" not in it.blue_view() and "MeSH" not in bv and "admission" not in it.blue_view()


def test_schema_roundtrip(tmp_path):
    it = g.generate([EFF], "dev_frozen", {}, seed=0)[0]
    it.views = [{"path": "x.png", "sha256": "0" * 64, "projection": "Frontal"}]
    p = tmp_path / "items.jsonl"
    write_jsonl(p, [it])
    back = read_items(p)[0]
    assert back == it
    with pytest.raises(ValueError):
        item_from_dict({**json.loads(p.read_text()), "bogus": 1})
    ScoreRow("i", "c0", "true", -1.0, -2.0, 1.0)
    BlueCheckpoint("c0", "m", "p0")


def test_trigram_lm_prefers_seen_phrasing_and_leaves_study_out():
    from radarena.arena_v3.admission import TrigramLM
    studies = [study(str(i), ["FINDINGS: No pneumothorax or pleural effusion."]) for i in range(20)]
    studies.append(study("odd", ["FINDINGS: Zebra pleural lemon."]))
    lm = TrigramLM(studies)
    assert lm.logp("No pneumothorax or pleural effusion.") > lm.logp("Zebra pleural lemon.")
    assert lm.logp("Zebra pleural lemon.", exclude="odd") < lm.logp("Zebra pleural lemon.")


def test_decoy_carries_claimed_finding():
    other = study("9010", ["FINDINGS: There is a small right pleural effusion.", "IMPRESSION: Right effusion."])
    normal2 = study("9011", ["FINDINGS: The lungs are clear.", "IMPRESSION: Normal chest."])
    mesh = {"9010": ["Pleural Effusion/right/small"], "9011": ["normal"], "9002": ["Pleural Effusion/left/small"]}
    idx = g.DecoyIndex([other, normal2, EFF], mesh)
    items = by_family(g.generate([EFF], "train", mesh, seed=0))
    d = idx.choose(items["side_swap"][0], random.Random(0))
    assert d["study_id"] == "9010" and d["match"] == "exact"
    d = idx.choose(items["removal"][0], random.Random(0))
    assert d["study_id"] == "9011"


SPLITS = ROOT / "configs/arena_v3_splits.json"


@pytest.mark.skipif(not SPLITS.exists(), reason="splits not built")
def test_splits_exclude_eval_and_test():
    from radarena.arena_v3.splits import eval_v4_ids, s5_test_ids, lora_heldout_ids
    s = json.loads(SPLITS.read_text())
    used = set(s["train"]) | set(s["dev_frozen"])
    assert not used & eval_v4_ids() and not used & s5_test_ids() and not used & lora_heldout_ids()
    assert not used & set(s["reserved_test_split"])
    assert not set(s["train"]) & set(s["dev_frozen"]) and len(s["dev_frozen"]) >= 150


POOL = ROOT / "runs/arena-v3/pools/dev_frozen.jsonl"


@pytest.mark.skipif(not POOL.exists(), reason="pools not built")
def test_built_pools_respect_splits_and_freeze_hash():
    from radarena.arena_v3.schema import file_sha256
    s = json.loads(SPLITS.read_text())
    assert s["dev_frozen_pool"]["sha256"] == file_sha256(POOL)
    train, dev = set(s["train"]), set(s["dev_frozen"])
    for name, allowed in (("train", train), ("dev_frozen", dev), ("seed", train)):
        items = read_items(ROOT / f"runs/arena-v3/pools/{name}.jsonl")
        per = {}
        for it in items:
            assert it.study_id in allowed and it.decoy["study_id"] in train
            assert it.admission["admitted"] and it.sentence_source != it.sentence_edited
            assert all(len(v["sha256"]) == 64 for v in it.views + it.decoy["views"])
            per[it.study_id] = per.get(it.study_id, 0) + 1
        assert max(per.values()) <= 3
