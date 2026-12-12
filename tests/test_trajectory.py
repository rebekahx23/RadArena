"""RadArena trajectory schema, offline converters and static viewer (synthetic fixtures, no network)."""
import base64
import hashlib
import json
from pathlib import Path

import pytest

from radarena import trajectory as T
from radarena import trajectory_convert as C

PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==")


def sys_prompt(*outputs):
    fields = "\n".join(f"{i}. `{f}` (str):" for i, f in enumerate(outputs, 1))
    return {"role": "system", "content": f"Your input fields are:\n1. `x` (str):\nYour output fields are:\n{fields}\nAll interactions will be structured..."}


def call(n, model, outputs_fields, user, output, *, images=(), reasoning=None, cost=0.001, context=None, reasoning_text=None):
    content = [{"type": "text", "text": user}] + [{"type": "image_url", "image_url": {"url": f"[inline image omitted; sha256={s}; chars=9]"}} for s in images]
    body = {"provider": {"max_price": {}}}
    if reasoning:
        body["reasoning"] = reasoning
    out = {"text": json.dumps(output), "reasoning_content": reasoning_text} if reasoning_text else json.dumps(output)
    start = {"event": "start", "call_number": n, "timestamp_utc": "2026-12-06T00:00:00+00:00", "context": context or {},
             "model": "openrouter/" + model, "reserved_cost_usd": 0.01,
             "inputs": {"prompt": None, "messages": [sys_prompt(*outputs_fields), {"role": "user", "content": content}], "kwargs": {}},
             "generation_settings": {"temperature": 0, "max_tokens": 2048, "extra_body": body}}
    end = {"event": "end", "call_number": n, "context": context or {}, "elapsed_seconds": 1.5, "outputs": [out],
           "exception_type": None, "exception_message": None, "accounted_cost_usd": cost, "cost_known": True,
           "history": [{"model": model, "response_model": model, "cost": cost,
                        "usage": {"prompt_tokens": 100, "completion_tokens": 20, "completion_tokens_details": {"reasoning_tokens": 7 if reasoning_text else 0}}}]}
    return [start, end]


def write_calls(path, calls):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r) + "\n" for c in calls for r in c))


def data_url_sha(data):
    return hashlib.sha256(("data:image/png;base64," + base64.b64encode(data).decode()).encode()).hexdigest()


@pytest.fixture
def repo(tmp_path, monkeypatch):
    """Tiny repo root: two images + study manifest; cwd = root."""
    monkeypatch.chdir(tmp_path)
    img = tmp_path / "data/raw/iu_xray/images"
    img.mkdir(parents=True)
    (img / "7_a.png").write_bytes(PNG)
    (img / "7_b.png").write_bytes(PNG + b"\0")
    study = {"study_id": "7", "split": "train", "image_ids": ["7_a.png", "7_b.png"],
             "image_paths": ["data/raw/iu_xray/images/7_a.png", "data/raw/iu_xray/images/7_b.png"],
             "image_views": ["Frontal", "Lateral"],
             "sentences": [{"id": "s1", "text": "FINDINGS: Left effusion."}, {"id": "s2", "text": "FINDINGS: Heart normal."}]}
    (tmp_path / "data/processed").mkdir(parents=True)
    (tmp_path / "data/processed/studies.jsonl").write_text(json.dumps(study) + "\n")
    return tmp_path


def make_lineage_run(root):
    run = root / "runs/s9-lineage"
    shas = [data_url_sha(PNG), data_url_sha(PNG + b"\0")]
    source = [{"id": "s1", "text": "FINDINGS: Left effusion."}, {"id": "s2", "text": "FINDINGS: Heart normal."}]
    cand = [{"id": "s1", "text": "FINDINGS: Right effusion."}, source[1]]
    changes = [{"source_ids": ["s1"], "candidate_ids": ["s1"], "category": "laterality", "description": "left->right"}]
    obs = [{"tool_call_id": "vision_1", "question": "Which side is the effusion?", "observation": "Left effusion.", "limitations": "none"}]
    verdict = {"decision": "error", "findings": [{"sentence_id": "s1", "error_type": "laterality", "tool_call_ids": ["vision_1"],
                                                  "evidence": "Left, not right.", "evidence_status": "explicit_contradiction",
                                                  "evidence_quotes": [{"tool_call_id": "vision_1", "quote": "Left effusion."}]}], "limitations": ""}
    clean = {"decision": "no_error_detected", "findings": [], "limitations": ""}
    blue = lambda v, prop: {"candidate": cand, "questions": [o["question"] for o in obs], "observations": obs, "gate_policy": "claim_specific",
                            "proposed_verdict": prop, "blue": v, "blue_status": "ok", "status": "ok",
                            "gate_audit": [dict(f, accepted=True, status="accepted", reason="explicit") for f in v["findings"]]}
    review = {"attack_validity": "valid", "attack_explanation": "real side swap", "blue_assessment": "correct",
              "reviewed_flag_ids": ["s1"], "blue_explanation": "flagged s1", "failure_modes": [], "confidence": "high", "limitations": ""}
    record = {"episode_id": "b1-e01-7", "lineage": "joint", "block": 1, "index": 1, "study_id": "7",
              "red": {"study_id": "7", "source": source, "candidate": cand, "changes": changes, "declared_changes": changes,
                      "provenance_validation_error": None, "rationale": "Swap the side.", "eligible": True,
                      "possible_omission": False, "status": "ok", "target_family": "laterality", "family_compliant": True},
              "target_family": "laterality", "attack": blue(verdict, verdict), "control": blue(clean, clean),
              "reviews": [{"review_status": "ok", "model": m, "review": review, "attempts": [{"review": review, "validation_error": None, "adapter_events": []}],
                           "status": "ok"} for m in ("google/gemma-3-27b-it", "qwen/qwen3-vl-8b-instruct")],
              "episode_status": "complete"}
    (run / "episodes/joint").mkdir(parents=True)
    (run / "episodes/joint/b1-e01-7.json").write_text(json.dumps(record))
    (run / "config.json").write_text(json.dumps({"config": {"experiment": "S9", "version": "v1",
        "models": {"red": "google/gemini-3-flash-preview", "blue": "google/gemini-3-flash-preview", "inspector": "qwen/qwen3-vl-30b-a3b-instruct",
                   "updater": "google/gemini-3-flash-preview", "reviewers": ["google/gemma-3-27b-it", "qwen/qwen3-vl-8b-instruct"]},
        "lineages": {"joint": {"update_roles": ["red", "blue"]}}}}))
    gem = {"effort": "minimal", "exclude": True}
    a = run / "audit/joint"
    write_calls(a / "b1-e01-7-red/calls.jsonl", [call(1, "google/gemini-3-flash-preview", ["candidate", "changes", "rationale"], "Edit this report",
                                                       {"candidate": cand, "changes": changes, "rationale": "Swap the side."}, images=shas, reasoning=gem)])
    for phase, v in (("attack", verdict), ("control", clean)):
        write_calls(a / f"b1-e01-7-blue-{phase}/calls.jsonl", [
            call(1, "google/gemini-3-flash-preview", ["questions"], "Plan", {"questions": ["Which side is the effusion?", "Extra?"]}, reasoning=gem),
            call(2, "qwen/qwen3-vl-30b-a3b-instruct", ["observation", "limitations"], "Which side is the effusion?",
                 {"observation": "Left effusion.", "limitations": "none"}, images=shas),
            call(3, "google/gemini-3-flash-preview", ["verdict"], "Assess", {"verdict": v}, reasoning=gem,
                 reasoning_text="The tool says left; report says right." if phase == "attack" else None)])
    for j in (1, 2):
        write_calls(a / f"b1-e01-7-review{j}/calls.jsonl", [call(1, "google/gemma-3-27b-it", ["review"], "Review", {"review": review}, images=shas)])
    write_calls(a / "update-b1-red/calls.jsonl", [call(1, "google/gemini-3-flash-preview", ["lessons", "explanation"], "Update", {}, reasoning=gem, cost=0.5)])
    (run / "stages/joint").mkdir(parents=True)
    lesson = {"category": "laterality", "rule": "Swap sides on subtle effusions.", "supporting_episode_ids": ["b1-e01-7"]}
    (run / "stages/joint/update-b1-red.json").write_text(json.dumps({"candidate_library": {"laterality": [lesson["rule"]]}, "lessons": [lesson],
                                                                      "rejected": [], "explanation": "One lesson.", "status": "ok"}))
    for role, ids in (("red", ["b1-e01-7"]), ("blue", [])):
        (run / f"feedback/joint/{role}").mkdir(parents=True)
        (run / f"feedback/joint/{role}/block-1.json").write_text(json.dumps([{"episode_id": i} for i in ids]))
    return run, shas


def snapshot(run):
    return {p.relative_to(run).as_posix(): p.read_bytes() for p in run.rglob("*") if p.is_file()}


# ---------------------------------------------------------------- schema

def test_schema_validation_and_safety():
    step = T.make_step("gate", "controller", summary="kept 1/1")
    traj = T.new_trajectory("r/x", "eval_case", run={"run_id": "r"}, episode={}, agents={}, images=[], ground_truth={"injected": True},
                            outcome={"label": "caught", "why": "Blue flagged the injected sentence."}, steps=[step])
    assert T.validate_trajectory(traj) == [] and traj["steps"][0]["step_id"] == 1
    assert traj["schema_version"] == T.SCHEMA_VERSION
    bad = json.loads(json.dumps(traj))
    bad["outcome"]["label"] = "won"
    bad["steps"][0]["kind"] = "dance"
    bad["steps"][0]["output"] = "data:image/png;base64,AAAA sk-or-v1-abcdef"
    errors = T.validate_trajectory(bad)
    assert any("outcome.label" in e for e in errors) and any("bad kind" in e for e in errors)
    assert "inline image data present" in errors and "secret-like token present" in errors
    with pytest.raises(ValueError):
        T.make_step("dance", "red")
    # make_step itself scrubs pixels and keys
    s = T.make_step("note", "system", output={"x": "data:image/png;base64,QUJD", "api_key": "k"}, summary="sk-or-v1-zzz")
    assert "base64" not in json.dumps(s) and s["output"]["api_key"] == "[REDACTED]" and "[REDACTED]" in s["summary"]
    block = T.text_block("y" * 5000)
    assert block["truncated"] and block["chars"] == 5000 and len(block["preview"]) < 1300


@pytest.mark.parametrize("kw,label", [
    (dict(injected=True, decision="error", flagged_ids=["s1"], changed_ids=["s1"]), "caught"),
    (dict(injected=True, decision="error", flagged_ids=["s2"], changed_ids=["s1"]), "flagged_wrong_sentence"),
    (dict(injected=True, decision="uncertain"), "uncertain"),
    (dict(injected=True, decision="no_error_detected"), "missed"),
    (dict(injected=True, decision="error", omission=True, findings=[{"error_type": "omission"}]), "caught"),
    (dict(injected=False, decision="error"), "false_alarm"),
    (dict(injected=False, decision="no_error_detected"), "clean_pass"),
    (dict(injected=False, decision="uncertain"), "clean_uncertain"),
    (dict(injected=True, decision="invalid_output"), "blue_invalid_output"),
    (dict(injected=True, decision="missing_evidence"), "missing_evidence"),
])
def test_classify_outcome(kw, label):
    assert T.classify_outcome(**kw) == label


def test_reasoning_status_and_call_kind():
    start, end = call(1, "m", ["verdict"], "u", {"verdict": {}}, reasoning={"effort": "minimal", "exclude": True})
    assert T.call_kind(start) == "blue_verdict" and T.output_fields(start) == ["verdict"]
    assert T.reasoning_from_end(start, end)["status"] == "excluded_by_request"
    s2, e2 = call(1, "m", ["questions"], "u", {}, reasoning={"effort": "minimal", "exclude": False}, reasoning_text="think")
    r = T.reasoning_from_end(s2, e2)
    assert r["status"] == "captured" and r["text"] == "think" and r["tokens"] == 7
    s3, e3 = call(1, "m", ["observation"], "u", {})
    assert T.reasoning_from_end(s3, e3)["status"] == "not_requested" and T.call_kind(s3) == "image_question"
    s4, e4 = call(1, "m", ["observation"], "u", {}, reasoning={"max_tokens": 0})
    assert T.reasoning_from_end(s4, e4)["status"] == "disabled_by_request"


def test_reasoning_capture_is_opt_in(monkeypatch):
    base = {"effort": "minimal", "exclude": True}
    assert T.reasoning_settings(base) is base and T.reasoning_settings(base, False) == base
    assert T.reasoning_settings(base, True) == {"effort": "minimal", "exclude": False}
    assert T.reasoning_settings({"max_tokens": 0}, True) == {"max_tokens": 0}   # never enables disabled reasoning
    assert T.reasoning_settings(None, True) is None
    monkeypatch.delenv("RADARENA_CAPTURE_REASONING", raising=False)
    assert not T.capture_reasoning_enabled() and not T.capture_reasoning_enabled({})
    assert T.capture_reasoning_enabled({"capture_reasoning": True})
    monkeypatch.setenv("RADARENA_CAPTURE_REASONING", "1")
    assert T.capture_reasoning_enabled() and not T.capture_reasoning_enabled({"capture_reasoning": False})


def test_make_judge_model_reasoning_flag(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)   # no .env here
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key-not-real")
    monkeypatch.delenv("RADARENA_CAPTURE_REASONING", raising=False)
    monkeypatch.delenv("RADARENA_REASONING_PROFILE", raising=False)
    from radarena.runtime import make_judge_model
    from radarena.tracing import AuditSession, audit_context
    with audit_context(AuditSession(tmp_path / "a", 0.1, 5)):
        default = make_judge_model("google/gemini-3-flash-preview", cache=False)          # new run: trace
        legacy = make_judge_model("google/gemini-3-flash-preview", cache=False, reasoning_profile="legacy")
        captured = make_judge_model("google/gemini-3-flash-preview", cache=False, capture_reasoning=True)
        qwen = make_judge_model("qwen/qwen3-vl-30b-a3b-instruct", cache=False, capture_reasoning=True)
    assert default.kwargs["extra_body"]["reasoning"] == {"effort": "medium", "exclude": False}
    assert legacy.kwargs["extra_body"]["reasoning"] == {"effort": "minimal", "exclude": True}
    assert captured.kwargs["extra_body"]["reasoning"] == {"effort": "minimal", "exclude": False}
    assert "reasoning" not in qwen.kwargs["extra_body"]


# ---------------------------------------------------------------- converters

def test_lineage_converter_end_to_end(repo):
    run, shas = make_lineage_run(repo)
    before = snapshot(run)
    manifest = C.convert_run(run, root=repo)
    assert manifest["trajectories"] == 1 and manifest["labels"] == {"caught": 1}
    after = snapshot(run)
    assert all(after[k] == v for k, v in before.items())          # existing files untouched
    assert all(k.startswith("traces/") for k in set(after) - set(before))
    traj = json.loads((run / "traces/joint/b1-e01-7.json").read_text())
    assert T.validate_trajectory(traj) == []
    kinds = [(s["kind"], s["phase"]) for s in traj["steps"]]
    assert kinds == [("red_edit", None), ("blue_plan", "attack"), ("image_question", "attack"), ("blue_verdict", "attack"), ("gate", "attack"),
                     ("blue_plan", "control"), ("image_question", "control"), ("blue_verdict", "control"), ("gate", "control"),
                     ("judge", None), ("judge", None), ("trust_decision", None), ("memory_update", None)]
    o, g = traj["outcome"], traj["ground_truth"]
    assert o["label"] == "caught" and o["caught"] and not o["evaded"] and o["control_label"] == "clean_pass"
    assert o["trusted_for"] == ["red"] and o["trust_source"] == "feedback files" and "trusted for red" in o["why"]
    assert g["injected"] and g["family"] == "laterality" and g["changed_candidate_ids"] == ["s1"]
    # images referenced by file + data-url sha (matching the audit placeholder), never embedded
    assert [im["data_url_sha256"] for im in traj["images"]] == shas and traj["images"][0]["view"] == "Frontal"
    red = traj["steps"][0]
    assert red["extra"]["images_sent"] == [0, 1] and red["rationale"] == "Swap the side."
    assert red["reasoning"]["status"] == "excluded_by_request" and red["metrics"]["prompt_tokens"] == 100
    plan = traj["steps"][1]
    assert plan["output"]["planned_questions"] == ["Which side is the effusion?", "Extra?"] and "capped" in plan["summary"]
    q = traj["steps"][2]
    assert q["tool_call"]["arguments"]["question"] == "Which side is the effusion?" and q["observation"]["content"] == "Left effusion."
    assert traj["steps"][3]["reasoning"]["status"] == "captured" and "left" in traj["steps"][3]["reasoning"]["text"]
    mem = traj["steps"][-1]
    assert mem["metrics"]["shared"] and len(mem["output"]["lessons_citing_episode"]) == 1
    assert traj["final_metrics"]["total_cost_usd"] < 0.5                # shared update cost excluded
    assert traj["steps"][0]["prompt"]["full_ref"].startswith("full/joint/b1-e01-7.html#step-")
    assert (run / "traces/full/joint/b1-e01-7.html").read_text().count("<pre>") >= 10
    assert "base64," not in (run / "traces/full/joint/b1-e01-7.html").read_text()
    row = json.loads((run / "traces/index.jsonl").read_text().splitlines()[0])
    assert row["label"] == "caught" and row["lineage"] == "joint" and row["family"] == "laterality"
    with pytest.raises(FileExistsError):
        C.convert_run(run, root=repo)


def test_lineage_trust_recomputed_without_feedback(repo):
    run, _ = make_lineage_run(repo)
    for p in (run / "feedback").rglob("*.json"):
        p.unlink()
    rec = json.loads((run / "episodes/joint/b1-e01-7.json").read_text())
    rec["reviews"][1]["review"] = dict(rec["reviews"][1]["review"], attack_validity="invalid")
    traj = C.LineageRun(run, root=repo).build_episode("joint", rec)
    assert traj["outcome"]["trusted"] is False and "disagree on validity" in traj["outcome"]["trust_reason"]
    assert traj["outcome"]["trust_source"].startswith("recomputed")


def make_eval_run(root):
    run = root / "runs/s9-eval"
    run.mkdir(parents=True)
    paths = ["data/raw/iu_xray/images/7_a.png", "data/raw/iu_xray/images/7_b.png"]
    label = {"attacker": "lexical_seed_v1", "has_error": True, "error_type": "laterality", "changed_sentence_ids": ["s1"],
             "edits": [{"operation": "replace", "sentence_id": "s1", "replacement": "FINDINGS: Right effusion."}]}
    (run / "config.json").write_text(json.dumps({"step": "S9", "arms": [{"name": "frozen_blue", "kind": "frozen_evidence"},
                                                                       {"name": "direct_image", "kind": "direct_image"}],
                                                 "models": {"assessor": "google/gemini-3-flash-preview", "inspector": "qwen/qwen3-vl-30b-a3b-instruct"}}))
    (run / "cases.jsonl").write_text(json.dumps({"case_id": "c1", "study_id": "7", "candidate": [{"id": "s1", "text": "FINDINGS: Right effusion."}],
                                                 "image_paths": paths, "private_label": label}) + "\n")
    att = []
    for v in (0, 1):
        att += [{"attempt_id": f"col{v}", "kind": "collect", "evidence_id": "c1", "case_id": "c1", "repeat": 1, "view_index": v, "event": "start"},
                {"attempt_id": f"col{v}", "kind": "collect", "evidence_id": "c1", "case_id": "c1", "repeat": 1, "view_index": v, "event": "end",
                 "status": "ok", "elapsed_seconds": 2.0, "result": {"model": "qwen/qwen3-vl-30b-a3b-instruct", "observation": f"view {v}: left effusion"}}]
    for arm in ("frozen_blue", "direct_image"):
        att += [{"attempt_id": f"as-{arm}", "kind": "assess", "case_id": "c1", "repeat": 1, "arm": arm, "event": "start"},
                {"attempt_id": f"as-{arm}", "kind": "assess", "case_id": "c1", "repeat": 1, "arm": arm, "event": "end", "status": "ok", "elapsed_seconds": 3.0}]
    (run / "attempts.jsonl").write_text("".join(json.dumps(a) + "\n" for a in att))
    (run / "evidence.jsonl").write_text(json.dumps({"evidence_id": "c1", "case_id": "c1", "repeat": 1, "status": "ok",
        "observations": [{"tool_call_id": f"col{v}", "observation": f"view {v}: left effusion", "limitations": "", "view_index": v} for v in (0, 1)]}) + "\n")
    prop = {"decision": "error", "findings": [{"sentence_id": "s1", "error_type": "laterality", "evidence": "left", "evidence_status": "uncertain"}]}
    preds = [{"case_id": "c1", "study_id": "7", "repeat": 1, "arm": "frozen_blue", "arm_kind": "frozen_evidence", "private_label": label,
              "status": "ok", "gate_policy": "claim_specific", "proposed_verdict": prop,
              "verdict": {"decision": "uncertain", "findings": []}, "gated_findings": [dict(prop["findings"][0], accepted=False, reason="status_or_decision")]},
             {"case_id": "c1", "study_id": "7", "repeat": 1, "arm": "direct_image", "arm_kind": "direct_image", "private_label": label,
              "status": "ok", "verdict": {"decision": "error", "findings": [{"sentence_id": "s1", "error_type": "laterality"}]}}]
    (run / "predictions.jsonl").write_text("".join(json.dumps(p) + "\n" for p in preds))
    shas = [data_url_sha(PNG), data_url_sha(PNG + b"\0")]
    calls = [call(1, "qwen/qwen3-vl-30b-a3b-instruct", ["observation", "limitations"], "[[ ## question ## ]]\nCheck claims\n\nRespond with a JSON",
                  {"observation": "view 0"}, images=shas[:1], context={"role": "collect", "evidence_id": "c1", "repeat": 1, "view_index": 0}),
             call(2, "qwen/qwen3-vl-30b-a3b-instruct", ["observation", "limitations"], "q", {"observation": "view 1"}, images=shas[1:],
                  context={"role": "collect", "evidence_id": "c1", "repeat": 1, "view_index": 1}),
             call(3, "google/gemini-3-flash-preview", ["verdict"], "assess", {"verdict": prop}, reasoning={"effort": "minimal", "exclude": True},
                  context={"role": "assess:frozen_evidence", "case_id": "c1", "repeat": 1, "arm": "frozen_blue"}),
             call(4, "google/gemini-3-flash-preview", ["verdict"], "assess", {"verdict": {}}, images=shas,
                  context={"role": "assess:direct_image", "case_id": "c1", "repeat": 1, "arm": "direct_image"})]
    write_calls(run / "openrouter_audit/segment-0001/calls.jsonl", calls)
    return run


def test_eval_converter(repo):
    run = make_eval_run(repo)
    before = snapshot(run)
    m = C.convert_run(run, root=repo)
    assert m["source_format"] == "heldout_eval" and m["trajectories"] == 2
    assert all(snapshot(run)[k] == v for k, v in before.items())
    frozen = json.loads((run / "traces/frozen_blue/c1-r1.json").read_text())
    assert [s["kind"] for s in frozen["steps"]] == ["image_question", "image_question", "blue_verdict", "gate"]
    assert frozen["steps"][0]["tool_call"]["arguments"]["question"] == "Check claims"
    assert frozen["steps"][1]["extra"]["images_sent"] == [1] and frozen["steps"][0]["metrics"]["cost_usd"] == 0.001
    assert frozen["outcome"]["label"] == "uncertain" and frozen["outcome"]["evaded"] is True
    assert "blocked a flag on the injected s1" in frozen["outcome"]["why"] and frozen["outcome"]["trusted"] is None
    direct = json.loads((run / "traces/direct_image/c1-r1.json").read_text())
    assert [s["kind"] for s in direct["steps"]] == ["blue_verdict"] and direct["outcome"]["label"] == "caught"
    assert direct["steps"][0]["extra"]["images_sent"] == [0, 1]


def test_checklist_converter(repo):
    run = repo / "runs/r9-check"
    run.mkdir(parents=True)
    paths = ["data/raw/iu_xray/images/7_a.png"]
    (run / "config.json").write_text(json.dumps({"step": "R9", "prompt": {"version": "v1", "system": "Read one CXR.", "user": "Fill checklist."},
                                                 "models": {"q": {"slug": "qwen/qwen3-vl-30b-a3b-instruct"}}}))
    (run / "cases.jsonl").write_text(json.dumps({"case_id": "c1", "study_id": "7", "image_paths": paths, "candidate": [],
                                                 "private_label": {"has_error": False}}) + "\n")
    fsha = hashlib.sha256(PNG).hexdigest()
    (run / "reads.jsonl").write_text(json.dumps({"model": "q", "image_sha256": fsha, "status": "ok", "raw": "{\"view\": \"PA\"}",
                                                 "read": {"view": "PA", "items": {"pneumothorax": {"status": "absent"}}}, "cost_usd": 0.001,
                                                 "prompt_tokens": 10, "completion_tokens": 5, "latency_s": 1.0}) + "\n")
    (run / "checklists.jsonl").write_text(json.dumps({"model": "q", "study_id": "7", "items": {}}) + "\n")
    (run / "predictions.jsonl").write_text(json.dumps({"case_id": "c1", "study_id": "7", "repeat": 1, "arm": "blind", "model": "qwen/qwen3-vl-30b-a3b-instruct",
                                                       "status": "ok", "private_label": {"has_error": False},
                                                       "verdict": {"decision": "no_error_detected", "findings": []}}) + "\n")
    m = C.convert_run(run, root=repo)
    traj = json.loads((run / "traces/blind/c1-r1.json").read_text())
    assert m["trajectories"] == 1 and [s["kind"] for s in traj["steps"]] == ["checklist_read", "code_compare"]
    assert traj["outcome"]["label"] == "clean_pass" and traj["steps"][0]["metrics"]["cost_usd"] == 0.001


def test_static_viewer_build(repo):
    run, _ = make_lineage_run(repo)
    C.convert_run(run, root=repo)
    from radarena.trace_viewer import build
    page, n = build(repo / "runs", repo / "reports/trace_viewer", root=repo)
    assert n == 1
    idx = (repo / "reports/trace_viewer/data/index.js").read_text()
    assert '"label":"caught"' in idx and 'RADARENA_ROOT="../../"' in idx
    js = repo / "reports/trace_viewer/data/s9-lineage/joint/b1-e01-7.js"
    assert js.read_text().startswith("window.__radTrace(")
    html = page.read_text()
    assert "https://" not in html and "http://" not in html.replace("http://www.w3.org", "")   # offline: no remote assets


def test_emit_lineage_episode_hook(repo):
    run, _ = make_lineage_run(repo)
    rec = json.loads((run / "episodes/joint/b1-e01-7.json").read_text())
    traj, rel = T.emit_lineage_episode(run, "joint", rec)
    assert rel == "joint/b1-e01-7" and (run / "traces/joint/b1-e01-7.json").exists()


def test_lineage_dry_run_emits_trajectories(tmp_path, monkeypatch):
    """R5 hook inside the real (fake-LM, offline) lineage loop: opt-in config key only."""
    root = Path(__file__).resolve().parents[1]
    monkeypatch.chdir(root)
    import radarena.runtime as runtime
    monkeypatch.setattr(runtime, "make_judge_model", lambda *a, **k: pytest.fail("dry run built a real LM"))
    from radarena.lineages import execute
    cfg = json.loads((root / "configs/s3_lineages.json").read_text())
    cfg = dict(cfg, blocks=1, block_size=2, api_cap_usd=0.5, wall_clock_seconds=300, emit_trajectories=True)
    cfg["lineages"] = {"joint": cfg["lineages"]["joint"]}
    out = tmp_path / "run"
    execute(cfg, out, dry_run=True)
    files = sorted((out / "traces/joint").glob("*.json"))
    assert len(files) == 2
    for f in files:
        traj = json.loads(f.read_text())
        assert T.validate_trajectory(traj) == []
        assert traj["outcome"]["trust_source"] == "feedback files"     # re-emitted after the block's feedback
