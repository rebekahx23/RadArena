"""Part 3 selection from base Qwen3-VL-8B scores on W3 train items (training studies only; eval v4 untouched).
(i) adversary: top-N train items by base loss (-log p(gold)).  (ii) teacher: items base gets wrong, whose gold answer an
independent reader (arena v3 visibility readers, RAD-DINO/XRV, not Qwen) rates visible, label-noise suspects removed,
ranked by the same loss. N = size of (ii) capped at 400."""
import json, sys
from collections import Counter
tr = {json.loads(l)['item_id']: json.loads(l) for l in open('../../lora-blue-2026-12-06/train_items.jsonl')}
rows = [json.loads(l) for l in open(sys.argv[1])]
vis = json.load(open('w3_train_visibility.json'))['tags']
for r in rows:
    r['loss'] = -r['logp'][r['gold']]; r['wrong'] = r['pred'] != r['gold']
    v = vis.get(r['item_id']) or {}
    r['vis'] = v.get('status', 'unknown'); r['lns'] = bool(v.get('label_noise_suspect'))
print('base wrong rate', sum(r['wrong'] for r in rows) / len(rows), len(rows))
teach_pool = sorted([r for r in rows if r['wrong'] and r['vis'] == 'visible' and not r['lns']], key=lambda r: -r['loss'])
N = min(400, len(teach_pool))
teacher = teach_pool[:N]
adversary = sorted(rows, key=lambda r: -r['loss'])[:N]
def desc(s):
    return dict(n=len(s), wrong=sum(r['wrong'] for r in s), mean_loss=round(sum(r['loss'] for r in s) / len(s), 3),
                vis=dict(Counter(r['vis'] for r in s)), lns=sum(r['lns'] for r in s),
                family=dict(Counter(r['family'] for r in s)), condition=dict(Counter(r['item_condition'] for r in s)),
                gold=dict(Counter(r['gold'] for r in s)), studies=len({r['study_id'] for r in s}))
info = {'N': N, 'teacher_pool': len(teach_pool), 'adversary': desc(adversary), 'teacher': desc(teacher),
        'overlap': len({r['item_id'] for r in adversary} & {r['item_id'] for r in teacher}),
        'all_wrong_vis': dict(Counter(r['vis'] for r in rows if r['wrong'])),
        'all_wrong_lns': sum(r['lns'] for r in rows if r['wrong']), 'all_lns': sum(r['lns'] for r in rows),
        'all_vis': dict(Counter(r['vis'] for r in rows))}
for name, s in (('adversary', adversary), ('teacher', teacher)):
    with open(f'p3_{name}_items.jsonl', 'w') as fh:
        for r in s: fh.write(json.dumps(tr[r['item_id']]) + '\n')
json.dump(info, open('p3_selection.json', 'w'), indent=1)
print(json.dumps(info, indent=1))
