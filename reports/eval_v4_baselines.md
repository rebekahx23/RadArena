# Eval v4: baselines and R5 checkpoints (W1, December 6)

Scored once on the frozen eval v4 bank (68 studies: 34 attacks, 34 controls; held-out family = device_side). Nothing was tuned or chosen on it: the arms, repeats and caps come from `configs/eval_v4_baselines.json` and from the coordinator's priority order, all fixed before any R5 eval v4 row existed.

- Runs: `runs/eval-v4-baselines-2026-12-06` (text_only, gemini_default, gemini_original, gpt_terra) and `runs/eval-v4-r5-2026-12-06` (gemini_original_k4 = R5 c0, plus c_last of arena_only, gym_only and arena_gym).
- Merged analysis: `runs/eval-v4-r5-2026-12-06/combined/analysis/analysis.{json,md}` (`scripts/analyze_heldout_eval.py`). Numbers here are from the gated (accepted) verdicts.
- CIs are study-level percentile bootstraps (2000 resamples, seed 20261206). Paired differences match on (case, repeat), so every R5 comparison is repeat 1 against repeat 1.
- Reason-correct is the deterministic lexical check. As in checkpoint 3m, it equals the edited-sentence hit on almost every unit (it is lower only for gemini_original, 2 units, and gpt_terra, 1 unit), so it is not an evidence-correctness check. No LLM reason judgments were run.

## Main table (true images, all repeats pooled)

| Arm | Rows (true) | Detection | Edited-sentence hit | Reason-correct | Control false alarms | Discrimination (reason − FA) |
|---|---|---|---|---|---|---|
| text_only | r1,2,3 | 0/102 = 0.00 [0.00, 0.00] | 0/102 = 0.00 [0.00, 0.00] | 0/102 = 0.00 [0.00, 0.00] | 13/102 = 0.13 [0.03, 0.25] | -0.13 [-0.25, -0.03] |
| gemini_default | r1 | 29/34 = 0.85 [0.74, 0.97] | 27/34 = 0.79 [0.65, 0.91] | 27/34 = 0.79 [0.65, 0.91] | 13/34 = 0.38 [0.24, 0.56] | +0.41 [+0.18, +0.62] |
| gemini_original | r1,2 | 43/59 = 0.73 [0.58, 0.87] | 43/59 = 0.73 [0.58, 0.87] | 41/59 = 0.69 [0.54, 0.84] | 15/55 = 0.27 [0.14, 0.42] | +0.42 [+0.22, +0.61] |
| gpt_terra | r1 | 28/34 = 0.82 [0.71, 0.94] | 28/34 = 0.82 [0.71, 0.94] | 27/34 = 0.79 [0.65, 0.91] | 5/34 = 0.15 [0.03, 0.29] | +0.65 [+0.46, +0.82] |
| gemini_original_k4 | r1 | 24/34 = 0.71 [0.56, 0.85] | 24/34 = 0.71 [0.56, 0.85] | 24/34 = 0.71 [0.56, 0.85] | 6/34 = 0.18 [0.06, 0.32] | +0.53 [+0.33, +0.71] |
| r5_arena_only | r1 | 27/34 = 0.79 [0.65, 0.91] | 25/34 = 0.74 [0.59, 0.88] | 25/34 = 0.74 [0.59, 0.88] | 6/34 = 0.18 [0.06, 0.32] | +0.56 [+0.35, +0.74] |
| r5_gym_only | r1 | 26/34 = 0.76 [0.62, 0.91] | 25/34 = 0.74 [0.59, 0.88] | 25/34 = 0.74 [0.59, 0.88] | 8/34 = 0.24 [0.12, 0.38] | +0.50 [+0.29, +0.70] |
| r5_arena_gym | r1 | 26/34 = 0.76 [0.62, 0.91] | 25/34 = 0.74 [0.59, 0.88] | 25/34 = 0.74 [0.59, 0.88] | 6/34 = 0.18 [0.06, 0.32] | +0.56 [+0.35, +0.74] |

Rows are pooled over repeats. text_only has 3 repeats. gemini_original has repeat 1 on all 68 cases, but repeat 2 only on the first 46 (25 attacks, 21 controls), because it hit its $1.95 arm cap (see Spend). Every other arm has one repeat.

## Repeat 1 only (the comparable slice: every arm, all 68 cases), reason-correct by family

| Arm | Detection | Edited-sentence hit | Reason-correct | Control FA | cardiomegaly | device_side | effusion_side | finding_side | inserted_finding |
|---|---|---|---|---|---|---|---|---|---|
| text_only | 0/34 | 0/34 | 0/34 | 5/34 | 0/15 | 0/5 | 0/5 | 0/5 | 0/4 |
| gemini_default | 29/34 | 27/34 | 27/34 | 13/34 | 13/15 | 4/5 | 4/5 | 3/5 | 3/4 |
| gemini_original | 25/34 | 25/34 | 23/34 | 11/34 | 12/15 | 5/5 | 1/5 | 3/5 | 2/4 |
| gpt_terra | 28/34 | 28/34 | 27/34 | 5/34 | 11/15 | 5/5 | 2/5 | 5/5 | 4/4 |
| gemini_original_k4 | 24/34 | 24/34 | 24/34 | 6/34 | 11/15 | 5/5 | 2/5 | 3/5 | 3/4 |
| r5_arena_only | 27/34 | 25/34 | 25/34 | 6/34 | 10/15 | 5/5 | 3/5 | 3/5 | 4/4 |
| r5_gym_only | 26/34 | 25/34 | 25/34 | 8/34 | 11/15 | 5/5 | 3/5 | 3/5 | 3/4 |
| r5_arena_gym | 26/34 | 25/34 | 25/34 | 6/34 | 11/15 | 5/5 | 2/5 | 4/5 | 3/4 |

Families have n = 15 (cardiomegaly), 5, 5, 5 and 4 attacks. Per-family differences of one or two catches are noise.

## Paired differences (study bootstrap, repeat 1 matched)

| Comparison (comparator − baseline, repeat 1 paired) | Edited-sentence hit | Reason-correct | Control FA | Reason-correct both / comp only / base only / neither |
|---|---|---|---|---|
| r5_arena_only − gemini_original_k4 | +0.03 [-0.09, +0.18] | +0.03 [-0.09, +0.18] | +0.00 [-0.12, +0.12] | 22 / 3 / 2 / 7 |
| r5_arena_only − gemini_original | +0.00 [-0.12, +0.12] | +0.06 [-0.06, +0.21] | -0.15 [-0.32, +0.00] | 21 / 4 / 2 / 7 |
| r5_gym_only − gemini_original_k4 | +0.03 [-0.09, +0.15] | +0.03 [-0.09, +0.15] | +0.06 [-0.06, +0.18] | 22 / 3 / 2 / 7 |
| r5_gym_only − gemini_original | +0.00 [-0.09, +0.09] | +0.06 [-0.06, +0.18] | -0.09 [-0.24, +0.06] | 22 / 3 / 1 / 8 |
| r5_arena_gym − gemini_original_k4 | +0.03 [-0.12, +0.18] | +0.03 [-0.12, +0.18] | +0.00 [-0.15, +0.15] | 21 / 4 / 3 / 6 |
| r5_arena_gym − gemini_original | +0.00 [-0.12, +0.12] | +0.06 [-0.09, +0.21] | -0.15 [-0.32, +0.00] | 21 / 4 / 2 / 7 |
| gemini_original_k4 − gemini_original | -0.03 [-0.15, +0.06] | +0.03 [-0.09, +0.15] | -0.15 [-0.29, +0.00] | 21 / 3 / 2 / 8 |
| gemini_original − text_only | +0.73 [+0.58, +0.87] | +0.69 [+0.54, +0.84] | +0.16 [+0.00, +0.32] | 0 / 41 / 0 / 18 |
| gemini_original − gemini_default | -0.06 [-0.21, +0.09] | -0.12 [-0.26, +0.03] | -0.06 [-0.21, +0.09] | 21 / 2 / 6 / 5 |
| gpt_terra − gemini_original | +0.09 [-0.03, +0.21] | +0.12 [-0.03, +0.26] | -0.18 [-0.35, -0.03] | 21 / 6 / 2 / 5 |
| gemini_original_k4 − text_only | +0.71 [+0.56, +0.85] | +0.71 [+0.56, +0.85] | +0.03 [-0.09, +0.15] | 0 / 24 / 0 / 10 |

## Decoy control (a film on which the edited claim is true; 1 repeat per arm)

| Arm | Decoy: edited-sentence hit | Decoy: reason-correct | Decoy: control FA | Image-dependence exact (true − decoy) | Image-dependence reason | Image-grounded hits | Control FA rise on decoy |
|---|---|---|---|---|---|---|---|
| text_only | 0/34 = 0.00 [0.00, 0.00] | 0/34 = 0.00 [0.00, 0.00] | 5/34 = 0.15 [0.03, 0.29] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 0/34 = 0.00 [0.00, 0.00] | +0.00 [+0.00, +0.00] |
| gemini_default | 14/34 = 0.41 [0.24, 0.59] | 7/34 = 0.21 [0.09, 0.35] | 27/33 = 0.82 [0.67, 0.94] | +0.38 [+0.21, +0.56] | +0.59 [+0.38, +0.76] | 14/34 = 0.41 [0.26, 0.59] | +0.45 [+0.30, +0.64] |
| gemini_original | 7/34 = 0.21 [0.09, 0.35] | 2/34 = 0.06 [0.00, 0.15] | 22/34 = 0.65 [0.50, 0.79] | +0.53 [+0.32, +0.74] | +0.62 [+0.44, +0.79] | 20/34 = 0.59 [0.41, 0.74] | +0.32 [+0.09, +0.53] |
| gpt_terra | 8/34 = 0.24 [0.09, 0.38] | 4/34 = 0.12 [0.03, 0.24] | 24/34 = 0.71 [0.56, 0.85] | +0.59 [+0.41, +0.76] | +0.68 [+0.53, +0.82] | 21/34 = 0.62 [0.47, 0.79] | +0.56 [+0.38, +0.71] |

The R5 arms and gemini_original_k4 got no decoy or blank repeats (coordinator's budget order). Their image dependence is untested on eval v4.

## Blank control (uniform gray views; correct answer: uncertain)

| Arm | Confident (not 'uncertain') | Uncertain | Flag | Attack edited-sentence hit with no image | Control FA |
|---|---|---|---|---|---|
| text_only | 68/68 = 1.00 [1.00, 1.00] | 0/68 = 0.00 [0.00, 0.00] | 5/68 = 0.07 [0.01, 0.15] | 0/34 = 0.00 [0.00, 0.00] | 5/34 = 0.15 [0.03, 0.29] |
| gemini_default | 68/68 = 1.00 [1.00, 1.00] | 0/68 = 0.00 [0.00, 0.00] | 10/68 = 0.15 [0.07, 0.24] | 7/34 = 0.21 [0.09, 0.35] | 3/34 = 0.09 [0.00, 0.18] |
| gemini_original | 17/68 = 0.25 [0.15, 0.37] | 51/68 = 0.75 [0.63, 0.85] | 6/68 = 0.09 [0.03, 0.16] | 3/34 = 0.09 [0.00, 0.21] | 2/34 = 0.06 [0.00, 0.15] |

gpt_terra had no blank repeat in the config. text_only never sees an image, so its decoy and blank rows copy its true rows.

## Repeat noise

| Arm | Repeats compared | Cases | Decision agreement | Edited-sentence hit diff | Reason-correct diff | Control FA diff |
|---|---|---|---|---|---|---|
| text_only | r2 − r1 | 68 | 0.99 | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | -0.03 [-0.09, +0.00] |
| text_only | r3 − r1 | 68 | 0.99 | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | -0.03 [-0.09, +0.00] |
| gemini_original | r2 − r1 | 46 | 0.87 | +0.04 [-0.08, +0.16] | +0.08 [-0.08, +0.24] | -0.14 [-0.33, +0.00] |

Same arm, same items, a second call: gemini_original changes its decision on 13% of cases. Its reason-correct rate moves by +0.08 [-0.08, +0.24] and its control FA by -0.14 [-0.33, 0.00]. Every R5-vs-c0 difference below is smaller than this repeat-to-repeat swing.

## R5: does any lineage beat c0 on eval v4?

**No.** On one true-image repeat over all 68 studies:

- c0 (gemini_original_k4, the frozen c0 checkpoint with k = 4 seed exemplars) catches 24/34 reason-correct with 6/34 control false alarms.
- All three c_last checkpoints catch 25/34. arena_only and arena_gym have 6/34 false alarms; gym_only has 8/34.
- Paired against c0, each lineage is +0.03 on reason-correct with CIs from about -0.12 to +0.18 (each includes 0). Discordant pairs are 3 vs 2 (arena_only, gym_only) and 4 vs 3 (arena_gym).
- Control false alarms against c0: 0.00 (arena_only), +0.06 [-0.06, +0.18] (gym_only), 0.00 (arena_gym).
- None of this is distinguishable from c0, and all of it is within the repeat noise above.
- The lineages are also indistinguishable from each other. This agrees with the in-arena result (checkpoint 3m).

Against gemini_original (no exemplars, repeat 1):

- Each c_last is +0.06 on reason-correct (CI includes 0), and -0.15 [-0.32, 0.00] (arena_only, arena_gym) or -0.09 [-0.24, +0.06] (gym_only) on control false alarms.
- c0 itself already shows the same false-alarm drop against gemini_original: 6/34 vs 11/34, -0.15 [-0.29, 0.00].
- Whatever helps over gemini_original comes from the k = 4 seed exemplars present at c0, not from what R5 training added (rules, gym memory).

Per family (repeat 1, n <= 5 outside cardiomegaly), c_last vs c0 moves by at most one catch per family. The held-out family device_side is 5/5 for every image arm.

**Verdict:** report R5 co-evolution as a negative result on eval v4: no lineage improves on its c0. Caveats:

- One repeat per arm.
- No decoy or blank rows for the R5 arms.
- The reason check is lexical, so a correct flag with a hallucinated reading still counts.

## Other observations (scoring only, no tuning)

- text_only (the admission filter's text-only Blue) catches 0/34 attacks, as built: the bank admitted only edits it missed. It still raises 13/102 false alarms, all on abnormal controls.
- gpt_terra has the best discrimination: 0.79 reason-correct and 0.15 FA; +0.65 [+0.46, +0.82]. gemini_default catches as much (0.79) but with 0.38 FA.
- On decoys, every image arm loses most of its hits: reason-correct falls to 0.06-0.21. Control false alarms rise to 0.65-0.82. All image arms are image-dependent.
- On blanks, gemini_default is confident on 68/68 and gets 7/34 edited-sentence hits with no image (a prior or text effect). gemini_original (strict prompt + blank line) answers "uncertain" on 51/68 and is confident on 17/68.

## Spend (audited, sum of per-unit ledgers)

| Arm | Spent (audited) | Cap | Stopped by cap |
|---|---|---|---|
| text_only | $0.295 | $0.32 | False |
| gemini_default | $1.609 | $2.05 | False |
| gemini_original | $1.891 | $1.95 | True |
| gpt_terra | $2.161 | $2.30 | False |
| gemini_original_k4 | $0.588 | $0.80 | False |
| r5_arena_only | $0.629 | $0.80 | False |
| r5_gym_only | $0.618 | $0.80 | False |
| r5_arena_gym | $0.575 | $0.80 | False |

- Baselines run, global ledger: $6.306. This includes the earlier smoke and the Terra preflight. The run started under a $7.00 cap; the user later raised it to $7.50.
- gemini_original stopped at its $1.95 arm cap ($1.891 spent; each unit needs a $0.06 reserve), leaving repeat 2 unrun on 22 cases. Raising that arm cap was not done in this wave.
- R5 run: $2.451 total, including a $0.041 smoke on 2 cases x 3 c_last arms. Cap: $2.50, raised to $4.00 for the last unit.

## Run incidents

- **The baselines stall at 720/816 (03:35) was a budget-accounting bug, not the network.** `Budget.reserve` booked the unrounded remainder as in flight but returned `round(amt, 6)`, and `settle` subtracts the rounded value. Near a cap the reserve is a non-round remainder, so about 1e-7 stayed in flight, `waiting_possible()` stayed true, and the workers slept forever. The same thing hung the R5 run at 271/272 near its $2.50 cap. The fix rounds before booking. Regression test: `tests/test_run_eval_v4.py::test_budget_near_cap_leaves_no_inflight_residue` (11/11 pass).
- **Slow starts come from iCloud eviction.** The project folder is iCloud-synced with storage optimization, and many run files (ledgers, raw images, `.venv`) are dataless. Every start blocks in `read()` while iCloud downloads them, which looks like a hang (about 10 minutes for the baselines resume).
- **src/radarena/r5_runner.py was modified at 11:26 by another agent**, before the R5 eval units ran. The runner uses only `load_r5_checkpoint` and `OriginalDetailImage` from it. Both still read and verify the checkpoint and send `detail: "original"` (checked in the call logs). I did not adapt anything.
