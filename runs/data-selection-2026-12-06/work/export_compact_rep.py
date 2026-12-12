"""Compact per-run predictions for the replication (RUN_HYGIENE)."""
import json, os, glob
S = 'runs/_scratch/adversary-vs-teacher/rep/rows'; R = 'runs/adversary-vs-teacher-2026-12-06/predictions/replication'
os.makedirs(R, exist_ok=True)
for p in sorted(glob.glob(f'{S}/eval_*_s*_*.jsonl')):
    name = os.path.basename(p)[5:]
    if name.startswith(('base_s0', 'adversary_s0', 'visible_s0', 'random_s0')): continue  # already in predictions/
    with open(f'{R}/{name}', 'w') as fh:
        for l in open(p):
            r = json.loads(l); lp = r['logp']
            fh.write(json.dumps({'item_id': r['item_id'], 'study_id': r['study_id'], 'family': r['family'], 'task': r['task'],
                                 'item_condition': r['item_condition'], 'condition': r['condition'], 'gold': r['gold'],
                                 'pred': r['pred'], 'pred2': r.get('pred2'), 'correct': r['pred'] == r['gold'],
                                 'margin_orig_minus_edited': round(lp['original'] - lp['edited'], 4) if 'original' in lp else None,
                                 'logp': lp}) + '\n')
print(len(os.listdir(R)), 'files')
