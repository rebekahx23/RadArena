"""R5 v2 cross-play (Dec 9, post-demo, instructor feedback): did Red and Blue adapt to each other?

Red attacks: the admitted attacks of arena_only blocks 1 (Red c0) and 2 (Red c1) for seeds 329/330/331.
Blue checkpoints: c0 (empty memory, shared) and arena_only c1 of each seed.
Every Blue scores every attack (same seed and other seeds) through R5V2Runner.blue, the arena's own prompt,
gate and scoring (scripts/r5v2_eval.score_one); in-arena results are NOT reused, so all cells share one procedure.
Controls (unedited source reports) are scored for Blue c0 and for each c1 on its own seed's studies.

Coupling predictions: (a) Red adapted: Blue c0 catches fewer Red c1 than Red c0 attacks;
(b) Blue adapted: Blue c1 beats c0 on its own Red's attacks; (c) specific: Blue c1 does better on its own
seed's Red c1 attacks than other seeds' c1 Blues do on them.

  python scripts/r5v2_crossplay_seeds.py --root runs/r5v2-2026-12-06/main --workers 40
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r5v2_eval as E  # noqa: E402

SEEDS = ['s329', 's330', 's331']
LINEAGE = 'arena_only'


def attacks(run):
    eps = [json.loads(p.read_text()) for p in sorted((run / 'episodes' / LINEAGE).glob('*.json'))]
    sel = {s['study_id']: s for s in json.loads((run / 'selection.json').read_text())}
    out = []
    for e in eps:
        if e['block'] not in (1, 2) or not e['red_v2'].get('admitted'):
            continue
        s = sel[e['study_id']]
        out.append({'item_id': e['episode_id'], 'study_id': e['study_id'], 'image_paths': s['image_paths'],
                    'source': e['red']['source'], 'candidate': e['red']['candidate'], 'label': e['label'],
                    'red_block': e['block'], 'family': e['red_v2'].get('landed_family') or e.get('target_family'),
                    'in_arena_caught': bool(e['red_v2'].get('reason_correct')) if e['red_v2'].get('blue_assessed') else None})
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--root', default='runs/r5v2-2026-12-06/main')
    p.add_argument('--workers', type=int, default=40)
    p.add_argument('--name', default='crossplay_seeds')
    p.add_argument('--limit', type=int, help='smoke: attacks per (seed, block)')
    p.add_argument('--seeds', nargs='+', default=SEEDS, help='Red seeds to score in this process (split across servers)')
    p.add_argument('--out', help='output json (default eval/<name>.json)')
    a = p.parse_args()
    root = Path(a.root)
    runs = {sd: root / sd / f'{LINEAGE}_r1' for sd in SEEDS}
    blues = {'c0': E.ckpt(runs['s329'], LINEAGE, 'c0')}
    assert not blues['c0']['library_rules'] and not (blues['c0'].get('gym_memory') or {}).get('rules')
    for sd in SEEDS:
        blues[f'c1_{sd}'] = E.ckpt(runs[sd], LINEAGE, 'c1')
    jobs, keys = [], []
    meta = {}
    for sd, run in runs.items():
        if sd not in a.seeds:
            continue
        rn = E.make_runner(f'{a.name}-{sd}', run)
        its = attacks(run)
        if a.limit:
            its = [i for b in (1, 2) for i in [x for x in its if x['red_block'] == b][:a.limit]]
        for it in its:
            meta[f'{sd}|{it["item_id"]}'] = {k: it[k] for k in ('study_id', 'red_block', 'family', 'in_arena_caught')}
            for bt, ck in blues.items():
                jobs.append(lambda rn=rn, bt=bt, it=it, ck=ck: E.score_one(rn, f'xs-{bt}', it, 'attack', ck))
                keys.append((bt, sd, it['item_id'], 'attack'))
                if bt in ('c0', f'c1_{sd}'):
                    jobs.append(lambda rn=rn, bt=bt, it=it, ck=ck: E.score_one(rn, f'xs-{bt}', it, 'control', ck))
                    keys.append((bt, sd, it['item_id'], 'control'))
    print('jobs', len(jobs), flush=True)
    res = E.run_jobs(jobs, a.workers)
    rows = [dict(blue=bt, red_seed=sd, item_id=iid, kind=kind, **meta[f'{sd}|{iid}'], **r)
            for (bt, sd, iid, kind), r in zip(keys, res)]
    outp = Path(a.out) if a.out else E.EVAL_ROOT / f'{a.name}.json'
    outp.parent.mkdir(parents=True, exist_ok=True)
    outp.write_text(json.dumps(rows, indent=0))
    print('wrote', outp, len(rows), flush=True)


if __name__ == '__main__':
    main()
