"""Offline checks for the S2 attack bank v3 builder (no model/API calls)."""

import collections
import hashlib
import json
import os
import runpy
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/build_attack_bank_v3.py"

pytestmark = pytest.mark.skipif(
    not (ROOT / "data/processed/studies.jsonl").exists() or not (ROOT / "data/raw/iu_xray/images").exists(),
    reason="needs local processed studies and IU images")


@pytest.fixture(scope="module")
def builder():
    return runpy.run_path(str(SCRIPT), run_name="attack_bank_v3_test")


FROZEN_BANK = ROOT / "data/processed/attack_bank_v3.jsonl"
FROZEN_MANIFEST = ROOT / "data/processed/attack_bank_v3_manifest.json"
# After the bank is frozen, later runs that use its studies count as "exposure" in a fresh
# scan, so a rebuild from the live repository can no longer reproduce it. Validate the frozen
# files by default; set RADARENA_REBUILD_BANK=1 to also exercise a full rebuild.
REBUILD = os.environ.get("RADARENA_REBUILD_BANK") == "1" or not FROZEN_BANK.exists()


@pytest.fixture(scope="module")
def built(builder):
    if REBUILD:
        content, manifest = builder["build"]()
    else:
        content, manifest = FROZEN_BANK.read_text(), json.loads(FROZEN_MANIFEST.read_text())
    return builder, content, manifest, [json.loads(line) for line in content.splitlines()]


@pytest.mark.skipif(not REBUILD, reason="frozen bank: rebuild depends on live exposure (set RADARENA_REBUILD_BANK=1)")
def test_build_is_deterministic(built):
    builder, content, manifest, _ = built
    again, manifest_again = builder["build"]()
    assert again == content
    assert manifest_again == manifest
    assert manifest["bank_sha256"] == hashlib.sha256(content.encode()).hexdigest()


def test_test_studies_do_not_overlap_prior_exposure(built):
    builder, _, manifest, rows = built
    exposed = set(manifest["exposure_check"]["exposed_study_ids"])
    test_ids = {r["study_id"] for r in rows if r["split"] == "test"}
    assert len(test_ids) == 20
    assert set(builder["KNOWN_EXPOSED"]) <= exposed
    assert not test_ids & exposed
    assert manifest["exposure_check"]["result"] == "pass"
    assert all(r["source_split"] == "test" for r in rows if r["split"] == "test")
    # No study appears in more than one bank split.
    by_split = collections.defaultdict(set)
    for r in rows:
        by_split[r["split"]].add(r["study_id"])
    assert not (by_split["test"] & by_split["train"]) and not (by_split["test"] & by_split["dev"])


def test_omission_edits_delete_one_positive_sentence(built):
    builder, _, _, rows = built
    omissions = [r for r in rows if r["family"] == "omission"]
    assert omissions and all(r["split"] == "test" and r["family_split"] == "heldout" for r in omissions)
    for r in omissions:
        label = r["private_label"]
        (edit,) = label["edits"]
        assert edit["operation"] == "delete" and edit["replacement"] is None
        sid = edit["sentence_id"]
        assert label["changed_sentence_ids"] == label["removed_sentence_ids"] == [sid]
        removed = next(s for s in r["source"] if s["id"] == sid)
        assert edit["removed_text"] == removed["text"]
        assert r["candidate"] == [s for s in r["source"] if s["id"] != sid]
        assert label["edited_sentence_polarity"] == {sid: "positive"}
        assert builder["is_positive_finding"](removed["text"])
        positives = [s for s in r["source"] if builder["is_positive_finding"](s["text"])]
        assert len(positives) >= 2  # never the only finding sentence


def test_bank_structure(built):
    _, _, manifest, rows = built
    per_study = collections.defaultdict(collections.Counter)
    for r in rows:
        assert r["family_split"] in {"training", "heldout", "control"}
        assert r["private_label"]["image_adjudication"] == "pending"
        assert r["private_label"]["has_error"] == (r["family"] != "control")
        if r["split"] == "test":
            per_study[r["study_id"]][r["family"]] += 1
    for counts in per_study.values():
        assert counts["omission"] == 1 and counts["control"] == 1
        assert all(v == 1 for v in counts.values())
    assert sum(r["clinical_sample"] for r in rows) == 30
    assert {r["family"] for r in rows if r["clinical_sample"]} == {
        "presence_absence", "laterality", "severity", "omission", "control"}
    assert manifest["study_counts"] == {"test": 20, "train": 15, "dev": 3}


def test_frozen_files_match_manifest_if_present():
    bank = ROOT / "data/processed/attack_bank_v3.jsonl"
    manifest_path = ROOT / "data/processed/attack_bank_v3_manifest.json"
    if not bank.exists():
        pytest.skip("bank not frozen yet")
    manifest = json.loads(manifest_path.read_text())
    assert hashlib.sha256(bank.read_bytes()).hexdigest() == manifest["bank_sha256"]
    assert json.loads((ROOT / "configs/attack_bank_v3_manifest.json").read_text()) == manifest
    rows = [json.loads(line) for line in bank.read_text().splitlines()]
    test_ids = {r["study_id"] for r in rows if r["split"] == "test"}
    assert not test_ids & set(manifest["exposure_check"]["exposed_study_ids"])
