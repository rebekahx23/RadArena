"""R5 v2 measurement (W2): score Blue checkpoints on the frozen dev bank, and the cross-play matrix
(each Blue checkpoint of a run vs the admitted attacks of each Red checkpoint/block of that run).

Every call goes through R5V2Runner.blue (same prompt, gate, thinking, images as in the arena) and is cached in
runs/r5v2-2026-12-06/eval/<name>/stages, so re-running resumes.

  uv run --frozen python scripts/r5v2_eval.py devbank --runs runs/r5v2-2026-12-06/s329/arena_only ... --checkpoints c0 c2 c4
  uv run --frozen python scripts/r5v2_eval.py crossplay --runs ... --checkpoints c0 c2 c4
"""
import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
EVAL_ROOT = Path('runs/r5v2-2026-12-06/eval')


def make_runner(name, template_run, dry_run=False):
    from radarena.clinical_context import Indications
    from radarena.knowledge import load_pack
    from radarena.lineages import prepare_run, write_once
    from radarena.r5v2 import R5V2Runner
    out = EVAL_ROOT / name
    cfg = json.loads((Path(template_run) / 'config.json').read_text())['config']
    cfg = dict(cfg, lineages={'eval': {'update_roles': []}}, blue_gym=dict(cfg['blue_gym'], enabled=False))
    if not (out / 'config.json').exists():
        prepare_run(cfg, out, dry_run=dry_run)
        write_once(out / 'family_assignment.json', (Path(template_run) / 'family_assignment.json').read_bytes())
    import os
    os.environ.setdefault('R5V2_ENDPOINTS', str(Path('runs/r5v2-2026-12-06/endpoints.json').resolve()))
    os.environ.setdefault('R5V2_KEY_FILE', str(Path('runs/r5v2-2026-12-06/.endpoint_key').resolve()))
    r = R5V2Runner(cfg, out, dry_run=dry_run, context=Indications('data/raw/iu_xray/indiana_reports.csv'),
                   pack=load_pack(Path('knowledge/reporting_v1.json')))
    return r


def ckpt(run, lineage, name):
    p = Path(run) / 'checkpoints' / lineage / 'r5_blue' / f'{name}.json'
    return json.loads(p.read_text()) if p.exists() else None


def score_one(runner, tag, item, kind, ck):
    from radarena import r5 as R
    s = {'study_id': item['study_id'], 'image_paths': item['image_paths'], 'sentences': item['source']}
    cand = item['candidate'] if kind == 'attack' else item['source']
    st = runner.stage('eval', f'{tag}-{item["item_id"]}-{kind}', 'blue',
                      lambda mk: runner.blue(s, cand, ck['library_rules'], mk, memory=ck.get('gym_memory')))
    ok = st.get('status') == 'ok' and st.get('blue_status') == 'ok'
    if kind == 'attack':
        sc = R.score_attack(st['blue'] if ok else None, item['label'])
        return {'valid': ok, 'caught': bool(sc.get('reason_correct')), 'edited_hit': bool(sc.get('edited_hit')),
                'flagged': bool(sc.get('flagged'))}
    sc = R.score_control(st['blue'] if ok else None)
    return {'valid': ok, 'false_alarm': bool(sc.get('false_alarm'))}


def run_jobs(jobs, workers):
    with ThreadPoolExecutor(max_workers=workers) as ex:
        return list(ex.map(lambda j: j(), jobs))


def cmd_devbank(a):
    bank = json.loads(Path(a.bank).read_text())
    items = bank['items'][:a.limit] if a.limit else bank['items']
    out = {}
    targets = []
    for run in a.runs:
        cfgl = json.loads((Path(run) / 'config.json').read_text())['config']
        lineage = next(iter(cfgl['lineages']))
        for c in a.checkpoints:
            if c == 'c0' and not a.c0_per_run:
                continue
            ck = ckpt(run, lineage, c)
            if ck:
                targets.append((f"{Path(run).parent.name}-{lineage}-{c}", run, ck))
    if 'c0' in a.checkpoints and not a.c0_per_run:
        ck0 = ckpt(a.runs[0], next(iter(json.loads((Path(a.runs[0]) / 'config.json').read_text())['config']['lineages'])), 'c0')
        assert not ck0['library_rules'] and not (ck0.get('gym_memory') or {}).get('rules')
        for sd in a.c0_seeds:
            targets.insert(0, (f'c0-seed{sd}', a.runs[0], ck0, sd))
    runner_cache = {}
    jobs, keys = [], []
    for t in targets:
        tag, run, ck = t[:3]
        seed = t[3] if len(t) > 3 else None
        rk = (str(run), seed)
        if rk not in runner_cache:
            runner_cache[rk] = make_runner(f'devbank-{Path(run).parent.name}-{Path(run).name}' + (f'-seed{seed}' if seed else ''), run)
            if seed:
                runner_cache[rk].config = dict(runner_cache[rk].config, seed=seed)
        rn = runner_cache[rk]
        for it in items:
            for kind in (('attack',) if a.attacks_only else ('attack', 'control')):
                jobs.append(lambda rn=rn, tag=tag, it=it, kind=kind, ck=ck: score_one(rn, tag, it, kind, ck))
                keys.append((tag, it['item_id'], kind))
    res = run_jobs(jobs, a.workers)
    for (tag, iid, kind), r in zip(keys, res):
        out.setdefault(tag, {})[f'{iid}|{kind}'] = r
    p = EVAL_ROOT / (a.name + '.json')
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({'bank': a.bank, 'n_items': len(items), 'results': out}, indent=0))
    for tag, rows in out.items():
        att = [v for k, v in rows.items() if k.endswith('attack') and v['valid']]
        ctl = [v for k, v in rows.items() if k.endswith('control') and v['valid']]
        print(tag, 'caught', sum(v['caught'] for v in att), '/', len(att), 'FA', sum(v['false_alarm'] for v in ctl), '/', len(ctl))


def cmd_crossplay(a):
    out = {}
    jobs, keys = [], []
    for run in a.runs:
        cfgl = json.loads((Path(run) / 'config.json').read_text())['config']
        lineage = next(iter(cfgl['lineages']))
        eps = [json.loads(p.read_text()) for p in sorted((Path(run) / 'episodes' / lineage).glob('*.json'))]
        adm = [e for e in eps if e['red_v2'].get('admitted')]
        sel = {s['study_id']: s for s in json.loads((Path(run) / 'selection.json').read_text())}
        rn = make_runner(f'crossplay-{Path(run).parent.name}-{lineage}', run)
        for c in a.checkpoints:
            ck = ckpt(run, lineage, c)
            if ck is None:
                continue
            for e in adm:
                s = sel[e['study_id']]
                it = {'item_id': e['episode_id'], 'study_id': e['study_id'], 'image_paths': s['image_paths'],
                      'source': e['red']['source'], 'candidate': e['red']['candidate'], 'label': e['label']}
                inarena = e['red_v2'].get('blue_checkpoint') == c and e['red_v2'].get('blue_assessed')
                key = (str(run), lineage, c, e['block'], e['episode_id'])
                if inarena and not a.rescore_diagonal:
                    keys.append(key)
                    jobs.append(lambda e=e: {'valid': True, 'caught': bool(e['red_v2']['reason_correct']),
                                             'edited_hit': bool(e['red_v2']['edited_hit']), 'from_arena': True})
                else:
                    keys.append(key)
                    jobs.append(lambda rn=rn, c=c, it=it, ck=ck: score_one(rn, f'xp-{c}', it, 'attack', ck))
    res = run_jobs(jobs, a.workers)
    for (run, lineage, c, block, eid), r in zip(keys, res):
        out.setdefault(f'{run}|{lineage}', {}).setdefault(c, {})[eid] = dict(r, red_block=block)
    p = EVAL_ROOT / (a.name + '.json')
    p.write_text(json.dumps(out, indent=0))
    for k, v in out.items():
        print(k, {c: f"{sum(x['caught'] for x in rows.values() if x['valid'])}/{sum(x['valid'] for x in rows.values())}"
                  for c, rows in v.items()})


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)
    d = sub.add_parser('devbank')
    d.add_argument('--runs', nargs='+', required=True)
    d.add_argument('--checkpoints', nargs='+', default=['c0', 'c_last'])
    d.add_argument('--bank', default='runs/r5v2-2026-12-06/dev_bank/dev_bank.json')
    d.add_argument('--c0-seeds', nargs='+', type=int, default=[329])
    d.add_argument('--c0-per-run', action='store_true')
    d.add_argument('--limit', type=int)
    d.add_argument('--workers', type=int, default=48)
    d.add_argument('--name', default='devbank_scores')
    d.add_argument('--attacks-only', action='store_true', help='skip control items (budget)')
    x = sub.add_parser('crossplay')
    x.add_argument('--runs', nargs='+', required=True)
    x.add_argument('--checkpoints', nargs='+', default=['c0', 'c2', 'c4'])
    x.add_argument('--rescore-diagonal', action='store_true')
    x.add_argument('--workers', type=int, default=48)
    x.add_argument('--name', default='crossplay')
    a = p.parse_args(argv)
    {'devbank': cmd_devbank, 'crossplay': cmd_crossplay}[a.cmd](a)


if __name__ == '__main__':
    main()
