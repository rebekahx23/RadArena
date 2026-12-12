"""Extra seeds (coordinator request 17:30): matched s0/s4, abstain s1/s2, teacher s1/s2. Run from runs/_scratch/adversary-vs-teacher."""
import json, random, collections, copy
L = lambda p: [json.loads(l) for l in open(p)]
P = L('runs/lora-blue-2026-12-06/train_items.jsonl')
V0 = L('p3_visible_items.jsonl')
def dump(name, rows):
    with open(f'rep/{name}_items.jsonl', 'w') as f:
        for r in rows: f.write(json.dumps(r) + '\n')
    print(name, len(rows), collections.Counter(r.get('train_condition', r['condition']) for r in rows))
# matched: uniform within visible-seed-0 (family, condition) cells; Random(777 + s)
k = lambda r: (r['family'], r['condition'])
need = collections.Counter(map(k, V0)); groups = collections.defaultdict(list)
for r in P: groups[k(r)].append(r)
for s in (0, 4):
    rng = random.Random(777 + s); out = []
    for g in sorted(need): out += rng.sample(groups[g], need[g])
    dump(f'matched_s{s}', out)
# abstain: visible seed s + 35 blank copies of non-visible pool A/B true items + 35 pool decoy_nomatch; Random(20261306 + s)
for s in (1, 2):
    V = L(f'rep/visible_s{s}_items.jsonl'); vid = {v['item_id'] for v in V}
    rng = random.Random(20261306 + s)
    ab_true = [r for r in P if r['task'] == 'ab' and r['condition'] == 'true' and r['item_id'] not in vid]
    nomatch = [r for r in P if r['condition'] == 'decoy_nomatch' and r['item_id'] not in vid]
    bl = []
    for r in rng.sample(ab_true, 35):
        c = copy.deepcopy(r); c['item_id'] = r['item_id'] + '_blank'; c['train_condition'] = 'blank'; bl.append(c)
    dump(f'abstain_s{s}', V + bl + rng.sample(nomatch, 35))
# teacher: identical Part 3 item set, only training seed changes
for s in (1, 2): dump(f'teacher_s{s}', L('p3_teacher_items.jsonl'))
