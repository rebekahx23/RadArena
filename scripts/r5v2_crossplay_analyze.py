"""Analyze runs/r5v2-2026-12-06/eval/crossplay_seeds.json (scripts/r5v2_crossplay_seeds.py).

Prints catch rates (reason-correct) with Wilson 95% CIs, and paired bootstrap deltas for the three coupling tests:
  (a) Red adapted:   Blue c0 on Red c1 attacks minus Blue c0 on Red c0 attacks (unpaired; different studies)
  (b) Blue adapted:  own-seed Blue c1 minus Blue c0, on the same attacks (paired), per Red block
  (c) specificity:   own-seed Blue c1 minus other-seed c1 Blues, on the same Red c1 attacks (paired)
  python scripts/r5v2_crossplay_analyze.py runs/r5v2-2026-12-06/eval/crossplay_seeds.json --out reports/crossplay_seeds.json
"""
import argparse
import json
import math
import random
from pathlib import Path


def wilson(k, n, z=1.96):
    if n == 0:
        return (float('nan'),) * 3
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, c - h, c + h


def boot(diffs, B=10000, seed=0):
    r = random.Random(seed)
    n = len(diffs)
    if n == 0:
        return float('nan'), float('nan'), float('nan')
    ms = sorted(sum(r.choice(diffs) for _ in range(n)) / n for _ in range(B))
    return sum(diffs) / n, ms[int(0.025 * B)], ms[int(0.975 * B)]


def boot2(a, b, B=10000, seed=0):
    r = random.Random(seed)
    if not a or not b:
        return float('nan'), float('nan'), float('nan')
    ms = sorted(sum(r.choice(a) for _ in a) / len(a) - sum(r.choice(b) for _ in b) / len(b) for _ in range(B))
    return sum(a) / len(a) - sum(b) / len(b), ms[int(0.025 * B)], ms[int(0.975 * B)]


def main():
    p = argparse.ArgumentParser()
    p.add_argument('path')
    p.add_argument('--out')
    a = p.parse_args()
    rows = json.loads(Path(a.path).read_text())
    att = [r for r in rows if r['kind'] == 'attack' and r['valid']]
    ctl = [r for r in rows if r['kind'] == 'control' and r['valid']]
    inval = sum(1 for r in rows if not r['valid'])
    own = lambda r: r['blue'] == f"c1_{r['red_seed']}"  # noqa: E731
    res = {'n_rows': len(rows), 'invalid': inval, 'cells': {}, 'tests': {}}

    def cell(name, rs, key='caught'):
        k, n = sum(r[key] for r in rs), len(rs)
        res['cells'][name] = {'k': k, 'n': n, 'rate_ci': wilson(k, n)}
        print(f'{name:45s} {k:3d}/{n:<3d} {wilson(k, n)[0]:.2f} [{wilson(k, n)[1]:.2f}, {wilson(k, n)[2]:.2f}]')

    print('catch rate (reason-correct)')
    for b in (1, 2):
        cell(f'Blue c0 vs Red c{b-1}', [r for r in att if r['blue'] == 'c0' and r['red_block'] == b])
        cell(f'Blue c1 own seed vs Red c{b-1}', [r for r in att if own(r) and r['red_block'] == b])
        cell(f'Blue c1 other seed vs Red c{b-1}',
             [r for r in att if r['blue'].startswith('c1') and not own(r) and r['red_block'] == b])
    print('in-arena (original single run) for reference')
    for b in (1, 2):
        rs = {(r['red_seed'], r['item_id']): r['in_arena_caught'] for r in att if r['red_block'] == b}
        v = [x for x in rs.values() if x is not None]
        print(f'  block {b}: {sum(v)}/{len(v)}')
    print('control false alarms')
    cell('Blue c0 controls', [r for r in ctl if r['blue'] == 'c0'], 'false_alarm')
    cell('Blue c1 own-seed controls', [r for r in ctl if own(r)], 'false_alarm')

    idx = {(r['blue'], r['red_seed'], r['item_id']): r['caught'] for r in att}
    # (a)
    a0 = [int(r['caught']) for r in att if r['blue'] == 'c0' and r['red_block'] == 1]
    a1 = [int(r['caught']) for r in att if r['blue'] == 'c0' and r['red_block'] == 2]
    res['tests']['a_red_adapted_c0catch_redc1_minus_redc0'] = boot2(a1, a0)
    # (b)
    for b in (1, 2):
        d = [int(idx[(f'c1_{sd}', sd, i)]) - int(idx[('c0', sd, i)])
             for (bt, sd, i) in idx if bt == 'c0' and (f'c1_{sd}', sd, i) in idx
             and next(r['red_block'] for r in att if r['red_seed'] == sd and r['item_id'] == i) == b]
        res['tests'][f'b_blue_adapted_own_c1_minus_c0_on_red_c{b-1}'] = boot(d) + (len(d),)
    # (c)
    d = []
    for (bt, sd, i), v in idx.items():
        if bt != f'c1_{sd}':
            continue
        if next(r['red_block'] for r in att if r['red_seed'] == sd and r['item_id'] == i) != 2:
            continue
        others = [idx[(f'c1_{o}', sd, i)] for o in ('s329', 's330', 's331') if o != sd and (f'c1_{o}', sd, i) in idx]
        if others:
            d.append(int(v) - sum(others) / len(others))
    res['tests']['c_specific_own_c1_minus_other_c1_on_red_c1'] = boot(d) + (len(d),)
    print('tests (mean diff, 95% bootstrap CI[, n])')
    for k, v in res['tests'].items():
        print(f'  {k}: ' + ', '.join(f'{x:.3f}' if isinstance(x, float) else str(x) for x in v))
    print('invalid rows', inval)
    if a.out:
        Path(a.out).write_text(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
