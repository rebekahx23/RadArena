# Adversary coverage: which co-evolution designs have we actually tested?

Written December 6, about 13:00 PT, to answer the user's question: "how do we know we tried everything for the
adversary? Maybe there's something we're missing." Read-only audit: no model calls, no Modal, no spending.
Sources are the run and report files cited in each cell. The literature side (teacher vs. adversary, PAIRED,
learnability rewards) is in `LIT_TEACHER_VS_ADVERSARY.md` and is not repeated here.

Status key: **tried** (run + report + result), **running** (which run; no result yet), **untried**.
"Partial" means the cell was tried only in a weaker form, and the note says which.

## 0. Bottom line

- Every completed co-evolution run (S3, S3b, S4, R5) used the **same corner of the design space**: Blue updates
  through prompt memory (text rules and exemplars), the signal is a binary verdict, Red is an LLM rewarded for
  Blue's failure (with a novelty term), there is one lineage per arm, there are 3–4 rounds of 15–100 episodes, and
  the held-out check is eval v4 (34 attacks, 34 controls, one repeat).
- Eval v4 cannot see a small effect. With 34 paired attacks and about 15–20% discordant pairs (13% repeat noise
  plus real changes), the minimum detectable paired difference at 80% power is about **0.20**. R5's c0 sits at
  24/34 = 0.71 and the best baseline at 27/34 = 0.79, so the largest gain that was plausible is smaller than
  what the eval can detect.
- The three runs going now (R5 v2, W3 LoRA, arena v3) each move one or two axes. Several cells that the
  literature says matter most are still empty: a learnability or regret reward for Red, adaptive data in the
  weight channel with a matched fixed-data control, rationale supervision, and RL for Red.

**Scoping statement for the paper:**

> Our evidence supports only the narrow claim that co-evolution in which Blue learns through prompt memory
> (text rules and exemplars), from binary verdicts, against a single Red rewarded for Blue's failure, gave
> no held-out gain we could detect (eval v4: 34 attacks, minimum detectable effect about 0.20). It does not
> test, and so cannot rule out, co-evolution with weight updates, a graded signal, a learnability-rewarded
> Red or a population of opponents.

One more point belongs next to that sentence. In R5 the non-adaptive arm (`gym_only`: Red frozen, Blue
practises on a fixed failure bank) scored the same as the adaptive arms on eval v4 (25/34 each). So inside
prompt memory, adaptivity added nothing on top of fixed data, and neither beat the k = 4 seed exemplars.

## 1. Coverage matrix

### Axis 1. Blue's update channel

| Cell | Status | Evidence |
|---|---|---|
| Prompt notes (text rules) | **tried** | S3 (`runs/s3-lineages-2026-12-06*`, `reports/s3_lineages.md`), S3b (`reports/s3b_family_assigned.md`), R5 (`runs/r5-coevolution-2026-12-06/full_v3/`, `reports/r5_coevolution.md`). On the S5 bank, memory beat frozen Blue on detection by +0.06 [+0.01, +0.12], but blue_only also added +0.09 control flags, and joint − blue_only had 0 discordant pairs (`reports/s5_heldout_eval.md`). On eval v4, no R5 lineage beat c0: 25/34 vs 24/34 (`reports/eval_v4_baselines.md`). |
| Exemplars | **tried** | R5 gym exemplars plus the k = 4 seed exemplars. The seed exemplars cut false alarms by −0.15 [−0.29, 0.00] against gemini_original. That gain came before any training, and the learned exemplars added nothing on eval v4 (`reports/eval_v4_baselines.md`, LEARNINGS 3x). |
| Prompt optimization (GEPA/DSPy, static) | **untried** | Planned as Q4/S5b (`AUTONOMY_POLICY.md`), never run. |
| Small head on features | **running** | Arena v3 T2 (`runs/arena-v3/blue/{c0,c1,c1both}.json`, `eval.json`). Only c0 → c1 head fits on the base pool so far; no co-evolution rounds or league yet. |
| LoRA weights | **running (fixed data only)** | W3 (`scripts/lora_modal.py`, `runs/lora-blue-2026-12-06/`). m2 (lr 3e-4, 1 epoch) is trained and scored on dev_select (`out/analysis/dev_select_base_vs_m2.json`), but there is no write-up or eval v4 score yet. No adaptive LoRA arm exists. |
| Retrieval / tool policy (when to crop, call RAD-DINO) | **untried** | B4 in `REDESIGN_V2_FIRST_PRINCIPLES.md`. |
| Full fine-tune | **untried** | Not affordable on a $100 Modal budget at 8B–27B with images. Low priority. |

### Axis 2. Blue's training signal

| Cell | Status | Evidence |
|---|---|---|
| Binary win/loss from LLM judges | **tried** | S3 joint and blue_only (two-judge consensus); only 6–10 of 15 episodes per lineage were trusted (`reports/s3_lineages.md`). |
| Binary from exact injection labels | **tried** | S3 `blue_label_gated`: 10 trusted episodes against 6–7, and S5 detection 0.38, the same as the other memory arms (`reports/s5_heldout_eval.md`). R5 v2 uses `blue_feedback: injection_labels` (running). |
| Graded margin | **running** | Arena v3 (margin = log P(true \| image) − log P(edited \| image); `ARENA_V3_SPEC.md`). W3 trains with cross-entropy on answer letters, which is graded but on a fixed bank. |
| Rationale supervision | **partial / untried in weights** | The gym's `GymReflect` gives Blue text feedback with reasons, written into prompt memory (R5 arena_gym and gym_only; no gain). A Blue trained on reasoning targets, for example per-sentence region/seen/status traces distilled from the forced-thinking P1 arm (`reports/forced_thinking.md`), has not been tried. |

### Axis 3. Red's reward

| Cell | Status | Evidence |
|---|---|---|
| Blue failure | **tried** | S3/S3b/S4/R5: reward = novelty × (0.25 + 0.75 × evaded), and 0 if the attack is not admitted (`RED_V2.md` §3). S4: evasion went 23/30 → 30/30 c0→c3, but joint Red collapsed to laterality-only edits (`reports/s4_crossplay.md`). |
| Failure × visibility | **running** | Arena v3: visibility-gated cells, K = 3 retirement, a cap on faint cells, and headline results on visible items only (`ARENA_V3_SPEC.md` § Visibility, `reports/arena_v3_visibility.md`). Red's MAP-Elites smoke vs random: visible bottom-20 mean margin −0.20, against −0.66 over all items (`runs/arena-v3/red/t2_qwen/aggregate.json`). Faint items still supply most of the low margins. |
| Regret / learnability (PAIRED, SFL, Absolute Zero style) | **untried** | No run rewards Red for items that some reference Blue catches and the current Blue misses, or for items where Blue is uncertain. `LIT_TEACHER_VS_ADVERSARY.md` names this as the published fix for exactly our pathology. |
| Diversity bonus | **tried** | R5 novelty term and archive entropy; R5 v2 template-overlap penalty and emptiest-cell targeting (running); arena v3 MAP-Elites cells (running). In R5, Red still narrowed to the first two menu examples, and frozen gym_only Red narrowed the same way (LEARNINGS 3m). |

### Axis 4. Red's information

| Cell | Status | Evidence |
|---|---|---|
| Text only | **tried** | All of S3–R5. |
| Image-aware | **running** | R5 v2 `red_image_frozen` vs `red_text_frozen`, 3 seeds (`configs/r5v2.json`, `runs/r5v2-2026-12-06/jobs/train2.json`). |
| Blue's scores / logits (black-box query access) | **running** | Arena v3 MAP-Elites fitness = −margin of the current Blue (`src/radarena/arena_v3/red_search.py`). |
| Blue's gradients (white-box) | **untried** | Edits are discrete text. A gradient-guided Red would need token-level attribution over the open Blue. Expensive to build and low priority. |

### Axis 5. Red's search

| Cell | Status | Evidence |
|---|---|---|
| LLM rewrites with memory | **tried** | Red v2 in R5 (`RED_V2.md`); R5 v2 adds thinking and visible rejection reasons (running). |
| Procedural grammar | **running** | Arena v3 T1 generator (`runs/arena-v3/pools/`). |
| MAP-Elites | **running** | Arena v3 T3: 181 elite cells, 64% admitted, against a random-search arm (`runs/arena-v3/red/t2_qwen/`). |
| Best-of-N against the current Blue | **running (as LLM-rewrite step)** | Arena v3 `rewrite` (`runs/arena-v3/red/rewrite/`). |
| RL (LoRA / GRPO on Red) | **untried** | Skipped as R5 in `REDESIGN_V2_FIRST_PRINCIPLES.md` §4 (sparse reward, reward hacking). |

### Axis 6. Population

| Cell | Status | Evidence |
|---|---|---|
| Single lineage | **tried** | S3, S3b, R5 (one seed each). R5 v2 adds 3 seeds (running). |
| Historical opponents (cross-play against old Reds) | **tried (small)** | S4: 4 Red checkpoints × 5 Blue checkpoints, 6 attacks per cell and no controls. The report itself calls it not evidence of competition (`reports/s4_crossplay.md`). |
| League / Nash averaging | **running** | Arena v3 T4 (`src/radarena/arena_v3/league.py`, `loop.py`). No `runs/arena-v3/league/` output yet. |

### Axis 7. Forgetting guards

| Cell | Status | Evidence |
|---|---|---|
| Replay of old attacks during training | **partial** | R5 kept a forgetting matrix, but it was measurement only, and "caught later" was mostly study 3043 again (LEARNINGS 3v #5). The gym replays the current block's failures. Arena v3 grows the pool (base + every admitted low-margin item), which amounts to full replay (running). |
| Replay of clean controls | **partial** | R5 scored controls for false alarms, and the seed exemplars include normals, but there is no training-time control replay in the prompt channel. Arena v3 base pool and W3 both contain true/blank/decoy items (running). |

### Axis 8. Rounds and compute per round

| Cell | Status | Evidence |
|---|---|---|
| 3 rounds × 5 episodes | **tried** | S3/S3b, $0.28–0.36 per lineage. |
| 4 rounds × 25 episodes (45–48 admitted per lineage, 7–18 per block) | **tried** | R5, $2.65–3.00 per lineage. |
| 3 rounds × 20, 3 seeds | **running** | R5 v2. |
| Many rounds with dense signal (hundreds of items per round) | **running** | Arena v3 plans 4–6 rounds over thousands of margin evaluations. |
| More than 6 rounds, or a compute-matched scaling curve | **untried** | |

### Axis 9. Blue's inference protocol during training

| Cell | Status | Evidence |
|---|---|---|
| Thinking chosen by the model (Gemini medium) | **tried** | R5: Blue thought on about 21% of verdicts, and 88/101 failure records had 0 reasoning tokens (LEARNINGS 3m, 3v). |
| Thinking forced on | **tried at eval only (Gemini)**, **running in training (Qwen)** | Forced thinking took catches from 8 to 23 of 30 but false alarms from 0 to 13 of 30, with study 3043 driving most of it (`reports/forced_thinking.md`). P13 on Qwen3.8-27B: thinking adds catches at no false-alarm cost (`reports/modal_thinking_prompts.md`). R5 v2 Blue thinking is on (running). |
| Thinking off, margin scoring | **running** | Arena v3, W3. |
| Per-sentence protocol | **tried at eval only**, **running as margin** | P1 (per-sentence region/seen/status) gave 23/30 catches with 0 reasoning tokens (`reports/forced_thinking.md`). Arena v3 scores per sentence by construction. A per-sentence verdict protocol has never been used inside a co-evolution loop. |

### Axis 10. Evaluation power

| Cell | Status | Evidence |
|---|---|---|
| Small held-out bank (S5: 61 cases / 20 studies, text-detectable) | **tried** | `reports/s5_heldout_eval.md`. |
| Eval v4: 34 attacks + 34 controls, 1 repeat, binary | **tried** | MDE about 0.20 paired. 13% repeat noise. R5 arms got no decoy or blank rows (`reports/eval_v4_baselines.md`). |
| Graded margin on a large frozen dev pool (323 items + 323 decoys; 133 visible) | **running** | Arena v3 `dev_frozen`. Paired MDE on accuracy is about 0.06 at n = 323. |
| Several repeats per item, or eval v4 rescored with margins for every open checkpoint | **untried** | |

### Axis 11. Admission and fairness constraints

| Cell | Status | Evidence |
|---|---|---|
| Text-only screen | **tried** | R5 (Gemini text-only Blue), eval v4 (text_only 0/102 catches), R5 v2 (Qwen3-4B, running), arena v3 (trigram `text_only_margin`, running). Caveat: on arena v3's grammar pool, a blank-image VLM head reaches CV AUC 0.90 (`runs/arena-v3/blue/eval.json`, head "text_only (blank-image VLM)"). The trigram screen leaves much of that pool text-solvable, so the decoy gap has to carry the image claim. |
| Decoy contrast (P4) | **tried** | R5 (14 `decoy_also_passes` rejections in arena_only), eval v4. |
| Independent reader / visibility | **running** | Arena v3 TorchXRayVision 512 px reader (`reports/arena_v3_visibility.md`). |
| Clinician check | **untried (packet built)** | `docs/final/S6_clinician_packet.md`, no answers yet. |

### Axis 12. Non-adaptive control (fixed bank vs adaptive Red)

| Cell | Status | Evidence |
|---|---|---|
| Prompt channel, fixed failure bank | **tried** | R5 `gym_only` (Red frozen, Blue learns only in the gym): 25/34 on eval v4, the same as arena_only and arena_gym. R5 v2 repeats it (running). |
| Replay of hard cases with Red frozen | **untried** | Q5 in `AUTONOMY_POLICY.md`, never run. Mostly covered by gym_only. |
| Weight channel, fixed bank | **running** | W3 LoRA. |
| Weight channel, adaptive vs matched fixed bank | **untried** | Nobody trains a LoRA round on items an adaptive Red found against that same LoRA and compares it with an equal number of fixed-bank items. This is the cell that separates adaptivity from data. |
| Head channel, adaptive vs matched fixed bank | **running (partly)** | Arena v3 adds Red's items to the base pool. The matched control (add the same number of random grammar items) is not in the loop as written; it is a config choice. |

### Axes we added

| Axis | Cells and status |
|---|---|
| 13. Red's family coverage | Free choice (S3: collapsed to laterality) **tried**. Family-assigned rotation (S3b: 30/30 compliance, no held-out score) **tried**. Emptiest-cell targeting (R5 v2) **running**. |
| 14. Study diversity | Reuse allowed (R5: study 3043 filled 13 slots per lineage, which explains most of the in-arena gap) **tried**. No-reuse selection (R5 v2) **running**. |
| 15. Red's opponent | Current Blue (R5) **tried**. Frozen Blue c0 (R5 v2 red_*_frozen; arena v3 `red_vs_c0`) **running**. A stronger reference Blue as the opponent (the regret setup) **untried**. |
| 16. Blue's base model | Gemini 3 Flash (S3–R5) **tried**. Qwen3.8-27B (R5 v2, arena v3) and Qwen3-VL-8B (W3) **running**. MedGemma 27B as a feature only (arena v3). |
| 17. Headroom | Blue c0 is already at 0.71 on eval v4, with the best baseline at 0.79. Not a design knob, but it bounds what any channel can show on eval v4. |

## 2. Untried cells most likely to flip the negative result

Ranked by expected information per dollar. Costs use measured rates: W3 m2 trained and scored in 3,087 s on an
A100-80GB (about $2.90); arena v3 T3 Red smoke cost $2.42 in score rows plus at most $0.71 GPU in 529 s. It is
about 13:00 PT, so 18:00 is about 5 hours away.

1. **Powered re-scoring of existing checkpoints (axis 10).** Score every open-model checkpoint we already have
   on arena v3 `dev_frozen` (323 true + 323 decoy, visible stratum reported separately) and on eval v4 with
   margins: R5 v2 c0 and c_last per lineage and seed, W3 base and m2, arena v3 c0/c1. Nothing is trained, but
   this decides whether any of today's runs can show a gain at all: the MDE drops from about 0.20 to about
   0.06. R5 v1's Gemini Blue can't be margin-scored (no logprobs), so it stays at eval v4 binary.
   **About $2–4 Modal, 1–1.5 h. Can finish by 18:00.**
2. **Learnability / regret reward for Red (axis 3), offline first.** The arena v3 score cache already holds
   margins from more than one Blue (Qwen and MedGemma features, c0/c1/c1both). Re-rank Red's candidates by
   regret (current Blue's margin ≤ 0 while a reference Blue or the visibility reader is confidently right) or
   by learnability (margin near 0, or variance across checkpoints). Feed the top K into one head refit and
   compare it with failure-only top K at equal K on `dev_frozen` visible items. Head fits run on CPU. This is
   the change the literature most strongly predicts will help.
   **About $0–1 offline (+$2–3 if a fresh Red search is run with the new fitness), 1–1.5 h. Can finish by
   18:00.** Caveat: the feature head's train CV AUC is already 0.97 ("both"), so a gain may show up only on
   the visible or held-out-family slice.
3. **Adaptive vs matched fixed data in the weight channel (axes 1 × 12).** Run arena v3's MAP-Elites Red with
   W3 m2's answer-letter margin as its fitness, train one more LoRA epoch on the admitted low-margin items,
   and train a twin LoRA on the same number of fixed-bank items. Score both on `dev_frozen` (true/decoy) and
   eval v4. This is the cleanest test of whether adaptivity matters once Blue can change its weights.
   **About $8–10 Modal (2 × about $3 training, about $2.5 Red search, about $1 scoring), about 3 h. Can finish
   by 18:00 only if launched by about 14:30 and the m2 adapter plugs into the scorer without new code;
   otherwise tomorrow.**
4. **Per-sentence verdict protocol inside the co-evolution loop (axis 9).** P1 got 23/30 catches with 0
   reasoning tokens at eval time, but no lineage has trained with it. Run one R5 v2 arena_only lineage plus its
   gym_only twin with the P1 per-sentence Blue signature, on one seed. This separates "the protocol fixes
   coverage" from "co-evolution adds anything once coverage is fixed".
   **About $5–8 Modal, 3–4 h (R5 v2 throughput). Unlikely by 18:00 unless started immediately; it shares the
   R5 v2 endpoint.**
5. **Rationale-supervised LoRA (axis 2).** Distil per-sentence region/seen/status traces (from the P1 and
   forced-thinking arms, training studies only) into a W3-style LoRA, and compare it with letter-only W3 on
   the same items. This tests whether the signal type, rather than the channel, is the bottleneck.
   **About $5–8 Modal, 3–4 h including trace building. Not by 18:00.**

Lower priority, listed so the coverage is complete: RL for Red (GRPO on a Red LoRA with margin reward; $15–25,
more than 6 h, high risk of reward hacking), a gradient-guided white-box Red (engineering-bound), full Blue
fine-tuning (over budget), and GEPA static prompt optimization (cheap, but it stays in the prompt channel
already shown to be flat).

## 3. What the matrix says about "did we try everything?"

No. The completed runs cover one cell on most axes: prompt memory, binary signal, failure reward, text-only LLM
Red, single lineage, an under-powered eval. Each of today's three runs moves one or two axes: R5 v2 the model,
Red's information, seeds and dedup; W3 the update channel with fixed data; arena v3 the signal, search,
visibility and league. None of them, and nothing completed, tests a learnability or regret reward, adaptive
versus matched fixed data in a weight channel, or rationale supervision. So the negative result should be
reported as scoped in §0. Items 1–2 above are cheap enough to run before 18:00 and would either extend the
negative result to the graded/head setting or overturn it.
