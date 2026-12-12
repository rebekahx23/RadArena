# Eval power: could our evaluation detect a real Blue improvement? (December 6)

**Short answer: no, not on eval v4 as it was run.** On 34 attacks with one repeat, the smallest catch-rate gain we could
detect at 80% power is about **+0.25 (about +8.5 catches)**. The R5 checkpoints moved by +0.03 (+1 catch). Detecting
+0.03 would take about 2,000 attacks at one repeat. So "R5 did not beat c0 on eval v4" is an **underpowered null**.
It is not evidence that R5 learned nothing. The in-arena signal and the graded-margin analyses below point the same
way: small effects that a 34-pair binary test cannot see.

Inputs: `runs/eval-v4-r5-2026-12-06/combined/predictions.jsonl` (repeat 1 of every arm, repeat 2 of gemini_original),
`runs/arena-v3/scores/{c0,c1,c1both}.jsonl`, `runs/arena-v3/pools/dev_frozen.visibility.jsonl`,
`runs/lora-blue-2026-12-06/out/{m1,m2}`. Numbers: `reports/eval_power.json`. Scripts (light stats over jsonl, no model
calls): `runs/eval-v5-score-2026-12-06/power.py`, `runs/eval-v5-score-2026-12-06/graded.py`.
Everything here is alpha 0.05 two-sided, power 0.80, paired.

## 1. Eval v4 (binary catches and false alarms)

### Measured noise

| Quantity | Value | Source |
|---|---|---|
| Repeat discordance, attacks (same arm, second call) | 3/25 = 0.12 | gemini_original r1 vs r2 |
| Repeat discordance, controls | 3/21 = 0.14 | gemini_original r1 vs r2 |
| Repeat decision change, all cases | 0.13 | `reports/eval_v4_baselines.md` |
| Checkpoint discordance, attacks (c_last vs c0) | 5/34, 5/34, 7/34 (0.15–0.21) | arena_only, gym_only, arena_gym |
| c0 catch rate / false-alarm rate | 24/34 = 0.71 / 6/34 = 0.18 | gemini_original_k4 |

The checkpoint-vs-checkpoint discordance (0.15–0.21) is about the size of the repeat discordance (0.12–0.14). Two
R5 checkpoints disagree about as often as one checkpoint disagrees with itself.

### Minimum detectable effect (MDE)

Three methods:
- **McNemar, analytic.** Noise discordance psi0 = 0.13 (catches) or 0.14 (FA). The improvement adds one-way
  discordant pairs.
- **Conditional McNemar.** Discordance fixed at psi0. This is optimistic.
- **Simulation.** Beta-Bernoulli item model fitted to the c0 rate and the repeat discordance. Improvement converts
  misses to catches. Exact McNemar at k = 1; paired t-test on per-item means at k = 3. 1,500 sims per cell.

Catch-rate MDE (absolute, on attacks):

| attacks n | analytic k=1 | conditional k=1 | **sim k=1** | **sim k=3** |
|---:|---:|---:|---:|---:|
| **34 (eval v4)** | 0.31 | 0.17 | **0.25** | **0.13** |
| 68 | 0.19 | 0.12 | 0.17 | 0.09 |
| 100 | 0.15 | 0.10 | 0.13 | 0.07 |
| 150 | 0.11 | 0.08 | 0.11 | 0.06 |
| 200 | 0.09 | 0.07 | 0.09 | 0.05 |
| 300 | 0.07 | 0.06 | 0.07 | 0.04 |
| 500 | 0.05 | 0.05 | 0.06 | 0.03 |

False-alarm MDE (absolute drop, on controls). At n = 34 and k = 1 no drop is detectable: c0's false-alarm rate is
0.18, so the largest possible drop (to 0) is below the MDE.

| controls n | analytic k=1 | sim k=1 | sim k=3 |
|---:|---:|---:|---:|
| **34** | 0.31 | **not reachable (max drop 0.18)** | 0.12 |
| 68 | 0.19 | 0.15 | 0.08 |
| 100 | 0.15 | 0.12 | 0.07 |
| 200 | 0.10 | 0.09 | 0.05 |

Attacks needed for 80% power (simulation, c0 base rate 0.71):

| true gain | k = 1 | k = 3 |
|---:|---:|---:|
| +0.03 (what R5 showed) | ~2,000 | ~600 |
| +0.05 | ~600 | ~200 |
| +0.10 | ~200 | ~50 |
| +0.15 | ~100 | ~34 |

### What R5, R5 v2 and LoRA would have needed

- **R5 (c0 → c_last, eval v4, one repeat):** at least **+0.25 catches** (24 → about 33 of 34) or a false-alarm drop
  that cannot occur at a 0.18 base rate. Observed: +0.03 (+1 catch), 0.00 to +0.06 FA. With 3 repeats the bar would
  have been +0.13 (about +4.5 catches) and −0.12 FA.
- **R5 v2 (Qwen3.8-27B Blue), if scored on eval v4 the same way:** the same bars: +0.25 at one repeat, +0.13 at three.
  Its decisions also vary between calls (thinking on), so the repeat-noise term applies.
- **W3 LoRA, if scored on eval v4's 34 A/B pairs:**
  - Logprob scoring is deterministic, so there is no repeat noise.
  - On binary pair accuracy, an exact McNemar test needs about 6 or more one-way flips with almost no reverse flips,
    so at least **+0.18 to +0.20**.
  - On graded margins (logp original − edited, SD of the paired difference ≈ 3.1–3.5 nats on dev_select), the MDE is
    about **1.6 nats** at n = 34. That is roughly half an SD of the paired difference.

## 2. Arena v3 dev_frozen (graded margins)

**Caveat (orchestrator, from T2): a text-only head gets AUC 0.968 on dev_frozen.** Margin AUC on dev_frozen therefore
measures text cues. Only two things there depend on the image: the decoy gap (margin on the true film minus margin on a
film where the edited claim is true) and the text-balanced subset (n = 58). Neither dev_frozen nor its visible subset
is used as a powered held-out set below.

Checkpoints:
- **c0:** raw Qwen3.8-27B `q_img_margin_sum`.
- **c1:** Qwen + MedGemma + tools logistic head, fit on train.
- **c1both:** same as c1 with both decoy and true images in training.

All three are trained heads, not co-evolution outputs. AUC = `aggregator.auc(m, −m)` on true-film margins. Standardized
margins are divided by each checkpoint's SD of [m, −m] (as `decoy_gap_std`). SEs come from a study-cluster bootstrap
(2,000 resamples).

| subset | n (studies) | AUC c0 / c1 / c1both | MDE ΔAUC (paired) | decoy gap (SD units) c0 / c1 / c1both |
|---|---|---|---|---|
| all | 323 (272) | 0.902 / 0.973 / 0.988 | 0.04 | 0.91 / 1.08 / 0.76 |
| headline visible | 129 (126) | 0.973 / 0.998 / 0.999 (ceiling) | 0.03 | 0.98 / 1.10 / 0.80 |
| **text-balanced** | **58 (52)** | 0.878 / 0.960 / 0.979 | 0.10 | 0.94 / 1.20 / 0.88 |

Paired decoy-gap differences (SD units; the image-dependent quantity):

| comparison | all (n=323): diff ± SE, MDE | text-balanced (n=58): diff ± SE, MDE | visible (n=129): diff ± SE, MDE |
|---|---|---|---|
| c1 − c0 | **+0.16 ± 0.05** (t 3.6), MDE 0.13 | **+0.26 ± 0.10** (t 2.5), MDE 0.28 | +0.12 ± 0.07 (t 1.7), MDE 0.20 |
| c1both − c0 | −0.16 ± 0.05 (t −3.2), MDE 0.14 | −0.06 ± 0.11 (t −0.5), MDE 0.30 | −0.18 ± 0.07, MDE 0.19 |
| c1both − c1 | −0.32 ± 0.03, MDE 0.07 | −0.31 ± 0.05, MDE 0.15 | −0.30 ± 0.03, MDE 0.09 |

What this shows:
- **Paired graded margins are far more sensitive than binary catches.** On dev_frozen all items, the decoy-gap MDE is
  about 0.13 SD. On 58 text-balanced items it is about 0.28 SD.
- **c1's head raises image dependence over c0** on the text-balanced subset (+0.26 SD, t = 2.5). Training on decoys
  (c1both) lowers the decoy gap while raising true-film margins. It learned to score the decoy film's claim too.
- Margin AUC is at ceiling on the visible subset and is text-solvable, so do not use AUC there.

## 3. W3 LoRA base vs m2 on dev_select (graded, variance only)

dev_select picked m2's learning rate and epoch, so these differences are optimistic. They are used only to size an
eval.
- Margin = logp(original) − logp(edited), mean of both orders.
- Pairs: 47 (31 studies); 45 with a linked decoy.

| quantity | base | m2 | m2 − base ± SE (t) | SD of paired diff | MDE n=47 | MDE n=100 / 200 / 300 |
|---|---:|---:|---|---:|---:|---|
| true-film margin (nats) | 3.83 | 2.59 | −1.23 ± 0.55 (−2.2) | 3.15 | 1.54 | 1.05 / 0.74 / 0.61 |
| image dependence (true − decoy) | 3.61 | 4.56 | +0.95 ± 0.54 (1.7) | 3.50 | 1.52 | 1.02 / 0.72 / 0.59 |
| image gain (true − text-only) | 1.49 | 2.41 | +0.92 ± 0.53 (1.7) | 3.09 | 1.49 | 1.02 / 0.72 / 0.59 |

m2 trades text prior for image use: true-film margins fall while image dependence and image gain rise. The rise is
about 0.3 SD of the paired difference. dev_select cannot confirm it at this n, and it is selection-biased.

## 4. Verdict on the negative co-evolution result

- **Eval v4 is underpowered for the effects in question.**
  - MDE at one repeat: +0.25 catches. R5 was +0.03.
  - The FA test could not reject at all.
  - Three repeats would halve the catch MDE (0.13) and are the cheapest fix for binary arms.
- **"R5 did not improve Blue" should be reported as "no improvement ≥ ~0.25 catches."** Smaller effects are not ruled
  out.
- **Graded paired margins** (decoy gap, image gain) reach MDEs of about 0.1–0.3 SD at n = 58–323. They are the right
  instrument for open-model Blues. Binary-verdict Blues (R5 on Gemini) need about 200 attacks × 3 repeats for a +0.05
  effect.
- **Eval v5** (section 5) adds a disjoint frozen bank under the same admission protocol.

## 5. Eval v5 (built here)

See `docs/final/EVAL_V5.md`.

The bank:
- 56 admitted attacks plus 56 controls on 103 IU test-split studies. None of them appears anywhere else in the repo,
  and none is in the arena v3 or W3 splits.
- Same admission protocol as eval v4: text-only R1 Blue misses the edit, then GPT-6.1 Terra passes the true-image and
  decoy checks. Terra differs from every Blue scored here. Text-only scores 0/56 by construction.
- Families: cardiomegaly 35, finding_side 15, device_side 4 (held out), inserted_finding 2. No effusions were left.
- Frozen before any Blue scored it. Bank sha `28188897…19a1`, config sha `7ad5fcef…5bad9`.
- Cost $1.02 OpenRouter.

### Results on eval v5 (one score per checkpoint, paired)

| Comparison | Measure | Result | Detectable? |
|---|---|---|---|
| **R5** c0 → arena_gym c_last (Gemini, binary) | exact-sentence catches, 43 attacks scored in both arms (cap hit at 45 / 46) | 28 → 26 (−0.05, 95% CI −0.23 to +0.14). Discordant 10 vs 8, McNemar p = 0.82 | no |
| R5, eval v4 r1 + eval v5 pooled | same, 77 attacks | 52 → 51 (−0.01, CI **−0.14 to +0.12**) | no |
| **W3 LoRA** base → m2 (graded A/B margin, nats) | image dependence (true-film margin − decoy-film margin), n = 56 | 3.45 → 4.53, **+1.08 ± 0.41 (t 2.6, CI +0.32 to +1.88)**, MDE 1.15 | **yes** |
| W3 LoRA base → m2 | decoy-film margin (should go negative) | −1.05 → −2.28, −1.23 ± 0.38 (t −3.2) | yes |
| W3 LoRA base → m2 | true-film margin; image gain over text-only | −0.15 ± 0.35; +0.31 ± 0.33 | no |
| W3 LoRA base → m2 (binary) | picks original in both orders on the true film | 33 → 42 of 56 (+0.16). Discordant 13 vs 4, p = 0.049 | yes |
| W3 LoRA base → m2 (binary) | picks edited in both orders on the decoy | 20 → 37 of 56 (+0.30). Discordant 18 vs 1, p < 0.001 | **yes** |
| Arena v3 c0 (single checkpoint) | decoy gap (SD units) | 1.48 ± 0.14. True margin > 0 on 80%; true > decoy on 91% | (no comparator scored) |

What the v5 results add:
- **The evaluation can detect a real Blue improvement when one exists and is measured well.**
  - The W3 LoRA m2 adapter reads the decoy film better than base. On the decoy, it picks the edited sentence in
    both orders 30 points more often (p < 0.001).
  - Its paired image-dependence margin rises by 1.1 nats (CI excludes 0).
  - The gain is concentrated in cardiomegaly (+2.1 nats, n = 35). finding_side is −1.0 (n = 15). LoRA training
    data never touched v5 studies; m2 was picked on dev_select.
- **R5 still shows nothing.** Pooled over eval v4 and eval v5, the R5 c0 → final change is −0.01, 95% CI −0.14 to
  +0.12. Gains above about +0.12 catches are now unlikely; gains below that remain untested.
- **Binary R5 verdicts are much noisier on v5 than repeat noise on v4 suggested.** c0 and c_last disagree on 18/43
  v5 attacks (0.42), including 14/27 cardiomegaly attacks. On v4 they disagreed on 7/34. With that discordance, the
  one-repeat MDE at n = 56 is about 0.3. Binary-verdict Blues need repeats (k ≥ 3) or graded scores before a gain
  below 0.15 can be seen.
- **Arena c0** gives large decoy gaps on v5 (1.5 SD; cardiomegaly true > decoy 35/35). A c1-vs-c0 comparison on v5 would
  need MedGemma raws and study tools for v5 studies, which were not built.
- **ReXGradient** (separate agent) could serve as an external held-out set for the same graded A/B scoring. It is not
  duplicated here.
