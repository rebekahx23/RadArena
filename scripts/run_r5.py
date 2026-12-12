"""R5 co-evolution launcher (docs/final/R5_COEVOLUTION.md).

One process per lineage (lead-session instruction): each gets its own run dir and audited cap.
  uv run --frozen python scripts/run_r5.py run --lineage arena_only --output runs/r5-coevolution-2026-12-06/arena_only --api-cap 2.7
  uv run --frozen python scripts/run_r5.py run --dry-run --blocks 1 --block-size 4 --output runs/_scratch/r5-dry
  uv run --frozen python scripts/run_r5.py build-bank --runs <run dirs> --out <dir>/failure_bank.jsonl
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))


def cmd_run(a):
    from radarena.lineages import execute
    config = json.loads(a.config.read_text())
    if a.resume_from:
        config = dict(json.loads((a.resume_from / 'config.json').read_text())['config'])
        if a.api_cap is not None:
            config['api_cap_usd'] = a.api_cap
    else:
        if a.lineage:
            unknown = set(a.lineage) - set(config['lineages'])
            if unknown:
                raise SystemExit(f'unknown lineages {sorted(unknown)}')
            config['lineages'] = {l: v for l, v in config['lineages'].items() if l in a.lineage}
        for key, value in [('api_cap_usd', a.api_cap), ('blocks', a.blocks), ('block_size', a.block_size),
                           ('wall_clock_seconds', a.wall_clock)]:
            if value is not None:
                config[key] = value
        if a.offset is not None:
            config['r5']['selection_offset'] = a.offset
        if a.fixed_bank:
            config['blue_gym']['fixed_bank'] = str(a.fixed_bank)
        if not any(v.get('gym_only') for v in config['lineages'].values()) and \
                not any(v.get('gym') for v in config['lineages'].values()):
            config['blue_gym'] = dict(config['blue_gym'], enabled=False)
    if not 0 < config['api_cap_usd'] <= 5:
        raise SystemExit('api_cap_usd must be in (0, 5] per process')
    summary = execute(config, a.output, resume_from=a.resume_from, dry_run=a.dry_run)
    print(json.dumps({'output': str(a.output), 'complete': summary['complete'], 'stop_reason': summary.get('stop_reason'),
                      'cost': summary['accounted_cost_usd_this_dir'],
                      'lineages': {k: {'episodes': v['episodes'], 'funnel': v['funnel_total'], 'cost': v['cost_usd']}
                                   for k, v in summary['lineages'].items()}}, indent=1))


def cmd_build_bank(a):
    """Fixed failure bank for gym_only: Blue failures on admitted R5 attacks/controls (smoke runs) plus,
    optionally, earlier gym banks filtered to non-held-out families. Never test-split / S5 studies."""
    from radarena import blue_gym as G
    from radarena.r5 import HELD_OUT_FAMILIES
    from radarena.r5 import eval_v4_exclusions
    forbidden = G.forbidden_study_ids()
    exclude = set(a.exclude_studies or [])
    cfg = json.loads(Path(a.config).read_text())
    ev4 = eval_v4_exclusions(cfg['r5'])
    ev4 = ev4[0] if isinstance(ev4, tuple) else ev4
    exclude |= set(ev4)
    held = set(HELD_OUT_FAMILIES) | set(cfg['r5'].get('held_out_families', []))
    held_regions = set(cfg['r5'].get('held_out_regions', []))

    def is_held(item):
        lab, ft = item.get('label') or {}, (item.get('failure_type') or '').split('|')
        return (lab.get('family') in held or lab.get('r5_family') in held or lab.get('region') in held_regions
                or (ft and (ft[0] in held or (len(ft) > 1 and ft[1] in held_regions))))
    for p in a.exclude_selection or []:
        exclude |= {s['study_id'] for s in json.loads(Path(p).read_text())}
    outcomes = []
    for run in a.runs:
        run = Path(run)
        sel = {s['study_id']: s for s in json.loads((run / 'selection.json').read_text())}
        for ep in sorted(run.glob('episodes/*/*.json')):
            r = json.loads(ep.read_text())
            if r.get('episode_status') != 'complete' or r['study_id'] in exclude:
                continue
            s = sel[r['study_id']]
            base = {'study_id': s['study_id'], 'image_paths': s['image_paths'], 'image_sha256': s['image_sha256']}
            atk = G.normalize_case(dict(base, case_id=G.sha([str(ep), 'attack'])[:24], candidate=r['red']['candidate'],
                                        source=r['red']['source'], changes=r['red']['changes']), source_kind='arena')
            ctl = G.normalize_case(dict(base, case_id=G.sha([str(ep), 'control'])[:24], candidate=s['sentences'],
                                        source=s['sentences'], private_label={'has_error': False}), source_kind='arena')
            for case, st in ((atk, r['attack']), (ctl, r['control'])):
                ok = st.get('status') == 'ok' and st.get('blue_status') == 'ok'
                verdict = st.get('blue') if ok else None
                mode = G.classify(case['label'], verdict, 'ok' if ok else 'invalid')
                if case['label']['has_error'] and mode == 'correct' and not r['red_v2'].get('reason_correct'):
                    mode = 'wrong_category'   # R5: an edited-sentence flag with the wrong reason is a failure
                outcomes.append((case, verdict, mode, {'kind': 'r5_smoke', 'run': str(run), 'episode_id': r['episode_id']}))
    for path in a.extra_banks or []:
        for x in Path(path).read_text().splitlines():
            if not x.strip():
                continue
            it = json.loads(x)
            fam = it['label'].get('family')
            if fam in held or is_held(it) or it['study_id'] in exclude:
                continue
            outcomes.append((it, it.get('blue_verdict'), it['failure_mode'], {'kind': 'gym_bank', 'path': path}))
    if a.red_v2_runs:
        rows = G.regression_rows_from_red_v2(a.red_v2_runs)
        for case in G.regression_cases(rows, forbidden=forbidden):
            if case['label'].get('family') in held or is_held(case) or case['study_id'] in exclude:
                continue
            outcomes.append((case, None, 'missed', {'kind': 'red_v2_regression', 'note': 'evaded the S3-style Blue in the Red v2 smoke'}))
    outcomes = [o for o in outcomes if not is_held(o[0]) and o[0]['study_id'] not in exclude]
    G.assert_non_test([o[0] for o in outcomes], forbidden)
    bank = G.build_failure_bank(outcomes, forbidden=forbidden, max_items=a.max_items, seed='r5-gym-only-bank')
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f'{out} exists; never overwrite')
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(''.join(json.dumps(i) + '\n' for i in bank))
    (out.parent / 'bank_provenance.json').write_text(json.dumps({
        'runs': [str(r) for r in a.runs], 'excluded_studies': a.exclude_studies, 'red_v2_runs': a.red_v2_runs, 'extra_banks': a.extra_banks, 'excluded_selection': a.exclude_selection,
        'outcomes_considered': len(outcomes), 'items': len(bank),
        'failure_types': sorted({i['failure_type'] for i in bank}), 'held_out_filtered': sorted(held), 'held_out_regions': sorted(held_regions),
        'eval_v4_excluded': len(ev4), 'config': a.config}, indent=1))
    print(json.dumps({'items': len(bank), 'types': [i['failure_type'] for i in bank]}, indent=1))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)
    r = sub.add_parser('run')
    r.add_argument('--config', type=Path, default=Path('configs/r5_coevolution.json'))
    r.add_argument('--lineage', action='append')
    r.add_argument('--output', type=Path, required=True)
    r.add_argument('--resume-from', type=Path)
    r.add_argument('--api-cap', type=float)
    r.add_argument('--blocks', type=int)
    r.add_argument('--block-size', type=int)
    r.add_argument('--wall-clock', type=int)
    r.add_argument('--offset', type=int)
    r.add_argument('--fixed-bank', type=Path)
    r.add_argument('--dry-run', action='store_true')
    b = sub.add_parser('build-bank')
    b.add_argument('--runs', nargs='+', required=True)
    b.add_argument('--extra-banks', nargs='*')
    b.add_argument('--red-v2-runs', nargs='*')
    b.add_argument('--exclude-studies', nargs='*', help='e.g. pneumothorax-insertion items (never trained in R5)')
    b.add_argument('--exclude-selection', nargs='*')
    b.add_argument('--max-items', type=int, default=16)
    b.add_argument('--config', default='configs/r5_coevolution.json')
    b.add_argument('--out', required=True)
    a = p.parse_args(argv)
    {'run': cmd_run, 'build-bank': cmd_build_bank}[a.cmd](a)


if __name__ == '__main__':
    main()
