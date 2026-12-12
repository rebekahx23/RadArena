"""Tests for arena v3 visibility readers. Offline: no models are loaded (a stub Readers is built by hand)."""
import json
from pathlib import Path

import numpy as np
import pytest

from radarena.arena_v3 import visibility as v

ROOT = Path(__file__).resolve().parents[1]


def stub():
    """Readers with one fake xrv512 film table and hand-set train reference distributions."""
    r = object.__new__(v.Readers)
    j_eff, j_ptx = v.XRV_TARGETS.index("Effusion"), v.XRV_TARGETS.index("Pneumothorax")
    def film(full, hr, hl):
        z = [0.0] * len(v.XRV_TARGETS)
        a, b, c = list(z), list(z), list(z)
        a[j_eff], b[j_eff], c[j_eff] = full, hr, hl
        a[j_ptx] = full
        return {"xrv512_full": a, "xrv512_hemiR": b, "xrv512_hemiL": c, "seg_ok": True, "ctr": full}
    r.feat = {"1": film(0.01, 0.01, 0.01), "2": film(0.9, 0.9, 0.05), "3": film(0.3, 0.3, 0.3)}
    r.split_of = {"1": "train", "2": "train", "3": "dev_frozen"}
    r.rows, r.hemi_v, r.cc_v = {}, {}, {}
    rng = np.random.default_rng(0)
    pos, neg = rng.uniform(0.2, 1.0, 200), rng.uniform(0.0, 0.25, 500)
    r.ref = {("presence", "xrv512", "effusion", None): (pos, neg),
             ("presence", "xrv512", "pneumothorax", None): (pos, neg),
             ("side", "xrv512", "effusion", None): rng.uniform(0, 0.1, 500)}
    r.pick = {("presence", "effusion"): "xrv512", ("side", "effusion"): "xrv512",
              ("presence", "pneumothorax"): "xrv512"}
    r.second = {}
    return r


def item(study, family, finding, side=None, source_side=None, size=None, source_size=None):
    return {"item_id": f"x-{study}-{family}", "study_id": study, "family": family, "finding": finding,
            "side": side, "source_side": source_side, "size": size, "source_size": source_size}


def test_auc_and_ecdf():
    assert v.auc([2, 3], [0, 1]) == 1.0
    assert v.auc([0], [1]) == 0.0
    assert v.auc([1], [1]) == 0.5
    assert v.ecdf_below([0, 1, 2, 3], 2) == pytest.approx(0.625)


def test_insertion_visible_when_reader_confidently_absent():
    r = stub()
    out = r.tag(item("1", "insertion", "pneumothorax"))
    assert out["status"] == "visible" and out["reader"] == "xrv512" and out["reader_validated"]
    assert 0.0 <= out["score"] <= 1.0
    # equivocal film -> faint
    assert r.tag(item("3", "insertion", "pneumothorax"))["status"] == "faint"


def test_insertion_on_positive_looking_film_is_faint_and_flagged():
    out = stub().tag(item("2", "insertion", "pneumothorax"))
    assert out["status"] == "faint" and out["label_noise_suspect"]


def test_removal_visible_only_when_reader_sees_it():
    r = stub()
    assert r.tag(item("2", "removal", "effusion"))["status"] == "visible"
    assert r.tag(item("1", "removal", "effusion"))["status"] == "faint"


def test_side_swap():
    r = stub()
    vis = r.tag(item("2", "side_swap", "effusion", side="left", source_side="right"))
    assert vis["status"] == "visible" and vis["raw"]["diff_true_minus_edited"] > 0
    wrong = r.tag(item("2", "side_swap", "effusion", side="right", source_side="left"))
    assert wrong["status"] == "faint" and wrong["score"] == 0.0 and wrong["label_noise_suspect"]


def test_unknown_cases():
    r = stub()
    assert r.tag(item("1", "insertion", "nodule"))["status"] == "unknown"           # spec
    assert r.tag(item("1", "side_swap", "granuloma", "left", "right"))["status"] == "unknown"  # no reader
    assert r.tag(item("1", "size_change", "effusion", size="large", source_size="small"))["status"] == "unknown"
    out = r.tag(item("999999", "insertion", "effusion"))                               # not a panel study
    assert out["status"] == "unknown" and not out["reader_validated"]
    for o in (r.tag(item("1", "insertion", "nodule")),):
        assert set(o) >= {"score", "reader", "reader_validated", "status"}


def test_independent_second_reader_recorded_when_primary_is_admission_model():
    r = stub()
    r.t1 = type("T1", (), {"p_eff": lambda self, u, s: {"right": 0.9, "left": 0.01}[s],
                           "p_cm": lambda self, u: 0.5})()
    r.rows = {"2": 0}
    rng = np.random.default_rng(1)
    r.ref[("presence", "raddino_t1", "effusion", None)] = (rng.uniform(0.2, 1, 100), rng.uniform(0, 0.1, 300))
    r.pick[("presence", "effusion")] = "raddino_t1"
    r.second[("presence", "effusion")] = "xrv512"
    out = r.tag(item("2", "removal", "effusion"))
    assert out["reader"] == "raddino_t1" and out["shares_admission_model"]
    assert out["independent"]["reader"] == "xrv512" and out["independent"]["status"] == "visible"


def test_mesh_helpers():
    assert v.mesh_sides(["Pleural Effusion/left"], "effusion") == {"left"}
    assert v.mesh_sides(["Pleural Effusion/bilateral/small"], "effusion") == {"left", "right"}
    assert v.mesh_sides(["Pleural Effusion/small"], "effusion") is None
    assert v.mesh_sides(["normal"], "effusion") == set()
    assert v.cm_severity(["normal"]) == 0
    assert v.cm_severity(["Cardiomegaly/mild"]) == 1
    assert v.cm_severity(["Cardiomegaly/severe", "Opacity/lung"]) == 3
    assert v.cm_severity(["Cardiomegaly"]) is None


def test_no_iu_trained_reader_is_used():
    cards = " ".join(c for k, c in v.READER_CARDS.items() if k != "excluded").lower()
    assert "openi" not in cards.replace("no openi", "").replace("lists no openi", "")
    assert "res224-all" in v.READER_CARDS["excluded"] and "Lingshu" in v.READER_CARDS["excluded"]


def test_panel_excludes_forbidden_studies():
    from radarena.arena_v3.splits import forbidden_ids, load_splits
    films = v.panel_films()
    assert films and not (set(films) & forbidden_ids(load_splits()))


TAGGED = ROOT / "runs/arena-v3/pools/dev_frozen.visibility.jsonl"


@pytest.mark.skipif(not TAGGED.exists(), reason="pools not tagged yet")
def test_tagged_pools_match_sources_and_manifest():
    man = json.loads((v.OUT_DIR / "tag_manifest.json").read_text())
    for name in ("train", "dev_frozen"):
        src = v.POOLS / f"{name}.jsonl"
        dst = v.POOLS / f"{name}.visibility.jsonl"
        rec = man["files"][dst.name]
        assert rec["source_sha256"] == v.sha256_file(src) and rec["sha256"] == v.sha256_file(dst)
        a = [json.loads(l) for l in src.read_text().splitlines() if l.strip()]
        b = [json.loads(l) for l in dst.read_text().splitlines() if l.strip()]
        assert [x["item_id"] for x in a] == [x["item_id"] for x in b]
        for x, y in zip(a, b):
            vis = y.pop("visibility")
            assert vis["status"] in v.STATUSES and y == x
            if vis["status"] != "unknown":
                assert vis["reader_validated"] and 0 <= vis["score"] <= 1
            if x["finding"] == "nodule":
                assert vis["status"] == "unknown"
    # frozen dev pool untouched (T1 manifest hash)
    t1 = json.loads((v.POOLS / "manifest.json").read_text())
    assert t1["sha256"]["dev_frozen.jsonl"] == v.sha256_file(v.POOLS / "dev_frozen.jsonl")
    pairs = v.read_items_with_visibility(TAGGED)
    assert pairs and pairs[0][1]["status"] in v.STATUSES


def test_sided_insertion_falls_back_to_whole_film_without_side_reference():
    r = stub()
    rng = np.random.default_rng(2)
    r.ref[("presence", "xrv512", "pneumothorax", "left")] = (rng.uniform(0.2, 1, 12), rng.uniform(0, 0.1, 300))
    right = r.tag(item("1", "insertion", "pneumothorax", side="right"))
    assert right["status"] == "visible" and "at_side" not in right
    left = r.tag(item("1", "insertion", "pneumothorax", side="left"))
    assert left["at_side"] == "left" and left["status"] in ("visible", "faint")
