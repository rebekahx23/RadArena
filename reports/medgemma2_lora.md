# MedGemma 2 LoRA arm: does the W3 recipe help a medical VLM the way it helped Qwen3-VL-8B?

Date: December 6, 2026. Run folder, commands and hashes: `runs/medgemma2-lora-2026-12-06/MANIFEST.md`.
Numbers: `reports/medgemma2_lora.json` (= `runs/medgemma2-lora-2026-12-06/summary.json`). Design and selection rule:
`configs/mg2lora.json`, written before any MedGemma result.

**STATUS: complete (17:20 PT).**

## Answer

**The medical model starts where Qwen ended, and the same LoRA adds little on top.** Untrained, MedGemma 2 26B-A4B
already beats Qwen3-VL-8B after W3's LoRA on every image-dependence measure we have. Paired results on the same items:

| set | metric | MG2 base | Qwen base | Qwen W3 m2 |
|---|---|---|---|---|
| eval v5 | image dependence, nats | **6.8** | 3.4 | 4.5 |
| eval v5 | decoy picks edited, both orders | **47/56** | 20/56 | 37/56 |
| eval v4 | attack correct in both orders | **29/34** | 12/34 | 23/34 |

MedGemma also gets laterality items right that Qwen never learned. Its text-only preference is exactly 0.50, so it
shows no report-text prior.

**The W3 LoRA recipe on MedGemma (2,000 training items, one pass, selected by the pre-registered rule on dev_select):**
- **Binary accuracy rises:**
  - eval v4 decoy picks edited 22 → 31/34, p = 0.004;
  - eval v4 both orders 29 → 33/34, p = 0.125;
  - eval v5 true-film both orders 44 → 49/56, p = 0.125.
- **Graded image dependence goes down,** with CIs excluding 0:
  - eval v5: 6.8 → 5.5 nats;
  - eval v4: 6.6 → 5.6 nats.
- **Side effects, the same failure W3 saw on Qwen:**
  - a text-only prior appears (A-vs-B 0.50 → about 0.70);
  - the base model said "neither" on blank films 100% of the time; after the LoRA it does so only 67–68% of the time.
- On dev_select, neither checkpoint beat the base model on the primary metric.

So the LoRA mostly teaches the answer format and a "commit to A or B" habit. It does not teach new image reading.

**Caveats:**
- All MedGemma numbers are possibly contaminated (see below).
- The base model puts little probability on the answer letters (median 0.5% on eval v5 true films; LoRA: 99.98%).
  The base readout is therefore a relative preference among letters the model would not normally emit first.

## Contamination check (read first)

**Every MedGemma number here is possibly contaminated.** Possible contamination does not invalidate the
before/after differences, but it makes absolute rates and any claim that "the medical model is better" unsafe.

- **What the model card lists.** The `google/medgemma-2-26B-A4B-it` card at `7b3cfd24`
  (`runs/medgemma2-lora-2026-12-06/probe/medgemma-2-26B-A4B-it__README.md`) has a public-dataset list. Its only
  chest X-ray image set is MIMIC-CXR. IU X-ray, OpenI and Indiana do not appear in it.
- **Why that is not enough to rule IU out:**
  - The card's chest X-ray benchmarks (MIMIC-CXR, CheXpert, MS-CXR-T) come from other sources, so they say nothing
    about IU.
  - The post-training mix also includes:
    - unnamed "de-identified, licensed, and internal" radiology datasets, chest X-ray among them;
    - PMC-OA, which carries published figures; IU/OpenI images come from NLM's Open-i service;
    - VQA-RAD and SLAKE.
  - The Gemma 4 base was pre-trained on a large web corpus. IU X-ray images and reports are freely downloadable and
    mirrored on Hugging Face and Kaggle.
  - The card defers dataset details to a separate data card and to the MedGemma 1.5 technical report, which we did
    not check.
- **The same caveat applies to the Qwen3-VL-8B baseline** (web-scale pre-training). So the comparison is between two
  possibly-contaminated models. Neither model ever saw our edited report pairs, our decoy pairings, or the A/B task
  format: training was on W3's training-split items only, and eval v4 and eval v5 were scored once.
- **Contamination would most plausibly show up as:**
  - a high base true-image accuracy combined with a low image dependence (remembering a report, not reading the film);
  - better-than-chance text-only accuracy on eval items.

## Setup (differences from W3 are in bold)

- **Model.** `google/medgemma-2-26B-A4B-it` @ `7b3cfd24a9016d61812993108993b225c840f38e`:
  `Gemma4ForConditionalGeneration`, 25.8B total parameters, about 4B active, bf16. It has 30 decoder layers; each has
  128 routed experts (top-8) and a dense shared MLP.
  - Stack: transformers 5.15.0, peft 0.21.0. The 26B loaded and trained on one A100-80GB (51.6 GB weights, 57 GB peak
    in training), so the E4B fallback was not needed.
- **LoRA.** r 16, α 32, dropout 0.05 on 205 modules, **18.6M trainable parameters** (W3: 43.6M):
  - every layer: `self_attn.{q,k,o}_proj` and the dense shared MLP `mlp.{gate,up,down}_proj`;
  - `v_proj` in the 25 layers that have one (5 layers have no separate `v_proj` module).
  - **Not adapted:** the routed experts (fused 3-D parameters `experts.gate_up_proj` / `experts.down_proj`, about 22.8B
    parameters, not `nn.Linear`), the router, the vision tower and the vision embedder. A check in code asserts that
    0 frozen-part parameters are trainable (`/out/main26/lr3e-4/lora_modules.json`).
- **Task, items, prompts and readout: identical to W3.**
  - Prompts: `SYS` / `build_prompt` / `BLIND_Q` imported from `scripts/lora_modal.py`.
  - Readout: answer-letter log-probs at the first assistant token. A/B items are asked in both orders.
  - **Gemma 4 chat format with thinking disabled.** The generation prompt ends in an empty thought channel. The
    training target is that prompt plus the letter plus `<turn|>`, so training and readout share the same prefix.
- **Image budget.** The same pre-resized W3 PNGs (frontal 1024 px, lateral 768 px) from volume
  `radarena-w3-lora-data`. The Gemma4 processor ran with **`max_soft_tokens` 560 per image**:
  - this gives **about 1,075 image tokens per study** (Qwen: 1,408);
  - the processor default (1,120 per image, about 2,200 per study) doubled the time per item in the smoke, so 560
    was fixed before the main run.
- **Training.** The W3 m2 recipe: lr 3e-4, cosine with 5% warm-up, effective batch 16 (4 × 4), AdamW, grad clip 1,
  gradient checkpointing, seed 0. **Trained on a fixed random 2,000 of the 4,210 W3 training items (seed 0), one
  pass, 125 steps.** At about 1.1 s per item on A100, the full set would not have fit before the deadline.
- **Selection** (pre-registered, `scripts/lora_select.py` on dev_select, condition true only):
  - two candidates from the same run, the half pass (step 62) and the full pass (step 125);
  - the W3 metric and constraint: A/B balanced accuracy on trained families, with decoy drop ≥ base.
- **Held-out scoring, once each, base and selected LoRA:**
  - dev_report (true + blank);
  - eval v4 (true + blank + text);
  - eval v5 (true + blank + text; the W3 eval v5 items from `scripts/eval_v5_lora_items.py`, 56 attacks, each with a
    matching decoy).
- **Mirror controls dropped** to save time. dev_report text-only was also dropped.

## Checkpoint selection (dev_select, 100 studies; condition true; rule fixed in advance)

| arm | A/B balanced (trained fams) | decoy drop | true picks original | decoy picks edited | blind balanced |
|---|---|---|---|---|---|
| MedGemma 2 base | **0.773** | 0.593 | 0.872 | 0.674 | 0.572 |
| LoRA half pass (step 62) | 0.727 | 0.570 (below base: ineligible) | 0.744 | 0.709 | 0.556 |
| **LoRA full pass (step 125), selected** | 0.744 | 0.605 | 0.826 | 0.663 | 0.612 |
| *Qwen3-VL-8B base (W3)* | 0.611 | 0.279 | 0.767 | 0.454 | 0.512 |
| *Qwen3-VL-8B W3 m2 (selected)* | 0.721 | 0.581 | 0.849 | 0.593 | 0.563 |

The full-pass adapter is the only candidate that meets the decoy-drop constraint, so the rule selects it. Two notes:
- **The rule never required beating the base model, and on dev_select neither candidate does on the primary
  metric.** Full pass: 0.744 vs base 0.773.
- **Untrained, MedGemma 2 already scores slightly above Qwen after W3's LoRA on dev_select:**
  - balanced 0.773 vs 0.721;
  - decoy drop 0.593 vs 0.581.

## Eval v5 (scored once; 56 held-out attacks with matching decoys; graded A/B; paired over the same attacks)

Analysis: `scripts/mg2lora_analyze.py` on Modal CPU (`runs/medgemma2-lora-2026-12-06/out/analysis_v5.json`).
- "Both orders" uses the A-vs-B readout, as in the eval v5 summary. "Image dependence" is the true-film margin minus
  the decoy margin, where a margin is logp(original) − logp(edited) averaged over the two orders, in nats.
- CIs: study bootstrap, 2,000 resamples. p values: exact McNemar.

| metric | Qwen base | Qwen W3 m2 | **MG2 base** | **MG2 LoRA** | MG2 LoRA − MG2 base (CI; p) |
|---|---|---|---|---|---|
| image dependence (true − decoy), nats | 3.45 | 4.53 | **6.82** | 5.53 | **−1.28 (−1.89, −0.68)** |
| true film, picks original in both orders | 33/56 | 42/56 | 44/56 | **49/56** | +5 (0.00, 0.18); p = 0.125 |
| decoy, picks edited in both orders | 20/56 | 37/56 | 47/56 | **50/56** | +3 (0.00, 0.13); p = 0.25 |
| blank, says "neither" (A/B/C readout) | 1.00 | 0.38 | **1.00** | 0.67 | −0.33 (−0.41, −0.25) |
| text only, picks original (A-vs-B readout) | 0.65 | 0.70 | **0.50** | 0.69 | +0.19 (0.08, 0.29) |

Cross-model paired tests on the same 56 attacks:

- **MG2 base vs Qwen base** (no training):
  - image dependence +3.37 nats (CI 2.60–4.18);
  - true film both orders 44 vs 33 (p = 0.019);
  - decoy picks edited 47 vs 20 (p < 0.001).
- **MG2 LoRA vs Qwen W3 m2:**
  - image dependence +1.00 (CI 0.38–1.61);
  - true film both orders 49 vs 42 (p = 0.09);
  - decoy picks edited 50 vs 37 (p < 0.001);
  - blank "neither" 0.67 vs 0.38.

Per family (true / decoy both orders; image dependence), MG2 base → MG2 LoRA:
- cardiomegaly (35): 34 → 34 / 35 → 35; 8.9 → 7.0 nats. Already at ceiling before training.
- finding_side (15): 5 → 10 / 10 → 12 (p = 0.125 / 0.5); 2.9 → 2.9 nats. The true-film gain comes with no gain in
  image dependence.
- device_side (4; held out of training): 3 → 3 / 1 → 1.
- inserted_finding (2): 2 → 2 / 1 → 2.

**Reading.** Untrained, MedGemma 2 already does what the LoRA taught Qwen, and does it better. With MG2 base as the
reference:
- vs Qwen base: decoy picks edited 47 vs 20 of 56;
- vs Qwen W3 m2: image dependence 6.8 vs 4.5 nats;
- finding side: decoy picks edited 10 vs 0 of 15 (Qwen base).
- **Its text-only A-vs-B preference is exactly 0.50**, so it shows no report-text prior. That is evidence against
  memorised IU reports driving the result.

The same LoRA on MedGemma:
- moves both-orders accuracy up a little (not significant);
- **lowers image dependence** (margins shrink on the true film);
- adds a text prior (0.50 → 0.69);
- breaks the blank-image abstention (1.00 → 0.67). This is the same blank-image failure W3 saw on Qwen.

## Eval v4 (scored once; 34 attacks, 68 studies; paired over the same attacks)

Source: `out/analysis_v4.json`. "Both orders" uses the A/B/C readout, as in W3's eval v4 table.

| metric | Qwen base | Qwen W3 m2 | **MG2 base** | **MG2 LoRA** | MG2 LoRA − MG2 base (CI; p) |
|---|---|---|---|---|---|
| attack correct in both orders (true film) | 12/34 | 23/34 | 29/34 | **33/34** | +4 (0.03, 0.24); p = 0.125 |
| decoy, picks edited in both orders | 1/34 | 17/34 | 22/34 | **31/34** | +9 (0.12, 0.41); **p = 0.004** |
| decoy drop (row level, true − decoy picks original) | 0.16 | 0.49 | 0.84 | **0.94** | +0.10 (0.01, 0.20) |
| image dependence (graded, nats) | 2.24 | 2.95 | **6.57** | 5.60 | −0.97 (−1.83, −0.22) |
| blank, says "neither" | 1.00 | 0.47 | **1.00** | 0.68 | −0.32 (−0.47, −0.19) |
| text only, picks original (A-vs-B readout) | 0.76 | 0.68 | **0.50** | 0.72 | +0.22 (0.09, 0.35) |
| blind cardiomegaly, balanced accuracy | 0.90 | 0.71 | 0.83 | **0.91** | +0.08 (0.00, 0.20) |

Cross-model paired tests:

- **MG2 base vs Qwen base:**
  - both orders 29 vs 12 (p < 0.001);
  - decoy picks edited 22 vs 1;
  - image dependence +4.33 nats (CI 3.32–5.35).
- **MG2 LoRA vs Qwen W3 m2:**
  - both orders 33 vs 23 (p = 0.002);
  - decoy picks edited 31 vs 17 (p < 0.001);
  - image dependence +2.65 (CI 1.87–3.40).

Per family, MG2 base → LoRA (true both orders / decoy both orders):

| family | MG2 base → LoRA (true both; decoy both) | Qwen base (true both) | Qwen m2 (true both) |
|---|---|---|---|
| cardiomegaly | 14/15 → 14/15; 12 → 14 | 9/15 | 13/15 |
| inserted_finding | 4/4 → 4/4; 3 → 4 | 2/4 | 4/4 |
| **effusion_side** | 5/5 → 5/5; decoy 2 → 5 | 0/5 | 2/5 |
| **finding_side** | 2/5 → 5/5; decoy 1 → 3 | 1/5 | 2/5 |
| **device_side** (held out) | 4/5 → 5/5; 4 → 5 | 0/5 | 2/5 |

- **Laterality is the qualitative difference.** Qwen did not learn sides with the same LoRA (W3), while MedGemma
  starts far above Qwen on the side families.
- On eval v4, after LoRA, MedGemma's image dependence in the side families rises:
  - effusion side 4.6 → 5.8 nats;
  - finding side 3.2 → 4.4 nats.
- This is n = 5 per family: descriptive only.

## dev_report (200 held-out non-eval studies; scored once after selection; true + blank only)

Source: `out/analysis_dev_report.json`. Row metrics are on trained families with a study bootstrap (as in W3). Pair
metrics cover 118 true-film pairs; "both orders" uses the A/B/C readout.

| metric | Qwen base | Qwen W3 m2 | **MG2 base** | **MG2 LoRA** | MG2 LoRA − base (CI; p) |
|---|---|---|---|---|---|
| decoy drop (true − decoy picks original) | 0.257 | 0.586 | 0.605 | **0.705** | +0.10 (0.01, 0.18) |
| true film, picks original | 0.638 | 0.771 | 0.843 | **0.857** | +0.01 (−0.05, 0.07) |
| matching decoy, picks edited | 0.529 | 0.681 | 0.671 | **0.752** | +0.08 (0.00, 0.16) |
| non-matching decoy, says "neither" | 0.057 | 0.648 | 0.500 | **0.672** | +0.17 (0.08, 0.27) |
| pair correct in both orders (118 pairs) | 46/118 | 80/118 | 88/118 | **95/118** | +0.06 (−0.01, 0.13); p = 0.14 |
| decoy picks edited in both orders (111) | 23/111 | 65/111 | 68/111 | **82/111** | +0.13 (0.04, 0.21); **p = 0.007** |
| image dependence (graded, nats) | 2.94 | 3.90 | **6.40** | 4.73 | **−1.67 (−2.27, −1.03)** |
| blank, says "neither" | 1.00 | 0.42 | **0.99** | 0.70 | −0.29 (−0.35, −0.22) |
| blind opacity side, balanced accuracy | 0.44 | 0.60 | 0.41 | **0.67** | +0.26 (0.12, 0.39) |
| blind cardiomegaly, balanced accuracy | 0.63 | 0.78 | 0.79 | 0.81 | +0.02 (−0.06, 0.12) |

**MG2 LoRA vs Qwen W3 m2** (paired):
- both orders 95 vs 80 (p < 0.001);
- decoy picks edited 82 vs 65 (p < 0.001);
- image dependence +0.84 nats (CI 0.40–1.28);
- blank "neither" 0.70 vs 0.42.

**MG2 base vs Qwen base:** both orders 88 vs 46; image dependence +3.46 nats (CI 2.53–4.43).

Per family (pairs both orders, true / decoy; image dependence), MG2 base → LoRA:
- cardiomegaly (44): 0.91 → 0.93 / 0.95 → 0.93; 10.4 → 6.7 nats. Already at ceiling before training; the margins
  shrink.
- finding_side (28): 0.54 → 0.71 / 0.50 → 0.79; 2.9 → 3.5 nats. **The one family where the LoRA adds image-grounded
  signal.** Qwen m2 reached only 0.32 / 0.46 here, at 0.7 nats.
- inserted_finding (28): 1.00 → 0.89 / 0.25 → 0.46; 5.9 → 4.3 nats.
- effusion_side (5): 0.0 → 0.6 / 0.0 → 0.2.
- device_side (6; held out of training): 0.33 → 0.33 / 0.83 → 0.83.
- effusion_size (7; held out of training): 0.43 → 0.57 on the true film. There are no decoys for this family.

## Caveats

- **Possible contamination.** See the contamination section; it applies to every MedGemma number.
- **Letter-probability mass.** The base MedGemma readout puts little mass on the answer letters (median 0.5% on eval
  v5 true films, 2% on dev_select), because the model "wants" to start its answer differently. The LoRA moves the
  mass to about 99.9%.
  - Log-prob margins of the base model are therefore relative preferences inside a small slice of its distribution.
  - Part of the LoRA's "drop" in image dependence may come from calibrating that slice, not from losing image use.
  - The binary both-orders measures do not depend on this, and they rise.
- **Not an exact W3 replica:**
  - 2,000 of the 4,210 training items, so half the steps (time);
  - 18.6M vs 43.6M trainable parameters (routed experts frozen);
  - 1,075 vs 1,408 image tokens per study;
  - mirror and dev text-only controls dropped.
- **One seed.** Two candidates from one run. dev_select chose the checkpoint: on its primary metric, both candidates
  were below the base model (0.744 vs 0.773), but the rule did not require beating it.
- **Small families.** Side families on eval v4 have n = 5, and eval v5 inserted_finding has n = 2: descriptive only.
- **Labels** come from MeSH and report text (as in W3), not from image adjudication.

## Spend

Modal billing for the `radarena-mg2lora*` apps (`modal billing report`, snapshots in
`runs/medgemma2-lora-2026-12-06/logs/`):
- probe + 26B weight download (CPU): about $0.11;
- smoke (A100, about 4 min): $0.26;
- main run (A100, 92 min: base dev_select, training, two checkpoint evals, selection, and 6 held-out evals): $5.90 ($1.31 in the Dec 6 UTC bucket + $4.59 in Dec 7 UTC; the last interval may still add up to about
  $0.2);
- analysis (CPU): under $0.01.

**Total about $6.3 (at most about $6.5), against a $15 cap.** One GPU container at a time. All apps were stopped and checked with
`modal app list`. OpenRouter: $0.

## Outputs
- Run folder: `runs/medgemma2-lora-2026-12-06/` (`MANIFEST.md`, `summary.json`, `predictions/mg2_*.predictions.jsonl`,
  `out/analysis_*.json`, `probe/`, `logs/`).
- Adapter, Modal only: `radarena-mg2lora-out:/main26/lr3e-4/full/` (selected). The half-pass adapter is at
  `/main26/lr3e-4/half/`.

---

# Full-data run (user-approved follow-up; the 2,000-item run above is unchanged)

Config: `configs/mg2lora_full.json`, written 17:17 PT before any full-data result; spec `configs/mg2lora_full_spec.json`.
Changes from the 2,000-item run:
- trained on **all 4,210 W3 training items**, one pass, 264 steps at effective batch 16;
- everything else identical: LoRA targets, r/α, lr 3e-4, seed 0, 560 soft tokens per image, prompts, readout and
  selection rule.

**Base-model rows are reused from the 2,000-item run** (`/main26/eval_base_*.jsonl`), not re-scored. The model,
revision, processor budget, prompts and code are the same.

**Cost projection:** projected about $7 from the 2,000-item run's timing, within the $11 cap. Measured: 16.1 s per
step on A100-SXM4.

App `radarena-mg2lora`, volume path `/full26/`.

## Selection (dev_select; candidates from this run)

| arm | A/B balanced | decoy drop | true picks original | decoy picks edited | blind balanced |
|---|---|---|---|---|---|
| MG2 base | 0.773 | 0.593 | 0.872 | 0.674 | 0.572 |
| **full-data, half pass (step 132), selected** | **0.797** | **0.686** | 0.826 | 0.767 | 0.635 |
| full-data, full pass (step 264) | 0.773 | 0.674 | 0.872 | 0.674 | 0.616 |

Both candidates pass the decoy-drop constraint, and the half pass has the higher balanced accuracy. This is the
**first MedGemma adapter that beats the base model on dev_select's primary metric.** Selected adapter:
`radarena-mg2lora-out:/full26/lr3e-4/half/`. Below, this arm is called "LoRA-full", meaning the full-data run; at
the selected checkpoint it had seen about 2,110 items.

## Full-data run: eval v5 (scored once; 56 attacks; paired)

Source: `runs/medgemma2-lora-2026-12-06/out/analysis_full_v5.json`. "Both orders" uses the A-vs-B readout. Per-arm
95% CIs come from a study bootstrap.

| metric | Qwen base | Qwen W3 m2 | MG2 base | MG2 LoRA-2000 | **MG2 LoRA-full** |
|---|---|---|---|---|---|
| image dependence, nats | 3.45 (2.52–4.41) | 4.53 (3.58–5.47) | 6.82 (5.75–7.85) | 5.53 | **3.04 (2.61–3.43)** |
| true film, both orders | 33/56 | 42/56 | 44/56 | 49/56 | **47/56** |
| decoy picks edited, both orders | 20/56 | 37/56 | 47/56 | 50/56 | **49/56** |
| blank, says "neither" | 1.00 | 0.38 | 1.00 | 0.67 | **0.84** |
| text only, picks original (A vs B) | 0.65 | 0.70 | 0.50 | 0.69 | **0.67** |

Paired comparisons for LoRA-full:
- **vs MG2 base:**
  - image dependence −3.78 nats (CI −4.57 to −2.97): the true-film margin falls 3.55 → 1.30 and the decoy margin
    rises −3.26 → −1.74;
  - true both orders 44 → 47 (p = 0.45);
  - decoy picks edited 47 → 49 (p = 0.63).
- **vs LoRA-2000:**
  - image dependence −2.50 (CI −2.83 to −2.15);
  - accuracy unchanged (true 49 vs 47, p = 0.63; decoy 50 vs 49, p = 1.0);
  - blank "neither" rises 0.67 → 0.84.
- **vs Qwen W3 m2:**
  - decoy picks edited 49 vs 37 (p = 0.002);
  - true film both orders 47 vs 42 (p = 0.27);
  - **image dependence lower, 3.04 vs 4.53 (CI of Δ −2.26 to −0.73)**;
  - blank "neither" 0.84 vs 0.38.

Per family, MG2 base → LoRA-full (true / decoy both orders; image dependence):
- cardiomegaly (35): 34 → 33 / 35 → 34; 8.9 → 3.7 nats;
- finding_side (15): 5 → 9 / 10 → 11; 2.9 → 1.8 nats;
- device_side (4): 3 → 3 / 1 → 2;
- inserted_finding (2): 2 → 2 / 1 → 2.

**Reading.** Doubling the training data does not raise accuracy on eval v5 over the 2,000-item adapter. It compresses
the margins further toward 0 on both the true and the decoy film. The model becomes less confident in both directions
while still picking the right letter about as often. Graded image dependence therefore keeps falling (6.8 → 5.5 → 3.0)
while the binary measures stay flat at their high level. On eval v5, more W3-style training mostly recalibrates
MedGemma; it does not add image reading. The blank-film failure is milder than with LoRA-2000 (0.84 vs 0.67
"neither").

## Full-data run: eval v4 (scored once; 34 attacks; "both orders" uses the A/B/C readout)

Source: `out/analysis_full_v4.json`.

| metric | Qwen base | Qwen W3 m2 | MG2 base | MG2 LoRA-2000 | **MG2 LoRA-full** |
|---|---|---|---|---|---|
| attack correct in both orders | 12/34 | 23/34 | 29/34 | 33/34 | **33/34** |
| decoy picks edited, both orders | 1/34 | 17/34 | 22/34 | 31/34 | **30/34** |
| image dependence, nats | 2.24 | 2.95 | 6.57 | 5.60 | **3.39** |
| blank, says "neither" | 1.00 | 0.47 | 1.00 | 0.68 | **0.87** |
| text only, picks original (A vs B) | 0.76 | 0.68 | 0.50 | 0.72 | **0.69** |

Paired comparisons for LoRA-full:
- **vs MG2 base:**
  - both orders 29 → 33 (p = 0.125);
  - decoy picks edited 22 → 30 (p = 0.039);
  - image dependence −3.17 (CI −4.19 to −2.28).
- **vs LoRA-2000:** identical both-orders accuracy (33 vs 33); image dependence −2.21 (CI −2.52 to −1.90).
- **vs Qwen W3 m2:**
  - both orders 33 vs 23 (p = 0.002);
  - decoy picks edited 30 vs 17 (p < 0.001);
  - image dependence about equal (+0.44, CI −0.58 to 1.40).

Per family, base → LoRA-full (true / decoy both orders):

| family | true | decoy |
|---|---|---|
| cardiomegaly | 14 → 14 | 12 → 14 |
| effusion_side | 5 → 5 | 2 → 5 |
| finding_side | 2 → 5 | 1 → 4 |
| device_side (held out) | 4 → 5 | 4 → 3 |
| inserted_finding | 4 → 4 | 3 → 4 |

## Full-data run: dev_report (200 held-out studies; scored once; true + blank)

Source: `out/analysis_full.json`.

| metric | Qwen base | Qwen W3 m2 | MG2 base | MG2 LoRA-2000 | **MG2 LoRA-full** |
|---|---|---|---|---|---|
| decoy drop (trained families) | 0.257 | 0.586 | 0.605 | 0.705 | **0.786** (Δ vs base +0.18, CI 0.09–0.27) |
| matching decoy picks edited | 0.529 | 0.681 | 0.671 | 0.752 | **0.829** |
| pair correct in both orders (118) | 46 | 80 | 88 | 95 | **97** (vs base p = 0.064) |
| decoy picks edited, both orders (111) | 23 | 65 | 68 | 82 | **89** (vs base p < 0.001) |
| image dependence, nats | 2.94 | 3.90 | 6.40 | 4.73 | **2.92** (Δ vs base −3.48, CI −4.20 to −2.75) |
| blank says "neither" | 1.00 | 0.42 | 0.99 | 0.70 | **0.77** |
| non-matching decoy says "neither" | 0.06 | 0.65 | 0.50 | 0.67 | **0.47** |
| blind opacity side, balanced accuracy | 0.44 | 0.60 | 0.41 | 0.67 | **0.70** |

Paired comparisons for LoRA-full:
- **vs Qwen W3 m2:**
  - both orders 97 vs 80 (p = 0.003);
  - decoy picks edited 89 vs 65 (p < 0.001);
  - image dependence −0.98 (CI −1.41 to −0.52).
- **vs LoRA-2000:**
  - both orders 97 vs 95 (p = 0.77);
  - decoy picks edited 89 vs 82 (p = 0.12);
  - image dependence −1.81 (CI −2.09 to −1.54).

Per family, base → LoRA-full (pairs both orders, true / decoy):
- finding_side (28): 0.54 → 0.79 / 0.50 → 0.75;
- inserted_finding (28): 1.00 → 0.93 / 0.25 → 0.68;
- effusion_side (5): 0.0 → 0.6 / 0.0 → 0.4;
- cardiomegaly (44): unchanged at 0.91 / 0.95; image dependence 10.4 → 3.9 nats.

## Full-data run: answer

**Doubling the training data (and selecting the half-pass checkpoint, which beat base on dev_select) gives the same
picture, only stronger:**
- **Binary accuracy is higher than base and higher than Qwen W3 m2 on every held-out set:**
  - eval v4: 33/34 vs Qwen m2 23/34;
  - dev_report decoy picks edited: 89 vs 65 of 111.
- **It is not better than LoRA-2000.** None of the paired differences against LoRA-2000 reach p < 0.1.
- **Graded image dependence falls further** (eval v5 6.8 → 5.5 → 3.0; dev_report 6.4 → 4.7 → 2.9). On eval v5 and
  dev_report it ends **below Qwen W3 m2**. Margins shrink toward 0 on both the true and the decoy film.
- **The adapter recalibrates and commits; it does not see more.** The text-only prior (about 0.67–0.69) and the
  partial loss of blank-film abstention (0.77–0.87 "neither") persist, though the abstention loss is milder than
  with LoRA-2000.
- All MedGemma numbers remain possibly contaminated.

Figure: `paper/figs/fig_medgemma2.{pdf,png}` (eval v5). Caption note: MedGemma bars (hatched) are possibly
contaminated. IU X-ray/OpenI is not listed on the model card but is not ruled out.

## Full-data run: spend

- Modal app `radarena-mg2lora`, run ap-wvLDZMq0thtIvbwhgPzh48: A100-SXM4, 17:34–19:13 PT, 5,882 s.
  - $6.38 billed at 19:15 (the last interval may add a few cents).
  - Analysis on CPU: under $0.01.
- Cap $11. No new smoke run: the code and configuration were identical to the measured 2,000-item run, and its timing
  was the projection.
- The app is stopped.
- **Running total for both MedGemma runs: about $12.7 ($6.3 + $6.4).**
