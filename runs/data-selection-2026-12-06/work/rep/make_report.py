import os
"""Formats rep_analysis.json (computed on Modal CPU) into reports/data_selection.{md,json}. Text formatting only."""
import json, time, subprocess
R = 'reports/data_selection'
o = json.load(open('rep_analysis.json'))
spend = json.load(open('spend_rep.json')) if __import__('os').path.exists('spend_rep.json') else {}
status = open('status.txt').read().strip() if __import__('os').path.exists('status.txt') else ''
A = o['arms']
def f(a, m, sec='eval_v5'):
    x = A[a][sec][m]
    if x.get('mean') is None: return '–'
    if x['n'] < 2: return f"{x['mean']:.2f} (n=1)"
    return f"{x['mean']:.2f} ± {x['sd']:.2f} [{x['ci95'][0]:.2f}, {x['ci95'][1]:.2f}]"
order = [a for a in ('base', 'visible', 'random', 'matched', 'adversary', 'teacher', 'abstain') if a in A]
L = []
L.append('# Data selection for Blue LoRA training: replication across seeds (December 6)\n')
L.append(f'Status: {status}\n')
L.append('This replicates `reports/adversary_vs_teacher.md` Part 3 with more seeds, using the same Qwen3-VL-8B recipe (language-side LoRA r = 16, lr 2e-4, 3 epochs, 400 items, W3 training-study pool).')
L.append('- **Primary read-out:** eval v5 graded A/B margins (56 attacks, both orders).')
L.append('- **Secondary read-out:** eval v4. Neither eval set, nor S5, is ever trained or tuned on.')
L.append('- **Stats:** run on Modal CPU (`runs/_scratch/adversary-vs-teacher/rep/rep_analyze.py`).')
L.append('- **Seeds:**')
L.append('  - visible, random and matched sets are re-sampled for every seed, and the training-order seed changes too;')
L.append('  - adversary is the same 400 items each time; only the training order changes;')
L.append('  - teacher is the identical Part 3 teacher item set each time; only the training order changes (seed 0 trained on A100 in Part 3, seeds 1-2 on H100);')
L.append('  - seed 0 of base, visible, random, adversary and teacher is the Part 3 run;')
L.append('  - extra seeds added 17:30-18:15 PT (matched s0/s4, abstain s1/s2, teacher s1/s2) use `rep/build_extra.py`: same sampling procedure, but a re-implemented sampler, so their RNG streams differ from the earlier seeds.\n')
L.append('Arms:')
L.append('- **visible:** 400 items rated visible by an independent reader (RAD-DINO / XRV) and not label-noise suspects, regardless of whether Blue fails.')
L.append('- **random:** 400 uniform items.')
L.append("- **matched:** random items with the visible set's exact (family, condition) mix: mostly cardiomegaly and blind questions, no non-matching decoys, no side swaps.")
L.append("- **adversary:** the 400 items with the highest base loss.")
L.append("- **teacher:** the Part 3 teacher selection (400 items, `p3_teacher_items.jsonl`).")
L.append("- **abstain:** visible plus 35 blank-image A/B items and 35 non-matching decoys, all labelled \"neither\" (470 items).\n")
L.append('## Eval v5 (primary): mean ± SD [95% t-CI] across seeds\n')
L.append('| arm | seeds | image dependence (true − decoy, nats) | true film, both orders correct | decoy film, both orders pick edited | blank film, picks "neither" | true margin |')
L.append('|---|---|---|---|---|---|---|')
for a in order:
    L.append(f"| {a} | {len(A[a]['seeds'])} | {f(a,'image_dependence')} | {f(a,'true_both')} | {f(a,'decoy_edited_both')} | {f(a,'blank_neither')} | {f(a,'true_margin')} |")
L.append('\n## Paired comparisons on eval v5 image dependence\n')
L.append('Per-attack image dependence is averaged over each arm\'s seeds and differenced attack by attack.')
L.append('- **CIs:** study bootstrap, seed bootstrap (attacks fixed), and a two-level seed × study bootstrap (the most conservative).')
L.append('- **p values:** paired t over 56 attacks, and Welch t over seed-level means.\n')
L.append('| comparison | seeds (a, b) | diff | study CI | seed CI | seed × study CI | paired-t p | seed-level Welch p | cardiomegaly (n = 35) | finding_side (n = 15) | device_side (n = 4) | inserted (n = 2) |')
L.append('|---|---|---|---|---|---|---|---|---|---|---|---|')
for k, v in o['paired_eval_v5'].items():
    bf = v['by_family']; g = lambda x: f"{bf[x][1]:+.2f}" if x in bf else '–'
    wp = f"{v['seed_level_welch_p']:.3g}" if v.get('seed_level_welch_p') is not None else '–'
    L.append(f"| {k} | {v['seeds'][0]}, {v['seeds'][1]} | {v['image_dependence_diff']:+.2f} | {v['study_boot_ci95']} | {v['seed_boot_ci95']} | {v['seed_and_study_boot_ci95']} | {v['paired_p']:.2g} | {wp} | {g('cardiomegaly')} | {g('finding_side')} | {g('device_side')} | {g('inserted_finding')} |")
L.append('\n## Eval v5 image dependence by family: mean ± SD across seeds\n')
fams = ['cardiomegaly', 'finding_side', 'device_side', 'inserted_finding']
L.append('| arm | ' + ' | '.join(f"{x} (n = {A[order[0]]['n_family'].get(x, '?')})" for x in fams) + ' |')
L.append('|---|' + '---|' * len(fams))
for a in order:
    L.append(f"| {a} | " + ' | '.join(f(a, x, 'eval_v5_by_family') if x in A[a]['eval_v5_by_family'] else '–' for x in fams) + ' |')
L.append('\nEval v5 contains no effusion_side attacks. Side swaps appear as finding_side (n = 15) and device_side (n = 4, a family held out of training).\n')
L.append('## Eval v4 (secondary; 34 attack pairs): mean ± SD across seeds\n')
L.append('| arm | catch (true film picks original) | decoy drop | blank film picks "neither" | blind false alarms |')
L.append('|---|---|---|---|---|')
for a in order:
    L.append(f"| {a} | {f(a,'catch','eval_v4')} | {f(a,'decoy_drop','eval_v4')} | {f(a,'blank_neither','eval_v4')} | {f(a,'blind_false_alarm','eval_v4')} |")
L.append('\n## Per-run eval v5 numbers\n')
L.append('| arm | seed | image dependence | true both | decoy edited both | blank neither | eval v4 decoy drop |')
L.append('|---|---|---|---|---|---|---|')
for a in order:
    for s, v in sorted(o['per_run'][a].items()):
        L.append(f"| {a} | {s} | {v['image_dependence']:.2f} | {v['true_both']:.2f} | {v['decoy_edited_both']:.2f} | {v['blank_neither']:.2f} | {v['ev4'].get('decoy_drop', float('nan')):.2f} |")
if os.path.exists('rep_analysis_18runs.json'):
    O = json.load(open('rep_analysis_18runs.json')); ch = []
    for a in order:
        if a in O['arms'] and O['arms'][a]['seeds'] != A[a]['seeds']:
            for m in ('image_dependence', 'true_both', 'decoy_edited_both', 'blank_neither'):
                x = O['arms'][a]['eval_v5'][m]; old = f"{x['mean']:.2f}" + (f" ± {x['sd']:.2f} [{x['ci95'][0]:.2f}, {x['ci95'][1]:.2f}]" if x['n'] > 1 else '')
                ch.append(f"| {a} | {m} | {old} (seeds {O['arms'][a]['seeds']}) | {f(a, m)} (seeds {A[a]['seeds']}) |")
    for k, v in O['paired_eval_v5'].items():
        n = o['paired_eval_v5'].get(k)
        if n and v['seeds'] != n['seeds']:
            ch.append(f"| {k} | image dependence diff, seed × study CI | {v['image_dependence_diff']:+.2f} {v['seed_and_study_boot_ci95']} | {n['image_dependence_diff']:+.2f} {n['seed_and_study_boot_ci95']} |")
    if ch:
        L.append('\n## Superseded numbers (18-run version, 16:22 PT) vs current\n')
        L.append('These are the rows that changed when the extra seeds were added. The current numbers are the ones to cite.\n')
        L.append('| arm / comparison | metric | superseded (18 runs) | current |'); L.append('|---|---|---|---|'); L += ch
L.append('\n'+(open('interpretation.md').read() if os.path.exists('interpretation.md') else 'INTERPRETATION_PLACEHOLDER')+'\n')
L.append(f"## Spend\n\n{json.dumps(spend)}\n")
open(R + '.md', 'w').write('\n'.join(L))
json.dump({'analysis': o, 'spend': spend, 'status': status}, open(R + '.json', 'w'), indent=1)
print('wrote', R)
