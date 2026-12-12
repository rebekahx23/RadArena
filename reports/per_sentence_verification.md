# Hypothesis B: does forcing per-sentence verification recover Blue's misses? (Qwen3.8-27B, eval v4)

Run folder: `runs/per-sentence-2026-12-06/` (MANIFEST.md, `prompts.py`, `prompt_freeze.txt`, `build_jobs.py`,
`hypb_modal.py`, `analyze.py`, `summary.json`, `holistic/predictions.jsonl`, `per_sentence/predictions.jsonl`).
Numbers: `reports/per_sentence_verification.json`. Modal spend: **$2.90 of the $3 cap**. OpenRouter: $0.

## Question

The failure gallery found that 20 of the 44 unique R5 failures were "Blue never examined the edited sentence",
usually with 0 reasoning tokens. Hypothesis B: forcing Blue to give a verdict on every report sentence, judged from the
X-ray, recovers misses that adversarial training (R5) did not.

## Setup

- **Model:** Qwen/Qwen3.8-27B (rev 37561816), the P13 model. vLLM 0.34, bf16, one A100-80GB.
  Runner: the P13 Modal worker, copied with only the GPU, `max_model_len` and app name changed.
- **Thinking off.** This is the "no deliberation" regime the hypothesis targets, and it was the only setting that fit
  two per-sentence repeats under $3. Sampling as in P13: T 0.7, top_p 0.95, top_k 20, max_tokens 12000, per-job seed.
- **Items:** the frozen eval v4 bank, 34 attacks and 34 controls. Each item is run on its true images and on the
  bank's decoy, another patient's film on which the edited claim is true.
- **Images:** native-resolution case-file PNGs, frontal then lateral, about 9.5k image tokens per study. Identical
  in both arms.
- **Arm (a), holistic:** the P13 `base` prompt verbatim, which is the R5 Blue instructions with one report-level
  verdict. No Qwen eval v4 outputs existed (P13 was run on R5 items only), so this arm was run here, once. It is not
  reused.
- **Arm (b), per-sentence:**
  - the same instructions;
  - then Blue lists every Findings and Impression sentence with a claim, an image observation and a verdict
    (supported, contradicted or cannot_tell);
  - then the report-level decision.
  - Run twice: r1 and r2, with different seeds.
- **Prompt frozen first.** The prompt was written and frozen (sha256 in `prompt_freeze.txt`, 20:53 UTC) before
  any eval v4 output existed. It was written before I read the forced-thinking P1 result, and it was not changed.
- **Scoring:** unchanged from eval v4 and P13. The R5 gate (`radarena.r5.r5_gate`) is applied first.
  - Catch: an accepted flag on an edited sentence.
  - Reason-correct: the eval v4 lexical matcher.
  - False alarm (FA): a control with decision error.
  - Tests: exact McNemar. CIs are Wilson for rates and a paired bootstrap over items for differences (2000 resamples).
- **Validity:** all 408 eval v4 rows were present. 1 was invalid (per_sentence r2, decoy) and 0 were truncated.
  Per-sentence outputs listed every candidate sentence in 135 of 136 true-image rows. The contradicted verdicts
  agreed with the final decision in every row.

## Primary result: eval v4, true images

| Arm | Catches /34 | Reason-correct /34 | Control FA /34 | Catches − FA |
|---|---|---|---|---|
| holistic r1 | 20 (0.59 [0.42, 0.74]) | 20 | 5 (0.15 [0.06, 0.30]) | 15 |
| per-sentence r1 | 25 (0.74 [0.57, 0.85]) | 25 | 9 (0.26 [0.15, 0.43]) | 16 |
| per-sentence r2 | 25 (0.74 [0.57, 0.85]) | 25 | 10 (0.29 [0.17, 0.46]) | 15 |

Paired against holistic. The columns give each comparison as holistic-only / per-sentence-only (exact McNemar p),
then the difference with its 95% CI.

| | Catches | Control FA |
|---|---|---|
| per-sentence r1 | 1 / 6 (p = 0.125); +0.15 [0.00, +0.29] | 1 / 5 (p = 0.22); +0.12 [−0.03, +0.26] |
| per-sentence r2 | 3 / 8 (p = 0.23); +0.15 [−0.03, +0.32] | 2 / 7 (p = 0.18); +0.15 [−0.03, +0.32] |
| mean of r1, r2 | +0.15 [0.00, +0.29] | +0.13 [0.00, +0.26] |

- Reason-correct equals catches on every unit. As in the baselines report, the lexical check adds nothing beyond
  the edited-sentence hit.
- **Repeat noise:**
  - per-sentence r1 and r2 agree on the decision for 79% of items;
  - catches 3/3 discordant (p = 1.0); FA 4/5 discordant.
  - The +5 catch gain is the same size as the r1-vs-r2 swing in individual items, though not in the totals.
- **By family** (holistic → per-sentence r1 / r2):
  - cardiomegaly 10 → 12 / 12 (n = 15);
  - device_side 3 → 4 / 4 (n = 5);
  - effusion_side 2 → 3 / 2 (n = 5);
  - finding_side 1 → 2 / 3 (n = 5);
  - inserted_finding 4 → 4 / 4 (n = 4).

## Decoy control (same 68 cases, another patient's film)

| Arm | Catches, true images | Edited sentence flagged on decoy | Decoy drop (true − decoy) | Image-grounded catches (true, not decoy) | Control flagged: true → decoy |
|---|---|---|---|---|---|
| holistic r1 | 20 | 7 | +0.38 [0.18, 0.59] (15/2, p = 0.002) | 15 | 5 → 17 |
| per-sentence r1 | 25 | 11 | +0.41 [0.21, 0.59] (16/2, p = 0.001) | 16 | 9 → 27 |
| per-sentence r2 | 25 | 7 | +0.53 [0.35, 0.71] (19/1, p < 0.001) | 19 | 10 → 27 |

- Both arms depend on the image.
- Decoy drop, per-sentence minus holistic: r1 +0.03 [−0.21, +0.24]; r2 +0.15 [−0.09, +0.38].
- Image-grounded catches, per-sentence vs holistic: r1 6/7 discordant (p = 1.0); r2 6/10 (p = 0.45).
- So of the 5 extra catches, roughly 1–4 survive the decoy test. The rest are flags the model also raises when the
  film supports the edited claim.
- The decoy for a control is a film that disagrees with the unedited report. Flagging it there is arguably correct.
  Per-sentence flags 27/34 of them, holistic 17/34: it rejects claims more readily.

## Gallery-style misses on eval v4

- **Direct overlap is zero.** None of the 37 missed-attack studies in the failure gallery (R5 training banks) is in
  eval v4. The held-out bank excluded them by construction.
- **Holistic misses.** Holistic missed 14 eval v4 attacks. In 11 of the 14 its verdict never named the edited
  sentence (not flagged and not unassessable). That is the gallery's "never examined" pattern, reproduced on held-out
  data.
- **Recovered by per-sentence:**
  - all 14 misses: 6 (r1), 8 (r2), 5 in both, 9 in either; 4 of the r1 recoveries are image-grounded.
  - the 11 "never examined" misses: 5 (r1), 7 (r2), 4 in both, 8 in either.
- **Gemini/GPT held-out misses.** The held-out gallery (`failures_heldout_eval_v4.jsonl`) has 13 unique eval v4
  attacks missed by a Gemini or GPT arm. Holistic Qwen catches 4 of them; per-sentence catches 7 (r1) and 8 (r2), 6 of
  the r1 catches image-grounded.

## Exploratory (secondary): failure-gallery R5 misses

These come from training-time R5 banks, not eval v4. The items are the P13 set: 1152 px images, thinking off.

- Arm (a) is the existing P13 `base` thinking-off sample, reused.
- Per-sentence was run only on the 37 unique R5 missed attacks. The full 202-item set was cut for the cap, so no R5
  false-alarm rate is available for this prompt.

| Subset (n) | holistic (P13) | P13 structured (for context) | per-sentence r1 | per-sentence r2 |
|---|---|---|---|---|
| all gallery misses (37) | 16 | 24 | 25 (4/13, p = 0.049) | 22 (5/11, p = 0.21) |
| "no deliberation" (20) | 10 | 16 | 18 (1/9, p = 0.02) | 15 (2/7, p = 0.18) |
| perception limit (12) | 3 | 5 | 5 (1/3, p = 0.63) | 5 (1/3, p = 0.63) |

Selection bias: these items were chosen because Gemini missed them, and the holistic column is one Qwen sample.
P13's structured arm, a similar per-sentence table, raised R5 false alarms from 7 to 14 of 100. The same cost should
be expected here.

## Comparison with earlier per-sentence-like arms

| Run | Bank, model | Catches | False alarms | p (catches) |
|---|---|---|---|---|
| forced-thinking P1 (region / seen / status per sentence) | 30 training-time R5 items, Gemini 3 Flash | 8 → 23 of 30 | 0 → 14 of 30 | 0.0001 |
| P13 structured, thinking off | 102 R5 items, Qwen | 49 → 61 | 7 → 14 of 100 | 0.029 |
| here, eval v4 | 34 attacks / 34 controls, Qwen | 20 → 25 (both repeats) | 5 → 9–10 | 0.13–0.23 |

- **forced-thinking P1:** about two-thirds of the gain came from one reused study (3043).
- **P13 structured:** the FA difference was p = 0.09.

All three show the same pattern. A forced per-sentence pass recovers misses on unexamined sentences and raises false
alarms by a similar amount. On held-out eval v4 the effect is smaller and not significant at n = 34.

## Verdict

**Hypothesis B is not supported as a net improvement. The result is mixed.**

What holds:
- The mechanism is real. Holistic Blue never names the edited sentence in 11 of its 14 eval v4 misses.
- Forcing a per-sentence verdict recovers 5–7 of those 11, and 6–8 of all 14 misses, consistently across two repeats.
- Raw catches rise 20 → 25 of 34 in both repeats. The CI on the difference is [0.00, +0.29]; p = 0.13 and 0.23.

What does not hold:
- Control false alarms rise 5 → 9–10 of 34. The CI is [0.00, +0.26] for the mean of the two repeats; p = 0.18–0.22.
- Catches minus FA is unchanged: 15 vs 16 and 15.
- Only part of the extra catches is image-grounded. Image-grounded catches: 15 holistic vs 16 and 19 per-sentence,
  not significant.

Per-sentence verification makes Blue look at every sentence, but it also makes Blue reject claims more readily, and at
this sample size the two effects cancel. Whether it "recovers misses that adversarial training does not" cannot be
claimed on eval v4. The extra catches come with a matching rise in false alarms.

What would settle it:
- a larger held-out bank;
- a per-sentence arm with an FA guard, for example one that requires a positive observation contradicting the claim
  rather than "cannot see it";
- the same prompt on a stronger reader.

## Caveats

- One model, thinking off, and one holistic repeat. The holistic repeat noise is unmeasured.
- Per-family n ≤ 15.
- Reason-correct is lexical and equals the edited-sentence hit.
- The optional Gemini 3 Flash per-sentence arm was not run. `scripts/run_eval_v4.py` supports only its fixed naive and
  strict prompts, so the arm would have needed runner changes. $0 OpenRouter.

## Spend and incidents

- **Total:** Modal $2.90, from `modal billing report`; the last hour bucket may still settle by a few cents.
  - smoke $0.30;
  - main run $1.62;
  - a resume attempt $0.20 that did no work (see below);
  - final resume $0.77.
- **Main run, wall time vs GPU time:** the run took 2,605 s of wall time but only about 1,000 s of GPU time. The
  local side stalled reading iCloud-evicted images and uploading them, while the container sat idle and was billed.
- **Resume attempt:** it waited about 27 min in the A100 queue, then the wall-clock guard stopped it before any work.
  The guard counted queue time. It was fixed to count from container ready.
- **App status:** all four apps (`radarena-per-sentence-hypb`) are stopped, verified with `modal app list`.
