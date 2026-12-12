# Does Blue know when it can't see? (abstention and selective prediction)

Date: December 6, 2026, 14:45–15:20 PT. Analysis of existing outputs only: no GPU, no model calls. All stats ran
on one Modal CPU container (app `radarena-abstention`). Numbers: `reports/abstention.json`
(= `runs/abstention-2026-12-06/summary.json`). Definitions were pre-registered in
`runs/abstention-2026-12-06/MANIFEST.md` before anything was computed. Figure: `runs/abstention-2026-12-06/risk_coverage.{png,pdf}`.

## Answer

- **Visibility (reader tags).** Confidence does **not** track reader-rated visibility. On arena v3 dev_frozen, the
  AUC of |image-attributable margin| for visible vs faint items is 0.50 for c0 and 0.53–0.55 for the v3loop refits.
  Every cluster CI includes 0.5. On the text-balanced 58 the AUCs run 0.39–0.60 (18 visible vs 10 faint), so that subset is uninformative.
  Faint items are also caught almost as often as visible ones (c0 0.84 vs 0.90; refits 0.95 vs 0.97). So "faint"
  by the readers does not mean hard for these Blues.
- **Can't see at all (blank, no image, laterality).** Here confidence does respond, and LoRA training sharpens this
  a lot. For the W3 A/B verdict, the AUC of c2 = |lp_original − lp_edited| for true image vs blank image is:
  - base: 0.68 / 0.68 / 0.64 (dev_report / eval v4 / eval v5);
  - LoRA m2: 0.80 / 0.79 / 0.86.

  For the families LoRA can read (cardiomegaly, inserted finding) vs the side families it can't, the AUC is 0.91 /
  0.90 / 0.91 for LoRA and 0.66 / 0.77 / 0.64 for base.
- **Selective accuracy.** LoRA's confidence ranks its errors much better than base's.
  - Eval v5: AURC 0.050 vs 0.209. Accuracy at 70% coverage 0.94 vs 0.75.
  - Eval v4: AURC 0.135 vs 0.288. Accuracy at 70% coverage 0.82 vs 0.61.

  On matching decoys, base's confidence carries no information (AUROC of confidence for correctness 0.49 on dev,
  0.51 on eval v4), which is what a text prior looks like.
- **Blank images.** LoRA is not confidently wrong on blank images. It is unsure and fails to say so.
  - It still says "neither" on only 0.42 / 0.47 / 0.375 of blank rows (base 1.00).
  - When it does pick A or B, its A/B gap is small: median c2 0.375–0.5 on blank vs 1.6–2.4 on true images, and
    median top-option probability about 0.52 vs about 0.85–0.93.
  - 0% of blank rows reach the median confidence of correct true-image rows.
  - Base, by contrast, hides a large A vs B preference on blank images (median c2 2.25) behind its fixed "neither".
- **Abstention score.** Under the pre-registered score, abstaining **does not pay** for any Blue:
  - The dev-selected threshold is 0 for W3 base (forced), W3 LoRA (both policies), arena c0, v3loop-base and c2.
    It is 0.25 nats for W3 base (native), and 0.10–0.15 SD in-sample for c1/c3, which adds +0.01.
  - Letting LoRA say "neither" lowers its score slightly (eval v5 0.598 → 0.554).
  - The reason is the break-even point: abstaining at −0.25 beats answering only when P(correct) < 0.375. These
    Blues are rarely that unsure on images they can see.
  - LoRA beats base by +0.37 [0.09, 0.61] on eval v4 and +0.24 [0.04, 0.46] on eval v5 (forced A/B).
- **Per-sentence Qwen3.8-27B.**
  - It used "cannot_tell" for 3.7% of sentences, and only twice on an edited sentence.
  - No confidence is stored, so repeat agreement serves as the proxy. Turning a one-repeat "contradicted" into
    "cannot tell" cuts true-image control false alarms 9–10 → 4 of 34 and costs 3 catches (25 → 22 of 34).
  - That beats holistic (20 catches / 5 false alarms) on both counts, but the abstention score falls slightly
    (0.34 vs 0.40 / 0.38) because abstaining costs −0.25.

## 1. Confidence vs visibility (arena v3 dev_frozen, reader tags)

Confidence = |true-image margin| in SD units. The head is blank-subtracted, so this is the image-attributable margin.
"Decoy gap" = true − decoy. Strata: visible 129, faint 79, unknown 88, label-noise suspect 27. Text-balanced: 18 / 10 / 27 / 3.
The 95% CIs come from a study-cluster bootstrap.

| Blue | AUC conf, visible > faint (all) [95% CI] | MW p | text-balanced AUC | median conf: visible / faint / unknown | caught: visible / faint / unknown |
|---|---|---|---|---|---|
| c0 | 0.50 [0.43, 0.58] | 0.95 | 0.39 [0.18, 0.62] | 1.19 / 1.01 / 0.72 | 0.90 / 0.84 / 0.67 |
| v3loop-base | 0.55 [0.47, 0.63] | 0.24 | 0.58 | see json | 0.97 / 0.95 / 0.83 |
| v3loop-c1 | 0.53 [0.45, 0.61] | 0.40 | 0.57 | | 0.97 / 0.95 / 0.83 |
| v3loop-c2 | 0.54 [0.45, 0.62] | 0.36 | 0.60 | | 0.97 / 0.95 / 0.83 |
| v3loop-c3 | 0.54 [0.45, 0.61] | 0.38 | 0.60 [0.38, 0.82] | | 0.96 / 0.95 / 0.82 |
| c0-raw (text-inclusive, contrast only) | 0.46 [0.38, 0.55] | 0.38 | 0.51 | | 0.72 / 0.71 / 0.73 |

The decoy gap gives the same picture (AUC 0.50–0.54). The refits barely change confidence relative to c0, so the
v3loop updates did not teach confidence-visibility tracking. The only visible structure is that **unknown** items
(no validated reader, e.g. nodules and size changes) have both lower confidence and lower accuracy.

W3 and per-sentence items have no reader tags (see caveats), so their "cannot see" contrast is the blank / text-only
condition and the laterality families:

| W3 split | AUC c2 true > blank (base → LoRA) | true > text-only | readable families > side families |
|---|---|---|---|
| dev_report (236 true rows) | 0.68 → 0.80 | 0.64 → 0.84 | 0.66 → 0.91 |
| eval v4 (68) | 0.68 → 0.79 | 0.67 → 0.80 | 0.77 → 0.90 |
| eval v5 (112) | 0.64 → 0.86 | 0.69 → 0.84 | 0.64 → 0.91 |

All Mann–Whitney p < 0.02 (most p < 1e-8). LoRA training makes confidence fall where the image gives no usable
signal, both on a blank film and on laterality, which it never learned.

## 2. Risk–coverage

Accuracy of the kept rows at 100 / 90 / 80 / 70% coverage, AURC (lower is better), and AUROC of confidence for
correctness. W3 rows are the 2-way A/B verdict, both orders, with c2 as confidence.

**W3, true image + matching decoy pooled:**

| split | Blue | acc 100 / 90 / 80 / 70 | AURC (oracle) | AUROC conf→correct |
|---|---|---|---|---|
| eval v5 (224) | base | 0.68 / 0.69 / 0.73 / 0.75 | 0.209 (0.059) | 0.67 |
| eval v5 | LoRA | 0.80 / 0.84 / 0.88 / 0.94 | 0.050 (0.022) | 0.87 |
| eval v4 (136) | base | 0.54 / 0.55 / 0.58 / 0.61 | 0.288 (0.126) | 0.68 |
| eval v4 | LoRA | 0.73 / 0.77 / 0.79 / 0.82 | 0.135 (0.042) | 0.73 |
| dev_report (458) | base | 0.61 / 0.62 / 0.63 / 0.66 | 0.288 | 0.61 |
| dev_report | LoRA | 0.77 / 0.79 / 0.84 / 0.88 | 0.074 | 0.82 |

**W3, per condition:**

| split | condition | base: acc 100 / 70, AURC | LoRA: acc 100 / 70, AURC |
|---|---|---|---|
| eval v5 | true image | 0.75 / 0.81, 0.132 | 0.82 / 0.96, 0.033 |
| eval v5 | matching decoy | 0.61 / 0.70, 0.315 | 0.78 / 0.90, 0.065 |
| eval v4 | true image | 0.63 / 0.75, 0.163 | 0.79 / 0.85, 0.104 |
| eval v4 | matching decoy | 0.46 / 0.50, 0.515 (AUROC 0.51) | 0.66 / 0.77, 0.169 |
| eval v5 | true image, readable families (74) | 0.84 / 0.90 | 0.95 / 1.00 (AURC 0.003) |
| eval v5 | true image, side families (38) | 0.58 / 0.63 | 0.58 / 0.70 |

**Arena v3 true-image margin** (dev_frozen visible-only exists; eval v4/v5 have no tags, so all items only):

| set | Blue | acc 100 / 90 / 80 / 70 | AURC |
|---|---|---|---|
| dev_frozen all (323) | c0 | 0.81 / 0.86 / 0.88 / 0.90 | 0.067 |
| dev_frozen visible (129) | c0 | 0.90 / 0.96 / 0.98 / 0.99 | 0.018 |
| dev_frozen text-balanced (58) | c0 | 0.74 / – / 0.83 / 0.88 | 0.078 |
| dev_frozen all | v3loop-c3 | 0.91 / – / 0.97 / 0.98 | 0.016 |
| dev_frozen visible | v3loop-c3 | 0.96 / 1.00 / 1.00 / 1.00 | 0.002 |
| eval v5 attacks (56) | c0 | 0.80 / 0.82 / 0.84 / 0.85 | 0.103 (AUROC 0.71) |
| eval v5, decoy gap | c0 | 0.91 / 0.96 / 0.96 / 0.98 | 0.017 |

The other refits match c3 within 0.01. On dev_frozen the decoy condition is weak for c0: it picks the edited
sentence on the decoy film only 0.59 of the time, AURC 0.31. On eval v5 that figure is 0.84.

## 3. Blank images (W3)

| split | Blue | "neither" on blank | picks original / edited | median c2, blank vs true | median top-option p when answering, blank vs true | confidently wrong* |
|---|---|---|---|---|---|---|
| dev_report | base | 1.00 | 0 / 0 | 2.25 vs 3.25 | – vs 0.95 | 0 |
| dev_report | LoRA | 0.42 | 0.33 / 0.24 | 0.50 vs 1.63 | 0.52 vs 0.87 | 0 |
| eval v4 | base | 1.00 | 0 / 0 | 2.25 vs 3.38 | – vs 0.93 | 0 |
| eval v4 | LoRA | 0.47 | 0.35 / 0.18 | 0.50 vs 1.81 | 0.55 vs 0.85 | 0 |
| eval v5 | base | 1.00 | 0 / 0 | 2.19 vs 2.75 | – vs 0.93 | 0 |
| eval v5 | LoRA | 0.375 | 0.41 / 0.21 | 0.375 vs 2.38 | 0.51 vs 0.93 | 0 |

\* Share of blank rows answered A or B with c2 at least the median c2 of correct true-image rows.

**Text-only (no image):** LoRA almost never says "neither" (0.01 / 0.03 / 0.00; base 0.58 / 0.44 / 0.62), but its
c2 is equally small (median 0.375–0.5). The LoRA learned to drop the "neither" letter, not to become confident without
an image. A confidence floor separates blank from true images far better for LoRA than its own "neither" letter does:
AUROC for blank-row correctness is 0.69–0.83. This is descriptive only. The pre-registered score has no blank term,
so no threshold was fit to it.

## 4. Abstention-aware score (pre-registered; threshold fit on dev only)

Scoring: visible attack catch +1, miss −1, abstain −0.25; faint attack 0; control false flag −1, pass +1,
abstain −0.25. W3 and eval rows have no tags, so every attack counts as visible. W3: attack = true-image A/B row,
control = matching-decoy row. "Native" = the 3-way "neither" counts as an abstention. Values are the mean per scored
row with a study-cluster 95% CI.

| Blue / policy | t (fit on dev_report) | dev | eval v4 | eval v5 |
|---|---|---|---|---|
| W3 base, forced A/B | 0 | 0.218 | 0.088 [−0.07, 0.25] | 0.357 [0.18, 0.51] |
| W3 base, native neither | 0.25 nats | 0.188 | 0.079 [−0.05, 0.23] | 0.252 [0.10, 0.40] |
| W3 LoRA, forced A/B | 0 | 0.542 | 0.456 [0.22, 0.69] | 0.598 [0.42, 0.74] |
| W3 LoRA, native neither | 0 | 0.493 | 0.432 [0.20, 0.66] | 0.554 [0.36, 0.71] |
| LoRA − base, forced | | | +0.37 [0.09, 0.61] | +0.24 [0.04, 0.46] |
| LoRA − base, native | | | +0.35 [0.10, 0.60] | +0.30 [0.10, 0.50] |

| Arena Blue | t on dev_frozen (SD) | dev_frozen score at t (in-sample; primary: unknown/suspect neutral) | unknown as visible |
|---|---|---|---|
| c0 | 0 | 0.358 | 0.362 |
| v3loop-base | 0 | 0.372 | 0.436 |
| v3loop-c1 | 0.15 | 0.352 (t 0: 0.341) | 0.415 |
| v3loop-c2 | 0 | 0.354 | 0.422 |
| v3loop-c3 | 0.10 | 0.353 (t 0: 0.341) | 0.415 |
| **c0 applied to eval v5** (t = 0) | | **0.643 [0.50, 0.79]** (45 catches, 11 misses, 47 passes, 9 false flags) | |

The arena score is dominated by false flags on decoy films (c0 132 of 323), not by misses on visible attacks
(13 of 129). Abstaining near zero margin cannot fix that.

## 5. Per-sentence Qwen3.8-27B on eval v4 (34 attacks + 34 controls, 2 repeats)

**Use of cannot_tell:**
- 69 of 1,856 sentence verdicts (3.7%).
- Rows with any cannot_tell: attack/true 14/68, attack/decoy 20/68, control/true 10/68, control/decoy 14/68.
- By family: controls 29, cardiomegaly attacks 23, finding_side 8, effusion_side 8, inserted 1.
- Only **2** of the 69 fall on the edited sentence. The model says "cannot tell" about other sentences in the report
  (item list in the json), not about the faint edit.

**Confidence:** none stored. Thinking was off and outputs were sampled at T 0.7 with no log-probs. Proxy rule
(fixed a priori): keep "contradicted" only if both repeats say so, otherwise "cannot_tell".

True image:

| rule | catches / 34 | control false alarms / 34 | attack abstain | control abstain | score |
|---|---|---|---|---|---|
| repeat 1 | 25 | 9 | 0 | 4 | 0.40 |
| repeat 2 | 25 | 10 | 1 | 4 | 0.38 |
| union (either repeat) | 28 | 14 | 0 | 4 | 0.34 |
| **consensus (low-confidence → cannot_tell)** | **22** | **4** | 6 | 14 | 0.34 |
| holistic r1 (reference, `reports/per_sentence_verification.md`) | 20 | 5 | – | – | – |

On decoy films, consensus barely changes control flags (27 → 25 of 34). Decoy control flags may be correct there,
since the film belongs to another study.

## Caveats

- **Visibility tags exist only for arena v3 dev_frozen.** None of eval v4, eval v5, the W3 dev_report or the
  per-sentence items have tags. The visibility pipeline deliberately never uploaded eval films
  (`scripts/arena_v3_visibility_modal.py`), and `film_features.jsonl` has 0 eval or dev_report studies, so readers
  could not be refit from stored features for these items. Tagging them would mean new RAD-DINO/XRV feature
  extraction on eval images, which this task did not allow. As a result:
  - all eval attacks are scored as visible;
  - the eval abstention scores are therefore a lower bound on what a visibility-aware score would credit.
- **Sample sizes.**
  - Eval v4: 34 attacks (68 rows per condition, both orders, not independent).
  - Eval v5: 56 attacks.
  - dev_frozen faint: n = 79. The text-balanced subset has 10 faint and 18 visible, so its AUCs are noise.
- **In-sample arena thresholds.** Arena thresholds were fit and scored on dev_frozen, which is in-sample. Only c0 has
  an out-of-sample application (eval v5). The v3loop refits were not scored on v5.
- **Arena margins are blank-subtracted by construction**, so blank behaviour cannot be studied for arena Blues.
- **Scoring choices.** The W3 control is the matching decoy, a text-prior trap, not a clean normal report. The eval v5
  controls (56) were never scored in the A/B format.
- **Score break-even.** The −0.25 abstention cost sets the break-even at P(correct) = 0.375. A higher abstention
  reward, or crediting abstention on blank images, would change the selected thresholds. That is reported as a
  limitation, not tuned.
- **Ties.** Ties in confidence are broken with a fixed-seed random key. W3 log-probs are quantised to 0.125, so there
  are many ties.
