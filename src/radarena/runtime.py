"""Local model configuration, credentials, and response caches."""

import os
from pathlib import Path

import dspy
from dotenv import load_dotenv


def load_environment():
    load_dotenv(Path.cwd() / ".env", override=False)


def model_config() -> dict:
    return {
        "text": os.getenv("RADARENA_TEXT_MODEL", "qwen/qwen3-vl-8b-instruct"),
        "vision": os.getenv("RADARENA_VISION_MODEL", "qwen/qwen3-vl-8b-instruct"),
        "max_tokens": int(os.getenv("RADARENA_MAX_TOKENS", "2048")),
    }


def make_models(*, cache=True):
    load_environment()
    key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if not key:
        raise ValueError("Set OPENROUTER_API_KEY in this project's .env or shell environment.")
    config = model_config()
    dspy.configure_cache(disk_cache_dir=str(Path(".cache/dspy").resolve()))
    from .tracing import ACTIVE_AUDIT, AuditedLM, MODEL_BOUNDS
    audited = ACTIVE_AUDIT.get() is not None
    kwargs = dict(api_key=key, api_base="https://openrouter.ai/api/v1",
                  engine="litellm", max_tokens=config["max_tokens"],
                  temperature=0.0, cache=cache, num_retries=0 if audited else 1)
    cls = AuditedLM if audited else dspy.LM
    from .reasoning import apply_profile, reasoning_body, resolve_profile
    # Reasoning profile: the active audit's (recorded / resume-aware), else env/default.
    profile = getattr(ACTIVE_AUDIT.get(), "reasoning_profile", None) or resolve_profile()
    models = []
    for role in ("text", "vision"):
        role_kwargs = dict(kwargs)
        if audited:
            if config[role] not in MODEL_BOUNDS:
                raise ValueError("Model needs verified context/price bounds before an audited pilot")
            body = {"provider": {"max_price": MODEL_BOUNDS[config[role]]["price_caps"]}}
            legacy = None
            if config[role] == "google/gemini-2.5-flash":
                legacy = {"max_tokens": 0}
            if config[role] == "google/gemini-3.1-pro-preview":
                legacy = {"effort": "low", "exclude": True}
            reasoning = reasoning_body(config[role], legacy, profile)
            if reasoning is not None:
                body["reasoning"] = reasoning
            role_kwargs.update(extra_body=body, timeout=120 if config[role] == "google/gemini-3.1-pro-preview"
                               else 90 if config[role] == "google/gemini-2.5-flash" else 60)
        lm = cls(f"openrouter/{config[role]}", **role_kwargs)
        models.append(apply_profile(lm, profile) if audited else lm)
    dspy.configure(lm=models[0], track_usage=True, adapter=dspy.JSONAdapter())
    return models


def make_judge_model(model="google/gemini-2.5-flash", *, cache=True, capture_reasoning=None,
                     reasoning_profile=None):
    """Fresh judge client; never reuses either contestant's conversational context.

    Reasoning (radarena.reasoning): ``reasoning_profile`` "trace" | "legacy" | "capture".
    None -> capture_reasoning if given (True: capture, False: legacy), else the active
    audit's profile (recorded / resume-aware), else env RADARENA_REASONING_PROFILE, else
    "trace". "legacy" sends the exact pre-profile body; "trace" returns reasoning text at
    the lowest effort that produces it and lifts the completion floor at call time."""
    from .tracing import ACTIVE_AUDIT, AuditedLM, MODEL_BOUNDS
    load_environment()
    key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if not key or ACTIVE_AUDIT.get() is None or model not in MODEL_BOUNDS:
        raise ValueError("Judge requires a configured key, active audit budget and approved model")
    dspy.configure_cache(disk_cache_dir=str(Path(".cache/dspy").resolve()))
    body = {"provider": {"max_price": MODEL_BOUNDS[model]["price_caps"]}}
    legacy = None
    if model == "google/gemini-2.5-flash":
        legacy = {"max_tokens": 0}
    if model == "google/gemini-3-flash-preview":
        # Gemini 3 cannot fully disable thinking; minimal effort, excluded from output.
        legacy = {"effort": "minimal", "exclude": True}
    from .reasoning import apply_profile, reasoning_body, resolve_profile, trace_timeout
    if reasoning_profile:
        profile = resolve_profile(explicit=reasoning_profile)
    elif capture_reasoning is not None:
        profile = "capture" if capture_reasoning else "legacy"
    else:
        profile = getattr(ACTIVE_AUDIT.get(), "reasoning_profile", None) or resolve_profile()
    reasoning = reasoning_body(model, legacy, profile)
    if reasoning is not None:
        body["reasoning"] = reasoning
    lm = AuditedLM("openrouter/"+model, api_key=key, api_base="https://openrouter.ai/api/v1",
                   engine="litellm", max_tokens=2048, temperature=0, cache=cache,
                   num_retries=0, timeout=trace_timeout(model, 90, profile), extra_body=body)
    return apply_profile(lm, profile)
