import json
from collections import Counter, defaultdict
from scipy.stats import fisher_exact
rows = json.load(open('runs/_scratch/adversary-vs-teacher/r5_episodes.json'))
out = {}
fams = ['cardiomegaly', 'effusion_side', 'finding_side', 'inserted_finding']
# eval v4 procedural bank on the same Blue as R5 c0 (gemini_original_k4, repeat 1; reports/eval_v4_baselines.md)
ev4_caught = {'cardiomegaly': (11, 15), 'effusion_side': (2, 5), 'finding_side': (3, 5), 'inserted_finding': (3, 4)}
def tab(sub):
    t = {}
    for f in fams + ['ALL']:
        s = [r for r in sub if f == 'ALL' or r['r5_family'] == f]
        adm = [r for r in s if r['admitted']]; ev = [r for r in adm if r['evaded']]
        t[f] = dict(attempts=len(s), admitted=len(adm), evaded=len(ev),
                    evade_per_attempt=round(len(ev) / len(s), 3) if s else None,
                    evade_given_admitted=round(len(ev) / len(adm), 3) if adm else None,
                    unique_study_evasions=len({r['study_id'] for r in ev}),
                    unique_study_admitted=len({r['study_id'] for r in adm}))
    return t
out['r5_all_blocks'] = tab(rows)
b1 = [r for r in rows if r['block'] == 1]
out['r5_block1_c0'] = tab(b1)
# by family planned target: note family assigned by scheduler, not chosen by Red
ev_m = sum(ev4_caught[f][1] - ev4_caught[f][0] for f in fams); ev_n = sum(ev4_caught[f][1] for f in fams)
out['eval_v4_procedural_c0'] = {f: dict(missed=ev4_caught[f][1] - ev4_caught[f][0], n=ev4_caught[f][1]) for f in fams}
out['eval_v4_procedural_c0']['ALL'] = dict(missed=ev_m, n=ev_n, rate=round(ev_m / ev_n, 3))
tests = {}
for name, sub in [('block1_c0', out['r5_block1_c0']), ('all_blocks', out['r5_all_blocks'])]:
    a = sub['ALL']; tests[name] = dict(
        r5=f"{a['evaded']}/{a['admitted']}", ev4=f"{ev_m}/{ev_n}",
        fisher_p=round(float(fisher_exact([[a['evaded'], a['admitted'] - a['evaded']], [ev_m, ev_n - ev_m]])[1]), 4))
# matched family, block 1, unique studies only
b1adm = [r for r in b1 if r['admitted']]
u = {}
for r in b1adm: u[(r['study_id'], r['r5_family'])] = u.get((r['study_id'], r['r5_family']), []) + [bool(r['evaded'])]
ue = sum(any(v) for v in u.values()); un = len(u)
tests['block1_unique_study_any_evade'] = dict(r5=f"{ue}/{un}", ev4=f"{ev_m}/{ev_n}",
    fisher_p=round(float(fisher_exact([[ue, un - ue], [ev_m, ev_n - ev_m]])[1]), 4))
out['tests_evasion_vs_procedural'] = tests
# distinct failure modes
adm = [r for r in rows if r['admitted']]; ev = [r for r in adm if r['evaded']]
cost = {'arena_only': 2.65367, 'gym_only': 3.00387, 'arena_gym': 2.64638}
attack_stage_cost = {'arena_only': 0.391 + 0.228 + 0.758 + 0.352, 'arena_gym': 0.451 + 0.230 + 0.439 + 0.312}
out['distinct_modes'] = dict(
    attempts=len(rows), evasions=len(ev), unique_study_cell_evasions=len({(r['study_id'], r['cell']) for r in ev}),
    unique_cells_evaded=len({r['cell'] for r in ev}), unique_cells_attempted=len({r['cell'] for r in rows if r['cell']}),
    per_100_attempts_unique_study_cell=round(100 * len({(r['study_id'], r['cell']) for r in ev}) / len(rows), 1),
    total_r5_cost_usd=round(sum(cost.values()), 2),
    unique_study_cell_evasions_per_usd_total=round(len({(r['study_id'], r['cell']) for r in ev}) / sum(cost.values()), 2))
gal = json.load(open('runs/failure-gallery/cause_counts.json'))['groups']
out['gallery_causes'] = {k: {c: n for c, n in gal[k].items() if n} for k in ('R5 missed attacks', 'R5 unique (44)', 'Eval v4 missed attacks', 'Eval v4 unique (28)')}
json.dump(out, open('runs/_scratch/adversary-vs-teacher/part2.json', 'w'), indent=1)
print(json.dumps(out, indent=0)[:4000])
