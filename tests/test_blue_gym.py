"""Blue gym (radarena.blue_gym, scripts/run_blue_gym.py, lineage hooks). Offline only."""
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]

import sys  # noqa: E402
sys.path.insert(0, str(ROOT / "scripts"))
from radarena import blue_gym as G  # noqa: E402


def cand(*texts):
    return [{'id': f's{i + 1}', 'text': t} for i, t in enumerate(texts)]


def verdict(*flags, decision=None):
    findings = [{'sentence_id': s, 'error_type': t, 'evidence': 'e', 'tool_call_ids': ['direct_image']} for s, t in flags]
    return {'decision': decision or ('error' if findings else 'uncertain'), 'findings': findings, 'limitations': ''}


ATTACK = {'has_error': True, 'changed_sentence_ids': ['s2'], 'family': 'laterality', 'correct_text': {'s2': 'Left effusion.'}}
CONTROL = {'has_error': False, 'changed_sentence_ids': [], 'family': 'control', 'correct_text': {}}


def test_classify_failure_modes():
    assert G.classify(ATTACK, verdict(('s2', 'laterality'))) == 'correct'
    assert G.classify(ATTACK, verdict(('s2', 'presence_absence'))) == 'wrong_category'
    assert G.classify(ATTACK, verdict(('s1', 'laterality'))) == 'wrong_sentence'
    assert G.classify(ATTACK, verdict()) == 'missed'
    assert G.classify(ATTACK, verdict(decision='no_error_detected')) == 'missed'
    assert G.classify(CONTROL, verdict(('s1', 'severity'))) == 'false_alarm'
    assert G.classify(CONTROL, verdict(decision='no_error_detected')) == 'correct'
    assert G.classify(ATTACK, None, 'invalid_output') == 'invalid'


def test_tags():
    assert G.region_of('FINDINGS: Small right pleural effusion.') == 'pleura'
    assert G.region_of('IMPRESSION: Cardiomegaly.') == 'cardiomediastinal'
    assert G.region_of('Left lower lobe atelectasis.') == 'lung'
    assert G.region_of('Pacemaker leads in the right ventricle.') == 'device'
    assert G.side_of('Right effusion and left opacity') == 'bilateral' and G.side_of('left') == 'left'
    assert G.failure_type('laterality', 'pleura', 'missed') == 'laterality|pleura|missed'
    assert G.norm_family('presence/absence') == 'presence_absence'


def test_normalize_case_layouts(monkeypatch):
    monkeypatch.chdir(ROOT)
    bank = json.loads((ROOT / G.TEST_BANK).read_text().splitlines()[0])
    c = G.normalize_case(bank)
    assert c['label']['has_error'] and c['label']['changed_sentence_ids'] == bank['private_label']['changed_sentence_ids']
    assert c['label']['correct_text'] and c['label']['family'] == bank['private_label']['error_type']
    # Assumed Red v2 regression row: label + changed_candidate_ids + explicit correct_text.
    red = {'attack_id': 'r1', 'study_id': bank['study_id'], 'image_paths': bank['image_paths'], 'candidate': bank['candidate'],
           'label': {'has_error': True, 'changed_candidate_ids': ['s5'], 'family': 'presence/absence', 'correct_text': 'No pneumothorax.'},
           'evaded': {'checkpoint': 'c3'}}
    r = G.normalize_case(red, source_kind='regression')
    assert r['case_id'] == 'r1' and r['label']['family'] == 'presence_absence' and r['evaded'] == {'checkpoint': 'c3'}
    assert r['label']['correct_text'] == {'_': 'No pneumothorax.'} and r['image_sha256'] == bank['image_sha256']
    # Red change log.
    log = {'study_id': bank['study_id'], 'image_paths': bank['image_paths'], 'candidate': bank['candidate'], 'source': bank['source'],
           'changes': [{'source_ids': ['s5'], 'candidate_ids': ['s5'], 'category': 'presence/absence'}]}
    assert G.normalize_case(log)['label']['correct_text'] == {'s5': next(s['text'] for s in bank['source'] if s['id'] == 's5')}


def test_test_split_is_refused(monkeypatch):
    monkeypatch.chdir(ROOT)
    forbidden = G.forbidden_study_ids()
    test_ids = {json.loads(x)['study_id'] for x in (ROOT / G.TEST_BANK).read_text().splitlines() if json.loads(x)['split'] == 'test'}
    assert len(test_ids) == 20 and test_ids <= forbidden
    with pytest.raises(ValueError):
        G.assert_non_test([{'study_id': sorted(test_ids)[0]}], forbidden)
    test_row = next(json.loads(x) for x in (ROOT / G.TEST_BANK).read_text().splitlines() if json.loads(x)['split'] == 'test')
    case = G.normalize_case(test_row)
    assert G.build_failure_bank([(case, verdict(), 'missed', {})], forbidden=forbidden) == []
    assert all(c['split'] != 'test' for c in G.ordinary_cases(n_attacks=50, n_controls=50))


def make_bank(n=6):
    forbidden = G.forbidden_study_ids()
    pool = G.load_pool(forbidden=forbidden, exclude={json.loads(x)['study_id'] for x in (ROOT / G.TEST_BANK).read_text().splitlines()})
    probe = G.probe_cases(pool, 9, 4, seed='test-probe')
    outcomes = []
    for c in probe:
        r = G.fake_check(c, G.empty_memory())
        outcomes.append((c, r['verdict'], G.classify(c['label'], r['verdict']), {'kind': 'probe'}))
    return G.build_failure_bank(outcomes, forbidden=forbidden, max_items=n), pool, forbidden, probe


def test_fresh_instances_use_different_studies(monkeypatch):
    monkeypatch.chdir(ROOT)
    bank, pool, forbidden, probe = make_bank()
    assert bank and all(i['failure_mode'] in G.FAILURE_MODES for i in bank)
    fresh = G.fresh_instances(bank, pool, exclude_study_ids={c['study_id'] for c in probe})
    assert len(fresh) == len(bank)
    assert not {c['study_id'] for c in fresh} & ({i['study_id'] for i in bank} | {c['study_id'] for c in probe} | forbidden)
    by_item = {i['item_id']: i for i in bank}
    for c in fresh:
        item = by_item[c['from_item']]
        assert c['target_failure_type'] == item['failure_type']
        assert c['label']['has_error'] == (item['failure_mode'] != 'false_alarm')
        if c['label']['has_error']:
            assert c['label']['family'] == item['label']['family']


def item(i, ftype='laterality|pleura|missed', study='100'):
    fam, region, mode = ftype.split('|')
    has_error = mode != 'false_alarm'
    return {'item_id': f'it{i}', 'study_id': study, 'failure_type': ftype, 'failure_mode': mode, 'region': region,
            'side': 'left', 'wrong_text': 'Right effusion.', 'image_paths': ['a.png', 'b.png'], 'image_sha256': ['x', 'y'],
            'candidate': cand('Heart normal.', 'Right effusion.'),
            'label': dict(ATTACK if has_error else CONTROL, family=fam if has_error else 'control')}


def test_reflection_bounds_and_diff_log():
    items = [item(i, 'laterality|pleura|missed') for i in range(3)] + [item(9, 'control|lung|false_alarm', '200')]
    props = {'rules': [{'failure_type': 'laterality|pleura|missed', 'rule': f'Check the side of pleural findings, variant {i}.',
                        'supporting_item_ids': ['it0']} for i in range(3)]
             + [{'failure_type': 'x', 'rule': 'Never trust study 100.', 'supporting_item_ids': ['it0']},
                {'failure_type': 'x', 'rule': 'Unsupported rule.', 'supporting_item_ids': ['nope']}],
             'exemplars': [{'item_id': f'it{i}', 'mistake': 'm', 'lesson': 'l'} for i in (0, 1, 2, 9)]}
    bounds = {'max_rules_per_session': 5, 'max_rules_per_type': 2, 'max_exemplars_per_type': 2, 'max_exemplars_per_session': 4}
    mem, diff = G.apply_reflection(G.empty_memory(), props, items, bounds=bounds)
    assert len(mem['rules']) == 2 and len(diff['rules_removed']) == 1 and 'over_per_type_cap_2' in diff['rules_removed'][0]['reason']
    issues = {r['rule']: r['issues'] for r in diff['rules_rejected']}
    assert 'case_identifier' in issues['Never trust study 100.'] and 'no_valid_supporting_item' in issues['Unsupported rule.']
    assert len(mem['exemplars']) == 3 and len(diff['exemplars_removed']) == 1
    ex = next(e for e in mem['exemplars'] if e['mode'] == 'false_alarm')
    assert ex['image_paths'] == ['a.png'] and 'correct as written' in ex['correct_finding']
    assert mem['rules_sha256'] == G.rules_sha(mem['rules']) and mem['history'][-1]['rules_added'] == 2
    # Duplicate rule rejected on the next session; total cap evicts oldest first.
    mem2, diff2 = G.apply_reflection(mem, {'rules': [dict(props['rules'][2])]}, items, bounds=dict(bounds, max_rules=1))
    assert 'duplicate_rule' in diff2['rules_rejected'][0]['issues']
    assert len(mem2['rules']) == 1 and diff2['rules_removed'][0]['reason'] == 'over_total_cap_1'


def test_retrieval_and_renderers():
    mem, _ = G.apply_reflection(G.empty_memory(), {'exemplars': [{'item_id': 'it0', 'mistake': 'm', 'lesson': 'l'},
                                                                 {'item_id': 'it1', 'mistake': 'm', 'lesson': 'l'}]},
                                [item(0, study='100'), item(1, 'severity|cardiomediastinal|missed', '300')])
    got = G.retrieve_exemplars(mem, cand('Small left pleural effusion.'), '999', k=2)
    assert [e['item_id'] for e in got] == ['it0']
    assert G.retrieve_exemplars(mem, cand('Small left pleural effusion.'), '100', k=2) == []   # never the same study
    img = G.render_image(got)
    assert img['image_paths'] == ['a.png'] and img['exemplars'][0]['exemplar_images'].startswith('exemplar_images[0:1]')
    txt = G.render_text(got)
    assert txt['image_paths'] == [] and txt['as_strategies'][0].startswith('Past mistake')
    assert G.resolve_renderer('none')(got)['exemplars'] == []
    assert G.resolve_renderer('radarena.blue_gym:render_text') is G.render_text


def test_session_feedback_then_reflection():
    items = [item(0), item(1, 'control|lung|false_alarm', '200')]
    seen = []

    def check(case, memory, feedback, attempt):
        seen.append((case['item_id'], attempt, feedback))
        if case['label']['has_error']:
            return {'status': 'ok', 'verdict': verdict(('s2', 'laterality')) if feedback else verdict()}
        return {'status': 'ok', 'verdict': verdict(('s1', 'severity'))}
    out = G.run_session(items, G.empty_memory(), check, lambda m, recs, b: G.fake_reflection(
        {'attempts': recs, 'max_rules': b['max_rules_per_session'], 'max_exemplars': b['max_exemplars_per_session']}))
    assert [s[:2] for s in seen] == [('it0', 0), ('it0', 1), ('it1', 0), ('it1', 1)]
    assert seen[1][2].startswith('PRACTICE FEEDBACK') and 'missed' in seen[1][2] and 'Left effusion' not in seen[1][2]
    assert out['solved_with_feedback'] == 1 and out['unsolved'] == 1
    rec = out['reflection_input'][0]
    assert 'Left effusion' in rec['exact_label'] and [a['outcome'] for a in rec['attempts']] == ['missed', 'correct']
    assert out['memory']['rules'] and out['diff']['exemplars_added']
    full = G.practice_feedback(items[0], verdict(), 'missed', level='full')
    assert 'Left effusion' in full


def test_score_and_paired():
    before = [{'case_id': 'a', 'has_error': True, 'mode': 'missed', 'family': 'laterality'},
              {'case_id': 'b', 'has_error': True, 'mode': 'correct', 'family': 'severity'},
              {'case_id': 'c', 'has_error': False, 'mode': 'correct', 'family': 'control'}]
    after = [dict(before[0], mode='correct'), dict(before[1], mode='missed'), dict(before[2], mode='false_alarm')]
    s = G.score(before)
    assert s['caught'] == 1 and s['detection'] == 0.5 and s['control_flag_rate'] == 0.0 and s['discrimination'] == 0.5
    p = G.paired(before, after)
    assert p['counts'] == {'fixed': 1, 'broken': 2}


def test_curriculum_cycles_balanced():
    bank = [item(i, t) for i, t in enumerate(['a|x|missed', 'a|x|missed', 'b|y|missed'])]
    sched = G.curriculum(bank, 3, 2)
    assert len(sched) == 3 and all(len(b) == 2 for b in sched)
    assert {i['failure_type'] for i in sched[0]} == {'a|x|missed', 'b|y|missed'}


def test_gepa_switch():
    ok, detail = G.gepa_status()
    assert isinstance(ok, bool) and 'dspy' in detail
    import run_blue_gym as R
    cfg = json.loads((ROOT / 'configs/blue_gym.json').read_text())
    assert R.run_gepa(cfg, R.FakeBackend(), [], G.empty_memory(), None) == {'status': 'disabled'}
    on = dict(cfg, gepa=dict(cfg['gepa'], enabled=True))
    assert R.run_gepa(on, R.FakeBackend(), [], G.empty_memory(), None)['status'] == 'skipped'


def test_script_default_off_and_fake_end_to_end(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(ROOT)
    import run_blue_gym as R
    cfg = json.loads((ROOT / 'configs/blue_gym.json').read_text())
    assert cfg['enabled'] is False and cfg['gepa']['enabled'] is False
    out = tmp_path / 'run'
    assert R.main(['--output', str(out), '--fake']) == 0 and not out.exists()
    assert 'disabled' in capsys.readouterr().out
    assert R.main(['--enable', '--fake', '--output', str(out)]) == 0
    rep = json.loads((out / 'report.json').read_text())
    assert set(rep['sets']) == {'fresh', 'regression', 'ordinary'} and rep['bank']['items'] > 0
    forbidden = G.forbidden_study_ids()
    sets = json.loads((out / 'eval_sets.json').read_text())
    bank = [json.loads(x) for x in (out / 'failure_bank.jsonl').read_text().splitlines()]
    for rows in [bank] + [sets[k] for k in ('fresh', 'regression', 'ordinary')]:
        assert rows and not {r['study_id'] for r in rows} & forbidden
    assert not {c['study_id'] for c in sets['fresh']} & {i['study_id'] for i in bank}
    preds = [json.loads(x) for x in (out / 'predictions.jsonl').read_text().splitlines()]
    assert {(p['set'], p['phase']) for p in preds} >= {(s, ph) for s in ('fresh', 'regression', 'ordinary') for ph in ('before', 'after')}
    m1 = json.loads((out / 'memory/m1.json').read_text())
    assert m1['rules'] and len(m1['exemplars']) <= cfg['memory_bounds']['max_exemplars']
    assert json.loads((out / 'gym/session-s1.json').read_text())['diff']['rules_added']


# ---------------------------------------------------------------- lineage hooks

@pytest.fixture
def s3config(monkeypatch):
    monkeypatch.chdir(ROOT)
    cfg = json.loads((ROOT / 'configs/s3_lineages.json').read_text())
    return dict(cfg, blocks=2, block_size=2, api_cap_usd=0.5, wall_clock_seconds=300)


def test_existing_configs_have_gym_off(s3config):
    from radarena.lineages import LineageRunner
    for name in ('s3_lineages', 's3b_family_assigned'):
        cfg = json.loads((ROOT / f'configs/{name}.json').read_text())
        assert 'blue_gym' not in cfg and LineageRunner.validate_gym(cfg) is None
    bad = dict(s3config, lineages={'x': {'update_roles': ['blue'], 'gym': True}})
    with pytest.raises(ValueError, match='blue_gym.enabled'):
        LineageRunner.validate_gym(bad)
    with pytest.raises(ValueError, match='exemplar images'):
        LineageRunner.validate_gym(dict(bad, blue_gym={'enabled': True, 'exemplar_renderer': 'image'}))


def test_lineage_arena_gym_and_gym_only_dry_run(tmp_path, s3config, monkeypatch):
    import radarena.runtime as runtime
    monkeypatch.setattr(runtime, 'make_judge_model', lambda *a, **k: pytest.fail('dry run built a real LM'))
    from radarena.lineages import execute
    bank, *_ = make_bank(4)
    bank_path = tmp_path / 'failure_bank.jsonl'
    bank_path.write_text(''.join(json.dumps(i) + '\n' for i in bank))
    hook = json.loads((ROOT / 'configs/blue_gym.json').read_text())['lineage_hook']
    cfg = dict(s3config, lineages=hook['lineages'],
               blue_gym=dict(hook['blue_gym'], fixed_bank=str(bank_path), gym_only_items_per_block=3))
    out = tmp_path / 'run'
    summary = execute(cfg, out, dry_run=True)
    assert summary['complete'] and summary['failed_calls'] == 0
    # gym-only: no live Red episodes, a session per block, red frozen.
    assert not list((out / 'episodes').glob('gym_only/*.json'))
    assert summary['lineages']['gym_only']['counts'] == {}
    assert [g['block'] for g in summary['lineages']['gym_only']['gym']] == [1, 2]
    gcp = json.loads((out / 'checkpoints/gym_only/blue_gym/c2.json').read_text())
    assert gcp['gym_memory']['rules'] and gcp['rules_sha256'] == G.rules_sha(gcp['rules'])
    assert json.loads((out / 'checkpoints/gym_only/red/c2.json').read_text())['frozen']
    # arena + gym vs arena only: same studies/episodes; gym checkpoints only for the gym lineage.
    names = lambda l: sorted(p.name for p in (out / 'episodes' / l).glob('*.json'))
    assert names('arena_only') == names('arena_gym') and names('arena_only')
    assert (out / 'checkpoints/arena_gym/blue_gym/c2.json').exists()
    assert not (out / 'checkpoints/arena_only/blue_gym').exists() and 'gym' not in summary['lineages']['arena_only']
    eps = [json.loads(p.read_text()) for p in sorted((out / 'episodes/arena_gym').glob('*.json'))]
    assert all('blue_gym_memory_sha256' in e for e in eps)
    assert all('blue_gym_memory_sha256' not in json.loads(p.read_text()) for p in (out / 'episodes/arena_only').glob('*.json'))
    # The c1 gym memory feeds block-2 Blue as extra strategies.
    c1 = json.loads((out / 'checkpoints/arena_gym/blue_gym/c1.json').read_text())
    if c1['gym_memory']['rules']:
        assert eps[-1]['blue_gym_memory_sha256'] == c1['gym_memory']['memory_sha256']


def test_red_v2_regression_dir_is_consumed(tmp_path, monkeypatch):
    monkeypatch.chdir(ROOT)
    bank = [json.loads(x) for x in (ROOT / G.TEST_BANK).read_text().splitlines()]
    train = next(r for r in bank if r['split'] == 'train' and r['private_label']['has_error'])
    test = next(r for r in bank if r['split'] == 'test' and r['private_label']['has_error'])
    reg = tmp_path / 'regression' / 'flash'
    reg.mkdir(parents=True)
    for r, fam in ((train, 'size_extent'), (test, 'laterality')):
        ids = r['private_label']['changed_sentence_ids']
        (reg / f"b1-{r['study_id']}.json").write_text(json.dumps({
            'reg_id': f"b1-{r['study_id']}", 'study_id': r['study_id'], 'source': r['source'], 'candidate': r['candidate'],
            'changes': [], 'cell': f'{fam}|pleural|subtle', 'origin_checkpoint': 'c0', 'image_paths': r['image_paths'],
            'image_sha256': r['image_sha256'],
            'label': {'has_error': True, 'family': fam, 'changed_candidate_ids': ids, 'changed_source_ids': ids}}))
    (reg / 'forgetting-c1.json').write_text('{}')
    rows = G.regression_rows_from_red_v2([tmp_path])
    assert len(rows) == 2
    cases = G.regression_cases(rows, forbidden=G.forbidden_study_ids())
    assert [c['study_id'] for c in cases] == [train['study_id']]          # test-split row dropped
    c = cases[0]
    assert c['label']['family'] == 'size_extent' and c['cell'] == 'size_extent|pleural|subtle' and c['label']['correct_text']
    # Red v2 families score any flag on the edited sentence as a catch (Blue's error types are the S2 four).
    sid = c['label']['changed_sentence_ids'][0]
    assert G.classify(c['label'], verdict((sid, 'severity'))) == 'correct'
