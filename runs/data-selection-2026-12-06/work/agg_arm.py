"""Offline regret/learnability re-rank on arena v3: refit the c1 head (ABLATIONS[C1_ABLATION]) on equal-size
training subsets chosen (a) by failure only (most negative reference-Blue margin) and (b) by learnability
(visible by reader, not label-noise suspect, reference Blue uncertain = smallest |margin|), plus random subsets.
Reference Blue = arena v3 c0 (raw q_img_margin_sum, true image). Evaluated on dev_frozen decoy gap and the
text-balanced subset only. Numpy only, small (800 x 12 features)."""
import json, sys, random
import numpy as np
sys.path.insert(0, 'src')
from radarena.arena_v3 import aggregator as A, scorer as S
OUT = 'runs/_scratch/adversary-vs-teacher/agg_arm.json'
tr_items = [i for i in S.load_pool('runs/arena-v3/pools/train.jsonl') if i['split'] == 'train']
dv_items = [i for i in S.load_pool('runs/arena-v3/pools/dev_frozen.jsonl') if i['split'] == 'dev_frozen']
tr, trd = A.feature_rows(tr_items, 'true'), A.feature_rows(tr_items, 'decoy')
dv, dvd = A.feature_rows(dv_items, 'true'), A.feature_rows(dv_items, 'decoy')
vis = A.load_visibility()
REF = 'q_img_margin_sum'
for r in tr:
    v = vis.get(r['item_id']) or {}
    r['_ref'] = float(r.get(REF) or 0.0); r['_lns'] = bool(v.get('label_noise_suspect')); r['_status'] = v.get('status')
print('train rows', len(tr), 'dev', len(dv), 'dev decoy', len(dvd))
N = 200
fail = sorted(tr, key=lambda r: r['_ref'])[:N]
elig = [r for r in tr if r['visible_not_suspect']]
learn = sorted(elig, key=lambda r: abs(r['_ref']))[:N]
teach_fail = sorted([r for r in elig if r['_ref'] < 0], key=lambda r: r['_ref'])
def desc(s):
    return dict(n=len(s), ref_margin_median=round(float(np.median([r['_ref'] for r in s])), 3),
                ref_fail_rate=round(float(np.mean([r['_ref'] < 0 for r in s])), 3),
                lns_rate=round(float(np.mean([r['_lns'] for r in s])), 3),
                visible_rate=round(float(np.mean([r['_status'] == 'visible' for r in s])), 3),
                unknown_rate=round(float(np.mean([r['_status'] == 'unknown' for r in s])), 3),
                families={f: sum(r['family'] == f for r in s) for f in sorted({r['family'] for r in s})})
feats = A.ABLATIONS[A.C1_ABLATION]
def ev(rows, nb=500):
    h = A.select_and_fit(rows, feats)
    m = A.metrics(dv, dvd, lambda r: A.head_margin(h, r), n_boot=nb)
    tb = m.get('text_balanced', {})
    return dict(chosen=h['selection']['chosen'], dev_decoy_gap_std=round(m['decoy_gap_std'], 3),
                dev_decoy_gap_std_ci=[round(x, 3) for x in m['ci95'].get('decoy_gap_std', [])],
                dev_pair_true_gt_decoy=round(m['pair_true_gt_decoy'], 3),
                tb_n=tb.get('n'), tb_acc=round(tb.get('acc', float('nan')), 3), tb_auc=round(tb.get('auc', float('nan')), 3),
                tb_decoy_gap_std=round(tb.get('decoy_gap_std', float('nan')), 3),
                tb_pair_true_gt_decoy=round(tb.get('pair_true_gt_decoy', float('nan')), 3),
                dev_auc_not_headline=round(m['auc'], 3))
res = {'reference_blue': f'arena v3 c0 = raw {REF} (true image)', 'N': N, 'n_train_rows': len(tr),
       'eligible_visible_not_suspect': len(elig), 'n_teacher_fail_available': len(teach_fail), 'sets': {}}
sets = {'failure_only (most negative ref margin)': fail, 'learnability (visible, not suspect, smallest |ref margin|)': learn,
        'all_train_800': tr}
if len(teach_fail) >= 30:
    sets[f'teacher_fail (visible, not suspect, ref margin < 0; n={len(teach_fail)})'] = teach_fail
    sets[f'failure_only_size_matched_to_teacher_fail'] = sorted(tr, key=lambda r: r['_ref'])[:len(teach_fail)]
for k, s in sets.items():
    res['sets'][k] = {'desc': desc(s), 'eval': ev(s)}
    print(k, res['sets'][k])
rnd = []
for seed in range(10):
    s = random.Random(seed).sample(tr, N)
    rnd.append(ev(s, nb=0))
res['sets']['random_200 (10 seeds)'] = {'desc': desc(random.Random(0).sample(tr, N)),
    'eval_mean': {k: round(float(np.mean([x[k] for x in rnd])), 3) for k in ('dev_decoy_gap_std', 'tb_acc', 'tb_auc', 'tb_decoy_gap_std', 'tb_pair_true_gt_decoy')},
    'eval_range': {k: [round(min(x[k] for x in rnd), 3), round(max(x[k] for x in rnd), 3)] for k in ('dev_decoy_gap_std', 'tb_acc', 'tb_auc', 'tb_decoy_gap_std')}}
print('random', res['sets']['random_200 (10 seeds)'])
k = len(teach_fail); rk = [ev(random.Random(100 + i).sample(tr, k), nb=0) for i in range(10)]
res['sets'][f'random_{k} (10 seeds)'] = {'eval_mean': {q: round(float(np.mean([x[q] for x in rk])), 3) for q in ('dev_decoy_gap_std', 'tb_acc', 'tb_auc', 'tb_decoy_gap_std')},
    'eval_range': {q: [round(min(x[q] for x in rk), 3), round(max(x[q] for x in rk), 3)] for q in ('dev_decoy_gap_std', 'tb_acc', 'tb_auc')}}
print('random_k', res['sets'][f'random_{k} (10 seeds)'])
json.dump(res, open(OUT, 'w'), indent=1)
