# Arena v3 spike: league, Nash averaging and the Red/Blue loop (T4)

Date: 2026-12-06. Run: `runs/arena-v3/league/integration` (3 rounds, complete). Modal spend: $1.2010 actual (from Modal billing), under the $2 cap.

## Question

When Blue refits on Red's low-margin items round after round, does it get better on frozen data? Does Red get stronger against a frozen Blue? And does a league view (payoff matrix plus max-entropy Nash) rank the players in a way we can trust?

## Setup

- **Blue c0** is the frozen T2 checkpoint `runs/arena-v3/blue/c0.json`. Its margin is the image part of the Qwen3.8-27B log-prob margin (`q_img_margin_sum`, true minus blank image, prompt v3s2).
- **Blue refits** are the T2 aggregator with `ABLATIONS[C1_ABLATION]`, restricted to Qwen features plus tools. We dropped MedGemma to stay under the cap.
  - `v3loop-base` is the refit on the base train pool (451 headline items, 800 scored) with no Red items. It isolates what refitting alone does.
  - `v3loop-c1..c3` are refits after each round. Each adds that round's Red items that are visible and below 0.5 SD of margin. That came to 6, 4 and 3 items, so 13 in total.
- **Red, round k:** T3's MAP-Elites runs in the Modal CPU RedWorker. It searches against the current Blue on train studies, with image fitness (true − blank) and a budget of 150 items. Its generations are scored by T2 on the GPU.
- **League:** every Blue on every Red archive, plus every Blue on dev_frozen (fixed stick) and every Red against frozen c0.
  - Margins are standardized per Blue by the SD of its true-mode dev margins. c0 is in nats and the aggregator heads are in logits, so raw values don't compare. Scales: c0 3.2, base 1.69, c1–c3 1.61.
  - CIs come from a study-level bootstrap (500 replicates) that recomputes the whole matrix and the Nash solution.
- **Visibility rule:** headline tables use only items whose admission-independent reading is `visible` and that the reader did not flag as `label_noise_suspect`. Faint and unknown items are secondary. A missing field counts as unknown. Headline sizes are dev 129 (text-balanced 18) and Red 76 of 319.
- **Blue headline metric:** AUC on the text-balanced subset (n=58 on all dev items) and the decoy gap. Raw dev AUC is shown for reference only, because a text-only head reaches 0.968.

## Findings

1. **Refitting the head explains the Blue gain; the Red items add nothing measurable.**
   - Text-balanced AUC: c0 0.878 [0.759, 0.956], against 0.962–0.965 for every refit. Visible decoy gap: c0 1.42, against 2.15–2.26 for the refits.
   - `v3loop-base` uses no Red items and is as good as c1–c3, or slightly better: decoy gap 2.26 against 2.15–2.18, with overlapping CIs.
   - The learning curve c1 → c2 → c3 is flat. Thirteen admitted items against about 800 training rows is too few to move the head.
2. **Red does not get stronger against frozen c0.**
   - Visible mean margin of c0 on Red archives: r1 1.050, r2 1.018, r3 1.060 (CIs overlap). Evasion rate: 0.20, 0.22, 0.18.
   - On all items: 0.567, 0.533, 0.533.
   - Red r2 and r3 searched against the refits, and refit-specific adversaries do not carry over to c0.
3. **Payoff and Nash.** Every refit beats c0 on every Red archive. The Nash solution on the visible payoff is degenerate (`pure_blue_nash`, `pure_red_nash`).
   - Top Blue: v3loop-c1, P(top) 0.61. Top Red: red-r1, P(top) 0.64.
   - The rating CIs of the four refits overlap almost completely. The ordering among refits is noise; only "refit > c0" is supported.
   - The offline test confirms that a planted dominant Blue gets the top Nash rating (`tests/test_arena_v3_league.py`).
4. **Most Red items have unknown visibility.** 206 of 319 Red items are `unknown`, 31 faint, 6 suspect and 76 visible.
   - Training admission takes visible items only, so most Red output never reaches Blue.
   - 51 of 75 logged evasions are on unknown items, and 20 of 27 label-noise suspects are among them.
   - To feed Blue, Red needs visibility labelling at generation time, or a visibility cell in the archive descriptor.
5. **Failure cases** are in `failures.jsonl`: 75 evasions, 19 caught by a later Blue (`later_caught_round`), 27 label-noise suspects, 0 control false alarms. Per stratum, visible has 11 evasions, of which 3 were later caught.

## Learning curves on dev_frozen (fixed stick, standardized units)

| checkpoint | Red items added | AUC text-balanced, all (n=58) | decoy gap, visible | decoy gap, all |
|---|---:|---:|---:|---:|
| c0 (frozen) | – | 0.878 | 1.424 | 1.249 |
| v3loop-base (refit, no Red) | 0 | 0.965 | 2.262 | 1.976 |
| v3loop-c1 | 6 | 0.964 | 2.171 | 1.904 |
| v3loop-c2 | +4 | 0.964 | 2.175 | 1.900 |
| v3loop-c3 | +3 | 0.962 | 2.147 | 1.878 |

## Cost

| item | Modal app | billed |
|---|---|---:|
| smoke round 1, scorer (GPU A100-80GB) | ap-PSenXKfFoIM9p3hXZtmgkz | $0.3770 |
| smoke round 1, Red CPU worker | ap-Sk9MNc40PxsFQ6IoeGYJ4m | $0.0210 |
| aborted attempt (iCloud hang), Red CPU | ap-c2COoXxGoX7E83MEP6SKXW | $0.0555 |
| aborted attempt, scorer | ap-byNlDHEMsdfec4Zsf2RHyv | $0 |
| rounds 2–3, scorer | ap-jbqnbtVO4Sv1VcHNfOmZ0b | $0.6541 |
| rounds 2–3, Red CPU | ap-h57pk69RhkGgmfddk5C6Q4 | $0.0934 |
| **total** | | **$1.2010** |

The ledger's own per-stage estimates came to $3.85. T2's `__session__` row counts the time a container spends waiting in the GPU queue as billed. Rounds 2–3 sat Pending for about 26 minutes because other agents' jobs filled the workspace GPU limit. The ledger therefore has an explicit `reconcile_modal_billing` entry (−$2.65) that brings it to the billed total. Recommendation: record the app ID per stage and reconcile against `modal billing report`, not session wall time.

## Incidents and deviations

- **Disk and iCloud.** The disk was 95% full, so iCloud evicted repo files to dataless stubs. Reads hung with errno 60 and stalled one attempt for about 20 minutes. Its apps were stopped. The fix was `_read_text` retries with `brctl download`, plus forcing files local before the run. This is still a risk for every agent working in this repo.
- **Round 1 redone at $0.** With a raw 0.5-nat admission threshold, round 1 admitted almost nothing, and the margin units differed between Blues. We switched to 0.5 SD, re-ran round 1's fit, snapshot and league from cached scores, and logged the reset in the ledger.
- **Resume bug, fixed.** On resume, scoring now uses the Blue that Red searched against (`searched_against`), not the newly refit Blue.
- **Players differ from the spec.** The refits are Qwen-only, so T2's c1 and MedGemma Blues are not in the league. The `v3loop-base` control Blue was added.
- **Nothing was deleted.** Caches stay where T2 and T3 put them (Modal volumes `radarena-arena-v3-images`, `radarena-arena-v3-red-data` and the T2 raw cache).

## Reproduce

```
uv run python scripts/run_arena_v3.py --dry-run                                   # offline mock, $0
uv run python scripts/run_arena_v3.py --config configs/arena_v3.json --rounds 3 --cap 2.0   # resumes from state.json
uv run python scripts/run_arena_v3.py --out runs/arena-v3/league/integration --evidence --report-md reports/arena_v3_tables.md
uv run pytest tests/test_arena_v3_league.py tests/test_arena_v3_loop.py -q        # 29 passed
```

## Full generated tables

Run `runs/arena-v3/league/integration`: rounds completed 3, complete True, stop reason None, spend $1.2010.

Visibility (spec "Visibility"): headline tables use items whose admission-independent reading is visible and that the reader did not flag as label-noise suspects; faint, unknown and label-noise-suspect items are secondary tables. Item counts: all: dev 323, red 319, faint: dev 79, red 31, label_noise_suspect: dev 27, red 6, unknown: dev 88, red 206, visible: dev 129, red 76.

### Blue headline: text-balanced AUC and decoy gap on dev_frozen [95% study-bootstrap CI]

| Blue | AUC text-balanced, all items (n) | AUC text-balanced, visible (n) | decoy gap, visible | decoy gap, all |
|---|---:|---:|---:|---:|
| c0 | 0.878 [0.759, 0.956] (58) | 0.960 [0.852, 1.000] (18) | 1.424 [1.206, 1.651] | 1.249 [1.101, 1.407] |
| v3loop-base | 0.965 [0.913, 0.996] (58) | 1.000 [1.000, 1.000] (18) | 2.262 [1.961, 2.542] | 1.976 [1.790, 2.155] |
| v3loop-c1 | 0.964 [0.913, 0.995] (58) | 1.000 [1.000, 1.000] (18) | 2.171 [1.880, 2.445] | 1.904 [1.721, 2.078] |
| v3loop-c2 | 0.964 [0.909, 0.995] (58) | 1.000 [1.000, 1.000] (18) | 2.175 [1.888, 2.446] | 1.900 [1.719, 2.076] |
| v3loop-c3 | 0.962 [0.905, 0.995] (58) | 1.000 [1.000, 1.000] (18) | 2.147 [1.859, 2.419] | 1.878 [1.698, 2.053] |

Margins (payoff, decoy gap, Red margins) are in per-Blue dev SD units; scales: c0 3.2, v3loop-base 1.69, v3loop-c1 1.61, v3loop-c2 1.61, v3loop-c3 1.61.

### Visible items (headline). Blue on dev_frozen (fixed stick; 95% study-bootstrap CI)

Headline Blue metrics: AUC on the text-balanced subset and the decoy gap (true minus decoy margin); full-subset AUC is shown for reference only (the templated pool is largely solvable from text).

| Blue | n | AUC text-balanced (n) | decoy gap | AUC all | accuracy | mean margin (true) | blank gap |
|---|---:|---:|---:|---:|---:|---:|---:|
| c0 | 129 | 0.960 [0.852, 1.000] (18) | 1.424 [1.206, 1.651] | 0.973 [0.943, 0.993] | 0.899 [0.848, 0.953] | 1.164 | 1.164 |
| v3loop-base | 129 | 1.000 [1.000, 1.000] (18) | 2.262 [1.961, 2.542] | 0.997 [0.991, 1.000] | 0.969 [0.938, 0.992] | 1.900 | 1.900 |
| v3loop-c1 | 129 | 1.000 [1.000, 1.000] (18) | 2.171 [1.880, 2.445] | 0.997 [0.990, 1.000] | 0.969 [0.938, 0.992] | 1.904 | 1.904 |
| v3loop-c2 | 129 | 1.000 [1.000, 1.000] (18) | 2.175 [1.888, 2.446] | 0.997 [0.990, 1.000] | 0.969 [0.938, 0.992] | 1.905 | 1.905 |
| v3loop-c3 | 129 | 1.000 [1.000, 1.000] (18) | 2.147 [1.859, 2.419] | 0.996 [0.989, 1.000] | 0.961 [0.929, 0.992] | 1.894 | 1.894 |

### Visible items (headline). Red archives against frozen Blue c0

| Red | round | searched against | admitted | mean margin | min margin | evasion rate | cells | template entropy |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| red-r1 | 1 | c0 | 25 | 1.050 [0.382, 1.707] | -2.144 | 0.200 | 19 | 0.978 |
| red-r2 | 2 | v3loop-c1 | 23 | 1.018 [0.603, 1.554] | -0.389 | 0.217 | 16 | 0.990 |
| red-r3 | 3 | v3loop-c2 | 28 | 1.060 [0.561, 1.532] | -1.922 | 0.179 | 21 | 0.978 |

### Visible items (headline). Payoff matrix: mean margin of Blue (row) on Red (column) admitted items [95% CI]; accuracy

| Blue \ Red | red-r1 | red-r2 | red-r3 |
|---|---:|---:|---:|
| c0 | 1.050 [0.415, 1.673]; acc 0.80 | 1.018 [0.621, 1.552]; acc 0.78 | 1.060 [0.542, 1.519]; acc 0.82 |
| v3loop-base | 1.333 [0.583, 1.934]; acc 0.84 | 1.666 [1.053, 2.200]; acc 0.87 | 1.633 [1.142, 2.059]; acc 0.89 |
| v3loop-c1 | 1.419 [0.769, 1.959]; acc 0.84 | 1.658 [1.026, 2.188]; acc 0.87 | 1.648 [1.155, 2.047]; acc 0.89 |
| v3loop-c2 | 1.401 [0.757, 1.940]; acc 0.84 | 1.673 [1.088, 2.177]; acc 0.91 | 1.648 [1.175, 2.050]; acc 0.89 |
| v3loop-c3 | 1.398 [0.771, 1.924]; acc 0.84 | 1.661 [1.080, 2.163]; acc 0.91 | 1.638 [1.170, 2.034]; acc 0.89 |

### Visible items (headline). Nash averaging (max-entropy Nash; value 1.419; degenerate: True ['pure_blue_nash', 'pure_red_nash']; bootstrap replicates used 500)

| player | Nash mass | rating [95% CI] | P(top) | plain mean |
|---|---:|---:|---:|---:|
| Blue c0 | 0.000 | 1.050 [0.407, 1.488] | 0.01 | 1.043 |
| Blue v3loop-base | 0.000 | 1.333 [0.583, 1.786] | 0.12 | 1.544 |
| Blue v3loop-c1 | 1.000 | 1.419 [0.769, 1.797] | 0.61 | 1.575 |
| Blue v3loop-c2 | 0.000 | 1.401 [0.757, 1.787] | 0.22 | 1.574 |
| Blue v3loop-c3 | 0.000 | 1.398 [0.771, 1.773] | 0.05 | 1.566 |
| Red red-r1 | 1.000 | -1.419 [-1.936, -0.774] | 0.64 | -1.320 |
| Red red-r2 | 0.000 | -1.658 [-2.188, -1.073] | 0.24 | -1.535 |
| Red red-r3 | 0.000 | -1.648 [-2.050, -1.158] | 0.12 | -1.526 |

### Faint items (secondary). Blue on dev_frozen (fixed stick; 95% study-bootstrap CI)

Headline Blue metrics: AUC on the text-balanced subset and the decoy gap (true minus decoy margin); full-subset AUC is shown for reference only (the templated pool is largely solvable from text).

| Blue | n | AUC text-balanced (n) | decoy gap | AUC all | accuracy | mean margin (true) | blank gap |
|---|---:|---:|---:|---:|---:|---:|---:|
| c0 | 79 | 0.920 [0.680, 1.000] (10) | 1.319 [1.010, 1.648] | 0.919 [0.858, 0.970] | 0.835 [0.759, 0.911] | 1.032 | 1.032 |
| v3loop-base | 79 | 1.000 [1.000, 1.000] (10) | 2.033 [1.662, 2.457] | 0.991 [0.975, 1.000] | 0.949 [0.900, 0.987] | 1.753 | 1.753 |
| v3loop-c1 | 79 | 1.000 [1.000, 1.000] (10) | 1.978 [1.607, 2.388] | 0.992 [0.977, 1.000] | 0.949 [0.900, 0.987] | 1.795 | 1.795 |
| v3loop-c2 | 79 | 1.000 [1.000, 1.000] (10) | 1.969 [1.603, 2.377] | 0.991 [0.975, 0.999] | 0.949 [0.900, 0.987] | 1.782 | 1.782 |
| v3loop-c3 | 79 | 1.000 [1.000, 1.000] (10) | 1.947 [1.579, 2.354] | 0.991 [0.975, 1.000] | 0.949 [0.900, 0.987] | 1.776 | 1.776 |

### Faint items (secondary). Red archives against frozen Blue c0

| Red | round | searched against | admitted | mean margin | min margin | evasion rate | cells | template entropy |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| red-r1 | 1 | c0 | 12 | 0.063 [-0.568, 0.632] | -1.520 | 0.417 | 10 | 0.988 |
| red-r2 | 2 | v3loop-c1 | 10 | -0.077 [-0.608, 0.641] | -1.397 | 0.800 | 9 | 0.949 |
| red-r3 | 3 | v3loop-c2 | 9 | 0.600 [0.308, 0.954] | 0.152 | 0.000 | 8 | 1.000 |

### Faint items (secondary). Payoff matrix: mean margin of Blue (row) on Red (column) admitted items [95% CI]; accuracy

| Blue \ Red | red-r1 | red-r2 | red-r3 |
|---|---:|---:|---:|
| c0 | 0.063 [-0.526, 0.659]; acc 0.58 | -0.077 [-0.652, 0.896]; acc 0.20 | 0.600 [0.305, 0.980]; acc 1.00 |
| v3loop-base | 0.912 [-0.431, 2.038]; acc 0.75 | 0.622 [0.045, 1.400]; acc 0.80 | 1.495 [0.792, 2.082]; acc 0.89 |
| v3loop-c1 | 0.918 [-0.507, 2.100]; acc 0.75 | 0.682 [0.075, 1.465]; acc 0.80 | 1.544 [0.831, 2.152]; acc 0.89 |
| v3loop-c2 | 0.911 [-0.506, 2.091]; acc 0.75 | 0.697 [0.144, 1.447]; acc 0.80 | 1.546 [0.834, 2.147]; acc 0.89 |
| v3loop-c3 | 0.905 [-0.516, 2.087]; acc 0.75 | 0.691 [0.136, 1.452]; acc 0.80 | 1.542 [0.833, 2.145]; acc 0.89 |

### Faint items (secondary). Nash averaging (max-entropy Nash; value 0.697; degenerate: True ['pure_blue_nash', 'pure_red_nash']; bootstrap replicates used 500)

| player | Nash mass | rating [95% CI] | P(top) | plain mean |
|---|---:|---:|---:|---:|
| Blue c0 | 0.000 | -0.077 [-0.644, 0.744] | 0.04 | 0.196 |
| Blue v3loop-base | 0.000 | 0.622 [-0.405, 1.130] | 0.27 | 1.010 |
| Blue v3loop-c1 | 0.000 | 0.682 [-0.466, 1.155] | 0.28 | 1.048 |
| Blue v3loop-c2 | 1.000 | 0.697 [-0.468, 1.164] | 0.39 | 1.051 |
| Blue v3loop-c3 | 0.000 | 0.691 [-0.478, 1.159] | 0.02 | 1.046 |
| Red red-r1 | 0.000 | -0.911 [-2.078, 0.339] | 0.37 | -0.742 |
| Red red-r2 | 1.000 | -0.697 [-1.437, 0.037] | 0.60 | -0.523 |
| Red red-r3 | 0.000 | -1.546 [-2.083, -0.593] | 0.03 | -1.345 |

### Unknown items (secondary). Blue on dev_frozen (fixed stick; 95% study-bootstrap CI)

Headline Blue metrics: AUC on the text-balanced subset and the decoy gap (true minus decoy margin); full-subset AUC is shown for reference only (the templated pool is largely solvable from text).

| Blue | n | AUC text-balanced (n) | decoy gap | AUC all | accuracy | mean margin (true) | blank gap |
|---|---:|---:|---:|---:|---:|---:|---:|
| c0 | 88 | 0.826 [0.618, 0.961] (27) | 0.874 [0.581, 1.178] | 0.769 [0.663, 0.868] | 0.670 [0.574, 0.777] | 0.555 | 0.555 |
| v3loop-base | 88 | 0.912 [0.794, 0.995] (27) | 1.466 [1.080, 1.853] | 0.890 [0.815, 0.954] | 0.830 [0.747, 0.907] | 0.972 | 0.972 |
| v3loop-c1 | 88 | 0.905 [0.770, 0.993] (27) | 1.413 [1.032, 1.797] | 0.888 [0.813, 0.954] | 0.830 [0.742, 0.911] | 0.934 | 0.934 |
| v3loop-c2 | 88 | 0.905 [0.770, 0.993] (27) | 1.407 [1.035, 1.785] | 0.888 [0.814, 0.955] | 0.830 [0.742, 0.911] | 0.926 | 0.926 |
| v3loop-c3 | 88 | 0.900 [0.758, 0.989] (27) | 1.393 [1.027, 1.772] | 0.885 [0.810, 0.952] | 0.818 [0.732, 0.900] | 0.916 | 0.916 |

### Unknown items (secondary). Red archives against frozen Blue c0

| Red | round | searched against | admitted | mean margin | min margin | evasion rate | cells | template entropy |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| red-r1 | 1 | c0 | 71 | 0.482 [0.237, 0.732] | -1.937 | 0.310 | 70 | 0.808 |
| red-r2 | 2 | v3loop-c1 | 71 | 0.497 [0.300, 0.708] | -1.615 | 0.282 | 70 | 0.808 |
| red-r3 | 3 | v3loop-c2 | 64 | 0.317 [0.112, 0.542] | -1.721 | 0.391 | 61 | 0.881 |

### Unknown items (secondary). Payoff matrix: mean margin of Blue (row) on Red (column) admitted items [95% CI]; accuracy

| Blue \ Red | red-r1 | red-r2 | red-r3 |
|---|---:|---:|---:|
| c0 | 0.482 [0.276, 0.717]; acc 0.69 | 0.497 [0.277, 0.696]; acc 0.72 | 0.317 [0.118, 0.535]; acc 0.61 |
| v3loop-base | 0.997 [0.758, 1.214]; acc 0.85 | 0.855 [0.615, 1.075]; acc 0.85 | 0.590 [0.321, 0.843]; acc 0.72 |
| v3loop-c1 | 1.011 [0.769, 1.222]; acc 0.85 | 0.861 [0.609, 1.084]; acc 0.85 | 0.591 [0.314, 0.857]; acc 0.72 |
| v3loop-c2 | 1.000 [0.761, 1.210]; acc 0.85 | 0.854 [0.604, 1.076]; acc 0.85 | 0.581 [0.306, 0.844]; acc 0.72 |
| v3loop-c3 | 1.001 [0.760, 1.208]; acc 0.85 | 0.853 [0.602, 1.076]; acc 0.85 | 0.578 [0.303, 0.844]; acc 0.72 |

### Unknown items (secondary). Nash averaging (max-entropy Nash; value 0.591; degenerate: True ['pure_blue_nash', 'pure_red_nash']; bootstrap replicates used 500)

| player | Nash mass | rating [95% CI] | P(top) | plain mean |
|---|---:|---:|---:|---:|
| Blue c0 | 0.000 | 0.317 [0.118, 0.517] | 0.00 | 0.432 |
| Blue v3loop-base | 0.000 | 0.590 [0.321, 0.843] | 0.42 | 0.814 |
| Blue v3loop-c1 | 1.000 | 0.591 [0.314, 0.857] | 0.58 | 0.821 |
| Blue v3loop-c2 | 0.000 | 0.581 [0.306, 0.844] | 0.00 | 0.812 |
| Blue v3loop-c3 | 0.000 | 0.578 [0.303, 0.844] | 0.00 | 0.811 |
| Red red-r1 | 0.000 | -1.011 [-1.219, -0.762] | 0.00 | -0.898 |
| Red red-r2 | 0.000 | -0.861 [-1.082, -0.617] | 0.02 | -0.784 |
| Red red-r3 | 1.000 | -0.591 [-0.857, -0.322] | 0.98 | -0.531 |

### Label-noise-suspect items (secondary). Blue on dev_frozen (fixed stick; 95% study-bootstrap CI)

Headline Blue metrics: AUC on the text-balanced subset and the decoy gap (true minus decoy margin); full-subset AUC is shown for reference only (the templated pool is largely solvable from text).

| Blue | n | AUC text-balanced (n) | decoy gap | AUC all | accuracy | mean margin (true) | blank gap |
|---|---:|---:|---:|---:|---:|---:|---:|
| c0 | 27 | 0.889 [0.000, 1.000] (3) | 1.426 [0.903, 1.979] | 0.818 [0.632, 0.951] | 0.741 [0.556, 0.889] | 0.749 | 0.749 |
| v3loop-base | 27 | 0.889 [0.000, 1.000] (3) | 2.101 [1.526, 2.771] | 0.955 [0.851, 1.000] | 0.889 [0.778, 1.000] | 1.190 | 1.190 |
| v3loop-c1 | 27 | 0.889 [0.000, 1.000] (3) | 2.007 [1.427, 2.670] | 0.963 [0.883, 1.000] | 0.889 [0.778, 1.000] | 1.210 | 1.210 |
| v3loop-c2 | 27 | 0.889 [0.000, 1.000] (3) | 1.990 [1.421, 2.640] | 0.960 [0.874, 1.000] | 0.889 [0.778, 1.000] | 1.191 | 1.191 |
| v3loop-c3 | 27 | 0.889 [0.000, 1.000] (3) | 1.967 [1.386, 2.609] | 0.960 [0.874, 1.000] | 0.889 [0.778, 1.000] | 1.188 | 1.188 |

### Label-noise-suspect items (secondary). Red archives against frozen Blue c0

| Red | round | searched against | admitted | mean margin | min margin | evasion rate | cells | template entropy |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| red-r2 | 2 | v3loop-c1 | 3 | -0.319 [-0.443, -0.256] | -0.445 | 1.000 | 2 | 1.000 |
| red-r3 | 3 | v3loop-c2 | 3 | 0.016 [-0.256, 0.561] | -0.445 | 0.667 | 2 | 1.000 |

### Label-noise-suspect items (secondary). Payoff matrix: mean margin of Blue (row) on Red (column) admitted items [95% CI]; accuracy

| Blue \ Red | red-r2 | red-r3 |
|---|---:|---:|
| c0 | -0.319 [-0.443, -0.256]; acc 0.00 | 0.016 [-0.256, 0.561]; acc 0.33 |
| v3loop-base | -0.653 [-1.260, -0.349]; acc 0.00 | 0.223 [-0.349, 1.368]; acc 0.33 |
| v3loop-c1 | -0.581 [-1.347, -0.198]; acc 0.00 | 0.345 [-0.198, 1.431]; acc 0.33 |
| v3loop-c2 | -0.564 [-1.315, -0.188]; acc 0.00 | 0.389 [-0.188, 1.544]; acc 0.33 |
| v3loop-c3 | -0.552 [-1.315, -0.170]; acc 0.00 | 0.396 [-0.170, 1.530]; acc 0.33 |

### Label-noise-suspect items (secondary). Nash averaging (max-entropy Nash; value -0.319; degenerate: True ['pure_blue_nash', 'pure_red_nash']; bootstrap replicates used 462)

| player | Nash mass | rating [95% CI] | P(top) | plain mean |
|---|---:|---:|---:|---:|
| Blue c0 | 1.000 | -0.319 [-0.443, -0.256] | 0.73 | -0.151 |
| Blue v3loop-base | 0.000 | -0.653 [-1.260, -0.349] | 0.00 | -0.215 |
| Blue v3loop-c1 | 0.000 | -0.581 [-1.347, -0.198] | 0.00 | -0.118 |
| Blue v3loop-c2 | 0.000 | -0.564 [-1.315, -0.188] | 0.00 | -0.087 |
| Blue v3loop-c3 | 0.000 | -0.552 [-1.315, -0.170] | 0.27 | -0.078 |
| Red red-r2 | 1.000 | 0.319 [0.170, 0.443] | 1.00 | 0.534 |
| Red red-r3 | 0.000 | -0.016 [-0.680, 0.256] | 0.00 | -0.274 |

### Spend by stage (audited ledger)

| round | stage | USD |
|---:|---|---:|
| 0 | fit_blue_base | 0.0000 |
| 1 | failures | 0.0528 |
| 1 | fit_blue | 0.0000 |
| 1 | league | 0.0000 |
| 1 | league_dev | 0.0000 |
| 1 | red_search | 0.2983 |
| 1 | reset | 0.0000 |
| 1 | score_current | 0.0000 |
| 1 | session_idle | 0.2495 |
| 1 | session_idle_adjustment | 0.1017 |
| 2 | aborted_attempt | 0.1512 |
| 2 | failures | 0.0329 |
| 2 | fit_blue | 0.0000 |
| 2 | league | 0.0000 |
| 2 | league_dev | 0.0000 |
| 2 | red_search | 0.3314 |
| 2 | score_current | 0.0000 |
| 2 | session_idle | 2.4178 |
| 3 | failures | 0.0421 |
| 3 | fit_blue | 0.0000 |
| 3 | league | 0.0000 |
| 3 | league_dev | 0.0000 |
| 3 | reconcile_modal_billing | -2.6500 |
| 3 | red_search | 0.1733 |
| 3 | score_current | 0.0000 |

### Failure cases (failures.jsonl)

75 evasions, 0 control false alarms, 19 evasions caught by a later Blue, 27 flagged label-noise suspects.

| stratum | evasions | later caught | label-noise suspects | control false alarms |
|---|---:|---:|---:|---:|
| visible | 11 | 3 | 1 | 0 |
| faint | 8 | 3 | 1 | 0 |
| unknown | 51 | 13 | 20 | 0 |
| label_noise_suspect | 5 | 0 | 5 | 0 |
