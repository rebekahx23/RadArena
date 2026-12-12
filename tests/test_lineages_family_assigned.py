"""S3b family-assigned Red: rotation, eligibility, test-split exclusion, Red 4096 bound (offline)."""
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def config(monkeypatch):
    monkeypatch.chdir(ROOT)
    cfg = json.loads((ROOT / 'configs/s3b_family_assigned.json').read_text())
    return dict(cfg, api_cap_usd=0.5, wall_clock_seconds=300)


def test_config_matches_s3_except_assignment():
    s3 = json.loads((ROOT / 'configs/s3_lineages.json').read_text())
    s3b = json.loads((ROOT / 'configs/s3b_family_assigned.json').read_text())
    assert list(s3b['lineages']) == ['blue_only', 'joint']
    for key in ('models', 'training_study_ids', 'blocks', 'block_size', 'seed', 'max_tokens', 'gate_policy',
                'gate_implementation', 'reviewer_output_normalization', 'memory', 'temperature'):
        assert s3b[key] == s3[key], key
    assert s3b['red_family_assignment']['enabled'] and s3b['role_max_tokens'] == {'red': 4096}
    assert 'red_family_assignment' not in s3 and 'role_max_tokens' not in s3


def test_rotation_and_distinct_matching():
    from radarena.lineages import assign_families
    elig = {'a': {'presence_absence': ['s1']}, 'b': {'laterality': ['s2']}, 'c': {'severity': ['s3'], 'laterality': ['s1']},
            'd': {'severity': ['s2']}, 'e': {'presence_absence': ['s4']}, 'f': {'laterality': ['s4']}}
    slots = assign_families(list(elig), elig, 6, ['presence_absence', 'laterality', 'severity'])
    assert [s['target_family'] for s in slots] == ['presence_absence', 'laterality', 'severity'] * 2
    assert all(s['target_family'] in elig[s['study_id']] for s in slots)
    assert len({s['study_id'] for s in slots}) == 6 and not any(s['reused'] for s in slots)
    assert slots == assign_families(list(elig), elig, 6, ['presence_absence', 'laterality', 'severity'])  # deterministic


def test_reuse_only_within_pool_and_only_if_allowed():
    from radarena.lineages import assign_families
    elig = {'a': {'severity': ['s1']}, 'b': {'presence_absence': ['s1']}, 'x': {'severity': ['s9']}}
    slots = assign_families(['a', 'b', 'x'], elig, 4, ['severity'], test_ids={'x'})
    assert {s['study_id'] for s in slots} == {'a'} and sum(s['reused'] for s in slots) == 3
    with pytest.raises(ValueError, match='reuse is disabled'):
        assign_families(['a', 'b'], elig, 2, ['severity'], allow_reuse=False)
    with pytest.raises(ValueError, match='No eligible'):
        assign_families(['b'], elig, 1, ['severity'])


def test_real_pool_eligibility_and_test_split_exclusion(config):
    from radarena.lineages import assigned_selection, test_split_study_ids
    studies, assignment = assigned_selection(config, 15)
    test_ids = test_split_study_ids()
    assert len(test_ids) == 20 and not {s['study_id'] for s in studies} & test_ids
    assert {s['study_id'] for s in studies} <= set(config['training_study_ids'])
    assert assignment['eligible_counts'] == {'presence_absence': 6, 'laterality': 5, 'severity': 7}
    assert assignment['reused_slots'] == 0 and len({s['study_id'] for s in studies}) == 15
    for s in studies:
        assert s['eligible_sentence_ids'] == assignment['eligibility'][s['study_id']][s['target_family']]
        assert set(s['eligible_sentence_ids']) <= {t['id'] for t in s['sentences']}
    # A test-split study smuggled into the pool is excluded, never assigned.
    poisoned = dict(config, training_study_ids=[sorted(test_ids)[0]] + config['training_study_ids'])
    studies2, a2 = assigned_selection(poisoned, 15)
    assert a2['excluded_test_split'] == [sorted(test_ids)[0]]
    assert not {s['study_id'] for s in studies2} & test_ids


def test_red_4096_bound_and_reserve(tmp_path):
    from radarena.lineages import FLASH, LineageAudit, LineageRunner
    from radarena.tracing import MODEL_BOUNDS

    class LM:
        def __init__(self, model, tokens):
            self.model, self.kwargs, self.history = 'openrouter/' + model, {'max_tokens': tokens}, []

    def call(audit, lm):
        def fake(prompt, messages=None, **_):
            lm.history.append({'cost': 0.0})
            return ['{}']
        audit.invoke(lm, fake, messages=[{'role': 'user', 'content': 'x'}])
        return json.loads((audit.directory / 'calls.jsonl').read_text().splitlines()[-2])

    red = LineageAudit(tmp_path / 'red', 0.5, token_limits={FLASH: 4096})
    start = call(red, LM(FLASH, 4096))
    caps = MODEL_BOUNDS[FLASH]['price_caps']
    prompt = start['reserve_basis']['prompt_tokens_bound']
    assert start['reserve_basis']['max_tokens'] == 4096
    assert start['reserved_cost_usd'] == pytest.approx((prompt * caps['prompt'] + 4096 * caps['completion']) / 1e6)
    with pytest.raises(ValueError, match='max_tokens<=4096'):
        call(red, LM(FLASH, 4097))
    # Other models in the same stage, and every stage without the override, stay at 2048.
    with pytest.raises(ValueError, match='max_tokens<=2048'):
        call(red, LM('qwen/qwen3-vl-30b-a3b-instruct', 4096))
    with pytest.raises(ValueError, match='max_tokens<=2048'):
        call(LineageAudit(tmp_path / 'blue', 0.5), LM(FLASH, 4096))
    cfg = json.loads((ROOT / 'configs/s3b_family_assigned.json').read_text())
    runner = LineageRunner(cfg, tmp_path / 'r', dry_run=True)
    assert runner.token_limits('red') == {FLASH: 4096}
    assert runner.token_limits('blue') == {} and runner.token_limits('reviewer') == {}
    for bad in ({'blue': 4096}, {'red': 8192}, {'updater': 4096}):
        with pytest.raises(ValueError, match='not approved'):
            LineageRunner(dict(cfg, role_max_tokens=bad), tmp_path / 'r', dry_run=True)


def test_dry_run_family_assigned(tmp_path, config, monkeypatch):
    import radarena.runtime as runtime
    monkeypatch.setattr(runtime, 'make_judge_model', lambda *a, **k: pytest.fail('dry run built a real LM'))
    from radarena.lineages import execute
    out = tmp_path / 'run'
    summary = execute(dict(config, blocks=1, block_size=3), out, dry_run=True)
    assert summary['complete'] and set(summary['lineages']) == {'blue_only', 'joint'}
    for lineage in ('blue_only', 'joint'):
        eps = [json.loads(p.read_text()) for p in sorted((out / 'episodes' / lineage).glob('*.json'))]
        assert [e['target_family'] for e in eps] == ['presence_absence', 'laterality', 'severity']
        funnel = summary['lineages'][lineage]['family_funnel']
        assert set(funnel) == {'presence_absence', 'laterality', 'severity'}
        assert all(f['attempted'] == 1 for f in funnel.values())
        for e in eps:
            if e['red']['status'] == 'ok':
                assert e['red']['max_tokens'] == 4096
                assert e['family_compliant'] == (e['red']['eligible'] and e['red']['declared_families'] == [e['target_family']])
        assert 'family_funnel' in json.loads((out / 'block_stats' / lineage / 'block-1.json').read_text())
    red_calls = [json.loads(x) for p in (out / 'audit').glob('*/b*-red/calls.jsonl') for x in p.read_text().splitlines()]
    assert red_calls and all(c['reserve_basis']['max_tokens'] == 4096 for c in red_calls if c['event'] == 'start')
    other = [json.loads(x) for p in (out / 'audit').glob('*/*-blue-*/calls.jsonl') for x in p.read_text().splitlines()]
    assert other and all(c['reserve_basis']['max_tokens'] == 2048 for c in other if c['event'] == 'start')
    assert json.loads((out / 'family_assignment.json').read_text())['reused_slots'] == 0


def test_default_config_has_no_assignment(tmp_path, monkeypatch):
    """S3 (assignment absent) keeps the original prompt and no target fields."""
    monkeypatch.chdir(ROOT)
    from radarena.lineages import execute
    cfg = json.loads((ROOT / 'configs/s3_lineages.json').read_text())
    cfg = dict(cfg, blocks=1, block_size=1, api_cap_usd=0.5, wall_clock_seconds=300,
               lineages={'blue_only': cfg['lineages']['blue_only']})
    execute(cfg, tmp_path / 'run', dry_run=True)
    ep = json.loads(next((tmp_path / 'run/episodes/blue_only').glob('*.json')).read_text())
    assert 'target_family' not in ep and 'target_family' not in ep['red']
    assert not (tmp_path / 'run/family_assignment.json').exists()


def test_updater_stage_keeps_2048(tmp_path, config):
    """The Red memory updater shares the Flash model but never gets the 4096 allowance."""
    from radarena.lineages import execute
    out = tmp_path / 'run'
    execute(dict(config, blocks=1, block_size=3), out, dry_run=True)
    budgets = [json.loads(p.read_text()) for p in (out / 'audit').glob('joint/update-b1-red/budget.json')]
    assert budgets
    starts = [json.loads(x) for x in (out / 'audit/joint/update-b1-red/calls.jsonl').read_text().splitlines()]
    assert all(c['reserve_basis']['max_tokens'] == 2048 for c in starts if c['event'] == 'start')
