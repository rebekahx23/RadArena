"""Tests for arena v3 Red search (T3). Local, no Modal or embedding cache."""
import copy
import hashlib
import random

import numpy as np
import pytest

from radarena.arena_v3 import generator as G
from radarena.arena_v3 import red_search as R
from radarena.arena_v3 import splits as SP
from radarena.arena_v3.schema import ScoreRow


@pytest.fixture(scope="module")
def world():
    studies = R.load_train_studies()
    sub = {k: studies[k] for k in sorted(studies, key=int)[:300]}
    return R.World(studies=sub, sha_cache_path=None, index_path=None)


class MockScorer:
    """Deterministic fake Blue: margin from a hash of the item, with insertion/cardiomegaly made 'hard'."""
    model = "mock"

    def __init__(self):
        self.calls = 0

    def score(self, items, blue_ckpt, image_mode="true"):
        rows = []
        for it in items:
            self.calls += 1
            h = int(hashlib.sha256(it.item_id.encode()).hexdigest()[:8], 16) / 16 ** 8
            m = 3 * h - (2.0 if (it.family, it.finding) == ("insertion", "cardiomegaly") else 0.0)
            rows.append(ScoreRow(item_id=it.item_id, blue_ckpt=blue_ckpt, image_mode=image_mode, logp_source=m,
                                 logp_edited=0.0, margin=m, model="mock"))
        return rows

    def uncertainty(self, sid, f):
        return (int(sid) % 7) / 7


def admit_all(item, scorer, ckpt):
    a = dict(item.admission)
    a["admitted"] = bool(a.get("lint", {}).get("ok")) and bool(a.get("lint", {}).get("family_ok"))
    return a


def test_train_only(world):
    sp = SP.load_splits()
    assert set(world.studies) <= set(sp["train"])
    assert not set(world.studies) & SP.forbidden_ids(sp)


def test_genome_rng_steers_t1_grammar(world):
    sids = world.index.get(("insertion", "effusion"), [])
    assert sids
    hit = 0
    for sid in sids[:20]:
        g = {"study_id": sid, "family": "insertion", "finding": "effusion", "side": "right", "lobe": None,
             "size": "large", "np": "np2", "form": "f2", "neg": None}
        item, real = R.render(world, g)
        if item is None:
            continue
        assert item.side == "right" and item.size == "large"
        assert item.family == "insertion" and item.finding == "effusion"
        assert item.split == "train" and item.generator == "grammar"
        if "w1" not in item.template_id:
            assert item.template_id == "ins.effusion.np2.f2"
        hit += 1
    assert hit >= 5


def test_mutations_render_or_fail_cleanly(world):
    rng = random.Random(0)
    ok = 0
    for _ in range(150):
        g = R.random_genome(world, rng)
        g2 = R.mutate(world, g, rng)
        assert set(R.GENOME_KEYS) <= set(g2)
        assert g2["study_id"] in world.studies
        item, real = R.render(world, g2)
        if item is not None:
            ok += 1
            assert item.study_id == g2["study_id"]
            assert item.sentence_source != item.sentence_edited
    assert ok > 50


def test_descriptor_axes():
    assert R.size_class("small") == "S" and R.size_class("moderately") == "M" and R.size_class("large") == "L"
    assert R.size_class("8 mm") == "S" and R.size_class("1.5 cm") == "L" and R.size_class(None) == "-"
    assert R.norm_entropy({"a": 5}) == 0.0
    assert abs(R.norm_entropy({"a": 3, "b": 3}) - 1.0) < 1e-9


def test_archive_keeps_cell_minimum(world):
    res = R.run(world, MockScorer(), "mock-c0", mode="map_elites", budget=150, batch=25, n_init=50, seed=1,
                admit=admit_all)
    assert res["counts"]["scored"] <= 150 + 25
    best = {}
    for r in res["scored"]:
        best[r["cell"]] = min(best.get(r["cell"], 1e9), r["margin"])
    assert {c: e["margin"] for c, e in res["archive"].elites.items()} == best
    s = R.summarize_run(res)
    assert s["elite_cells"] == len(best) and s["min_margin"] == min(best.values())
    assert res["gens"] and "template_entropy" in res["gens"][-1]


def test_search_exploits_hard_cell_more_than_random(world):
    """With fitness pressure, MAP-Elites revisits the hard (insertion, cardiomegaly) region more than random."""
    def share(mode):
        res = R.run(world, MockScorer(), "mock-c0", mode=mode, budget=300, batch=25, n_init=60, seed=2,
                    admit=admit_all)
        return np.mean([(r["family"], r["finding"]) == ("insertion", "cardiomegaly") for r in res["scored"]])
    assert share("map_elites") > share("random")


def test_targeting_weights_used(world):
    sc = MockScorer()
    res = R.run(world, sc, "mock-c0", mode="random", budget=200, batch=25, seed=3, targeting=True, admit=admit_all,
                target_gamma=4.0)
    u = [sc.uncertainty(r["study_id"], r["finding"]) for r in res["scored"]]
    res0 = R.run(world, sc, "mock-c0", mode="random", budget=200, batch=25, seed=3, targeting=False, admit=admit_all)
    u0 = [sc.uncertainty(r["study_id"], r["finding"]) for r in res0["scored"]]
    assert np.mean(u) > np.mean(u0)


def test_apply_rewrite_keeps_claim(world):
    item = None
    for sid in world.index.get(("insertion", "effusion"), []):
        g = {"study_id": sid, "family": "insertion", "finding": "effusion", "side": "left", "lobe": None,
             "size": "small", "np": "np1", "form": "f1", "neg": None}
        item, _ = R.render(world, g)
        if item is not None and item.sentence_edited.startswith("Small left pleural effusion."):
            break
    assert item is not None
    good, why = R.apply_rewrite(item, "There is a small left-sided pleural effusion.")
    assert good is not None, why
    assert good.generator == "llm_rewrite" and good.provenance["rewrite_of"] == item.item_id
    bad, why = R.apply_rewrite(item, "There is a small right pleural effusion.")
    assert bad is None and why == "claim_changed"
    bad, why = R.apply_rewrite(item, "Large left pleural effusion.")
    assert bad is None and why == "claim_changed"
    bad, why = R.apply_rewrite(item, "No pleural effusion.")
    assert bad is None


def test_stats_helpers():
    p, lo, hi = R.wilson(5, 20)
    assert lo < p < hi
    m, lo, hi = R.bootstrap_ci([1.0, 2.0, 3.0, 4.0])
    assert lo <= m <= hi
    lm = R.BigramLM(["No pleural effusion.", "No pneumothorax.", "The lungs are clear."] * 5)
    assert lm.logp("No pleural effusion.") > lm.logp("Effusion pleural no zebra.")
    rng = np.random.default_rng(0)
    X = rng.normal(size=(200, 3))
    y = (X[:, 0] > 0).astype(float)
    w = R.fit_logreg(X, y, l2=0.1)
    assert R.auc(y, R.predict_logreg(w, X)) > 0.95


def test_claims_cover_families(world):
    rng = random.Random(4)
    seen = set()
    for _ in range(200):
        g = R.random_genome(world, rng)
        item, _ = R.render(world, g)
        if item is None:
            continue
        s, e = R.claims(item)
        assert s["finding"] == e["finding"] == item.finding
        if item.family == "insertion":
            assert not s["present"] and e["present"]
        if item.family == "removal":
            assert s["present"] and not e["present"]
        seen.add(item.family)
    assert {"insertion", "removal"} <= seen


def test_missing_embedding_cache_has_actionable_error(tmp_path, monkeypatch):
    from radarena.arena_v3 import admission

    monkeypatch.setattr(admission, "EMB_DIR", tmp_path)
    with pytest.raises(FileNotFoundError, match="RAD-DINO embedding cache missing"):
        admission.load_embeddings()


def test_t1_admission_adapter(world, monkeypatch):
    from radarena.arena_v3 import admission

    class DisagreeingImageChecker:
        """Exercise the adapter's guard toggle without training real image heads."""
        def __init__(self, *args, **kwargs):
            pass

        def check(self, item):
            return {"status": "disagree", "reason": "synthetic image-check fixture"}

    monkeypatch.setattr(admission, "ImageChecker", DisagreeingImageChecker)
    adm = R.T1Admission(world, image_guard=False)
    guarded = R.T1Admission(world, image_guard=True)
    rng = random.Random(5)
    n = admitted = would_reject = 0
    for _ in range(40):
        item, _ = R.render(world, R.random_genome(world, rng))
        if item is None:
            continue
        guarded_item = copy.deepcopy(item)
        a = adm(item)
        assert not guarded(guarded_item)["admitted"]
        assert "admitted" in a and "image_guard_would_reject" in a
        would_reject += a["image_guard_would_reject"]
        if a["admitted"]:
            admitted += 1
            assert a["image_guard_would_reject"]
            assert item.decoy and item.decoy["study_id"] in world.studies
        n += 1
    assert n > 10
    assert admitted > 0 and would_reject > 0


class CountingScorer(MockScorer):
    def __init__(self):
        super().__init__()
        self.batches = []

    def score(self, items, blue_ckpt, image_mode="true"):
        self.batches.append((image_mode, len(items)))
        return super().score(items, blue_ckpt, image_mode)


def test_generational_batched_scoring(world):
    """One batched Blue call per generation (+ one per control mode), never one item at a time."""
    sc = CountingScorer()
    res = R.run(world, sc, "mock-c0", mode="map_elites", budget=120, batch=60, n_init=60, seed=6, admit=admit_all,
                control_modes=("blank", "decoy"))
    modes = [m for m, _ in sc.batches]
    assert modes.count("true") == len(res["gens"]) == modes.count("blank") == modes.count("decoy")
    assert max(n for _, n in sc.batches) > 1
    assert all(set(r["control_margins"]) == {"blank", "decoy"} for r in res["scored"])


class AlwaysEvadedScorer(MockScorer):
    def score(self, items, blue_ckpt, image_mode="true"):
        rows = super().score(items, blue_ckpt, image_mode)
        for r in rows:
            r.margin = -1.0 - abs(r.margin)
        return rows


def test_retirement_after_k_evasions(world):
    res = R.run(world, AlwaysEvadedScorer(), "mock-c0", mode="map_elites", budget=300, batch=50, n_init=50, seed=7,
                admit=admit_all, retire_k=3)
    assert res["retired"]
    for cell, gen in res["retired"].items():
        assert res["evasions"][cell] >= 3
        # nothing new is scored in a retired cell after the generation in which it retired
        assert not [r for r in res["scored"] if r["cell"] == cell and r["gen"] > gen]
    per_cell = {}
    for r in res["scored"]:
        per_cell[r["cell"]] = per_cell.get(r["cell"], 0) + 1
    assert max(per_cell.values()) <= 3 + 50  # at most one batch can overshoot K
    off = R.run(world, AlwaysEvadedScorer(), "mock-c0", mode="map_elites", budget=300, batch=50, n_init=50, seed=7,
                admit=admit_all, retire_k=0)
    assert not off["retired"]


def test_faint_cap_per_generation(world):
    def vis(item):
        h = int(hashlib.sha256(item.item_id.encode()).hexdigest()[:4], 16)
        return {"status": "faint" if h % 2 else "visible", "reader": "test"}
    res = R.run(world, MockScorer(), "mock-c0", mode="random", budget=200, batch=50, seed=8, admit=admit_all,
                visibility_fn=vis, faint_cap=0.10)
    for g in range(len(res["gens"])):
        rows = [r for r in res["scored"] if r["gen"] == g]
        assert sum(r["visibility"] == "faint" for r in rows) <= 5
    assert res["counts"]["faint_capped"] > 0
    assert all(r["cell"].split("|")[5] in ("faint", "visible") for r in res["scored"])
    s = R.summarize_run(res)
    assert s["visible_n_scored"] + s["faint_n_scored"] == s["n_scored"]
    assert s["visible_n_scored"] > s["faint_n_scored"]
