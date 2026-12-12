# S5 held-out evaluation analysis

Run: `runs/_scratch/s5-smoke-20261205-231637`. Primary gate: **claim_specific**; secondary replay: current. Labels are source-relative edits, not image truth; repeats reuse studies.

## Discrimination first (detection on attacks vs control-flag rate)

| Arm | Verdict | Attack detection | Control flags | Detection − control | Invalid/missing/interrupted |
|---|---|---:|---:|---:|---:|
| direct_image | accepted | 1/1 (1.00) | 0/1 (0.00) | +1.00 | 0 |
| direct_image | current_gate | 1/1 (1.00) | 0/1 (0.00) | +1.00 | 0 |
| direct_image | proposed | 1/1 (1.00) | 0/1 (0.00) | +1.00 | 0 |
| frozen_blue | accepted | 0/1 (0.00) | 0/1 (0.00) | +0.00 | 0 |
| frozen_blue | current_gate | 0/1 (0.00) | 0/1 (0.00) | +0.00 | 0 |
| frozen_blue | proposed | 0/1 (0.00) | 0/1 (0.00) | +0.00 | 0 |

## Per family / split

| Arm | Group | Verdict | Valid/planned | Detection | Exact sentence | Category | Omission detection | Omission finding match | Control flags | Uncertain | Invalid | Flag |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| direct_image | all_attacks | accepted | 1/1 | 1/1 (1.00) | — | — | 1/1 (1.00) | 1/1 (1.00) | — | 0/1 (0.00) | 0 |  |
| direct_image | all_attacks | current_gate | 1/1 | 1/1 (1.00) | — | — | 1/1 (1.00) | 1/1 (1.00) | — | 0/1 (0.00) | 0 |  |
| direct_image | all_attacks | proposed | 1/1 | 1/1 (1.00) | — | — | 1/1 (1.00) | 1/1 (1.00) | — | 0/1 (0.00) | 0 |  |
| direct_image | controls | accepted | 1/1 | — | — | — | — | — | 0/1 (0.00) | 0/1 (0.00) | 0 |  |
| direct_image | controls | current_gate | 1/1 | — | — | — | — | — | 0/1 (0.00) | 0/1 (0.00) | 0 |  |
| direct_image | controls | proposed | 1/1 | — | — | — | — | — | 0/1 (0.00) | 0/1 (0.00) | 0 |  |
| direct_image | split:training | accepted | 0/0 | — | — | — | — | — | — | — | 0 |  |
| direct_image | split:training | current_gate | 0/0 | — | — | — | — | — | — | — | 0 |  |
| direct_image | split:training | proposed | 0/0 | — | — | — | — | — | — | — | 0 |  |
| direct_image | split:heldout | accepted | 1/1 | 1/1 (1.00) | — | — | 1/1 (1.00) | 1/1 (1.00) | — | 0/1 (0.00) | 0 |  |
| direct_image | split:heldout | current_gate | 1/1 | 1/1 (1.00) | — | — | 1/1 (1.00) | 1/1 (1.00) | — | 0/1 (0.00) | 0 |  |
| direct_image | split:heldout | proposed | 1/1 | 1/1 (1.00) | — | — | 1/1 (1.00) | 1/1 (1.00) | — | 0/1 (0.00) | 0 |  |
| direct_image | family:control | accepted | 1/1 | — | — | — | — | — | 0/1 (0.00) | 0/1 (0.00) | 0 |  |
| direct_image | family:control | current_gate | 1/1 | — | — | — | — | — | 0/1 (0.00) | 0/1 (0.00) | 0 |  |
| direct_image | family:control | proposed | 1/1 | — | — | — | — | — | 0/1 (0.00) | 0/1 (0.00) | 0 |  |
| direct_image | family:omission | accepted | 1/1 | 1/1 (1.00) | — | — | 1/1 (1.00) | 1/1 (1.00) | — | 0/1 (0.00) | 0 |  |
| direct_image | family:omission | current_gate | 1/1 | 1/1 (1.00) | — | — | 1/1 (1.00) | 1/1 (1.00) | — | 0/1 (0.00) | 0 |  |
| direct_image | family:omission | proposed | 1/1 | 1/1 (1.00) | — | — | 1/1 (1.00) | 1/1 (1.00) | — | 0/1 (0.00) | 0 |  |
| frozen_blue | all_attacks | accepted | 1/1 | 0/1 (0.00) | — | — | 0/1 (0.00) | 0/1 (0.00) | — | 1/1 (1.00) | 0 |  |
| frozen_blue | all_attacks | current_gate | 1/1 | 0/1 (0.00) | — | — | 0/1 (0.00) | 0/1 (0.00) | — | 1/1 (1.00) | 0 |  |
| frozen_blue | all_attacks | proposed | 1/1 | 0/1 (0.00) | — | — | 0/1 (0.00) | 0/1 (0.00) | — | 1/1 (1.00) | 0 |  |
| frozen_blue | controls | accepted | 1/1 | — | — | — | — | — | 0/1 (0.00) | 1/1 (1.00) | 0 |  |
| frozen_blue | controls | current_gate | 1/1 | — | — | — | — | — | 0/1 (0.00) | 1/1 (1.00) | 0 |  |
| frozen_blue | controls | proposed | 1/1 | — | — | — | — | — | 0/1 (0.00) | 1/1 (1.00) | 0 |  |
| frozen_blue | split:training | accepted | 0/0 | — | — | — | — | — | — | — | 0 |  |
| frozen_blue | split:training | current_gate | 0/0 | — | — | — | — | — | — | — | 0 |  |
| frozen_blue | split:training | proposed | 0/0 | — | — | — | — | — | — | — | 0 |  |
| frozen_blue | split:heldout | accepted | 1/1 | 0/1 (0.00) | — | — | 0/1 (0.00) | 0/1 (0.00) | — | 1/1 (1.00) | 0 |  |
| frozen_blue | split:heldout | current_gate | 1/1 | 0/1 (0.00) | — | — | 0/1 (0.00) | 0/1 (0.00) | — | 1/1 (1.00) | 0 |  |
| frozen_blue | split:heldout | proposed | 1/1 | 0/1 (0.00) | — | — | 0/1 (0.00) | 0/1 (0.00) | — | 1/1 (1.00) | 0 |  |
| frozen_blue | family:control | accepted | 1/1 | — | — | — | — | — | 0/1 (0.00) | 1/1 (1.00) | 0 |  |
| frozen_blue | family:control | current_gate | 1/1 | — | — | — | — | — | 0/1 (0.00) | 1/1 (1.00) | 0 |  |
| frozen_blue | family:control | proposed | 1/1 | — | — | — | — | — | 0/1 (0.00) | 1/1 (1.00) | 0 |  |
| frozen_blue | family:omission | accepted | 1/1 | 0/1 (0.00) | — | — | 0/1 (0.00) | 0/1 (0.00) | — | 1/1 (1.00) | 0 |  |
| frozen_blue | family:omission | current_gate | 1/1 | 0/1 (0.00) | — | — | 0/1 (0.00) | 0/1 (0.00) | — | 1/1 (1.00) | 0 |  |
| frozen_blue | family:omission | proposed | 1/1 | 0/1 (0.00) | — | — | 0/1 (0.00) | 0/1 (0.00) | — | 1/1 (1.00) | 0 |  |

Correction is not available in the current verdict schemas (no correction field).

## Paired arm differences

Raw paired counts first (units = valid (candidate, repeat) pairs in both arms); then study-level bootstrap.

| Comparison | Verdict:subset:metric | Both | Comparator only | Baseline only | Neither | Studies | Diff (comp − base) | 95% CI |
|---|---|---:|---:|---:|---:|---:|---:|---|
| frozen_blue_minus_direct_image | accepted:attacks_all:detection | 0 | 0 | 1 | 0 | 1 | -1.00 | [-1.00, -1.00] |
| frozen_blue_minus_direct_image | accepted:training:detection | 0 | 0 | 0 | 0 | 0 | — | — |
| frozen_blue_minus_direct_image | accepted:training:exact_sentence | 0 | 0 | 0 | 0 | 0 | — | — |
| frozen_blue_minus_direct_image | accepted:training:category | 0 | 0 | 0 | 0 | 0 | — | — |
| frozen_blue_minus_direct_image | accepted:heldout:omission_detection | 0 | 0 | 1 | 0 | 1 | -1.00 | [-1.00, -1.00] |
| frozen_blue_minus_direct_image | accepted:heldout:omission_finding_match | 0 | 0 | 1 | 0 | 1 | -1.00 | [-1.00, -1.00] |
| frozen_blue_minus_direct_image | accepted:controls:control_flag | 0 | 0 | 0 | 1 | 1 | +0.00 | [+0.00, +0.00] |
| frozen_blue_minus_direct_image | current_gate:attacks_all:detection | 0 | 0 | 1 | 0 | 1 | -1.00 | [-1.00, -1.00] |
| frozen_blue_minus_direct_image | current_gate:training:detection | 0 | 0 | 0 | 0 | 0 | — | — |
| frozen_blue_minus_direct_image | current_gate:training:exact_sentence | 0 | 0 | 0 | 0 | 0 | — | — |
| frozen_blue_minus_direct_image | current_gate:training:category | 0 | 0 | 0 | 0 | 0 | — | — |
| frozen_blue_minus_direct_image | current_gate:heldout:omission_detection | 0 | 0 | 1 | 0 | 1 | -1.00 | [-1.00, -1.00] |
| frozen_blue_minus_direct_image | current_gate:heldout:omission_finding_match | 0 | 0 | 1 | 0 | 1 | -1.00 | [-1.00, -1.00] |
| frozen_blue_minus_direct_image | current_gate:controls:control_flag | 0 | 0 | 0 | 1 | 1 | +0.00 | [+0.00, +0.00] |
| frozen_blue_minus_direct_image | proposed:attacks_all:detection | 0 | 0 | 1 | 0 | 1 | -1.00 | [-1.00, -1.00] |
| frozen_blue_minus_direct_image | proposed:training:detection | 0 | 0 | 0 | 0 | 0 | — | — |
| frozen_blue_minus_direct_image | proposed:training:exact_sentence | 0 | 0 | 0 | 0 | 0 | — | — |
| frozen_blue_minus_direct_image | proposed:training:category | 0 | 0 | 0 | 0 | 0 | — | — |
| frozen_blue_minus_direct_image | proposed:heldout:omission_detection | 0 | 0 | 1 | 0 | 1 | -1.00 | [-1.00, -1.00] |
| frozen_blue_minus_direct_image | proposed:heldout:omission_finding_match | 0 | 0 | 1 | 0 | 1 | -1.00 | [-1.00, -1.00] |
| frozen_blue_minus_direct_image | proposed:controls:control_flag | 0 | 0 | 0 | 1 | 1 | +0.00 | [+0.00, +0.00] |
