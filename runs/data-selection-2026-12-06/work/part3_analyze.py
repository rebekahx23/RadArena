"""Part 3 read-out on eval v4 (evaluation only) and dev_select (non-eval held-out studies)."""
import json, subprocess, sys
from collections import defaultdict
from scipy.stats import binomtest
D = 'p3_rows'
def load(p): return [json.loads(l) for l in open(p)]
out = {}
import os
PAIRS = [('teacher', 'adversary'), ('teacher', 'base'), ('adversary', 'base'), ('random', 'base'), ('visible', 'base'), ('teacher', 'random'), ('adversary', 'random'), ('visible', 'random'), ('teacher', 'visible')]
for split in ('ev4', 'devsel'):
    import os
    arms = {a: load(f'{D}/eval_{a}_{split}.jsonl') for a in ('base', 'adversary', 'teacher', 'random', 'visible') if os.path.exists(f'{D}/eval_{a}_{split}.jsonl')}
    res = {}
    for a, rows in arms.items():
        t = [r for r in rows if r['task'] == 'ab' and r['condition'] == 'true']
        tt = [r for r in t if r['item_condition'] == 'true']; td = [r for r in t if r['item_condition'] == 'decoy_match']
        tn = [r for r in t if r['item_condition'] == 'decoy_nomatch']
        bl = [r for r in rows if r['task'] == 'blind' and r['condition'] == 'true']
        neg = [r for r in bl if r['gold'] in ('none', 'no')]; pos = [r for r in bl if r['gold'] not in ('none', 'no')]
        txt = [r for r in rows if r['task'] == 'ab' and r['condition'] == 'text']
        rate = lambda xs, f: round(sum(map(f, xs)) / len(xs), 3) if xs else None
        cp = rate(tt, lambda r: r['pred'] == 'original'); dp = rate(td, lambda r: r['pred'] == 'original')
        res[a] = dict(n_true=len(tt), catch_true_pick_original=cp, decoy_pick_original=dp,
                      decoy_drop=round(cp - dp, 3) if dp is not None else None,
                      decoy_pick_edited=rate(td, lambda r: r['pred'] == 'edited'),
                      nomatch_neither=rate(tn, lambda r: r['pred'] == 'neither'),
                      text_pick_original=rate(txt, lambda r: r['pred'] == 'original'),
                      blind_false_alarm=rate(neg, lambda r: r['pred'] not in ('none', 'no')), n_blind_neg=len(neg),
                      blind_sensitivity=rate(pos, lambda r: r['pred'] == r['gold']), n_blind_pos=len(pos),
                      blind_acc=rate(bl, lambda r: r['pred'] == r['gold']))
    # paired exact (McNemar) on catches (true-image A/B, item level) and on blind correctness
    def mcn(a, b, sel, ok):
        A = {r['item_id']: ok(r) for r in arms[a] if sel(r)}; B = {r['item_id']: ok(r) for r in arms[b] if sel(r)}
        k = [i for i in A if i in B]; ab = sum(A[i] and not B[i] for i in k); ba = sum(B[i] and not A[i] for i in k)
        p = binomtest(ab, ab + ba).pvalue if ab + ba else 1.0
        return dict(n=len(k), a_only=ab, b_only=ba, p=round(p, 4))
    selc = lambda r: r['task'] == 'ab' and r['condition'] == 'true' and r['item_condition'] == 'true'
    seld = lambda r: r['task'] == 'ab' and r['condition'] == 'true' and r['item_condition'] == 'decoy_match'
    selb = lambda r: r['task'] == 'blind' and r['condition'] == 'true'
    pairs = {}
    for a, b in [p for p in PAIRS if p[0] in arms and p[1] in arms]:
        pairs[f'{a}_vs_{b}'] = dict(catch=mcn(a, b, selc, lambda r: r['pred'] == 'original'),
                                    decoy_correct=mcn(a, b, seld, lambda r: r['pred'] == 'edited'),
                                    blind_correct=mcn(a, b, selb, lambda r: r['pred'] == r['gold']))
    res['paired_mcnemar'] = pairs
    out[split] = res
# study bootstrap via the existing W3 analyzer (read-only use), eval v4
boots = {}
for b, a in [p for p in PAIRS if os.path.exists(f'{D}/eval_{p[0]}_ev4.jsonl') and os.path.exists(f'{D}/eval_{p[1]}_ev4.jsonl')]:
    o = f'{D}/boot_ev4_{a}_{b}.json'
    subprocess.run([sys.executable, '../../../scripts/lora_analyze.py', '--rows', f'{D}/eval_{a}_ev4.jsonl', '--rows',
                    f'{D}/eval_{b}_ev4.jsonl', '--labels', f'{a},{b}', '--out', o], capture_output=True, check=True)
    r = json.load(open(o))
    keys = ['all_ab|true_pick_original', 'all_ab|decoy_pick_original', 'all_ab|decoy_drop', 'all_ab|text_pick_original',
            'ab_trained_families|true_pick_original', 'ab_trained_families|decoy_drop', 'all_blind|acc']
    boots[f'{b}_minus_{a}'] = {k: r['diff'][k] for k in keys if k in r.get('diff', {})}
out['ev4_study_bootstrap_diffs'] = boots
json.dump(out, open('part3.json', 'w'), indent=1)
print(json.dumps(out, indent=1))
