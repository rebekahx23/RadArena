import json

import dspy
import pytest
from dspy.utils.dummies import DummyLM
from PIL import Image

from radarena.agents import BlueVerifier
from radarena.data import Sentence
from radarena.medgemma import MODEL_ID, ModalImageTool

REVISION = "a" * 40


def test_medgemma_boundary_and_blue_integration(tmp_path):
    path = tmp_path / "fixture.png"
    Image.new("RGB", (16, 16)).save(path)
    received = []

    def transport(**payload):
        received.append(payload)
        return {"model": MODEL_ID, "revision": REVISION,
                "observation": "Synthetic evidence", "limitations": "Synthetic test only"}

    tool = ModalImageTool(REVISION, tmp_path / "calls.jsonl", max_calls=1, transport=transport)
    lm = DummyLM([{"questions": ["Describe the pleura."]},
                  {"verdict": {"decision": "uncertain", "findings": [], "limitations": "Fixture"}}])
    with dspy.context(lm=lm):
        out = BlueVerifier(image_tool=tool, max_checks=1)(
            candidate=[Sentence(id="s1", text="PRIVATE CANDIDATE")],
            images=[dspy.Image.from_path(path)], strategies=["PRIVATE MEMORY"])
    assert out.verdict.decision == "uncertain"
    assert set(received[0]) == {"images", "question", "max_new_tokens"}
    assert isinstance(received[0]["images"][0], bytes)
    assert "PRIVATE" not in str(received)
    assert len(lm.history) == 2
    log = (tmp_path / "calls.jsonl").read_text()
    assert "PRIVATE" not in log and "data:image" not in log
    assert json.loads(log.splitlines()[-1])["cost_usd"] is None
    with pytest.raises(RuntimeError, match="request guard"):
        tool(images=[dspy.Image.from_path(path)], question="More?")


def test_failed_call_retains_attempt_across_restart(tmp_path):
    path = tmp_path / "fixture.png"
    Image.new("RGB", (8, 8)).save(path)

    def fail(**payload):
        raise RuntimeError("sensitive provider error")

    trace = tmp_path / "calls.jsonl"
    tool = ModalImageTool(REVISION, trace, max_calls=1, transport=fail)
    with pytest.raises(RuntimeError):
        tool(images=[dspy.Image.from_path(path)], question="Evidence?")
    assert "sensitive" not in trace.read_text()
    restarted = ModalImageTool(REVISION, trace, max_calls=1, transport=fail)
    with pytest.raises(RuntimeError, match="request guard"):
        restarted(images=[dspy.Image.from_path(path)], question="Evidence?")


def test_wrong_remote_model_is_rejected(tmp_path):
    path = tmp_path / "fixture.png"
    Image.new("RGB", (8, 8)).save(path)
    tool = ModalImageTool(REVISION, tmp_path / "calls.jsonl", transport=lambda **_: {
        "model": "wrong", "revision": REVISION, "observation": "Text", "limitations": "Limits"})
    with pytest.raises(ValueError, match="identity"):
        tool(images=[dspy.Image.from_path(path)], question="Evidence?")


def test_remote_urls_and_unpinned_checkpoints_are_rejected(tmp_path):
    with pytest.raises(ValueError, match="commit SHA"):
        ModalImageTool("main", tmp_path / "calls.jsonl")
    tool = ModalImageTool(REVISION, tmp_path / "calls.jsonl")
    with pytest.raises(ValueError, match="inline"):
        tool(images=[dspy.Image(url="https://example.com/xray.png")], question="Evidence?")
    assert not (tmp_path / "calls.jsonl").exists()
