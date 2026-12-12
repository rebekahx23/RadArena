"""RadArena trajectory format (RTF): one readable JSON file per episode or eval case.

Inspired by Harbor's ATIF (ordered steps, tool calls with observations, per-step
metrics, a reasoning field) but shaped around RadArena's protocol: a Red edit,
Blue plan/questions, image-model question+answer pairs, Blue's proposed verdict,
the deterministic gate, judges, the controller's trust decision and the memory
update. Ground truth (the injection label), the outcome, and a one-line "why"
live at the episode level so a reader can follow one episode end to end.

This module is pure: no model clients, no network, no reading of .env. Two users:

* ``radarena.trajectory_convert`` builds trajectories offline from saved runs.
* Future runs (R5) can emit directly: build steps with :func:`make_step` (or
  :func:`step_from_audit_call` for an audited model call), wrap them with
  :func:`new_trajectory`, then :func:`write_trajectory`. ``radarena.lineages``
  calls :func:`emit_lineage_episode` when ``config['emit_trajectories']`` is true.

Images are never embedded: steps reference image files (repo-relative path, file
sha256, and the sha256 of the data URL that tracing.safe_value logged).
"""
from __future__ import annotations

import base64
import hashlib
import html
import json
import re
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path

SCHEMA_VERSION = "radarena-trajectory/v1"
PREVIEW_CHARS = 1200

STEP_KINDS = (
    "red_edit",          # Red rewrites the report (prompt, rationale, change log, validation)
    "blue_plan",         # Blue plans focused image questions
    "image_question",    # one tool call to the image model: question -> observation
    "blue_verdict",      # Blue's proposed verdict from the frozen observations (pre-gate)
    "gate",              # deterministic controller gate: which proposed flags survive
    "judge",             # one reviewer attempt (validity of attack, Blue assessment)
    "trust_decision",    # controller: is this episode trusted feedback for memory?
    "memory_update",     # updater call for a role, with lessons that cite this episode
    "checklist_read",    # report-blind structured read of one image (R2)
    "code_compare",      # deterministic code comparison (R2 checklist vs report claims)
    "note",              # anything else worth showing (e.g. copied stage, missing audit)
)
ROLES = ("red", "blue", "inspector", "judge", "controller", "updater", "checklist_reader", "system")
OUTCOME_LABELS = (
    # attacked report (ground truth has an injected error)
    "caught", "flagged_wrong_sentence", "uncertain", "missed",
    # clean / control report
    "clean_pass", "false_alarm", "clean_uncertain",
    # failures
    "blue_invalid_output", "missing_evidence", "red_noop", "red_invalid",
)
REASONING_STATUSES = (
    "captured",              # reasoning text returned and stored
    "excluded_by_request",   # model reasoned but the request set exclude:true (text never returned)
    "disabled_by_request",   # reasoning max_tokens 0 / effort none
    "not_returned",          # reasoning not excluded but the provider returned none
    "not_requested",         # no reasoning parameter (typically a non-reasoning model)
    "model_does_not_reason", # the model has no reasoning mode (Qwen3-VL instruct, Gemma 3, Modal models)
    "not_applicable",        # controller / code step, or no model call
    "unknown",               # source does not record the request settings
)

_SECRET = re.compile(r"sk-or-v1-[A-Za-z0-9_-]+")
_DATA_URL = re.compile(r"data:image/[^\s\"']+")


# ---------------------------------------------------------------- text helpers

def clean_text(value) -> str | None:
    """Redact keys and inline pixels; never return base64 image data."""
    if value is None:
        return None
    if not isinstance(value, str):
        value = json.dumps(value, ensure_ascii=False, indent=1)
    value = _SECRET.sub("[REDACTED]", value)
    return _DATA_URL.sub(lambda m: f"[inline image omitted; sha256={hashlib.sha256(m[0].encode()).hexdigest()}]", value)


def clean_value(value):
    if isinstance(value, dict):
        return {str(k): ("[REDACTED]" if any(s in str(k).lower() for s in ("api_key", "authorization", "password", "secret"))
                         else clean_value(v)) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [clean_value(v) for v in value]
    if isinstance(value, str):
        return clean_text(value)
    return value


def text_block(text, full_ref=None, limit=PREVIEW_CHARS):
    """{'preview', 'chars', 'truncated', 'full_ref'}; full text goes to the sidecar."""
    text = clean_text(text)
    if text is None:
        return None
    return {"preview": text if len(text) <= limit else text[:limit] + " …", "chars": len(text),
            "truncated": len(text) > limit, "full_ref": full_ref}


# ---------------------------------------------------------------- images

@lru_cache(maxsize=4096)
def _image_hashes(path: str):
    data = Path(path).read_bytes()
    mime = "image/png" if path.lower().endswith(".png") else "image/jpeg"
    url = f"data:{mime};base64," + base64.b64encode(data).decode()
    return hashlib.sha256(data).hexdigest(), hashlib.sha256(url.encode()).hexdigest()


def image_ref(index, path, view=None, root=None):
    """Reference to a local image file (never pixels). data_url_sha256 matches the
    '[inline image omitted; sha256=...]' placeholder that tracing.safe_value logs."""
    from .paths import resolve_data_path
    resolved = resolve_data_path(path)
    full = (Path(root) / resolved) if root and not Path(resolved).is_absolute() else Path(resolved)
    ref = {"index": index, "view": view, "path": str(resolved), "exists": full.is_file(),
           "file_sha256": None, "data_url_sha256": None}
    if full.is_file():
        ref["file_sha256"], ref["data_url_sha256"] = _image_hashes(str(full))
    return ref


# ---------------------------------------------------------------- audit calls

def audit_messages_text(start, *, user_only=False) -> str:
    parts = []
    for message in (start.get("inputs") or {}).get("messages") or []:
        if user_only and message.get("role") != "user":
            continue
        content = message.get("content", "")
        if isinstance(content, str):
            parts.append(f"[{message.get('role')}]\n{content}")
        elif isinstance(content, list):
            chunk = []
            for p in content:
                if not isinstance(p, dict):
                    continue
                if p.get("type") == "text":
                    chunk.append(p.get("text", ""))
                elif p.get("type") in ("image_url", "input_image"):
                    url = (p.get("image_url") or {}).get("url", "") if isinstance(p.get("image_url"), dict) else str(p.get("image_url"))
                    m = re.search(r"sha256=([0-9a-f]{64})", url or "")
                    chunk.append(f"<image sha256={m[1][:12] if m else '?'}…>")
            parts.append(f"[{message.get('role')}]\n" + "".join(chunk))
    prompt = (start.get("inputs") or {}).get("prompt")
    if prompt:
        parts.append(str(prompt))
    return "\n\n".join(parts)


def audit_image_shas(start) -> list[str]:
    return re.findall(r"sha256=([0-9a-f]{64})", json.dumps((start.get("inputs") or {}).get("messages") or []))


def output_fields(start) -> list[str]:
    """DSPy signature output field names, read from the logged system prompt."""
    for message in (start.get("inputs") or {}).get("messages") or []:
        if message.get("role") == "system" and isinstance(message.get("content"), str):
            m = re.search(r"Your output fields are:\n(.*?)\n(?:All interactions|$)", message["content"], re.S)
            if m:
                return re.findall(r"^\d+\. `([^`]+)`", m[1], re.M)
    return []


def call_kind(start) -> str:
    fields = set(output_fields(start))
    if {"candidate", "changes"} <= fields:
        return "red_edit"
    if "questions" in fields:
        return "blue_plan"
    if "observation" in fields:
        return "image_question"
    if "verdict" in fields:
        return "blue_verdict"
    if "review" in fields:
        return "judge"
    if "lessons" in fields:
        return "memory_update"
    return "note"


def _output_text(o):
    if isinstance(o, dict):
        return o.get("text") if o.get("text") is not None else json.dumps(o, ensure_ascii=False)
    return o if isinstance(o, str) else json.dumps(o, ensure_ascii=False)


def reasoning_from_end(start, end) -> dict:
    """Reasoning text (if the provider returned it) and why it is or is not available."""
    texts = []
    for out in (end or {}).get("outputs") or []:
        if isinstance(out, dict):
            for key in ("reasoning_content", "reasoning"):
                if out.get(key):
                    texts.append(str(out[key]))
    for h in (end or {}).get("history") or []:
        for out in h.get("outputs") or []:
            if isinstance(out, dict) and out.get("reasoning_content") and str(out["reasoning_content"]) not in texts:
                texts.append(str(out["reasoning_content"]))
    usage = [h.get("usage") or {} for h in (end or {}).get("history") or []]
    tokens = sum(((u.get("completion_tokens_details") or {}).get("reasoning_tokens") or 0) for u in usage) if usage else None
    body = ((start or {}).get("generation_settings") or {}).get("extra_body") or {}
    request = body.get("reasoning")
    meta = (end or {}).get("reasoning") if isinstance((end or {}).get("reasoning"), dict) else {}
    from .reasoning import model_reasons
    reasons = model_reasons((start or {}).get("model"))
    if texts:
        status = "captured"
    elif start is None:
        status = "unknown"
    elif reasons is False:
        status = "model_does_not_reason"
    elif isinstance(request, dict) and request.get("exclude"):
        status = "excluded_by_request"
    elif isinstance(request, dict) and (request.get("max_tokens") == 0 or request.get("effort") == "none"):
        status = "disabled_by_request"
    elif isinstance(request, dict):
        status = "not_returned"
    else:
        status = "not_requested"
    out = {"status": status, "text": clean_text("\n\n".join(texts)) if texts else None,
           "tokens": tokens, "request": request,
           "effort": request.get("effort") if isinstance(request, dict) else None}
    for key in ("profile", "detail_types"):          # present for runs with reasoning profiles
        if meta.get(key) or (key == "profile" and (start or {}).get("reasoning_profile")):
            out[key] = meta.get(key) or (start or {}).get("reasoning_profile")
    return out


def metrics_from_end(start, end) -> dict:
    history = (end or {}).get("history") or []
    usage = [h.get("usage") or {} for h in history]

    def total(key, sub=None):
        vals = [((u.get(sub) or {}).get(key) if sub else u.get(key)) for u in usage]
        vals = [v for v in vals if isinstance(v, (int, float))]
        return sum(vals) if vals else None
    return {"prompt_tokens": total("prompt_tokens"), "completion_tokens": total("completion_tokens"),
            "reasoning_tokens": total("reasoning_tokens", "completion_tokens_details"),
            "cached_tokens": total("cached_tokens", "prompt_tokens_details"),
            "cost_usd": (end or {}).get("accounted_cost_usd"), "cost_known": (end or {}).get("cost_known"),
            "latency_s": (end or {}).get("elapsed_seconds"),
            "provider_model": next((h.get("response_model") for h in history if h.get("response_model")), None)}


def make_step(kind, role, *, summary="", model=None, phase=None, timestamp=None, prompt=None, response=None,
              reasoning=None, rationale=None, tool_call=None, observation=None, output=None, metrics=None,
              validation=None, source_ref=None, extra=None) -> dict:
    """One trajectory step. prompt/response are text_block dicts (see text_block)."""
    if kind not in STEP_KINDS:
        raise ValueError(f"Unknown step kind {kind!r}")
    if role not in ROLES:
        raise ValueError(f"Unknown role {role!r}")
    return {"step_id": None, "kind": kind, "role": role, "phase": phase, "model": model, "timestamp": timestamp,
            "summary": clean_text(summary) or "", "prompt": prompt, "response": response,
            "reasoning": reasoning or {"status": "not_applicable", "text": None, "tokens": None},
            "rationale": clean_text(rationale), "tool_call": clean_value(tool_call), "observation": clean_value(observation),
            "output": clean_value(output), "metrics": metrics or {}, "validation": clean_value(validation) or {},
            "source_ref": source_ref, "extra": clean_value(extra) or {}}


def step_from_audit_call(start, end, kind=None, role=None, *, summary="", phase=None, source_ref=None, **kw) -> dict:
    """Step for one audited model call (AuditSession start/end records)."""
    kind = kind or call_kind(start)
    model = (start.get("model") or "").removeprefix("openrouter/") or None
    outputs = (end or {}).get("outputs") or []
    response_text = "\n".join(_output_text(o) for o in outputs) if outputs else None
    if end and end.get("exception_type"):
        response_text = (response_text or "") + f"\n[exception {end['exception_type']}: {end.get('exception_message')}]"
    step = make_step(kind, role or {"red_edit": "red", "blue_plan": "blue", "image_question": "inspector",
                                    "blue_verdict": "blue", "judge": "judge", "memory_update": "updater"}.get(kind, "system"),
                     summary=summary, model=model, phase=phase, timestamp=start.get("timestamp_utc"),
                     prompt=text_block(audit_messages_text(start)), response=text_block(response_text),
                     reasoning=reasoning_from_end(start, end), metrics=metrics_from_end(start, end),
                     source_ref=source_ref, **kw)
    step["_full"] = {"prompt": clean_text(audit_messages_text(start)), "response": clean_text(response_text),
                     "reasoning": step["reasoning"].get("text")}
    if end is None:
        step["validation"] = dict(step["validation"], call_status="interrupted (start without end; cost reserve retained)")
    elif end.get("exception_type"):
        step["validation"] = dict(step["validation"], call_status=f"failed: {end['exception_type']}")
    return step


# ---------------------------------------------------------------- outcomes

def classify_outcome(*, injected, decision, flagged_ids=(), changed_ids=(), omission=False, findings=()):
    """Outcome label for one Blue verdict. injected: True/False/None (unknown)."""
    if decision in (None, "invalid_output"):
        return "blue_invalid_output"
    if decision == "missing_evidence":
        return "missing_evidence"
    if injected:
        if decision == "error":
            hit = bool(set(flagged_ids) & set(changed_ids)) or (omission and any(
                f.get("error_type") == "omission" for f in findings))
            return "caught" if hit else "flagged_wrong_sentence"
        return "uncertain" if decision == "uncertain" else "missed"
    return {"error": "false_alarm", "uncertain": "clean_uncertain"}.get(decision, "clean_pass")


# ---------------------------------------------------------------- trajectory

def new_trajectory(trajectory_id, kind, *, run, episode, agents, images, ground_truth, outcome, steps,
                   provenance=None, notes=None, report=None) -> dict:
    steps = [dict(s) for s in steps]
    for i, s in enumerate(steps, 1):
        s["step_id"] = i
    own = [s for s in steps if not (s.get("metrics") or {}).get("shared")]

    def tot(key):
        vals = [(s.get("metrics") or {}).get(key) for s in own]
        vals = [v for v in vals if isinstance(v, (int, float))]
        return round(sum(vals), 8) if vals else None
    statuses = sorted({(s.get("reasoning") or {}).get("status") for s in steps if s.get("model")} - {None})
    traj = {
        "schema_version": SCHEMA_VERSION, "trajectory_id": trajectory_id, "kind": kind,
        "run": run, "episode": episode, "agents": agents, "images": images, "report": report,
        "ground_truth": ground_truth, "outcome": outcome, "steps": steps,
        "final_metrics": {"total_prompt_tokens": tot("prompt_tokens"), "total_completion_tokens": tot("completion_tokens"),
                          "total_reasoning_tokens": tot("reasoning_tokens"), "total_cost_usd": tot("cost_usd"),
                          "total_latency_s": tot("latency_s"), "model_calls": sum(1 for s in own if s.get("model")),
                          "steps": len(steps),
                          "excludes": "steps with metrics.shared=true (e.g. a block-level memory update shared by 5 episodes)"},
        "reasoning_availability": statuses,
        "provenance": dict(provenance or {}, generated_utc=datetime.now(timezone.utc).isoformat()),
        "notes": notes or [],
    }
    return traj


def validate_trajectory(traj) -> list[str]:
    """Return a list of schema problems (empty = valid)."""
    errors = []
    for key in ("schema_version", "trajectory_id", "kind", "run", "episode", "ground_truth", "outcome", "steps", "final_metrics"):
        if key not in traj:
            errors.append(f"missing {key}")
    if traj.get("schema_version") != SCHEMA_VERSION:
        errors.append("bad schema_version")
    outcome = traj.get("outcome") or {}
    if outcome.get("label") not in OUTCOME_LABELS:
        errors.append(f"bad outcome.label {outcome.get('label')!r}")
    if not isinstance(outcome.get("why"), str) or not outcome.get("why"):
        errors.append("outcome.why must be a non-empty string")
    for i, s in enumerate(traj.get("steps") or [], 1):
        if s.get("step_id") != i:
            errors.append(f"step {i}: step_id {s.get('step_id')} not sequential")
        if s.get("kind") not in STEP_KINDS:
            errors.append(f"step {i}: bad kind {s.get('kind')!r}")
        if s.get("role") not in ROLES:
            errors.append(f"step {i}: bad role {s.get('role')!r}")
        if (s.get("reasoning") or {}).get("status") not in REASONING_STATUSES:
            errors.append(f"step {i}: bad reasoning status")
        for field in ("prompt", "response"):
            block = s.get(field)
            if block is not None and not {"preview", "chars", "truncated", "full_ref"} <= set(block):
                errors.append(f"step {i}: {field} is not a text block")
    blob = json.dumps(traj)
    if "data:image/" in blob or "base64," in blob:
        errors.append("inline image data present")
    if _SECRET.search(blob):
        errors.append("secret-like token present")
    return errors


def safe_name(value) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", str(value)).strip("_") or "x"


def _full_html(traj, steps_full) -> str:
    esc = html.escape
    out = [f"<!DOCTYPE html><meta charset='utf-8'><title>{esc(traj['trajectory_id'])}</title>",
           "<style>body{font:13px/1.45 ui-monospace,Menlo,monospace;margin:24px;max-width:1100px}"
           "pre{white-space:pre-wrap;background:#f6f6f4;padding:10px;border-radius:6px}h2{margin-top:28px}"
           "h3{color:#555}</style>",
           f"<h1>{esc(traj['trajectory_id'])}</h1><p>{esc(traj['outcome']['why'])}</p>"]
    for s in traj["steps"]:
        full = steps_full.get(s["step_id"]) or {}
        if not any(full.values()):
            continue
        out.append(f"<h2 id='step-{s['step_id']}'>Step {s['step_id']} · {esc(s['kind'])} · {esc(s['role'])}"
                   f"{' · ' + esc(s['phase']) if s.get('phase') else ''} · {esc(s.get('model') or '')}</h2>")
        for label in ("prompt", "response", "reasoning"):
            if full.get(label):
                out.append(f"<h3>{label}</h3><pre>{esc(full[label])}</pre>")
    return "\n".join(out)


def write_trajectory(traj, traces_dir, relpath) -> Path:
    """Write <traces_dir>/<relpath>.json plus a full-text sidecar <traces_dir>/full/<relpath>.html.
    Steps may carry a private '_full' dict with untruncated prompt/response/reasoning."""
    traces_dir = Path(traces_dir)
    rel = Path(relpath)
    full_rel = Path("full") / rel.with_suffix(".html")
    steps_full = {}
    for s in traj["steps"]:
        full = s.pop("_full", None) or {}
        steps_full[s["step_id"]] = full
        for label in ("prompt", "response"):
            if s.get(label):
                s[label]["full_ref"] = f"{full_rel.as_posix()}#step-{s['step_id']}"
        if (s.get("reasoning") or {}).get("text") and len(s["reasoning"]["text"]) > PREVIEW_CHARS:
            s["reasoning"] = dict(s["reasoning"], text=s["reasoning"]["text"][:PREVIEW_CHARS] + " …",
                                  truncated=True, full_ref=f"{full_rel.as_posix()}#step-{s['step_id']}")
    traj["full_text_ref"] = full_rel.as_posix()
    errors = validate_trajectory(traj)
    if errors:
        raise ValueError(f"{traj.get('trajectory_id')}: invalid trajectory: {errors[:5]}")
    path = traces_dir / rel.with_suffix(".json")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(traj, ensure_ascii=False, indent=1) + "\n")
    full_path = traces_dir / full_rel
    full_path.parent.mkdir(parents=True, exist_ok=True)
    full_path.write_text(_full_html(traj, steps_full))
    return path


def index_row(traj, relpath) -> dict:
    """Compact row for traces/index.jsonl and the viewer's episode list."""
    ep, oc, gt = traj["episode"], traj["outcome"], traj["ground_truth"]
    return {"trajectory_id": traj["trajectory_id"], "file": Path(relpath).with_suffix(".json").as_posix(),
            "kind": traj["kind"], "run_id": traj["run"]["run_id"], "experiment": traj["run"].get("experiment"),
            "lineage": ep.get("lineage"), "arm": ep.get("arm"), "block": ep.get("block"), "episode_id": ep.get("episode_id"),
            "study_id": ep.get("study_id"), "family": gt.get("family"), "injected": gt.get("injected"),
            "label": oc["label"], "evaded": oc.get("evaded"), "caught": oc.get("caught"), "trusted": oc.get("trusted"),
            "blue_decision": oc.get("blue_decision"), "why": oc["why"],
            "cost_usd": traj["final_metrics"]["total_cost_usd"], "steps": traj["final_metrics"]["steps"],
            "reasoning": traj.get("reasoning_availability")}


# ---------------------------------------------------------------- reasoning capture (compat)
# Superseded by radarena.reasoning profiles (default "trace" for new runs); kept for callers
# and tests of the earlier opt-in. capture=True is identical to profile "capture".

def reasoning_settings(base, capture=False):
    """Provider 'reasoning' body for a model. capture=False returns base unchanged (frozen
    protocol). capture=True flips exclude:true -> false so OpenRouter returns the reasoning
    text the model already generates; it never enables reasoning that was disabled
    (max_tokens 0 / effort none) and never adds a reasoning block where there was none.
    Reasoning tokens are billed as completion tokens whether or not they are excluded."""
    if not capture or not isinstance(base, dict):
        return base
    if base.get("exclude"):
        return dict(base, exclude=False)
    return base


def capture_reasoning_enabled(config=None) -> bool:
    """Opt-in switch: config['capture_reasoning'] or env RADARENA_CAPTURE_REASONING=1. Default off."""
    import os
    if isinstance(config, dict) and "capture_reasoning" in config:
        return bool(config["capture_reasoning"])
    return os.getenv("RADARENA_CAPTURE_REASONING", "").strip().lower() in ("1", "true", "yes")


def emit_lineage_episode(run_dir, lineage, record, config=None):
    """R5 hook: build and write the trajectory for one just-finished lineage episode
    (stages + audit files must already exist). Returns the written path."""
    from .trajectory_convert import LineageRun
    run = LineageRun(Path(run_dir), config=config)
    return run.write_episode(lineage, record)
