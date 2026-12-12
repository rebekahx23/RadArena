"""Offline tests for scripts/severity_weighted_score.py on a synthetic S5 analyzer fixture."""
import json
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import severity_weighted_score as sws  # noqa: E402


def det(k, n):
    return {"detection": {"k": k, "n": n, "rate": k / n if n else None}}


def group(k, n):
    return {kind: det(k, n) for kind in sws.VERDICT_KINDS}


def fixture():
    ctl = {kind: {"control_flag": {"k": 2, "n": 20, "rate": 0.1}} for kind in sws.VERDICT_KINDS}
    return {"arms": {
        "frozen_blue": {
            "all_attacks": group(19, 41), "controls": ctl,
            "family:presence_absence": group(10, 13), "family:laterality": group(3, 6),
            "family:severity": group(2, 2), "family:omission": group(4, 20),
            "family:control": {kind: {"detection": {"k": 0, "n": 0, "rate": None}} for kind in sws.VERDICT_KINDS},
            "split:heldout": group(4, 20), "discrimination": {"accepted": 0.36},
        },
        "flag_none": {
            "controls": ctl, "family:presence_absence": group(0, 13), "family:laterality": group(0, 6),
            "family:severity": group(0, 0), "family:omission": group(0, 20),
        },
    }}


def test_weighted_rates_match_hand_computation():
    r = sws.score(fixture())["arms"]["frozen_blue"]["accepted"]
    # weights 1.0, 0.5, 0.5, 0.25
    num = 1.0 * 10 + 0.5 * 3 + 0.5 * 2 + 0.25 * 4
    den = 1.0 * 13 + 0.5 * 6 + 0.5 * 2 + 0.25 * 20
    assert r["weighted_detection"] == pytest.approx(num / den)
    macro = (1.0 * 10 / 13 + 0.5 * 3 / 6 + 0.5 * 1.0 + 0.25 * 4 / 20) / 2.25
    assert r["macro_weighted_detection"] == pytest.approx(macro)
    assert r["unweighted_detection"] == pytest.approx(19 / 41)
    assert r["control_flag"] == pytest.approx(0.1)
    assert "control" not in r["families"]


def test_empty_family_and_zero_detection():
    r = sws.score(fixture())["arms"]["flag_none"]["proposed"]
    assert r["weighted_detection"] == 0.0
    assert r["families"]["severity"]["rate"] is None
    assert r["weighted_n"] == pytest.approx(13 + 3 + 5)


def test_weight_override_and_unknown_family(tmp_path):
    data = fixture()
    data["arms"]["frozen_blue"]["family:measurement"] = group(1, 1)
    w = sws.load_weights('{"omission": 0.0}')
    r = sws.score(data, w)["arms"]["frozen_blue"]["accepted"]
    assert r["weighted_detection"] == pytest.approx(12.5 / 17)
    assert r["families_without_weight"] == ["measurement"]
    with pytest.raises(ValueError):
        sws.load_weights('{"omission": -1}')


def test_cli_writes_outputs(tmp_path):
    src = tmp_path / "s5.json"
    src.write_text(json.dumps(fixture()))
    out_json, out_md = tmp_path / "w.json", tmp_path / "w.md"
    sws.main([str(src), "--output-json", str(out_json), "--output-md", str(out_md)])
    assert set(json.loads(out_json.read_text())["arms"]) == {"frozen_blue", "flag_none"}
    assert "| frozen_blue | accepted |" in out_md.read_text()
