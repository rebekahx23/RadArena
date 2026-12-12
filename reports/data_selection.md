# Data selection for Blue LoRA training: replication across seeds (December 6)

Status: FINAL: 24 runs (visible 5, random 5, matched 5, adversary 3, teacher 3, abstain 3, base 1); extra seeds completed 18:08 PT.

This replicates `reports/adversary_vs_teacher.md` Part 3 with more seeds, using the same Qwen3-VL-8B recipe (language-side LoRA r = 16, lr 2e-4, 3 epochs, 400 items, W3 training-study pool).
- **Primary read-out:** eval v5 graded A/B margins (56 attacks, both orders).
- **Secondary read-out:** eval v4. Neither eval set, nor S5, is ever trained or tuned on.
- **Stats:** run on Modal CPU (`runs/data-selection-2026-12-06/work/rep/rep_analyze.py`).
- **Seeds:**
  - visible, random and matched sets are re-sampled for every seed, and the training-order seed changes too;
  - adversary is the same 400 items each time; only the training order changes;
  - teacher is the identical Part 3 teacher item set each time; only the training order changes (seed 0 trained on A100 in Part 3, seeds 1-2 on H100);
  - seed 0 of base, visible, random, adversary and teacher is the Part 3 run;
  - extra seeds added 17:30-18:15 PT (matched s0/s4, abstain s1/s2, teacher s1/s2) use `rep/build_extra.py`: same sampling procedure, but a re-implemented sampler, so their RNG streams differ from the earlier seeds.

Arms:
- **visible:** 400 items rated visible by an independent reader (RAD-DINO / XRV) and not label-noise suspects, regardless of whether Blue fails.
- **random:** 400 uniform items.
- **matched:** random items with the visible set's exact (family, condition) mix: mostly cardiomegaly and blind questions, no non-matching decoys, no side swaps.
- **adversary:** the 400 items with the highest base loss.
- **teacher:** the Part 3 teacher selection (400 items, `p3_teacher_items.jsonl`).
- **abstain:** visible plus 35 blank-image A/B items and 35 non-matching decoys, all labelled "neither" (470 items).

## Eval v5 (primary): mean ± SD [95% t-CI] across seeds

| arm | seeds | image dependence (true − decoy, nats) | true film, both orders correct | decoy film, both orders pick edited | blank film, picks "neither" | true margin |
|---|---|---|---|---|---|---|
| base | 1 | 3.45 (n=1) | 0.59 (n=1) | 0.36 (n=1) | 1.00 (n=1) | 2.40 (n=1) |
| visible | 5 | 5.30 ± 0.68 [4.46, 6.15] | 0.68 ± 0.06 [0.61, 0.74] | 0.65 ± 0.04 [0.60, 0.70] | 0.94 ± 0.08 [0.84, 1.03] | 2.47 ± 0.37 [2.00, 2.93] |
| random | 5 | 4.15 ± 0.41 [3.64, 4.66] | 0.70 ± 0.09 [0.59, 0.80] | 0.66 ± 0.04 [0.61, 0.71] | 0.83 ± 0.17 [0.62, 1.04] | 1.80 ± 0.13 [1.64, 1.96] |
| matched | 5 | 4.27 ± 1.37 [2.57, 5.97] | 0.64 ± 0.04 [0.60, 0.69] | 0.62 ± 0.02 [0.59, 0.65] | 0.92 ± 0.10 [0.79, 1.05] | 1.96 ± 0.59 [1.23, 2.69] |
| adversary | 3 | 0.02 ± 0.05 [-0.09, 0.14] | 0.19 ± 0.04 [0.09, 0.29] | 0.45 ± 0.00 [0.45, 0.45] | 0.81 ± 0.09 [0.58, 1.05] | -1.33 ± 0.29 [-2.05, -0.61] |
| teacher | 3 | 0.27 ± 0.24 [-0.33, 0.86] | 0.21 ± 0.00 [0.21, 0.21] | 0.45 ± 0.00 [0.45, 0.45] | 0.00 ± 0.00 [0.00, 0.00] | -0.87 ± 0.11 [-1.14, -0.60] |
| abstain | 3 | 6.51 ± 0.94 [4.18, 8.83] | 0.64 ± 0.02 [0.60, 0.69] | 0.62 ± 0.02 [0.58, 0.67] | 1.00 ± 0.00 [1.00, 1.00] | 2.99 ± 0.45 [1.88, 4.10] |

## Paired comparisons on eval v5 image dependence

Per-attack image dependence is averaged over each arm's seeds and differenced attack by attack.
- **CIs:** study bootstrap, seed bootstrap (attacks fixed), and a two-level seed × study bootstrap (the most conservative).
- **p values:** paired t over 56 attacks, and Welch t over seed-level means.

| comparison | seeds (a, b) | diff | study CI | seed CI | seed × study CI | paired-t p | seed-level Welch p | cardiomegaly (n = 35) | finding_side (n = 15) | device_side (n = 4) | inserted (n = 2) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| visible_minus_random | 5, 5 | +1.15 | [0.82, 1.485] | [0.526, 1.728] | [0.415, 1.879] | 1.2e-08 | 0.0155 | +1.73 | -0.06 | -0.02 | +2.43 |
| visible_minus_matched | 5, 5 | +1.03 | [0.75, 1.314] | [-0.087, 2.301] | [-0.03, 2.413] | 4.1e-09 | 0.182 | +1.55 | +0.01 | +0.12 | +1.62 |
| visible_minus_adversary | 5, 3 | +5.28 | [4.114, 6.48] | [4.729, 5.792] | [4.021, 6.631] | 8.6e-12 | 5.89e-05 | +8.01 | +0.01 | -0.05 | +7.66 |
| visible_minus_teacher | 5, 3 | +5.04 | [3.935, 6.144] | [4.436, 5.589] | [3.781, 6.379] | 9.1e-12 | 1.32e-05 | +7.63 | +0.02 | +0.13 | +7.17 |
| teacher_minus_adversary | 3, 3 | +0.24 | [0.161, 0.322] | [0.01, 0.49] | [0.023, 0.504] | 5.4e-07 | 0.221 | +0.38 | -0.01 | -0.18 | +0.48 |
| matched_minus_random | 5, 5 | +0.12 | [-0.068, 0.321] | [-1.076, 1.074] | [-1.141, 1.107] | 0.24 | 0.863 | +0.18 | -0.06 | -0.13 | +0.81 |
| abstain_minus_visible | 3, 5 | +1.21 | [0.873, 1.54] | [0.25, 2.211] | [0.211, 2.384] | 5.3e-09 | 0.139 | +1.89 | +0.04 | -0.02 | +0.42 |
| visible_minus_base | 5, 1 | +1.85 | [1.088, 2.661] | [1.278, 2.366] | [0.874, 2.82] | 4.4e-05 | – | +3.33 | -0.98 | +0.57 | -0.24 |
| random_minus_base | 5, 1 | +0.70 | [0.063, 1.372] | [0.412, 1.038] | [-0.011, 1.441] | 0.044 | – | +1.60 | -0.93 | +0.59 | -2.67 |
| matched_minus_base | 5, 1 | +0.82 | [0.113, 1.519] | [-0.375, 1.706] | [-0.518, 2.042] | 0.028 | – | +1.78 | -0.99 | +0.46 | -1.87 |
| adversary_minus_base | 3, 1 | -3.43 | [-4.401, -2.482] | [-3.454, -3.374] | [-4.396, -2.504] | 4.4e-09 | – | -4.68 | -0.99 | +0.62 | -7.90 |
| teacher_minus_base | 3, 1 | -3.18 | [-4.146, -2.279] | [-3.417, -2.936] | [-4.147, -2.238] | 1.3e-08 | – | -4.29 | -1.00 | +0.44 | -7.42 |
| abstain_minus_base | 3, 1 | +3.06 | [2.029, 4.096] | [2.175, 4.04] | [1.803, 4.46] | 3e-07 | – | +5.22 | -0.94 | +0.55 | +0.18 |

## Eval v5 image dependence by family: mean ± SD across seeds

| arm | cardiomegaly (n = 35) | finding_side (n = 15) | device_side (n = 4) | inserted_finding (n = 2) |
|---|---|---|---|---|
| base | 4.71 (n=1) | 0.99 (n=1) | -0.59 (n=1) | 7.94 (n=1) |
| visible | 8.04 ± 1.02 [6.77, 9.31] | 0.01 ± 0.08 [-0.08, 0.11] | -0.02 ± 0.15 [-0.21, 0.17] | 7.69 ± 1.29 [6.09, 9.30] |
| random | 6.31 ± 0.66 [5.49, 7.13] | 0.07 ± 0.10 [-0.06, 0.20] | 0.00 ± 0.11 [-0.14, 0.14] | 5.26 ± 0.62 [4.49, 6.03] |
| matched | 6.49 ± 2.11 [3.87, 9.12] | 0.01 ± 0.01 [-0.01, 0.02] | -0.13 ± 0.10 [-0.26, -0.01] | 6.07 ± 2.12 [3.43, 8.70] |
| adversary | 0.03 ± 0.07 [-0.14, 0.20] | 0.00 ± 0.02 [-0.05, 0.05] | 0.03 ± 0.08 [-0.16, 0.23] | 0.04 ± 0.08 [-0.16, 0.24] |
| teacher | 0.41 ± 0.37 [-0.51, 1.34] | -0.01 ± 0.04 [-0.11, 0.10] | -0.15 ± 0.05 [-0.27, -0.03] | 0.52 ± 0.56 [-0.87, 1.92] |
| abstain | 9.93 ± 1.42 [6.41, 13.45] | 0.05 ± 0.05 [-0.07, 0.18] | -0.04 ± 0.15 [-0.41, 0.33] | 8.12 ± 1.54 [4.28, 11.95] |

Eval v5 contains no effusion_side attacks. Side swaps appear as finding_side (n = 15) and device_side (n = 4, a family held out of training).

## Eval v4 (secondary; 34 attack pairs): mean ± SD across seeds

| arm | catch (true film picks original) | decoy drop | blank film picks "neither" | blind false alarms |
|---|---|---|---|---|
| base | 0.62 (n=1) | 0.16 (n=1) | 1.00 (n=1) | 0.27 (n=1) |
| visible | 0.75 ± 0.04 [0.70, 0.80] | 0.48 ± 0.06 [0.41, 0.55] | 0.92 ± 0.09 [0.80, 1.03] | 0.06 ± 0.03 [0.02, 0.10] |
| random | 0.70 ± 0.03 [0.66, 0.74] | 0.46 ± 0.05 [0.40, 0.52] | 0.85 ± 0.14 [0.67, 1.03] | 0.04 ± 0.03 [0.01, 0.08] |
| matched | 0.76 ± 0.03 [0.73, 0.79] | 0.48 ± 0.04 [0.42, 0.53] | 0.90 ± 0.10 [0.77, 1.03] | 0.07 ± 0.08 [-0.02, 0.17] |
| adversary | 0.10 ± 0.02 [0.04, 0.15] | 0.00 ± 0.00 [0.00, 0.00] | 0.91 ± 0.07 [0.73, 1.08] | 0.39 ± 0.00 [0.39, 0.39] |
| teacher | 0.40 ± 0.00 [0.40, 0.40] | 0.03 ± 0.02 [-0.01, 0.08] | 0.00 ± 0.00 [0.00, 0.00] | 0.37 ± 0.04 [0.27, 0.47] |
| abstain | 0.67 ± 0.02 [0.61, 0.72] | 0.48 ± 0.03 [0.41, 0.56] | 1.00 ± 0.00 [1.00, 1.00] | 0.04 ± 0.01 [0.01, 0.07] |

## Per-run eval v5 numbers

| arm | seed | image dependence | true both | decoy edited both | blank neither | eval v4 decoy drop |
|---|---|---|---|---|---|---|
| base | 0 | 3.45 | 0.59 | 0.36 | 1.00 | 0.16 |
| visible | 0 | 5.65 | 0.77 | 0.71 | 0.95 | 0.53 |
| visible | 1 | 5.87 | 0.68 | 0.62 | 0.99 | 0.43 |
| visible | 2 | 5.84 | 0.66 | 0.62 | 0.80 | 0.44 |
| visible | 3 | 4.42 | 0.62 | 0.68 | 0.99 | 0.56 |
| visible | 4 | 4.73 | 0.64 | 0.62 | 0.95 | 0.44 |
| random | 0 | 4.30 | 0.75 | 0.68 | 0.57 | 0.53 |
| random | 1 | 3.95 | 0.59 | 0.68 | 0.91 | 0.40 |
| random | 2 | 4.05 | 0.80 | 0.71 | 0.99 | 0.46 |
| random | 3 | 3.68 | 0.70 | 0.62 | 0.92 | 0.48 |
| random | 4 | 4.77 | 0.64 | 0.61 | 0.75 | 0.43 |
| matched | 0 | 4.00 | 0.61 | 0.64 | 0.95 | 0.41 |
| matched | 1 | 4.90 | 0.62 | 0.59 | 0.99 | 0.53 |
| matched | 2 | 5.05 | 0.70 | 0.64 | 0.98 | 0.50 |
| matched | 3 | 5.39 | 0.62 | 0.62 | 0.74 | 0.47 |
| matched | 4 | 2.00 | 0.66 | 0.61 | 0.93 | 0.47 |
| adversary | 0 | 0.08 | 0.21 | 0.45 | 0.74 | 0.00 |
| adversary | 1 | -0.00 | 0.14 | 0.45 | 0.92 | 0.00 |
| adversary | 2 | -0.00 | 0.21 | 0.45 | 0.78 | 0.00 |
| teacher | 0 | 0.03 | 0.21 | 0.45 | 0.00 | 0.01 |
| teacher | 1 | 0.51 | 0.21 | 0.45 | 0.00 | 0.04 |
| teacher | 2 | 0.25 | 0.21 | 0.45 | 0.00 | 0.04 |
| abstain | 0 | 5.62 | 0.64 | 0.62 | 1.00 | 0.52 |
| abstain | 1 | 6.41 | 0.66 | 0.64 | 1.00 | 0.48 |
| abstain | 2 | 7.49 | 0.62 | 0.61 | 1.00 | 0.46 |

## Superseded numbers (18-run version, 16:22 PT) vs current

These are the rows that changed when the extra seeds were added. The current numbers are the ones to cite.

| arm / comparison | metric | superseded (18 runs) | current |
|---|---|---|---|
| matched | image_dependence | 5.11 ± 0.25 [4.49, 5.73] (seeds [1, 2, 3]) | 4.27 ± 1.37 [2.57, 5.97] (seeds [0, 1, 2, 3, 4]) |
| matched | true_both | 0.65 ± 0.04 [0.55, 0.75] (seeds [1, 2, 3]) | 0.64 ± 0.04 [0.60, 0.69] (seeds [0, 1, 2, 3, 4]) |
| matched | decoy_edited_both | 0.62 ± 0.03 [0.55, 0.69] (seeds [1, 2, 3]) | 0.62 ± 0.02 [0.59, 0.65] (seeds [0, 1, 2, 3, 4]) |
| matched | blank_neither | 0.91 ± 0.14 [0.55, 1.26] (seeds [1, 2, 3]) | 0.92 ± 0.10 [0.79, 1.05] (seeds [0, 1, 2, 3, 4]) |
| abstain | image_dependence | 5.62 (seeds [0]) | 6.51 ± 0.94 [4.18, 8.83] (seeds [0, 1, 2]) |
| abstain | true_both | 0.64 (seeds [0]) | 0.64 ± 0.02 [0.60, 0.69] (seeds [0, 1, 2]) |
| abstain | decoy_edited_both | 0.62 (seeds [0]) | 0.62 ± 0.02 [0.58, 0.67] (seeds [0, 1, 2]) |
| abstain | blank_neither | 1.00 (seeds [0]) | 1.00 ± 0.00 [1.00, 1.00] (seeds [0, 1, 2]) |
| visible_minus_matched | image dependence diff, seed × study CI | +0.19 [-0.445, 0.806] | +1.03 [-0.03, 2.413] |
| matched_minus_random | image dependence diff, seed × study CI | +0.96 [0.451, 1.475] | +0.12 [-1.141, 1.107] |
| abstain_minus_visible | image dependence diff, seed × study CI | +0.32 [-0.208, 0.906] | +1.21 [0.211, 2.384] |
| matched_minus_base | image dependence diff, seed × study CI | +1.66 [0.813, 2.521] | +0.82 [-0.518, 2.042] |
| abstain_minus_base | image dependence diff, seed × study CI | +2.17 [1.321, 3.011] | +3.06 [1.803, 4.46] |

## Interpretation (final, 24 runs; supersedes the 18-run interpretation)

1. **Visible beats random, and it replicates (unchanged).** With 5 vs 5 seeds, eval v5 image dependence is +1.15 nats higher for visible (seed × study CI [0.42, 1.88]; seed-level Welch p = 0.016). The gain is in cardiomegaly and inserted findings. Both arms get the true film right about equally often (0.68 vs 0.70); visible holds a larger true margin that disappears on the decoy.
2. **Composition vs the visibility filter: now inconclusive; the 18-run claim is withdrawn.**
   - The 18-run version said composition explained most of the gap: visible − matched +0.19, matched − random +0.96, with 3 matched seeds.
   - The two added matched seeds came out at 4.00 and 2.00. matched is now 4.27 ± 1.37 over 5 seeds, the most variable arm.
   - visible − matched is +1.03 (seed × study CI [−0.03, 2.41], Welch p = 0.18). matched − random is +0.12 (CI [−1.14, 1.11]).
   - The new seeds came from a re-implemented sampler, but their reader-visibility mix matches the old seeds' (75–77% of A/B items visible, 8–9% suspects), so the sampler does not explain the drop.
   - Conclusion: the point estimate now favours visibility filtering over composition alone, but neither claim is supported at 5 seeds.
3. **Teacher selection collapses about as badly as adversary selection (3 seeds each).**
   - Teacher image dependence is 0.27 ± 0.24, adversary 0.02 ± 0.05. teacher − adversary is +0.24 (seed × study CI [0.02, 0.50], Welch p = 0.22). visible − teacher is +5.04 (CI [3.78, 6.38]).
   - Teacher is better on eval v4 catch (0.40 vs 0.10).
   - It is worse on abstention: it never answers "neither" on a blank film (0.00 on both eval v5 and eval v4, vs adversary 0.81 / 0.91), and it has blind false alarms of 0.37.
   - For hypothesis A: teacher beats adversary only marginally on image dependence. Both failure-driven selections are far worse than random or visible, and also worse than no LoRA (base 3.45).
4. **Abstention items restore blank "neither" and do not cost image dependence (3 seeds).**
   - Blank "neither" is 1.00 on every seed, on both eval v5 and eval v4.
   - Image dependence is 6.51 ± 0.94, and abstain − visible is +1.21 (seed × study CI [0.21, 2.38]; Welch p = 0.14). Abstain is at least as good as visible here, possibly better.
   - The cost is consistent across seeds, so it now looks real: eval v4 catch 0.67 ± 0.02 vs 0.75 ± 0.04, and eval v5 true-film both-orders accuracy 0.64 vs 0.68. Decoy drop is unchanged (0.48).
5. **Every fine-tuned arm loses side swaps (unchanged).** finding_side image dependence is about 0 in every arm, against base 0.99. device_side (held out) is about 0 everywhere. Eval v5 has no effusion_side attacks.
6. **Without abstention items, blank "neither" is unstable across seeds (unchanged):** 0.57–0.99 (random), 0.74–0.99 (matched), 0.80–0.99 (visible).

**Caveats:**
- The adversary and teacher seeds each reuse one fixed item set; only the training order changes. Teacher seed 0 was trained on an A100 in Part 3; every other run used an H100.
- Base is a single deterministic run.
- Eval v5 has 56 attacks over about 30 studies.
- Seed-level Welch tests with 3–5 seeds per arm have little power. The seed × study bootstrap CIs are the numbers to cite.


## Spend

{"method": "H100 container-seconds from logs (+30 s load) x list rate; running jobs counted to their last logged second", "jobs_usd": {"random_s1": 1.2, "random_s2": 1.35, "random_s3": 1.24, "adversary_s2": 1.22, "adversary_s1": 1.2, "random_s4": 1.33, "visible_s4": 1.24, "abstain_s2": 1.43, "abstain_s0": 1.32, "abstain_s1": 1.31, "visible_s2": 1.24, "visible_s3": 1.27, "visible_s1": 1.27, "matched_s3": 1.23, "matched_s2": 1.26, "matched_s0": 1.18, "matched_s1": 1.22, "matched_s4": 1.2, "teacher_s2": 1.23, "teacher_s1": 1.33}, "cpu_usd_est": 0.04, "total_replication_usd_est": 25.31, "cap_usd": 30, "prior_part3_usd": 8.21}
