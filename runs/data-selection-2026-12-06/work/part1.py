import json, random
from collections import Counter, defaultdict
import numpy as np
from scipy.stats import mannwhitneyu, fisher_exact
R = '../../'
rows = json.load(open('r5_episodes.json'))
tags = json.load(open('r5_visibility.json'))['tags']
pool = [json.loads(l) for f in ('train', 'dev_frozen') for l in open(f'{R}arena-v3/pools/{f}.visibility.jsonl')]
rng = np.random.default_rng(20261206)

def rec(cell, score, status, lns, study, unit):
    return dict(cell=cell, score=score, status=status, lns=bool(lns), study=study, unit=unit)

G = defaultdict(list)
for r in rows:
    it = r['vis_item']
    if not it: continue
    t = tags[it['item_id']]
    cell = f"{it['family']}|{it['finding']}"
    g = ('r5_fooled' if r['evaded'] else 'r5_caught') if r['admitted'] else 'r5_not_admitted'
    G[g].append(rec(cell, t.get('score'), t['status'], t.get('label_noise_suspect'), r['study_id'],
                    (r['study_id'], cell)))
r5cells = {x['cell'] for g in ('r5_fooled', 'r5_caught') for x in G[g]}
for p in pool:
    v = p['visibility']; cell = f"{p['family']}|{p['finding']}"
    G['pool_all'].append(rec(cell, v.get('score'), v['status'], v.get('label_noise_suspect'), p['study_id'], p['item_id']))
    if cell in r5cells:
        G['pool_matched'].append(rec(cell, v.get('score'), v['status'], v.get('label_noise_suspect'), p['study_id'], p['item_id']))
G['r5_admitted'] = G['r5_fooled'] + G['r5_caught']

def scored(xs): return [x for x in xs if x['score'] is not None]
def dedup(xs):
    """collapse repeats of the same (study, cell) to one unit (mean score, any-suspect)."""
    by = defaultdict(list)
    for x in xs: by[x['unit']].append(x)
    out = []
    for u, v in by.items():
        out.append(dict(cell=v[0]['cell'], study=v[0]['study'], score=float(np.mean([y['score'] for y in v])),
                        visible=float(np.mean([y['status'] == 'visible' for y in v])),
                        lns=float(np.mean([y['lns'] for y in v])), n=len(v)))
    return out

def summ(xs):
    s = scored(xs); d = dedup(s)
    return dict(n_episodes=len(xs), n_scored=len(s), n_unique_units=len(d),
                n_unknown=sum(x['status'] == 'unknown' for x in xs),
                median_score=round(float(np.median([x['score'] for x in s])), 3) if s else None,
                visible_rate=round(np.mean([x['status'] == 'visible' for x in s]), 3) if s else None,
                lns_rate=round(np.mean([x['lns'] for x in s]), 3) if s else None,
                unique_median_score=round(float(np.median([x['score'] for x in d])), 3) if d else None,
                unique_visible_rate=round(float(np.mean([x['visible'] for x in d])), 3) if d else None,
                unique_lns_rate=round(float(np.mean([x['lns'] for x in d])), 3) if d else None,
                cells=dict(Counter(x['cell'] for x in s)))

def perm_test(a, b, n=20000):
    a, b = np.asarray(a, float), np.asarray(b, float)
    obs = a.mean() - b.mean(); allv = np.concatenate([a, b]); k = len(a); c = 0
    for _ in range(n):
        rng.shuffle(allv); c += abs(allv[:k].mean() - allv[k:].mean()) >= abs(obs) - 1e-12
    return float(obs), (c + 1) / (n + 1)

def strat_perm(a, b, n=20000):
    """cell-stratified permutation: shuffle group labels within cell; stat = mean(a)-mean(b)."""
    recs = [(x['cell'], x['score'], 1) for x in a] + [(x['cell'], x['score'], 0) for x in b]
    cells = defaultdict(list)
    for c, s, g in recs: cells[c].append((s, g))
    keep = {c: v for c, v in cells.items() if len({g for _, g in v}) == 2}
    S = np.concatenate([[s for s, _ in v] for v in keep.values()]); Gl = np.concatenate([[g for _, g in v] for v in keep.values()])
    idx = []; o = 0
    for v in keep.values(): idx.append(np.arange(o, o + len(v))); o += len(v)
    stat = lambda g: S[g == 1].mean() - S[g == 0].mean()
    obs = stat(Gl); c = 0; g2 = Gl.copy()
    for _ in range(n):
        for ix in idx: g2[ix] = rng.permutation(Gl[ix])
        c += abs(stat(g2)) >= abs(obs) - 1e-12
    return dict(cells_used=sorted(keep), n_a=int((Gl == 1).sum()), n_b=int((Gl == 0).sum()),
                diff=round(float(obs), 3), p=round((c + 1) / (n + 1), 4))

def compare(ga, gb, unique=True):
    a, b = scored(G[ga]), scored(G[gb])
    if unique: a, b = dedup(a), dedup(b)
    sa, sb = [x['score'] for x in a], [x['score'] for x in b]
    U, p = mannwhitneyu(sa, sb, alternative='two-sided')
    d, pp = perm_test(sa, sb)
    la = sum(round(x['lns']) for x in a) if unique else sum(x['lns'] for x in a)
    lb = sum(round(x['lns']) for x in b) if unique else sum(x['lns'] for x in b)
    va = sum(round(x['visible']) for x in a) if unique else sum(x['status'] == 'visible' for x in a)
    vb = sum(round(x['visible']) for x in b) if unique else sum(x['status'] == 'visible' for x in b)
    return dict(a=ga, b=gb, unit='unique (study, cell)' if unique else 'episode', n_a=len(a), n_b=len(b),
                median_a=round(float(np.median(sa)), 3), median_b=round(float(np.median(sb)), 3),
                mean_diff=round(d, 3), perm_p=round(pp, 4), mwu_U=float(U), mwu_p=round(float(p), 4),
                auc_a_gt_b=round(float(U) / (len(sa) * len(sb)), 3),
                visible_a=f"{va}/{len(a)}", visible_b=f"{vb}/{len(b)}",
                visible_fisher_p=round(float(fisher_exact([[va, len(a) - va], [vb, len(b) - vb]])[1]), 4),
                lns_a=f"{la}/{len(a)}", lns_b=f"{lb}/{len(b)}",
                lns_fisher_p=round(float(fisher_exact([[la, len(a) - la], [lb, len(b) - lb]])[1]), 4),
                strat=strat_perm(a, b))

out = {'groups': {g: summ(v) for g, v in G.items()}, 'comparisons': []}
for ga, gb in [('r5_fooled', 'r5_caught'), ('r5_fooled', 'pool_matched'), ('r5_caught', 'pool_matched'),
               ('r5_admitted', 'pool_matched'), ('r5_not_admitted', 'r5_admitted')]:
    for u in (True, False):
        out['comparisons'].append(compare(ga, gb, u))
# by-cell table for the main contrast
bycell = {}
for g in ('r5_fooled', 'r5_caught', 'pool_matched'):
    for x in dedup(scored(G[g])):
        bycell.setdefault(x['cell'], {}).setdefault(g, []).append(x['score'])
out['by_cell_unique_median'] = {c: {g: [len(v), round(float(np.median(v)), 3)] for g, v in d.items()} for c, d in bycell.items()}
# Part 1.4: lineage faintness of wins vs eval v4 improvement over c0 (reason-correct, repeat 1, from reports/eval_v4_baselines.md)
ev4 = {'arena_only': 0.03, 'gym_only': 0.03, 'arena_gym': 0.03}
lin = {}
for L in ev4:
    wins = [r for r in rows if r['lineage'] == L and r['admitted'] and r['evaded'] and r['vis_item']]
    s = [tags[r['vis_item']['item_id']] for r in wins]
    s = [t for t in s if t.get('score') is not None]
    lin[L] = dict(n_wins=sum(1 for r in rows if r['lineage'] == L and r['admitted'] and r['evaded']), n_scored=len(s),
                  faint_share=round(np.mean([t['status'] == 'faint' for t in s]), 3) if s else None,
                  median_score=round(float(np.median([t['score'] for t in s])), 3) if s else None,
                  ev4_reason_correct_minus_c0=ev4[L])
out['lineages'] = lin
json.dump(out, open('part1.json', 'w'), indent=1)
for g, s in out['groups'].items(): print(g, {k: v for k, v in s.items() if k != 'cells'})
for c in out['comparisons']: print(json.dumps({k: v for k, v in c.items()}))
print(json.dumps(out['by_cell_unique_median'])); print(lin)
