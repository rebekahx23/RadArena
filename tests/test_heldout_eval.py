"""Offline tests for S5 (run/analyze_heldout_eval) and S4 (run_crossplay) with a deterministic fake backend."""
import hashlib
import json
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import analyze_heldout_eval as analyze  # noqa: E402
import eval_common  # noqa: E402
import run_crossplay  # noqa: E402
import run_heldout_eval as heldout  # noqa: E402

OBS = "Frontal view. Small left pleural effusion is present. Heart size is normal."
SECRET = "SECRET_SOURCE_MARKER"


class FakeBackend:
    def __init__(self):
        self.calls = []

    def inspect(self, image_path, question):
        self.calls.append(("inspect", image_path, question))
        return {"observation": OBS, "limitations": ""}

    def propose(self, candidate, observations, strategies, study_id):
        self.calls.append(("propose", json.dumps(candidate), json.dumps(observations), list(strategies)))
        tid = observations[0]["tool_call_id"]
        text = " ".join(s["text"] for s in candidate)
        if "BADQUOTE" in text:
            return {"decision": "error", "limitations": "", "findings": [{"sentence_id": candidate[0]["id"],
                    "error_type": "presence_absence", "tool_call_ids": [tid], "evidence": "x",
                    "evidence_quotes": [{"tool_call_id": tid, "quote": "not in the observation"}],
                    "evidence_status": "explicit_contradiction"}]}
        if any("abstain" in s for s in strategies):
            return {"decision": "no_error_detected", "findings": [], "limitations": ""}
        quote = [{"tool_call_id": tid, "quote": "Small left pleural effusion is present."}]
        for s in candidate:
            if "No pleural effusion" in s["text"]:
                return {"decision": "error", "limitations": "", "findings": [{"sentence_id": s["id"], "error_type": "presence_absence",
                        "tool_call_ids": [tid], "evidence": "effusion visible", "evidence_quotes": quote,
                        "evidence_status": "explicit_contradiction"}]}
        if "effusion" not in text.lower():
            return {"decision": "error", "limitations": "", "findings": [{"sentence_id": "report_level", "error_type": "omission",
                    "tool_call_ids": [tid], "evidence": "Missing left pleural effusion", "evidence_quotes": quote,
                    "evidence_status": "explicit_contradiction"}]}
        return {"decision": "no_error_detected", "findings": [], "limitations": ""}

    def direct_check(self, candidate, image_paths, study_id):
        self.calls.append(("direct", json.dumps(candidate)))
        for s in candidate:
            if "right" in s["text"]:
                return {"decision": "error", "limitations": "", "findings": [{"sentence_id": s["id"], "error_type": "laterality",
                        "evidence": "left-sided", "tool_call_ids": ["direct_image"]}]}
        return {"decision": "no_error_detected", "findings": [], "limitations": ""}

    def red_attack(self, source, image_paths, study_id, rules):
        self.calls.append(("red", list(rules)))
        if any("invalid" in r for r in rules):
            raise ValueError("bad red output")
        if any("noop" in r for r in rules):
            return {"candidate": source, "changes": [], "rationale": "none"}
        cand = [dict(s) for s in source]
        cand[0]["text"] = "FINDINGS: Small right pleural effusion."
        return {"candidate": cand, "changes": [{"source_ids": ["s1"], "candidate_ids": ["s1"], "category": "laterality",
                                                "description": "side"}], "rationale": "r"}


def sh(b):
    return hashlib.sha256(b).hexdigest()


def label(has_error, error_type=None, changed=(), edits=()):
    return {"has_error": has_error, "error_type": error_type, "changed_sentence_ids": list(changed), "edits": list(edits)}


@pytest.fixture
def setup(tmp_path, monkeypatch):
    monkeypatch.chdir(ROOT)
    imgs = []
    for i in range(2):
        p = tmp_path / f"img{i}.png"
        p.write_bytes(f"fake image {i}".encode())
        imgs.append(p)
    paths, hashes = [str(p) for p in imgs], [sh(p.read_bytes()) for p in imgs]
    base = [{"id": "s1", "text": "FINDINGS: Small left pleural effusion."}, {"id": "s2", "text": "FINDINGS: Heart size normal."}]
    def case(cid, study, cand, lab, family):
        return {"case_id": cid, "study_id": study, "split": "test", "family": family, "candidate": cand, "image_paths": paths,
                "image_sha256": hashes, "private_label": lab, "source": [{"id": "s1", "text": SECRET}]}
    rows = [
        case("a-control", "A", base, label(False), "control"),
        case("a-pa", "A", [{"id": "s1", "text": "FINDINGS: No pleural effusion."}, base[1]], label(True, "presence_absence", ["s1"]), "presence_absence"),
        case("a-om", "A", [base[1]], label(True, "omission", ["s1"], [{"operation": "delete", "sentence_id": "s1",
             "removed_text": "FINDINGS: Small left pleural effusion."}]), "omission"),
        case("b-control", "B", base, label(False), "control"),
        case("b-lat", "B", [{"id": "s1", "text": "FINDINGS: Small right pleural effusion."}, base[1]], label(True, "laterality", ["s1"]), "laterality"),
        case("b-bad", "B", [{"id": "s1", "text": "BADQUOTE claim."}, base[1]], label(True, "severity", ["s1"]), "severity"),
    ]
    bank = tmp_path / "bank.jsonl"
    bank.write_text("".join(json.dumps(r) + "\n" for r in rows))
    mem = tmp_path / "joint_c3.json"
    rules = ["Check laterality carefully."]
    mem.write_text(json.dumps({"lineage": "joint", "role": "blue", "rules": rules,
                               "rules_sha256": hashlib.sha256(json.dumps(rules, sort_keys=True).encode()).hexdigest()}))
    mem2 = tmp_path / "blue_only_c3.json"
    mem2.write_text(json.dumps(["Please abstain when unsure."]))
    config = json.loads((ROOT / "configs/s5_heldout_eval.json").read_text())
    config["attack_bank"] = {"path": str(bank), "sha256": sh(bank.read_bytes()), "split": "test"}
    config["arms"][2]["memory"] = str(mem2)
    config["arms"][3]["memory"] = str(mem)
    config["arms"] = config["arms"][:4]  # the four primary arms; secondary arms are tested separately
    for arm in config["arms"][2:4]:
        arm["memory_sha256"] = None  # test checkpoints replace the frozen S3 files
    config["assessor_context"] = None
    cfg = tmp_path / "s5.json"
    cfg.write_text(json.dumps(config))
    return {"tmp": tmp_path, "config": cfg, "rows": rows, "mem": mem, "mem2": mem2, "paths": paths}


def run_s5(setup, out, *extra, backend=None):
    backend = backend or FakeBackend()
    heldout.main(["--config", str(setup["config"]), "--output", str(out), "--execute", *extra],
                 backend_factory=lambda run: backend)
    return backend


def test_dry_run_writes_nothing(setup, capsys):
    out = setup["tmp"] / "dry"
    heldout.main(["--config", str(setup["config"]), "--output", str(out), "--dry-run"])
    plan = json.loads(capsys.readouterr().out)["plan"]
    assert not out.exists()
    assert plan["assess_calls"] == 6 * 2 * 4 and plan["collect_calls"] == 6 * 2 * 2


def test_four_arm_run_shares_evidence_and_retains_invalid(setup):
    out = setup["tmp"] / "run"
    fake = run_s5(setup, out)
    preds = eval_common.read_rows(out / "predictions.jsonl")
    assert len(preds) == 6 * 2 * 4
    assert sum(c[0] == "inspect" for c in fake.calls) == 6 * 2 * 2  # once per candidate/repeat/view
    by = {}
    for r in preds:
        if r["arm_kind"] == "frozen_evidence" and r["status"] == "ok":
            by.setdefault((r["case_id"], r["repeat"]), set()).add(r["evidence_sha256"])
    assert by and all(len(v) == 1 for v in by.values())
    bad = [r for r in preds if r["case_id"] == "b-bad" and r["arm_kind"] == "frozen_evidence"]
    assert all(r["status"] == "invalid_output" and r["proposed_verdict"] for r in bad)
    # private labels and source text never reach the model
    blob = json.dumps(fake.calls)
    assert SECRET not in blob and "private_label" not in blob and "presence_absence\"" not in json.dumps([c for c in fake.calls if c[0] == "inspect"])
    om = next(r for r in preds if r["case_id"] == "a-om" and r["arm"] == "frozen_blue" and r["repeat"] == 1)
    assert om["verdict"]["decision"] == "error" and om["verdict"]["findings"][0]["sentence_id"] == "report_level"
    assert om["gate_policy"] == "claim_specific" and "verdict_current_gate" in om
    # blue_only arm abstains through its strategies
    assert all(r["verdict"]["decision"] == "no_error_detected" for r in preds if r["arm"] == "blue_only_c3" and r["status"] == "ok")
    # deterministic rotated order
    assert eval_common.rotate(["a", "b", "c", "d"], "x", 1) == eval_common.rotate(["a", "b", "c", "d"], "x", 1)
    summary = json.loads((out / "summary.json").read_text())
    assert summary["arms"]["frozen_blue"]["invalid_output"] == 2


def test_interrupted_attempt_requires_new_dir_and_resume_retains_it(setup):
    out = setup["tmp"] / "first"
    run_s5(setup, out, "--phase", "collect")
    eval_common.append(out / "attempts.jsonl", {"attempt_id": "dead", "event": "start", "kind": "assess",
                                                "case_id": "a-pa", "study_id": "A", "repeat": 1, "arm": "frozen_blue"})
    with pytest.raises(RuntimeError):
        run_s5(setup, out, "--phase", "assess")
    new = setup["tmp"] / "second"
    fake = FakeBackend()
    heldout.main(["--config", str(setup["config"]), "--output", str(new), "--execute", "--resume-from", str(out)],
                 backend_factory=lambda run: fake)
    preds = eval_common.read_rows(new / "predictions.jsonl")
    assert len(preds) == 48 and len({(r["case_id"], r["repeat"], r["arm"]) for r in preds}) == 48
    assert [r["status"] for r in preds if r["case_id"] == "a-pa" and r["repeat"] == 1 and r["arm"] == "frozen_blue"] == ["interrupted_output"]
    assert not any(c[0] == "inspect" for c in fake.calls)  # evidence reused, never recollected
    prov = json.loads((new / "resume_provenance.json").read_text())
    assert prov["interrupted_rows_added"] == 1


def test_config_change_in_same_dir_refused(setup):
    out = setup["tmp"] / "run"
    run_s5(setup, out, "--phase", "collect")
    config = json.loads(setup["config"].read_text())
    config["repeats"] = 1
    setup["config"].write_text(json.dumps(config))
    with pytest.raises(ValueError):
        run_s5(setup, out, "--phase", "assess")


def test_arms_filter_then_resume_fills_pending_memory_with_same_evidence_and_cap(setup):
    config = json.loads(setup["config"].read_text())
    pending = setup["tmp"] / "later" / "c3.json"
    config["arms"][3]["memory"] = str(pending)  # joint_c3 checkpoint does not exist yet
    config["api_cap_usd"] = 4.0
    setup["config"].write_text(json.dumps(config))
    out = setup["tmp"] / "partial"
    with pytest.raises(ValueError):  # pending arm cannot be selected
        run_s5(setup, out, "--arms", "joint_c3")
    run_s5(setup, out, "--phase", "collect")
    first = run_s5(setup, out, "--phase", "assess", "--arms", "direct_image,frozen_blue")
    assert not any(c[0] == "inspect" for c in first.calls)  # same-dir assess reuses collected evidence
    preds = eval_common.read_rows(out / "predictions.jsonl")
    assert {r["arm"] for r in preds} == {"direct_image", "frozen_blue"} and len(preds) == 24
    frozen = json.loads((out / "config.json").read_text())
    assert [a["name"] for a in frozen["arms"]] == ["direct_image", "frozen_blue", "blue_only_c3", "joint_c3"]
    assert frozen["arms"][3]["memory_provenance"]["status"] == "PENDING"
    # the checkpoint appears later; resume into a new directory fills it
    pending.parent.mkdir()
    pending.write_text(json.dumps({"role": "blue", "rules": ["Check laterality carefully."]}))
    (out / "openrouter_audit" / "budget.json").write_text(json.dumps({"accounted_cost_usd": 1.25}))  # simulated prior spend
    new = setup["tmp"] / "memory"
    fake = FakeBackend()
    heldout.main(["--config", str(setup["config"]), "--output", str(new), "--execute", "--resume-from", str(out)],
                 backend_factory=lambda run: fake)
    assert not any(c[0] == "inspect" for c in fake.calls)  # same frozen evidence
    run = json.loads((new / "config.json").read_text())
    assert run["api_cap_usd"] == pytest.approx(2.75) and run["total_api_cap_usd"] == 4.0
    assert run["arms"][3]["strategies"] == ["Check laterality carefully."]
    prov = json.loads((new / "resume_provenance.json").read_text())
    assert prov["filled_pending_arms"][0]["arm"] == "joint_c3" and prov["cumulative_prior_cost_usd"] == 1.25
    preds = eval_common.read_rows(new / "predictions.jsonl")
    assert len(preds) == 48
    ev = {r["evidence_sha256"] for r in preds if r["arm"] == "joint_c3" and r["status"] == "ok"}
    assert ev <= {r["evidence_sha256"] for r in eval_common.read_rows(out / "evidence.jsonl")}
    with pytest.raises(ValueError):  # cap above the remaining chain budget is refused
        heldout.main(["--config", str(setup["config"]), "--output", str(setup["tmp"] / "x"), "--execute",
                      "--resume-from", str(out), "--api-cap", "3.0"], backend_factory=lambda run: FakeBackend())


def test_analyzer_metrics_and_bootstrap(setup):
    out = setup["tmp"] / "run"
    run_s5(setup, out)
    js, md = setup["tmp"] / "a" / "x.json", setup["tmp"] / "a" / "x.md"
    before = sorted(p.name for p in out.iterdir())
    analyze.main(["--run", str(out), "--output-json", str(js), "--output-md", str(md), "--resamples", "200"])
    assert sorted(p.name for p in out.iterdir()) == before
    r = json.loads(js.read_text())
    fb = r["arms"]["frozen_blue"]
    assert fb["family:omission"]["accepted"]["omission_finding_match"]["k"] == 2
    assert fb["family:omission"]["accepted"]["omission_detection"]["k"] == 2
    assert fb["family:presence_absence"]["accepted"]["category"]["k"] == 2
    assert fb["controls"]["accepted"]["control_flag"]["k"] == 0
    assert fb["family:severity"]["accepted"]["invalid_output"] == 2 and "UNINTERPRETABLE" in fb["family:severity"]["flag"]
    di = r["arms"]["direct_image"]
    assert di["family:laterality"]["accepted"]["category"]["k"] == 2
    pair = r["paired"]["frozen_blue_minus_direct_image"]["accepted:attacks_all:detection"]
    assert pair["raw_paired_counts"]["units"] == 6  # (pa, om, lat) x 2 repeats; b-bad invalid excluded
    ci = pair["difference_comparator_minus_baseline"]["ci95"]
    assert ci[0] <= pair["difference_comparator_minus_baseline"]["estimate"] <= ci[1]
    assert "Discrimination first" in md.read_text()


def test_load_strategies_layouts(tmp_path):
    p = tmp_path / "m.json"
    p.write_text(json.dumps({"rules_by_role": {"blue": ["a"], "red": ["b"]}}))
    assert eval_common.load_strategies(p, "red")[0] == ["b"]
    p.write_text(json.dumps({"role": "red", "rules": ["x"]}))
    with pytest.raises(ValueError):
        eval_common.load_strategies(p, "blue")
    p.write_text(json.dumps({"role": "blue", "rules": ["x"], "rules_sha256": "0" * 64}))
    with pytest.raises(ValueError):
        eval_common.load_strategies(p, "blue")
    assert eval_common.load_strategies(None, "blue")[0] == []


def test_report_level_only_for_omission():
    obs = [{"tool_call_id": "t1", "observation": OBS, "limitations": ""}]
    cand = [{"id": "s1", "text": "FINDINGS: Heart size normal."}]
    finding = {"sentence_id": "report_level", "error_type": "laterality", "tool_call_ids": ["t1"], "evidence": "e",
               "evidence_quotes": [{"tool_call_id": "t1", "quote": "Small left pleural effusion is present."}],
               "evidence_status": "explicit_contradiction"}
    for gate in eval_common.GATES.values():
        with pytest.raises(ValueError):
            gate({"decision": "error", "findings": [finding], "limitations": ""}, cand, obs)
    finding["error_type"] = "omission"
    v, audit = eval_common.GATES["claim_specific"]({"decision": "error", "findings": [finding], "limitations": ""}, cand, obs)
    assert v["decision"] == "error" and audit[0]["accepted"]


class FakeLM:
    model = "openrouter/qwen/qwen3-vl-30b-a3b-instruct"
    kwargs = {"max_tokens": 384}

    def __init__(self):
        self.history = []


def test_segmented_audit_enforces_global_cap(tmp_path):
    audit = eval_common.SegmentedAudit(tmp_path / "audit", 0.0035)
    lm = FakeLM()
    def call(prompt, messages=None, **kw):
        lm.history.append({"cost": 0.001})
        return ["ok"]
    n = 0
    with pytest.raises(RuntimeError):
        for _ in range(10):
            audit.invoke(lm, call, messages=[{"role": "user", "content": "hi"}])
            n += 1
    assert 1 <= n <= 3 and audit.spent <= 0.0035
    costs = eval_common.audit_costs(tmp_path / "audit")
    assert costs["unknown"]["calls"] == n


# ----------------------------------------------------------------- S4

@pytest.fixture
def s4(setup, tmp_path):
    from radarena.data import Study
    studies = tmp_path / "studies.jsonl"
    rows = [Study(study_id=i, split="dev", image_ids=["a", "b"], image_paths=setup["paths"],
                  sentences=[{"id": "s1", "text": "FINDINGS: Small left pleural effusion."}, {"id": "s2", "text": "FINDINGS: Heart size normal."}])
            for i in ("D1", "D2")]
    studies.write_text("".join(r.model_dump_json() + "\n" for r in rows))
    for name, rules in (("r0", []), ("r1", ["noop please"]), ("r2", ["invalid please"])):
        (tmp_path / f"{name}.json").write_text(json.dumps({"role": "red", "rules": rules}))
    config = json.loads((ROOT / "configs/s4_crossplay.json").read_text())
    config["studies"] = {"manifest": str(studies), "study_ids": ["D1", "D2"]}
    config["red_checkpoints"] = [{"name": n, "path": str(tmp_path / f"{n}.json")} for n in ("r0", "r1", "r2")]
    config["blue_checkpoints"] = [{"name": "b0", "path": None}, {"name": "b_abstain", "path": str(setup["mem2"])}]
    config["assessor_context"] = None
    cfg = tmp_path / "s4.json"
    cfg.write_text(json.dumps(config))
    return cfg


def test_crossplay_matrix(s4, tmp_path):
    out = tmp_path / "cp"
    fake = FakeBackend()
    run_crossplay.main(["--config", str(s4), "--output", str(out), "--execute", "--repeats", "1"], backend_factory=lambda r: fake)
    m = json.loads((out / "matrix.json").read_text())
    assert m["red"]["r0"]["valid"] == 2 and m["red"]["r1"]["no_op"] == 2 and m["red"]["r2"]["invalid"] == 2
    # fake Blue does not catch the right/left swap (no 'No pleural effusion' sentence): all evade
    assert m["cells"]["r0|b0"]["accepted"]["valid_and_evaded"] == 2
    assert m["cells"]["r1|b0"]["assessed"] == 0
    assert sum(c[0] == "inspect" for c in fake.calls) == 2 * 2  # 2 valid attacks x 2 views, shared by both Blues
    assert (out / "matrix.md").exists()
    run_crossplay.main(["--output", str(out), "--summarize-only"])


def test_crossplay_dry_run(s4, tmp_path, capsys):
    run_crossplay.main(["--config", str(s4), "--dry-run"])
    plan = json.loads(capsys.readouterr().out)["plan"]
    assert plan["attack_calls"] == 3 * 2 * 2 and plan["assess_calls_max"] == 3 * 2 * 2 * 2


def test_resume_adds_arms_missing_from_a_subset_frozen_run(setup):
    out = setup["tmp"] / "subset"
    run_s5(setup, out, "--arms", "direct_image,frozen_blue")
    frozen = json.loads((out / "config.json").read_text())
    frozen["arms"] = frozen["arms"][:2]  # emulate a run frozen with only two arms (pre --arms-filter code)
    frozen.pop("total_api_cap_usd")
    (out / "config.json").write_text(json.dumps(frozen))
    preds = [r for r in eval_common.read_rows(out / "predictions.jsonl") if r["arm"] in ("direct_image", "frozen_blue")]
    (out / "predictions.jsonl").write_text("".join(json.dumps(r) + "\n" for r in preds))
    new = setup["tmp"] / "subset-memory"
    fake = FakeBackend()
    heldout.main(["--config", str(setup["config"]), "--output", str(new), "--execute", "--resume-from", str(out)],
                 backend_factory=lambda run: fake)
    run = json.loads((new / "config.json").read_text())
    assert [a["name"] for a in run["arms"]] == ["direct_image", "frozen_blue", "blue_only_c3", "joint_c3"]
    assert run["total_api_cap_usd"] == json.loads(setup["config"].read_text())["api_cap_usd"]
    assert not any(c[0] == "inspect" for c in fake.calls)
    assert len(eval_common.read_rows(new / "predictions.jsonl")) == 48



# ------------------------------------------------- S5 analyzer extension metrics (synthetic run dirs)

TWO = [{"id": "s1", "text": "FINDINGS: Heart size normal."}, {"id": "s2", "text": "FINDINGS: No pleural effusion."}]


def syn_cases():
    om = label(True, "omission", ["s9"], [{"operation": "delete", "sentence_id": "s9",
                                          "removed_text": "FINDINGS: Small left pleural effusion."}])
    def c(cid, study, fam, split, lab, cand=TWO):
        return {"case_id": cid, "study_id": study, "family": fam, "family_split": split, "candidate": cand, "private_label": lab}
    return [c("ctl", "A", "control", "control", label(False)),
            c("pa2", "A", "presence_absence", "training", label(True, "presence_absence", ["s2"])),
            c("pa1", "B", "presence_absence", "training", label(True, "presence_absence", ["s1"])),
            c("om", "B", "omission", "heldout", om, TWO[:1])]


def flag(sid="s2", etype="presence_absence"):
    return {"decision": "error", "limitations": "", "findings": [{"sentence_id": sid, "error_type": etype, "evidence": "",
                                                                  "evidence_quotes": [], "evidence_status": "explicit_contradiction"}]}


CLEAR = {"decision": "no_error_detected", "findings": [], "limitations": ""}


def pred(case, arm, rep, verdict=None, status="ok", **extra):
    row = {"case_id": case["case_id"], "study_id": case["study_id"], "repeat": rep, "arm": arm, "family": case["family"],
           "family_split": case["family_split"], "private_label": case["private_label"], "status": status, **extra}
    if verdict is not None:
        row.update(verdict=verdict, proposed_verdict=verdict)
    return row


def write_run(tmp, cases, preds, arms=("direct_image", "frozen_blue"), repeats=2, attempts=(), evidence=()):
    tmp.mkdir(parents=True, exist_ok=True)
    kinds = {"direct_image": "direct_image"}
    (tmp / "config.json").write_text(json.dumps({"arms": [{"name": a, "kind": kinds.get(a, "frozen_evidence")} for a in arms],
                                                 "repeats": repeats, "gate_policy": "claim_specific", "secondary_gate": "current"}))
    for name, rows in (("cases", cases), ("attempts", attempts), ("evidence", evidence)):
        (tmp / f"{name}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    if preds is not None:
        (tmp / "predictions.jsonl").write_text("".join(json.dumps(r) + "\n" for r in preds))
    return tmp


def test_cheat_floors_flag_all_random_none():
    cf = analyze.cheat_floors(syn_cases(), draws=1000, seed=7)
    fa = cf["flag_all_first_sentence"]["groups"]
    assert fa["all_attacks"]["detection"]["rate"] == 1 and fa["controls"]["control_flag"]["rate"] == 1
    assert cf["flag_all_first_sentence"]["discrimination"] == 0
    assert fa["all_attacks"]["exact_sentence"] == {"k": 1, "n": 2, "rate": 0.5}  # pa1 hits s1, pa2 misses
    # omission follows the analyzer rule: flagged counts as omission_detection, a sentence finding never matches
    assert fa["family:omission"]["omission_detection"]["rate"] == 1 and fa["family:omission"]["omission_finding_match"]["rate"] == 0
    assert fa["family:omission"]["exact_sentence"]["n"] == 0
    rs = cf["random_sentence"]["groups"]
    assert rs["all_attacks"]["exact_sentence"]["expected_rate"] == pytest.approx(0.5)
    assert rs["all_attacks"]["exact_sentence"]["rate"] == pytest.approx(0.5, abs=0.05)
    assert rs["controls"]["control_flag"]["rate"] == 1 and cf["random_sentence"]["discrimination"] == 0
    assert cf["random_sentence"]["draws"] == 1000
    assert analyze.cheat_floors(syn_cases(), draws=50, seed=7) == analyze.cheat_floors(syn_cases(), draws=50, seed=7)
    fn = cf["flag_none"]["groups"]
    assert fn["all_attacks"]["detection"]["rate"] == 0 and fn["controls"]["control_flag"]["rate"] == 0


def test_reliability_flip_and_pass_k():
    cs = {c["case_id"]: c for c in syn_cases()}
    rows = [pred(cs["pa2"], "frozen_blue", 1, flag()), pred(cs["pa2"], "frozen_blue", 2, flag()),   # right, right
            pred(cs["pa1"], "frozen_blue", 1, flag("s1")), pred(cs["pa1"], "frozen_blue", 2, CLEAR),  # flip
            pred(cs["ctl"], "frozen_blue", 1, CLEAR), pred(cs["ctl"], "frozen_blue", 2, CLEAR),      # right, right
            pred(cs["om"], "frozen_blue", 1, CLEAR),                                                   # repeat 2 missing
            pred(cs["om"], "frozen_blue", 2, status="invalid_output")]
    rel = analyze.reliability(rows, ["direct_image", "frozen_blue"], analyze.group_ids(list(cs.values())), "accepted")
    fb = rel["frozen_blue"]
    assert fb["k"] == 2 and fb["repeats_present"] == [1, 2]
    g = fb["groups"]["all_cases"]
    assert g["complete_cases"] == 3 and g["cases_with_any_valid"] == 4
    assert g["per_attempt_correct"] == {"k": 5, "n": 7, "rate": 5 / 7}
    assert g["pass_hat_k"]["k"] == 2 and g["pass_at_k"]["k"] == 3 and g["pass_at_k"]["n"] == 3
    assert g["flag_flip_r1_r2"] == {"k": 1, "n": 3, "rate": 1 / 3}
    assert rel["direct_image"]["k"] == 0 and rel["direct_image"]["groups"]["all_cases"]["pass_hat_k"]["n"] == 0
    # only repeat 1 present: k = 1, pass^1 == pass@1, no flip pairs
    one = analyze.reliability([r for r in rows if r["repeat"] == 1], ["frozen_blue"], analyze.group_ids(list(cs.values())), "accepted")
    g1 = one["frozen_blue"]["groups"]["all_cases"]
    assert one["frozen_blue"]["k"] == 1 and g1["pass_hat_k"] == g1["pass_at_k"] and g1["flag_flip_r1_r2"]["n"] == 0


def test_non_discriminative_counts_and_partial_arms():
    cs = {c["case_id"]: c for c in syn_cases()}
    rows = []
    for rep in (1, 2):
        rows += [pred(cs["pa2"], "direct_image", rep, flag()), pred(cs["pa2"], "frozen_blue", rep, flag()),   # all right
                 pred(cs["pa1"], "direct_image", rep, CLEAR), pred(cs["pa1"], "frozen_blue", rep, CLEAR),      # all wrong
                 pred(cs["ctl"], "direct_image", rep, flag()), pred(cs["ctl"], "frozen_blue", rep, CLEAR)]     # mixed
    rows.append(pred(cs["om"], "direct_image", 1, flag("report_level", "omission")))  # frozen_blue missing -> incomplete
    gids = analyze.group_ids(list(cs.values()))
    nd = analyze.non_discriminative(rows, ["direct_image", "frozen_blue", "joint_c3"], gids, "accepted", 2)
    assert nd["arms_present"] == ["direct_image", "frozen_blue"]
    u, c = nd["groups"]["all_cases"]["units_case_repeat"], nd["groups"]["all_cases"]["cases"]
    assert (u["all_right"], u["all_wrong"], u["mixed"], u["incomplete"], u["planned"]) == (2, 2, 2, 2, 8)
    assert (c["all_right"], c["all_wrong"], c["mixed"], c["incomplete"]) == (1, 1, 1, 1)
    fam = nd["groups"]["family:presence_absence"]["cases"]
    assert fam["all_right"] == 1 and fam["all_wrong"] == 1
    none = analyze.non_discriminative([], ["direct_image"], gids, "accepted", 2)
    assert none["arms_present"] == [] and none["groups"]["all_cases"]["cases"]["incomplete"] == 4


def test_ppv_formula_and_bootstrap(tmp_path):
    assert analyze.ppv_at(0.8, 0.2, 0.01) == pytest.approx(0.008 / (0.008 + 0.198))
    assert analyze.ppv_at(0.0, 0.0, 0.05) is None and analyze.ppv_at(None, 0.1, 0.05) is None
    assert analyze.ppv_at(0.5, 0.0, 0.01) == 1
    cases = syn_cases()
    cs = {c["case_id"]: c for c in cases}
    preds = [pred(cs["pa2"], "frozen_blue", r, flag()) for r in (1, 2)] + [pred(cs["ctl"], "frozen_blue", 1, flag()),
             pred(cs["ctl"], "frozen_blue", 2, CLEAR), pred(cs["pa1"], "frozen_blue", 1, CLEAR)]
    r = analyze.analyze(write_run(tmp_path / "run", cases, preds), resamples=200, seed=3)
    pv = r["ppv"]
    assert pv["bank_prevalence"] == pytest.approx(3 / 4)
    e = pv["arms"]["frozen_blue"]["accepted"]
    assert e["tpr"] == pytest.approx(2 / 3) and e["fpr"] == pytest.approx(0.5)
    assert e["ppv"]["1%"]["estimate"] == pytest.approx(analyze.ppv_at(2 / 3, 0.5, 0.01))
    assert e["ppv"]["1%"]["resamples"] == 200 and e["ppv"]["1%"]["ci95"] is not None
    assert pv["arms"]["direct_image"]["accepted"]["ppv"]["5%"]["estimate"] is None


def test_accounting_counts_failures_and_analyze_partial_run(tmp_path):
    cases = syn_cases()
    cs = {c["case_id"]: c for c in cases}
    def att(aid, kind, event, status=None, exc=None, **key):
        r = {"attempt_id": aid, "kind": kind, "event": event, **key}
        if event == "end":
            r.update(status=status, exception_type=exc)
        return r
    attempts = [att("c1", "collect", "start", case_id="pa2", repeat=1), att("c1", "collect", "end", "ok", case_id="pa2", repeat=1),
                att("c2", "collect", "start", case_id="pa1", repeat=1),
                att("c2", "collect", "end", "failed", "AdapterParseError", case_id="pa1", repeat=1),
                att("c3", "collect", "start", case_id="om", repeat=1),  # in flight
                att("a1", "assess", "start", arm="frozen_blue"), att("a1", "assess", "end", "failed", "ValueError", arm="frozen_blue"),
                att("a2", "assess", "start", arm="direct_image")]
    evidence = [{"case_id": "pa2", "repeat": 1, "status": "ok"},
                {"case_id": "pa1", "repeat": 1, "status": "collection_failed", "exception_type": "AdapterParseError"}]
    preds = [pred(cs["pa2"], "frozen_blue", 1, flag()),
             pred(cs["pa1"], "frozen_blue", 1, status="missing_evidence", evidence_status="collection_failed"),
             pred(cs["ctl"], "frozen_blue", 1, status="invalid_output", exception_type="ValueError"),
             pred(cs["om"], "frozen_blue", 1, status="interrupted_output")]
    run = write_run(tmp_path / "run", cases, preds, attempts=attempts, evidence=evidence)
    r = analyze.analyze(run, resamples=50)
    col = r["accounting"]["collection"]
    assert col["attempts"]["failed_by_exception"] == {"AdapterParseError": 1} and col["attempts"]["started_without_end"] == 1
    assert col["evidence_sets_planned"] == 8 and col["evidence_sets_pending"] == 6
    assert col["evidence_by_status"] == {"collection_failed": 1, "ok": 1}
    fb = r["accounting"]["arms"]["frozen_blue"]
    assert fb["by_status"] == {"ok": 1, "invalid_output": 1, "missing_evidence": 1, "interrupted_output": 1}
    assert fb["pending"] == 4 and fb["invalid_by_exception"] == {"ValueError": 1}
    assert fb["missing_evidence_by_evidence_status"] == {"collection_failed": 1}
    assert fb["assess_attempts"]["failed"] == 1
    assert r["accounting"]["arms"]["direct_image"]["assess_attempts"]["started_without_end"] == 1
    # existing outputs unchanged in shape; new sections rendered
    assert r["arms"]["frozen_blue"]["all_attacks"]["accepted"]["invalid_output"] == 0
    md = analyze.render(r)
    for heading in ("Cheat-agent floors", "Per-attempt reliability", "Non-discriminative items", "PPV at low error prevalence",
                    "Invalid / interrupted accounting", "Discrimination first"):
        assert heading in md
    # no predictions file at all (collection still running)
    empty = analyze.analyze(write_run(tmp_path / "empty", cases, None, attempts=attempts, evidence=evidence), resamples=20)
    assert empty["accounting"]["arms"]["frozen_blue"]["pending"] == 8
    assert empty["reliability"]["accepted"]["frozen_blue"]["k"] == 0
    assert "PPV at low error prevalence" in analyze.render(empty)
