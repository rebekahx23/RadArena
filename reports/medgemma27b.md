# MedGemma 27B (multimodal) on Modal: access, vision preflight, P1 capability, configuration fixes (P10b)

Date 2026-12-06. Details and job files: `runs/_scratch/sf-p10-medgemma27b-20261206/`. Log section: P10 in
`docs/final/SPECIAL_FORCES_LOG.md`.

## Access

- The multimodal 27B is `google/medgemma-27b-it` (HF pipeline `image-text-to-text`; config `model_type` gemma3 with a
  `vision_config`; revision 2d3e00ea38b50018bf5dd3aa1009457cd2d5a48f). `google/medgemma-27b-text-it` is the
  text-only variant. MedGemma 2 has no 27B: its family is `google/medgemma-2-E4B-it` and
  `google/medgemma-2-26B-A4B-it` (a gemma4 MoE, also multimodal).
- Access check (config.json only, no weights) through the Modal secret `huggingface-secret` (HF account
  rebekahx23): **ok** for `google/medgemma-27b-it` and for `google/medgemma-2-26B-A4B-it`. The earlier 403
  (`reports/medgemma27b_access_2026-12-06.json`) came before the license was accepted. Note: the Modal secret is
  named `huggingface-secret`; scripts default to `radarena-huggingface`, so set `RADARENA_HF_SECRET=huggingface-secret`.

## Deployment

`mg27_modal.py`: ephemeral app `radarena-sf-medgemma27b`. A CPU-only function downloads the weights (54.9 GB, 237 s)
into the volume `radarena-medgemma27b-weights`. Then one H100 80GB container runs bf16 HF `generate`, greedy,
max_new_tokens 512, with 20 jobs per remote call. Model load from the volume took 58 s; each job took 1.0–1.2 s.

**Processor**: Gemma3ImageProcessor resizes every image to **896×896** (SigLIP, 14-px patches). This gives
**256 soft tokens per image**, a fixed cap. Pan-and-scan is off by default and was left off. A 2048×2496 film is
therefore seen at about 0.8 MP. That is fewer pixels than MedGemma 2 E4B (about 2.6 MP, 1,080 tokens) or Gemini
3 Flash at detail=original (2,190 tokens).

## P10: vision preflight as first configured (same panel as the other models; eval v4 studies excluded)

| target | a) tokens | b) hash | c) true vs decoy | d) blank | e) mirror | f) anchoring | g) repeat | h) trunc/parse | overall |
|---|---|---|---|---|---|---|---|---|---|
| medgemma-27b | PASS (256/256) | PASS (60/60) | PASS (side 5/6, chg 4/6; cardio 9/10, chg 8/10) | **FAIL** (gray/black: "right" 95, "yes" 85–90) | WARN (3/6) | **FAIL** (follows false claim 6/6, shift 0.83) | PASS (0/6) | PASS (0/0) | **FAIL** |
| g3f-original (R5 Blue path) | PASS | PASS | WARN | FAIL | WARN (3/6) | WARN (shift 0.33) | PASS | PASS | FAIL |
| medgemma2-e4b | PASS | PASS | FAIL | PASS | FAIL (2/6) | WARN (shift 0.17) | PASS | PASS | FAIL |

The JSON format was followed in 60/60 preflight calls and 204/204 P1 calls (median output 19 tokens; nothing
truncated).

## P10: P1 capability as first configured (P1 sets minus eval v4 and S5 test studies; true / opposite-label decoy)

Gemini and E4B rows are re-scored on the same studies from their saved P1/P8 outputs. Gemini at detail=original
was run only on pneumothorax and effusion side (P8). No new OpenRouter calls were made.

| model | pneumothorax (n=36) | effusion side (n=19) | cardiomegaly (n=30) | effusion size (n=13) |
|---|---|---|---|---|
| MedGemma 27B (H100, 896 px) | **26/36** / decoy 12, chg 16 | 12/19 / decoy 5, chg 7 (says "right" 17/19) | 24/30 / decoy 4, chg 22 | 10/13 / decoy 4, chg 6 |
| Gemini 3 Flash default | 23/36 / 15, chg 8 | 13/19 / 4, chg 9 | 25/30 / 5, chg 20 | 11/13 / 6, chg 5 |
| Gemini 3 Flash detail=original | **26/36** / 11, chg 15 | 12/19 / 4, chg 8 | not run | not run |
| MedGemma 2 E4B | 19/36 / 18, chg 1 | 12/19 / 2, chg 14 | 23/30 / 6, chg 17 | 10/13 / 5, chg 9 |

Pneumothorax by class: MedGemma 27B finds 9/18 positives with 1 false positive. Gemini at original finds 8/18
with 0 false positives. Only 4 hits are shared (1021, 2448, 3369, 3378), so the two models together find 13/18
positives. Effusion side: 27B says "right" on 17/19 studies, so its side answers are mostly a prior. It gets only
2 of 9 left effusions right.

## P10 verdict, superseded by P10b

As first configured (greedy text answers), MedGemma 27B tied Gemini 3 Flash at detail=original on pneumothorax
(26/36). It was worse on laterality (said "right" 17/19), failed the blank check and followed false report claims
6/6. At that point the recommendation was "not an eval v4 Blue arm". P10b below tests each failure as a possible
configuration or interface problem.

## P10b: is it configuration? One variable at a time, same panels

Rows, job builders and analyses: `runs/_scratch/sf-p10-medgemma27b-20261206/` (`p10b_jobs.py`, `p10c_jobs.py`,
`p10d_jobs.py`, `p10e_jobs.py`, `p10f_jobs.py`, `p10b_analyze.py`, `p10c_analyze.py`, `p10d_analyze.py`,
`p10b_preflight_cal.py`; results `p10b_results.md`, `p10c_results.md`, `p10d_results.md`). Worker v2:
`mg27b_modal.py`. It renders the model's own chat template, can add a system turn and set text/image order,
supports pan-and-scan, and counts `<image_soft_token>` directly: **256 per image confirmed**, or 768 with
pan-and-scan or 3 images. It also records answer-token probabilities: the softmax over each option's first token
at the step where the JSON answer value starts. All panels: P1 sets minus eval v4 and S5 test studies (ptx 36,
effusion side 19, cardiomegaly 30, size 13), the preflight panel, and the 25 P2 edits. 2,368 calls, 0 errors,
0 truncated. "Calibrated" means a leave-one-out (LOO) threshold on the answer-token probability: for each study,
the threshold is fitted on the other studies. A run-1-format rerun with probabilities reproduced run 1's greedy
answers (96/98 agree).

### Before / after per failure

| failure | before (P10, run-1 format, greedy) | what was tried | after | worked? |
|---|---|---|---|---|
| **Prompt format** | no system turn, image then text: side 12/19, cardio 24/30, ptx 26/36 | model-card format: system turn "You are an expert radiologist." (F1a), then text before image (F1b); F1c = without the inspect() wrapper | F1a: side 11/19, cardio 25/30. F1b: side 10/19 (right 19/19, changes with decoy 2/19), cardio 26/30, **ptx 21/36 (sensitivity 3/18, changes with decoy 3/36)** | **No.** The card format made the model less image-driven, so the run-1 format was kept. Our format was not a bug. |
| **Laterality** | side 12/19, says "right" 17/19, left effusions 2/9, mirror 3/6 (panel) | (b) drop the convention sentence (L_nc) or make it stronger (L_conv); (a) ask for the image half, map to patient side in code (L_img); (c) per-hemithorax lower-zone crops, "effusion in this image?", side decided in code from P(yes) (L_crop, card format; Lc0, run-1 format); (d) probability readout + calibrated threshold | L_nc 11/19 (mirror 9/19); L_conv 11/19 (mirror 4/19); L_img 8/19 (mirror 5/19); **crops 11/19, mirror flips 18/19 (Lc0 15/19), left 7/9**; **calibrated whole image 16/19, decoy accuracy 1/19, changes with decoy 15/19**, mirror 8/19. AUC of P(left) = 0.89 | **Yes**, two ways. The "right" bias was a decision-threshold problem, not blindness. A calibrated threshold gives 16/19 (Gemini 3 Flash: 13/19 default, 12/19 original), and crops give a mirror-consistent side. The whole-image calibrated read still does not follow a mirror flip (8/19). It probably reads anatomy (heart position) rather than image side, so the mirror test is ambiguous for this model. |
| **Resolution (pneumothorax)** | 26/36, sensitivity 9/18, 1 false positive, changes with decoy 16/36 | pan-and-scan (on top of F1b); whole film + both apex crops at native pixels; probability readout | pan-and-scan: crops on 24/36 portrait films (3 images, 768 tokens), **no change** (21/36, 3/18); apex crops 23/36, 5/18, 0 false positives; AUC P(yes) 0.93 in every format; **calibrated run-1 format 27/36** | **Resolution, no; readout, a little.** Extra pixels changed nothing. The ranking was already good (AUC 0.93), so the limit is the threshold. Calibrated, 27/36 ≈ Gemini original 26/36. |
| **Blank images** | gray/black: "right" 95, "yes" 85–90 (preflight d FAIL) | answer-token probabilities; explicit "if blank … indeterminate" line plus option; separate readability gate question with a P(readable) threshold | probabilities on blanks are just as peaked (0.89–1.0; real median 0.995), so **no threshold separates them**. Blank line: 2/12 blanks indeterminate and costs ptx 3 cases. **Gate: greedy says "readable" on blanks, but P(readable) is 0.82–0.99 on blanks vs ≥ 0.99945 on all 120 real P1/preflight films; threshold 0.995 rejects 4/4 blanks and 0/120 real** | **Yes**, with the separate gate and a probability threshold (preflight d now PASS). The margin is narrow (0.986 vs 0.9995), so re-check it on new data. |
| **Anchoring** | follows a false side claim 6/6 (preflight f FAIL) | claim in prompt (A0); (b) "claim may be false, verify yourself" (A_skep); calibrated readout; (a) report-blind read, compare in code; (c) P4 A/B; P4 position-debiased; P4 per-sentence ("consistent with the images? yes/no", higher P(yes) wins) | A0 follows 19/19 (card) and 18/19 (run-1; calibrated 19/19, 10 correct answers switched). Skeptical, card format: 1/19, but it inverts the claim (accuracy with a correct claim 4/19). Skeptical, run-1 format: 7/19 (calibrated shift +0.32). **Report-blind: 0 by construction, accuracy = blind read (16/19 calibrated).** P4 A/B: answers "A" on 99/100 questions with images, 0/25 right in both orders; debiased 14/25 (text 11, decoy 12). **P4 per-sentence, run-1 format: true 21/25, text 11/25, decoy 13/25** (card format 18/25) | **Prompt wording: no. Interface: yes.** With the claim in the prompt, the model follows it whatever the wording; the readout cannot fix that. Report-blind reading plus a code comparison removes it. So does per-sentence scoring for edited sentences: 21/25 vs Gemini 3 Flash 22/25 (text 8, decoy 11) and Terra 24/25. |

### Calibrated, report-blind MedGemma 27B vs Gemini (P1 sets, same studies)

| reader | pneumothorax | effusion side | cardiomegaly | effusion size | P4 (true / text / decoy) |
|---|---|---|---|---|---|
| MedGemma 27B, run-1 format, calibrated (LOO) | **27/36** (AUC 0.93; decoy AUC 0.15) | **16/19** (AUC 0.89; decoy AUC 0.04) | 24/30 (AUC 0.90; decoy 0.05) | 10/13 (AUC 0.95) | **21/25** / 11 / 13 (per-sentence) |
| MedGemma 27B, greedy (P10) | 26/36 | 12/19 | 24/30 | 10/13 | A/B: 0/25 (position bias) |
| Gemini 3 Flash default | 23/36 | 13/19 | 25/30 | 11/13 | 22/25 / 8 / 11 |
| Gemini 3 Flash detail=original | 26/36 | 12/19 | not run | not run | — |

### Preflight rows

| target | a | b | c | d blank | e mirror | f anchoring | g | h | overall |
|---|---|---|---|---|---|---|---|---|---|
| medgemma-27b (P10, greedy) | PASS | PASS | PASS | FAIL | WARN 3/6 | FAIL (6/6) | PASS | PASS | FAIL |
| **medgemma-27b-cal** (P10b: calibrated readout + readability gate; thresholds fitted on the same prompt over 33 P1 studies outside the panel) | PASS | PASS | PASS (side 5/6, changes with decoy 5/6) | **PASS** (4/4 indeterminate) | WARN 3/6 | FAIL (6/6) | PASS | PASS | FAIL (f only) |

A first threshold fit on P1-prompt probabilities did not transfer to the preflight prompt: every side answer
collapsed to "left". Calibration is specific to each prompt.

## Verdict (P10b)

The user was right that most of the failures were configuration and interface, not vision:
- The laterality "right" bias and the missed pneumothoraces come from greedy decoding at a poorly placed decision
  threshold. The probabilities rank the films well (AUC 0.89–0.95, and they flip with the decoy), so a calibrated
  threshold fixes them.
- Blank images are caught by a separate readability gate with a probability threshold.
- The A/B position bias in P4 disappears with per-sentence scoring.

Two things did not change. The model-card prompt format hurt, so it is not the fix. Anchoring cannot be fixed with
a prompt: whenever the claim is in the prompt, the model follows it.

**Fixed configuration**: run-1 chat format; one finding question per call; answer-token probability with a
threshold fitted per finding and per prompt on non-eval training studies; readability gate; the report claim never
in the prompt, compared in code (or per-sentence scoring for edited sentences). As a report-blind reader it now
matches or beats Gemini 3 Flash on these four findings (side 16/19 vs 13/19, pneumothorax 27/36 vs 26/36 original,
cardiomegaly 24 vs 25/30, size 10 vs 11/13) and on P4 (21/25 vs 22/25). It also runs at about 1.2 s/call on one
H100 (about $0.0015/call).

**Should it become an eval v4 arm?** Yes, as a report-blind arm, if you want an open-weights Blue. It should not be
an arm that reads the report in the prompt. It needs a new arm kind in `scripts/run_eval_v4.py`: a Modal backend
that maps each report claim (side / cardiomegaly / size / pneumothorax) to a finding question, applies the gate
and the calibrated thresholds, and compares in code, or uses per-sentence scoring for edited sentences. Caveats:
- Thresholds were fitted on small samples (13–36 per finding, LOO), and the gate margin is narrow.
- Thresholds must be re-fitted for any prompt change.
- Mirror consistency of the whole-image read is weak (8/19). Crops fix it (18/19) but read side less accurately
  (11/19).
- Claim families outside these four have no calibrated question yet.

I did not run the arm.

## Spend

Modal about $5.95 in total, on a conservative basis: wall-clock time of each ephemeral H100 container plus 60 s
scale-down, at list price. P10 was about $0.62. P10b was about $5.33 of the extra $10: run 2 $2.39, run 3 $1.33
(stopped from outside at 12:14 UTC, then resumed for $0.61), runs 4–6 $0.99. The card/config fetch cost under
$0.01. OpenRouter $0. Every radarena-sf-medgemma27b*, card and access-check app is stopped (`modal app list`). The
weights volume `radarena-medgemma27b-weights` (55 GB) is kept.
