"""Compact per-arm predictions for runs/adversary-vs-teacher-2026-12-06/predictions (RUN_HYGIENE)."""
import json, os
S = 'runs/_scratch/adversary-vs-teacher/p3_rows'; R = 'runs/adversary-vs-teacher-2026-12-06/predictions'
for a in ('base', 'adversary', 'teacher', 'random', 'visible'):
    for split in ('v5', 'ev4', 'devsel'):
        p = f'{S}/eval_{a}_{split}.jsonl'
        if not os.path.exists(p): continue
        with open(f'{R}/{a}_{split}.jsonl', 'w') as fh:
            for l in open(p):
                r = json.loads(l); lp = r['logp']
                fh.write(json.dumps({'item_id': r['item_id'], 'study_id': r['study_id'], 'family': r['family'], 'task': r['task'],
                                     'item_condition': r['item_condition'], 'condition': r['condition'], 'gold': r['gold'],
                                     'pred': r['pred'], 'pred2': r.get('pred2'), 'correct': r['pred'] == r['gold'],
                                     'margin_orig_minus_edited': round(lp['original'] - lp['edited'], 4) if 'original' in lp else None,
                                     'logp': lp}) + '\n')
print(sorted(os.listdir(R)))
