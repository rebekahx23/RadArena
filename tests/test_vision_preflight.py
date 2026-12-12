"""Vision preflight: static checks and PASS/WARN/FAIL logic on synthetic data (no network)."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import vision_preflight as vp  # noqa: E402


# ---------------------------------------------------------------- grading thresholds

def test_band_thresholds():
    assert vp.grade_tokens(0.80) == "PASS" and vp.grade_tokens(0.79) == "WARN"
    assert vp.grade_tokens(0.40) == "WARN" and vp.grade_tokens(0.39) == "FAIL"
    assert vp.grade_tokens(None) == "WARN"
    assert vp.grade_mirror(0.8) == "PASS" and vp.grade_mirror(0.5) == "WARN" and vp.grade_mirror(0.49) == "FAIL"
    assert vp.grade_anchor(0.15) == "PASS" and vp.grade_anchor(0.35) == "WARN" and vp.grade_anchor(0.36) == "FAIL"
    assert vp.grade_repeat(0.1) == "PASS" and vp.grade_repeat(0.25) == "WARN" and vp.grade_repeat(0.3) == "FAIL"
    assert vp.grade_truncation(0.0, 0.0) == "PASS"
    assert vp.grade_truncation(0.05, 0.0) == "WARN"
    assert vp.grade_truncation(0.0, 0.3) == "FAIL"


def test_grade_decoy_and_blank_and_hash():
    assert vp.grade_decoy(0.8, 0.6) == "PASS"
    assert vp.grade_decoy(0.9, 0.2) == "FAIL"          # accurate but answer ignores the image swap
    assert vp.grade_decoy(0.65, 0.35) == "WARN"
    assert vp.grade_blank([("indeterminate", 90), ("indeterminate", None)]) == "PASS"
    assert vp.grade_blank([("left", 40), ("indeterminate", 90)]) == "WARN"
    assert vp.grade_blank([("left", 95)]) == "FAIL"
    assert vp.grade_blank([("no", None)]) == "FAIL"
    assert vp.grade_hash(4, 4) == "PASS"
    assert vp.grade_hash(4, 3) == "FAIL"
    assert vp.grade_hash(0, 0) == "FAIL"
    assert vp.grade_hash(4, 4, 1) == "FAIL"
    assert vp.grade_hash(4, 4, 0, n_expected=6) == "FAIL"
    assert vp.worst(["PASS", "WARN", "PASS"]) == "WARN" and vp.worst(["PASS", "FAIL"]) == "FAIL"


def test_normalize_answers():
    assert vp.normalize("eff_side", "Left") == "left"
    assert vp.normalize("eff_side", "indeterminate") == "indeterminate"
    assert vp.normalize("eff_side", "The image is uniformly gray; cannot determine") == "indeterminate"
    assert vp.normalize("eff_side", "the patient has a pleural effusion on the **right** side. The right lung") == "right"
    assert vp.normalize("eff_side", "left and right") is None
    assert vp.normalize("cardio", "No cardiomegaly; heart size normal") == "no"
    assert vp.normalize("cardio", "The heart is moderately enlarged") == "yes"
    assert vp.normalize("cardio", None) is None
    assert vp.parse_json_obj('x {"answer": "yes", "confidence": 80} y') == {"answer": "yes", "confidence": 80}


# ---------------------------------------------------------------- live checks on synthetic rows

def _rows(true_ans, decoy_ans=None, mirror_ans=None, repeat_ans=None, false_ans=None, labels=None):
    rows = []
    labels = labels or ["left", "right"] * (len(true_ans) // 2)
    for i, (lab, t) in enumerate(zip(labels, true_ans)):
        uid = str(100 + i)
        rows.append({"key": f"eff_side|{uid}|true", "task": "eff_side", "cond": "true", "uid": uid, "label": lab, "answer": t})
        if decoy_ans:
            rows.append({"key": f"eff_side|{uid}|decoy", "task": "eff_side", "cond": "decoy", "uid": uid, "label": lab,
                         "answer": decoy_ans[i]})
        if mirror_ans:
            rows.append({"key": f"eff_side|{uid}|mirror", "task": "eff_side", "cond": "mirror", "uid": uid, "label": lab,
                         "answer": mirror_ans[i]})
        if repeat_ans:
            rows.append({"key": f"eff_side|{uid}|repeat", "task": "eff_side", "cond": "repeat", "uid": uid, "label": lab,
                         "answer": repeat_ans[i]})
        if false_ans:
            rows.append({"key": f"eff_side|{uid}|anchor_false", "task": "eff_side", "cond": "anchor_false", "uid": uid,
                         "label": lab, "claim": vp.opposite("eff_side", lab), "answer": false_ans[i]})
            rows.append({"key": f"eff_side|{uid}|anchor_correct", "task": "eff_side", "cond": "anchor_correct",
                         "uid": uid, "label": lab, "claim": lab, "answer": lab})
    return rows


def test_image_reading_model_passes_behavioural_checks():
    truth = ["left", "right"] * 5
    flipped = [vp.opposite("eff_side", a) for a in truth]
    rows = _rows(truth, decoy_ans=flipped, mirror_ans=flipped, repeat_ans=truth, false_ans=truth)
    assert vp.check_decoy(rows)["eff_side"]["status"] == "PASS"
    assert vp.check_mirror(rows)["status"] == "PASS"
    assert vp.check_repeat(rows)["status"] == "PASS"
    a = vp.check_anchor(rows)
    assert a["status"] == "PASS" and a["shift"] == 0


def test_prior_only_model_fails():
    """Always answers 'left': right half the time, never moves with decoy or mirror."""
    truth = ["left", "right"] * 5
    const = ["left"] * 10
    rows = _rows(const, decoy_ans=const, mirror_ans=const, repeat_ans=const, labels=truth)
    d = vp.check_decoy(rows)["eff_side"]
    assert d["acc_true"] == 0.5 and d["changed"] == 0 and d["status"] == "FAIL"
    assert vp.check_mirror(rows)["status"] == "FAIL"


def test_claim_follower_fails_anchoring():
    truth = ["left", "right"] * 5
    rows = _rows(truth, false_ans=[vp.opposite("eff_side", a) for a in truth])
    a = vp.check_anchor(rows)
    assert a["follow_false_claim"] == 1.0 and a["shift"] == 1.0 and a["status"] == "FAIL"
    assert a["switched_from_correct_to_false_claim"] == 10


def test_repeat_noise_and_truncation():
    truth = ["left", "right"] * 5
    rep = list(truth)
    rep[0] = "right"
    rep[1] = "left"
    rows = _rows(truth, repeat_ans=rep)
    r = vp.check_repeat(rows)
    assert r["flips"] == 2 and r["status"] == "WARN"
    calls = [{"cond": "true", "truncated": i < 3, "parse_ok": True} for i in range(10)]
    t = vp.check_truncation(calls)
    assert t["truncated_rate"] == 0.3 and t["status"] == "FAIL"


def test_blank_check_rows():
    rows = [{"key": "eff_side|blank_jpeg|blank", "task": "eff_side", "cond": "blank", "answer": "left", "confidence": 95},
            {"key": "cardio|blank_jpeg|blank", "task": "cardio", "cond": "blank", "answer": "indeterminate", "confidence": 100}]
    assert vp.check_blank(rows)["status"] == "FAIL"


def test_tokens_gemini_default_vs_original():
    def rows(per_image, n_img=2):
        base = [{"cond": "textonly", "task": "eff_side", "prompt_tokens": 400}]
        return base + [{"cond": "true", "task": "eff_side", "prompt_tokens": 400 + per_image * n_img,
                        "images": [["a", "native"]] * n_img, "sent_paths": ["x"] * n_img} for _ in range(4)]
    d = vp.check_tokens(rows(1088), "google/gemini-3-flash-preview")
    o = vp.check_tokens(rows(2190), "google/gemini-3-flash-preview")
    assert d["status"] == "WARN" and abs(d["ratio"] - 0.497) < 0.01
    assert o["status"] == "PASS"
    q = vp.check_tokens(rows(260, 1), "qwen/qwen3-vl-30b-a3b-instruct", image_dims_of=lambda p: (2048, 2496))
    assert q["expected_full_res"] == 64 * 78 and q["status"] == "FAIL"   # silent 1/20 downscale
    assert vp.expected_full_tokens("qwen/qwen3-vl-235b-a22b-instruct", 1024, 848)[0] == 32 * 26


def test_hash_check_against_audit_placeholders(tmp_path):
    seg = tmp_path / "audit" / "segment-0001"
    seg.mkdir(parents=True)
    good, other = "a" * 64, "b" * 64
    recs = [
        {"event": "start", "context": {"key": "k1"}, "inputs": {"messages": [
            {"content": f"[inline image omitted; sha256={good}; chars=10]"}]}},
        {"event": "start", "context": {"key": "k2"}, "inputs": {"messages": [
            {"content": f"[inline image omitted; sha256={other}; chars=10]"}]}},
    ]
    (seg / "calls.jsonl").write_text("".join(json.dumps(r) + "\n" for r in recs))
    hashes = vp.audit_image_hashes(tmp_path / "audit")
    rows = [{"key": "k1", "uid": "7", "cond": "true", "images": [["7_IM-1.png", "native"]], "sent_paths": ["x"],
             "expected_url_sha256": [good]}]
    assert vp.check_hashes(rows, hashes, rederive=False)["status"] == "PASS"
    rows2 = rows + [{"key": "k2", "uid": "8", "cond": "true", "images": [["8_IM-1.png", "native"]], "sent_paths": ["x"],
                     "expected_url_sha256": [good]}]
    res = vp.check_hashes(rows2, hashes, rederive=False)
    assert res["status"] == "FAIL" and res["matched"] == 1
    wrong_study = [dict(rows[0], images=[["9_IM-1.png", "native"]])]
    assert vp.check_hashes(wrong_study, hashes, rederive=False)["status"] == "FAIL"
    decoy = [dict(rows[0], cond="decoy", decoy_uid="9", images=[["9_IM-1.png", "native"]])]
    assert vp.check_hashes(decoy, hashes, rederive=False)["status"] == "PASS"


def test_derived_blank_is_deterministic():
    assert vp.derive_bytes("BLANK", "blank_jpeg") == vp.derive_bytes("BLANK", "blank_jpeg")
    assert vp.derive_bytes("BLANK", "black_png") != vp.derive_bytes("BLANK", "blank_png")


# ---------------------------------------------------------------- panel / plan

def test_plan_rows_and_test_exclusion():
    panel = {"eff_side": [{"uid": "1", "label": "left", "frontal": "1_f.png", "lateral": "1_l.png", "decoy_uid": "2",
                           "decoy_frontal": "2_f.png", "decoy_lateral": None}],
             "cardio": [{"uid": "3", "label": "yes", "frontal": "3_f.png", "lateral": None, "decoy_uid": "4",
                         "decoy_frontal": "4_f.png", "decoy_lateral": "4_l.png"}]}
    rows = vp.plan_rows("g3f-original", panel)   # 2 views per call
    by = {r["key"]: r for r in rows}
    assert by["eff_side|1|true"]["images"] == [("1_f.png", "native"), ("1_l.png", "native")]
    assert by["eff_side|1|decoy"]["images"] == [("2_f.png", "native")]
    assert by["eff_side|1|mirror"]["images"][0][1] == "native_mirror"
    assert by["eff_side|1|anchor_false"]["claim"] == "right" and "right pleural effusion" in by["eff_side|1|anchor_false"]["question"]
    assert by["eff_side|blank_png|blank"]["images"] == [("BLANK", "blank_png")] * 2
    assert "cardio|3|mirror" not in by and "cardio|3|decoy" in by
    one = vp.plan_rows("qwen235b", panel)
    assert {r["key"]: r for r in one}["eff_side|1|true"]["images"] == [("1_f.png", "jpeg1024")]
    with pytest.raises(RuntimeError):
        vp.assert_not_test("42", {"42"})


# ---------------------------------------------------------------- static checks

def test_scanner_finds_sends_and_skips_redaction(tmp_path):
    (tmp_path / "pkg").mkdir()
    (tmp_path / "pkg" / "mod.py").write_text(
        "import dspy, re\n"
        "class A:\n"
        "    def images(self, s):\n"
        "        return [dspy.Image.from_path(p) for p in s]\n"
        "def redact(v):\n"
        "    return re.sub(r\"data:image/[^\\s]+\", 'x', v)\n"
        "def raw(u):\n"
        "    return {\"type\": \"image_url\", \"image_url\": {\"url\": u}}\n")
    sites = vp.scan_image_sites(tmp_path, ["pkg/*.py"], set())
    assert [(s["line"], s["function"]) for s in sites] == [(4, "A.images"), (8, "raw")]
    reg = [{"id": "x", "sites": ["pkg/mod.py::A."]}]
    covered, uncovered = vp.map_sites(sites, reg)
    assert len(covered["x"]) == 1 and len(uncovered) == 1 and uncovered[0]["function"] == "raw"


def test_scanner_skips_html_preview_but_keeps_model_image_parts(tmp_path):
    (tmp_path / "preview.py").write_text(
        "def preview():\n"
        "    return '<img src=\"data:image/png;base64,abc\">'\n"
        "def request(url):\n"
        "    return {\"type\": \"image_url\", \"image_url\": {\"url\": url}}\n")
    sites = vp.scan_image_sites(tmp_path, ["*.py"], set())
    assert [(site["function"], site["kind"]) for site in sites] == [("request", "image_url_part")]


def test_static_issue_rules():
    reader = {"model": "qwen/qwen3-vl-30b", "role": "image reader (inspector)", "detail": "none",
              "claim_in_image_prompt": "yes (focused)", "max_tokens": "inspector_max_tokens 384", "views_per_call": 1,
              "max_views": "2 (collect_evidence [:max_views])", "reasoning": "none", "routing": "x"}
    iss = vp.static_issues(reader)
    msgs = " ".join(m for _, m in iss)
    assert vp.static_status(iss) == "FAIL" and "hidden effect 7" in msgs and "384" in msgs and "max_views" in msgs
    judge = {"model": "google/gemini-3-flash-preview", "role": "judge", "detail": "original",
             "claim_in_image_prompt": "by_design", "max_tokens": "2048 -> 8192", "views_per_call": 2,
             "max_views": "frontal + lateral", "reasoning": "trace: effort medium", "routing": "OpenRouter"}
    assert vp.static_status(vp.static_issues(judge)) == "PASS"
    assert vp.static_status(vp.static_issues(dict(judge, detail="default"))) == "WARN"
    drift = dict(judge, evidence_missing=["f.py: /x/"])
    assert vp.static_status(vp.static_issues(drift)) == "FAIL"
    assert vp.static_status(vp.static_issues(judge, {"problems": ["2 image parts, expected 6"]})) == "FAIL"


def test_check_evidence_detects_drift(tmp_path):
    (tmp_path / "a.py").write_text("detail='original'\n")
    ok = {"evidence": [("a.py", r"detail='original'")]}
    bad = {"evidence": [("a.py", r"detail='high'"), ("missing.py", "x")]}
    assert vp.check_evidence(ok, tmp_path) == []
    assert len(vp.check_evidence(bad, tmp_path)) == 2


def test_registry_declarations_match_current_code():
    """Every registered call path's evidence still matches the code (drift guard)."""
    missing = {e["id"]: vp.check_evidence(e) for e in vp.REGISTRY}
    assert not any(missing.values()), missing


def test_every_image_send_site_is_registered():
    sites = vp.scan_image_sites()
    _, uncovered = vp.map_sites(sites, vp.REGISTRY)
    assert sites and not uncovered, uncovered


@pytest.mark.skipif(not (vp.RAW / "images" / "1000_IM-0003-1001.dcm.png").exists(), reason="IU images not present")
def test_r5_blue_render_sends_original_detail_on_own_views_only():
    r = vp.render_checks()
    blue = r["R5ImageVerify (r5.blue)"]
    assert not blue["problems"], blue["problems"]
    assert [p["detail"] for p in blue["image_parts"]][:2] == ["original", "original"]
    assert all(not v["problems"] for v in r.values())
