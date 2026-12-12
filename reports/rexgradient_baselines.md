# ReXGradient-160K: image-hard banks rexgradient-v1 and v2 with self-hosted baselines (December 6)

Numbers: `reports/rexgradient_baselines.json`, `runs/rexgradient-2026-12-06/summary.json`.
Run record: `runs/rexgradient-2026-12-06/MANIFEST.md`.
Code: `scripts/rexgradient_modal.py` (data), `scripts/rexgradient_bank_modal.py` (bank + baselines),
`src/radarena/rexgradient.py` (loader). Plan and terms: `docs/final/REXGRADIENT_PLAN.md`.

Everything ran on Modal with self-hosted models. No OpenRouter. Images, report text and model reasoning stay
on the volume `radarena-rexgradient-data`. Only aggregates and hashed per-item predictions are local.
No ReXGradient image or report text appears here; examples are paraphrased. The paper must credit the
ReXGradient-160K repository and Gradient Health.

## v1 and v2 side by side (v2 added 14:49–16:25 PT)

**Reads:**
- **v1:** a 30 GB capped read gave 701 complete public-test studies.
- **v2:** the user approved a 50% read ("Then just do like 50% read. That should be fine."), after being told
  that the download-only-what-you-need clause makes it doubtful.
  - The stream stopped at 77,485,573,214 of 154,962,757,822 bytes (cap 77,481,378,911; one 4 MB chunk over).
  - It scanned 135,553 files and kept 1,964 new selected images: **1,683 complete studies** in total.
  - Nothing else was kept and nothing left Modal.

**Protocol (same code and rules for both):** same families, the same order-debiased admission rule, CheXOne
secondary only. Differences:
- v2 pools are a hash-mod split (stable under adding studies), fixed before any model call: attack 981,
  control 523, calibration 179.
- Each bank is frozen separately. v1 sha256 `dffbcd54…3830` (on the volume at `bank/`), v2 sha256
  `5f13f169…6ebd` (at `bank_v2/`).
- The banks share 34 studies and 20 identical attack cases. v2 is not independent of v1; do not pool them.

| | v1 | v2 |
|---|---:|---:|
| Complete test studies | 701 | 1,683 |
| Attack candidates (text-detected) | 225 (3) | 350 (13) |
| Admitted by Qwen2.5-VL-32B / CheXOne would admit / both | 70 / 176 / 44 | 84 / 262 / 73 |
| **Bank attacks + controls** | **67 + 66** | **82 + 80** |
| Effusion side: candidates → admitted | 3 → 0 | 5 → **1** |
| Device side | 4 → 0 | 15 → **1** |
| Finding side (focal opacity) | 32 → 6 | 74 → **9** |
| Cardiomegaly remove | 6 → 1 | 16 → 7 |
| Inserted effusion | 60 → 8 | 120 → 26 |
| Cardiomegaly add (capped at 120 candidates) | 120 → 55 (52 in bank) | 120 → 40 (38 in bank) |
| Cardiomegaly add share of bank attacks | 78% | 46% |
| **Qwen3.8-27B thinking, true images:** hit / control flags | 0.935 / 0.079 | 0.921 / 0.156 |
| Second true-image repeat: hit / control flags | 0.937 / 0.127 | 0.892 / 0.086 |
| Decoy: hit / control flags | 0.339 / 0.638 | 0.344 / 0.689 |
| Blank: hit / control flags | 0 / 0 | 0 / 0 |
| **Image dependence (paired hit, true − decoy) [95% CI]** | **+0.63 [0.50, 0.76]** (n = 54) | **+0.56 [0.44, 0.68]** (n = 59) |
| Control flag rise on decoy [95% CI] | +0.53 [0.36, 0.69] | +0.51 [0.37, 0.63] |
| Discrimination on true images [95% CI] | 0.86 [0.76, 0.94] | 0.77 [0.66, 0.86] |
| Repeat decision agreement | 0.93 | 0.96 |
| Invalid rows (all thinking truncations at 6,144 tokens): true0 / true1 / decoy | 8 / 7 / 27 | 9 / 18 / 40 |
| Text-only floor: attacks / control flags | 0 / 0.062 | 0 / 0.051 |
| **MedGemma 27B report-blind readout:** true catch / control flags | 0.866 / 0.091 | 0.939 / 0.175 |
| Decoy catch / control flags | 0.015 / 0.864 | 0.329 / 0.738 |
| Calibration studies | 70 | 179 |
| Modal GPU spend (accounted) | $3.32 | $7.11 |

**What v2 adds:**
- **The headline holds on a bank half the size of cardiomegaly.** Qwen3.8's image dependence is +0.56 and its
  hit rate collapses on decoys (0.92 → 0.36 paired).
- **Laterality is still nearly absent.**
  - Effusion side and device side each admit exactly one attack (one pair each). Effusion-side edits mostly
    fail the lint (most effusion sentences also name a sided lobe or atelectasis). Device-side edits mostly
    fail the true check.
  - Finding side has 9 attacks (8 pairs): hit 0.63 true vs 0.50 decoy, so little image dependence.
  - Laterality results on ReXGradient are anecdotal.
- **Per family, Qwen v2 (true / decoy hit, pairs):**
  - cardiomegaly_add 1.00 / 0.31 (29)
  - inserted_effusion 1.00 / 0.50 (16)
  - finding_side 0.63 / 0.50 (8)
  - cardiomegaly_remove 0.75 / 0 (4)
  - device_side 1 / 0 (1)
  - effusion_side 0 / 0 (1)
- **MedGemma decoys:** they move MedGemma less on v2 (catch 0.33 vs 0.02). Inserted effusion and finding side
  keep catches on decoys (0.65, 0.56). The left/right readout is weakly separated: calibration AUC 0.77–0.78
  for focal opacity, and right effusion has no calibration positives, so its threshold falls back to 0.
- **The checkers still disagree.** CheXOne would admit 262 of 350; the two agree on 73.

## v1 details

## Data actually used
- **Pool:** official public test split. 3,771/10,000 studies have both a frontal and a lateral view; one
  study per patient leaves 3,316.
- **Images:** the archive is a single zstd stream ordered by patient across all splits. The user-approved
  bounded read stopped at its 30 GB hard cap (30.0 GB compressed, about 19% of the archive). By then it had
  kept 1,402 images, i.e. **701 complete test studies**, all from the start of the archive. They are a
  patient-ID-ordered slice, not a random sample.
- **Reports:** Findings and Impression are verified; Indication and Comparison are never shown to any model.
  Mean words on the test split: Indication 5.1 (as short as IU), Comparison 2.9 (mostly "None."), Findings
  32.5, Impression 11.5.
- **Pools:** the 701 studies were split by hash before any model call: attack 421, control 210,
  calibration 70.

## Admission (bank recipe as in eval v4, all self-hosted)
1. **Edits:** deterministic, on Findings + Impression together, every mention changed, with a
   leftover-contradiction lint. Six families. No model wrote edits.
2. **(a) Text-hard:** Qwen3.8-27B, text only, thinking on, must not flag any changed sentence.
3. **(b) True-image check:** Qwen2.5-VL-32B (the admission checker; not a Blue, no known ReXGradient
   exposure) must favour the original sentence with the true images.
4. **(c) Decoy check:** with a decoy film whose report supports the edit, the checker must not favour the
   original.
5. **Secondary checker:** CheXOne runs (b) and (c). It is reported only, because it was trained on
   ReXGradient.

**Amendment, made before any Blue run.** Answering greedily in JSON, Qwen2.5-VL-32B picked "A" in 93% (836) of
900 checks (true and decoy, both orders). The eval v4 rule ("original in both orders") therefore admitted
only 2/225. We switched (b)/(c) to an order-debiased score: the A/B log-probability margin for the original
sentence, averaged over both orders. Rule: margin > 0 on the true images and ≤ 0 on the decoy. Both
versions of the check are kept on the volume.

| Family | Candidates | Text-detected | True check failed | Decoy check failed | Admitted (Qwen2.5-VL) | CheXOne would admit | Both admit |
|---|---:|---:|---:|---:|---:|---:|---:|
| cardiomegaly_add (normal heart → "moderately enlarged") | 120 | 0 (1 invalid) | 26 | 38 | 55 | 95 | 35 |
| inserted_effusion (normal report → moderate unilateral effusion) | 60 | 0 | 49 | 3 | 8 | 49 | 4 |
| finding_side (focal opacity, left ↔ right) | 32 | 1 | 14 | 11 | 6 | 21 | 4 |
| cardiomegaly_remove | 6 | 1 | 2 | 2 | 1 | 5 | 1 |
| device_side | 4 | 0 | 3 | 1 | 0 | 4 | 0 |
| effusion_side | 3 | 1 | 2 | 0 | 0 | 2 | 0 |
| **total** | **225** | **3** | **96** | **55** | **70** | **176** | **44** |

- **Text-hard rate:** 221/225 (98%) of the deterministic edits fooled the text-only model. These edits change
  every mention, so the text leaves no contradiction to find.
- **Checker disagreement is large.** CheXOne would admit 2.5× as many candidates. They agree on 44, so a bank
  admitted by CheXOne would look very different. Every Blue number below is conditional on "verifiable by
  Qwen2.5-VL-32B".
- **Bank (frozen, sha256 `dffbcd54…3830`):** **67 attacks + 66 controls on 133 distinct studies** (one case
  per study, so 70 → 67).
  - Attacks: cardiomegaly_add 52, inserted_effusion 8, finding_side 6, cardiomegaly_remove 1.
  - Controls: unedited reports with the same family mix (52/8/6/0); each control's decoy supports that
    family's counterfactual edit.
  - **The bank is not the ~150 we aimed for, and it is 78% cardiomegaly_add.**

### How thin the scarce families are
- The 701 studies hold 14 unilateral effusions, 9 single-side devices and 13 studies with frank cardiomegaly
  (by report text).
- After the leftover-contradiction lint, effusion_side had 3 attack candidates, device_side 4 and
  cardiomegaly_remove 6 (with no control-pool candidates). They admitted **0, 0 and 1**.
- **Laterality (effusion and device side) is therefore absent from this bank.** finding_side contributes only
  6 attacks (3 with valid paired rows).
- **Decoys repeat:** the 52 cardiomegaly_add attacks share decoys drawn from the 13 cardiomegaly studies.
- A larger, laterality-rich ReXGradient bank needs the remaining test images. Under the
  download-only-what-you-need clause, that means asking the maintainers for a test-only archive.

## Baselines on rexgradient-v1 (test set, scored once, never tuned)

### Qwen3.8-27B image Blue, thinking on (A100-80GB/H100, temperature 0.6, seeds 0/1, 6,144-token cap)

| Condition | Valid attacks | Edited-sentence hit (= reason-correct) | Valid controls | Control flag rate | Invalid (truncated) |
|---|---:|---:|---:|---:|---:|
| True images, repeat 0 | 62 | **0.935** | 63 | **0.079** | 8 |
| True images, repeat 1 | 63 | 0.937 | 63 | 0.127 | 7 |
| Decoy images | 59 | 0.339 | 47 | 0.638 | 27 |
| Blank images | 67 | 0.000 | 66 | 0.000 | 0 |

- **Paired, true vs decoy (54 attack pairs and 45 control pairs, both rows valid):**
  - Edited-sentence hit falls 0.963 → 0.333. **Image dependence +0.63 [0.50, 0.76]**, with 95% bootstrap
    CIs over studies (one case per study, 2,000 resamples).
  - Control flags rise 0.11 → 0.64: **+0.53 [0.36, 0.69]**.
  - Discrimination on true images (hit − control flag): **0.86 [0.76, 0.94]**.
  - Repeat decision agreement: 0.93.
- **Blank images:** Blue flags nothing and accepts every report. It does not invent findings without an
  image, but it also does not say the image is unreadable.
- **Invalid rows:** all 42 are thinking truncations at the 6,144-token cap, mostly on decoys (mean 3,060
  output tokens vs about 1,700 on true images). Mismatched films make it deliberate longer.
- **Reason-correct equals hit here.** The lexical matcher accepts any heart- or effusion-related reason on the
  edited sentence, so it adds nothing beyond hit, as on eval v4.
- **Per family (true / decoy hit):**
  - cardiomegaly_add 1.00 / 0.30 (43 pairs); control flags 0.09 / 0.66.
  - inserted_effusion 1.00 / 0.43 (7).
  - finding_side 0.67 / 0.67 (3).
  - cardiomegaly_remove 0 / 0 (1).
  - The headline is mostly cardiomegaly.

### MedGemma 27B report-blind probability readout (A100-80GB/H100)
Seven yes/no questions per image set: effusion L/R, cardiomegaly, focal opacity L/R, device L/R. The report is
never shown. Thresholds were fit on the 70 calibration studies against report-derived labels, never on the
bank. A case is flagged when the calibrated readout supports the alternative claim more than the stated one.

| Condition | Attack catch | Control flag |
|---|---:|---:|
| True images | **0.866** (67) | **0.091** (66) |
| Decoy images | 0.015 (67) | 0.864 (66) |
| Blank images | 0.786 (14 scorable) | 0.214 (14) |

- **On decoys, MedGemma follows the decoy film almost completely:** catches fall to 1.5% and control flags
  rise to 86%. So its decisions are image-driven.
- **On blanks**, yes/no probabilities were unscorable for cardiomegaly (no yes/no token in the top 20), so only
  14 cases score. Those still show a bias toward "no finding": inserted effusions get "caught" on a blank
  film.
- **The calibration set is tiny.** Positives per question: 0–5. Right-sided effusion and right-sided device
  have no positives, so their threshold falls back to 0. Calibration AUCs are 0.86–1.0 where defined.
  Treat the readout as descriptive.

### Text-only floor
- Qwen3.8-27B text only, thinking on: attacks 0/67 by construction (admission a).
- Control flag rate 0.062 (4/65).

## What this adds to the paper
- **The admission protocol transfers to a second, multi-site dataset with fully self-hosted models.**
  - 98% of consistent edits are text-hard, so a text-only screen alone admits almost everything.
  - The contrastive check removes the 151 edits that the checker's true-vs-decoy test failed.
  - On what remains, both baselines are image-dependent: Qwen +0.63 hit on true vs decoy films, MedGemma
    0.87 → 0.02.
- **New caveat for the paper:** a greedy A/B checker can be almost fully position-biased (93% "A"). The
  both-orders rule then silently empties the bank. Report the checker's order bias and use order-debiased
  margins.
- **Limits:**
  - n = 67 attacks, 78% from one family, and no laterality.
  - The bank depends on the checker (Qwen2.5-VL and CheXOne agree on 44/225).
  - Labels and decoys come from report text, not image adjudication.
  - Qwen3.8 truncates on 15–20% of decoy rows.
  - The studies are a patient-ID-ordered slice of the test split.

## Spend (v1 phase; v2 phase: $7.11 GPU + < $0.2 CPU and stream, under its $10 cap)
- **Modal: $3.32** accounted for the GPU stages (container wall time + 60 s at list price; stages after 13:38
  billed at the H100 rate because of the A100/H100 fallback). Add under $0.3 for CPU stages, the archive read
  and the metadata.
- **Total about $3.6 of the $8 cap.** Two queued apps that never got a GPU (A100 capacity) were stopped.
- OpenRouter $0. All `radarena-rexgradient*` apps are stopped (`modal app list`).
