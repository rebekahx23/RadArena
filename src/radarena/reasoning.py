"""Reasoning profiles: which provider `reasoning` body each model gets, and how much room.

Two profiles (plus the earlier opt-in, kept for compatibility):

* ``trace`` (default for NEW runs): every reasoning-capable model gets ``exclude: false``
  at the lowest effort that actually returns reasoning text, and a completion floor
  (``TRACE_MIN_TOKENS``) so reasoning cannot crowd out the answer. Non-reasoning models
  (Qwen3-VL instruct, Gemma 3, the Modal models) are sent exactly what they were sent before.
* ``legacy``: each call site's old request body, byte for byte (frozen S1c/S3/S3b/S4/S5/R1/R2
  protocol). Nothing else changes either: no token floor, no new guard limits.
* ``capture``: the earlier opt-in (``capture_reasoning`` / ``RADARENA_CAPTURE_REASONING=1``):
  legacy body with ``exclude: true`` flipped to false and nothing else.

Selection, first match wins (``resolve_profile``):
  1. an explicit argument;
  2. config key ``reasoning_profile`` ("trace" | "legacy" | "capture");
  3. the old config key ``capture_reasoning`` (true -> capture, false -> legacy);
  4. the profile recorded by the run being resumed (a ledger/config written by this code);
  5. env ``RADARENA_REASONING_PROFILE``; then the old env ``RADARENA_CAPTURE_REASONING=1``;
  6. resuming a run that has no recorded profile -> ``legacy`` (it predates profiles);
  7. otherwise ``trace``.

This module is pure (no network, no .env).
"""
from __future__ import annotations

import json
import os
from pathlib import Path

PROFILES = ("trace", "legacy", "capture")
DEFAULT_PROFILE = "trace"
CONFIG_KEY = "reasoning_profile"
ENV = "RADARENA_REASONING_PROFILE"
LEGACY_ENV = "RADARENA_CAPTURE_REASONING"

# Vendor inventory (OpenRouter /api/v1/models, fetched 2026-12-06; forms confirmed by the
# trace smoke where marked). "form": what OpenRouter returns in message.reasoning /
# reasoning_details when exclude is false.
MODELS = {
    # ---- Google (OpenRouter)
    "google/gemini-3-flash-preview": {"vendor": "Google", "reasons": True, "mandatory": False,
        "efforts": ["minimal", "low", "medium", "high", "none"],
        "form": "thought summaries (reasoning.text, ~250-300 chars) + reasoning.encrypted",
        # Smoke 2026-12-06 (study 1552): minimal and low returned 0 reasoning tokens; medium returned
        # summary text in 4 of 5 calls (150-310 reasoning tokens), high costs more for similar summaries.
        "trace": {"effort": "medium", "exclude": False}},
    "google/gemini-3.5-flash": {"vendor": "Google", "reasons": True, "mandatory": True,
        "efforts": ["minimal", "low", "medium", "high"],
        "form": "thought summaries (reasoning.text) + reasoning.encrypted",
        "trace": {"effort": "low", "exclude": False}},        # smoke: low returned text 3/3
    "google/gemini-3.1-pro-preview": {"vendor": "Google", "reasons": True, "mandatory": True,
        "efforts": ["low", "medium", "high"], "form": "thought summaries (reasoning.text) + reasoning.encrypted",
        "trace": {"effort": "medium", "exclude": False}},     # smoke: low = encrypted only, medium = text
    "google/gemini-4-argon": {"vendor": "Google", "reasons": True, "mandatory": True,
        "efforts": ["low", "medium", "high"], "form": "thought summaries (reasoning.text) + reasoning.encrypted",
        # smoke: low and medium used 0 reasoning tokens; only high reasoned (2008 tokens, ~10x cost)
        "trace": {"effort": "high", "exclude": False}},
    "google/gemini-2.5-flash": {"vendor": "Google", "reasons": True, "mandatory": False,
        "efforts": None, "form": "retired on OpenRouter (HTTP 404 since 2026-12-06)",
        "trace": {"effort": "low", "exclude": False}},
    "google/gemma-3-27b-it": {"vendor": "Google", "reasons": False,
        "sibling": "google/gemma-4-31b-it / gemma-4-26b-a4b-it (reasoning-capable, not approved)"},
    # ---- OpenAI
    "openai/gpt-6.1-terra": {"vendor": "OpenAI", "reasons": True, "mandatory": False,
        "efforts": ["none", "low", "medium", "high", "xhigh", "max"],
        "form": "reasoning.summary + reasoning.encrypted (no raw text)",
        "trace": {"effort": "medium", "exclude": False}},     # smoke: low = 0 reasoning tokens, medium = summary
    # ---- Amazon
    "amazon/ergo-1.0": {"vendor": "Amazon", "reasons": True, "mandatory": True,
        "efforts": None, "form": "full reasoning text (reasoning.text)",
        "trace": {"effort": "low", "exclude": False}},        # mandatory reasoning; low already returns ~2k chars
    # ---- Qwen (no reasoning parameter on OpenRouter; no qwen3-vl thinking variant listed)
    "qwen/qwen3-vl-8b-instruct": {"vendor": "Qwen", "reasons": False,
        "sibling": "none on OpenRouter (qwen3-vl-*-thinking not listed); newer qwen3.5/3.6 VL models reason"},
    "qwen/qwen3-vl-30b-a3b-instruct": {"vendor": "Qwen", "reasons": False,
        "sibling": "none on OpenRouter (qwen3-vl-30b-a3b-thinking not listed); qwen/qwen3.6-35b-a3b reasons"},
    "qwen/qwen3-vl-235b-a22b-instruct": {"vendor": "Qwen", "reasons": False,
        "sibling": "none on OpenRouter (qwen3-vl-235b-a22b-thinking not listed)"},
}
# Modal-hosted models are called through our own endpoints (deploy/*_modal.py), not
# OpenRouter; none has a reasoning mode, so traces mark them "model_does_not_reason".
MODAL_MODELS = ("google/medgemma-2-E4B-it", "google/medgemma-2-26B-A4B-it", "microsoft/maira-2",
                "StanfordAIMI/CheXagent-2-3b", "lingshu-medical-mllm/Lingshu-7B", "Qwen/Qwen2.5-VL-32B-Instruct")

# Completion floor under ``trace`` (reasoning shares max_tokens). Ergo: 2048 returned empty
# answers and 384 truncated (runs/_scratch/s5-ergo-smoke*), 8192 completed; Gemini/GPT get
# the same floor so a low-effort trace cannot truncate the JSON answer.
TRACE_MIN_TOKENS = {slug: 8192 for slug, m in MODELS.items() if m.get("reasons")}


def model_reasons(model) -> bool | None:
    """True / False when known, None for an unknown slug."""
    slug = str(model or "").removeprefix("openrouter/")
    if slug in MODELS:
        return bool(MODELS[slug].get("reasons"))
    if slug in MODAL_MODELS:
        return False
    return None


def _check(profile):
    if profile not in PROFILES:
        raise ValueError(f"reasoning profile must be one of {PROFILES}, got {profile!r}")
    return profile


def env_profile():
    value = os.getenv(ENV, "").strip().lower()
    if value:
        return _check(value)
    if os.getenv(LEGACY_ENV, "").strip().lower() in ("1", "true", "yes"):
        return "capture"
    return None


def resolve_profile(config=None, *, explicit=None, recorded=None, resume=False) -> str:
    """See module docstring for the order. ``recorded``: profile stored by the run being
    resumed (None if the run predates profiles); ``resume``: this opens an existing run."""
    if explicit:
        return _check(explicit)
    if isinstance(config, dict):
        if config.get(CONFIG_KEY):
            return _check(config[CONFIG_KEY])
        if "capture_reasoning" in config:
            return "capture" if config["capture_reasoning"] else "legacy"
    if recorded:
        return _check(recorded)
    env = env_profile()
    if env:
        return env
    return "legacy" if resume else DEFAULT_PROFILE


def ledger_profile(budget_path, *, resumed, config=None) -> str:
    """Profile for an audit ledger directory: the one recorded in its budget.json, else
    legacy if the ledger already had calls (pre-profile run), else env/default."""
    recorded = None
    path = Path(budget_path)
    if path.exists():
        try:
            recorded = json.loads(path.read_text()).get(CONFIG_KEY)
        except (ValueError, OSError):
            recorded = None
    return resolve_profile(config, recorded=recorded, resume=resumed)


def reasoning_body(model, legacy_body, profile):
    """Provider `reasoning` body for ``model`` under ``profile``. ``legacy_body`` is exactly
    what the call site sent before profiles existed (None = no reasoning key)."""
    profile = _check(profile)
    slug = str(model).removeprefix("openrouter/")
    if profile == "legacy":
        return legacy_body
    if profile == "capture":
        if isinstance(legacy_body, dict) and legacy_body.get("exclude"):
            return dict(legacy_body, exclude=False)
        return legacy_body
    spec = MODELS.get(slug) or {}
    if spec.get("reasons") and spec.get("trace"):
        return dict(spec["trace"])
    return legacy_body


def trace_timeout(model, legacy_seconds, profile) -> int:
    """Client timeout: legacy value, raised to 180 s for a reasoning model under trace."""
    if profile == "trace" and model_reasons(model):
        return max(legacy_seconds, 180)
    return legacy_seconds


def apply_profile(lm, profile):
    """Tag an LM with its profile (read by tracing.AuditedLM / the budget guards)."""
    lm.reasoning_profile = profile
    return lm


def trace_token_floor(lm) -> int | None:
    """Completion floor for a ``trace`` LM whose request returns reasoning; else None."""
    if getattr(lm, "reasoning_profile", None) != "trace":
        return None
    body = (getattr(lm, "kwargs", {}) or {}).get("extra_body") or {}
    request = body.get("reasoning")
    if not isinstance(request, dict) or request.get("exclude") or request.get("max_tokens") == 0 \
            or request.get("effort") == "none":
        return None
    return TRACE_MIN_TOKENS.get(str(getattr(lm, "model", "")).removeprefix("openrouter/"))


def completion_limit(lm, default) -> int:
    """Budget-guard completion bound: ``default`` unless a trace floor needs more."""
    floor = trace_token_floor(lm)
    return max(default, floor) if floor else default


def _get(obj, key):
    if obj is None:
        return None
    if isinstance(obj, dict):
        return obj.get(key)
    return getattr(obj, key, None)


def reasoning_meta(lm, history) -> dict:
    """Compact reasoning record for an audit 'end' event (text itself is in outputs)."""
    body = (getattr(lm, "kwargs", {}) or {}).get("extra_body") or {}
    request = body.get("reasoning")
    tokens, chars, types = 0, 0, []
    saw_usage = False
    for h in history or []:
        usage = h.get("usage") or {}
        details = usage.get("completion_tokens_details") or {}
        if isinstance(details, dict) and details.get("reasoning_tokens") is not None:
            saw_usage = True
            tokens += details.get("reasoning_tokens") or 0
        for out in h.get("outputs") or []:
            if isinstance(out, dict) and out.get("reasoning_content"):
                chars += len(str(out["reasoning_content"]))
        response = h.get("response")
        for choice in (_get(response, "choices") or []):
            message = _get(choice, "message")
            details_list = _get(message, "reasoning_details")
            psf = _get(message, "provider_specific_fields") or {}
            if not details_list and isinstance(psf, dict):
                details_list = psf.get("reasoning_details")
            for d in details_list or []:
                t = _get(d, "type")
                if t and t not in types:
                    types.append(t)
    reasons = model_reasons(getattr(lm, "model", ""))
    if chars:
        status = "captured"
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
    return {"profile": getattr(lm, "reasoning_profile", None), "request": request,
            "effort": request.get("effort") if isinstance(request, dict) else None,
            "status": status, "tokens": tokens if saw_usage else None, "text_chars": chars,
            "detail_types": types}
