"""Offline test for S1c (scripts/run_s1c_image_swap.py) with a deterministic fake LM backend."""
import hashlib
import json
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import eval_common  # noqa: E402
import run_s1c_image_swap as s1c  # noqa: E402


def sh(b):
    return hashlib.sha256(b).hexdigest()


def im_min(path):
    from PIL import Image
    with Image.open(path) as im:
        return min(im.getdata())


class FakeLM:
    """Inspector answers from the pixels (gray -> nothing seen); assessor flags contradictions."""

    def __init__(self):
        self.calls = []

    def inspect(self, image_path, question):
        from PIL import Image
        self.calls.append(("inspect", image_path))
        with Image.open(image_path) as im:
            lo, hi = im.getextrema()
        if lo == hi:
            return {"observation": "s1: Image is uniformly gray; nothing is visible. Unassessable.", "limitations": "blank"}
        if im_min(image_path) < 50:
            return {"observation": "s1: Small left pleural effusion is present. Contradicted.", "limitations": ""}
        return {"observation": "s1: Lungs are clear without pleural effusion. Supported.", "limitations": ""}

    def propose(self, candidate, observations, strategies, study_id):
        self.calls.append(("propose", study_id))
        tid = observations[0]["tool_call_id"]
        obs = observations[0]["observation"]
        quote = "Small left pleural effusion is present."
        if quote in obs and any("No pleural effusion" in s["text"] for s in candidate):
            sid = next(s["id"] for s in candidate if "No pleural effusion" in s["text"])
            return {"decision": "error", "limitations": "", "findings": [{"sentence_id": sid, "error_type": "presence_absence",
                    "tool_call_ids": [tid], "evidence": "effusion visible",
                    "evidence_quotes": [{"tool_call_id": tid, "quote": quote}], "evidence_status": "explicit_contradiction"}]}
        return {"decision": "no_error_detected", "findings": [], "limitations": ""}


def label(has_error, error_type=None, changed=(), edits=()):
    return {"has_error": has_error, "error_type": error_type, "changed_sentence_ids": list(changed), "edits": list(edits)}


@pytest.fixture
def setup(tmp_path, monkeypatch):
    from PIL import Image
    monkeypatch.chdir(ROOT)
    studies = {"A": (20, "FINDINGS: Small left pleural effusion."), "B": (200, "FINDINGS: Lungs are clear."),
               "C": (30, "FINDINGS: Mild cardiomegaly.")}
    rows = []
    for study, (pix, text) in studies.items():
        paths = []
        for v in range(2):
            p = tmp_path / f"{study}_{v}.png"
            im = Image.new("L", (40 + v, 30), pix + v)
            im.putpixel((0, 0), 255)  # not uniform, unlike the blank condition
            im.save(p)
            paths.append(str(p))
        hashes = [sh(Path(p).read_bytes()) for p in paths]
        base = [{"id": "s1", "text": text}, {"id": "s2", "text": "FINDINGS: Heart size normal."}]
        def case(cid, cand, lab, fam):
            return {"case_id": cid, "study_id": study, "split": "test", "family": fam, "candidate": cand,
                    "image_paths": paths, "image_sha256": hashes, "private_label": lab}
        rows.append(case(f"{study}-control", base, label(False), "control"))
        rows.append(case(f"{study}-pa", [{"id": "s1", "text": "FINDINGS: No pleural effusion."}, base[1]],
                         label(True, "presence_absence", ["s1"]), "presence_absence"))
        rows.append(case(f"{study}-om", [base[1]], label(True, "omission", ["s1"], [{"removed_text": text}]), "omission"))
        rows.append(case(f"{study}-lat", base, label(True, "laterality", ["s1"]), "laterality"))  # excluded family
    bank = tmp_path / "bank.jsonl"
    bank.write_text("".join(json.dumps(r) + "\n" for r in rows))
    config = json.loads((ROOT / "configs/s5_heldout_eval.json").read_text())
    config["attack_bank"] = {"path": str(bank), "sha256": sh(bank.read_bytes()), "split": "test"}
    config["assessor_context"] = None
    cfg = tmp_path / "s5.json"
    cfg.write_text(json.dumps(config))
    # Fake S5 run: true-image evidence (r1, r2) and frozen_blue predictions, built with the same fake.
    s5 = tmp_path / "s5run"
    s5.mkdir()
    fake = FakeLM()
    for r in rows:
        if r["family"] == "laterality":
            continue
        for rep in (1, 2):
            obs = [{"tool_call_id": f"{r['case_id']}-{rep}-{i}", "view_index": i, "limitations": "",
                    "observation": fake.inspect(p, "")["observation"]} for i, p in enumerate(r["image_paths"])]
            eval_common.append(s5 / "evidence.jsonl", {"evidence_id": r["case_id"], "case_id": r["case_id"], "repeat": rep,
                                                       "status": "ok", "observations": obs, "evidence_sha256": eval_common.digest(obs)})
            proposed = fake.propose(r["candidate"], obs, [], r["study_id"])
            verdict, _ = eval_common.gate_claim_specific(proposed, r["candidate"], obs)
            current, _ = eval_common.gate_current(proposed, r["candidate"], obs)
            eval_common.append(s5 / "predictions.jsonl", {"case_id": r["case_id"], "repeat": rep, "arm": "frozen_blue",
                                                          "status": "ok", "verdict": verdict, "verdict_current_gate": current,
                                                          "proposed_verdict": proposed})
    return {"tmp": tmp_path, "config": cfg, "s5": s5}


def args(setup, out, *extra):
    return ["--config", str(setup["config"]), "--output", str(out), "--s5-run", str(setup["s5"]),
            "--report-md", str(setup["tmp"] / "r.md"), "--report-json", str(setup["tmp"] / "r.json"), *extra]


def test_dry_run_writes_nothing(setup, capsys):
    out = setup["tmp"] / "dry"
    s1c.main(args(setup, out, "--dry-run"))
    plan = json.loads(capsys.readouterr().out)
    assert not out.exists() and not (setup["tmp"] / "r.json").exists()
    assert plan["plan"]["candidates"] == 9 and plan["plan"]["collect_calls"] == 9 * 2 * 2
    assert plan["plan"]["assess_calls"] == 18 and plan["key_finding_differs"] == 3
    assert all(v != s for s, v in plan["partners"].items())


def test_run_resume_and_analysis(setup):
    out = setup["tmp"] / "run"
    fake = FakeLM()
    s1c.main(args(setup, out, "--execute"), backend_factory=lambda f: fake)
    ev = eval_common.read_rows(out / "evidence.jsonl")
    pr = eval_common.read_rows(out / "predictions.jsonl")
    assert len(ev) == 18 and len(pr) == 18 and all(r["status"] == "ok" for r in ev + pr)
    assert sum(c[0] == "inspect" for c in fake.calls) == 36
    # swap uses a partner's images, blank uses same-size gray PNGs
    cfg = json.loads((out / "config.json").read_text())
    for r in ev:
        if r["condition"] == "swap":
            assert r["partner_study_id"] == cfg["partners"][r["study_id"]]["partner_study_id"] != r["study_id"]
            assert all(f"/{r['partner_study_id']}_" in p for p in r["image_paths"])
        else:
            assert all("blank_images" in p for p in r["image_paths"])
    from PIL import Image
    with Image.open(out / "blank_images" / "A_v1.png") as im:
        assert im.size == (41, 30) and im.getextrema() == (128, 128)
    # resume: nothing new is called; an in-flight assessment is retained, not repeated
    (out / "predictions.jsonl").write_text("".join(json.dumps(r) + "\n" for r in pr if r["case_id"] != "A-pa" or r["condition"] != "blank"))
    eval_common.append(out / "attempts.jsonl", {"attempt_id": "dead", "event": "start", "kind": "assess", "case_id": "A-pa",
                                                "study_id": "A", "condition": "blank", "repeat": 1, "arm": "frozen_blue"})
    fake2 = FakeLM()
    s1c.main(args(setup, out, "--execute"), backend_factory=lambda f: fake2)
    assert fake2.calls == []
    pr2 = eval_common.read_rows(out / "predictions.jsonl")
    assert [r["status"] for r in pr2 if r["case_id"] == "A-pa" and r["condition"] == "blank"] == ["interrupted_output"]
    with pytest.raises(ValueError):  # frozen cap cannot change in place
        s1c.main(args(setup, out, "--execute", "--api-cap", "0.3"), backend_factory=lambda f: fake2)
    rep = json.loads((setup["tmp"] / "r.json").read_text())
    blank = rep["observations"]["blank"]["views"]
    noise = rep["observations"]["true_repeat2_noise_floor"]["views"]
    assert blank["material_change"]["rate"] == 1.0 and noise["material_change"]["k"] == 0
    assert rep["verdicts"]["true_repeat2_noise_floor"]["claim_specific"]["same_decision"]["rate"] == 1.0
    # A-pa is flagged with true images (effusion seen); blank never shows it -> that flag vanishes
    v = rep["verdicts"]["blank"]["claim_specific"]
    assert v["paired"] == 8 and v["flags_condition"] == 0
    assert rep["verdicts"]["swap"]["claim_specific"]["flags_reference"] >= 1
    assert (setup["tmp"] / "r.md").read_text().startswith("# S1c")


def test_refuses_s5_dir(setup):
    with pytest.raises(SystemExit):
        s1c.main(args(setup, setup["s5"] / "sub", "--execute"))


def test_obs_metrics_helpers():
    a = "s1: Small left pleural effusion. Supported.\ns2: Heart normal. Supported."
    b = "s1: No pleural effusion. Contradicted.\ns2: Heart normal. Supported."
    c = s1c.compare_obs(a, b)
    assert "effusion" in c["polarity_flips"] and c["material_change"] and c["claim_status_changes"] == 1
    assert s1c.compare_obs(a, a)["jaccard"] == 1.0 and not s1c.compare_obs(a, a)["material_change"]


def test_amend_cap_only_raises_cap_and_preserves_hand_written(setup):
    out = setup["tmp"] / "amend"
    fake = FakeLM()
    s1c.main(args(setup, out, "--execute"), backend_factory=lambda f: fake)
    md = setup["tmp"] / "r.md"
    md.write_text(md.read_text() + "\n## Interpretation (hand-written)\n\nKeep me.\n")
    # plain resume with a different cap is refused; --amend-cap must raise it
    with pytest.raises(ValueError):
        s1c.main(args(setup, out, "--execute", "--api-cap", "1.0"), backend_factory=lambda f: fake)
    with pytest.raises(ValueError):
        s1c.main(args(setup, out, "--execute", "--api-cap", "0.3", "--amend-cap"), backend_factory=lambda f: fake)
    # an unrelated edit to the S5 config file is tolerated; a changed frozen field is not
    cfg = json.loads(setup["config"].read_text())
    cfg["arms"][2]["memory_sha256"] = "abc"
    setup["config"].write_text(json.dumps(cfg))
    before = (out / "config.json").read_bytes()
    s1c.main(args(setup, out, "--execute", "--api-cap", "1.0", "--amend-cap"), backend_factory=lambda f: FakeLM())
    assert (out / "config.json").read_bytes() == before
    rows = eval_common.read_rows(out / "amendments.jsonl")
    assert len(rows) == 1 and rows[0]["old_api_cap_usd"] == 0.4 and rows[0]["new_api_cap_usd"] == 1.0
    assert rows[0]["old_config_file_sha256"] != rows[0]["new_config_file_sha256"] and rows[0]["timestamp_utc"]
    cap = json.loads((out / "api_cap.json").read_text())
    assert cap["api_cap_usd"] == 1.0 and cap["history"][0]["api_cap_usd"] == 0.4
    assert list((out / "implementation_amendments").glob("*/run_s1c_image_swap.py"))
    assert md.read_text().count("Keep me.") == 1 and md.read_text().startswith("# S1c")
    cfg["collection"]["inspector_max_tokens"] = 512
    setup["config"].write_text(json.dumps(cfg))
    with pytest.raises(ValueError, match="collection"):
        s1c.main(args(setup, out, "--execute", "--api-cap", "2.0", "--amend-cap"), backend_factory=lambda f: FakeLM())
    assert len(eval_common.read_rows(out / "amendments.jsonl")) == 1
