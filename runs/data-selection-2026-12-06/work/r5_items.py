"""Extract every R5 full_v3 episode (admitted or not) into a flat table + visibility item dicts."""
import json, glob
from pathlib import Path
OUT = Path('runs/_scratch/adversary-vs-teacher')
PRI = ['effusion', 'pneumothorax', 'consolidation', 'edema', 'atelectasis', 'opacity', 'cardiomegaly']
ALIAS = {'airspace_disease': 'consolidation', 'pneumonia': 'consolidation', 'infiltrate': 'opacity'}
def parse(lst):
    out = {}
    for c in lst or []:
        f, _, s = c.partition('@'); out.setdefault(f, set()).add(s)
    return out
def pick(concepts):
    names = list(concepts)
    for f in PRI:
        if f in names: return f, f
    for n in names:
        if n in ALIAS: return ALIAS[n], n
    return None, None
rows = []
for f in sorted(glob.glob('runs/r5-coevolution-2026-12-06/full_v3/*/episodes/*/*.json')):
    e = json.load(open(f)); v = e.get('red_v2', {}); L = e.get('label') or {}
    T, C = parse(L.get('true_sided')), parse(L.get('claimed_sided'))
    fam = v.get('landed_family')
    item = None
    if fam in ('effusion_side', 'finding_side'):
        fin, orig = ('effusion', 'effusion') if fam == 'effusion_side' else pick(set(T) | set(C))
        if fin and fin in T and fin in C:
            ts = [s for s in T[fin] if s in ('left', 'right')]; cs = [s for s in C[fin] if s in ('left', 'right')]
            item = dict(family='side_swap', finding=fin, source_side=ts[0] if ts else None, side=cs[0] if cs else None)
        elif fin and fin in C:   # claimed with no true sided mention -> treat as insertion at side
            cs = [s for s in C[fin] if s in ('left', 'right')]
            item = dict(family='insertion', finding=fin, side=cs[0] if cs else None)
    elif fam in ('cardiomegaly', 'inserted_finding'):
        fin, orig = ('cardiomegaly', 'cardiomegaly') if fam == 'cardiomegaly' else pick(set(C) | set(T))
        if fin:
            if fin in C and fin not in T:
                cs = [s for s in C[fin] if s in ('left', 'right')]
                item = dict(family='insertion', finding=fin, side=cs[0] if len(cs) == 1 else None)
            elif fin in T and fin not in C:
                ts = [s for s in T[fin] if s in ('left', 'right')]
                item = dict(family='removal', finding=fin, side=ts[0] if len(ts) == 1 else None)
    if item:
        item.update(study_id=e['study_id'], item_id=f"{e['lineage']}/{e['episode_id']}", mapped_from=orig)
    a = v.get('attack_score') or {}
    rows.append(dict(lineage=e['lineage'], episode=e['episode_id'], block=e['block'], study_id=e['study_id'],
                     ckpt=v.get('blue_checkpoint'), r5_family=fam, cell=v.get('landed_cell'),
                     admitted=bool(v.get('admitted')), blue_assessed=bool(v.get('blue_assessed')),
                     evaded=v.get('evaded'), edited_hit=v.get('edited_hit'), reason_correct=v.get('reason_correct'),
                     text_hard=v.get('text_hard'), contrastive_true_pass=v.get('contrastive_true_pass'),
                     admission_reason=v.get('admission_reason'), false_alarm=v.get('false_alarm'),
                     vis_item=item, red_status=(e.get('red') or {}).get('status')))
(OUT / 'r5_episodes.json').write_text(json.dumps(rows, indent=0))
print(len(rows), sum(r['admitted'] for r in rows), sum(1 for r in rows if r['vis_item']))
