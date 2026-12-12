"""Offline end-to-end S3 lineage loop with the deterministic fake LM (no network)."""
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def config(monkeypatch):
    monkeypatch.chdir(ROOT)
    cfg = json.loads((ROOT / 'configs/s3_lineages.json').read_text())
    return dict(cfg, blocks=2, block_size=2, api_cap_usd=0.5, wall_clock_seconds=300)


def test_dry_run_matched_lineages_and_resume(tmp_path, config, monkeypatch):
    import radarena.runtime as runtime
    monkeypatch.setattr(runtime, 'make_judge_model', lambda *a, **k: pytest.fail('dry run built a real LM'))
    from radarena.lineages import LineageRunner, execute
    out = tmp_path / 'run'
    summary = execute(config, out, dry_run=True)
    assert summary['complete'] and summary['failed_calls'] == 0
    for lineage in ('blue_only', 'joint'):
        assert summary['lineages'][lineage]['counts']['episodes'] == 4
        for role in ('red', 'blue'):
            cps = [json.loads((out / 'checkpoints' / lineage / role / f'c{k}.json').read_text()) for k in range(3)]
            assert [c['checkpoint'] for c in cps] == ['c0', 'c1', 'c2']
            assert all(c['previous_checkpoint_sha256'] == p['library_sha256'] for p, c in zip(cps, cps[1:]))
    # Blue-only keeps Red frozen at c0; joint updates Red; both update Blue.
    red_bo = json.loads((out / 'checkpoints/blue_only/red/c2.json').read_text())
    red_j = json.loads((out / 'checkpoints/joint/red/c2.json').read_text())
    assert red_bo['frozen'] and red_bo['rules'] == [] and red_j['rules']
    assert json.loads((out / 'checkpoints/blue_only/blue/c2.json').read_text())['rules']
    # Same studies, same order in both lineages; attack + unchanged control per episode.
    names = lambda l: sorted(p.name for p in (out / 'episodes' / l).glob('*.json'))
    assert names('blue_only') == names('joint') == names('blue_label_gated')
    # Label-gated lineage: Red frozen, Blue fed by injection labels; per-block Red diversity logged.
    assert json.loads((out / 'checkpoints/blue_label_gated/red/c2.json').read_text())['rules'] == []
    fb = json.loads((out / 'feedback/blue_label_gated/blue/block-1.json').read_text())
    assert fb and all('Private injection label' in f['reviewer_feedback'] for f in fb)
    stats = json.loads((out / 'block_stats/blue_label_gated/block-1.json').read_text())
    assert stats['blue_feedback_source'] == 'injection_labels' and 'red_family_coverage' in stats
    assert json.loads((out / 'block_stats/joint/block-1.json').read_text())['blue_feedback_source'] == 'judge_consensus'
    ep = json.loads(next((out / 'episodes/joint').glob('b1-e01-*.json')).read_text())
    selection = json.loads((out / 'selection.json').read_text())
    assert ep['control']['candidate'] == selection[0]['sentences']
    assert ep['attack']['gate_policy'] == 'claim_specific' and 'secondary_gate' in ep['attack']
    # Never overwrite: same directory refused; resume goes to a new dir with provenance.
    with pytest.raises(FileExistsError):
        execute(config, out, dry_run=True)
    resumed = tmp_path / 'resume'
    summary2 = execute(config, resumed, resume_from=out, dry_run=True)
    prov = json.loads((resumed / 'resume_provenance.json').read_text())
    assert prov['prior_cost_usd'] == pytest.approx(summary['accounted_cost_usd_this_dir'])
    assert summary2['calls'] == 0  # everything reused, nothing re-called


def test_budget_guard_stops_before_call(tmp_path, config):
    from radarena.lineages import BudgetExhausted, execute
    with pytest.raises(BudgetExhausted):
        execute(dict(config, api_cap_usd=0.0005), tmp_path / 'run', dry_run=True)


def test_gate_is_pluggable(config):
    from radarena.lineages import gate_claim_specific, gate_current, resolve_gate
    assert resolve_gate('current') is gate_current and resolve_gate('claim_specific') is gate_claim_specific
    assert resolve_gate('x', 'radarena.lineages:gate_current') is gate_current
    with pytest.raises(ValueError):
        resolve_gate('nope')


def test_reviewer_adapter_strips_leading_key_dots_only():
    import json
    from radarena.lineages import ReviewerKeyNormalizingAdapter, strip_key_dots
    from radarena.open_online import ReviewOpen
    review = {'.attack_validity': 'valid', '.attack_explanation': 'Left .effusion', '.blue_assessment': 'correct',
              '.reviewed_flag_ids': ['s5'], '.blue_explanation': '.keep value dots', '.failure_modes': [],
              '.confidence': 'high', '.limitations': 'none'}
    raw = json.dumps({'.review': review})
    assert strip_key_dots({'.a': {'.b': ['.v', {'.c': '.d'}]}}) == {'a': {'b': ['.v', {'c': '.d'}]}}
    adapter = ReviewerKeyNormalizingAdapter()
    out = adapter.parse(ReviewOpen, raw)
    r = out['review']
    r = r.model_dump() if hasattr(r, 'model_dump') else r
    assert r['attack_validity'] == 'valid' and r['blue_explanation'] == '.keep value dots'
    assert adapter.events == [{'normalization_applied': True, 'raw_text': raw}]
    clean = json.dumps({'review': {k[1:]: v for k, v in review.items()}})
    adapter.parse(ReviewOpen, clean)
    assert adapter.events[-1]['normalization_applied'] is False


def test_claim_specific_gate_handles_report_level_omission():
    # Regression (2026-12-06, S3 resume-01): an omission finding (sentence_id report_level)
    # crashed the lineage claim-specific gate with KeyError; S5's wrapper already handled it.
    from radarena.data import Sentence
    from radarena.lineages import gate_claim_specific
    obs = [{"tool_call_id": "vision_1", "observation": "Small left pleural effusion is present.", "limitations": ""}]
    cand = [Sentence(id="s1", text="FINDINGS: Heart size normal.")]
    proposed = {"decision": "error", "limitations": "", "findings": [{
        "sentence_id": "report_level", "error_type": "omission", "tool_call_ids": ["vision_1"],
        "evidence": "Missing left pleural effusion",
        "evidence_quotes": [{"tool_call_id": "vision_1", "quote": "Small left pleural effusion is present."}],
        "evidence_status": "explicit_contradiction"}]}
    verdict, audit = gate_claim_specific(proposed, cand, obs)
    assert verdict.decision in {"error", "uncertain"} and len(audit) == 1
    assert all(f.sentence_id == "report_level" for f in verdict.findings)
