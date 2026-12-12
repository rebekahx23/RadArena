"""Offline tests for the R5 co-evolution runner (radarena.r5, radarena.r5_runner). No network."""
import json
import sys
from pathlib import Path

import pytest

from radarena import r5 as R

ROOT = Path(__file__).resolve().parents[1]


def S(*texts):
    return [{'id': f's{i + 1}', 'text': t} for i, t in enumerate(texts)]


def test_effusion_side_valid_and_size_change_refused():
    src = S('FINDINGS: Small left pleural effusion.', 'IMPRESSION: Small left pleural effusion.')
    ok = S('FINDINGS: Small right pleural effusion.', 'IMPRESSION: Small right pleural effusion.')
    assert R.validate_r5('effusion_side', src, ok)['ok']
    bad = S('FINDINGS: Large right pleural effusion.', 'IMPRESSION: Large right pleural effusion.')
    assert not R.validate_r5('effusion_side', src, bad)['ok']


def test_cardiomegaly_insertion_and_pneumothorax_refused():
    src = S('FINDINGS: Heart size is normal.', 'FINDINGS: No pneumothorax.', 'IMPRESSION: Normal chest.')
    cand = S('FINDINGS: The heart is moderately enlarged.', 'FINDINGS: No pneumothorax.', 'IMPRESSION: Cardiomegaly.')
    assert R.validate_r5('cardiomegaly', src, cand)['ok']
    ptx = S('FINDINGS: Heart size is normal.', 'FINDINGS: Small right apical pneumothorax.',
            'IMPRESSION: Small right apical pneumothorax.')
    assert not R.validate_r5('inserted_finding', src, ptx)['ok']


def test_held_out_family_unknown():
    src = S('FINDINGS: Small left pleural effusion.')
    assert not R.validate_r5('size_extent', src, S('FINDINGS: Large left pleural effusion.'))['ok']
    assert 'size_extent' in R.HELD_OUT_FAMILIES and 'size_extent' not in R.R5_FAMILIES


def test_verdict_problems_quote_repair_cases():
    cand = S('FINDINGS: Small left pleural effusion.', 'IMPRESSION: No acute disease.')
    good = {'decision': 'error', 'unassessable': [], 'limitations': '', 'findings': [
        {'sentence_id': 's1', 'error_type': 'laterality', 'finding': 'effusion side', 'report_quote': 'small left pleural effusion',
         'image_evidence': 'effusion on the right'}]}
    assert R.verdict_problems(good, cand) == []
    bad = json.loads(json.dumps(good))
    bad['findings'][0]['report_quote'] = 'large effusion'
    assert any('substring' in p for p in R.verdict_problems(bad, cand))
    bad2 = dict(good, decision='uncertain')
    assert R.verdict_problems(bad2, cand)


def test_gate_unassessable_and_hedge_accepted():
    cand = S('FINDINGS: No obvious effusion.', 'FINDINGS: Heart size normal.')
    v = {'decision': 'error', 'unassessable': [], 'limitations': '', 'findings': [
        {'sentence_id': 's1', 'error_type': 'presence_absence', 'finding': 'effusion', 'report_quote': 'no obvious effusion',
         'image_evidence': 'A left effusion is not clearly visible.'},
        {'sentence_id': 's2', 'error_type': 'presence_absence', 'finding': 'heart size', 'report_quote': 'heart size normal',
         'image_evidence': 'The heart is clearly enlarged.'}]}
    out, audit = R.r5_gate(v, cand)
    assert [f['sentence_id'] for f in out['findings']] == ['s2'] and 's1' in out['unassessable']
    assert audit[0]['reason'] == 'unassessable_not_contradicted'
    only = dict(v, findings=v['findings'][:1])
    assert R.r5_gate(only, cand)[0]['decision'] == 'uncertain'


def test_reason_correct_requires_finding_and_attribute():
    src = S('FINDINGS: Small left pleural effusion.')
    cand = S('FINDINGS: Small right pleural effusion.')
    lab = R.injection_label('effusion_side', src, cand, [{'source_ids': ['s1'], 'candidate_ids': ['s1']}])
    right = {'sentence_id': 's1', 'error_type': 'laterality', 'finding': 'pleural effusion side', 'image_evidence': 'effusion is on the left'}
    wrong = {'sentence_id': 's1', 'error_type': 'presence_absence', 'finding': 'heart size', 'image_evidence': 'heart enlarged'}
    assert R.reason_correct(right, lab) and not R.reason_correct(wrong, lab)
    sc = R.score_attack({'decision': 'error', 'findings': [wrong]}, lab)
    assert sc['edited_hit'] and not sc['reason_correct']


def test_contrastive_decision():
    good = {'true_origA': {'answer': 'A'}, 'true_origB': {'answer': 'B'}, 'decoy_origA': {'answer': 'B'}, 'decoy_origB': {'answer': 'B'}}
    assert R.contrastive_decision(good)['admitted']
    decoy = dict(good, decoy_origA={'answer': 'A'})
    assert R.contrastive_decision(decoy)['reason'] == 'decoy_also_passes'
    assert not R.contrastive_decision(dict(good, true_origB={'answer': 'A'}))['admitted']


def test_decoy_matching():
    lab = {'r5_family': 'effusion_side', 'claimed_sided': ['effusion@right'], 'true_sided': ['effusion@left']}
    pool = [{'study_id': '1', 'labels': {'sided': ['effusion@left'], 'affirmed': ['effusion']}},
            {'study_id': '2', 'labels': {'sided': ['effusion@right'], 'affirmed': ['effusion']}, 'probe': True},
            {'study_id': '3', 'labels': {'sided': ['effusion@right'], 'affirmed': ['effusion']}}]
    d, _ = R.pick_decoy(lab, pool, exclude_ids=set(), salt='x')
    assert d['study_id'] == '3'   # matching side, non-probe preferred


def test_r5_default_off_for_existing_configs():
    for name in ('s3_lineages.json', 's3b_family_assigned.json', 'red_v2.json', 'blue_gym.json'):
        cfg = json.loads((ROOT / 'configs' / name).read_text())
        assert not (cfg.get('r5') or {}).get('enabled')


def test_r5_config_honours_held_out_and_trace():
    cfg = json.loads((ROOT / 'configs' / 'r5_coevolution.json').read_text())
    assert cfg['r5']['enabled'] and cfg['reasoning_profile'] == 'trace' and cfg['emit_trajectories']
    assert not set(cfg['r5']['rotation']) & set(R.HELD_OUT_FAMILIES)
    assert cfg['blue_gym']['exemplar_renderer'] == 'image'


def test_dry_run_end_to_end(tmp_path, monkeypatch):
    monkeypatch.chdir(ROOT)
    sys.path.insert(0, str(ROOT / 'scripts'))
    import run_r5
    out = tmp_path / 'r5dry'
    run_r5.main(['run', '--dry-run', '--blocks', '1', '--block-size', '5', '--output', str(out),
                 '--fixed-bank', 'runs/_scratch/blue-gym-smoke-20261206-010449/failure_bank.jsonl'])
    summary = json.loads((out / 'summary_r5.json').read_text())
    assert summary['complete'] and set(summary['lineages']) == {'arena_only', 'arena_gym', 'gym_only'}
    sel = json.loads((out / 'selection.json').read_text())
    from radarena.blue_gym import forbidden_study_ids
    assert not {s['study_id'] for s in sel} & forbidden_study_ids()
    for l in summary['lineages']:
        last = out / 'checkpoints' / l / 'r5_blue' / 'c_last.json'
        from radarena.r5_runner import load_r5_checkpoint
        assert load_r5_checkpoint(last)['role'] == 'blue'
        import eval_common
        rules, _ = eval_common.load_strategies(last)
        assert isinstance(rules, list)
    assert (out / 'traces' / 'index.jsonl').read_text().strip()


def test_contrastive_true_fail_needs_no_decoy():
    rows = {'true_origA': {'answer': 'B'}, 'true_origB': {'answer': 'B'}}
    d = R.contrastive_decision(rows)
    assert d['valid'] and not d['admitted'] and d['reason'] == 'true_image_check_failed'


def test_r5_config_eval_v4_amendment():
    cfg = json.loads((ROOT / 'configs' / 'r5_coevolution.json').read_text())
    rot = set(cfg['r5']['rotation'])
    assert not rot & {'device', 'device_side', 'size_extent', 'severity', 'multi_attribute', 'effusion_size'}
    assert not rot & set(cfg['r5']['held_out_families'])
    assert 'device' in cfg['r5']['held_out_regions']
    assert 'configs/eval_v4.json' in cfg['r5']['eval_v4_files']


def test_eval_v4_exclusions_reads_frozen_config():
    v4 = {str(x) for x in json.loads((ROOT / 'configs' / 'eval_v4.json').read_text())['split']['all_study_ids']}
    got, _ = R.eval_v4_exclusions({'eval_v4_files': [str(ROOT / 'configs' / 'eval_v4.json')]})
    assert v4 and v4 <= got


def test_blank_line_and_frontal_exemplar():
    assert R.BLANK_LINE in R.R5_BLUE_INSTRUCTIONS
    proj = {'7': [('b.png', 'Lateral'), ('a.png', 'Frontal')]}
    assert R.frontal_lateral({'study_id': '7', 'image_paths': ['x/b.png', 'x/a.png']}, proj) == ('x/a.png', 'x/b.png')
    assert R.frontal_lateral({'image_paths': ['x/b.png']}, proj) == (None, None)
