"""Local, sequential call audit with a conservative pre-request spending reserve."""

import hashlib
import json
import math
import os
import re
import time
from contextlib import contextmanager
from contextvars import ContextVar
from datetime import datetime, timezone
from pathlib import Path

import dspy

ACTIVE_AUDIT = ContextVar("radarena_audit", default=None)
PILOT_MODEL = "qwen/qwen3-vl-8b-instruct"
# Verified against OpenRouter's models endpoint for this pilot. Provider price
# filters below cap token prices and exclude additional per-image/request fees.
MAX_CONTEXT = 262144
PRICE_CAPS = {"prompt": 0.5, "completion": 1.0, "image": 0, "request": 0}
MODEL_BOUNDS = {
    # Verified Dec 5, 2026. Pro is approved only for byte-bounded TEXT requests;
    # image inspection stays in its independently bounded tool/model slot.
    "google/gemini-3.1-pro-preview": {"context_length": 1048576, "max_images": 0,
        "max_prompt_bytes": 32768, "prompt_overhead_tokens": 1024,
        "price_caps": {"prompt": 2.0, "completion": 12.0, "image": 0.001, "request": 0}},
    "qwen/qwen3-vl-30b-a3b-instruct": {"context_length": 262144, "max_images": 8,
        "price_caps": {"prompt": 0.3, "completion": 1.0, "image": 0, "request": 0}},
    "google/gemini-2.5-flash": {"context_length": 1048576, "max_images": 8,
                              "price_caps": {"prompt": 0.3, "completion": 2.5, "image": 0.001, "request": 0}},
    # Verified Dec 6, 2026 (OpenRouter /models): 1048576 context, $0.50/$3.00 per M
    # prompt/completion (reasoning billed as completion). Replaces retired 2.5 Flash for S3.
    "google/gemini-3-flash-preview": {"context_length": 1048576, "max_images": 8,
                              "price_caps": {"prompt": 0.5, "completion": 3.0, "image": 0.001, "request": 0}},
    # Verified Dec 6, 2026 (OpenRouter /models): text->text only, 1048576 context,
    # $1.00/$3.00 per M prompt/completion; supports the reasoning parameter.
    # S5 secondary assessor-model arm (frozen_blue_ergo) only; no images allowed.
    # Protocol amendment (coordinator, 2026-12-06): max_completion_tokens 8192 for this
    # model only (mandatory reasoning exhausted 2048); honoured by scripts/eval_common.py
    # prompt_reserve, whose reserve is computed from the requested (<= 8192) tokens.
    "amazon/ergo-1.0": {"context_length": 1048576, "max_images": 0, "max_completion_tokens": 8192,
                        "price_caps": {"prompt": 1.0, "completion": 3.0, "image": 0, "request": 0}},
    # Special-forces rapid probes (runs/_scratch/sf-*), verified Dec 6, 2026 against
    # OpenRouter /models/<slug>/endpoints. Caps = listed standard price (cheapest providers);
    # the provider max_price filter excludes pricier tiers. Image probes only, <=8 images.
    "qwen/qwen3-vl-235b-a22b-instruct": {"context_length": 128000, "max_images": 8,
        "price_caps": {"prompt": 0.21, "completion": 1.9, "image": 0, "request": 0}},
    "openai/gpt-6.1-terra": {"context_length": 1050000, "max_images": 8,
        "price_caps": {"prompt": 1.0, "completion": 5.0, "image": 0, "request": 0}},
    "google/gemini-3.5-flash": {"context_length": 1048576, "max_images": 8,
        "price_caps": {"prompt": 1.5, "completion": 9.0, "image": 0.0015, "request": 0}},
    "google/gemini-4-argon": {"context_length": 1048576, "max_images": 8,
        "price_caps": {"prompt": 4.0, "completion": 20.0, "image": 0.004, "request": 0}},
    PILOT_MODEL: {"context_length": MAX_CONTEXT, "price_caps": PRICE_CAPS},
    "google/gemma-3-27b-it": {"context_length": 131072,
                            "price_caps": {"prompt": 0.1, "completion": 0.2, "image": 0, "request": 0}},
}


def safe_value(value):
    """Keep inspectable text, redact secrets, and replace inline pixels with hashes."""
    if isinstance(value, type):
        return safe_value(value.model_json_schema()) if hasattr(value, "model_json_schema") else value.__name__
    if hasattr(value, "model_dump"):
        value = value.model_dump(mode="json")
    if isinstance(value, dict):
        return {str(k): ("[REDACTED]" if any(s in str(k).lower() for s in
                ["api_key", "authorization", "password", "secret"]) else safe_value(v))
                for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [safe_value(v) for v in value]
    if isinstance(value, str):
        key = os.getenv("OPENROUTER_API_KEY", "")
        if key:
            value = value.replace(key, "[REDACTED]")
        value = re.sub(r"sk-or-v1-[A-Za-z0-9_-]+", "[REDACTED]", value)
        return re.sub(r"data:image/[^\s\"']+", lambda m:
            f"[inline image omitted; sha256={hashlib.sha256(m[0].encode()).hexdigest()}; chars={len(m[0])}]", value)
    if value is None or isinstance(value, (bool, int, float)):
        return value
    return safe_value(str(value))


class AuditSession:
    def __init__(self, directory, max_cost_usd=0.5, max_calls=80, *, reasoning_profile=None):
        if not math.isfinite(max_cost_usd) or not 0 < max_cost_usd <= 1:
            raise ValueError("Pilot budget must be greater than zero and at most $1")
        if not 1 <= max_calls <= 100:
            raise ValueError("Pilot max-calls must be 1-100")
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        self.path = self.directory / "calls.jsonl"
        self.max_cost_usd, self.max_calls = max_cost_usd, max_calls
        self.context = {}
        starts, ends = {}, {}
        if self.path.exists():
            for line in self.path.read_text().splitlines():
                r = json.loads(line)
                (starts if r["event"] == "start" else ends)[r["call_number"]] = r
        self.calls = len(starts)
        # Unknown/failed/interrupted charges retain the full reserve, including on resume.
        self.accounted_cost = sum(ends[n]["accounted_cost_usd"] if n in ends
                                  else r["reserved_cost_usd"] for n, r in starts.items())
        # Reasoning profile (radarena.reasoning): explicit, else recorded in budget.json, else
        # legacy for a ledger that already had calls (pre-profile run), else env/default trace.
        from .reasoning import ledger_profile, resolve_profile
        self.reasoning_profile = (resolve_profile(explicit=reasoning_profile) if reasoning_profile
                                  else ledger_profile(self.directory / "budget.json", resumed=self.calls > 0))
        self._write_ledger()

    def set_context(self, **context):
        self.context = context

    def _append(self, record):
        record = safe_value(record)
        with self.path.open("a") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
        with (self.directory / "trace.md").open("a") as f:
            f.write(f"\n## Call {record['call_number']} - {record['event']}\n\n```json\n")
            f.write(json.dumps(record, ensure_ascii=False, indent=2) + "\n```\n")

    def _write_ledger(self):
        (self.directory / "budget.json").write_text(json.dumps({
            "max_cost_usd": self.max_cost_usd, "max_calls": self.max_calls,
            "started_calls": self.calls, "accounted_cost_usd": self.accounted_cost,
            "unknown_cost_policy": "retain full conservative request reserve",
            "verified_model_bounds": MODEL_BOUNDS,
            "scope": "sequential audited approved-model calls; excludes unrelated account usage and credit-purchase fees",
            "reasoning_profile": getattr(self, "reasoning_profile", None),
        }, indent=2) + "\n")

    def invoke(self, lm, invoke, prompt=None, messages=None, **kwargs):
        slug = lm.model.removeprefix("openrouter/")
        tokens = kwargs.get("max_tokens", lm.kwargs.get("max_tokens", 2048))
        from .reasoning import completion_limit, reasoning_meta
        if slug not in MODEL_BOUNDS or not 1 <= tokens <= completion_limit(lm, 2048) or kwargs.get("n", 1) != 1:
            raise ValueError("Audited pilot supports only approved models, n=1 and max_tokens<=2048")
        if "extra_body" in kwargs:
            raise ValueError("Cannot override provider price filters during an audited pilot")
        bound = MODEL_BOUNDS[slug]
        caps = bound["price_caps"]
        def image_count(value):
            if isinstance(value, dict):
                return int(value.get("type") in {"image_url", "input_image"}) + sum(image_count(v) for v in value.values())
            if isinstance(value, (list, tuple)):
                return sum(image_count(v) for v in value)
            return 0
        if image_count(messages) > bound.get("max_images", 1000):
            raise ValueError("Request exceeds the approved image-count bound")
        reserve_tokens = bound["context_length"]
        if "max_prompt_bytes" in bound:
            # ASCII JSON expands Unicode and includes schemas/kwargs. One token
            # per byte plus a framing allowance is deliberately conservative.
            payload = safe_value({"prompt": prompt, "messages": messages,
                                  "settings": {**lm.kwargs, **kwargs}})
            serialized = json.dumps(payload, ensure_ascii=True)
            if "data:image/" in str(messages) or "[inline image omitted;" in serialized:
                raise ValueError("Byte-bounded Pro profile accepts text only")
            if len(serialized.encode("utf-8")) > bound["max_prompt_bytes"]:
                raise ValueError("Request exceeds the approved prompt-byte bound")
            reserve_tokens = bound["max_prompt_bytes"] + bound["prompt_overhead_tokens"]
        reserve = (reserve_tokens * caps["prompt"] + tokens * caps["completion"]) / 1e6
        reserve += bound.get("max_images", 0) * caps.get("image", 0)
        if self.calls >= self.max_calls or self.accounted_cost + reserve > self.max_cost_usd:
            raise RuntimeError("Pilot spending/call guard stopped before another model request")
        self.calls += 1
        number, before, start = self.calls, len(lm.history), time.monotonic()
        self.accounted_cost += reserve
        self._append({"event": "start", "call_number": number,
                      "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                      "context": self.context, "model": lm.model,
                      "reserved_cost_usd": reserve,
                      "reasoning_profile": getattr(lm, "reasoning_profile", None),
                      "inputs": {"prompt": prompt, "messages": messages, "kwargs": kwargs},
                      "generation_settings": {k: v for k, v in lm.kwargs.items() if not k.startswith("api_")}})
        self._write_ledger()
        outputs, error, error_message = None, None, None
        try:
            outputs = invoke(prompt, messages=messages, **kwargs)
            return outputs
        except Exception as exc:
            error = type(exc).__name__
            error_message = str(exc)
            raise
        finally:
            history = lm.history[before:]
            costs = [h.get("cost") for h in history]
            known = bool(costs) and all(isinstance(c, (int, float)) and math.isfinite(c) and c >= 0 for c in costs)
            charge = sum(costs) if known else reserve
            self.accounted_cost += charge - reserve
            self._append({"event": "end", "call_number": number, "context": self.context,
                          "elapsed_seconds": round(time.monotonic()-start, 3),
                          "outputs": outputs, "exception_type": error,
                          "exception_message": error_message,
                          "accounted_cost_usd": charge, "cost_known": known,
                          "reasoning": reasoning_meta(lm, history),
                          "history": [{k: h.get(k) for k in ["model", "response_model", "usage", "cost", "outputs", "uuid", "timestamp"]} for h in history]})
            self._write_ledger()


class AuditedLM(dspy.LM):
    def __call__(self, prompt=None, *, messages=None, **kwargs):
        audit = ACTIVE_AUDIT.get()
        if audit is None:
            raise RuntimeError("Audited model requires its active budget session")
        from .reasoning import trace_token_floor
        floor = trace_token_floor(self)   # only LMs tagged reasoning_profile="trace"
        if floor and kwargs.get("max_tokens", self.kwargs.get("max_tokens") or 0) < floor:
            kwargs["max_tokens"] = floor
        return audit.invoke(self, super().__call__, prompt, messages=messages, **kwargs)

    async def acall(self, *args, **kwargs):
        raise RuntimeError("Pilot audit supports sequential synchronous calls only")


@contextmanager
def audit_context(session):
    token = ACTIVE_AUDIT.set(session)
    try:
        yield session
    finally:
        ACTIVE_AUDIT.reset(token)
