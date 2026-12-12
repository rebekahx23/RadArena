"""Optional Blue-only medical image tool; Modal is imported only on actual use."""

import base64
import hashlib
import json
import re
import time
from pathlib import Path

import dspy

MODEL_ID = "google/medgemma-2-E4B-it"
APP_NAME = "radarena-medgemma2"


class ModalImageTool(dspy.Module):
    """Only pixels and a focused question cross the remote tool boundary.

    max_calls counts attempts, including failed calls. This is a request limit,
    NOT a USD cap: Modal bills startup and idle GPU time as well as inference.
    """

    def __init__(self, revision, trace_path, max_calls=12, *, transport=None):
        super().__init__()
        if not re.fullmatch(r"[0-9a-f]{40}", revision):
            raise ValueError("Pin MedGemma to a full 40-character Hugging Face commit SHA")
        if not 1 <= max_calls <= 100:
            raise ValueError("MedGemma max_calls must be 1-100")
        self.revision, self.max_calls = revision, max_calls
        self.trace_path = Path(trace_path)
        self.calls = 0
        if self.trace_path.exists():
            self.calls = sum(json.loads(s)["event"] == "start"
                             for s in self.trace_path.read_text().splitlines() if s.strip())
        self.transport = transport

    def _log(self, record):
        self.trace_path.parent.mkdir(parents=True, exist_ok=True)
        with self.trace_path.open("a") as stream:
            stream.write(json.dumps(record, ensure_ascii=False) + "\n")

    def forward(self, images, question):
        if not isinstance(question, str) or not question.strip() or len(question) > 4000:
            raise ValueError("Image question must contain 1-4000 characters")
        if not 1 <= len(images) <= 2:
            raise ValueError("MedGemma pilot supports one or two views per tool call")
        payload = []
        for image in images:
            url = image.url
            if not url.startswith("data:image/") or ";base64," not in url:
                raise ValueError("MedGemma accepts inline image bytes only, never remote URLs")
            raw = base64.b64decode(url.split(",", 1)[1], validate=True)
            if not raw or len(raw) > 12 * 1024 * 1024:
                raise ValueError("Image must contain at most 12 MiB")
            payload.append(raw)
        if self.calls >= self.max_calls:
            raise RuntimeError("MedGemma request guard stopped before another remote call")
        self.calls += 1
        number, start = self.calls, time.monotonic()
        self._log({"event": "start", "call_number": number, "model": MODEL_ID,
                   "revision": self.revision, "question": question,
                   "image_sha256": [hashlib.sha256(b).hexdigest() for b in payload],
                   "max_new_tokens": 512, "cost_usd": None})
        try:
            if self.transport is None:
                import modal
                worker = modal.Cls.from_name(APP_NAME, "MedGemma2")(revision=self.revision)
                self.transport = worker.inspect.remote
            result = self.transport(images=payload, question=question, max_new_tokens=512)
            if result.get("model") != MODEL_ID or result.get("revision") != self.revision:
                raise ValueError("Remote model identity does not match the pinned experiment")
            if not isinstance(result.get("observation"), str) or not result["observation"].strip():
                raise ValueError("MedGemma returned no final observation")
            if not isinstance(result.get("limitations"), str) or not result["limitations"].strip():
                raise ValueError("MedGemma response needs explicit limitations")
            self._log({"event": "end", "call_number": number, "status": "ok",
                       "elapsed_seconds": round(time.monotonic() - start, 3),
                       "result": result, "cost_usd": None})
            limitations = result["limitations"]
            if result.get("output_cap_reached"):
                limitations += " Output token cap reached; the observation may be truncated."
            return dspy.Prediction(observation=result["observation"], limitations=limitations)
        except Exception as exc:
            # Do not log exception messages: provider errors can contain credentials.
            self._log({"event": "end", "call_number": number, "status": "failed",
                       "elapsed_seconds": round(time.monotonic() - start, 3),
                       "exception_type": type(exc).__name__, "cost_usd": None})
            raise
