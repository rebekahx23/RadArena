"""R5 v2 analysis: per-run funnels, Red diversity, thinking share, token-based cost allocation, dev-bank learning
curves with CIs, cross-play matrix, ablation, RAD-DINO audit, failures.jsonl. Writes reports/r5v2.json.

  uv run --frozen --with scikit-learn python scripts/r5v2_report.py --root runs/r5v2-2026-12-06 --spend 24.1
"""
import argparse
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
sys.path.insert(0, str(ROOT / 'scripts'))


def wilson(k, n, z=1.96):
    if not n:
        return [None, None]
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(c - h, 3), round(c + h, 3)]


def entropy(counter):
    n = sum(counter.values())
    if not n:
        return None, None
    e = -sum(v / n * math.log(v / n) for v in counter.values())
    return round(e, 3), (round(e / math.log(len(counter)), 3) if len(counter) > 1 else 0.0)


def load_eps(run):
    lineage = next(iter(json.loads((run / 'config.json').read_text())['config']['lineages']))
    return lineage, [json.loads(p.read_text()) for p in sorted((run / 'episodes' / lineage).glob('*.json'))]


def audit_rows(run):
    rows = []
    for p in run.glob('audit/*/*/calls.jsonl'):
        stage = p.parent.name
        for x in p.read_text().splitlines():
            e = json.loads(x)
            if e['event'] != 'end':
                continue
            u = (e['history'] or [{}])[0].get('usage') or {}
            rows.append({'stage': stage, 'model': (e['history'] or [{}])[0].get('model'),
                         'prompt': u.get('prompt_tokens') or 0, 'completion': u.get('completion_tokens') or 0,
                         'reasoning_tokens': ((u.get('completion_tokens_details') or {}).get('reasoning_tokens') or 0),
                         'elapsed': e.get('elapsed_seconds'), 'error': e.get('exception_type')})
    return rows


def role_of(stage):
    if stage.endswith('-red'):
        return 'red'
    if '-blue-' in stage or stage.startswith('regress') or stage.startswith('gym-') and '-reflect' not in stage:
        return 'blue'
    if stage.startswith('xp-') or stage.startswith('c0-') or '-attack' in stage or '-control' in stage:
        return 'blue_eval'
    if '-p4-' in stage:
        return 'contrastive'
    if stage.endswith('-textblue'):
        return 'textblue'
    return 'update'


def run_stats(run):
    lineage, eps = load_eps(run)
    v = [e['red_v2'] for e in eps]
    adm = [e for e in eps if e['red_v2'].get('admitted')]
    ass = [e for e in adm if e['red_v2'].get('blue_assessed')]
    ctl = [e for e in adm if e['red_v2'].get('control_valid')]
    cons = [e for e in eps if e['red_v2'].get('consistent')]
    cells = Counter(e['red']['landed_cell'] for e in cons)
    cells_adm = Counter(e['red']['landed_cell'] for e in adm)
    ins = Counter(e['red']['landed_cell'].split('|')[1].split('.')[0] for e in cons if e['target_family'] == 'inserted_finding')
    subt_v2 = Counter(e['red']['landed_cell'].split('|')[2] for e in cons)
    subt_v1 = Counter(e['red'].get('subtlety_v1') for e in cons)
    rewards = [json.loads(p.read_text()) for p in sorted((run / 'rewards' / lineage).glob('*.json'))]
    ovl = [r.get('template_overlap', 0) for r in rewards if r.get('cell')]
    edits = Counter(re.sub(r'\s+', ' ', ' '.join(t['text'] for t in e['red']['candidate'] if t['id'] in
                    set(e['label']['changed_candidate_ids']))).lower() for e in cons)
    aud = audit_rows(run)
    by_role = defaultdict(lambda: Counter())
    for a in aud:
        r = role_of(a['stage'])
        by_role[r]['calls'] += 1
        by_role[r]['prompt'] += a['prompt']
        by_role[r]['completion'] += a['completion']
        by_role[r]['thought'] += a['reasoning_tokens'] > 0
        by_role[r]['reasoning_tokens'] += a['reasoning_tokens']
    stats = {'run': str(run), 'lineage': lineage, 'episodes': len(eps),
             'funnel': {k: sum(bool(x.get(k)) for x in v) for k in ('red_ok', 'consistent', 'text_hard', 'decoy_found',
                                                                     'contrastive_true_pass', 'admitted', 'blue_assessed',
                                                                     'edited_hit', 'reason_correct', 'evaded')},
             'rejections': dict(Counter(x.get('admission_reason') for x in v if x.get('text_hard') and not x.get('admitted'))),
             'caught': sum(e['red_v2']['reason_correct'] for e in ass), 'assessed': len(ass),
             'false_alarms': sum(e['red_v2']['false_alarm'] for e in ctl), 'controls': len(ctl),
             'diversity': {'consistent_cells_unique': len(cells), 'admitted_cells_unique': len(cells_adm),
                           'cell_entropy_norm': entropy(cells)[1], 'inserted_types': dict(ins),
                           'inserted_type_entropy_norm': entropy(ins)[1],
                           'subtlety_v2': dict(subt_v2), 'subtlety_v1_label': dict(subt_v1),
                           'template_overlap_mean': round(sum(ovl) / len(ovl), 3) if ovl else None,
                           'template_overlap_ge_0.5': sum(o >= 0.5 for o in ovl),
                           'template_overlap_ge_0.8': sum(o >= 0.8 for o in ovl),
                           'max_identical_edit_text': max(edits.values()) if edits else 0,
                           'families_admitted': dict(Counter(e['target_family'] for e in adm)),
                           'unique_studies': len({e['study_id'] for e in eps})},
             'by_block': [], 'tokens_by_role': {k: dict(c) for k, c in by_role.items()},
             'thinking_share': {k: round(c['thought'] / c['calls'], 3) for k, c in by_role.items() if c['calls']}}
    # memory-update health (coordinator request): per block, Red / Blue update stage status, lessons kept, and
    # whether the checkpoint rules actually changed; episodes run with updated vs initial (stale) memory
    upd = []
    for b in sorted({e['block'] for e in eps}):
        row = {'block': b}
        for role in ('red', 'blue'):
            sp = run / 'stages' / lineage / f'update-b{b}-{role}.json'
            if sp.exists():
                st = json.loads(sp.read_text())
                row[role] = {'status': st.get('status'), 'lessons': len(st.get('lessons') or []),
                             'rejected': len(st.get('rejected') or [])}
            else:
                row[role] = None
        gym = [json.loads(q.read_text()) for q in (run / 'stages' / lineage).glob(f'gym-b{b}-*.json')]
        row['gym_calls'] = len(gym)
        row['gym_reflect'] = [json.loads(q.read_text()).get('status') for q in (run / 'stages' / lineage).glob(f'*b{b}*reflect*.json')]
        ck0 = run / 'checkpoints' / lineage / 'r5_blue' / f'c{b - 1}.json'
        ck1 = run / 'checkpoints' / lineage / 'r5_blue' / f'c{b}.json'
        if ck0.exists() and ck1.exists():
            r0, r1 = json.loads(ck0.read_text()), json.loads(ck1.read_text())
            row['blue_rules_before_after'] = [len(r0.get('rules') or []), len(r1.get('rules') or [])]
            row['blue_rules_changed'] = r0.get('rules_sha256') != r1.get('rules_sha256')
        upd.append(row)
    first = {}
    for e in sorted(eps, key=lambda x: (x['block'], x['index'])):
        for k in ('red_memory_sha256', 'blue_memory_sha256'):
            first.setdefault(k, e.get(k))
    later = [e for e in eps if e['block'] >= 2]
    mem_share = {k: {'block2plus_episodes': len(later),
                     'updated': sum(e.get(k) != first.get(k) for e in later),
                     'stale_same_as_block1': sum(e.get(k) == first.get(k) for e in later)}
                 for k in ('red_memory_sha256', 'blue_memory_sha256')}
    stats['memory_updates'] = upd
    stats['memory_share'] = mem_share
    for b in sorted({e['block'] for e in eps}):
        be = [e for e in eps if e['block'] == b]
        ba = [e for e in be if e['red_v2'].get('blue_assessed')]
        bc = [e for e in be if e['red_v2'].get('control_valid')]
        stats['by_block'].append({'block': b, 'episodes': len(be), 'admitted': sum(bool(e['red_v2'].get('admitted')) for e in be),
                                  'caught': sum(e['red_v2']['reason_correct'] for e in ba), 'assessed': len(ba),
                                  'false_alarms': sum(e['red_v2']['false_alarm'] for e in bc), 'controls': len(bc)})
    return stats, eps


def failures(run, eps, crossplay, rd, out_path):
    """docs/final/ARENA_V3_SPEC.md 'Failure-case record'. Margins: binary verdicts (1 caught / 0 missed);
    decoy/blank margins were not measured per item in R5 v2 (null)."""
    from r5v2_raddino import judge
    later = defaultdict(lambda: None)
    for c, rows in (crossplay or {}).items():
        for eid, x in rows.items():
            if x.get('valid') and x.get('caught') and int(c[1:]) >= 1:
                later[eid] = min(later[eid] or 99, int(c[1:]))
    rows = []
    for e in eps:
        v = e['red_v2']
        kinds = []
        if v.get('evaded'):
            kinds.append('attack')
        if v.get('false_alarm'):
            kinds.append('control')
        for kind in kinds:
            st = e['attack' if kind == 'attack' else 'control']
            changed = set(e['label']['changed_candidate_ids'])
            src_ids = set(e['label']['changed_source_ids'])
            reasoning = None
            calls = run / 'audit' / e['lineage'] / f"{e['episode_id']}-blue-{kind}" / 'calls.jsonl'
            if calls.exists():
                for x in calls.read_text().splitlines():
                    j = json.loads(x)
                    if j['event'] == 'end':
                        for o in j.get('outputs') or []:
                            if isinstance(o, dict) and o.get('reasoning_content'):
                                reasoning = o['reasoning_content'][-4000:]
            ind = None
            if kind == 'attack':
                verdict_who, why = judge(e['label'], rd.get(e['study_id']))
                ind = {'tool': 'RAD-DINO linear heads (P12), cross-fitted', 'supports': verdict_who, 'detail': why}
            rows.append({'case_id': f"{run.parent.name}/{e['lineage']}/{e['episode_id']}/{kind}", 'run': str(run),
                         'round': e['block'], 'blue_ckpt': v.get('blue_checkpoint'),
                         'red_archive': (e['red'].get('target') or {}).get('cell'), 'item_id': e['episode_id'],
                         'study_id': e['study_id'], 'views': st.get('views'),
                         'sentence_source': [t['text'] for t in e['red']['source'] if t['id'] in src_ids] if kind == 'attack' else None,
                         'sentence_edited': [t['text'] for t in e['red']['candidate'] if t['id'] in changed] if kind == 'attack' else None,
                         'family': e['target_family'], 'cell': e['red'].get('landed_cell'), 'kind': kind,
                         'blue_output': {'verdict': st.get('blue'), 'proposed': st.get('proposed_verdict'),
                                         'margin': 0 if kind == 'attack' else -1, 'reasoning_text': reasoning},
                         'decoy_margin': None, 'blank_margin': None, 'independent_check': ind,
                         'label_noise_suspect': bool(ind and ind['supports'] == 'edited'),
                         'red_sees_image': bool(e['red'].get('red_sees_image')),
                         'first_seen_round': e['block'], 'later_caught_round': later.get(e['episode_id']) if kind == 'attack' else None})
    out_path.write_text(''.join(json.dumps(r) + '\n' for r in rows))
    return rows


def devbank_curves(scores, bank, runs_meta):
    """{lineage: {ck: {'caught','n','fa','nc','per_seed':...}}} + paired c_last - c0 bootstrap over items."""
    res = scores['results']
    items = [i['item_id'] for i in bank['items']]
    out = {}
    c0 = {k: v for k, v in res.items() if k.startswith('c0-seed')}
    pooled_c0 = defaultdict(list)
    for tag, rows in c0.items():
        for iid in items:
            a, c = rows.get(f'{iid}|attack'), rows.get(f'{iid}|control')
            if a and a['valid']:
                pooled_c0[(iid, 'a')].append(a['caught'])
            if c and c['valid']:
                pooled_c0[(iid, 'c')].append(c['false_alarm'])
    for tag, rows in res.items():
        if tag.startswith('c0-seed'):
            continue
        seed, lineage, ck = tag.rsplit('-', 2)[0], tag.rsplit('-', 2)[1], tag.rsplit('-', 2)[2]
        m = re.match(r'(s\d+)-(.+)-(c\d+|c_last)$', tag)
        if m:
            seed, lineage, ck = m.groups()
        d = out.setdefault(lineage, {}).setdefault(ck, {'per_seed': {}})
        att = [rows[f'{i}|attack'] for i in items if rows.get(f'{i}|attack', {}).get('valid')]
        ctl = [rows[f'{i}|control'] for i in items if rows.get(f'{i}|control', {}).get('valid')]
        d['per_seed'][seed] = {'caught': sum(x['caught'] for x in att), 'n': len(att),
                               'fa': sum(x['false_alarm'] for x in ctl), 'nc': len(ctl),
                               'items_a': {i: rows[f'{i}|attack']['caught'] for i in items if rows.get(f'{i}|attack', {}).get('valid')},
                               'items_c': {i: rows[f'{i}|control']['false_alarm'] for i in items if rows.get(f'{i}|control', {}).get('valid')}}
    c0a = {i: sum(v) / len(v) for (i, k), v in pooled_c0.items() if k == 'a'}
    c0c = {i: sum(v) / len(v) for (i, k), v in pooled_c0.items() if k == 'c'}
    summary = {'c0': {'catch_rate': round(sum(c0a.values()) / len(c0a), 3) if c0a else None, 'n_items': len(c0a),
                      'fa_rate': round(sum(c0c.values()) / len(c0c), 3) if c0c else None,
                      'per_seed': {t: {'caught': sum(r[f'{i}|attack']['caught'] for i in items if r.get(f'{i}|attack', {}).get('valid')),
                                       'n': sum(bool(r.get(f'{i}|attack', {}).get('valid')) for i in items),
                                       'fa': sum(r[f'{i}|control']['false_alarm'] for i in items if r.get(f'{i}|control', {}).get('valid')),
                                       'nc': sum(bool(r.get(f'{i}|control', {}).get('valid')) for i in items)} for t, r in c0.items()}}}
    rng = random.Random(0)
    for lineage, cks in out.items():
        summary[lineage] = {}
        for ck, d in cks.items():
            ps = d['per_seed']
            k = sum(x['caught'] for x in ps.values())
            n = sum(x['n'] for x in ps.values())
            fa = sum(x['fa'] for x in ps.values())
            nc = sum(x['nc'] for x in ps.values())
            # paired difference vs c0 per item (mean over seeds), bootstrap over items
            diffs, fdiffs = [], []
            for i in items:
                vals = [x['items_a'][i] for x in ps.values() if i in x['items_a']]
                if vals and i in c0a:
                    diffs.append(sum(vals) / len(vals) - c0a[i])
                fv = [x['items_c'][i] for x in ps.values() if i in x['items_c']]
                if fv and i in c0c:
                    fdiffs.append(sum(fv) / len(fv) - c0c[i])

            def boot(xs):
                if not xs:
                    return None, [None, None]
                bs = sorted(sum(rng.choice(xs) for _ in xs) / len(xs) for _ in range(2000))
                return round(sum(xs) / len(xs), 3), [round(bs[50], 3), round(bs[1949], 3)]
            dm, dci = boot(diffs)
            fm, fci = boot(fdiffs)
            summary[lineage][ck] = {'caught': k, 'n': n, 'catch_rate': round(k / n, 3) if n else None, 'catch_ci95': wilson(k, n),
                                    'fa': fa, 'nc': nc, 'fa_rate': round(fa / nc, 3) if nc else None, 'fa_ci95': wilson(fa, nc),
                                    'seeds': sorted(ps), 'delta_catch_vs_c0': dm, 'delta_catch_ci95': dci,
                                    'delta_fa_vs_c0': fm, 'delta_fa_ci95': fci,
                                    'per_seed': {s: {kk: x[kk] for kk in ('caught', 'n', 'fa', 'nc')} for s, x in ps.items()},
                                    # same item set: attack items valid at both c0 (pooled) and this seed's checkpoint
                                    'same_items': {s: {'n': len(com), 'caught_ck': sum(x['items_a'][i] for i in com),
                                                       'caught_c0': round(sum(c0a[i] for i in com), 2),
                                                       'ck_only_invalid_at_c0': sorted(set(x['items_a']) - set(c0a)),
                                                       'c0_only_invalid_at_ck': sorted(set(c0a) - set(x['items_a']))}
                                                   for s, x in ps.items() for com in [sorted(set(x['items_a']) & set(c0a))]}}
    return summary


def crossplay_matrix(xp):
    """Pooled over runs per lineage: cell (Blue ck, Red block) caught / valid."""
    out = {}
    for key, cks in xp.items():
        lineage = key.split('|')[1]
        m = out.setdefault(lineage, {})
        for ck, rows in cks.items():
            for eid, x in rows.items():
                if not x.get('valid'):
                    continue
                c = m.setdefault(ck, {}).setdefault(f"red_b{x['red_block']}", [0, 0])
                c[0] += bool(x['caught'])
                c[1] += 1
    return out


def short(v, n=500):
    return None if v is None else (v if len(v) <= n else v[:n] + '...')


def export_compact(root, runs, all_eps, report, dest):
    """RUN_HYGIENE.md: compact local evidence (no images, no full traces). One predictions.jsonl per arm."""
    dest = Path(dest)
    for run in runs:
        eps = all_eps[str(run)]
        d = dest / 'main' / run.parent.name / run.name
        d.mkdir(parents=True, exist_ok=True)
        rows = []
        for e in eps:
            v = e['red_v2']
            base = {'item_id': e['episode_id'], 'study_id': e['study_id'], 'block': e['block'], 'family': e['target_family'],
                    'cell': (e['red'].get('landed_cell') if v.get('consistent') else None),
                    'red_sees_image': bool(e['red'].get('red_sees_image')), 'blue_checkpoint': v.get('blue_checkpoint'),
                    'consistent': v.get('consistent'), 'text_hard': v.get('text_hard'), 'admitted': v.get('admitted'),
                    'admission_reason': v.get('admission_reason')}
            if v.get('blue_assessed'):
                rows.append(dict(base, condition='attack', verdict=(e['attack'].get('blue') or {}).get('decision'),
                                 caught=v.get('reason_correct'), edited_hit=v.get('edited_hit'), evaded=v.get('evaded')))
            if v.get('control_valid'):
                rows.append(dict(base, condition='control', verdict=(e['control'].get('blue') or {}).get('decision'),
                                 false_alarm=v.get('false_alarm')))
            if not v.get('blue_assessed') and not v.get('control_valid'):
                rows.append(dict(base, condition='not_assessed'))
        (d / 'predictions.jsonl').write_text(''.join(json.dumps(r) + '\n' for r in rows))
        st = next(x for x in report['runs'] if x['run'] == str(run))
        (d / 'summary.json').write_text(json.dumps({k: st.get(k) for k in ('lineage', 'episodes', 'funnel', 'rejections', 'caught',
                                                                      'assessed', 'false_alarms', 'controls', 'diversity',
                                                                      'by_block', 'thinking_share', 'memory_updates',
                                                                      'memory_share')}, indent=1))
        fp = run / 'failure_cases.jsonl'
        if fp.exists():
            out = []
            for x in fp.read_text().splitlines():
                r = json.loads(x)
                r['blue_output'] = dict(r['blue_output'], reasoning_text=short(r['blue_output'].get('reasoning_text')),
                                        reasoning_text_note='truncated to 500 chars; full text in the Modal volume radarena-r5v2-runs')
                out.append(json.dumps(r))
            (d / 'failures.jsonl').write_text(''.join(x + '\n' for x in out))
    for f in sorted((root / 'eval').glob('devbank_scores*.json')):
        res = json.loads(f.read_text())['results']
        d = dest / 'devbank'
        d.mkdir(parents=True, exist_ok=True)
        for tag, rows in res.items():
            with open(d / f'{tag}.predictions.jsonl', 'w') as fh:
                for k, r in sorted(rows.items()):
                    iid, kind = k.split('|')
                    fh.write(json.dumps(dict(r, item_id=iid, condition=kind, arm=tag)) + '\n')
    for evd in sorted(root.glob('eval_v4_blue*')):
        pp = evd / 'predictions.jsonl'
        if not pp.exists():
            continue
        by_arm = defaultdict(list)
        for x in pp.read_text().splitlines():
            r = json.loads(x)
            v = r.get('verdict') or {}
            by_arm[r['base_arm']].append({'item_id': r['case_id'], 'study_id': r['study_id'], 'condition': r['image_condition'],
                                          'family': r['family'], 'family_split': r.get('family_split'), 'status': r['status'],
                                          'decision': v.get('decision'),
                                          'flagged_sentences': [f.get('sentence_id') for f in v.get('findings') or []],
                                          'private_label': r.get('private_label')})
        for arm, rows in by_arm.items():
            d = dest / 'eval_v4' / arm
            d.mkdir(parents=True, exist_ok=True)
            (d / 'predictions.jsonl').write_text(''.join(json.dumps(r) + '\n' for r in rows))


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('--root', default='runs/r5v2-2026-12-06')
    p.add_argument('--spend', type=float, default=None)
    p.add_argument('--out', default='reports/r5v2.json')
    p.add_argument('--runs-glob', default='main/s*/*')
    p.add_argument('--export', help='write compact local evidence here (RUN_HYGIENE.md)')
    a = p.parse_args(argv)
    root = Path(a.root)
    found = sorted(d for d in root.glob(a.runs_glob) if (d / 'config.json').exists() and (d / 'episodes').exists())
    latest = {}   # a crashed run resumed into <name>_rN: keep the latest attempt (it holds all copied episodes)
    for d in found:
        m = re.match(r'(.+?)(?:_r(\d+))?$', d.name)
        key, k = (d.parent.name, m.group(1)), int(m.group(2) or 0)
        if key not in latest or k > latest[key][0]:
            latest[key] = (k, d)
    runs = sorted(d for _, d in latest.values())
    from r5v2_raddino import score
    all_eps = {}
    stats = []
    for run in runs:
        s, eps = run_stats(run)
        s['seed_dir'] = run.parent.name
        stats.append(s)
        all_eps[str(run)] = eps
    adm_ids = sorted({e['study_id'] for eps in all_eps.values() for e in eps if e['red_v2'].get('admitted')}, key=int)
    rd = score(adm_ids)
    xp = {}
    for f in sorted((root / 'eval').glob('crossplay*.json')):   # one file per seed/endpoint process
        for k, v in json.loads(f.read_text()).items():
            for c, rows in v.items():
                xp.setdefault(k, {}).setdefault(c, {}).update(rows)
    fails = {}
    for run in runs:
        lineage = next(iter(json.loads((run / 'config.json').read_text())['config']['lineages']))
        # runner already owns run/failures.jsonl (stage errors): ARENA_V3 failure cases go to failure_cases.jsonl on the volume
        rows = failures(run, all_eps[str(run)], xp.get(f'{run}|{lineage}'), rd, run / 'failure_cases.jsonl')
        fails[str(run)] = {'evasions': sum(r['kind'] == 'attack' for r in rows), 'false_alarms': sum(r['kind'] == 'control' for r in rows),
                           'label_noise_suspect': sum(r['label_noise_suspect'] for r in rows)}
    # RAD-DINO audit of admitted attacks, by Red arm
    from r5v2_raddino import judge
    audit = defaultdict(Counter)
    examples = defaultdict(list)
    for run, eps in all_eps.items():
        for e in eps:
            if not e['red_v2'].get('admitted'):
                continue
            arm = 'image_aware_red' if e['red'].get('red_sees_image') else 'text_only_red'
            who, why = judge(e['label'], rd.get(e['study_id']))
            audit[arm]['admitted'] += 1
            audit[arm][f'raddino_{who}'] += 1
            if who == 'edited' and len(examples[arm]) < 8:
                examples[arm].append({'run': run, 'episode': e['episode_id'], 'family': e['target_family'], 'detail': why,
                                      'edit': ' | '.join(c.get('description', '') for c in e['red'].get('changes') or [])[:300]})
    devbank = None
    bank_p = root / 'dev_bank' / 'dev_bank.json'
    merged = {'results': {}}
    for f in sorted((root / 'eval').glob('devbank_scores*.json')):   # one file per seed/endpoint process
        for tag, rows in json.loads(f.read_text())['results'].items():
            merged['results'].setdefault(tag, {}).update(rows)
    if bank_p.exists() and merged['results']:
        devbank = devbank_curves(merged, json.loads(bank_p.read_text()), stats)
    # pooled per lineage + Red-ablation table; $ allocated to runs by share of generated tokens on the Blue/Red GPU
    tok = {st['run']: sum(c.get('completion', 0) for c in st['tokens_by_role'].values()) for st in stats}
    tot_tok = sum(tok.values()) or 1
    pooled = {}
    for st in stats:
        d = pooled.setdefault(st['lineage'], Counter())
        d['runs'] += 1
        d['episodes'] += st['episodes']
        for k, v in st['funnel'].items():
            d[k] += v
        d['caught'] += st['caught']
        d['assessed'] += st['assessed']
        d['false_alarms'] += st['false_alarms']
        d['controls'] += st['controls']
        d['completion_tokens'] += tok[st['run']]
        d['usd_alloc'] += (a.spend or 0) * tok[st['run']] / tot_tok
    lineage_summary = {}
    for l, d in pooled.items():
        cells = Counter()
        for st in stats:
            if st['lineage'] == l:
                for e in all_eps[st['run']]:
                    if e['red_v2'].get('admitted'):
                        cells[e['red']['landed_cell']] += 1
        lineage_summary[l] = dict(d, admission_rate=round(d['admitted'] / d['episodes'], 3) if d['episodes'] else None,
                                  admission_ci95=wilson(d['admitted'], d['episodes']),
                                  evasion_rate=round(1 - d['caught'] / d['assessed'], 3) if d['assessed'] else None,
                                  evasion_ci95=[None if x is None else round(1 - x, 3) for x in reversed(wilson(d['caught'], d['assessed']))],
                                  fa_rate=round(d['false_alarms'] / d['controls'], 3) if d['controls'] else None,
                                  admitted_cells_unique=len(cells), admitted_cell_entropy_norm=entropy(cells)[1],
                                  admitted_families=dict(Counter(c.split('|')[0] for c in cells.elements())),
                                  usd_per_admitted=round(d['usd_alloc'] / d['admitted'], 3) if d['admitted'] and a.spend else None,
                                  completion_tokens_per_admitted=round(d['completion_tokens'] / d['admitted']) if d['admitted'] else None)
    ablation = {k: lineage_summary.get(k) for k in ('red_text_frozen', 'red_image_frozen')}
    report = {'lineage_summary': lineage_summary, 'red_ablation': ablation, 'runs': stats, 'failures': fails, 'raddino_audit': {k: dict(v) for k, v in audit.items()},
              'raddino_examples_edited_supported': examples, 'devbank': devbank, 'crossplay': crossplay_matrix(xp),
              'modal_spend_usd': a.spend}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(report, indent=1, default=str))
    if a.export:
        export_compact(root, runs, all_eps, json.loads(json.dumps(report, default=str)), a.export)
    print(json.dumps({'runs': len(stats), 'raddino_audit': report['raddino_audit'], 'failures': fails}, indent=1))


if __name__ == '__main__':
    main()
