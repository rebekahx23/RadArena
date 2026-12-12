# Sentence scan: does the A/B skill transfer to finding the edited sentence in an open report? (no training)

Date: December 6, 2026 (15:15–17:45 PT). Run folder and commands: `runs/sentence-scan-2026-12-06/MANIFEST.md`.
Numbers: `reports/sentence_scan.json` (= `runs/sentence-scan-2026-12-06/summary.json`; full table `analysis.json`).
STATUS: complete. Base and W3 m2 on dev, eval v4 and eval v5, with the decoy-film control. The laterality adapters (arms a and b, `reports/lora_laterality.md`) were added later, on eval v4 and eval v5 only, with the dev-selected m2 variant held fixed. Figure: `paper/figs/fig_sentence_scan.{pdf,png}`.

## Answer

- **The image-attributable score asked for does not transfer.** Scoring each sentence by log P(s | true image) −
  log P(s | gray image) and flagging the lowest finds the edited sentence **at or below chance** for base and W3 m2
  (eval v4 top-1 7/34 base, 9/34 m2; random ranking 0.34). Report-level AUC is about 0.5.
- **A rule-based contrastive score works much better, and W3 m2 helps.** Scoring each sentence against an automatic
  negation / left↔right flip (log P(s | image) − log P(flip | image), the variant chosen on dev) flags the edited
  sentence first in **27/34 eval v4 reports with m2 (0.79, CI 0.65–0.91) vs 16/34 base** (McNemar 12 vs 1,
  p = 0.003), and 40/56 vs 33/56 on eval v5 (p = 0.12). Report-level AUC (attack vs control minimum score)
  0.72 (0.59–0.83) on eval v4 and 0.75 (0.66–0.84) on eval v5 with m2; base 0.49 and 0.64.
- **Much of that is a text prior, not the image.** The same contrast computed on gray images (no image content)
  already flags 20/34 (eval v4) and 39–40/56 (eval v5) for both models: procedurally edited sentences are ones the
  language model finds less likely than their negation. The image adds to the m2 score (eval v4 top-1 +7, CI of Δ
  0.03–0.38, McNemar p = 0.065; AUC +0.20, CI 0.08–0.32; eval v5 top-1 +1, AUC +0.11, CI 0.04–0.18) but not to the
  base score (eval v4 −4, eval v5 −7).
- **Decoy-film control (same attack reports, scored on the bank decoy whose finding matches the edit).** An
  image-grounded scanner should stop flagging the edited sentence there. m2 contrastive: 27/34 on true films vs 16/34
  on decoys (eval v4; McNemar 12 vs 1, p = 0.003; Δ CI 0.15–0.50); eval v5 40/56 vs 34/56 (p = 0.26). Base: 16 vs 15
  and 33 vs 36, so base's hits are entirely text-driven. So about a third of m2's eval v4 catches depend on the film,
  and the rest are text prior.
- Reference only (different model, generative, sees whole report): open-ended Qwen3.8-27B holistic catches 20/34 on
  eval v4 with 5/34 control flags (`runs/per-sentence-2026-12-06`).

## Setup

- **Reports.** Findings + Impression sentences as stored in the banks (`candidate`). Fragments with fewer than two
  words ("1.") are kept but never ranked.
  - dev = the 200 W3 dev_report studies (never trained on): 118 attack reports, built by re-applying every W3
    dev_report A/B edit to the full report (side swaps, cardiomegaly add/remove, inserted effusion/consolidation,
    device side, effusion size); 80 controls = the same studies' unedited reports.
  - eval v4: 34 attacks + 34 controls; eval v5: 56 + 56. Scored once, after every setting was fixed on dev.
- **Model and prompt.** Qwen3-VL-8B-Instruct (base) and W3 m2 adapter. W3 system prompt; user turn = frontal +
  lateral (W3 resized budget, 1,408 visual tokens) + "Write one sentence of the radiology report (Findings or
  Impression) for these images."; the sentence body is the assistant turn. Sentences are scored independently.
  KV-cached prefix, checked against full passes (max |Δ| 0.42 nats over 18 sentences).
- **Scores** (lower = more suspicious):
  - IA_sum / IA_mean: lp_true − lp_blank, summed or per token (gray images of the same size).
  - contrastive: rules generate a left↔right flip and/or one negation (normal↔abnormal, "no X"↔"there is X",
    "is present"↔"is absent", heart size normal↔enlarged, ...). Score = min over variants of
    lp(s) − lp(variant), either on the true image only (CON0) or minus the same on gray images (CON).
    Sentences with no variant score 0.
  - references: lp_true per token alone (T_mean); the contrast on gray images only (CONB, text prior).
- **Selection (dev only, rule fixed before results).** Per model, best dev top-1 within {IA_sum, IA_mean} and within
  the four contrastive variants. Selected: base IA_mean, CON0_sum; m2 IA_sum, CON0_sum.
- **Metrics.** top-1 = the lowest-scoring sentence is an edited one; top-2; random-ranking expectation; report-level
  AUC = P(attack report's minimum < control report's minimum). Bootstrap over reports (2,000; attacks and controls
  resampled separately); exact McNemar for paired top-1.

## Results (selected variants; full table incl. all variants in `analysis.json`)

| set | model | method | top-1 | top-2 | random top-1 / top-2 | report AUC |
|---|---|---|---|---|---|---|
| dev (118 / 80) | base | IA_mean | 27 (0.23) | 0.39 | 0.24 / 0.44 | 0.57 (0.48–0.64) |
| | base | CON0_sum | 57 (0.48) | 0.70 | | 0.61 (0.53–0.69) |
| | m2 | IA_sum | 24 (0.20) | 0.36 | | 0.52 (0.43–0.60) |
| | m2 | CON0_sum | 80 (0.68) | 0.84 | | 0.75 (0.68–0.81) |
| eval v4 (34 / 34) | base | IA_mean | 7 (0.21; 0.09–0.35) | 0.50 | 0.34 / 0.58 | 0.48 (0.34–0.61) |
| | base | CON0_sum | 16 (0.47; 0.32–0.65) | 0.71 | | 0.49 (0.35–0.63) |
| | m2 | IA_sum | 9 (0.26; 0.12–0.41) | 0.53 | | 0.58 (0.44–0.71) |
| | m2 | **CON0_sum** | **27 (0.79; 0.65–0.91)** | 0.88 | | **0.72 (0.59–0.83)** |
| eval v5 (56 / 56) | base | IA_mean | 10 (0.18; 0.09–0.29) | 0.45 | 0.36 / 0.63 | 0.54 (0.44–0.65) |
| | base | CON0_sum | 33 (0.59; 0.46–0.71) | 0.86 | | 0.64 (0.54–0.74) |
| | m2 | IA_sum | 24 (0.43; 0.30–0.57) | 0.61 | | 0.52 (0.41–0.62) |
| | m2 | **CON0_sum** | **40 (0.71; 0.59–0.84)** | 0.88 | | **0.75 (0.66–0.84)** |

Text-prior reference (contrast on gray images, CONB_sum): eval v4 top-1 20/34 (base and m2), AUC 0.44 / 0.52;
eval v5 40/56 base, 39/56 m2, AUC 0.59 / 0.65. Random choice among sentences that have a rule variant: 0.39 (v4),
0.38 (v5).

Paired tests:
- m2 − base, contrastive: eval v4 top-1 +0.32 (CI 0.15–0.47), McNemar 12 vs 1, p = 0.003; AUC +0.23 (0.10–0.36).
  Eval v5 top-1 +0.13 (0.00–0.25), p = 0.12; AUC +0.11 (0.02–0.20).
- m2 − base, image-attributable: eval v4 +0.06 (−0.15–0.26), p = 0.77; eval v5 +0.25 (0.09–0.41), p = 0.007, but m2's
  24/56 is still near the 0.36 random rate and AUC is unchanged (−0.03).
- contrastive − text-only contrast, m2: eval v4 top-1 9 vs 2 discordant (p = 0.065), AUC +0.20 (0.08–0.32); eval v5
  5 vs 4 (p = 1.0), AUC +0.11 (0.04–0.18). Base: no image gain (v4 3 vs 7, v5 6 vs 13).

Per family, m2 contrastive top-1: eval v4 cardiomegaly 13/15, effusion side 4/5, device side 4/5, finding side 3/5,
inserted 3/4; eval v5 cardiomegaly 26/35, finding side 10/15, device side 2/4, inserted 2/2. Image-attributable m2:
cardiomegaly 5/15 (v4) and 16/35 (v5), side families 2/15 (v4).

Decoy-film control (top-1 on true films vs on the matching decoy; paired McNemar):

| set | model | method | true | decoy | p |
|---|---|---|---|---|---|
| eval v4 | base | CON0_sum | 16/34 | 15/34 | 1.0 |
| | m2 | CON0_sum | 27/34 | 16/34 | 0.003 |
| | m2 | IA_sum | 9/34 | 7/34 | 0.73 |
| eval v5 | base | CON0_sum | 33/56 | 36/56 | 0.38 |
| | m2 | CON0_sum | 40/56 | 34/56 | 0.26 |
| | m2 | IA_sum | 24/56 | 7/56 | 0.0005 |

The m2 image-attributable score does respond to the film on eval v5 (24 → 7), but 24/56 on the true film is still
only at the random rate (0.36). The film moves the score without making the edited sentence the lowest.

## Verdict

**Does the A/B skill transfer to open-ended detection? Partly, and only through a contrastive readout.** The plain
image-attributable sentence score does not transfer (chance-level top-1, AUC about 0.5, for base and m2). Asking the
A/B question implicitly, by comparing each sentence with an automatic negation or side flip, gives m2 27/34 top-1 on
eval v4 and AUC 0.72–0.75. About 11 of those 27 catches are image-grounded (lost on the decoy film); the rest come from
a text prior that also works on gray images. W3 training is what makes the image part appear: base shows no
image-grounded catches. This is a lower-cost detector than the open-ended Qwen3.8-27B holistic read (20/34 catches, 5/34
control flags), but the two are not directly comparable, and the scan depends on the edit being one the rules can negate.

## Caveats

- The contrast rules are crude, and the edited sentences in these banks are exactly the kind the rules cover (side
  words, heart size, presence). Sentences without a variant score 0, so the method cannot flag them.
- The text prior is large: an edited sentence is often textually odd. Treat contrastive top-1 as an upper bound on
  image-grounded detection; the image-attributable part is the gap to the gray-image contrast.
- One prompt, sentences scored out of context; no decoding or rationale.
- The holistic Qwen3.8-27B number is a different, larger generative model, not a paired comparison.
- The laterality adapters were scanned on eval sets only, with m2's dev-selected variants held fixed (see the addendum).
- Selection on dev picked CON0 (no blank correction). The blank-corrected CON variants score similarly on eval (m2:
  24–26/34, 42–43/56, AUC 0.73–0.75) and are listed in the json.

## Addendum: laterality adapters (arms a and b), eval v4 / v5 only

Added at the user's request with a separate $1 cap; this run cost $0.43. There was no dev scan for these adapters, so
nothing was re-selected: they use the variants selected on dev for W3 m2 (CON0_sum, IA_sum). Same controls as above:
the contrast on gray films (CONB_sum) and the decoy films.

| set | model | contrastive top-1 (CI) | gray-film contrast | decoy-film contrast | report AUC (CI) | IA_sum top-1 |
|---|---|---|---|---|---|---|
| eval v4 (34) | base | 16 (0.32–0.65) | 20 | 15 | 0.49 (0.35–0.63) | 8 |
| | W3 m2 | **27** (0.65–0.91) | 20 | 16 | 0.72 (0.59–0.83) | 9 |
| | arm a | 26 (0.62–0.91) | 16 | 17 | 0.69 (0.57–0.80) | 13 |
| | arm b | 23 (0.53–0.82) | 20 | 15 | **0.77** (0.65–0.87) | 8 |
| eval v5 (56) | base | 33 (0.46–0.71) | 40 | 36 | 0.64 (0.54–0.74) | 11 |
| | W3 m2 | 40 (0.59–0.84) | 39 | 34 | 0.75 (0.66–0.84) | 24 |
| | arm a | 38 (0.55–0.80) | 39 | 34 | 0.71 (0.62–0.81) | 18 |
| | arm b | 40 (0.59–0.84) | 38 | 38 | 0.72 (0.63–0.82) | 18 |

- **Neither laterality arm beats m2 at finding the edited sentence.** Top-1 against m2: arm a −1 on eval v4 (McNemar
  3 vs 2, p = 1.0) and −2 on eval v5 (p = 0.69); arm b −4 on eval v4 (5 vs 1, p = 0.22) and 0 on eval v5. Arm b's
  eval v4 AUC is +0.05 over m2 (CI −0.04 to 0.13).
- **The film still accounts for part of the catches.** On eval v4, true vs decoy films: arm a 26 vs 17 (11 vs 2,
  p = 0.023), arm b 23 vs 15 (p = 0.039); m2 27 vs 16. On eval v5 none of the three differs reliably (38 vs 34, 40 vs 38).
- **Side-family top-1 on eval v4** (5 pairs each): finding side m2 3 → arm a 4 / arm b 2; effusion side 4 → 2 / 1;
  device side 4 → 3 / 3. Better laterality in the A/B readout (mirror test) did not carry over to finding side edits in
  the open report.
- Figure: `paper/figs/fig_sentence_scan.{pdf,png}`, eval v4 top-1 for the four models under true / gray / decoy films,
  Wilson 95% CIs (`scripts/fig_sentence_scan.py`).
