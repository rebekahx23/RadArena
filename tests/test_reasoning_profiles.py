"""Reasoning profiles (radarena.reasoning): selection, legacy byte-identity, resume -> legacy,
trace token floor, and reasoning stored in audit + trajectories. No network."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import dspy
import pytest

from radarena import reasoning as R
from radarena import trajectory as T

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

FLASH, ERGO, QWEN, GEMMA = ("google/gemini-3-flash-preview", "amazon/ergo-1.0",
                            "qwen/qwen3-vl-30b-a3b-instruct", "google/gemma-3-27b-it")
# Exact request bodies the pre-profile code sent (copied from frozen S1c/S3/S4/S5/R1 audits).
OLD_BODIES = {
    FLASH: '{"provider": {"max_price": {"prompt": 0.5, "completion": 3.0, "image": 0.001, "request": 0}}, "reasoning": {"effort": "minimal", "exclude": true}}',
    ERGO: '{"provider": {"max_price": {"prompt": 1.0, "completion": 3.0, "image": 0, "request": 0}}, "reasoning": {"effort": "low", "exclude": true}}',
    QWEN: '{"provider": {"max_price": {"prompt": 0.3, "completion": 1.0, "image": 0, "request": 0}}}',
    GEMMA: '{"provider": {"max_price": {"prompt": 0.1, "completion": 0.2, "image": 0, "request": 0}}}',
}


@pytest.fixture
def env(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)   # no .env here
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key-not-real")
    monkeypatch.delenv(R.ENV, raising=False)
    monkeypatch.delenv(R.LEGACY_ENV, raising=False)
    return tmp_path


# ---------------------------------------------------------------- selection

def test_profile_selection_order(monkeypatch):
    monkeypatch.delenv(R.ENV, raising=False)
    monkeypatch.delenv(R.LEGACY_ENV, raising=False)
    assert R.resolve_profile() == "trace" and R.resolve_profile({}) == "trace"
    assert R.resolve_profile(resume=True) == "legacy"                       # pre-profile run resumed
    assert R.resolve_profile(recorded="trace", resume=True) == "trace"      # resume inherits record
    assert R.resolve_profile({"reasoning_profile": "legacy"}, recorded="trace") == "legacy"
    assert R.resolve_profile({"capture_reasoning": True}) == "capture"
    assert R.resolve_profile({"capture_reasoning": False}) == "legacy"
    assert R.resolve_profile({"reasoning_profile": "legacy"}, explicit="trace") == "trace"
    monkeypatch.setenv(R.ENV, "legacy")
    assert R.resolve_profile() == "legacy" and R.resolve_profile({"reasoning_profile": "trace"}) == "trace"
    monkeypatch.setenv(R.ENV, "")
    monkeypatch.setenv(R.LEGACY_ENV, "1")
    assert R.resolve_profile() == "capture"
    with pytest.raises(ValueError):
        R.resolve_profile(explicit="loud")


def test_reasoning_body_per_profile():
    old = {"effort": "minimal", "exclude": True}
    assert R.reasoning_body(FLASH, old, "legacy") is old
    assert R.reasoning_body(FLASH, old, "capture") == {"effort": "minimal", "exclude": False}
    assert R.reasoning_body(FLASH, old, "trace") == {"effort": "medium", "exclude": False}
    assert R.reasoning_body(ERGO, {"effort": "low", "exclude": True}, "trace") == {"effort": "low", "exclude": False}
    for slug in (QWEN, GEMMA, "qwen/qwen3-vl-8b-instruct"):    # non-reasoning: untouched in every profile
        assert all(R.reasoning_body(slug, None, p) is None for p in R.PROFILES)
    assert R.model_reasons("microsoft/maira-2") is False and R.model_reasons("x/unknown") is None


# ---------------------------------------------------------------- legacy byte identity

def test_legacy_bodies_byte_identical(env):
    from eval_common import make_lm
    from radarena.runtime import make_judge_model
    from radarena.tracing import AuditSession, audit_context
    with audit_context(AuditSession(env / "a", 0.1, 5, reasoning_profile="legacy")):
        for slug in (FLASH, QWEN, GEMMA):
            lm = make_judge_model(slug, cache=False)
            assert json.dumps(lm.kwargs["extra_body"]) == OLD_BODIES[slug] and lm.kwargs["timeout"] == 90
        for slug in (FLASH, ERGO, QWEN):
            lm = make_lm(slug, 8192 if slug == ERGO else 2048)
            assert json.dumps(lm.kwargs["extra_body"]) == OLD_BODIES[slug]
        assert make_lm(ERGO, 8192).kwargs["timeout"] == 60 and make_lm(FLASH).kwargs["timeout"] == 90
        assert R.trace_token_floor(make_judge_model(FLASH, cache=False)) is None   # legacy: no floor


def _frozen_bodies(run, pattern):
    seen = set()
    for path in sorted((ROOT / "runs" / run).glob(pattern))[:40]:
        for line in path.read_text().splitlines():
            r = json.loads(line)
            if r["event"] == "start":
                g = r["generation_settings"]
                seen.add((r["model"].removeprefix("openrouter/"), json.dumps(g.get("extra_body")), g.get("max_tokens"), g.get("timeout")))
    return seen


@pytest.mark.parametrize("run,pattern,factory", [
    ("s3-lineages-2026-12-06", "audit/*/*/calls.jsonl", "judge"),
    ("s3b-family-assigned-2026-12-06", "audit/*/*/calls.jsonl", "judge"),
    ("s4-crossplay-2026-12-06", "openrouter_audit/segment-*/calls.jsonl", "eval"),
    ("s5-heldout-eval-2026-12-06", "openrouter_audit/segment-*/calls.jsonl", "eval"),
    ("s5-heldout-eval-2026-12-06-ergo", "openrouter_audit/segment-*/calls.jsonl", "eval"),
    ("s1c-image-swap-2026-12-06", "openrouter_audit/segment-*/calls.jsonl", "eval"),
    ("r1-text-only-blue-2026-12-06", "openrouter_audit/segment-*/calls.jsonl", "eval"),
])
def test_legacy_reproduces_frozen_run_requests(env, run, pattern, factory):
    seen = _frozen_bodies(run, pattern)
    if not seen:
        pytest.skip(f"{run} not present")
    from eval_common import make_lm
    from radarena.runtime import make_judge_model
    from radarena.tracing import AuditSession, audit_context
    with audit_context(AuditSession(env / "a", 0.1, 5, reasoning_profile="legacy")):
        for slug, body, max_tokens, timeout in seen:
            lm = make_judge_model(slug, cache=False) if factory == "judge" else make_lm(slug, max_tokens)
            assert json.dumps(lm.kwargs["extra_body"]) == body, (run, slug)
            assert lm.kwargs["timeout"] == timeout


# ---------------------------------------------------------------- resume defaults

def test_audit_session_new_trace_resume_legacy(env):
    from radarena.tracing import AuditSession
    new = AuditSession(env / "new", 0.1, 5)
    assert new.reasoning_profile == "trace"
    assert json.loads((env / "new/budget.json").read_text())["reasoning_profile"] == "trace"
    assert AuditSession(env / "new", 0.1, 5).reasoning_profile == "trace"       # recorded, reopened
    old = env / "old"                                                           # pre-profile ledger with a call
    old.mkdir()
    (old / "calls.jsonl").write_text(json.dumps({"event": "start", "call_number": 1, "reserved_cost_usd": 0.01}) + "\n")
    (old / "budget.json").write_text(json.dumps({"accounted_cost_usd": 0.01}))
    assert AuditSession(old, 0.1, 5).reasoning_profile == "legacy"


def test_segmented_audit_resume_defaults_to_legacy(env, monkeypatch):
    from eval_common import SegmentedAudit
    assert SegmentedAudit(env / "fresh", 1.0).reasoning_profile == "trace"
    old = env / "s5like"
    (old / "segment-0001").mkdir(parents=True)                                  # frozen run: no record
    (old / "segment-0001/budget.json").write_text(json.dumps({"accounted_cost_usd": 0.2}))
    (old / "budget.json").write_text(json.dumps({"global_cap_usd": 3.0, "accounted_cost_usd": 0.2}))
    resumed = SegmentedAudit(old, 3.0)
    assert resumed.reasoning_profile == "legacy" and resumed.spent == pytest.approx(0.2)
    monkeypatch.setenv(R.ENV, "legacy")
    assert SegmentedAudit(env / "fresh2", 1.0).reasoning_profile == "legacy"    # env selects legacy


def test_lineage_profile_recorded_and_inherited(env, monkeypatch):
    monkeypatch.chdir(ROOT)
    from radarena.lineages import prepare_run, run_reasoning_profile
    cfg = json.loads((ROOT / "configs/s3_lineages.json").read_text())
    assert "reasoning_profile" not in cfg                                       # frozen config untouched
    fresh, _ = prepare_run(cfg, env / "fresh", dry_run=True)
    assert json.loads((fresh / "config.json").read_text())["reasoning_profile"] == "trace"
    assert run_reasoning_profile(cfg, fresh) == "trace"
    # Pre-profile source run (like S3): resume -> legacy.
    src = env / "src"
    for sub in ("stages", "checkpoints", "episodes", "feedback"):
        (src / sub).mkdir(parents=True)
    (src / "selection.json").write_text("[]")
    (src / "config.json").write_text(json.dumps({"config": cfg}))
    res, _ = prepare_run(cfg, env / "res", resume_from=src, dry_run=True)
    assert json.loads((res / "config.json").read_text())["reasoning_profile"] == "legacy"
    assert run_reasoning_profile(cfg, res) == "legacy"
    # Resuming a run created under trace keeps trace.
    (fresh / "selection.json").write_text("[]")
    for sub in ("stages", "checkpoints", "episodes", "feedback"):
        (fresh / sub).mkdir(exist_ok=True)
    res2, _ = prepare_run(cfg, env / "res2", resume_from=fresh, dry_run=True)
    assert run_reasoning_profile(cfg, res2) == "trace"
    # Explicit config key wins.
    assert run_reasoning_profile(dict(cfg, reasoning_profile="legacy"), fresh) == "legacy"


# ---------------------------------------------------------------- trace floor + storage

class FakeResponse(SimpleNamespace):
    pass


def _fake_lm_call(captured, reasoning_text):
    def fake(self, prompt=None, messages=None, **kwargs):
        captured.append(dict(kwargs))
        out = {"text": '{"answer": "ok"}', "reasoning_content": reasoning_text} if reasoning_text else '{"answer": "ok"}'
        msg = SimpleNamespace(reasoning_details=[{"type": "reasoning.text", "text": reasoning_text}] if reasoning_text else None)
        self.history.append({"model": self.model, "response_model": self.model, "cost": 0.002, "outputs": [out],
                             "response": FakeResponse(choices=[SimpleNamespace(message=msg)]),
                             "usage": {"prompt_tokens": 50, "completion_tokens": 400,
                                       "completion_tokens_details": {"reasoning_tokens": 380 if reasoning_text else 0}}})
        return [out]
    return fake


@pytest.mark.parametrize("profile,expect_tokens", [("trace", 8192), ("legacy", 2048)])
def test_trace_floor_and_reasoning_in_audit_and_trajectory(env, monkeypatch, profile, expect_tokens):
    from radarena.runtime import make_judge_model
    from radarena.tracing import AuditSession, audit_context
    captured = []
    text = "Left effusion seen on tool answer; report says right." if profile == "trace" else None
    monkeypatch.setattr(dspy.LM, "__call__", _fake_lm_call(captured, text))
    session = AuditSession(env / profile, 1.0, 5, reasoning_profile=profile)   # base reserve = full context
    with audit_context(session):
        lm = make_judge_model(FLASH, cache=False)
        lm(messages=[{"role": "user", "content": "q"}])
    assert captured[0]["max_tokens"] == expect_tokens if profile == "trace" else "max_tokens" not in captured[0]
    start, end = [json.loads(x) for x in (env / profile / "calls.jsonl").read_text().splitlines()]
    assert start["reasoning_profile"] == profile
    meta = end["reasoning"]
    assert meta["profile"] == profile
    if profile == "trace":
        assert meta["status"] == "captured" and meta["tokens"] == 380 and meta["effort"] == "medium"
        assert meta["detail_types"] == ["reasoning.text"] and meta["text_chars"] == len(text)
        assert start["reserved_cost_usd"] > 8192 * 3.0 / 1e6                 # reserve covers the floor
    else:
        assert meta["status"] == "excluded_by_request" and meta["effort"] == "minimal"
    step = T.step_from_audit_call(start, end, "blue_verdict", "blue")
    assert step["reasoning"]["profile"] == profile and step["reasoning"]["effort"] == meta["effort"]
    if profile == "trace":
        assert step["reasoning"]["status"] == "captured" and step["reasoning"]["text"] == text
        assert step["reasoning"]["tokens"] == 380 and step["_full"]["reasoning"] == text
        traj = T.new_trajectory("t1", "eval_case", run={"run_id": "r", "run_dir": "x"}, episode={}, agents={}, images=[],
                                ground_truth={}, outcome={"label": "caught", "why": "w"}, steps=[step])
        path = T.write_trajectory(traj, env / "traces", "g/t1")
        saved = json.loads(path.read_text())["steps"][0]["reasoning"]
        assert saved["status"] == "captured" and saved["effort"] == "medium" and saved["tokens"] == 380


def test_non_reasoning_model_trace_says_does_not_reason(env, monkeypatch):
    from radarena.runtime import make_judge_model
    from radarena.tracing import AuditSession, audit_context
    captured = []
    monkeypatch.setattr(dspy.LM, "__call__", _fake_lm_call(captured, None))
    with audit_context(AuditSession(env / "q", 1.0, 5)):
        lm = make_judge_model(QWEN, cache=False)
        assert json.dumps(lm.kwargs["extra_body"]) == OLD_BODIES[QWEN]         # unchanged under trace
        lm(messages=[{"role": "user", "content": "q"}])
    assert "max_tokens" not in captured[0]                                    # no floor for non-reasoning
    start, end = [json.loads(x) for x in (env / "q/calls.jsonl").read_text().splitlines()]
    assert end["reasoning"]["status"] == "model_does_not_reason"
    assert T.step_from_audit_call(start, end, "image_question", "inspector")["reasoning"]["status"] == "model_does_not_reason"


def test_eval_common_guard_accepts_trace_floor_only(env):
    from eval_common import make_lm, prompt_reserve
    from radarena.tracing import AuditSession, audit_context
    with audit_context(AuditSession(env / "a", 0.1, 5, reasoning_profile="trace")):
        trace = make_lm(FLASH)
    with audit_context(AuditSession(env / "b", 0.1, 5, reasoning_profile="legacy")):
        legacy = make_lm(FLASH)
    msgs = [{"role": "user", "content": "x"}]
    assert prompt_reserve(trace, None, msgs, {"max_tokens": 8192}) > prompt_reserve(trace, None, msgs, {"max_tokens": 2048})
    with pytest.raises(ValueError):
        prompt_reserve(legacy, None, msgs, {"max_tokens": 8192})
    assert trace.kwargs["extra_body"]["reasoning"] == {"effort": "medium", "exclude": False}
