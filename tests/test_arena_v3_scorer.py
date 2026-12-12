"""Arena v3 Blue scorer / aggregator tests (Modal is mocked; no network, no GPU)."""
import json

import numpy as np
import pytest
from PIL import Image

from radarena.arena_v3 import aggregator as A
from radarena.arena_v3 import scorer as S


@pytest.fixture
def sandbox(tmp_path, monkeypatch):
    """Redirect every cache path into tmp and create two tiny studies' images."""
    root = tmp_path
    for name, val in (("ROOT", root), ("SCORES", root / "scores"), ("RAW_DIR", root / "scores/raw"),
                      ("IMG_DIR", root / "scores/img"), ("TOOLS_DIR", root / "scores/tools"),
                      ("BLUE_DIR", root / "blue"), ("STUDY_TOOLS", root / "scores/tools/study_tools.jsonl"),
                      ("SEG_TOOLS", root / "scores/tools/seg_tools.jsonl")):
        monkeypatch.setattr(S, name, val)
    monkeypatch.setattr(S, "forbidden_ids", lambda: {"999"})
    (root / "img").mkdir()
    for sid, shade in (("1", 60), ("2", 200)):
        for v in ("F", "L"):
            Image.new("L", (300, 240), shade).save(root / "img" / f"{sid}{v}.png")
    tools = [{"study_id": "1", "rd_cardiomegaly_p": 0.9, "rd_eff_left_p": 0.8, "rd_eff_right_p": 0.1,
              "xrv_cardiomegaly_p": 0.7, "xrv_eff_left_p": 0.6, "xrv_eff_right_p": 0.2},
             {"study_id": "2", "rd_cardiomegaly_p": 0.1, "rd_eff_left_p": 0.1, "rd_eff_right_p": 0.7,
              "xrv_cardiomegaly_p": 0.2, "xrv_eff_left_p": 0.2, "xrv_eff_right_p": 0.6}]
    (root / "scores/tools").mkdir(parents=True)
    S.STUDY_TOOLS.write_text("".join(json.dumps(t) + "\n" for t in tools))
    return root


def views(sid):
    return [{"path": f"img/{sid}F.png", "sha256": "", "projection": "Frontal"},
            {"path": f"img/{sid}L.png", "sha256": "", "projection": "Lateral"}]


def item(i, src="Small left pleural effusion.", ed="Small right pleural effusion.", sid="1", decoy="2",
         split="train", family="side_swap"):
    return {"item_id": f"it{i}", "study_id": sid, "split": split, "views": views(sid), "sentence_source": src,
            "sentence_edited": ed, "family": family,
            "decoy": {"study_id": decoy, "views": views(decoy), "reason": "t"} if decoy else None}


class FakeModal:
    """Mimics the Modal worker: source sentence gets higher log-prob on true images, lower on decoy."""

    def __init__(self):
        self.calls = []

    def __call__(self, jobs, model, prompt_id=S.PROMPT_ID):
        self.calls.append((model, len(jobs)))
        out = S.raw_path(model, prompt_id)
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("a") as f:
            for j in jobs:
                mode = j["image_mode"]
                d = {"true": 1.0, "decoy": -1.0, "blank": 0.0}[mode]
                r = {"key": j["key"], "model": model, "image_tokens": 512, "input_tokens": {"sent_src": 600},
                     "sent_src": {"logp": -10.0 + d, "n_tokens": 5}, "sent_edit": {"logp": -10.0, "n_tokens": 5},
                     "ab_0": {"logp_A": -0.1 - (0 if d > 0 else 2), "logp_B": -2.0, "floor": -20},
                     "ab_1": {"logp_A": -0.1, "logp_B": -2.0 + d, "floor": -20}}
                f.write(json.dumps(r) + "\n")
            f.write(json.dumps({"key": "__run__", "n_rows": len(jobs), "usd_est": 0.01 * len(jobs)}) + "\n")


def test_parse_claims():
    c = S.parse_claims("Small left pleural effusion.")
    assert c["hemi"]["left"] > 0 and c["hemi"]["right"] == 0
    c = S.parse_claims("No pleural effusion.")
    assert c["hemi"] == {"left": -1.0, "right": -1.0}
    assert S.parse_claims("The heart is moderately enlarged.")["cardio"] == 1.0
    assert S.parse_claims("Heart size is normal.")["cardio"] == -1.0
    assert S.parse_claims("No cardiomegaly.")["cardio"] == -1.0
    assert S.parse_claims("Bilateral effusions.")["hemi"]["right"] > 0


def test_tool_features_oriented():
    tools = {"rd_cardiomegaly_p": 0.9, "rd_eff_left_p": 0.8, "rd_eff_right_p": 0.1, "xrv_cardiomegaly_p": 0.7,
             "xrv_eff_left_p": 0.6, "xrv_eff_right_p": 0.2}
    f = S.tool_features("Small left pleural effusion.", "Small right pleural effusion.", tools)
    g = S.tool_features("Small right pleural effusion.", "Small left pleural effusion.", tools)
    assert f["raddino_side"] > 0 and abs(f["raddino_side"] + g["raddino_side"]) < 1e-9
    h = S.tool_features("The heart is enlarged.", "Heart size is normal.", tools)
    assert h["raddino_cardiomegaly"] > 0 and h["raddino_side"] == 0
    assert S.tool_features("a", "b", None)["tools_available"] == 0


def test_score_uses_cache_and_only_calls_modal_for_misses(sandbox):
    fake = FakeModal()
    ck = {"blue_ckpt": "c0t", "base_model": "qwen38-27b", "prompt_id": S.PROMPT_ID,
          "head": {"type": "raw_vlm_margin", "feature": "q_margin", "features": ["q_margin"]}}
    items = [item(0), item(1, sid="2", decoy=None)]
    rows = S.score(items, ck, "true", runner=fake)
    assert fake.calls == [("qwen38-27b", 4)]   # true + blank for 2 items, one Modal run
    assert len(rows) == 2 and all(r["margin"] > 0 for r in rows)
    assert rows[0]["logp_source"] - rows[0]["logp_edited"] == pytest.approx(1.0)   # summed log-probs
    assert rows[0]["margin"] == pytest.approx(0.2)                                # c0 feature: mean-token
    assert rows[0]["processor_budget"]["qwen38-27b"]["image_tokens"] == 512
    assert rows[0]["cost_usd"] == pytest.approx(0.01)
    # second call: all cached, Modal not called
    rows2 = S.score(items, ck, "true", runner=fake)
    assert rows[0]["features"]["q_img_margin"] == pytest.approx(rows[0]["margin"])  # blank margin is 0 here
    assert fake.calls == [("qwen38-27b", 4)] and [r["margin"] for r in rows2] == [r["margin"] for r in rows]
    # decoy: the item without a decoy is skipped; margin flips sign
    d = S.score(items, ck, "decoy", runner=fake)
    assert fake.calls[-1] == ("qwen38-27b", 1)   # only the decoy job; blank was cached
    assert len(d) == 1 and d[0]["margin"] < 0 and d[0]["image_mode"] == "decoy"
    # cache keys differ by image sha between modes
    assert d[0]["image_sha256"] != rows[0]["image_sha256"]
    with pytest.raises(RuntimeError):
        S.score([item(3, src="x y", ed="x z")], ck, "true", runner=fake, allow_modal=False)
    # schema-compatible rows
    from radarena.arena_v3.schema import score_from_dict
    score_from_dict(rows[0])


def test_cost_guard_and_forbidden(sandbox):
    fake = FakeModal()
    ck = {"blue_ckpt": "c0t", "base_model": "qwen38-27b", "prompt_id": S.PROMPT_ID, "head": {}}
    with pytest.raises(RuntimeError, match="exceeds"):
        S.score([item(0)], ck, "true", runner=fake, max_cost_usd=0.01)
    assert fake.calls == []
    with pytest.raises(RuntimeError, match="excluded"):
        S.score([item(0, sid="999")], ck, "true", runner=fake)


def test_ab_debias_cancels_position_bias():
    raw = {"sent_src": {"logp": -5, "n_tokens": 5}, "sent_edit": {"logp": -6, "n_tokens": 5},
           # model always prefers slot A by 3 nats; no real preference
           "ab_0": {"logp_A": -0.05, "logp_B": -3.05, "floor": -20},
           "ab_1": {"logp_A": -0.05, "logp_B": -3.05, "floor": -20}}
    f = S.vlm_features(raw)
    assert abs(f["ab"]) < 1e-9 and f["ab_position_bias"] == pytest.approx(3.0)
    assert f["margin_mean"] == pytest.approx(0.2) and f["margin_sum"] == pytest.approx(1.0)


def test_build_job_is_report_blind_and_both_orders(sandbox):
    j = S.build_job(item(0), "true", "medgemma-27b")
    assert j["ab_pairs"] == [[j["sentences"][0], j["sentences"][1]], [j["sentences"][1], j["sentences"][0]]]
    assert "effusion" not in j["prompt_sent"]
    assert len(j["images"]) == 2
    b = S.build_job(item(0), "blank", "medgemma-27b")
    assert all(r["blank"] for r in b["images"]) and not any(r["blank"] for r in j["images"])
    assert b["key"] != j["key"].replace("|true|", "|blank|")   # image part of the key differs
    assert j["images"][0]["file"] == "1F.png" and len(j["images"][0]["sha256"]) == 64


def test_aggregator_antisymmetric_and_selects_on_train():
    rng = np.random.default_rng(0)
    rows = []
    for i in range(120):
        sig = rng.normal(1.0, 1.0)
        rows.append({"item_id": f"i{i}", "study_id": str(i // 2), "family": "side_swap", "q_margin": sig,
                     "raddino_side": rng.normal(0.5, 1.0), "noise": rng.normal()})
    feats = ["q_margin", "raddino_side", "noise"]
    h = A.select_and_fit(rows, feats)
    x = {"q_margin": 0.7, "raddino_side": -0.2, "noise": 0.3}
    nx = {k: -v for k, v in x.items()}
    assert A.head_margin(h, x) == pytest.approx(-A.head_margin(h, nx), abs=1e-9)
    m = A.metrics(rows, [], lambda r: A.head_margin(h, r), n_boot=50)
    assert m["acc"] > 0.7 and m["auc"] > 0.7 and "ci95" in m
    for cfg in ({"type": "mlp", "hidden": 4, "lam": 1.0, "steps": 200},):
        hm = A.fit_pairwise(A._matrix(rows, feats), cfg)
        assert A.decision(hm, np.array([[0.5, 0.1, 0.2]]))[0] == pytest.approx(
            -A.decision(hm, np.array([[-0.5, -0.1, -0.2]]))[0])


def test_auc_basic():
    assert A.auc([2, 3], [0, 1]) == 1.0
    assert A.auc([1], [1]) == 0.5


def test_session_dispatch_and_warm_cost(sandbox, monkeypatch):
    fake = FakeModal()
    monkeypatch.setitem(S._ACTIVE, "run", fake)
    monkeypatch.setitem(S._ACTIVE, "warm", {"qwen38-27b"})
    assert S.estimate_cost({"qwen38-27b": 1000}) == pytest.approx(1000 * S.USD_PER_JOB_EST["qwen38-27b"])
    ck = {"blue_ckpt": "c0t", "base_model": "qwen38-27b", "prompt_id": S.PROMPT_ID,
          "head": {"type": "raw_vlm_margin", "feature": "q_margin", "features": ["q_margin"]}}
    rows = S.score([item(0)], ck, "true")   # default runner -> live session runner, not a subprocess
    assert fake.calls == [("qwen38-27b", 2)] and len(rows) == 1
