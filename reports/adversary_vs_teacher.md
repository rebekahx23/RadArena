# Adversary vs teacher selection (hypotheses A and C), December 6

Hypotheses:
- **A:** rewarding Red for Blue's failure selects faint, invisible or mislabeled cases that Blue can't learn from. A teacher-style selection (visible to an independent reader, Blue fails now, label-noise suspects removed) should train Blue better.
- **C:** adversarial search finds real verifier failures more efficiently than random or procedural edits, even though it didn't help train Blue.

Machine-readable numbers: `reports/adversary_vs_teacher.json`. Scripts and intermediate files: `runs/data-selection-2026-12-06/work/`.

Unless a line says otherwise, the visibility scores below come from the existing arena v3 readers (`src/radarena/arena_v3/visibility.py`: RAD-DINO T1 heads, XRV-512, RAD-DINO linear heads). They were refit on Modal CPU from the stored features and embeddings. The refit reproduced the stored pool tags exactly (60/60 checked). No reader ran locally. A score near 1 means the image clearly supports the true sentence over the edited one; "faint" is below the visible threshold (0.95 for removal and side swaps, 0.90 for insertions). Eval v4 is used only as the final read-out in Part 3, never for selection.

## Verdict

- **A, mechanism:** supported on the open Blue, not detectable in R5.
  - Qwen3-VL-8B: ranking items by the base model's own loss picks fainter items (visible 0.49 vs 0.69, p = 3e-10) and twice as many label-noise suspects (0.138 vs 0.071, p = 1e-5). T3's arena v3 search shows the same pattern.
  - R5 (LLM Red vs Gemini): after removing one scheduler-reused study, fooled and caught attacks are equally visible (p = 0.84, n = 23 vs 24, underpowered). Admission keeps R5 attacks *cleaner* than procedural edits.
  - In both cases the effect comes from selecting for failure, not from adversarial search.
- **A, the direct test (Part 3): "teacher beats adversary" is not supported. Both lose to random.**
  - The teacher set as specified (Blue fails now, reader-visible, no suspects) and the adversary set (Blue's 400 worst items) both destroy image dependence on eval v5: 3.45 → about 0.05 nats, -3.4 [-4.4, -2.5] vs base. They are indistinguishable from each other (-0.04 [-0.09, -0.00]).
  - The same recipe on a random 400 improves image dependence (+0.85 [+0.12, +1.51]). On 400 visible, non-suspect items chosen *regardless of failure* it improves more (+2.20 [+1.36, +3.06]; +1.35 [+0.96, +1.74] over random).
  - **Lesson:** the "Blue fails now" filter is what breaks training, because a failure-only set inherits the base model's answer bias as an inverted label prior. The visibility filter helps, but only without the failure filter. One seed per arm.
- **C:** partly supported for finding failures. Not shown to be more *efficient* per $, and not more diverse.
  - R5 Red's admitted attacks fool Gemini Blue at c0 about twice as often as procedural eval v4 edits (0.74 vs 0.34, p = 0.006; unique studies 7/10 vs 10/29, p = 0.07).
  - On arena v3 under the real readers, MAP-Elites lowers the *mean* margin of visible items vs random (proxy Blue, 10 seeds: -0.32 [-0.40, -0.24]) but not the worst tail (bottom-20 -0.05 [-0.16, +0.04]). It also finds fewer visible items and no extra cells.
  - On real Qwen Blue (1 seed) it finds a deeper minimum (-1.27 vs -0.66), but that is one seed.
  - No matched per-$ procedural baseline exists for Gemini.

## Part 1: does selecting for failure pick faint or mislabeled cases? (no model spend)

### 1a. R5: the LLM Red against Gemini 3 Flash Blue

- **Data:** 300 R5 full_v3 episodes and 140 admitted attacks: 92 fooled Blue, 48 caught.
- **Visibility mapping:**
  - effusion_side → effusion side swap;
  - cardiomegaly → cardiomegaly insertion or removal;
  - inserted_finding → insertion, with airspace disease and pneumonia mapped to consolidation.
- **Coverage:** 107 of 137 mappable admitted attacks got a validated reading. finding_side swaps of atelectasis, opacity and edema have no validated side reader, so they are "unknown".

| group | episodes scored | unique (study, cell) | median score (episodes) | median score (unique) | visible, unique | label-noise suspect, unique |
|---|---|---|---|---|---|---|
| R5 fooled Blue | 67 | 23 | 0.034 | 0.962 | 15/23 | 1/23 |
| R5 caught | 40 | 24 | 0.955 | 0.955 | 17/24 | 2/24 |
| R5 not admitted | 45 | 26 | 0.900 | 0.892 | 13/26 | 5/26 |
| arena v3 procedural pool, same cells | 838 | 838 | 0.932 | 0.932 | 496/838 | 95/838 |

- **Episode level, fooled looks much fainter:** MWU p = 0.011, permutation p = 0.004, visible 26/67 vs 26/40, Fisher p = 0.010.
- **That gap comes from one study.** Study 3043 (mild right costophrenic blunting moved to the left) supplies 31 of the 67 scored fooled episodes. It scores 0.034 on the admission head and 0.00 on the independent XRV reader. It comes back because the R5 scheduler reused it for 12 effusion_side slots in each lineage: unilateral effusions are scarce in the pool (see `reports/r5_coevolution.md`). Red didn't choose it.
- **Excluding 3043:** fooled median 0.968 (n = 36) vs caught 0.974 (n = 32), MWU p = 0.93.
- **Deduplicated to unique (study, cell):** fooled 0.962 vs caught 0.955. MWU p = 0.84, permutation p = 0.92, cell-stratified permutation p = 0.98.
- **Label-noise suspects:** fooled 1/23 vs caught 2/24 (Fisher p = 1.0). R5 admitted attacks carry *fewer* suspects than the procedural pool: 2/38 unique vs 95/838 (p = 0.42), or 3/107 episodes vs 95/838 (p = 0.004). The contrastive admission check removes them: non-admitted R5 edits have 5/26 unique and 7/45 episodes (p = 0.008 vs admitted, episode level).
- **Search vs pool:** admitted (search) vs the procedural pool, unique units: 0.948 vs 0.932, p = 0.48. No difference.
- **Small samples:** 23 vs 24 unique units. Only a large faintness effect could have shown up. This is "no evidence", not "evidence of no effect".

### 1b. The same question on an open Blue: Qwen3-VL-8B base on the W3 LoRA training items

These 4,210 items are training studies only, with exact labels. The base model was scored once on Modal (Part 3, step 1). Visibility asks how strongly an independent reader supports the gold answer on the film shown.

| set | n | visible (of tagged) | label-noise suspect |
|---|---|---|---|
| all items | 4210 | 2327/3361 = 0.69 | 297/4210 = 0.071 |
| base answers wrong | 1833 | 723/1174 = 0.62 | 181/1833 = 0.099 |
| base answers right | 2377 | 1604/2187 = 0.73 | 116/2377 = 0.049 |
| **adversary set: 400 highest-loss items** | 400 | 116/238 = 0.49 | 55/400 = 0.138 |

- **Wrong vs right:** visible OR = 0.58, p = 4e-12; suspect OR = 2.1, p = 4e-10.
- **Adversary set vs all items:** visible OR = 0.42, p = 3e-10; suspect OR = 2.1, p = 1e-5.
- **Selection skews to unknowns.** 162 of the 400 adversary items have no validated reader, against 849/4210 overall. 159 are "neither" decoys.
- **Reading:** on this Blue, selecting by failure picks fainter and noisier items, as A predicts. This is selection on Blue's loss alone, with no search.

### 1c. T3 arena v3 search (from `runs/arena-v3/red/*/aggregate.json`, T3's numbers)

| Blue | result |
|---|---|
| Proxy Blue (stand-in scorer, 10 seeds) | Low-margin admitted MAP-Elites items: suspect rate 0.13 [0.09, 0.17] vs 0.10 over all admitted. Random's low-margin tail is equally enriched (0.13 [0.09, 0.17]). Without the image guard: 0.16 vs 0.14. |
| Real Qwen3.8-27B Blue (1 seed) | Low-margin 0.13 (n = 30) vs 0.12 overall (n = 68), MAP-Elites; random 0.13 vs 0.13. |

The enrichment comes from selecting for low margin at all, not from search. The audit uses RAD-DINO, which T1 admission also uses.

### 1d. Did lineages whose wins were fainter improve less?

| lineage | wins (evaded) | scored | faint share of wins | eval v4 reason-correct vs c0 |
|---|---|---|---|---|
| arena_only | 27 | 19 | 0.47 | +0.03 [-0.09, +0.18] |
| gym_only | 35 | 25 | 0.64 | +0.03 [-0.09, +0.15] |
| arena_gym | 30 | 23 | 0.70 | +0.03 [-0.12, +0.18] |

- **Answer:** this can't be tested. There are 3 lineages, all three improved by the same amount within noise, and the faint share comes mostly from how many times each lineage drew study 3043.

### 1e. Offline regret / learnability re-rank on the arena v3 head (coordinator request; numpy, $0)

- **Head:** the c1 arena v3 head (`aggregator.ABLATIONS[C1_ABLATION]`: image part plus tools, CV-selected), refit on equal-size subsets of the 800 scored train items.
- **Reference Blue:** c0 (raw `q_img_margin_sum`).
- **Read-out:** dev_frozen decoy gap (standardised) and the n = 58 text-balanced subset. Raw dev AUC isn't used.

| training set (n) | ref fail rate | suspect | dev decoy gap (std) [95% CI] | text-balanced acc | text-balanced AUC | text-balanced decoy gap |
|---|---|---|---|---|---|---|
| failure only: most negative ref margin (200) | 0.87 | 0.055 | **-0.84** [-0.95, -0.74] | 0.28 | 0.18 | -0.81 |
| learnability: visible, not suspect, smallest \|ref margin\| (200) | 0.22 | 0.00 | 1.16 [1.07, 1.25] | 0.84 | 0.94 | 1.19 |
| random (200, 10 seeds; mean, range) | 0.20 | 0.08 | 1.16 (0.97–1.30) | 0.90 (0.88–0.95) | 0.96 | 1.21 |
| all 800 | 0.22 | 0.06 | 1.08 [0.99, 1.17] | 0.90 | 0.96 | 1.20 |
| teacher-fail: visible, not suspect, ref margin < 0 (44, all available) | 1.00 | 0.00 | **-0.57** [-0.70, -0.45] | 0.33 | 0.24 | -0.60 |
| failure only, size-matched (44) | 1.00 | 0.02 | **-0.70** [-0.81, -0.60] | 0.31 | 0.17 | -0.75 |
| random (44, 10 seeds) | 0.20 | – | 1.07 (0.57–1.31) | 0.86 | 0.93 | 1.14 |

- **Failure-only sets invert the head.** Any set of items where the reference Blue fails pushes the head to the wrong sign, and the visibility filter barely helps (-0.57 vs -0.70).
- **Learnability selection** (visible, not suspect, uncertain) only matches random. It doesn't beat it.
- **Caveat:** for a 12-feature antisymmetric head, "train only on failures" is selection on the outcome. It mostly shows that a failure-only set lacks the successes that fix the sign. Read it as a warning about pure failure selection, not as evidence for teacher selection.

## Part 2: is adversarial search a better audit tool? (no model spend)

### 2a. R5 LLM Red vs procedural edits on the same Blue (real Gemini 3 Flash Blue)

The procedural baseline is the eval v4 bank on gemini_original_k4 (= R5 c0, repeat 1). That bank is procedural edits that passed an image-hard admission check, so it compares to R5 *admitted* attacks. eval v4 is only read here; nothing is selected or trained on it.

| | R5 block 1 (Blue = c0) | R5 all blocks (c0–c3) | eval v4 procedural on c0 |
|---|---|---|---|
| evaded / admitted | 17/23 = 0.74 | 92/140 = 0.66 | 10/29 = 0.34 |
| evaded / Red attempt | 17/75 = 0.23 | 92/300 = 0.31 | n/a |
| unique studies evaded / admitted | 7/10 | 33/47 | 10/29 |

- **Fisher tests:** block 1 0.74 vs 0.34, p = 0.006; all blocks p = 0.003; block 1 unique studies 7/10 vs 10/29, p = 0.07.
- **Matched families:**
  - side swaps (effusion_side + finding_side), block 1: 17/18 vs 5/10, p = 0.013; unique studies 7/7 vs 5/10;
  - cardiomegaly, all blocks: 21/37 vs 4/15, p = 0.07;
  - inserted finding: 8/23 vs 1/4, p = 1.0.
- **Caveats:**
  - eval v4 has 5 or fewer attacks per side family;
  - R5 families are assigned by the scheduler, so Red chooses only the edit within the family;
  - R5 side swaps lean on one reused study (3043).
- **Distinct failure modes:** 35 unique (study, cell) evasions in 300 attempts (11.7 per 100 attempts). The total R5 cost was $8.30, about 4.2 unique evasions per $. That $8.30 also pays for Blue updates and replay. The attack-only stages (red + text Blue + contrastive check + Blue on the attack) cost $1.73 in arena_only.
- **Failure gallery causes:** R5 misses cover perception_limit, no_deliberation, laterality_convention and other. Eval v4 misses add possible_label_noise and have a much larger "other" share.
- **Not computable from saved data:** a matched per-$ figure for procedural edits on Gemini. The eval v4 bank's generation cost isn't separated from its admission cost.

### 2b. T3 MAP-Elites vs random on arena v3 (T3's runs, visible items under the real readers)

| Blue | metric | MAP-Elites − random |
|---|---|---|
| **Proxy (stand-in scorer), 10 seeds** | mean margin of visible items | **-0.32 [-0.40, -0.24]**, 10/10 lower |
| | bottom-20 mean margin | -0.05 [-0.16, +0.04], 6/10 lower |
| | minimum margin | +0.12 [0.00, +0.35], 0/10 lower |
| | visible items found | -51 [-66, -37], fewer than random |
| | matched coarse cells | -0.09 [-0.12, -0.06] |
| **Real Qwen3.8-27B Blue, 1 seed** | minimum margin | -1.27 vs -0.66 |
| | bottom-20 mean margin | -0.38 vs -0.20 |
| | mean margin | 0.22 vs 0.37 |
| | visible items | 81 vs 75 |
| | coarse cells | 31 vs 35 |
| | matched cells | +0.01 [-0.05, +0.06] |
| | spend | about $2.42 of scoring rows |

- **Correction to the earlier figure:** the stand-in result (-0.20 [-0.35, -0.06], 9/10 seeds) used stub visibility labels. Under the real readers it mostly disappears on the worst tail.

## Part 3: direct test of A, LoRA on an open Blue (Modal, about $8.2)

### Setup

- **Blue and recipe:** Qwen3-VL-8B-Instruct with W3's language-side LoRA recipe (`scripts/lora_modal.py`, copied as `runs/data-selection-2026-12-06/work/teacher_lora_modal.py`, app `radarena-teacher`). r = 16, lr 2e-4, 3 epochs, effective batch 16, seed 0, identical for every arm.
- **Candidate pool:** W3's 4,210 training-study items: A/B "which version matches the film" on true, matching-decoy and non-matching-decoy films, plus report-blind questions. The base model gets 43.5% wrong.

| arm (n = 400 each) | how chosen | base wrong | suspects | gold answers |
|---|---|---|---|---|
| (i) adversary | the 400 items with the highest base loss | 400 | 55 | 159 "neither", 96 "edited", 5 "original" |
| (ii) teacher | the highest-loss items among those the base gets wrong, the reader rates visible, and that aren't suspects (pool 723) | 400 | 0 | 176 "edited", 41 "original" |
| control: random | uniform sample | 195 | – | balanced |
| control: visible | visible and not suspect, sampled regardless of base outcome | 112 | 0 | balanced |

- Adversary and teacher share 106 items. The controls were added after (i) and (ii) were seen to collapse, to separate "failure selection" from "fine-tuning on 400 items at all".
- **Leakage check:** 0 training items from the 110 eval v5 studies, and 0 in the whole W3 pool. Eval v4 and eval v5 were used only for this read-out.
- **Primary read-out:** eval v5 graded A/B margins (56 attacks). Margin = log p(original) − log p(edited), averaged over both orders, on true, decoy and blank films. Study bootstrap.
- **Secondary read-outs:** eval v4 (binary, 3-way readout) and W3 dev_select (held-out non-eval studies).

### Eval v5 graded (primary; 56 attacks, nats)

| arm | true margin | decoy margin | image dependence (true − decoy) | true − text | true − blank | true picks original, both orders | decoy picks edited, both orders |
|---|---|---|---|---|---|---|---|
| base | 2.40 | -1.05 | 3.45 | 1.73 | 1.75 | 33/56 | 20/56 |
| (i) adversary | -1.07 | -1.15 | 0.08 | -0.11 | -0.31 | 12/56 | 25/56 |
| (ii) teacher | -0.99 | -1.03 | 0.03 | -0.09 | -0.30 | 12/56 | 25/56 |
| random 400 | 1.98 | -2.32 | 4.30 | 1.99 | 1.63 | 42/56 | 38/56 |
| visible 400 | 2.73 | -2.92 | **5.65** | 2.74 | 2.41 | 43/56 | 40/56 |

Paired differences in image dependence (study bootstrap 95% CI) and true-film both-orders catches (exact McNemar):

| comparison | image dependence | catches |
|---|---|---|
| teacher − adversary | -0.04 [-0.09, -0.00] | 12 vs 12, p = 1.0 |
| teacher − base | -3.42 [-4.44, -2.48] | 12 vs 33, p = 0.0005 |
| adversary − base | -3.37 [-4.34, -2.49] | 12 vs 33, p = 0.0005 |
| random − base | +0.85 [+0.12, +1.51] | 42 vs 33, p = 0.035 |
| visible − base | +2.20 [+1.36, +3.06] | 43 vs 33, p = 0.021 |
| visible − random | +1.35 [+0.96, +1.74] | 43 vs 42, p = 1.0 |
| teacher − visible | -5.62 [-6.82, -4.47] | 12 vs 43, p < 1e-4 |

- **Where the visible-over-random gain comes from:** cardiomegaly (n = 35, +1.96). It is zero on finding_side (n = 15).
- **Composition confound:** the visible set has no non-matching decoys and no side swaps, because side swaps mostly lack a validated reader. Its gain over random may be partly that difference.
- **Reference:** W3's m2 (all 4,210 items, 1 epoch) gained +1.08 [+0.32, +1.88] over base on the same metric.

### Eval v4 (secondary; 34 attack pairs × 2 orders = 68 true-film rows) and dev_select

| arm | eval v4 catch (true picks original) | eval v4 decoy picks original | eval v4 decoy drop | eval v4 blind false alarms (n = 180) | dev_select catch | dev_select decoy drop | dev_select blind false alarms (n = 246) |
|---|---|---|---|---|---|---|---|
| base | 0.62 | 0.46 | 0.16 | 0.27 | 0.77 | 0.28 | 0.31 |
| (i) adversary | 0.12 | 0.12 | 0.00 | 0.39 | 0.09 | -0.00 | 0.32 |
| (ii) teacher | 0.40 | 0.38 | 0.01 | 0.39 | 0.29 | 0.01 | 0.33 |
| random 400 | 0.72 | 0.19 | 0.53 | 0.04 | 0.80 | 0.61 | 0.02 |
| visible 400 | 0.78 | 0.25 | 0.53 | 0.03 | 0.88 | 0.64 | 0.01 |

- **Teacher vs adversary on eval v4 catches:** 19 vs 0 discordant (p < 1e-4). This is an answer-prior artefact. The adversary model answers "neither" (it trained on 159 "neither" golds), and the teacher model drifts to "edited". Neither model's answers depend on the film (decoy drop ≈ 0). The 2-way graded eval v5 margins show they are equivalent.
- **Teacher − base, eval v4:** catch -0.22 [-0.41, -0.03], decoy drop -0.15 [-0.28, -0.03].
- **Adversary − base, eval v4:** catch -0.50 [-0.65, -0.32].
- **Sample size:** with 34 pairs, eval v4 can't separate random from visible (decoy drop 0.53 vs 0.53).

### What this says about A

- **Selecting on current failure is harmful for this Blue,** whether the failures come from an adversary ranking or from a "teacher" that keeps only visible, clean failures. A failure-only set of a biased model is answer-imbalanced and image-uninformative: the fine-tuned model learns the inverse of the base model's prior and stops looking at the film.
- **The part of A that holds:** filtering for reader-visible, non-suspect items helps (visible > random > base). But it must sample successes as well as failures.
- **Limits:**
  - one seed per arm;
  - one recipe (3 epochs on 400 items), which overfits small sets (train loss 0.05–0.20);
  - the teacher set had to be failures by the task's definition.
- A teacher that mixes failures with visible successes, the natural next arm, was not run.

## Sample-size warnings

- **R5 fooled vs caught:** 23 vs 24 unique (study, cell) units.
- **R5 lineage test:** 3 lineages. It can't be tested.
- **Eval v4 families:** 5 or fewer attacks per family.
- **T3 real-Qwen search:** 1 seed.
- **Part 3:** 1 training seed per arm. Eval v5 has 56 attacks: powered for differences of about 1 nat, not for binary differences of a few cases.

## Spend

- **Modal: about $8.21** of the $20 cap (container-seconds × list rates):
  - A100-80GB: base train scoring $1.19, adversary $1.77, teacher $1.52, base eval $0.46;
  - H100: eval v5 for three arms $0.34, random $1.49, visible $1.42;
  - CPU visibility tagging $0.02.
- **OpenRouter:** $0.
- **Apps:** all `radarena-teacher*` apps stopped (checked with `modal app list`).
- **Run folder:** `runs/adversary-vs-teacher-2026-12-06/`. Adapters stay on volume `radarena-teacher-out`.

