"""Map W3 LoRA train items to visibility pseudo-items: how strongly an independent reader supports the GOLD answer
on the shown film (image_study). removal-style = gold says finding present; insertion-style = gold says absent;
side_swap-style = gold side vs the other side."""
import json, re
from pathlib import Path
tr = [json.loads(l) for l in open('../../lora-blue-2026-12-06/train_items.jsonl')]
FIND = ['effusion', 'pneumothorax', 'consolidation', 'atelectasis', 'opacity', 'edema']
def sides(t):
    return [w for w in re.findall(r'\b(left|right)\b', t.lower())]
out = []
for t in tr:
    u = t['image_study']; it = None
    if t['task'] == 'blind':
        q, a = t['question'], t['answer']
        if a in ('none', 'no'):
            it = dict(family='insertion', finding=q, side=None)
        else:
            it = dict(family='removal', finding=q, side=None if a == 'yes' else a)
    elif t['condition'] in ('true', 'decoy_match') and not t['family'].startswith('r5_'):
        fam, var = t['family'], t.get('variant')
        flip = t['condition'] == 'decoy_match'   # image supports the edited text
        if fam == 'cardiomegaly':
            ins = (var == 'add') != flip
            it = dict(family='insertion' if ins else 'removal', finding='cardiomegaly', side=None)
        elif fam == 'inserted_finding':
            f, s = var.split('_')
            it = dict(family='removal' if flip else 'insertion', finding=f, side=s)
        elif fam in ('finding_side', 'effusion_side'):
            txt = (t['original'] + ' ' + t['edited']).lower()
            f = 'effusion' if fam == 'effusion_side' else next((x for x in FIND if x in txt), None)
            so, se = sides(t['original']), sides(t['edited'])
            if f and so and se and so[0] != se[0]:
                ts, es = (se[0], so[0]) if flip else (so[0], se[0])
                it = dict(family='side_swap', finding=f, source_side=ts, side=es)
    if it:
        it.update(study_id=u, item_id=t['item_id'])
        out.append(it)
Path('w3_vis_items.json').write_text(json.dumps(out))
print(len(tr), len(out))
