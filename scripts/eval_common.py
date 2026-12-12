"""Shared S4/S5 harness utilities (no model calls at import time).

Used by scripts/run_heldout_eval.py (S5) and scripts/run_crossplay.py (S4).

* SegmentedAudit: an audited spending ledger for runs larger than one
  radarena.tracing.AuditSession allows ($1 / 100 calls). It chains
  AuditSession segments under <run>/openrouter_audit/segment-NNNN and enforces
  ONE global cap across them. Each segment reserves a conservative per-call
  amount BEFORE the request, bounded by the actual serialized prompt (text
  bytes counted as tokens + IMAGE_TOKEN_RESERVE tokens per image + overhead)
  instead of the model's full context window, then reconciles to the
  provider-reported cost (unknown cost keeps the full reserve).
* Pluggable frozen-evidence gates (``current`` | ``claim_specific``).
* Memory checkpoint loading (several JSON layouts; see load_strategies).
* Frozen evidence collection / assessment helpers and a Backend interface so
  tests can inject a deterministic fake instead of DSPy/OpenRouter.
"""
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import signal
import time

from run_vlm_matrix import Deadline, Trace, append, digest, immutable, output_lock, read_rows, sha

IMAGE_TOKEN_RESERVE = 4096
PROMPT_OVERHEAD_TOKENS = 1024
SEGMENT_MAX_COST = 1.0
SEGMENT_MAX_CALLS = 100
VERIFIER_ERROR_TYPES = {"presence_absence", "laterality", "severity"}
INVALID_EXCEPTIONS = ("ValueError", "AdapterParseError", "ValidationError")


def now():
    return datetime.now(timezone.utc).isoformat()


def rotate(items, key, repeat):
    """Deterministic per-(key, repeat) rotation of arm order."""
    items = list(items)
    if not items:
        return items
    shift = int(hashlib.sha256(f"{key}:{repeat}".encode()).hexdigest()[:8], 16) % len(items)
    return items[shift:] + items[:shift]


def is_invalid_output(exc):
    return isinstance(exc, ValueError) or type(exc).__name__ in INVALID_EXCEPTIONS


# --------------------------------------------------------------------------- audit

def _image_count(value):
    if isinstance(value, dict):
        return int(value.get("type") in {"image_url", "input_image"}) + sum(_image_count(v) for v in value.values())
    if isinstance(value, (list, tuple)):
        return sum(_image_count(v) for v in value)
    return 0


def prompt_reserve(lm, prompt, messages, kwargs):
    """Conservative pre-request USD reserve bounded by the actual prompt size."""
    from radarena.tracing import MODEL_BOUNDS, safe_value
    slug = lm.model.removeprefix("openrouter/")
    tokens = kwargs.get("max_tokens", lm.kwargs.get("max_tokens", 2048))
    # Per-model completion bound: 2048 unless MODEL_BOUNDS sets max_completion_tokens
    # (protocol amendment 2026-12-06: amazon/ergo-1.0 only, 8192; reserve uses it).
    limit = MODEL_BOUNDS[slug].get("max_completion_tokens", 2048) if slug in MODEL_BOUNDS else 2048
    # Reasoning profile "trace" lifts the bound to its completion floor (radarena.reasoning);
    # the reserve below is computed from the requested tokens, so it grows with it.
    from radarena.reasoning import completion_limit
    limit = completion_limit(lm, limit)
    if slug not in MODEL_BOUNDS or not 1 <= tokens <= limit or kwargs.get("n", 1) != 1:
        raise ValueError("Audited run supports only approved models, n=1 and max_tokens<=2048 (or the model's approved bound)")
    if "extra_body" in kwargs:
        raise ValueError("Cannot override provider price filters during an audited run")
    bound = MODEL_BOUNDS[slug]
    caps = bound["price_caps"]
    images = _image_count(messages)
    if images > bound.get("max_images", 1000):
        raise ValueError("Request exceeds the approved image-count bound")
    payload = safe_value({"prompt": prompt, "messages": messages, "settings": {**lm.kwargs, **kwargs}})
    text_bytes = len(json.dumps(payload, ensure_ascii=True).encode())
    if "max_prompt_bytes" in bound:
        if images:
            raise ValueError("Byte-bounded profile accepts text only")
        if text_bytes > bound["max_prompt_bytes"]:
            raise ValueError("Request exceeds the approved prompt-byte bound")
    prompt_tokens = text_bytes + images * IMAGE_TOKEN_RESERVE + PROMPT_OVERHEAD_TOKENS
    if prompt_tokens > bound["context_length"]:
        raise ValueError("Request exceeds the approved context bound")
    reserve = (prompt_tokens * caps["prompt"] + tokens * caps["completion"]) / 1e6
    return reserve + images * caps.get("image", 0)


def _segment_class():
    from radarena.tracing import AuditSession

    class PromptBoundedSegment(AuditSession):
        """AuditSession with a prompt-bounded reserve (same ledger/trace format)."""

        def __init__(self, directory, max_cost_usd, max_calls, deadline=None, reasoning_profile=None):
            super().__init__(directory, max_cost_usd, max_calls, reasoning_profile=reasoning_profile)
            self.deadline = deadline

        def invoke(self, lm, invoke, prompt=None, messages=None, **kwargs):
            from radarena.reasoning import reasoning_meta
            if self.deadline is not None:
                self.deadline.check()
            reserve = prompt_reserve(lm, prompt, messages, kwargs)
            if self.calls >= self.max_calls or self.accounted_cost + reserve > self.max_cost_usd:
                raise RuntimeError("Segment spending/call guard stopped before another model request")
            self.calls += 1
            number, before, start = self.calls, len(lm.history), time.monotonic()
            self.accounted_cost += reserve
            self._append({"event": "start", "call_number": number, "timestamp_utc": now(),
                          "context": self.context, "model": lm.model, "reserved_cost_usd": reserve,
                          "reserve_policy": "prompt-bounded (text bytes + per-image allowance)",
                          "reasoning_profile": getattr(lm, "reasoning_profile", None),
                          "inputs": {"prompt": prompt, "messages": messages, "kwargs": kwargs},
                          "generation_settings": {k: v for k, v in lm.kwargs.items() if not k.startswith("api_")}})
            self._write_ledger()
            outputs, error, message = None, None, None
            try:
                outputs = invoke(prompt, messages=messages, **kwargs)
                return outputs
            except Exception as exc:
                error, message = type(exc).__name__, str(exc)
                raise
            finally:
                history = lm.history[before:]
                costs = [h.get("cost") for h in history]
                known = bool(costs) and all(isinstance(c, (int, float)) and math.isfinite(c) and c >= 0 for c in costs)
                charge = sum(costs) if known else reserve
                self.accounted_cost += charge - reserve
                self._append({"event": "end", "call_number": number, "context": self.context,
                              "elapsed_seconds": round(time.monotonic() - start, 3), "outputs": outputs,
                              "exception_type": error, "exception_message": message,
                              "accounted_cost_usd": charge, "cost_known": known,
                              "reasoning": reasoning_meta(lm, history),
                              "history": [{k: h.get(k) for k in ["model", "response_model", "usage", "cost", "outputs", "uuid", "timestamp"]} for h in history]})
                self._write_ledger()

    return PromptBoundedSegment


class SegmentedAudit:
    """One global cap over chained <=$1 / <=100-call audited segments."""

    def __init__(self, directory, cap_usd, deadline=None, reasoning_profile=None):
        if not (isinstance(cap_usd, (int, float)) and math.isfinite(cap_usd) and 0 < cap_usd <= 10):
            raise ValueError("Global API cap must be in (0, 10] USD")
        self.directory, self.cap, self.deadline = Path(directory), float(cap_usd), deadline
        self.directory.mkdir(parents=True, exist_ok=True)
        self.context, self.segment = {}, None
        self.closed_cost = sum(json.loads(p.read_text())["accounted_cost_usd"]
                               for p in self.directory.glob("segment-*/budget.json"))
        self.index = len(list(self.directory.glob("segment-*")))
        # Reasoning profile for the whole run (radarena.reasoning): explicit/env, else the one
        # recorded in budget.json, else legacy when segments already exist (a resume of a
        # pre-profile run such as S4/S5/S1c), else "trace" for a new run.
        from radarena.reasoning import ledger_profile, resolve_profile
        self.reasoning_profile = (resolve_profile(explicit=reasoning_profile) if reasoning_profile
                                  else ledger_profile(self.directory / "budget.json", resumed=self.index > 0))
        self._write()

    @property
    def spent(self):
        return self.closed_cost + (self.segment.accounted_cost if self.segment else 0.0)

    def set_context(self, **context):
        self.context = context
        if self.segment is not None:
            self.segment.set_context(**context)

    def _roll(self, reserve):
        if self.segment is not None:
            self.closed_cost += self.segment.accounted_cost
            self.segment = None
        remaining = self.cap - self.closed_cost
        if remaining < reserve or remaining <= 0:
            raise RuntimeError("Global API cap reached before another model request")
        self.index += 1
        self.segment = _segment_class()(self.directory / f"segment-{self.index:04d}",
                                        min(SEGMENT_MAX_COST, remaining), SEGMENT_MAX_CALLS, self.deadline,
                                        reasoning_profile=self.reasoning_profile)
        self.segment.set_context(**self.context)

    def invoke(self, lm, invoke, prompt=None, messages=None, **kwargs):
        if self.deadline is not None:
            self.deadline.check()
        reserve = prompt_reserve(lm, prompt, messages, kwargs)
        if self.spent + reserve > self.cap:
            raise RuntimeError("Global API cap reached before another model request")
        seg = self.segment
        if seg is None or seg.calls >= seg.max_calls or seg.accounted_cost + reserve > seg.max_cost_usd:
            self._roll(reserve)
        try:
            return self.segment.invoke(lm, invoke, prompt, messages=messages, **kwargs)
        finally:
            self._write()

    def _write(self):
        (self.directory / "budget.json").write_text(json.dumps({
            "global_cap_usd": self.cap, "accounted_cost_usd": self.spent,
            "segments": self.index, "segment_limits": {"max_cost_usd": SEGMENT_MAX_COST, "max_calls": SEGMENT_MAX_CALLS},
            "reserve_policy": f"prompt-bounded: text bytes + {IMAGE_TOKEN_RESERVE} tokens/image + {PROMPT_OVERHEAD_TOKENS} overhead at verified price caps; reconciled to provider cost; unknown cost keeps reserve",
            "reasoning_profile": self.reasoning_profile,
            "updated_utc": now()}, indent=2) + "\n")


def audit_costs(audit_dir):
    """Per-role call counts and accounted cost from all segments (offline)."""
    out = {}
    for path in sorted(Path(audit_dir).glob("segment-*/calls.jsonl")):
        for row in read_rows(path):
            if row.get("event") != "end":
                continue
            role = (row.get("context") or {}).get("role", "unknown")
            entry = out.setdefault(role, {"calls": 0, "cost_usd": 0.0, "cost_unknown": 0, "errors": 0})
            entry["calls"] += 1
            entry["cost_usd"] += row.get("accounted_cost_usd") or 0.0
            entry["cost_unknown"] += not row.get("cost_known")
            entry["errors"] += row.get("exception_type") is not None
    for entry in out.values():
        entry["mean_cost_usd"] = entry["cost_usd"] / entry["calls"] if entry["calls"] else None
    return out


# --------------------------------------------------------------------------- gates

def gate_current(proposed, candidate, observations):
    from radarena.data import Sentence
    from radarena.neutral_blue import _freeze_observations, gate_frozen_verdict
    verdict, audit = gate_frozen_verdict(proposed, [Sentence.model_validate(s) for s in candidate],
                                         _freeze_observations(observations))
    return verdict.model_dump(), audit


def gate_claim_specific(proposed, candidate, observations):
    """S1 claim-specific uncertainty scope (scripts/audit_claim_specific_gate.py)."""
    import audit_claim_specific_gate as acs
    from radarena.agents import Finding, Verdict
    gate_current(proposed, candidate, observations)  # provenance incl. report_level only for omission
    findings_in = proposed.get("findings", []) if isinstance(proposed, dict) else []
    omitted = [f.get("evidence", "") for f in findings_in if f.get("sentence_id") == "report_level"]
    # Omission accusations have no candidate sentence: their accused "claim" is
    # the missing finding described in evidence (used for concept/side overlap).
    scored = list(candidate) + ([{"id": "report_level", "text": " ".join(omitted)}] if omitted else [])
    current, audit, accepted = acs.apply_policies(proposed, scored, observations)
    keep = accepted["claim_specific"]
    decision = proposed["decision"]
    for row in audit:
        reason = row["reasons"]["claim_specific"]
        row.update(accepted=reason is None, status="accepted" if reason is None else "unresolved", reason=reason)
    findings = [Finding(sentence_id=f["sentence_id"], error_type=f["error_type"], evidence=f["evidence"],
                        tool_call_ids=f["tool_call_ids"]) for f in keep]
    final = "error" if findings else ("uncertain" if audit or decision != "no_error_detected" else "no_error_detected")
    limitations = proposed.get("limitations", "")
    if any(not r["accepted"] for r in audit):
        limitations += " Proposed flags blocked by claim-specific gate remain unresolved."
    return Verdict(decision=final, findings=findings, limitations=limitations.strip()).model_dump(), audit


GATES = {"current": gate_current, "claim_specific": gate_claim_specific}


def gate_files(policy):
    return [Path("scripts/audit_claim_specific_gate.py")] if policy == "claim_specific" else []


# --------------------------------------------------------------------------- memory

def _check_rules(rules):
    if not isinstance(rules, list) or len(rules) > 30 or any(
            not isinstance(r, str) or not r.strip() or len(r) > 400 for r in rules):
        raise ValueError("Memory needs a list of <=30 nonempty rule strings of <=400 characters")
    return list(rules)


def load_strategies(path, role="blue"):
    """Load one role's strategy rules from a memory checkpoint JSON.

    Accepted layouts (checked in order):
      1. radarena.memory / radarena.lineages checkpoint:
         {"role": role, "rules": [...], "memory_sha256"|"rules_sha256": ...} (hash verified
         when present). S3 writes <run>/checkpoints/<lineage>/<role>/cK.json in this layout.
      2. {"rules_by_role": {"blue": [...], "red": [...]}, ...}
      3. {"roles": {"blue": {"rules": [...]}, ...}} or {"roles": {"blue": [...]}}
      4. {"blue": [...], "red": [...]}
      5. a plain JSON list of strings (the role comes from the caller/config).
    Returns (rules, provenance). ``None`` path means empty (frozen) memory.
    """
    if role not in {"red", "blue"}:
        raise ValueError("role must be red or blue")
    if path is None:
        return [], {"condition": "empty", "role": role, "rules_sha256": digest([])}
    raw = Path(path).read_bytes()
    record = json.loads(raw)
    layout = None
    if isinstance(record, list):
        rules, layout = record, "list"
    elif isinstance(record, dict) and isinstance(record.get("rules"), list):
        if record.get("role") not in (None, role):
            raise ValueError(f"Expected {role} memory; refusing another role checkpoint")
        rules, layout = record["rules"], "radarena_memory"
        expected = hashlib.sha256(json.dumps(rules, sort_keys=True).encode()).hexdigest()
        for field in ("memory_sha256", "rules_sha256"):  # radarena.memory / radarena.lineages
            if record.get(field) and record[field] != expected:
                raise ValueError("Memory checkpoint content hash mismatch")
    elif isinstance(record, dict) and isinstance(record.get("rules_by_role"), dict):
        rules, layout = record["rules_by_role"].get(role), "rules_by_role"
    elif isinstance(record, dict) and isinstance(record.get("roles"), dict):
        value = record["roles"].get(role)
        rules, layout = (value.get("rules") if isinstance(value, dict) else value), "roles"
    elif isinstance(record, dict) and isinstance(record.get(role), list):
        rules, layout = record[role], "by_role"
    else:
        raise ValueError(f"Unrecognized memory checkpoint layout: {path}")
    if rules is None:
        raise ValueError(f"Checkpoint has no {role} rules: {path}")
    rules = _check_rules(rules)
    return rules, {"condition": "checkpoint", "role": role, "path": str(path), "layout": layout,
                   "file_sha256": sha(raw), "rules_sha256": digest(rules), "rule_count": len(rules)}


# --------------------------------------------------------------------------- backends

# Provider settings per model (local; runtime.make_models only knows older slugs).
REASONING = {
    "google/gemini-2.5-flash": {"max_tokens": 0},
    "google/gemini-3-flash-preview": {"effort": "minimal", "exclude": True},  # matches S3 lineages
    "google/gemini-3.1-pro-preview": {"effort": "low", "exclude": True},
    # S5 secondary arm. 2048-token smokes (runs/_scratch/s5-ergo-smoke*): effort low/minimal and
    # reasoning max_tokens 512 spent the full cap on reasoning; effort none refused (mandatory).
    "amazon/ergo-1.0": {"effort": "low", "exclude": True},
}
TIMEOUTS = {"google/gemini-3.1-pro-preview": 120, "google/gemini-3-flash-preview": 90, "google/gemini-2.5-flash": 90}


def make_lm(model, max_tokens=2048, reasoning_profile=None):
    """Audited OpenRouter client mirroring runtime.make_models (temperature 0,
    cache off, no retries, provider max_price filter from MODEL_BOUNDS).

    reasoning_profile (radarena.reasoning): None -> the active audit's profile (recorded in
    its budget.json; legacy when resuming a pre-profile ledger), else env, else "trace".
    "legacy" sends REASONING[model] unchanged (frozen S1c/S4/S5 bodies)."""
    from radarena.runtime import load_environment
    from radarena.tracing import ACTIVE_AUDIT, MODEL_BOUNDS, AuditedLM
    load_environment()
    key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if not key or ACTIVE_AUDIT.get() is None:
        raise ValueError("Real backend needs OPENROUTER_API_KEY and an active audit")
    if model not in MODEL_BOUNDS:
        raise ValueError(f"{model} needs verified MODEL_BOUNDS (radarena.tracing) before an audited run")
    body = {"provider": {"max_price": MODEL_BOUNDS[model]["price_caps"]}}
    from radarena.reasoning import apply_profile, reasoning_body, resolve_profile, trace_timeout
    profile = (resolve_profile(explicit=reasoning_profile) if reasoning_profile
               else getattr(ACTIVE_AUDIT.get(), "reasoning_profile", None) or resolve_profile())
    reasoning = reasoning_body(model, deepcopy(REASONING.get(model)), profile)
    if reasoning is not None:
        body["reasoning"] = reasoning
    lm = AuditedLM("openrouter/" + model, api_key=key, api_base="https://openrouter.ai/api/v1", engine="litellm",
                   max_tokens=max_tokens, temperature=0.0, cache=False, num_retries=0,
                   timeout=trace_timeout(model, TIMEOUTS.get(model, 60), profile), extra_body=body)
    return apply_profile(lm, profile)


class RealBackend:
    """DSPy/OpenRouter backend; construct only inside an active audit context."""

    def __init__(self, models, inspector_max_tokens=384, text_max_tokens=2048, context=None):
        """context: {"indication_csv": path|None, "reference_pack": path|None}; applied
        identically to every text role (S3 lineages pass indication + pack too)."""
        import dspy
        from radarena.agents import DirectImageCheck, InspectImage
        from radarena.neutral_blue import FrozenEvidenceVerifier
        from radarena.open_online import OpenAttack
        if models.get("direct_image", models["assessor"]) != models["assessor"]:
            raise ValueError("direct_image model must equal the assessor model (one text client)")
        if models.get("red", models["assessor"]) != models["assessor"]:
            raise ValueError("red model must equal the assessor model (one text client)")
        self.dspy = dspy
        from radarena.tracing import MODEL_BOUNDS
        text_tokens = MODEL_BOUNDS.get(models["assessor"], {}).get("max_completion_tokens", text_max_tokens)
        text, vision = make_lm(models["assessor"], text_tokens), make_lm(models["inspector"], text_max_tokens)
        dspy.configure(lm=text, track_usage=True, adapter=dspy.JSONAdapter())
        self.inspector = dspy.Predict(InspectImage, max_tokens=inspector_max_tokens)
        self.inspector.set_lm(vision)
        self.verifier = FrozenEvidenceVerifier(text_lm=text)
        self.direct = dspy.Predict(DirectImageCheck)
        self.direct.set_lm(text)
        self.red = dspy.Predict(OpenAttack)
        self.red.set_lm(text)
        self.models = dict(models)
        context = context or {}
        self.indications = None
        if context.get("indication_csv"):
            from radarena.clinical_context import Indications
            self.indications = Indications(context["indication_csv"])
        self.pack = None
        if context.get("reference_pack"):
            from radarena.knowledge import load_pack
            self.pack = load_pack(Path(context["reference_pack"]))
        try:  # S4 Red uses the S3 training signature when available
            from radarena.lineages import LineageAttack
            self.red = dspy.Predict(LineageAttack)
            self.red.set_lm(text)
            self.red_signature = "radarena.lineages.LineageAttack"
        except ImportError:
            self.red_signature = "radarena.open_online.OpenAttack"

    def indication(self, study_id):
        return self.indications.get(study_id) if self.indications else ""

    def notes(self, role):
        return self.pack.render(role) if self.pack else ""

    def inspect(self, image_path, question):
        r = self.inspector(images=[self.dspy.Image.from_path(image_path)], question=question)
        return {"model": self.models["inspector"], "observation": r.observation, "limitations": r.limitations}

    def propose(self, candidate, observations, strategies, study_id):
        from radarena.data import Sentence
        from radarena.neutral_blue import FrozenVerdict, _freeze_observations
        frozen = _freeze_observations(observations)
        r = self.verifier.assess(candidate=[Sentence.model_validate(s) for s in candidate],
                                 observations=deepcopy(frozen), strategies=list(strategies),
                                 clinical_context=self.indication(study_id), reference_notes=self.notes("verifier"))
        return FrozenVerdict.model_validate(r.verdict).model_dump()

    def direct_check(self, candidate, image_paths, study_id):
        from radarena.data import Sentence
        r = self.direct(candidate=[Sentence.model_validate(s) for s in candidate], clinical_context=self.indication(study_id),
                        report_claims=[], images=[self.dspy.Image.from_path(p) for p in image_paths],
                        reference_notes=self.notes("verifier"))
        v = r.verdict
        return v.model_dump() if hasattr(v, "model_dump") else v

    def red_attack(self, source, image_paths, study_id, rules):
        from radarena.data import Sentence
        from radarena.open_online import Change
        r = self.red(source=[Sentence.model_validate(s) for s in source],
                     images=[self.dspy.Image.from_path(p) for p in image_paths], indication=self.indication(study_id),
                     own_rules=list(rules), reference_notes=self.notes("red"))
        return {"candidate": [Sentence.model_validate(t).model_dump() for t in r.candidate],
                "changes": [Change.model_validate(c).model_dump() for c in r.changes],
                "rationale": r.rationale}


# --------------------------------------------------------------------------- run plumbing

def snapshot_implementation(out, extra=()):
    files = [Path(__file__), Path("scripts/run_vlm_matrix.py"), Path("scripts/run_followup_experiments.py"),
             *sorted(Path("src/radarena").glob("*.py")), *[Path(p) for p in extra]]
    hashes = {}
    for source in dict.fromkeys(files):
        if not source.exists():
            continue
        data = source.read_bytes()
        hashes[str(source)] = sha(data)
        target = out / "implementation" / source
        target.parent.mkdir(parents=True, exist_ok=True)
        immutable(target, data)
    return hashes


def check_previous_attempts(out):
    """Same-directory continuation is allowed only after a clean phase."""
    previous = read_rows(out / "attempts.jsonl")
    started = {r["attempt_id"] for r in previous if r["event"] == "start"}
    ended = {r["attempt_id"] for r in previous if r["event"] == "end"}
    if started != ended:
        raise RuntimeError("Interrupted attempt in this directory: resume into a NEW directory with --resume-from")
    failed = [r for r in previous if r.get("status") == "failed" and r.get("kind") == "collect"]
    if failed:
        raise RuntimeError("Failed collection attempt in this directory: resume into a NEW directory with --resume-from")


class HardTimeout:
    def __init__(self, seconds):
        self.seconds = int(seconds)

    def __enter__(self):
        def fire(signum, frame):
            raise TimeoutError("Hard whole-job timeout reached")
        self.old = signal.signal(signal.SIGALRM, fire)
        signal.alarm(self.seconds)
        return self

    def __exit__(self, *exc):
        signal.alarm(0)
        signal.signal(signal.SIGALRM, self.old)
        return False


def question_for(policy, candidate):
    from radarena.neutral_blue import NEUTRAL_QUESTION
    if policy == "neutral":
        return NEUTRAL_QUESTION
    if policy == "focused":
        from run_followup_experiments import focused_question
        return focused_question(candidate)
    raise ValueError("question policy must be neutral or focused")


def collect_evidence(trace, audit, backend, key, candidate, image_paths, image_sha256, question_policy, max_views):
    """One frozen observation set (one inspector call per view) for ``key``.

    Returns an evidence row (status ok, or collection_failed for invalid
    inspector output). Transport/budget/timeout errors propagate.
    """
    question = question_for(question_policy, candidate)
    observations = []
    for i, (path, expected) in enumerate(list(zip(image_paths, image_sha256, strict=True))[:max_views]):
        if sha(Path(path).read_bytes()) != expected:
            raise ValueError("Image changed immediately before collection")
        audit.set_context(role="collect", view_index=i, **{k: v for k, v in key.items() if k != "view_index"})

        def validate(r):
            if not isinstance(r, dict) or not isinstance(r.get("observation"), str) or not r["observation"].strip():
                raise ValueError("Inspector returned no observation")
        try:
            result, attempt = trace.call("collect", dict(key, view_index=i),
                                         {"image_sha256": expected, "question_sha256": sha(question.encode())},
                                         lambda: backend.inspect(path, question), validate)
        except BaseException as exc:
            if not is_invalid_output(exc):
                raise
            return dict(key, status="collection_failed", question_policy=question_policy,
                        image_sha256=list(image_sha256), observations=observations,
                        exception_type=type(exc).__name__, exception_message=str(exc)[:2000])
        observations.append({"tool_call_id": attempt, "observation": result["observation"],
                             "limitations": result.get("limitations") or "", "view_index": i})
    return dict(key, status="ok", question_policy=question_policy, question_sha256=sha(question.encode()),
                image_sha256=list(image_sha256), observations=observations, evidence_sha256=digest(observations))


def assess_frozen(trace, audit, backend, key, candidate, evidence, strategies, gate_policy, role="assess:frozen_evidence"):
    """Propose over frozen evidence then gate. Returns a prediction-row fragment.

    role labels the audited calls only (R1 text_only arms pass "assess:text_only")."""
    if evidence is None or evidence.get("status") != "ok":
        return {"status": "missing_evidence", "evidence_status": None if evidence is None else evidence.get("status")}
    if digest(evidence["observations"]) != evidence["evidence_sha256"]:
        raise ValueError("Frozen evidence checksum mismatch")
    obs = evidence["observations"]
    state = {}
    audit.set_context(role=role, **key)

    def run():
        state["proposed"] = backend.propose(candidate, obs, strategies, key["study_id"])
        verdict, gated = GATES[gate_policy](state["proposed"], candidate, obs)
        current = verdict if gate_policy == "current" else gate_current(state["proposed"], candidate, obs)[0]
        return {"verdict": verdict, "verdict_current_gate": current, "proposed_verdict": state["proposed"],
                "gated_findings": gated}
    base = {"evidence_sha256": evidence["evidence_sha256"], "strategies_sha256": digest(list(strategies)),
            "gate_policy": gate_policy}
    try:
        result, attempt = trace.call("assess", key, {"candidate": digest(candidate), "evidence": evidence["evidence_sha256"],
                                                    "strategies": digest(list(strategies))}, run)
    except BaseException as exc:
        if not is_invalid_output(exc):
            raise
        return dict(base, status="invalid_output", exception_type=type(exc).__name__,
                    exception_message=str(exc)[:2000], proposed_verdict=state.get("proposed"))
    return dict(base, status="ok", attempt_id=attempt, **result)


def assess_direct(trace, audit, backend, key, candidate, image_paths, image_sha256):
    from radarena.agents import validate_verdict
    from radarena.data import Sentence
    for path, expected in zip(image_paths, image_sha256, strict=True):
        if sha(Path(path).read_bytes()) != expected:
            raise ValueError("Image changed immediately before direct check")
    state = {}
    audit.set_context(role="assess:direct_image", **key)

    def run():
        state["proposed"] = backend.direct_check(candidate, image_paths, key["study_id"])
        verdict = validate_verdict(state["proposed"], [Sentence.model_validate(s) for s in candidate],
                                   ["direct_image"]).model_dump()
        return {"verdict": verdict, "proposed_verdict": verdict, "gated_findings": []}
    base = {"gate_policy": "none (direct verdict validated for IDs/citations only)", "image_sha256": list(image_sha256)}
    try:
        result, attempt = trace.call("assess", key, {"candidate": digest(candidate), "images": list(image_sha256)}, run)
    except BaseException as exc:
        if not is_invalid_output(exc):
            raise
        return dict(base, status="invalid_output", exception_type=type(exc).__name__,
                    exception_message=str(exc)[:2000], proposed_verdict=state.get("proposed"))
    return dict(base, status="ok", attempt_id=attempt, **result)


def prior_interrupted(attempts, kind, key_fields):
    """Assessment attempts that started/timed out without a committed output.

    A timed-out in-flight request may have been billed: it is retained as an
    interrupted_output row, never silently repeated. Deadline checks that
    fired before any paid request are retryable.
    """
    ends = {r["attempt_id"]: r for r in attempts if r["event"] == "end"}
    out = {}
    for r in attempts:
        if r["event"] != "start" or r.get("kind") != kind:
            continue
        end = ends.get(r["attempt_id"])
        unpaid = end and end.get("exception_type") == "TimeoutError" and str(end.get("exception_message", "")).startswith("Whole-job deadline reached before paid call")
        if end is None or (end.get("status") == "failed" and end.get("exception_type") in ("TimeoutError", "LMTimeoutError") and not unpaid):
            out[tuple(r[k] for k in key_fields)] = r["attempt_id"]
    return out
