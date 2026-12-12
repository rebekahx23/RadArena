"""Cross-seed analysis (runs on Modal CPU). Input dir with eval_<run>_{v5,ev4}.jsonl; run = <arm>_s<seed>."""
import json, sys, os, re, collections
import numpy as np
from scipy import stats
D = sys.argv[1]
runs = collections.defaultdict(dict)
for f in os.listdir(D):
    m = re.match(r'eval_(.+)_s(\d)_(v5|ev4)\.jsonl$', f)
    if m: runs[m.group(1)][(int(m.group(2)), m.group(3))] = [json.loads(l) for l in open(f'{D}/{f}')]
dec = lambda k: f"ev5{int(k[3:]) + 1:04d}"
def v5_stats(rows):
    P = collections.defaultdict(lambda: collections.defaultdict(list)); meta = {}; acc = collections.defaultdict(list); blank = []
    for r in rows:
        lp = r['logp']; P[r['pair_key']][r['condition']].append(lp['original'] - lp['edited'])
        meta[r['pair_key']] = (r['study_id'], r['family'], r['item_condition'])
        if r['condition'] == 'true': acc[r['pair_key']].append(r.get('pred2'))
        if r['condition'] == 'blank': blank.append(r['pred'] == 'neither')
    P = {k: {c: float(np.mean(v)) for c, v in d.items()} for k, d in P.items()}
    trues = sorted(k for k in meta if meta[k][2] == 'true')
    both = lambda k, w: int(len(acc[k]) == 2 and all(x == w for x in acc[k]))
    imgdep = {k: P[k]['true'] - P[dec(k)]['true'] for k in trues}
    fam = collections.defaultdict(list)
    for k in trues: fam[meta[k][1]].append(imgdep[k])
    return dict(imgdep=imgdep, meta={k: meta[k] for k in trues},
                image_dependence=float(np.mean(list(imgdep.values()))),
                true_both=float(np.mean([both(k, 'original') for k in trues])),
                decoy_edited_both=float(np.mean([both(dec(k), 'edited') for k in trues])),
                blank_neither=float(np.mean(blank)),
                true_margin=float(np.mean([P[k]['true'] for k in trues])),
                by_family={f: float(np.mean(v)) for f, v in fam.items()}, n_family={f: len(v) for f, v in fam.items()},
                hits_true={k: both(k, 'original') for k in trues})
def ev4_stats(rows):
    t = [r for r in rows if r['task'] == 'ab' and r['condition'] == 'true']
    tt = [r for r in t if r['item_condition'] == 'true']; td = [r for r in t if r['item_condition'] == 'decoy_match']
    bl = [r for r in rows if r['task'] == 'ab' and r['condition'] == 'blank']
    neg = [r for r in rows if r['task'] == 'blind' and r['condition'] == 'true' and r['gold'] in ('none', 'no')]
    c = np.mean([r['pred'] == 'original' for r in tt]); d = np.mean([r['pred'] == 'original' for r in td])
    return dict(catch=float(c), decoy_pick_original=float(d), decoy_drop=float(c - d),
                blank_neither=float(np.mean([r['pred'] == 'neither' for r in bl])),
                blind_false_alarm=float(np.mean([r['pred'] not in ('none', 'no') for r in neg])))
def agg(vals):
    v = np.array(vals, float); n = len(v)
    if n < 2: return dict(n=n, mean=float(v.mean()) if n else None)
    sd = float(v.std(ddof=1)); h = float(stats.t.ppf(0.975, n - 1) * sd / np.sqrt(n))
    return dict(n=n, mean=round(float(v.mean()), 3), sd=round(sd, 3), ci95=[round(float(v.mean()) - h, 3), round(float(v.mean()) + h, 3)], values=[round(x, 3) for x in v])
out = {'arms': {}, 'per_run': {}}
S5 = {}
for arm, d in sorted(runs.items()):
    seeds = sorted({s for s, _ in d})
    s5 = {s: v5_stats(d[(s, 'v5')]) for s in seeds if (s, 'v5') in d}
    s4 = {s: ev4_stats(d[(s, 'ev4')]) for s in seeds if (s, 'ev4') in d}
    S5[arm] = s5
    out['per_run'][arm] = {str(s): {**{k: round(v, 3) for k, v in s5[s].items() if isinstance(v, float)},
                                     'by_family': {f: round(x, 3) for f, x in s5[s]['by_family'].items()},
                                     'ev4': {k: round(v, 3) for k, v in s4.get(s, {}).items()}} for s in s5}
    fams = sorted({f for s in s5.values() for f in s['by_family']})
    out['arms'][arm] = dict(seeds=list(s5),
        eval_v5={m: agg([s5[s][m] for s in s5]) for m in ('image_dependence', 'true_both', 'decoy_edited_both', 'blank_neither', 'true_margin')},
        eval_v5_by_family={f: agg([s5[s]['by_family'][f] for s in s5]) for f in fams},
        n_family=next(iter(s5.values()))['n_family'] if s5 else {},
        eval_v4={m: agg([s4[s][m] for s in s4]) for m in ('catch', 'decoy_drop', 'blank_neither', 'blind_false_alarm')})
# paired tests on eval v5 image dependence: per-attack mean over seeds; study bootstrap + paired t; seed-level Welch
rng = np.random.default_rng(1)
def paired(a, b):
    A, B = S5[a], S5[b]; keys = sorted(next(iter(A.values()))['imgdep'])
    meta = next(iter(A.values()))['meta']
    da = np.array([np.mean([A[s]['imgdep'][k] for s in A]) for k in keys]); db = np.array([np.mean([B[s]['imgdep'][k] for s in B]) for k in keys])
    d = da - db; studies = [meta[k][0] for k in keys]
    u = collections.defaultdict(list)
    for x, st in zip(d, studies): u[st].append(x)
    ks = list(u); bs = [np.mean([x for i in rng.choice(len(ks), len(ks)) for x in u[ks[i]]]) for _ in range(4000)]
    t = stats.ttest_rel(da, db)
    seed_a = [A[s]['image_dependence'] for s in A]; seed_b = [B[s]['image_dependence'] for s in B]
    w = stats.ttest_ind(seed_a, seed_b, equal_var=False) if len(seed_a) > 1 and len(seed_b) > 1 else None
    fam = collections.defaultdict(list)
    for x, k in zip(d, keys): fam[meta[k][1]].append(x)
    # binary true both-orders, majority over seeds per attack
    ha = np.array([np.mean([A[s]['hits_true'][k] for s in A]) for k in keys]); hb = np.array([np.mean([B[s]['hits_true'][k] for s in B]) for k in keys])
    # two-level bootstrap: resample seeds within each arm and studies (attacks clustered by study)
    sa, sb = list(A), list(B)
    MA = np.array([[A[s]['imgdep'][k] for k in keys] for s in sa]); MB = np.array([[B[s]['imgdep'][k] for k in keys] for s in sb])
    st_idx = collections.defaultdict(list)
    for j, st in enumerate(studies): st_idx[st].append(j)
    stl = list(st_idx); hbs = []
    for _ in range(4000):
        cols = [j for i in rng.choice(len(stl), len(stl)) for j in st_idx[stl[i]]]
        ra = rng.choice(len(sa), len(sa)); rb = rng.choice(len(sb), len(sb))
        hbs.append(MA[ra][:, cols].mean() - MB[rb][:, cols].mean())
    # seed-only bootstrap (attacks fixed)
    sbs = [MA[rng.choice(len(sa), len(sa))].mean() - MB[rng.choice(len(sb), len(sb))].mean() for _ in range(4000)]
    return dict(n_attacks=len(keys), seeds=[len(A), len(B)], image_dependence_diff=round(float(d.mean()), 3),
                seed_and_study_boot_ci95=[round(float(np.percentile(hbs, 2.5)), 3), round(float(np.percentile(hbs, 97.5)), 3)],
                seed_boot_ci95=[round(float(np.percentile(sbs, 2.5)), 3), round(float(np.percentile(sbs, 97.5)), 3)],
                study_boot_ci95=[round(float(np.percentile(bs, 2.5)), 3), round(float(np.percentile(bs, 97.5)), 3)],
                paired_t=round(float(t.statistic), 2), paired_p=float(t.pvalue),
                seed_level_welch_p=(float(w.pvalue) if w is not None else None),
                by_family={f: [len(v), round(float(np.mean(v)), 3)] for f, v in fam.items()},
                true_both_diff_mean_over_seeds=round(float((ha - hb).mean()), 3))
out['paired_eval_v5'] = {}
for a, b in (('visible', 'random'), ('visible', 'matched'), ('visible', 'adversary'), ('visible', 'teacher'), ('teacher', 'adversary'), ('matched', 'random'), ('abstain', 'visible'),
             ('visible', 'base'), ('random', 'base'), ('matched', 'base'), ('adversary', 'base'), ('teacher', 'base'), ('abstain', 'base')):
    if a in S5 and b in S5 and S5[a] and S5[b]:
        out['paired_eval_v5'][f'{a}_minus_{b}'] = paired(a, b)
json.dump(out, open(sys.argv[2], 'w'), indent=1)
print(json.dumps(out['arms'], indent=0)[:3000])
