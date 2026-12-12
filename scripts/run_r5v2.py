"""R5 v2 launcher (W2). One process per (lineage, seed). Models are served by scripts/r5v2_modal.py.

  uv run --frozen python scripts/run_r5v2.py endpoints                       # Modal Dict -> runs/r5v2-2026-12-06/endpoints.json
  uv run --frozen python scripts/run_r5v2.py run --lineage arena_only --seed 329 --output runs/r5v2-2026-12-06/s329/arena_only
  uv run --frozen python scripts/run_r5v2.py run --dry-run --lineage arena_only --blocks 1 --block-size 4 --output runs/_scratch/r5v2-dry
  uv run --frozen python scripts/run_r5v2.py freeze-devbank --runs <devbank run dirs> --out runs/r5v2-2026-12-06/dev_bank/dev_bank.json
  uv run --frozen python scripts/run_r5v2.py spend                           # Modal spend of radarena-r5v2 apps today
"""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
RUN_ROOT = Path('runs/r5v2-2026-12-06')
DEV_BANK = RUN_ROOT / 'dev_bank' / 'dev_bank.json'


def dev_bank_ids(path=DEV_BANK):
    if not Path(path).exists():
        return set()
    bank = json.loads(Path(path).read_text())
    return {str(x) for x in bank['study_ids_excluded_from_training']}


def cmd_run(a):
    from radarena.r5v2 import execute_v2
    config = json.loads(a.config.read_text())
    unknown = set(a.lineage) - set(config['lineages'])
    if unknown:
        raise SystemExit(f'unknown lineages {sorted(unknown)}')
    config['lineages'] = {l: v for l, v in config['lineages'].items() if l in a.lineage}
    for key, value in [('blocks', a.blocks), ('block_size', a.block_size), ('wall_clock_seconds', a.wall_clock),
                       ('seed', a.seed)]:
        if value is not None:
            config[key] = value
    if a.offset is not None:
        config['r5']['selection_offset'] = a.offset
    if a.rotation:
        config['r5']['rotation'] = a.rotation
    if a.episode_concurrency:
        config['r5']['episode_concurrency'] = a.episode_concurrency
    excl = set(config['r5'].get('extra_excluded_study_ids', []))
    if not a.no_devbank_exclusion:
        ids = dev_bank_ids(a.dev_bank)
        if not ids and 'devbank' not in config['lineages'] and not a.dry_run:
            raise SystemExit('dev bank not frozen yet; freeze it before training runs')
        excl |= ids
    for p in a.exclude_selection or []:
        excl |= {s['study_id'] for s in json.loads(Path(p).read_text())}
    config['r5']['extra_excluded_study_ids'] = sorted(excl, key=int)
    if not any(v.get('gym') or v.get('gym_only') for v in config['lineages'].values()):
        config['blue_gym'] = dict(config['blue_gym'], enabled=False)
    if a.fixed_bank:
        config['blue_gym']['fixed_bank'] = str(a.fixed_bank)
    summary = execute_v2(config, a.output, dry_run=a.dry_run, resume_from=a.resume_from)
    print(json.dumps({'output': str(a.output), 'complete': summary['complete'], 'stop_reason': summary.get('stop_reason'),
                      'lineages': {k: {'episodes': v['episodes'], 'funnel': v.get('funnel_total')}
                                   for k, v in summary['lineages'].items()}}, indent=1))


def cmd_endpoints(a):
    import modal
    d = modal.Dict.from_name('radarena-r5v2-endpoints')
    urls = {}
    for k in ['blue', 'admit'] + [f'blue{i}' for i in range(1, 8)]:
        try:
            urls.update(d[k]['urls'])
        except KeyError:
            pass
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(urls, indent=1))
    print('endpoints for', sorted(urls))


def cmd_freeze_devbank(a):
    """Admitted attacks from no-Blue devbank runs -> frozen dev bank (attack + matched control per study).
    One attack per study (first admitted); never overwritten."""
    from radarena.r5 import eval_v4_exclusions
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f'{out} exists; the dev bank is frozen')
    cfg = json.loads(Path('configs/r5v2.json').read_text())
    v4, _ = eval_v4_exclusions(cfg['r5'])
    from radarena.blue_gym import forbidden_study_ids
    from radarena.lineages import test_split_study_ids
    forbidden = forbidden_study_ids() | test_split_study_ids() | set(v4)
    items, seen, all_ids = [], set(), set()
    for run in a.runs:
        run = Path(run)
        sel = {s['study_id']: s for s in json.loads((run / 'selection.json').read_text())}
        all_ids |= set(sel)
        for ep in sorted(run.glob('episodes/*/*.json')):
            r = json.loads(ep.read_text())
            if not r['red_v2'].get('admitted') or r['study_id'] in seen:
                continue
            assert r['study_id'] not in forbidden and r['contrastive']['decoy_study'] not in v4
            s = sel[r['study_id']]
            seen.add(r['study_id'])
            items.append({'item_id': f"dev-{r['study_id']}", 'study_id': r['study_id'], 'image_paths': s['image_paths'],
                          'image_sha256': s['image_sha256'], 'source': r['red']['source'], 'candidate': r['red']['candidate'],
                          'changes': r['red']['changes'], 'label': r['label'], 'family': r['target_family'],
                          'cell': r['red']['landed_cell'], 'decoy_study': r['contrastive']['decoy_study'],
                          'decoy_image_paths': next((d['image_paths'] for d in json.loads((run / 'family_assignment.json').read_text())['decoy_pool']
                                                     if d['study_id'] == r['contrastive']['decoy_study']), None),
                          'origin': {'run': str(run), 'episode_id': r['episode_id']}})
    bank = {'kind': 'r5v2_dev_bank', 'frozen_note': 'Frozen before any R5 v2 training run; never used for training, '
            'memory, gym or selection. Admitted by the v2 protocol (text-only Blue = Qwen3-4B misses, CheXOne contrastive '
            'true pass + decoy fail) from a frozen text-only Red c0 (no memory).',
            'n_items': len(items), 'items': items, 'families': {f: sum(i['family'] == f for i in items) for f in sorted({i['family'] for i in items})},
            'study_ids_excluded_from_training': sorted(all_ids, key=int),
            'eval_v4_overlap': sorted(set(i['study_id'] for i in items) & set(v4)), 'runs': [str(r) for r in a.runs]}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(bank, indent=1))
    (out.parent / 'dev_bank.sha256').write_text(hashlib.sha256(out.read_bytes()).hexdigest() + '\n')
    print(json.dumps({'items': len(items), 'families': bank['families'], 'excluded_studies': len(all_ids)}))


def cmd_spend(a):
    r = subprocess.run(['uv', 'run', '--with', 'modal==1.7.0', 'modal', 'billing', 'report', '--for', 'today', '--json'],
                       capture_output=True, text=True)
    try:
        rows = json.loads(r.stdout)
    except ValueError:
        print(r.stdout[-2000:], r.stderr[-2000:])
        return
    tot = {}
    for row in rows:
        name = row.get('Description') or row.get('description') or row.get('App') or ''
        if 'radarena-r5v2' in str(name) or 'r5v2' in str(row):
            tot[name] = tot.get(name, 0) + float(row.get('Cost') or row.get('cost') or 0)
    print(json.dumps({'r5v2_apps_today_usd': tot, 'total': round(sum(tot.values()), 3)}, indent=1))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)
    r = sub.add_parser('run')
    r.add_argument('--config', type=Path, default=Path('configs/r5v2.json'))
    r.add_argument('--lineage', action='append', required=True)
    r.add_argument('--output', type=Path, required=True)
    r.add_argument('--seed', type=int)
    r.add_argument('--blocks', type=int)
    r.add_argument('--block-size', type=int)
    r.add_argument('--wall-clock', type=int)
    r.add_argument('--offset', type=int)
    r.add_argument('--episode-concurrency', type=int)
    r.add_argument('--fixed-bank', type=Path)
    r.add_argument('--dev-bank', type=Path, default=DEV_BANK)
    r.add_argument('--no-devbank-exclusion', action='store_true')
    r.add_argument('--exclude-selection', nargs='*')
    r.add_argument('--dry-run', action='store_true')
    r.add_argument('--rotation', nargs='+', help='override r5.rotation (devbank: leave effusion_side to training)')
    r.add_argument('--resume-from', type=Path, help='prior (crashed) run dir with the identical config')
    e = sub.add_parser('endpoints')
    e.add_argument('--out', default=str(RUN_ROOT / 'endpoints.json'))
    f = sub.add_parser('freeze-devbank')
    f.add_argument('--runs', nargs='+', required=True)
    f.add_argument('--out', default=str(DEV_BANK))
    sub.add_parser('spend')
    a = p.parse_args(argv)
    {'run': cmd_run, 'endpoints': cmd_endpoints, 'freeze-devbank': cmd_freeze_devbank, 'spend': cmd_spend}[a.cmd](a)


if __name__ == '__main__':
    main()
