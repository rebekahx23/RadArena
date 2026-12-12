"""Eval v5 graded A/B margins (primary read-out). Margin = logp(original) - logp(edited), mean of both orders.
Mirrors runs/eval-v5-score-2026-12-06/analyze_v5.py (lora_rows / graded); study-cluster bootstrap."""
import json, collections
import numpy as np
from scipy.stats import binomtest
def rows(path):
    P = collections.defaultdict(lambda: collections.defaultdict(list)); meta = {}; acc = collections.defaultdict(list)
    for line in open(path):
        r = json.loads(line); lp = r['logp']
        P[r['pair_key']][r['condition']].append(lp['original'] - lp['edited'])
        meta[r['pair_key']] = (r['study_id'], r['family'], r['item_condition'])
        if r['condition'] == 'true': acc[r['pair_key']].append(r.get('pred2'))
    return {k: {c: float(np.mean(v)) for c, v in d.items()} for k, d in P.items()}, meta, acc
import os
A = {a: rows(f'p3_rows/eval_{a}_v5.jsonl') for a in ('base', 'adversary', 'teacher', 'random', 'visible') if os.path.exists(f'p3_rows/eval_{a}_v5.jsonl')}
meta = A['base'][1]
trues = sorted(k for k in meta if meta[k][2] == 'true')
dec = lambda k: f"ev5{int(k[3:]) + 1:04d}"
M = {'true_margin': lambda P, k: P[k]['true'],
     'decoy_margin': lambda P, k: P[dec(k)]['true'],
     'image_dependence_true_minus_decoy': lambda P, k: P[k]['true'] - P[dec(k)]['true'],
     'image_gain_true_minus_text': lambda P, k: P[k]['true'] - P[k]['text'],
     'blank_margin': lambda P, k: P[k]['blank'],
     'true_minus_blank': lambda P, k: P[k]['true'] - P[k]['blank']}
rng = np.random.default_rng(1)
def boot(d, cl, B=2000):
    u = collections.defaultdict(list)
    for x, c in zip(d, cl): u[c].append(x)
    keys = list(u); bs = []
    for _ in range(B):
        s = rng.choice(len(keys), len(keys)); bs.append(np.mean([x for i in s for x in u[keys[i]]]))
    return float(np.std(bs)), [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]
out = {'n_attacks': len(trues), 'arms': {}, 'diffs': {}}
for a, (P, _, acc) in A.items():
    out['arms'][a] = {m: round(float(np.mean([f(P, k) for k in trues])), 3) for m, f in M.items()}
    both = lambda k, w: int(len(acc[k]) == 2 and all(x == w for x in acc[k]))
    out['arms'][a]['binary_true_both_orders'] = f"{sum(both(k, 'original') for k in trues)}/{len(trues)}"
    out['arms'][a]['binary_decoy_edited_both_orders'] = f"{sum(both(dec(k), 'edited') for k in trues)}/{len(trues)}"
cl = [meta[k][0] for k in trues]
PAIRS = [('teacher', 'adversary'), ('teacher', 'base'), ('adversary', 'base'), ('random', 'base'), ('visible', 'base'), ('teacher', 'random'), ('adversary', 'random'), ('visible', 'random'), ('teacher', 'visible')]
for x, y in [p for p in PAIRS if p[0] in A and p[1] in A]:
    D = {}
    for m, f in M.items():
        d = [f(A[x][0], k) - f(A[y][0], k) for k in trues]
        se, ci = boot(d, cl)
        D[m] = dict(mean_diff=round(float(np.mean(d)), 3), se=round(se, 3), ci95=[round(c, 3) for c in ci],
                    t=round(float(np.mean(d)) / se, 2) if se else None)
    for nm, key, w in (('binary_true_both_orders', lambda k: k, 'original'), ('binary_decoy_edited_both_orders', dec, 'edited')):
        ax, ay = A[x][2], A[y][2]
        hx = [int(len(ax[key(k)]) == 2 and all(v == w for v in ax[key(k)])) for k in trues]
        hy = [int(len(ay[key(k)]) == 2 and all(v == w for v in ay[key(k)])) for k in trues]
        xo = sum(a and not b for a, b in zip(hx, hy)); yo = sum(b and not a for a, b in zip(hx, hy))
        D[nm] = dict(x_hits=sum(hx), y_hits=sum(hy), x_only=xo, y_only=yo,
                     exact_mcnemar_p=round(binomtest(xo, xo + yo).pvalue, 4) if xo + yo else 1.0)
    fam = collections.defaultdict(list)
    for k in trues:
        f = M['image_dependence_true_minus_decoy']; fam[meta[k][1]].append(f(A[x][0], k) - f(A[y][0], k))
    D['image_dependence_diff_by_family'] = {f: [len(v), round(float(np.mean(v)), 3)] for f, v in fam.items()}
    out['diffs'][f'{x}_minus_{y}'] = D
json.dump(out, open('part3_v5.json', 'w'), indent=1)
print(json.dumps(out, indent=1))
