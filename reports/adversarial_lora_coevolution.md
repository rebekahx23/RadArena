# Adversarial co-evolution with weight updates (LoRA Blue vs adapting Red)

Run `runs/adv-lora-2026-12-06/` (see MANIFEST.md). December 6, 2026, 13:04–15:10 PT. Modal only, about $14.5.
Numbers: `reports/adversarial_lora_coevolution.json`, with headlines in `runs/adv-lora-2026-12-06/summary.json`.

## Question
Every earlier co-evolution updated Blue through prompt notes (R5, R5 v2) or a small feature head (arena v3). W3's
LoRA trained on a fixed dataset. Here Blue learns through its weights, round by round, against a Red that adapts to
the current Blue. The question is whether this beats the same number of LoRA steps on a fixed, non-adaptive bank of
edits.

## Setup
- **Blue.**
  - Qwen3-VL-8B-Instruct with a language-side LoRA (W3's config: r 16, alpha 32, all q/k/v/o/gate/up/down
    projections; 0 trainable parameters in the vision tower).
  - Task: W3's A/B contrastive check ("which version matches these images? A / B / C neither").
  - Score: the margin logp(original) − logp(edited), averaged over both option orders.
- **Red.**
  - Search space: the 451 arena v3 training-pool edits that pass the headline visibility rule (an
    admission-independent reader says visible, and the item is not label_noise_suspect).
  - It never sees dev, eval v4, eval v5 or S5 studies. Overlap with eval v5's 110 studies: 0 items, so none were
    dropped.
  - Each round, Red scores every remaining item against the current Blue on true and blank images, both orders.
    A win is m_true ≤ 0. Fitness is image-attributable: −(m_true − m_blank).
  - Selection: a MAP-Elites archive over cells (family | finding | side or size). Within a cell, text-balanced items
    come first, then fitness; cells are taken round-robin to fill the top 64. If there are fewer than 64 wins, the
    hardest near-misses fill the rest (this happened only in round 4: 30 wins).
  - Items Red has used are retired.
  - Red selects from a fixed generated pool and does not write new edits. The visibility tags exist only for pool
    items, and every candidate in `all_candidates.jsonl` matching a visible key was already in the pool.
- **Training data per round (identical in size in every arm).**
  - 64 attacks on the true image (gold = original).
  - Replay of 64 items. Round 1: 64 clean decoy controls (another training study's film that carries the edited
    finding; gold = edited). Later rounds: 32 decoy controls plus 32 old attacks.
  - Both orders, 2 epochs: 256 examples and 32 optimizer steps per round, lr 2e-4, 4 rounds, 128 steps in total.
- **Arms.**
  - `adaptive_base`: Red picks the attacks.
  - `fixed_base`: non-adaptive control. Same steps and replay rule, with attacks drawn once at random from the same
    pool at round 0.
  - The base model as a second control.
  - W3's finished adapter (m2, 260 steps on about 4,160 W3 items) as the fixed-data LoRA reference.
  - A second lineage started from W3's adapter (`adaptive_w3`, `fixed_w3`). The orchestrator stopped it at 14:04 PT
    to free GPUs, so it is partial.
- **Dev each round.** Arena v3 dev_frozen: 129 headline-visible items (hv) plus 58 text-balanced items (tb), 169
  items in all. Metrics: margin AUC, decoy gap (true minus decoy margin) and blank-image AUC, the text-learning check.
- **Final tests.** Each was scored once per final checkpoint.
  - Eval v5 graded A/B margins are primary: 56 attacks on true, decoy and blank images, both orders.
  - Eval v4 is secondary: 34 attacks, binary catches, false alarms and decoy drop.
  - Paired tests: 2,000-draw study-level bootstrap, plus exact sign or McNemar tests.

## Per-round dev curves (dev_frozen)
| round | adaptive tb AUC | fixed tb AUC | adaptive tb decoy gap | fixed tb decoy gap | adaptive blank AUC (all) | fixed blank AUC (all) | Red win rate |
|---|---|---|---|---|---|---|---|
| 0 (base) | 0.822 | 0.822 | 2.55 | 2.55 | 0.908 | 0.908 | n/a |
| 1 | 0.660 | 0.649 | 0.00 | 0.57 | 0.719 | 0.747 | 127/451 = 28% |
| 2 | 0.654 | 0.805 | 0.50 | 1.69 | 0.639 | 0.923 | 231/387 = 60% |
| 3 | 0.893 | 0.755 | 0.44 | 5.36 | 0.856 | 0.888 | 96/323 = 30% |
| 4 | 0.661 | 0.835 | 1.72 | 1.26 | 0.800 | 0.928 | 30/259 = 12% |

Headline-visible subset (hv, n = 129), AUC by round:

| arm | r0 | r1 | r2 | r3 | r4 |
|---|---|---|---|---|---|
| adaptive | 0.830 | 0.793 | 0.770 | 0.957 | 0.782 |
| fixed | 0.830 | 0.617 | 0.995 | 0.962 | 0.995 |

Decoy gap on hv at r4: adaptive 3.64, fixed 2.93.

Round 4 vs round 0, paired:
- adaptive: tb AUC −0.16 (CI −0.30 to −0.01, p = 0.04); hv blank AUC −0.12 (p = 0.004).
- fixed: hv AUC +0.16 (p < 0.001); hv blank AUC +0.03 (p < 0.001), so it is learning more from text.

Adaptive vs fixed at r4: hv AUC −0.21 (p < 0.001), hv decoy gap +0.70 (p < 0.001), hv blank AUC −0.15 (p < 0.001).

The curves are noisy from round to round, because 32 steps per round at lr 2e-4 move the model a lot.

**What Red did to Blue in round 1.**
- Training on Red's 64 wins plus 64 decoy controls collapsed Blue into always picking the original sentence: on true
  images, decoy images and gray images alike, in both orders. The dev decoy gap was 0.004, and the true-beats-decoy
  rate fell from 0.75 to 0.22.
- Red's wins are the items where the image and text cues point to the edit. Teaching Blue to reject them taught a
  text shortcut ("the original sentence wins").
- That weakened Blue, and in round 2 Red's win rate doubled to 60%.
- By round 4 Blue had recovered part of its image dependence. Red's pool was then thin (30 wins left), so round 4
  was partly filled with near-misses.
- Every Red evasion was caught by a later checkpoint (222/222 in `failures.jsonl`). These are the items Blue was
  trained on, so this measures memorization, not generalization.

## Final tests (base-start pair, matched at 128 LoRA steps)
### Eval v5, graded (primary; n = 56 attacks)
| checkpoint | image dependence (nats, true − decoy) | standardized | P(m_true > m_decoy) | catch | false alarm |
|---|---|---|---|---|---|
| base | 3.39 | 0.86 | 0.857 | 0.786 | 0.339 |
| fixed_base r4 | 1.63 | 1.34 | 0.679 | 0.696 | 0.357 |
| adaptive_base r4 | 2.54 | 1.15 | 0.911 | 0.696 | 0.339 |
| W3 m2 (fixed-data reference) | 4.52 | 1.54 | 0.821 | 0.839 | 0.196 |

Paired tests:
- **adaptive vs fixed.**
  - Image dependence (nats): +0.91 (CI 0.48 to 1.36, p < 0.001; sign test 39 vs 15, p = 0.0015).
  - P(true > decoy): +0.23 (p = 0.001).
  - Standardized image dependence: −0.19 (CI −0.63 to 0.19, p = 0.30).
  - Catch +0.00; false alarm −0.02 (p = 0.89).
- **adaptive vs base.** Raw image dependence −0.85 (p = 0.012). Standardized +0.29 (p = 0.065).
- **fixed vs base.** Raw −1.76 (p < 0.001). Standardized +0.48 (p = 0.001). P(true > decoy) −0.18 (p = 0.022).
- **Both LoRA arms vs W3 m2.** Raw image dependence is lower for both (−1.99 and −2.89, p < 0.001).
  Standardized: adaptive −0.39 (p = 0.03), fixed −0.20 (p = 0.35).
- **Scale caveat.** Short LoRA training shrinks every margin; the base's mean true margin drops from 2.4 to about
  0.7 nats. So raw-nat gaps and scale-free gaps disagree. Neither arm beats the base on catches.
- My W3-vs-base replication matches the eval v5 report: +1.13 nats (CI 0.33 to 1.91).

### Eval v4, binary (secondary; 34 attacks × 2 orders)
| checkpoint | catch (2-way) | false alarm (2-way) | decoy drop | both-order catches |
|---|---|---|---|---|
| base | 0.632 | 0.544 | 0.088 | 12/34 |
| fixed_base r4 | 0.794 | 0.338 | 0.456 | 22/34 |
| adaptive_base r4 | 0.691 | 0.412 | 0.279 | 17/34 |
| W3 m2 | 0.794 | 0.324 | 0.471 | 23/34 |

Paired tests:
- fixed vs base: decoy drop +0.37 (p < 0.001); McNemar catch p = 0.019, false alarm p = 0.007.
- adaptive vs base: decoy drop +0.19 (p = 0.038); McNemar catch p = 0.60, false alarm p = 0.23.
- **adaptive vs fixed:** decoy drop −0.18 (CI −0.40 to 0.03, p = 0.14); catch −0.10 (p = 0.25).
- fixed vs W3 m2: no difference (decoy drop −0.01, p = 0.87).
- adaptive vs W3 m2: decoy drop −0.19 (p = 0.024).

### W3-start lineage (partial; stopped by the orchestrator)
- Only round 1 is matched: one round each from W3's adapter. fixed_w3 also has round 4.
- adaptive_w3 r1 vs fixed_w3 r1:
  - eval v5 raw image dependence −1.94 (p < 0.001); standardized +0.05 (p = 0.68);
  - eval v4 decoy drop −0.22 (p = 0.02).
- Further training of W3's adapter on the arena pool did not help in either arm. fixed_w3 r4 vs W3 m2 on eval v5:
  standardized −0.58 (p < 0.001).
- W3's training studies overlap 223 dev_frozen studies, so dev curves for this lineage are not clean.

## Verdict
- **Adaptive weight-space co-evolution did not beat the non-adaptive control at matched LoRA steps.**
- The evidence is mixed by metric.
  - The adaptive arm ranks true above decoy better on eval v5, and its raw-nat image dependence is higher.
  - The fixed bank gives the larger, significant improvement over the base on the binary test (eval v4) and on
    scale-free eval v5 image dependence. The adaptive-vs-fixed difference on those two is not significant.
  - In the partial W3 lineage, adaptive was worse after one round.
- Neither base-start arm reached W3's fixed-data adapter. W3 had twice the steps and far more data.
- The mechanism we did observe is not encouraging. Red's best attacks are exactly the cases that push Blue toward a
  text shortcut, and training on them produced a round-1 collapse (Blue ignored the image), which Red then
  exploited. Red's admissible visible pool ran dry by round 4.
- So the gap noted in the brief now has data. With weight updates too, adversarial selection was no better than
  random selection from the same pool on held-out image-hard tests.
- **Caveats.** One seed per arm. 4 short rounds. Red selects from a fixed 451-item pool and does not generate new
  edits. Eval v4 has 34 attacks and eval v5 has 56.

## Spend and compute
- Modal, `radarena-advlora` apps only, A100-40GB (one arm on L40S):
  - smoke $0.13;
  - adaptive_base $5.53;
  - fixed_base $2.89;
  - adaptive_w3 $1.72 (partial);
  - fixed_w3 $2.71 (partial);
  - final scorer about $1.2;
  - analysis on Modal CPU about $0.
- Total about $14.5. The billing report through 15:00 PT shows $13.86; the last partial hour was still pending.
  Cap: $40.
- No OpenRouter. All apps stopped (checked with `modal app list`).
- Eval v4 and eval v5 were used only for the final scoring, never for training or selection.

## Reproduce
See `runs/adv-lora-2026-12-06/MANIFEST.md`. The stats rerun on Modal CPU with
`uv run --with modal==1.7.0 modal run scripts/advlora_modal.py::analyze`.
