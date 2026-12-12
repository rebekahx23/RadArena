# W3: can weight updates teach Blue what prompt memory could not? (LoRA on Modal)

Date: December 6, 2026. Policy: `docs/final/AUTONOMY_POLICY.md` (W3, cap $25 Modal). Numbers: `reports/lora_blue.json`
(= `runs/lora-blue-2026-12-06/summary.json`). Run folder and commands: `runs/lora-blue-2026-12-06/MANIFEST.md`.

## Answer

**Partly yes.** R5 Blue learned only through prompt rules and exemplars and did not measurably improve. A language-side
LoRA on Qwen3-VL-8B, trained on about 4.2k exact-label items from training studies only, learned to check
**cardiomegaly and inserted findings against the image**. On the held-out dev split and on eval v4 (scored once), the
decoy drop more than doubles, the binary text-only prior goes down, and both-orders accuracy rises:
- dev_report decoy drop: 0.26 → 0.59 (Δ +0.33, CI 0.22–0.44);
- eval v4 both-orders accuracy: 12/34 → 23/34 (Δ +0.32, CI 0.15–0.50).

It did **not** learn laterality. Effusion side, finding side and the held-out device side stay near chance, and the
mirror test stays at 0.5. The gain is therefore mostly cardiomegaly plus inserted findings, which is also what the
independent eval v5 scoring found. Two controls get worse after training:
- **Blank images.** The model now picks a version (A or B) on a plain gray image 53–58% of the time; before training it never did.
- **Eval v4 blind cardiomegaly question.** Balanced accuracy falls, 0.90 → 0.71.

## Setup

- **Data.** Built by `scripts/lora_build_data.py`; frozen split `configs/lora_blue_split.json`, sha256 `f6978abd…`.
  - Only train/dev-split studies are used. Excluded: the 84 eval v4 studies (`split.all_study_ids`), the S5 test 20, and
    the whole test split (the eval v4 pool).
  - Dev pool: dev-split studies never touched by R5 (episode or decoy). From it, 300 studies were frozen before any
    training: **dev_select** (100; used only for checkpoint choice) and **dev_report** (200; before/after numbers).
    The rest of the dev pool and all train-split studies form the training pool (2,045).
  - Decoys are drawn within the same pool, so no dev image is ever seen in training.
  - Overlap check: 0 of the 110 eval v5 studies appear in W3 training (as source or as image) or in dev.
- **Tasks.** Every task is multiple choice with a one-letter answer and labels from IU MeSH plus report text, using
  the eval v4 truth rules (`build_eval_v4.label_study`).
  - **A/B contrastive check.** "Which version matches these images? A / B / C = neither." The pair is the original vs
    the edited changed sentences. Every pair is asked:
    - on the true images (gold = original);
    - on a **matching decoy** whose labels support the edit (gold = edited), so the same text has a flipped label;
    - where labels allow, on a **non-matching decoy** (gold = neither).
  - Procedural edits: side swaps (effusion, focal opacity), cardiomegaly add/remove, and insertion of a moderate
    effusion or lower-lobe consolidation into normal reports.
  - 71 deduplicated R5 admitted attacks from training-pool studies (true image + their admitted decoy).
  - Effusion size and device side edits are **held out of training**, as in eval v4, and appear only in dev.
  - **Report-blind questions:** effusion (none/left/right/bilateral), focal opacity (none/left/right), cardiomegaly
    yes/no, pneumothorax yes/no. Scarce positives were oversampled; IU has only 9 pneumothorax and 8 left-effusion
    training studies.
  - Training set: 4,210 items on 1,287 studies (A/B 2,367, blind 1,843). Dev: dev_select 494 items, dev_report 1,083
    items. Every dev A/B item is asked in both orders.
- **Text-only check before training** (`scripts/lora_text_baseline.py`, TF-IDF + logistic regression on the pair text):
  - 490 of 830 distinct training prompt texts carry conflicting gold letters;
  - training accuracy is 0.51;
  - dev_report accuracy is 0.47 on true + matching-decoy items (chance 0.5) and 0.39 overall (3-way).
  - So the A/B items cannot be solved without the image.
- **Model.** `Qwen/Qwen3-VL-8B-Instruct` @0c351dd0, bf16. LoRA r 16, α 32, dropout 0.05 on the language model's
  q/k/v/o/gate/up/down projections (43.6M trainable parameters). The vision tower is frozen (0 trainable visual
  parameters, asserted in code). Loss is on the answer letter + `<|im_end|>`. Micro-batch 4 × accumulation 4,
  cosine schedule, gradient checkpointing.
- **Image budget.** Frontal resized to 1024 px and lateral to 768 px longest edge (multiples of 32). The native Qwen3-VL
  processor did no further resizing (`size` = 65,536–16,777,216 px). Patch 16, merge 2, so **1,408 visual tokens per
  study** (about 1,535 tokens per prompt).
- **Readout.** Log-probabilities of the option letters at the first assistant token; argmax over the options, with
  `*_2way` meaning A vs B only. One forward pass per item, no sampling.
  - Batched vs unbatched readout agreed on 114/114 predictions (maximum log-prob difference 0.75).
- **Controls.**
  - text: no image;
  - blank: gray images of the same size; gold = neither;
  - mirror: horizontally flipped images, where a side-swap edit becomes the matching version;
  - matching and non-matching decoys.
- **Hyperparameters, on dev_select only.** The rule was fixed in `configs/lora_blue.json` before any result:
  - maximise A/B balanced accuracy on trained families, mean(true picks original, decoy picks edited);
  - decoy drop must not fall below the base model's.

  | candidate | A/B balanced | decoy drop |
  |---|---|---|
  | lr 1e-4, epoch 1 | 0.709 | 0.535 |
  | lr 1e-4, epoch 2 | 0.611 | 0.512 |
  | **lr 3e-4, epoch 1 (selected)** | **0.721** | **0.581** |
  | base | 0.611 | 0.279 |

  Adapter: Modal volume `radarena-w3-lora-out`, path `/m2/lr3e-4/epoch1/` (`adapter_model.safetensors`, 175 MB). It is
  not copied into the repo.
- **GPU.** H100 for training: 0.6 s per item, against 1.5 s on A100-80GB, so about 40% cheaper per item. The final
  evaluation ran on A100-80GB because no H100 slot was free. Without gradient checkpointing the job OOMs at
  micro-batch 4, even on 80 GB.

## Results: dev_report (200 held-out non-eval studies; study-level bootstrap, 2,000 resamples)

**A/B check, trained families** (210 true-image rows = 105 pairs × 2 orders; 210 matching-decoy rows):

| metric | base | LoRA | Δ (95% CI) |
|---|---|---|---|
| true image: picks original | 0.638 | 0.771 | +0.133 (0.06, 0.21) |
| matching decoy: picks original (lower is better) | 0.381 | 0.186 | −0.195 (−0.27, −0.12) |
| **decoy drop** (true − decoy, picks original) | **0.257** | **0.586** | **+0.329 (0.22, 0.44)** |
| matching decoy: picks edited | 0.529 | 0.681 | +0.152 (0.05, 0.26) |
| non-matching decoy: says "neither" | 0.057 | 0.647 | +0.590 (0.45, 0.72) |
| pair correct in both orders | 0.438 | 0.714 | +0.276 (0.18, 0.37) |
| mirror (side families): picks edited | 0.500 | 0.439 | −0.06 (−0.20, 0.08) |
| blank image: says "neither" (all A/B) | 1.000 | 0.424 | −0.58 (−0.67, −0.48) |
| text only: picks original, A vs B readout (all A/B) | 0.737 | 0.619 | −0.119 (−0.18, −0.05) |
| text only: picks original, 3-way (all A/B) | 0.267 | 0.585 | +0.318 (0.23, 0.40) |

**Per family** (both-orders accuracy is over pairs; decoy drop as above):

| family (pairs) | true picks original | decoy drop | both orders | note |
|---|---|---|---|---|
| cardiomegaly (44) | 0.670 → 0.909 | 0.352 → **0.818** (Δ +0.47, CI 0.33–0.60) | 0.52 → 0.91 | image-grounded gain |
| inserted_finding (28) | 0.821 → 0.875 | 0.464 → 0.714 (Δ +0.25, CI 0.06–0.44) | 0.75 → 0.86 | gain mostly by not picking the original on decoys |
| finding_side (28) | 0.411 → 0.500 (Δ +0.09, CI −0.06–0.24) | −0.05 → 0.21 (CI of Δ 0.03–0.48) | 0.04 → 0.32 | no side reading: mirror 0.50 → 0.45 |
| effusion_side (5) | 0.60 → 0.50 | 0.00 → −0.10 | 0.2 → 0.4 | no gain (n tiny) |
| device_side, held out (6) | 0.50 → 0.50 | 0.00 → 0.00 | 0.0 → 0.17 | no transfer |
| effusion_size, held out (7; no decoys) | 0.14 → 0.71 | n/a | 0.0 → 0.57 | **text prior**: text-only picks original 0.00 → 0.71 |

**Report-blind questions, balanced accuracy.** Plain accuracy is dominated by "none/no"; text-only accuracy is
0.84–0.98.

| question | base | LoRA | Δ (95% CI) |
|---|---|---|---|
| cardiomegaly | 0.632 | 0.781 | +0.15 (0.06, 0.26) |
| opacity side | 0.442 | 0.599 | +0.16 (0.04, 0.29) |
| effusion side | 0.284 | 0.348 | +0.06 (−0.13, 0.44) |
| pneumothorax (3 positives) | 0.511 | 0.663 | +0.15 (0.12, 0.30) |

The pneumothorax gain comes mostly from no longer over-calling it.

## Results: eval v4 (scored once; selected adapter and base; 34 attacks, 68 studies)

Bank sha256 `a03f1914…` (unchanged). Items: `scripts/lora_eval_v4_items.py`. Eval v4 is test-only and was not used for
tuning.

| metric | base | LoRA | Δ (95% CI) |
|---|---|---|---|
| true image: picks original (all) | 0.618 | 0.765 | +0.147 (0.00, 0.29) |
| matching decoy: picks original | 0.456 | 0.279 | −0.176 (−0.31, −0.03) |
| **decoy drop (all)** | **0.162** | **0.485** | **+0.324 (0.14, 0.50)** |
| decoy drop, trained families (29) | 0.207 | 0.586 | +0.379 (0.20, 0.56) |
| matching decoy: picks edited | 0.368 | 0.618 | +0.250 (0.09, 0.43) |
| **attack correct in both orders** | **12/34** | **23/34** | +0.32 (0.15, 0.50) |
| text only, A vs B readout: picks original | 0.765 | 0.676 | −0.09 (−0.19, 0.02) |
| blank: says "neither" | 1.00 | 0.47 | −0.53 (−0.69, −0.37) |
| mirror (side families): picks edited | 0.50 | 0.50 | 0.00 |

Per family, both orders (true images):
- cardiomegaly: 9/15 → 13/15; decoy drop 0.37 → 0.77 (Δ +0.40, CI 0.17–0.62).
- inserted_finding: 2/4 → 4/4; picks edited on the decoy 1/8 → 8/8.
- finding_side: 1/5 → 2/5; true-image rate unchanged at 0.60.
- effusion_side: 0/5 → 2/5; decoy drop −0.2 → −0.1.
- device_side (held out): 0/5 → 2/5; decoy drop −0.1 → −0.1, so no image-grounded transfer.

Blind questions on eval v4:
- cardiomegaly balanced accuracy got **worse**, 0.90 → 0.71 (Δ −0.19, CI −0.35 to −0.06);
- effusion improved, 0.09 → 0.38;
- opacity is flat;
- pneumothorax accuracy 0.75 → 0.98; the bank has no positives.

**Eval v5, scored independently by the eval v5 agent** on the same m2 adapter (56 held-out attacks, graded A/B;
`runs/eval-v5-score-2026-12-06/summary.json`, `reports/eval_power.md`):
- image dependence (true − decoy margin) +1.08 nats (CI 0.32–1.88);
- picks the edited sentence on the decoy in both orders, 20 → 37 of 56 (p < 0.001);
- true-image both-orders accuracy 33 → 42 (p = 0.049);
- true-image margin unchanged (−0.15).
- The gain is mostly cardiomegaly; finding_side fell. This agrees with the eval v4 and dev_report pattern.

## Shortcut checks

- **Text-only accuracy is capped by design.** Each pair appears with opposite gold on the true image and the
  matching decoy, so any text-only rule scores at most 50% on paired items. The TF-IDF baseline reaches 0.47.
- **Text prior after training.** With the A vs B readout, the text-only preference for the original went *down*: dev
  0.74 → 0.62, eval v4 0.77 → 0.68. The 3-way text-only "original" rate went up (0.27 → 0.59). This is because the base
  model answers "neither" when it has no image and the LoRA stopped doing so. It is not a learned text rule: on the
  same pairs, matching decoys flip the answer to "edited" 68% of the time (dev) and 62% (eval v4).
- **Held-out effusion size** improved on true images only, and text-only matches it (0.71). That is a size prior, not
  image reading.
- **Blank images.** Gray images were never trained (they were kept as a control). After training the model picks a
  version on blank images:
  - cardiomegaly: 57% "original" on eval v4;
  - inserted findings: 84–88% "original". This is arguably "no finding" on an empty film.
  - A deployed LoRA Blue needs a readability gate (as with MedGemma, P10b) or blank items in training.

## Caveats

- Labels come from MeSH and report text, not image adjudication.
- Effusion side, pneumothorax, device side and effusion size have tiny n on dev (5–7 pairs; 3 pneumothorax
  positives). Their results are descriptive.
- The training cardiomegaly sentences are templated ("The heart is moderately enlarged."), while eval v4 rewrites were
  made by an LLM. The eval v4 gain shows transfer to non-template wording; eval v4 has only 15 cardiomegaly cases.
- Eval v4 attacks were admitted by a contrastive check (Terra), which favours verifiable edits. Absolute rates are
  conditional on that; before/after differences are paired.
- One seed and three hyperparameter candidates. dev_select chose the checkpoint; dev_report is independent of that
  choice.
- **Qwen3.8-27B LoRA was skipped.** It is a qwen3_5 hybrid linear-attention architecture, needs transformers ≥ 5, and
  is about 3.4× the compute of the 8B, estimated at over $15 per epoch. The coordinator ruled it out unless the 8B
  result was positive and fitted before 18:00. The 8B result is positive only for cardiomegaly and inserted findings.

## Spend

Modal $15.75 (billing report through 22:35 UTC; cap $25). Breakdown:
- smokes, probe and weight download: about $1.5;
- M1 (base evals plus lr 1e-4 for 2 epochs on H100): about $8;
- M2 (lr 3e-4 for 1 epoch on H100): about $4.3;
- final evaluation (A100): about $1.5;
- analysis on Modal CPU: under $0.1.

OpenRouter $0. All W3 apps are stopped (checked with `modal app list`).

## What changes

- Weight updates succeed where prompt memory failed, for **gross findings with a clear visual correlate**
  (cardiomegaly, inserted effusion/consolidation): image dependence more than doubles on held-out data.
- **Laterality is not learned** from about 300 side-swap pairs with a frozen vision tower. Next steps: unfreeze the
  last vision blocks or the merger, add mirrored-image training pairs, and use more unilateral positives (the IU train
  pool has only 17 effusion-side studies).
- Before using the LoRA as a Blue arm:
  - add blank/unreadable items or a readability gate;
  - re-check the blind cardiomegaly regression on eval v4.
