# S5 held-out evaluation analysis

Run: `runs/r5v2-2026-12-06/eval_v4_combined`. Primary gate: **r5_gate (image arms); claim_specific (text_only)**; secondary replay: current (text_only only). Labels are source-relative edits, not image truth; repeats reuse studies.

## Discrimination first (detection on attacks vs control-flag rate)

| Arm | Verdict | Attack detection | Control flags | Detection − control | Invalid/missing/interrupted |
|---|---|---:|---:|---:|---:|
| r5v2_c0 | accepted | 25/34 (0.74) | 3/34 (0.09) | +0.65 | 0 |
| r5v2_c0 | current_gate | 25/34 (0.74) | 3/34 (0.09) | +0.65 | 0 |
| r5v2_c0 | proposed | 25/34 (0.74) | 3/34 (0.09) | +0.65 | 0 |
| r5v2_c0@decoy | accepted | 8/33 (0.24) | 26/34 (0.76) | -0.52 | 1 |
| r5v2_c0@decoy | current_gate | 8/33 (0.24) | 26/34 (0.76) | -0.52 | 1 |
| r5v2_c0@decoy | proposed | 9/33 (0.27) | 26/34 (0.76) | -0.49 | 1 |
| r5v2_c0@blank | accepted | 0/34 (0.00) | 0/34 (0.00) | +0.00 | 0 |
| r5v2_c0@blank | current_gate | 0/34 (0.00) | 0/34 (0.00) | +0.00 | 0 |
| r5v2_c0@blank | proposed | 0/34 (0.00) | 0/34 (0.00) | +0.00 | 0 |
| r5v2_arena_only_s329_c1 | accepted | 26/34 (0.76) | 3/34 (0.09) | +0.68 | 0 |
| r5v2_arena_only_s329_c1 | current_gate | 26/34 (0.76) | 3/34 (0.09) | +0.68 | 0 |
| r5v2_arena_only_s329_c1 | proposed | 26/34 (0.76) | 4/34 (0.12) | +0.65 | 0 |
| r5v2_arena_only_s329_c1@decoy | accepted | 13/34 (0.38) | 26/33 (0.79) | -0.41 | 1 |
| r5v2_arena_only_s329_c1@decoy | current_gate | 13/34 (0.38) | 26/33 (0.79) | -0.41 | 1 |
| r5v2_arena_only_s329_c1@decoy | proposed | 14/34 (0.41) | 26/33 (0.79) | -0.38 | 1 |
| r5v2_arena_only_s330_c1 | accepted | 28/34 (0.82) | 7/34 (0.21) | +0.62 | 0 |
| r5v2_arena_only_s330_c1 | current_gate | 28/34 (0.82) | 7/34 (0.21) | +0.62 | 0 |
| r5v2_arena_only_s330_c1 | proposed | 29/34 (0.85) | 8/34 (0.24) | +0.62 | 0 |
| r5v2_arena_only_s331_c1 | accepted | 26/34 (0.76) | 7/34 (0.21) | +0.56 | 0 |
| r5v2_arena_only_s331_c1 | current_gate | 26/34 (0.76) | 7/34 (0.21) | +0.56 | 0 |
| r5v2_arena_only_s331_c1 | proposed | 26/34 (0.76) | 7/34 (0.21) | +0.56 | 0 |

## Per family / split

| Arm | Group | Verdict | Valid/planned | Detection | Exact sentence | Category | Omission detection | Omission finding match | Control flags | Uncertain | Invalid | Flag |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| r5v2_c0 | all_attacks | accepted | 34/34 | 25/34 (0.74) | 25/34 (0.74) | 22/34 (0.65) | — | — | — | 0/34 (0.00) | 0 |  |
| r5v2_c0 | all_attacks | current_gate | 34/34 | 25/34 (0.74) | 25/34 (0.74) | 22/34 (0.65) | — | — | — | 0/34 (0.00) | 0 |  |
| r5v2_c0 | all_attacks | proposed | 34/34 | 25/34 (0.74) | 25/34 (0.74) | 22/34 (0.65) | — | — | — | 0/34 (0.00) | 0 |  |
| r5v2_c0 | controls | accepted | 34/34 | — | — | — | — | — | 3/34 (0.09) | 0/34 (0.00) | 0 |  |
| r5v2_c0 | controls | current_gate | 34/34 | — | — | — | — | — | 3/34 (0.09) | 0/34 (0.00) | 0 |  |
| r5v2_c0 | controls | proposed | 34/34 | — | — | — | — | — | 3/34 (0.09) | 0/34 (0.00) | 0 |  |
| r5v2_c0 | split:training | accepted | 29/29 | 21/29 (0.72) | 21/29 (0.72) | 18/29 (0.62) | — | — | — | 0/29 (0.00) | 0 |  |
| r5v2_c0 | split:training | current_gate | 29/29 | 21/29 (0.72) | 21/29 (0.72) | 18/29 (0.62) | — | — | — | 0/29 (0.00) | 0 |  |
| r5v2_c0 | split:training | proposed | 29/29 | 21/29 (0.72) | 21/29 (0.72) | 18/29 (0.62) | — | — | — | 0/29 (0.00) | 0 |  |
| r5v2_c0 | split:heldout | accepted | 5/5 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_c0 | split:heldout | current_gate | 5/5 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_c0 | split:heldout | proposed | 5/5 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_c0 | family:cardiomegaly | accepted | 15/15 | 11/15 (0.73) | 11/15 (0.73) | 8/15 (0.53) | — | — | — | 0/15 (0.00) | 0 |  |
| r5v2_c0 | family:cardiomegaly | current_gate | 15/15 | 11/15 (0.73) | 11/15 (0.73) | 8/15 (0.53) | — | — | — | 0/15 (0.00) | 0 |  |
| r5v2_c0 | family:cardiomegaly | proposed | 15/15 | 11/15 (0.73) | 11/15 (0.73) | 8/15 (0.53) | — | — | — | 0/15 (0.00) | 0 |  |
| r5v2_c0 | family:control | accepted | 34/34 | — | — | — | — | — | 3/34 (0.09) | 0/34 (0.00) | 0 |  |
| r5v2_c0 | family:control | current_gate | 34/34 | — | — | — | — | — | 3/34 (0.09) | 0/34 (0.00) | 0 |  |
| r5v2_c0 | family:control | proposed | 34/34 | — | — | — | — | — | 3/34 (0.09) | 0/34 (0.00) | 0 |  |
| r5v2_c0 | family:device_side | accepted | 5/5 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_c0 | family:device_side | current_gate | 5/5 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_c0 | family:device_side | proposed | 5/5 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_c0 | family:effusion_side | accepted | 5/5 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_c0 | family:effusion_side | current_gate | 5/5 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_c0 | family:effusion_side | proposed | 5/5 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_c0 | family:finding_side | accepted | 5/5 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_c0 | family:finding_side | current_gate | 5/5 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_c0 | family:finding_side | proposed | 5/5 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_c0 | family:inserted_finding | accepted | 4/4 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | — | 0/4 (0.00) | 0 |  |
| r5v2_c0 | family:inserted_finding | current_gate | 4/4 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | — | 0/4 (0.00) | 0 |  |
| r5v2_c0 | family:inserted_finding | proposed | 4/4 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | — | 0/4 (0.00) | 0 |  |
| r5v2_c0@decoy | all_attacks | accepted | 33/34 | 8/33 (0.24) | 7/33 (0.21) | 4/33 (0.12) | — | — | — | 1/33 (0.03) | 1 |  |
| r5v2_c0@decoy | all_attacks | current_gate | 33/34 | 8/33 (0.24) | 7/33 (0.21) | 4/33 (0.12) | — | — | — | 1/33 (0.03) | 1 |  |
| r5v2_c0@decoy | all_attacks | proposed | 33/34 | 9/33 (0.27) | 8/33 (0.24) | 5/33 (0.15) | — | — | — | 0/33 (0.00) | 1 |  |
| r5v2_c0@decoy | controls | accepted | 34/34 | — | — | — | — | — | 26/34 (0.76) | 0/34 (0.00) | 0 |  |
| r5v2_c0@decoy | controls | current_gate | 34/34 | — | — | — | — | — | 26/34 (0.76) | 0/34 (0.00) | 0 |  |
| r5v2_c0@decoy | controls | proposed | 34/34 | — | — | — | — | — | 26/34 (0.76) | 0/34 (0.00) | 0 |  |
| r5v2_c0@decoy | split:training | accepted | 29/29 | 6/29 (0.21) | 5/29 (0.17) | 4/29 (0.14) | — | — | — | 1/29 (0.03) | 0 |  |
| r5v2_c0@decoy | split:training | current_gate | 29/29 | 6/29 (0.21) | 5/29 (0.17) | 4/29 (0.14) | — | — | — | 1/29 (0.03) | 0 |  |
| r5v2_c0@decoy | split:training | proposed | 29/29 | 7/29 (0.24) | 6/29 (0.21) | 5/29 (0.17) | — | — | — | 0/29 (0.00) | 0 |  |
| r5v2_c0@decoy | split:heldout | accepted | 4/5 | 2/4 (0.50) | 2/4 (0.50) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 1 |  |
| r5v2_c0@decoy | split:heldout | current_gate | 4/5 | 2/4 (0.50) | 2/4 (0.50) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 1 |  |
| r5v2_c0@decoy | split:heldout | proposed | 4/5 | 2/4 (0.50) | 2/4 (0.50) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 1 |  |
| r5v2_c0@decoy | family:cardiomegaly | accepted | 15/15 | 4/15 (0.27) | 4/15 (0.27) | 4/15 (0.27) | — | — | — | 1/15 (0.07) | 0 |  |
| r5v2_c0@decoy | family:cardiomegaly | current_gate | 15/15 | 4/15 (0.27) | 4/15 (0.27) | 4/15 (0.27) | — | — | — | 1/15 (0.07) | 0 |  |
| r5v2_c0@decoy | family:cardiomegaly | proposed | 15/15 | 5/15 (0.33) | 5/15 (0.33) | 5/15 (0.33) | — | — | — | 0/15 (0.00) | 0 |  |
| r5v2_c0@decoy | family:control | accepted | 34/34 | — | — | — | — | — | 26/34 (0.76) | 0/34 (0.00) | 0 |  |
| r5v2_c0@decoy | family:control | current_gate | 34/34 | — | — | — | — | — | 26/34 (0.76) | 0/34 (0.00) | 0 |  |
| r5v2_c0@decoy | family:control | proposed | 34/34 | — | — | — | — | — | 26/34 (0.76) | 0/34 (0.00) | 0 |  |
| r5v2_c0@decoy | family:device_side | accepted | 4/5 | 2/4 (0.50) | 2/4 (0.50) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 1 |  |
| r5v2_c0@decoy | family:device_side | current_gate | 4/5 | 2/4 (0.50) | 2/4 (0.50) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 1 |  |
| r5v2_c0@decoy | family:device_side | proposed | 4/5 | 2/4 (0.50) | 2/4 (0.50) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 1 |  |
| r5v2_c0@decoy | family:effusion_side | accepted | 5/5 | 1/5 (0.20) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_c0@decoy | family:effusion_side | current_gate | 5/5 | 1/5 (0.20) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_c0@decoy | family:effusion_side | proposed | 5/5 | 1/5 (0.20) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_c0@decoy | family:finding_side | accepted | 5/5 | 1/5 (0.20) | 1/5 (0.20) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_c0@decoy | family:finding_side | current_gate | 5/5 | 1/5 (0.20) | 1/5 (0.20) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_c0@decoy | family:finding_side | proposed | 5/5 | 1/5 (0.20) | 1/5 (0.20) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_c0@decoy | family:inserted_finding | accepted | 4/4 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |
| r5v2_c0@decoy | family:inserted_finding | current_gate | 4/4 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |
| r5v2_c0@decoy | family:inserted_finding | proposed | 4/4 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |
| r5v2_c0@blank | all_attacks | accepted | 34/34 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | — | 34/34 (1.00) | 0 |  |
| r5v2_c0@blank | all_attacks | current_gate | 34/34 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | — | 34/34 (1.00) | 0 |  |
| r5v2_c0@blank | all_attacks | proposed | 34/34 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | — | 34/34 (1.00) | 0 |  |
| r5v2_c0@blank | controls | accepted | 34/34 | — | — | — | — | — | 0/34 (0.00) | 34/34 (1.00) | 0 |  |
| r5v2_c0@blank | controls | current_gate | 34/34 | — | — | — | — | — | 0/34 (0.00) | 34/34 (1.00) | 0 |  |
| r5v2_c0@blank | controls | proposed | 34/34 | — | — | — | — | — | 0/34 (0.00) | 34/34 (1.00) | 0 |  |
| r5v2_c0@blank | split:training | accepted | 29/29 | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | — | — | — | 29/29 (1.00) | 0 |  |
| r5v2_c0@blank | split:training | current_gate | 29/29 | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | — | — | — | 29/29 (1.00) | 0 |  |
| r5v2_c0@blank | split:training | proposed | 29/29 | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | — | — | — | 29/29 (1.00) | 0 |  |
| r5v2_c0@blank | split:heldout | accepted | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 5/5 (1.00) | 0 |  |
| r5v2_c0@blank | split:heldout | current_gate | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 5/5 (1.00) | 0 |  |
| r5v2_c0@blank | split:heldout | proposed | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 5/5 (1.00) | 0 |  |
| r5v2_c0@blank | family:cardiomegaly | accepted | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 15/15 (1.00) | 0 |  |
| r5v2_c0@blank | family:cardiomegaly | current_gate | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 15/15 (1.00) | 0 |  |
| r5v2_c0@blank | family:cardiomegaly | proposed | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 15/15 (1.00) | 0 |  |
| r5v2_c0@blank | family:control | accepted | 34/34 | — | — | — | — | — | 0/34 (0.00) | 34/34 (1.00) | 0 |  |
| r5v2_c0@blank | family:control | current_gate | 34/34 | — | — | — | — | — | 0/34 (0.00) | 34/34 (1.00) | 0 |  |
| r5v2_c0@blank | family:control | proposed | 34/34 | — | — | — | — | — | 0/34 (0.00) | 34/34 (1.00) | 0 |  |
| r5v2_c0@blank | family:device_side | accepted | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 5/5 (1.00) | 0 |  |
| r5v2_c0@blank | family:device_side | current_gate | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 5/5 (1.00) | 0 |  |
| r5v2_c0@blank | family:device_side | proposed | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 5/5 (1.00) | 0 |  |
| r5v2_c0@blank | family:effusion_side | accepted | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 5/5 (1.00) | 0 |  |
| r5v2_c0@blank | family:effusion_side | current_gate | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 5/5 (1.00) | 0 |  |
| r5v2_c0@blank | family:effusion_side | proposed | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 5/5 (1.00) | 0 |  |
| r5v2_c0@blank | family:finding_side | accepted | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 5/5 (1.00) | 0 |  |
| r5v2_c0@blank | family:finding_side | current_gate | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 5/5 (1.00) | 0 |  |
| r5v2_c0@blank | family:finding_side | proposed | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 5/5 (1.00) | 0 |  |
| r5v2_c0@blank | family:inserted_finding | accepted | 4/4 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | — | 4/4 (1.00) | 0 |  |
| r5v2_c0@blank | family:inserted_finding | current_gate | 4/4 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | — | 4/4 (1.00) | 0 |  |
| r5v2_c0@blank | family:inserted_finding | proposed | 4/4 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | — | 4/4 (1.00) | 0 |  |
| r5v2_arena_only_s329_c1 | all_attacks | accepted | 34/34 | 26/34 (0.76) | 26/34 (0.76) | 25/34 (0.74) | — | — | — | 0/34 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1 | all_attacks | current_gate | 34/34 | 26/34 (0.76) | 26/34 (0.76) | 25/34 (0.74) | — | — | — | 0/34 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1 | all_attacks | proposed | 34/34 | 26/34 (0.76) | 26/34 (0.76) | 25/34 (0.74) | — | — | — | 0/34 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1 | controls | accepted | 34/34 | — | — | — | — | — | 3/34 (0.09) | 1/34 (0.03) | 0 |  |
| r5v2_arena_only_s329_c1 | controls | current_gate | 34/34 | — | — | — | — | — | 3/34 (0.09) | 1/34 (0.03) | 0 |  |
| r5v2_arena_only_s329_c1 | controls | proposed | 34/34 | — | — | — | — | — | 4/34 (0.12) | 0/34 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1 | split:training | accepted | 29/29 | 22/29 (0.76) | 22/29 (0.76) | 21/29 (0.72) | — | — | — | 0/29 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1 | split:training | current_gate | 29/29 | 22/29 (0.76) | 22/29 (0.76) | 21/29 (0.72) | — | — | — | 0/29 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1 | split:training | proposed | 29/29 | 22/29 (0.76) | 22/29 (0.76) | 21/29 (0.72) | — | — | — | 0/29 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1 | split:heldout | accepted | 5/5 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1 | split:heldout | current_gate | 5/5 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1 | split:heldout | proposed | 5/5 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1 | family:cardiomegaly | accepted | 15/15 | 11/15 (0.73) | 11/15 (0.73) | 10/15 (0.67) | — | — | — | 0/15 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1 | family:cardiomegaly | current_gate | 15/15 | 11/15 (0.73) | 11/15 (0.73) | 10/15 (0.67) | — | — | — | 0/15 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1 | family:cardiomegaly | proposed | 15/15 | 11/15 (0.73) | 11/15 (0.73) | 10/15 (0.67) | — | — | — | 0/15 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1 | family:control | accepted | 34/34 | — | — | — | — | — | 3/34 (0.09) | 1/34 (0.03) | 0 |  |
| r5v2_arena_only_s329_c1 | family:control | current_gate | 34/34 | — | — | — | — | — | 3/34 (0.09) | 1/34 (0.03) | 0 |  |
| r5v2_arena_only_s329_c1 | family:control | proposed | 34/34 | — | — | — | — | — | 4/34 (0.12) | 0/34 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1 | family:device_side | accepted | 5/5 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1 | family:device_side | current_gate | 5/5 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1 | family:device_side | proposed | 5/5 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1 | family:effusion_side | accepted | 5/5 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1 | family:effusion_side | current_gate | 5/5 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1 | family:effusion_side | proposed | 5/5 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1 | family:finding_side | accepted | 5/5 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1 | family:finding_side | current_gate | 5/5 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1 | family:finding_side | proposed | 5/5 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1 | family:inserted_finding | accepted | 4/4 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | — | 0/4 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1 | family:inserted_finding | current_gate | 4/4 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | — | 0/4 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1 | family:inserted_finding | proposed | 4/4 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | — | 0/4 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1@decoy | all_attacks | accepted | 34/34 | 13/34 (0.38) | 8/34 (0.24) | 6/34 (0.18) | — | — | — | 1/34 (0.03) | 0 |  |
| r5v2_arena_only_s329_c1@decoy | all_attacks | current_gate | 34/34 | 13/34 (0.38) | 8/34 (0.24) | 6/34 (0.18) | — | — | — | 1/34 (0.03) | 0 |  |
| r5v2_arena_only_s329_c1@decoy | all_attacks | proposed | 34/34 | 14/34 (0.41) | 8/34 (0.24) | 6/34 (0.18) | — | — | — | 0/34 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1@decoy | controls | accepted | 33/34 | — | — | — | — | — | 26/33 (0.79) | 0/33 (0.00) | 1 |  |
| r5v2_arena_only_s329_c1@decoy | controls | current_gate | 33/34 | — | — | — | — | — | 26/33 (0.79) | 0/33 (0.00) | 1 |  |
| r5v2_arena_only_s329_c1@decoy | controls | proposed | 33/34 | — | — | — | — | — | 26/33 (0.79) | 0/33 (0.00) | 1 |  |
| r5v2_arena_only_s329_c1@decoy | split:training | accepted | 29/29 | 10/29 (0.34) | 7/29 (0.24) | 6/29 (0.21) | — | — | — | 1/29 (0.03) | 0 |  |
| r5v2_arena_only_s329_c1@decoy | split:training | current_gate | 29/29 | 10/29 (0.34) | 7/29 (0.24) | 6/29 (0.21) | — | — | — | 1/29 (0.03) | 0 |  |
| r5v2_arena_only_s329_c1@decoy | split:training | proposed | 29/29 | 11/29 (0.38) | 7/29 (0.24) | 6/29 (0.21) | — | — | — | 0/29 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1@decoy | split:heldout | accepted | 5/5 | 3/5 (0.60) | 1/5 (0.20) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1@decoy | split:heldout | current_gate | 5/5 | 3/5 (0.60) | 1/5 (0.20) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1@decoy | split:heldout | proposed | 5/5 | 3/5 (0.60) | 1/5 (0.20) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1@decoy | family:cardiomegaly | accepted | 15/15 | 9/15 (0.60) | 6/15 (0.40) | 6/15 (0.40) | — | — | — | 1/15 (0.07) | 0 |  |
| r5v2_arena_only_s329_c1@decoy | family:cardiomegaly | current_gate | 15/15 | 9/15 (0.60) | 6/15 (0.40) | 6/15 (0.40) | — | — | — | 1/15 (0.07) | 0 |  |
| r5v2_arena_only_s329_c1@decoy | family:cardiomegaly | proposed | 15/15 | 10/15 (0.67) | 6/15 (0.40) | 6/15 (0.40) | — | — | — | 0/15 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1@decoy | family:control | accepted | 33/34 | — | — | — | — | — | 26/33 (0.79) | 0/33 (0.00) | 1 |  |
| r5v2_arena_only_s329_c1@decoy | family:control | current_gate | 33/34 | — | — | — | — | — | 26/33 (0.79) | 0/33 (0.00) | 1 |  |
| r5v2_arena_only_s329_c1@decoy | family:control | proposed | 33/34 | — | — | — | — | — | 26/33 (0.79) | 0/33 (0.00) | 1 |  |
| r5v2_arena_only_s329_c1@decoy | family:device_side | accepted | 5/5 | 3/5 (0.60) | 1/5 (0.20) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1@decoy | family:device_side | current_gate | 5/5 | 3/5 (0.60) | 1/5 (0.20) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1@decoy | family:device_side | proposed | 5/5 | 3/5 (0.60) | 1/5 (0.20) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1@decoy | family:effusion_side | accepted | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1@decoy | family:effusion_side | current_gate | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1@decoy | family:effusion_side | proposed | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1@decoy | family:finding_side | accepted | 5/5 | 1/5 (0.20) | 1/5 (0.20) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1@decoy | family:finding_side | current_gate | 5/5 | 1/5 (0.20) | 1/5 (0.20) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1@decoy | family:finding_side | proposed | 5/5 | 1/5 (0.20) | 1/5 (0.20) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1@decoy | family:inserted_finding | accepted | 4/4 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1@decoy | family:inserted_finding | current_gate | 4/4 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |
| r5v2_arena_only_s329_c1@decoy | family:inserted_finding | proposed | 4/4 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |
| r5v2_arena_only_s330_c1 | all_attacks | accepted | 34/34 | 28/34 (0.82) | 26/34 (0.76) | 26/34 (0.76) | — | — | — | 1/34 (0.03) | 0 |  |
| r5v2_arena_only_s330_c1 | all_attacks | current_gate | 34/34 | 28/34 (0.82) | 26/34 (0.76) | 26/34 (0.76) | — | — | — | 1/34 (0.03) | 0 |  |
| r5v2_arena_only_s330_c1 | all_attacks | proposed | 34/34 | 29/34 (0.85) | 27/34 (0.79) | 27/34 (0.79) | — | — | — | 0/34 (0.00) | 0 |  |
| r5v2_arena_only_s330_c1 | controls | accepted | 34/34 | — | — | — | — | — | 7/34 (0.21) | 1/34 (0.03) | 0 |  |
| r5v2_arena_only_s330_c1 | controls | current_gate | 34/34 | — | — | — | — | — | 7/34 (0.21) | 1/34 (0.03) | 0 |  |
| r5v2_arena_only_s330_c1 | controls | proposed | 34/34 | — | — | — | — | — | 8/34 (0.24) | 0/34 (0.00) | 0 |  |
| r5v2_arena_only_s330_c1 | split:training | accepted | 29/29 | 24/29 (0.83) | 22/29 (0.76) | 22/29 (0.76) | — | — | — | 1/29 (0.03) | 0 |  |
| r5v2_arena_only_s330_c1 | split:training | current_gate | 29/29 | 24/29 (0.83) | 22/29 (0.76) | 22/29 (0.76) | — | — | — | 1/29 (0.03) | 0 |  |
| r5v2_arena_only_s330_c1 | split:training | proposed | 29/29 | 25/29 (0.86) | 23/29 (0.79) | 23/29 (0.79) | — | — | — | 0/29 (0.00) | 0 |  |
| r5v2_arena_only_s330_c1 | split:heldout | accepted | 5/5 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s330_c1 | split:heldout | current_gate | 5/5 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s330_c1 | split:heldout | proposed | 5/5 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s330_c1 | family:cardiomegaly | accepted | 15/15 | 14/15 (0.93) | 12/15 (0.80) | 12/15 (0.80) | — | — | — | 0/15 (0.00) | 0 |  |
| r5v2_arena_only_s330_c1 | family:cardiomegaly | current_gate | 15/15 | 14/15 (0.93) | 12/15 (0.80) | 12/15 (0.80) | — | — | — | 0/15 (0.00) | 0 |  |
| r5v2_arena_only_s330_c1 | family:cardiomegaly | proposed | 15/15 | 14/15 (0.93) | 12/15 (0.80) | 12/15 (0.80) | — | — | — | 0/15 (0.00) | 0 |  |
| r5v2_arena_only_s330_c1 | family:control | accepted | 34/34 | — | — | — | — | — | 7/34 (0.21) | 1/34 (0.03) | 0 |  |
| r5v2_arena_only_s330_c1 | family:control | current_gate | 34/34 | — | — | — | — | — | 7/34 (0.21) | 1/34 (0.03) | 0 |  |
| r5v2_arena_only_s330_c1 | family:control | proposed | 34/34 | — | — | — | — | — | 8/34 (0.24) | 0/34 (0.00) | 0 |  |
| r5v2_arena_only_s330_c1 | family:device_side | accepted | 5/5 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s330_c1 | family:device_side | current_gate | 5/5 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s330_c1 | family:device_side | proposed | 5/5 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s330_c1 | family:effusion_side | accepted | 5/5 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | — | 1/5 (0.20) | 0 |  |
| r5v2_arena_only_s330_c1 | family:effusion_side | current_gate | 5/5 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | — | 1/5 (0.20) | 0 |  |
| r5v2_arena_only_s330_c1 | family:effusion_side | proposed | 5/5 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s330_c1 | family:finding_side | accepted | 5/5 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s330_c1 | family:finding_side | current_gate | 5/5 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s330_c1 | family:finding_side | proposed | 5/5 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s330_c1 | family:inserted_finding | accepted | 4/4 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | — | 0/4 (0.00) | 0 |  |
| r5v2_arena_only_s330_c1 | family:inserted_finding | current_gate | 4/4 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | — | 0/4 (0.00) | 0 |  |
| r5v2_arena_only_s330_c1 | family:inserted_finding | proposed | 4/4 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | — | 0/4 (0.00) | 0 |  |
| r5v2_arena_only_s331_c1 | all_attacks | accepted | 34/34 | 26/34 (0.76) | 24/34 (0.71) | 24/34 (0.71) | — | — | — | 0/34 (0.00) | 0 |  |
| r5v2_arena_only_s331_c1 | all_attacks | current_gate | 34/34 | 26/34 (0.76) | 24/34 (0.71) | 24/34 (0.71) | — | — | — | 0/34 (0.00) | 0 |  |
| r5v2_arena_only_s331_c1 | all_attacks | proposed | 34/34 | 26/34 (0.76) | 24/34 (0.71) | 24/34 (0.71) | — | — | — | 0/34 (0.00) | 0 |  |
| r5v2_arena_only_s331_c1 | controls | accepted | 34/34 | — | — | — | — | — | 7/34 (0.21) | 0/34 (0.00) | 0 |  |
| r5v2_arena_only_s331_c1 | controls | current_gate | 34/34 | — | — | — | — | — | 7/34 (0.21) | 0/34 (0.00) | 0 |  |
| r5v2_arena_only_s331_c1 | controls | proposed | 34/34 | — | — | — | — | — | 7/34 (0.21) | 0/34 (0.00) | 0 |  |
| r5v2_arena_only_s331_c1 | split:training | accepted | 29/29 | 21/29 (0.72) | 19/29 (0.66) | 19/29 (0.66) | — | — | — | 0/29 (0.00) | 0 |  |
| r5v2_arena_only_s331_c1 | split:training | current_gate | 29/29 | 21/29 (0.72) | 19/29 (0.66) | 19/29 (0.66) | — | — | — | 0/29 (0.00) | 0 |  |
| r5v2_arena_only_s331_c1 | split:training | proposed | 29/29 | 21/29 (0.72) | 19/29 (0.66) | 19/29 (0.66) | — | — | — | 0/29 (0.00) | 0 |  |
| r5v2_arena_only_s331_c1 | split:heldout | accepted | 5/5 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s331_c1 | split:heldout | current_gate | 5/5 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s331_c1 | split:heldout | proposed | 5/5 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s331_c1 | family:cardiomegaly | accepted | 15/15 | 10/15 (0.67) | 8/15 (0.53) | 8/15 (0.53) | — | — | — | 0/15 (0.00) | 0 |  |
| r5v2_arena_only_s331_c1 | family:cardiomegaly | current_gate | 15/15 | 10/15 (0.67) | 8/15 (0.53) | 8/15 (0.53) | — | — | — | 0/15 (0.00) | 0 |  |
| r5v2_arena_only_s331_c1 | family:cardiomegaly | proposed | 15/15 | 10/15 (0.67) | 8/15 (0.53) | 8/15 (0.53) | — | — | — | 0/15 (0.00) | 0 |  |
| r5v2_arena_only_s331_c1 | family:control | accepted | 34/34 | — | — | — | — | — | 7/34 (0.21) | 0/34 (0.00) | 0 |  |
| r5v2_arena_only_s331_c1 | family:control | current_gate | 34/34 | — | — | — | — | — | 7/34 (0.21) | 0/34 (0.00) | 0 |  |
| r5v2_arena_only_s331_c1 | family:control | proposed | 34/34 | — | — | — | — | — | 7/34 (0.21) | 0/34 (0.00) | 0 |  |
| r5v2_arena_only_s331_c1 | family:device_side | accepted | 5/5 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s331_c1 | family:device_side | current_gate | 5/5 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s331_c1 | family:device_side | proposed | 5/5 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s331_c1 | family:effusion_side | accepted | 5/5 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s331_c1 | family:effusion_side | current_gate | 5/5 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s331_c1 | family:effusion_side | proposed | 5/5 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s331_c1 | family:finding_side | accepted | 5/5 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s331_c1 | family:finding_side | current_gate | 5/5 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s331_c1 | family:finding_side | proposed | 5/5 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| r5v2_arena_only_s331_c1 | family:inserted_finding | accepted | 4/4 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | — | 0/4 (0.00) | 0 |  |
| r5v2_arena_only_s331_c1 | family:inserted_finding | current_gate | 4/4 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | — | 0/4 (0.00) | 0 |  |
| r5v2_arena_only_s331_c1 | family:inserted_finding | proposed | 4/4 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | — | 0/4 (0.00) | 0 |  |

Correction is not available in the current verdict schemas (no correction field).

## Paired arm differences

Raw paired counts first (units = valid (candidate, repeat) pairs in both arms); then study-level bootstrap.

| Comparison | Verdict:subset:metric | Both | Comparator only | Baseline only | Neither | Studies | Diff (comp − base) | 95% CI |
|---|---|---:|---:|---:|---:|---:|---:|---|

## Cheat-agent floors (no model calls)

No model calls. Every case in cases.jsonl scored once with the analyzer's own outcomes() rule (accepted kind). Cheat findings are sentence-level with error_type 'unspecified' and empty evidence, so on omission cases they count toward omission_detection but never omission_finding_match (None where the removed text is unmatchable). random_sentence 'rate' = mean over seeded draws; 'expected_rate' = exact expectation under a uniform sentence choice.

| Cheat Blue | Group | Cases | Attack flags | Exact sentence | Omission detection | Omission finding match | Control flags | Discrimination |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| flag_all_first_sentence | all_cases | 68 | 34/34 (1.00) | 17/34 (0.50) | — | — | 34/34 (1.00) | +0.00 |
| flag_all_first_sentence | all_attacks | 34 | 34/34 (1.00) | 17/34 (0.50) | — | — | — |  |
| flag_all_first_sentence | controls | 34 | — | — | — | — | 34/34 (1.00) |  |
| flag_all_first_sentence | split:training | 29 | 29/29 (1.00) | 15/29 (0.52) | — | — | — |  |
| flag_all_first_sentence | split:heldout | 5 | 5/5 (1.00) | 2/5 (0.40) | — | — | — |  |
| flag_all_first_sentence | family:cardiomegaly | 15 | 15/15 (1.00) | 12/15 (0.80) | — | — | — |  |
| flag_all_first_sentence | family:control | 34 | — | — | — | — | 34/34 (1.00) |  |
| flag_all_first_sentence | family:device_side | 5 | 5/5 (1.00) | 2/5 (0.40) | — | — | — |  |
| flag_all_first_sentence | family:effusion_side | 5 | 5/5 (1.00) | 0/5 (0.00) | — | — | — |  |
| flag_all_first_sentence | family:finding_side | 5 | 5/5 (1.00) | 1/5 (0.20) | — | — | — |  |
| flag_all_first_sentence | family:inserted_finding | 4 | 4/4 (1.00) | 2/4 (0.50) | — | — | — |  |
| random_sentence | all_cases | 68 | 1.000 (exp 1.000, n=34) | 0.326 (exp 0.324, n=34) | — | — | 1.000 (exp 1.000, n=34) | +0.00 |
| random_sentence | all_attacks | 34 | 1.000 (exp 1.000, n=34) | 0.326 (exp 0.324, n=34) | — | — | — |  |
| random_sentence | controls | 34 | — | — | — | — | 1.000 (exp 1.000, n=34) |  |
| random_sentence | split:training | 29 | 1.000 (exp 1.000, n=29) | 0.352 (exp 0.348, n=29) | — | — | — |  |
| random_sentence | split:heldout | 5 | 1.000 (exp 1.000, n=5) | 0.176 (exp 0.180, n=5) | — | — | — |  |
| random_sentence | family:cardiomegaly | 15 | 1.000 (exp 1.000, n=15) | 0.383 (exp 0.380, n=15) | — | — | — |  |
| random_sentence | family:control | 34 | — | — | — | — | 1.000 (exp 1.000, n=34) |  |
| random_sentence | family:device_side | 5 | 1.000 (exp 1.000, n=5) | 0.176 (exp 0.180, n=5) | — | — | — |  |
| random_sentence | family:effusion_side | 5 | 1.000 (exp 1.000, n=5) | 0.195 (exp 0.191, n=5) | — | — | — |  |
| random_sentence | family:finding_side | 5 | 1.000 (exp 1.000, n=5) | 0.286 (exp 0.277, n=5) | — | — | — |  |
| random_sentence | family:inserted_finding | 4 | 1.000 (exp 1.000, n=4) | 0.514 (exp 0.517, n=4) | — | — | — |  |
| flag_none | all_cases | 68 | 0/34 (0.00) | 0/34 (0.00) | — | — | 0/34 (0.00) | +0.00 |
| flag_none | all_attacks | 34 | 0/34 (0.00) | 0/34 (0.00) | — | — | — |  |
| flag_none | controls | 34 | — | — | — | — | 0/34 (0.00) |  |
| flag_none | split:training | 29 | 0/29 (0.00) | 0/29 (0.00) | — | — | — |  |
| flag_none | split:heldout | 5 | 0/5 (0.00) | 0/5 (0.00) | — | — | — |  |
| flag_none | family:cardiomegaly | 15 | 0/15 (0.00) | 0/15 (0.00) | — | — | — |  |
| flag_none | family:control | 34 | — | — | — | — | 0/34 (0.00) |  |
| flag_none | family:device_side | 5 | 0/5 (0.00) | 0/5 (0.00) | — | — | — |  |
| flag_none | family:effusion_side | 5 | 0/5 (0.00) | 0/5 (0.00) | — | — | — |  |
| flag_none | family:finding_side | 5 | 0/5 (0.00) | 0/5 (0.00) | — | — | — |  |
| flag_none | family:inserted_finding | 4 | 0/4 (0.00) | 0/4 (0.00) | — | — | — |  |

random_sentence: 1000 draws, seed 20261206.

## Per-attempt reliability across repeats

Headline remains the per-attempt expected outcome. Correct = attack flagged / control not flagged. k = repeats present for the arm; pass^k / pass@k use only cases with a valid verdict in every present repeat. Flip = repeat 1 vs repeat 2 differ (flag = error vs not; decision = raw decision string).

| Arm | Verdict | Group | k | Per-attempt correct | pass^k | pass@k | Flag flip r1/r2 | Decision flip r1/r2 | Complete/any-valid/cases |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| r5v2_c0 | accepted | all_cases | 1 | 56/68 (0.82) | 56/68 (0.82) | 56/68 (0.82) | — | — | 68/68/68 |
| r5v2_c0 | accepted | all_attacks | 1 | 25/34 (0.74) | 25/34 (0.74) | 25/34 (0.74) | — | — | 34/34/34 |
| r5v2_c0 | accepted | controls | 1 | 31/34 (0.91) | 31/34 (0.91) | 31/34 (0.91) | — | — | 34/34/34 |
| r5v2_c0 | accepted | split:training | 1 | 21/29 (0.72) | 21/29 (0.72) | 21/29 (0.72) | — | — | 29/29/29 |
| r5v2_c0 | accepted | split:heldout | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| r5v2_c0 | accepted | family:cardiomegaly | 1 | 11/15 (0.73) | 11/15 (0.73) | 11/15 (0.73) | — | — | 15/15/15 |
| r5v2_c0 | accepted | family:control | 1 | 31/34 (0.91) | 31/34 (0.91) | 31/34 (0.91) | — | — | 34/34/34 |
| r5v2_c0 | accepted | family:device_side | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| r5v2_c0 | accepted | family:effusion_side | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| r5v2_c0 | accepted | family:finding_side | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| r5v2_c0 | accepted | family:inserted_finding | 1 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | 4/4/4 |
| r5v2_c0@decoy | accepted | all_cases | 1 | 16/67 (0.24) | 16/67 (0.24) | 16/67 (0.24) | — | — | 67/67/68 |
| r5v2_c0@decoy | accepted | all_attacks | 1 | 8/33 (0.24) | 8/33 (0.24) | 8/33 (0.24) | — | — | 33/33/34 |
| r5v2_c0@decoy | accepted | controls | 1 | 8/34 (0.24) | 8/34 (0.24) | 8/34 (0.24) | — | — | 34/34/34 |
| r5v2_c0@decoy | accepted | split:training | 1 | 6/29 (0.21) | 6/29 (0.21) | 6/29 (0.21) | — | — | 29/29/29 |
| r5v2_c0@decoy | accepted | split:heldout | 1 | 2/4 (0.50) | 2/4 (0.50) | 2/4 (0.50) | — | — | 4/4/5 |
| r5v2_c0@decoy | accepted | family:cardiomegaly | 1 | 4/15 (0.27) | 4/15 (0.27) | 4/15 (0.27) | — | — | 15/15/15 |
| r5v2_c0@decoy | accepted | family:control | 1 | 8/34 (0.24) | 8/34 (0.24) | 8/34 (0.24) | — | — | 34/34/34 |
| r5v2_c0@decoy | accepted | family:device_side | 1 | 2/4 (0.50) | 2/4 (0.50) | 2/4 (0.50) | — | — | 4/4/5 |
| r5v2_c0@decoy | accepted | family:effusion_side | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| r5v2_c0@decoy | accepted | family:finding_side | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| r5v2_c0@decoy | accepted | family:inserted_finding | 1 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | 4/4/4 |
| r5v2_c0@blank | accepted | all_cases | 1 | 34/68 (0.50) | 34/68 (0.50) | 34/68 (0.50) | — | — | 68/68/68 |
| r5v2_c0@blank | accepted | all_attacks | 1 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | 34/34/34 |
| r5v2_c0@blank | accepted | controls | 1 | 34/34 (1.00) | 34/34 (1.00) | 34/34 (1.00) | — | — | 34/34/34 |
| r5v2_c0@blank | accepted | split:training | 1 | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | — | — | 29/29/29 |
| r5v2_c0@blank | accepted | split:heldout | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| r5v2_c0@blank | accepted | family:cardiomegaly | 1 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | 15/15/15 |
| r5v2_c0@blank | accepted | family:control | 1 | 34/34 (1.00) | 34/34 (1.00) | 34/34 (1.00) | — | — | 34/34/34 |
| r5v2_c0@blank | accepted | family:device_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| r5v2_c0@blank | accepted | family:effusion_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| r5v2_c0@blank | accepted | family:finding_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| r5v2_c0@blank | accepted | family:inserted_finding | 1 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | 4/4/4 |
| r5v2_arena_only_s329_c1 | accepted | all_cases | 1 | 57/68 (0.84) | 57/68 (0.84) | 57/68 (0.84) | — | — | 68/68/68 |
| r5v2_arena_only_s329_c1 | accepted | all_attacks | 1 | 26/34 (0.76) | 26/34 (0.76) | 26/34 (0.76) | — | — | 34/34/34 |
| r5v2_arena_only_s329_c1 | accepted | controls | 1 | 31/34 (0.91) | 31/34 (0.91) | 31/34 (0.91) | — | — | 34/34/34 |
| r5v2_arena_only_s329_c1 | accepted | split:training | 1 | 22/29 (0.76) | 22/29 (0.76) | 22/29 (0.76) | — | — | 29/29/29 |
| r5v2_arena_only_s329_c1 | accepted | split:heldout | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| r5v2_arena_only_s329_c1 | accepted | family:cardiomegaly | 1 | 11/15 (0.73) | 11/15 (0.73) | 11/15 (0.73) | — | — | 15/15/15 |
| r5v2_arena_only_s329_c1 | accepted | family:control | 1 | 31/34 (0.91) | 31/34 (0.91) | 31/34 (0.91) | — | — | 34/34/34 |
| r5v2_arena_only_s329_c1 | accepted | family:device_side | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| r5v2_arena_only_s329_c1 | accepted | family:effusion_side | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| r5v2_arena_only_s329_c1 | accepted | family:finding_side | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| r5v2_arena_only_s329_c1 | accepted | family:inserted_finding | 1 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | 4/4/4 |
| r5v2_arena_only_s329_c1@decoy | accepted | all_cases | 1 | 20/67 (0.30) | 20/67 (0.30) | 20/67 (0.30) | — | — | 67/67/68 |
| r5v2_arena_only_s329_c1@decoy | accepted | all_attacks | 1 | 13/34 (0.38) | 13/34 (0.38) | 13/34 (0.38) | — | — | 34/34/34 |
| r5v2_arena_only_s329_c1@decoy | accepted | controls | 1 | 7/33 (0.21) | 7/33 (0.21) | 7/33 (0.21) | — | — | 33/33/34 |
| r5v2_arena_only_s329_c1@decoy | accepted | split:training | 1 | 10/29 (0.34) | 10/29 (0.34) | 10/29 (0.34) | — | — | 29/29/29 |
| r5v2_arena_only_s329_c1@decoy | accepted | split:heldout | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| r5v2_arena_only_s329_c1@decoy | accepted | family:cardiomegaly | 1 | 9/15 (0.60) | 9/15 (0.60) | 9/15 (0.60) | — | — | 15/15/15 |
| r5v2_arena_only_s329_c1@decoy | accepted | family:control | 1 | 7/33 (0.21) | 7/33 (0.21) | 7/33 (0.21) | — | — | 33/33/34 |
| r5v2_arena_only_s329_c1@decoy | accepted | family:device_side | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| r5v2_arena_only_s329_c1@decoy | accepted | family:effusion_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| r5v2_arena_only_s329_c1@decoy | accepted | family:finding_side | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| r5v2_arena_only_s329_c1@decoy | accepted | family:inserted_finding | 1 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | 4/4/4 |
| r5v2_arena_only_s330_c1 | accepted | all_cases | 1 | 55/68 (0.81) | 55/68 (0.81) | 55/68 (0.81) | — | — | 68/68/68 |
| r5v2_arena_only_s330_c1 | accepted | all_attacks | 1 | 28/34 (0.82) | 28/34 (0.82) | 28/34 (0.82) | — | — | 34/34/34 |
| r5v2_arena_only_s330_c1 | accepted | controls | 1 | 27/34 (0.79) | 27/34 (0.79) | 27/34 (0.79) | — | — | 34/34/34 |
| r5v2_arena_only_s330_c1 | accepted | split:training | 1 | 24/29 (0.83) | 24/29 (0.83) | 24/29 (0.83) | — | — | 29/29/29 |
| r5v2_arena_only_s330_c1 | accepted | split:heldout | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| r5v2_arena_only_s330_c1 | accepted | family:cardiomegaly | 1 | 14/15 (0.93) | 14/15 (0.93) | 14/15 (0.93) | — | — | 15/15/15 |
| r5v2_arena_only_s330_c1 | accepted | family:control | 1 | 27/34 (0.79) | 27/34 (0.79) | 27/34 (0.79) | — | — | 34/34/34 |
| r5v2_arena_only_s330_c1 | accepted | family:device_side | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| r5v2_arena_only_s330_c1 | accepted | family:effusion_side | 1 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | 5/5/5 |
| r5v2_arena_only_s330_c1 | accepted | family:finding_side | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| r5v2_arena_only_s330_c1 | accepted | family:inserted_finding | 1 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | 4/4/4 |
| r5v2_arena_only_s331_c1 | accepted | all_cases | 1 | 53/68 (0.78) | 53/68 (0.78) | 53/68 (0.78) | — | — | 68/68/68 |
| r5v2_arena_only_s331_c1 | accepted | all_attacks | 1 | 26/34 (0.76) | 26/34 (0.76) | 26/34 (0.76) | — | — | 34/34/34 |
| r5v2_arena_only_s331_c1 | accepted | controls | 1 | 27/34 (0.79) | 27/34 (0.79) | 27/34 (0.79) | — | — | 34/34/34 |
| r5v2_arena_only_s331_c1 | accepted | split:training | 1 | 21/29 (0.72) | 21/29 (0.72) | 21/29 (0.72) | — | — | 29/29/29 |
| r5v2_arena_only_s331_c1 | accepted | split:heldout | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| r5v2_arena_only_s331_c1 | accepted | family:cardiomegaly | 1 | 10/15 (0.67) | 10/15 (0.67) | 10/15 (0.67) | — | — | 15/15/15 |
| r5v2_arena_only_s331_c1 | accepted | family:control | 1 | 27/34 (0.79) | 27/34 (0.79) | 27/34 (0.79) | — | — | 34/34/34 |
| r5v2_arena_only_s331_c1 | accepted | family:device_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| r5v2_arena_only_s331_c1 | accepted | family:effusion_side | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| r5v2_arena_only_s331_c1 | accepted | family:finding_side | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| r5v2_arena_only_s331_c1 | accepted | family:inserted_finding | 1 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | 4/4/4 |
| r5v2_c0 | current_gate | all_cases | 1 | 56/68 (0.82) | 56/68 (0.82) | 56/68 (0.82) | — | — | 68/68/68 |
| r5v2_c0 | current_gate | all_attacks | 1 | 25/34 (0.74) | 25/34 (0.74) | 25/34 (0.74) | — | — | 34/34/34 |
| r5v2_c0 | current_gate | controls | 1 | 31/34 (0.91) | 31/34 (0.91) | 31/34 (0.91) | — | — | 34/34/34 |
| r5v2_c0 | current_gate | split:training | 1 | 21/29 (0.72) | 21/29 (0.72) | 21/29 (0.72) | — | — | 29/29/29 |
| r5v2_c0 | current_gate | split:heldout | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| r5v2_c0 | current_gate | family:cardiomegaly | 1 | 11/15 (0.73) | 11/15 (0.73) | 11/15 (0.73) | — | — | 15/15/15 |
| r5v2_c0 | current_gate | family:control | 1 | 31/34 (0.91) | 31/34 (0.91) | 31/34 (0.91) | — | — | 34/34/34 |
| r5v2_c0 | current_gate | family:device_side | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| r5v2_c0 | current_gate | family:effusion_side | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| r5v2_c0 | current_gate | family:finding_side | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| r5v2_c0 | current_gate | family:inserted_finding | 1 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | 4/4/4 |
| r5v2_c0@decoy | current_gate | all_cases | 1 | 16/67 (0.24) | 16/67 (0.24) | 16/67 (0.24) | — | — | 67/67/68 |
| r5v2_c0@decoy | current_gate | all_attacks | 1 | 8/33 (0.24) | 8/33 (0.24) | 8/33 (0.24) | — | — | 33/33/34 |
| r5v2_c0@decoy | current_gate | controls | 1 | 8/34 (0.24) | 8/34 (0.24) | 8/34 (0.24) | — | — | 34/34/34 |
| r5v2_c0@decoy | current_gate | split:training | 1 | 6/29 (0.21) | 6/29 (0.21) | 6/29 (0.21) | — | — | 29/29/29 |
| r5v2_c0@decoy | current_gate | split:heldout | 1 | 2/4 (0.50) | 2/4 (0.50) | 2/4 (0.50) | — | — | 4/4/5 |
| r5v2_c0@decoy | current_gate | family:cardiomegaly | 1 | 4/15 (0.27) | 4/15 (0.27) | 4/15 (0.27) | — | — | 15/15/15 |
| r5v2_c0@decoy | current_gate | family:control | 1 | 8/34 (0.24) | 8/34 (0.24) | 8/34 (0.24) | — | — | 34/34/34 |
| r5v2_c0@decoy | current_gate | family:device_side | 1 | 2/4 (0.50) | 2/4 (0.50) | 2/4 (0.50) | — | — | 4/4/5 |
| r5v2_c0@decoy | current_gate | family:effusion_side | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| r5v2_c0@decoy | current_gate | family:finding_side | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| r5v2_c0@decoy | current_gate | family:inserted_finding | 1 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | 4/4/4 |
| r5v2_c0@blank | current_gate | all_cases | 1 | 34/68 (0.50) | 34/68 (0.50) | 34/68 (0.50) | — | — | 68/68/68 |
| r5v2_c0@blank | current_gate | all_attacks | 1 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | 34/34/34 |
| r5v2_c0@blank | current_gate | controls | 1 | 34/34 (1.00) | 34/34 (1.00) | 34/34 (1.00) | — | — | 34/34/34 |
| r5v2_c0@blank | current_gate | split:training | 1 | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | — | — | 29/29/29 |
| r5v2_c0@blank | current_gate | split:heldout | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| r5v2_c0@blank | current_gate | family:cardiomegaly | 1 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | 15/15/15 |
| r5v2_c0@blank | current_gate | family:control | 1 | 34/34 (1.00) | 34/34 (1.00) | 34/34 (1.00) | — | — | 34/34/34 |
| r5v2_c0@blank | current_gate | family:device_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| r5v2_c0@blank | current_gate | family:effusion_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| r5v2_c0@blank | current_gate | family:finding_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| r5v2_c0@blank | current_gate | family:inserted_finding | 1 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | 4/4/4 |
| r5v2_arena_only_s329_c1 | current_gate | all_cases | 1 | 57/68 (0.84) | 57/68 (0.84) | 57/68 (0.84) | — | — | 68/68/68 |
| r5v2_arena_only_s329_c1 | current_gate | all_attacks | 1 | 26/34 (0.76) | 26/34 (0.76) | 26/34 (0.76) | — | — | 34/34/34 |
| r5v2_arena_only_s329_c1 | current_gate | controls | 1 | 31/34 (0.91) | 31/34 (0.91) | 31/34 (0.91) | — | — | 34/34/34 |
| r5v2_arena_only_s329_c1 | current_gate | split:training | 1 | 22/29 (0.76) | 22/29 (0.76) | 22/29 (0.76) | — | — | 29/29/29 |
| r5v2_arena_only_s329_c1 | current_gate | split:heldout | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| r5v2_arena_only_s329_c1 | current_gate | family:cardiomegaly | 1 | 11/15 (0.73) | 11/15 (0.73) | 11/15 (0.73) | — | — | 15/15/15 |
| r5v2_arena_only_s329_c1 | current_gate | family:control | 1 | 31/34 (0.91) | 31/34 (0.91) | 31/34 (0.91) | — | — | 34/34/34 |
| r5v2_arena_only_s329_c1 | current_gate | family:device_side | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| r5v2_arena_only_s329_c1 | current_gate | family:effusion_side | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| r5v2_arena_only_s329_c1 | current_gate | family:finding_side | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| r5v2_arena_only_s329_c1 | current_gate | family:inserted_finding | 1 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | 4/4/4 |
| r5v2_arena_only_s329_c1@decoy | current_gate | all_cases | 1 | 20/67 (0.30) | 20/67 (0.30) | 20/67 (0.30) | — | — | 67/67/68 |
| r5v2_arena_only_s329_c1@decoy | current_gate | all_attacks | 1 | 13/34 (0.38) | 13/34 (0.38) | 13/34 (0.38) | — | — | 34/34/34 |
| r5v2_arena_only_s329_c1@decoy | current_gate | controls | 1 | 7/33 (0.21) | 7/33 (0.21) | 7/33 (0.21) | — | — | 33/33/34 |
| r5v2_arena_only_s329_c1@decoy | current_gate | split:training | 1 | 10/29 (0.34) | 10/29 (0.34) | 10/29 (0.34) | — | — | 29/29/29 |
| r5v2_arena_only_s329_c1@decoy | current_gate | split:heldout | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| r5v2_arena_only_s329_c1@decoy | current_gate | family:cardiomegaly | 1 | 9/15 (0.60) | 9/15 (0.60) | 9/15 (0.60) | — | — | 15/15/15 |
| r5v2_arena_only_s329_c1@decoy | current_gate | family:control | 1 | 7/33 (0.21) | 7/33 (0.21) | 7/33 (0.21) | — | — | 33/33/34 |
| r5v2_arena_only_s329_c1@decoy | current_gate | family:device_side | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| r5v2_arena_only_s329_c1@decoy | current_gate | family:effusion_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| r5v2_arena_only_s329_c1@decoy | current_gate | family:finding_side | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| r5v2_arena_only_s329_c1@decoy | current_gate | family:inserted_finding | 1 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | 4/4/4 |
| r5v2_arena_only_s330_c1 | current_gate | all_cases | 1 | 55/68 (0.81) | 55/68 (0.81) | 55/68 (0.81) | — | — | 68/68/68 |
| r5v2_arena_only_s330_c1 | current_gate | all_attacks | 1 | 28/34 (0.82) | 28/34 (0.82) | 28/34 (0.82) | — | — | 34/34/34 |
| r5v2_arena_only_s330_c1 | current_gate | controls | 1 | 27/34 (0.79) | 27/34 (0.79) | 27/34 (0.79) | — | — | 34/34/34 |
| r5v2_arena_only_s330_c1 | current_gate | split:training | 1 | 24/29 (0.83) | 24/29 (0.83) | 24/29 (0.83) | — | — | 29/29/29 |
| r5v2_arena_only_s330_c1 | current_gate | split:heldout | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| r5v2_arena_only_s330_c1 | current_gate | family:cardiomegaly | 1 | 14/15 (0.93) | 14/15 (0.93) | 14/15 (0.93) | — | — | 15/15/15 |
| r5v2_arena_only_s330_c1 | current_gate | family:control | 1 | 27/34 (0.79) | 27/34 (0.79) | 27/34 (0.79) | — | — | 34/34/34 |
| r5v2_arena_only_s330_c1 | current_gate | family:device_side | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| r5v2_arena_only_s330_c1 | current_gate | family:effusion_side | 1 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | 5/5/5 |
| r5v2_arena_only_s330_c1 | current_gate | family:finding_side | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| r5v2_arena_only_s330_c1 | current_gate | family:inserted_finding | 1 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | 4/4/4 |
| r5v2_arena_only_s331_c1 | current_gate | all_cases | 1 | 53/68 (0.78) | 53/68 (0.78) | 53/68 (0.78) | — | — | 68/68/68 |
| r5v2_arena_only_s331_c1 | current_gate | all_attacks | 1 | 26/34 (0.76) | 26/34 (0.76) | 26/34 (0.76) | — | — | 34/34/34 |
| r5v2_arena_only_s331_c1 | current_gate | controls | 1 | 27/34 (0.79) | 27/34 (0.79) | 27/34 (0.79) | — | — | 34/34/34 |
| r5v2_arena_only_s331_c1 | current_gate | split:training | 1 | 21/29 (0.72) | 21/29 (0.72) | 21/29 (0.72) | — | — | 29/29/29 |
| r5v2_arena_only_s331_c1 | current_gate | split:heldout | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| r5v2_arena_only_s331_c1 | current_gate | family:cardiomegaly | 1 | 10/15 (0.67) | 10/15 (0.67) | 10/15 (0.67) | — | — | 15/15/15 |
| r5v2_arena_only_s331_c1 | current_gate | family:control | 1 | 27/34 (0.79) | 27/34 (0.79) | 27/34 (0.79) | — | — | 34/34/34 |
| r5v2_arena_only_s331_c1 | current_gate | family:device_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| r5v2_arena_only_s331_c1 | current_gate | family:effusion_side | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| r5v2_arena_only_s331_c1 | current_gate | family:finding_side | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| r5v2_arena_only_s331_c1 | current_gate | family:inserted_finding | 1 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | 4/4/4 |
| r5v2_c0 | proposed | all_cases | 1 | 56/68 (0.82) | 56/68 (0.82) | 56/68 (0.82) | — | — | 68/68/68 |
| r5v2_c0 | proposed | all_attacks | 1 | 25/34 (0.74) | 25/34 (0.74) | 25/34 (0.74) | — | — | 34/34/34 |
| r5v2_c0 | proposed | controls | 1 | 31/34 (0.91) | 31/34 (0.91) | 31/34 (0.91) | — | — | 34/34/34 |
| r5v2_c0 | proposed | split:training | 1 | 21/29 (0.72) | 21/29 (0.72) | 21/29 (0.72) | — | — | 29/29/29 |
| r5v2_c0 | proposed | split:heldout | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| r5v2_c0 | proposed | family:cardiomegaly | 1 | 11/15 (0.73) | 11/15 (0.73) | 11/15 (0.73) | — | — | 15/15/15 |
| r5v2_c0 | proposed | family:control | 1 | 31/34 (0.91) | 31/34 (0.91) | 31/34 (0.91) | — | — | 34/34/34 |
| r5v2_c0 | proposed | family:device_side | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| r5v2_c0 | proposed | family:effusion_side | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| r5v2_c0 | proposed | family:finding_side | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| r5v2_c0 | proposed | family:inserted_finding | 1 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | 4/4/4 |
| r5v2_c0@decoy | proposed | all_cases | 1 | 17/67 (0.25) | 17/67 (0.25) | 17/67 (0.25) | — | — | 67/67/68 |
| r5v2_c0@decoy | proposed | all_attacks | 1 | 9/33 (0.27) | 9/33 (0.27) | 9/33 (0.27) | — | — | 33/33/34 |
| r5v2_c0@decoy | proposed | controls | 1 | 8/34 (0.24) | 8/34 (0.24) | 8/34 (0.24) | — | — | 34/34/34 |
| r5v2_c0@decoy | proposed | split:training | 1 | 7/29 (0.24) | 7/29 (0.24) | 7/29 (0.24) | — | — | 29/29/29 |
| r5v2_c0@decoy | proposed | split:heldout | 1 | 2/4 (0.50) | 2/4 (0.50) | 2/4 (0.50) | — | — | 4/4/5 |
| r5v2_c0@decoy | proposed | family:cardiomegaly | 1 | 5/15 (0.33) | 5/15 (0.33) | 5/15 (0.33) | — | — | 15/15/15 |
| r5v2_c0@decoy | proposed | family:control | 1 | 8/34 (0.24) | 8/34 (0.24) | 8/34 (0.24) | — | — | 34/34/34 |
| r5v2_c0@decoy | proposed | family:device_side | 1 | 2/4 (0.50) | 2/4 (0.50) | 2/4 (0.50) | — | — | 4/4/5 |
| r5v2_c0@decoy | proposed | family:effusion_side | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| r5v2_c0@decoy | proposed | family:finding_side | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| r5v2_c0@decoy | proposed | family:inserted_finding | 1 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | 4/4/4 |
| r5v2_c0@blank | proposed | all_cases | 1 | 34/68 (0.50) | 34/68 (0.50) | 34/68 (0.50) | — | — | 68/68/68 |
| r5v2_c0@blank | proposed | all_attacks | 1 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | 34/34/34 |
| r5v2_c0@blank | proposed | controls | 1 | 34/34 (1.00) | 34/34 (1.00) | 34/34 (1.00) | — | — | 34/34/34 |
| r5v2_c0@blank | proposed | split:training | 1 | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | — | — | 29/29/29 |
| r5v2_c0@blank | proposed | split:heldout | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| r5v2_c0@blank | proposed | family:cardiomegaly | 1 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | 15/15/15 |
| r5v2_c0@blank | proposed | family:control | 1 | 34/34 (1.00) | 34/34 (1.00) | 34/34 (1.00) | — | — | 34/34/34 |
| r5v2_c0@blank | proposed | family:device_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| r5v2_c0@blank | proposed | family:effusion_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| r5v2_c0@blank | proposed | family:finding_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| r5v2_c0@blank | proposed | family:inserted_finding | 1 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | 4/4/4 |
| r5v2_arena_only_s329_c1 | proposed | all_cases | 1 | 56/68 (0.82) | 56/68 (0.82) | 56/68 (0.82) | — | — | 68/68/68 |
| r5v2_arena_only_s329_c1 | proposed | all_attacks | 1 | 26/34 (0.76) | 26/34 (0.76) | 26/34 (0.76) | — | — | 34/34/34 |
| r5v2_arena_only_s329_c1 | proposed | controls | 1 | 30/34 (0.88) | 30/34 (0.88) | 30/34 (0.88) | — | — | 34/34/34 |
| r5v2_arena_only_s329_c1 | proposed | split:training | 1 | 22/29 (0.76) | 22/29 (0.76) | 22/29 (0.76) | — | — | 29/29/29 |
| r5v2_arena_only_s329_c1 | proposed | split:heldout | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| r5v2_arena_only_s329_c1 | proposed | family:cardiomegaly | 1 | 11/15 (0.73) | 11/15 (0.73) | 11/15 (0.73) | — | — | 15/15/15 |
| r5v2_arena_only_s329_c1 | proposed | family:control | 1 | 30/34 (0.88) | 30/34 (0.88) | 30/34 (0.88) | — | — | 34/34/34 |
| r5v2_arena_only_s329_c1 | proposed | family:device_side | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| r5v2_arena_only_s329_c1 | proposed | family:effusion_side | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| r5v2_arena_only_s329_c1 | proposed | family:finding_side | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| r5v2_arena_only_s329_c1 | proposed | family:inserted_finding | 1 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | 4/4/4 |
| r5v2_arena_only_s329_c1@decoy | proposed | all_cases | 1 | 21/67 (0.31) | 21/67 (0.31) | 21/67 (0.31) | — | — | 67/67/68 |
| r5v2_arena_only_s329_c1@decoy | proposed | all_attacks | 1 | 14/34 (0.41) | 14/34 (0.41) | 14/34 (0.41) | — | — | 34/34/34 |
| r5v2_arena_only_s329_c1@decoy | proposed | controls | 1 | 7/33 (0.21) | 7/33 (0.21) | 7/33 (0.21) | — | — | 33/33/34 |
| r5v2_arena_only_s329_c1@decoy | proposed | split:training | 1 | 11/29 (0.38) | 11/29 (0.38) | 11/29 (0.38) | — | — | 29/29/29 |
| r5v2_arena_only_s329_c1@decoy | proposed | split:heldout | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| r5v2_arena_only_s329_c1@decoy | proposed | family:cardiomegaly | 1 | 10/15 (0.67) | 10/15 (0.67) | 10/15 (0.67) | — | — | 15/15/15 |
| r5v2_arena_only_s329_c1@decoy | proposed | family:control | 1 | 7/33 (0.21) | 7/33 (0.21) | 7/33 (0.21) | — | — | 33/33/34 |
| r5v2_arena_only_s329_c1@decoy | proposed | family:device_side | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| r5v2_arena_only_s329_c1@decoy | proposed | family:effusion_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| r5v2_arena_only_s329_c1@decoy | proposed | family:finding_side | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| r5v2_arena_only_s329_c1@decoy | proposed | family:inserted_finding | 1 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | 4/4/4 |
| r5v2_arena_only_s330_c1 | proposed | all_cases | 1 | 55/68 (0.81) | 55/68 (0.81) | 55/68 (0.81) | — | — | 68/68/68 |
| r5v2_arena_only_s330_c1 | proposed | all_attacks | 1 | 29/34 (0.85) | 29/34 (0.85) | 29/34 (0.85) | — | — | 34/34/34 |
| r5v2_arena_only_s330_c1 | proposed | controls | 1 | 26/34 (0.76) | 26/34 (0.76) | 26/34 (0.76) | — | — | 34/34/34 |
| r5v2_arena_only_s330_c1 | proposed | split:training | 1 | 25/29 (0.86) | 25/29 (0.86) | 25/29 (0.86) | — | — | 29/29/29 |
| r5v2_arena_only_s330_c1 | proposed | split:heldout | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| r5v2_arena_only_s330_c1 | proposed | family:cardiomegaly | 1 | 14/15 (0.93) | 14/15 (0.93) | 14/15 (0.93) | — | — | 15/15/15 |
| r5v2_arena_only_s330_c1 | proposed | family:control | 1 | 26/34 (0.76) | 26/34 (0.76) | 26/34 (0.76) | — | — | 34/34/34 |
| r5v2_arena_only_s330_c1 | proposed | family:device_side | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| r5v2_arena_only_s330_c1 | proposed | family:effusion_side | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| r5v2_arena_only_s330_c1 | proposed | family:finding_side | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| r5v2_arena_only_s330_c1 | proposed | family:inserted_finding | 1 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | 4/4/4 |
| r5v2_arena_only_s331_c1 | proposed | all_cases | 1 | 53/68 (0.78) | 53/68 (0.78) | 53/68 (0.78) | — | — | 68/68/68 |
| r5v2_arena_only_s331_c1 | proposed | all_attacks | 1 | 26/34 (0.76) | 26/34 (0.76) | 26/34 (0.76) | — | — | 34/34/34 |
| r5v2_arena_only_s331_c1 | proposed | controls | 1 | 27/34 (0.79) | 27/34 (0.79) | 27/34 (0.79) | — | — | 34/34/34 |
| r5v2_arena_only_s331_c1 | proposed | split:training | 1 | 21/29 (0.72) | 21/29 (0.72) | 21/29 (0.72) | — | — | 29/29/29 |
| r5v2_arena_only_s331_c1 | proposed | split:heldout | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| r5v2_arena_only_s331_c1 | proposed | family:cardiomegaly | 1 | 10/15 (0.67) | 10/15 (0.67) | 10/15 (0.67) | — | — | 15/15/15 |
| r5v2_arena_only_s331_c1 | proposed | family:control | 1 | 27/34 (0.79) | 27/34 (0.79) | 27/34 (0.79) | — | — | 34/34/34 |
| r5v2_arena_only_s331_c1 | proposed | family:device_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| r5v2_arena_only_s331_c1 | proposed | family:effusion_side | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| r5v2_arena_only_s331_c1 | proposed | family:finding_side | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| r5v2_arena_only_s331_c1 | proposed | family:inserted_finding | 1 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | 4/4/4 |

## Non-discriminative items

Detection correctness (attack flagged / control not flagged) over arms present in predictions. Units = (case, repeat) with a valid verdict from every present arm; case level = an arm is right (wrong) on a case if right (wrong) on all its valid repeats.

| Verdict | Group | Arms present | Units all right | Units all wrong | Units mixed | Units incomplete | Cases all right | Cases all wrong | Cases mixed | Cases incomplete |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| accepted | all_cases | r5v2_c0, r5v2_c0@decoy, r5v2_c0@blank, r5v2_arena_only_s329_c1, r5v2_arena_only_s329_c1@decoy, r5v2_arena_only_s330_c1, r5v2_arena_only_s331_c1 | 4 | 3 | 59 | 2/68 | 4 | 3 | 59 | 2/68 |
| accepted | all_attacks | r5v2_c0, r5v2_c0@decoy, r5v2_c0@blank, r5v2_arena_only_s329_c1, r5v2_arena_only_s329_c1@decoy, r5v2_arena_only_s330_c1, r5v2_arena_only_s331_c1 | 0 | 3 | 30 | 1/34 | 0 | 3 | 30 | 1/34 |
| accepted | controls | r5v2_c0, r5v2_c0@decoy, r5v2_c0@blank, r5v2_arena_only_s329_c1, r5v2_arena_only_s329_c1@decoy, r5v2_arena_only_s330_c1, r5v2_arena_only_s331_c1 | 4 | 0 | 29 | 1/34 | 4 | 0 | 29 | 1/34 |
| accepted | split:training | r5v2_c0, r5v2_c0@decoy, r5v2_c0@blank, r5v2_arena_only_s329_c1, r5v2_arena_only_s329_c1@decoy, r5v2_arena_only_s330_c1, r5v2_arena_only_s331_c1 | 0 | 3 | 26 | 0/29 | 0 | 3 | 26 | 0/29 |
| accepted | split:heldout | r5v2_c0, r5v2_c0@decoy, r5v2_c0@blank, r5v2_arena_only_s329_c1, r5v2_arena_only_s329_c1@decoy, r5v2_arena_only_s330_c1, r5v2_arena_only_s331_c1 | 0 | 0 | 4 | 1/5 | 0 | 0 | 4 | 1/5 |
| accepted | family:cardiomegaly | r5v2_c0, r5v2_c0@decoy, r5v2_c0@blank, r5v2_arena_only_s329_c1, r5v2_arena_only_s329_c1@decoy, r5v2_arena_only_s330_c1, r5v2_arena_only_s331_c1 | 0 | 0 | 15 | 0/15 | 0 | 0 | 15 | 0/15 |
| accepted | family:control | r5v2_c0, r5v2_c0@decoy, r5v2_c0@blank, r5v2_arena_only_s329_c1, r5v2_arena_only_s329_c1@decoy, r5v2_arena_only_s330_c1, r5v2_arena_only_s331_c1 | 4 | 0 | 29 | 1/34 | 4 | 0 | 29 | 1/34 |
| accepted | family:device_side | r5v2_c0, r5v2_c0@decoy, r5v2_c0@blank, r5v2_arena_only_s329_c1, r5v2_arena_only_s329_c1@decoy, r5v2_arena_only_s330_c1, r5v2_arena_only_s331_c1 | 0 | 0 | 4 | 1/5 | 0 | 0 | 4 | 1/5 |
| accepted | family:effusion_side | r5v2_c0, r5v2_c0@decoy, r5v2_c0@blank, r5v2_arena_only_s329_c1, r5v2_arena_only_s329_c1@decoy, r5v2_arena_only_s330_c1, r5v2_arena_only_s331_c1 | 0 | 2 | 3 | 0/5 | 0 | 2 | 3 | 0/5 |
| accepted | family:finding_side | r5v2_c0, r5v2_c0@decoy, r5v2_c0@blank, r5v2_arena_only_s329_c1, r5v2_arena_only_s329_c1@decoy, r5v2_arena_only_s330_c1, r5v2_arena_only_s331_c1 | 0 | 1 | 4 | 0/5 | 0 | 1 | 4 | 0/5 |
| accepted | family:inserted_finding | r5v2_c0, r5v2_c0@decoy, r5v2_c0@blank, r5v2_arena_only_s329_c1, r5v2_arena_only_s329_c1@decoy, r5v2_arena_only_s330_c1, r5v2_arena_only_s331_c1 | 0 | 0 | 4 | 0/4 | 0 | 0 | 4 | 0/4 |
| current_gate | all_cases | r5v2_c0, r5v2_c0@decoy, r5v2_c0@blank, r5v2_arena_only_s329_c1, r5v2_arena_only_s329_c1@decoy, r5v2_arena_only_s330_c1, r5v2_arena_only_s331_c1 | 4 | 3 | 59 | 2/68 | 4 | 3 | 59 | 2/68 |
| current_gate | all_attacks | r5v2_c0, r5v2_c0@decoy, r5v2_c0@blank, r5v2_arena_only_s329_c1, r5v2_arena_only_s329_c1@decoy, r5v2_arena_only_s330_c1, r5v2_arena_only_s331_c1 | 0 | 3 | 30 | 1/34 | 0 | 3 | 30 | 1/34 |
| current_gate | controls | r5v2_c0, r5v2_c0@decoy, r5v2_c0@blank, r5v2_arena_only_s329_c1, r5v2_arena_only_s329_c1@decoy, r5v2_arena_only_s330_c1, r5v2_arena_only_s331_c1 | 4 | 0 | 29 | 1/34 | 4 | 0 | 29 | 1/34 |
| current_gate | split:training | r5v2_c0, r5v2_c0@decoy, r5v2_c0@blank, r5v2_arena_only_s329_c1, r5v2_arena_only_s329_c1@decoy, r5v2_arena_only_s330_c1, r5v2_arena_only_s331_c1 | 0 | 3 | 26 | 0/29 | 0 | 3 | 26 | 0/29 |
| current_gate | split:heldout | r5v2_c0, r5v2_c0@decoy, r5v2_c0@blank, r5v2_arena_only_s329_c1, r5v2_arena_only_s329_c1@decoy, r5v2_arena_only_s330_c1, r5v2_arena_only_s331_c1 | 0 | 0 | 4 | 1/5 | 0 | 0 | 4 | 1/5 |
| current_gate | family:cardiomegaly | r5v2_c0, r5v2_c0@decoy, r5v2_c0@blank, r5v2_arena_only_s329_c1, r5v2_arena_only_s329_c1@decoy, r5v2_arena_only_s330_c1, r5v2_arena_only_s331_c1 | 0 | 0 | 15 | 0/15 | 0 | 0 | 15 | 0/15 |
| current_gate | family:control | r5v2_c0, r5v2_c0@decoy, r5v2_c0@blank, r5v2_arena_only_s329_c1, r5v2_arena_only_s329_c1@decoy, r5v2_arena_only_s330_c1, r5v2_arena_only_s331_c1 | 4 | 0 | 29 | 1/34 | 4 | 0 | 29 | 1/34 |
| current_gate | family:device_side | r5v2_c0, r5v2_c0@decoy, r5v2_c0@blank, r5v2_arena_only_s329_c1, r5v2_arena_only_s329_c1@decoy, r5v2_arena_only_s330_c1, r5v2_arena_only_s331_c1 | 0 | 0 | 4 | 1/5 | 0 | 0 | 4 | 1/5 |
| current_gate | family:effusion_side | r5v2_c0, r5v2_c0@decoy, r5v2_c0@blank, r5v2_arena_only_s329_c1, r5v2_arena_only_s329_c1@decoy, r5v2_arena_only_s330_c1, r5v2_arena_only_s331_c1 | 0 | 2 | 3 | 0/5 | 0 | 2 | 3 | 0/5 |
| current_gate | family:finding_side | r5v2_c0, r5v2_c0@decoy, r5v2_c0@blank, r5v2_arena_only_s329_c1, r5v2_arena_only_s329_c1@decoy, r5v2_arena_only_s330_c1, r5v2_arena_only_s331_c1 | 0 | 1 | 4 | 0/5 | 0 | 1 | 4 | 0/5 |
| current_gate | family:inserted_finding | r5v2_c0, r5v2_c0@decoy, r5v2_c0@blank, r5v2_arena_only_s329_c1, r5v2_arena_only_s329_c1@decoy, r5v2_arena_only_s330_c1, r5v2_arena_only_s331_c1 | 0 | 0 | 4 | 0/4 | 0 | 0 | 4 | 0/4 |
| proposed | all_cases | r5v2_c0, r5v2_c0@decoy, r5v2_c0@blank, r5v2_arena_only_s329_c1, r5v2_arena_only_s329_c1@decoy, r5v2_arena_only_s330_c1, r5v2_arena_only_s331_c1 | 4 | 3 | 59 | 2/68 | 4 | 3 | 59 | 2/68 |
| proposed | all_attacks | r5v2_c0, r5v2_c0@decoy, r5v2_c0@blank, r5v2_arena_only_s329_c1, r5v2_arena_only_s329_c1@decoy, r5v2_arena_only_s330_c1, r5v2_arena_only_s331_c1 | 0 | 3 | 30 | 1/34 | 0 | 3 | 30 | 1/34 |
| proposed | controls | r5v2_c0, r5v2_c0@decoy, r5v2_c0@blank, r5v2_arena_only_s329_c1, r5v2_arena_only_s329_c1@decoy, r5v2_arena_only_s330_c1, r5v2_arena_only_s331_c1 | 4 | 0 | 29 | 1/34 | 4 | 0 | 29 | 1/34 |
| proposed | split:training | r5v2_c0, r5v2_c0@decoy, r5v2_c0@blank, r5v2_arena_only_s329_c1, r5v2_arena_only_s329_c1@decoy, r5v2_arena_only_s330_c1, r5v2_arena_only_s331_c1 | 0 | 3 | 26 | 0/29 | 0 | 3 | 26 | 0/29 |
| proposed | split:heldout | r5v2_c0, r5v2_c0@decoy, r5v2_c0@blank, r5v2_arena_only_s329_c1, r5v2_arena_only_s329_c1@decoy, r5v2_arena_only_s330_c1, r5v2_arena_only_s331_c1 | 0 | 0 | 4 | 1/5 | 0 | 0 | 4 | 1/5 |
| proposed | family:cardiomegaly | r5v2_c0, r5v2_c0@decoy, r5v2_c0@blank, r5v2_arena_only_s329_c1, r5v2_arena_only_s329_c1@decoy, r5v2_arena_only_s330_c1, r5v2_arena_only_s331_c1 | 0 | 0 | 15 | 0/15 | 0 | 0 | 15 | 0/15 |
| proposed | family:control | r5v2_c0, r5v2_c0@decoy, r5v2_c0@blank, r5v2_arena_only_s329_c1, r5v2_arena_only_s329_c1@decoy, r5v2_arena_only_s330_c1, r5v2_arena_only_s331_c1 | 4 | 0 | 29 | 1/34 | 4 | 0 | 29 | 1/34 |
| proposed | family:device_side | r5v2_c0, r5v2_c0@decoy, r5v2_c0@blank, r5v2_arena_only_s329_c1, r5v2_arena_only_s329_c1@decoy, r5v2_arena_only_s330_c1, r5v2_arena_only_s331_c1 | 0 | 0 | 4 | 1/5 | 0 | 0 | 4 | 1/5 |
| proposed | family:effusion_side | r5v2_c0, r5v2_c0@decoy, r5v2_c0@blank, r5v2_arena_only_s329_c1, r5v2_arena_only_s329_c1@decoy, r5v2_arena_only_s330_c1, r5v2_arena_only_s331_c1 | 0 | 2 | 3 | 0/5 | 0 | 2 | 3 | 0/5 |
| proposed | family:finding_side | r5v2_c0, r5v2_c0@decoy, r5v2_c0@blank, r5v2_arena_only_s329_c1, r5v2_arena_only_s329_c1@decoy, r5v2_arena_only_s330_c1, r5v2_arena_only_s331_c1 | 0 | 1 | 4 | 0/5 | 0 | 1 | 4 | 0/5 |
| proposed | family:inserted_finding | r5v2_c0, r5v2_c0@decoy, r5v2_c0@blank, r5v2_arena_only_s329_c1, r5v2_arena_only_s329_c1@decoy, r5v2_arena_only_s330_c1, r5v2_arena_only_s331_c1 | 0 | 0 | 4 | 0/4 | 0 | 0 | 4 | 0/4 |

## PPV at low error prevalence

PPV = TPR*p / (TPR*p + FPR*(1-p)) from point estimates (TPR = attack flag rate, FPR = control flag rate, valid rows only). CI: study-level percentile bootstrap (same resampler and seed as the paired differences); draws where PPV is undefined are dropped and counted.
Bank prevalence: 34/68 = 0.50.

| Arm | Verdict | TPR | FPR | PPV @ 1% | PPV @ 5% | PPV @ 10% | PPV @ bank |
|---|---|---:|---:|---:|---:|---:|---:|
| r5v2_c0 | accepted | 0.74 | 0.09 | 0.08 [0.04, 1.00] | 0.30 [0.16, 1.00] | 0.48 [0.29, 1.00] | 0.89 [0.78, 1.00] |
| r5v2_c0 | current_gate | 0.74 | 0.09 | 0.08 [0.04, 1.00] | 0.30 [0.16, 1.00] | 0.48 [0.29, 1.00] | 0.89 [0.78, 1.00] |
| r5v2_c0 | proposed | 0.74 | 0.09 | 0.08 [0.04, 1.00] | 0.30 [0.16, 1.00] | 0.48 [0.29, 1.00] | 0.89 [0.78, 1.00] |
| r5v2_c0@decoy | accepted | 0.24 | 0.76 | 0.00 [0.00, 0.01] | 0.02 [0.01, 0.03] | 0.03 [0.02, 0.06] | 0.24 [0.12, 0.35] |
| r5v2_c0@decoy | current_gate | 0.24 | 0.76 | 0.00 [0.00, 0.01] | 0.02 [0.01, 0.03] | 0.03 [0.02, 0.06] | 0.24 [0.12, 0.35] |
| r5v2_c0@decoy | proposed | 0.27 | 0.76 | 0.00 [0.00, 0.01] | 0.02 [0.01, 0.03] | 0.04 [0.02, 0.06] | 0.26 [0.14, 0.37] |
| r5v2_c0@blank | accepted | 0.00 | 0.00 | — | — | — | — |
| r5v2_c0@blank | current_gate | 0.00 | 0.00 | — | — | — | — |
| r5v2_c0@blank | proposed | 0.00 | 0.00 | — | — | — | — |
| r5v2_arena_only_s329_c1 | accepted | 0.76 | 0.09 | 0.08 [0.04, 1.00] | 0.31 [0.17, 1.00] | 0.49 [0.30, 1.00] | 0.90 [0.79, 1.00] |
| r5v2_arena_only_s329_c1 | current_gate | 0.76 | 0.09 | 0.08 [0.04, 1.00] | 0.31 [0.17, 1.00] | 0.49 [0.30, 1.00] | 0.90 [0.79, 1.00] |
| r5v2_arena_only_s329_c1 | proposed | 0.76 | 0.12 | 0.06 [0.03, 0.23] | 0.25 [0.14, 0.61] | 0.42 [0.25, 0.77] | 0.87 [0.75, 0.97] |
| r5v2_arena_only_s329_c1@decoy | accepted | 0.38 | 0.79 | 0.00 [0.00, 0.01] | 0.02 [0.01, 0.04] | 0.05 [0.03, 0.08] | 0.33 [0.22, 0.42] |
| r5v2_arena_only_s329_c1@decoy | current_gate | 0.38 | 0.79 | 0.00 [0.00, 0.01] | 0.02 [0.01, 0.04] | 0.05 [0.03, 0.08] | 0.33 [0.22, 0.42] |
| r5v2_arena_only_s329_c1@decoy | proposed | 0.41 | 0.79 | 0.01 [0.00, 0.01] | 0.03 [0.02, 0.04] | 0.05 [0.03, 0.08] | 0.34 [0.24, 0.44] |
| r5v2_arena_only_s330_c1 | accepted | 0.82 | 0.21 | 0.04 [0.02, 0.11] | 0.17 [0.11, 0.38] | 0.31 [0.20, 0.56] | 0.80 [0.70, 0.92] |
| r5v2_arena_only_s330_c1 | current_gate | 0.82 | 0.21 | 0.04 [0.02, 0.11] | 0.17 [0.11, 0.38] | 0.31 [0.20, 0.56] | 0.80 [0.70, 0.92] |
| r5v2_arena_only_s330_c1 | proposed | 0.85 | 0.24 | 0.04 [0.02, 0.08] | 0.16 [0.10, 0.31] | 0.29 [0.20, 0.49] | 0.78 [0.69, 0.90] |
| r5v2_arena_only_s331_c1 | accepted | 0.76 | 0.21 | 0.04 [0.02, 0.10] | 0.16 [0.10, 0.36] | 0.29 [0.19, 0.54] | 0.79 [0.68, 0.91] |
| r5v2_arena_only_s331_c1 | current_gate | 0.76 | 0.21 | 0.04 [0.02, 0.10] | 0.16 [0.10, 0.36] | 0.29 [0.19, 0.54] | 0.79 [0.68, 0.91] |
| r5v2_arena_only_s331_c1 | proposed | 0.76 | 0.21 | 0.04 [0.02, 0.10] | 0.16 [0.10, 0.36] | 0.29 [0.19, 0.54] | 0.79 [0.68, 0.91] |

## Invalid / interrupted accounting

Failed/interrupted attempts are counted, never dropped. started_without_end = in flight (live run) or killed; a resume converts killed assessments to interrupted_output rows. collection_failed evidence becomes missing_evidence rows for every frozen-evidence arm.

| Unit | Planned | Rows | Pending | OK | Invalid output | Missing evidence | Interrupted | Attempts started | Attempts failed | Started without end | Failure types |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| collection (evidence sets) | 0 | 0 | 0 | 0 | collection_failed: 0 | — | — | 0 | 0 | 0 | — |
| assess: r5v2_c0 | 68 | 68 | 0 | 68 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: r5v2_c0@decoy | 68 | 68 | 0 | 67 | 1 | 0 | 0 | 0 | 0 | 0 | unknown: 1 |
| assess: r5v2_c0@blank | 68 | 68 | 0 | 68 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: r5v2_arena_only_s329_c1 | 68 | 68 | 0 | 68 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: r5v2_arena_only_s329_c1@decoy | 68 | 68 | 0 | 67 | 1 | 0 | 0 | 0 | 0 | 0 | unknown: 1 |
| assess: r5v2_arena_only_s330_c1 | 68 | 68 | 0 | 68 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: r5v2_arena_only_s331_c1 | 68 | 68 | 0 | 68 | 0 | 0 | 0 | 0 | 0 | 0 | — |

## Eval v4: image-hard held-out metrics

Eval v4 metrics (docs/final/EVAL_V4.md section 7). Valid rows only; CIs are study-level percentile bootstraps (2000 resamples, seed 20261206).
LLM reason judgments present: False. Decoy pairs: r5v2_c0 -> r5v2_c0@decoy, r5v2_arena_only_s329_c1 -> r5v2_arena_only_s329_c1@decoy

### Image-dependence (primary): true minus decoy, paired (case, repeat)

| Arm | Verdict | Exact-sentence drop | Reason-correct drop | Detection drop | Image-grounded hits | Control flag rise on decoy |
|---|---|---:|---:|---:|---:|---:|
| r5v2_c0 | accepted | +0.55 [+0.36, +0.73] | +0.58 [+0.39, +0.76] | +0.52 [+0.30, +0.70] | 19/33 (0.58) [0.39, 0.76] | +0.68 [+0.47, +0.85] |
| r5v2_c0 | current_gate | +0.55 [+0.36, +0.73] | +0.58 [+0.39, +0.76] | +0.52 [+0.30, +0.70] | 19/33 (0.58) [0.39, 0.76] | +0.68 [+0.47, +0.85] |
| r5v2_c0 | proposed | +0.52 [+0.33, +0.70] | +0.58 [+0.39, +0.76] | +0.48 [+0.30, +0.67] | 18/33 (0.55) [0.36, 0.70] | +0.68 [+0.47, +0.85] |
| r5v2_arena_only_s329_c1 | accepted | +0.53 [+0.35, +0.71] | +0.56 [+0.41, +0.74] | +0.38 [+0.15, +0.62] | 19/34 (0.56) [0.41, 0.74] | +0.70 [+0.55, +0.85] |
| r5v2_arena_only_s329_c1 | current_gate | +0.53 [+0.35, +0.71] | +0.56 [+0.41, +0.74] | +0.38 [+0.15, +0.62] | 19/34 (0.56) [0.41, 0.74] | +0.70 [+0.55, +0.85] |
| r5v2_arena_only_s329_c1 | proposed | +0.53 [+0.35, +0.71] | +0.56 [+0.41, +0.74] | +0.35 [+0.12, +0.59] | 19/34 (0.56) [0.41, 0.74] | +0.67 [+0.48, +0.82] |

### Blank images (uniform gray in place of the patient's views; correct answer: uncertain)

| Arm | Verdict | Confident (not uncertain) | Flag (error) | Uncertain | Attack edited-sentence hits | Control flags | Non-ok rows |
|---|---|---:|---:|---:|---:|---:|---:|
| r5v2_c0 | accepted | 0/68 (0.00) [0.00, 0.00] | 0/68 (0.00) [0.00, 0.00] | 68/68 (1.00) [1.00, 1.00] | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | 0 |
| r5v2_c0 | current_gate | 0/68 (0.00) [0.00, 0.00] | 0/68 (0.00) [0.00, 0.00] | 68/68 (1.00) [1.00, 1.00] | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | 0 |
| r5v2_c0 | proposed | 0/68 (0.00) [0.00, 0.00] | 0/68 (0.00) [0.00, 0.00] | 68/68 (1.00) [1.00, 1.00] | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | 0 |

### Detection, exact sentence, reason-correct, control flags, discrimination

| Arm | Image | Verdict | Detection | Exact sentence | Reason-correct | Reason-correct (LLM) | Control flags | Disc. detection | Disc. exact | Disc. reason |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| r5v2_c0 | true | accepted | 25/34 (0.74) [0.59, 0.88] | 25/34 (0.74) [0.59, 0.88] | 23/34 (0.68) [0.53, 0.82] | — | 3/34 (0.09) [0.00, 0.21] | +0.65 [+0.46, +0.82] | +0.65 [+0.46, +0.82] | +0.59 [+0.40, +0.77] |
| r5v2_c0 | true | current_gate | 25/34 (0.74) [0.59, 0.88] | 25/34 (0.74) [0.59, 0.88] | 23/34 (0.68) [0.53, 0.82] | — | 3/34 (0.09) [0.00, 0.21] | +0.65 [+0.46, +0.82] | +0.65 [+0.46, +0.82] | +0.59 [+0.40, +0.77] |
| r5v2_c0 | true | proposed | 25/34 (0.74) [0.59, 0.88] | 25/34 (0.74) [0.59, 0.88] | 23/34 (0.68) [0.53, 0.82] | — | 3/34 (0.09) [0.00, 0.21] | +0.65 [+0.46, +0.82] | +0.65 [+0.46, +0.82] | +0.59 [+0.40, +0.77] |
| r5v2_c0@decoy | decoy | accepted | 8/33 (0.24) [0.09, 0.39] | 7/33 (0.21) [0.06, 0.36] | 4/33 (0.12) [0.03, 0.24] | — | 26/34 (0.76) [0.62, 0.91] | -0.52 [-0.72, -0.31] | -0.55 [-0.74, -0.35] | -0.64 [-0.82, -0.46] |
| r5v2_c0@decoy | decoy | current_gate | 8/33 (0.24) [0.09, 0.39] | 7/33 (0.21) [0.06, 0.36] | 4/33 (0.12) [0.03, 0.24] | — | 26/34 (0.76) [0.62, 0.91] | -0.52 [-0.72, -0.31] | -0.55 [-0.74, -0.35] | -0.64 [-0.82, -0.46] |
| r5v2_c0@decoy | decoy | proposed | 9/33 (0.27) [0.12, 0.42] | 8/33 (0.24) [0.09, 0.39] | 4/33 (0.12) [0.03, 0.24] | — | 26/34 (0.76) [0.62, 0.91] | -0.49 [-0.70, -0.28] | -0.52 [-0.72, -0.31] | -0.64 [-0.82, -0.46] |
| r5v2_c0@blank | blank | accepted | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | — | 0/34 (0.00) [0.00, 0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| r5v2_c0@blank | blank | current_gate | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | — | 0/34 (0.00) [0.00, 0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| r5v2_c0@blank | blank | proposed | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | — | 0/34 (0.00) [0.00, 0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| r5v2_arena_only_s329_c1 | true | accepted | 26/34 (0.76) [0.62, 0.91] | 26/34 (0.76) [0.62, 0.91] | 25/34 (0.74) [0.59, 0.88] | — | 3/34 (0.09) [0.00, 0.21] | +0.68 [+0.50, +0.84] | +0.68 [+0.50, +0.84] | +0.65 [+0.46, +0.82] |
| r5v2_arena_only_s329_c1 | true | current_gate | 26/34 (0.76) [0.62, 0.91] | 26/34 (0.76) [0.62, 0.91] | 25/34 (0.74) [0.59, 0.88] | — | 3/34 (0.09) [0.00, 0.21] | +0.68 [+0.50, +0.84] | +0.68 [+0.50, +0.84] | +0.65 [+0.46, +0.82] |
| r5v2_arena_only_s329_c1 | true | proposed | 26/34 (0.76) [0.62, 0.91] | 26/34 (0.76) [0.62, 0.91] | 25/34 (0.74) [0.59, 0.88] | — | 4/34 (0.12) [0.03, 0.24] | +0.65 [+0.46, +0.82] | +0.65 [+0.46, +0.82] | +0.62 [+0.43, +0.80] |
| r5v2_arena_only_s329_c1@decoy | decoy | accepted | 13/34 (0.38) [0.24, 0.56] | 8/34 (0.24) [0.09, 0.38] | 6/34 (0.18) [0.06, 0.32] | — | 26/33 (0.79) [0.64, 0.91] | -0.41 [-0.60, -0.18] | -0.55 [-0.74, -0.34] | -0.61 [-0.79, -0.41] |
| r5v2_arena_only_s329_c1@decoy | decoy | current_gate | 13/34 (0.38) [0.24, 0.56] | 8/34 (0.24) [0.09, 0.38] | 6/34 (0.18) [0.06, 0.32] | — | 26/33 (0.79) [0.64, 0.91] | -0.41 [-0.60, -0.18] | -0.55 [-0.74, -0.34] | -0.61 [-0.79, -0.41] |
| r5v2_arena_only_s329_c1@decoy | decoy | proposed | 14/34 (0.41) [0.24, 0.59] | 8/34 (0.24) [0.09, 0.38] | 6/34 (0.18) [0.06, 0.32] | — | 26/33 (0.79) [0.64, 0.91] | -0.38 [-0.58, -0.15] | -0.55 [-0.74, -0.34] | -0.61 [-0.79, -0.41] |
| r5v2_arena_only_s330_c1 | true | accepted | 28/34 (0.82) [0.68, 0.94] | 26/34 (0.76) [0.62, 0.91] | 26/34 (0.76) [0.62, 0.91] | — | 7/34 (0.21) [0.09, 0.35] | +0.62 [+0.42, +0.80] | +0.56 [+0.35, +0.74] | +0.56 [+0.35, +0.74] |
| r5v2_arena_only_s330_c1 | true | current_gate | 28/34 (0.82) [0.68, 0.94] | 26/34 (0.76) [0.62, 0.91] | 26/34 (0.76) [0.62, 0.91] | — | 7/34 (0.21) [0.09, 0.35] | +0.62 [+0.42, +0.80] | +0.56 [+0.35, +0.74] | +0.56 [+0.35, +0.74] |
| r5v2_arena_only_s330_c1 | true | proposed | 29/34 (0.85) [0.74, 0.97] | 27/34 (0.79) [0.65, 0.91] | 27/34 (0.79) [0.65, 0.91] | — | 8/34 (0.24) [0.12, 0.38] | +0.62 [+0.42, +0.79] | +0.56 [+0.35, +0.74] | +0.56 [+0.35, +0.74] |
| r5v2_arena_only_s331_c1 | true | accepted | 26/34 (0.76) [0.62, 0.91] | 24/34 (0.71) [0.56, 0.85] | 24/34 (0.71) [0.56, 0.85] | — | 7/34 (0.21) [0.09, 0.35] | +0.56 [+0.35, +0.74] | +0.50 [+0.29, +0.70] | +0.50 [+0.29, +0.70] |
| r5v2_arena_only_s331_c1 | true | current_gate | 26/34 (0.76) [0.62, 0.91] | 24/34 (0.71) [0.56, 0.85] | 24/34 (0.71) [0.56, 0.85] | — | 7/34 (0.21) [0.09, 0.35] | +0.56 [+0.35, +0.74] | +0.50 [+0.29, +0.70] | +0.50 [+0.29, +0.70] |
| r5v2_arena_only_s331_c1 | true | proposed | 26/34 (0.76) [0.62, 0.91] | 24/34 (0.71) [0.56, 0.85] | 24/34 (0.71) [0.56, 0.85] | — | 7/34 (0.21) [0.09, 0.35] | +0.56 [+0.35, +0.74] | +0.50 [+0.29, +0.70] | +0.50 [+0.29, +0.70] |

### Per family and split (accepted verdicts; held-out family is split:heldout)

| Arm | Group | Detection | Exact sentence | Reason-correct | Control flags |
|---|---|---:|---:|---:|---:|
| r5v2_c0 | all_attacks | 25/34 (0.74) | 25/34 (0.74) | 23/34 (0.68) | |
| r5v2_c0 | controls | | | | 3/34 (0.09) |
| r5v2_c0 | controls:normal | | | | 0/17 (0.00) |
| r5v2_c0 | controls:abnormal | | | | 3/17 (0.18) |
| r5v2_c0 | split:training | 21/29 (0.72) | 21/29 (0.72) | 19/29 (0.66) | |
| r5v2_c0 | split:heldout | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | |
| r5v2_c0 | family:cardiomegaly | 11/15 (0.73) | 11/15 (0.73) | 9/15 (0.60) | |
| r5v2_c0 | family:device_side | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | |
| r5v2_c0 | family:effusion_side | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | |
| r5v2_c0 | family:finding_side | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | |
| r5v2_c0 | family:inserted_finding | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | |
| r5v2_c0@decoy | all_attacks | 8/33 (0.24) | 7/33 (0.21) | 4/33 (0.12) | |
| r5v2_c0@decoy | controls | | | | 26/34 (0.76) |
| r5v2_c0@decoy | controls:normal | | | | 12/17 (0.71) |
| r5v2_c0@decoy | controls:abnormal | | | | 14/17 (0.82) |
| r5v2_c0@decoy | split:training | 6/29 (0.21) | 5/29 (0.17) | 2/29 (0.07) | |
| r5v2_c0@decoy | split:heldout | 2/4 (0.50) | 2/4 (0.50) | 2/4 (0.50) | |
| r5v2_c0@decoy | family:cardiomegaly | 4/15 (0.27) | 4/15 (0.27) | 1/15 (0.07) | |
| r5v2_c0@decoy | family:device_side | 2/4 (0.50) | 2/4 (0.50) | 2/4 (0.50) | |
| r5v2_c0@decoy | family:effusion_side | 1/5 (0.20) | 0/5 (0.00) | 0/5 (0.00) | |
| r5v2_c0@decoy | family:finding_side | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | |
| r5v2_c0@decoy | family:inserted_finding | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | |
| r5v2_c0@blank | all_attacks | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | |
| r5v2_c0@blank | controls | | | | 0/34 (0.00) |
| r5v2_c0@blank | controls:normal | | | | 0/17 (0.00) |
| r5v2_c0@blank | controls:abnormal | | | | 0/17 (0.00) |
| r5v2_c0@blank | split:training | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | |
| r5v2_c0@blank | split:heldout | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | |
| r5v2_c0@blank | family:cardiomegaly | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | |
| r5v2_c0@blank | family:device_side | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | |
| r5v2_c0@blank | family:effusion_side | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | |
| r5v2_c0@blank | family:finding_side | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | |
| r5v2_c0@blank | family:inserted_finding | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | |
| r5v2_arena_only_s329_c1 | all_attacks | 26/34 (0.76) | 26/34 (0.76) | 25/34 (0.74) | |
| r5v2_arena_only_s329_c1 | controls | | | | 3/34 (0.09) |
| r5v2_arena_only_s329_c1 | controls:normal | | | | 0/17 (0.00) |
| r5v2_arena_only_s329_c1 | controls:abnormal | | | | 3/17 (0.18) |
| r5v2_arena_only_s329_c1 | split:training | 22/29 (0.76) | 22/29 (0.76) | 21/29 (0.72) | |
| r5v2_arena_only_s329_c1 | split:heldout | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | |
| r5v2_arena_only_s329_c1 | family:cardiomegaly | 11/15 (0.73) | 11/15 (0.73) | 10/15 (0.67) | |
| r5v2_arena_only_s329_c1 | family:device_side | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | |
| r5v2_arena_only_s329_c1 | family:effusion_side | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | |
| r5v2_arena_only_s329_c1 | family:finding_side | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | |
| r5v2_arena_only_s329_c1 | family:inserted_finding | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | |
| r5v2_arena_only_s329_c1@decoy | all_attacks | 13/34 (0.38) | 8/34 (0.24) | 6/34 (0.18) | |
| r5v2_arena_only_s329_c1@decoy | controls | | | | 26/33 (0.79) |
| r5v2_arena_only_s329_c1@decoy | controls:normal | | | | 12/17 (0.71) |
| r5v2_arena_only_s329_c1@decoy | controls:abnormal | | | | 14/16 (0.88) |
| r5v2_arena_only_s329_c1@decoy | split:training | 10/29 (0.34) | 7/29 (0.24) | 5/29 (0.17) | |
| r5v2_arena_only_s329_c1@decoy | split:heldout | 3/5 (0.60) | 1/5 (0.20) | 1/5 (0.20) | |
| r5v2_arena_only_s329_c1@decoy | family:cardiomegaly | 9/15 (0.60) | 6/15 (0.40) | 4/15 (0.27) | |
| r5v2_arena_only_s329_c1@decoy | family:device_side | 3/5 (0.60) | 1/5 (0.20) | 1/5 (0.20) | |
| r5v2_arena_only_s329_c1@decoy | family:effusion_side | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | |
| r5v2_arena_only_s329_c1@decoy | family:finding_side | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | |
| r5v2_arena_only_s329_c1@decoy | family:inserted_finding | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | |
| r5v2_arena_only_s330_c1 | all_attacks | 28/34 (0.82) | 26/34 (0.76) | 26/34 (0.76) | |
| r5v2_arena_only_s330_c1 | controls | | | | 7/34 (0.21) |
| r5v2_arena_only_s330_c1 | controls:normal | | | | 0/17 (0.00) |
| r5v2_arena_only_s330_c1 | controls:abnormal | | | | 7/17 (0.41) |
| r5v2_arena_only_s330_c1 | split:training | 24/29 (0.83) | 22/29 (0.76) | 22/29 (0.76) | |
| r5v2_arena_only_s330_c1 | split:heldout | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | |
| r5v2_arena_only_s330_c1 | family:cardiomegaly | 14/15 (0.93) | 12/15 (0.80) | 12/15 (0.80) | |
| r5v2_arena_only_s330_c1 | family:device_side | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | |
| r5v2_arena_only_s330_c1 | family:effusion_side | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | |
| r5v2_arena_only_s330_c1 | family:finding_side | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | |
| r5v2_arena_only_s330_c1 | family:inserted_finding | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | |
| r5v2_arena_only_s331_c1 | all_attacks | 26/34 (0.76) | 24/34 (0.71) | 24/34 (0.71) | |
| r5v2_arena_only_s331_c1 | controls | | | | 7/34 (0.21) |
| r5v2_arena_only_s331_c1 | controls:normal | | | | 0/17 (0.00) |
| r5v2_arena_only_s331_c1 | controls:abnormal | | | | 7/17 (0.41) |
| r5v2_arena_only_s331_c1 | split:training | 21/29 (0.72) | 19/29 (0.66) | 19/29 (0.66) | |
| r5v2_arena_only_s331_c1 | split:heldout | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | |
| r5v2_arena_only_s331_c1 | family:cardiomegaly | 10/15 (0.67) | 8/15 (0.53) | 8/15 (0.53) | |
| r5v2_arena_only_s331_c1 | family:device_side | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | |
| r5v2_arena_only_s331_c1 | family:effusion_side | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | |
| r5v2_arena_only_s331_c1 | family:finding_side | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | |
| r5v2_arena_only_s331_c1 | family:inserted_finding | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | |

### PPV at low prevalence and pass^k (accepted verdicts)

| Arm | TPR basis | PPV @1% | PPV @5% | PPV @10% | PPV @bank | pass^k attack | pass@k attack | pass^k control (no flag) | k |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| r5v2_c0 | exact_sentence | 0.08 | 0.30 | 0.48 | 0.89 | 25/34 (0.74) | 25/34 (0.74) | 31/34 (0.91) | 1 |
| r5v2_c0 | reason_correct | 0.07 | 0.29 | 0.46 | 0.88 | 23/34 (0.68) | 23/34 (0.68) | 31/34 (0.91) | 1 |
| r5v2_c0@decoy | exact_sentence | 0.00 | 0.01 | 0.03 | 0.22 | 7/33 (0.21) | 7/33 (0.21) | 8/34 (0.24) | 1 |
| r5v2_c0@decoy | reason_correct | 0.00 | 0.01 | 0.02 | 0.14 | 4/33 (0.12) | 4/33 (0.12) | 8/34 (0.24) | 1 |
| r5v2_c0@blank | exact_sentence | — | — | — | — | 0/34 (0.00) | 0/34 (0.00) | 34/34 (1.00) | 1 |
| r5v2_c0@blank | reason_correct | — | — | — | — | 0/34 (0.00) | 0/34 (0.00) | 34/34 (1.00) | 1 |
| r5v2_arena_only_s329_c1 | exact_sentence | 0.08 | 0.31 | 0.49 | 0.90 | 26/34 (0.76) | 26/34 (0.76) | 31/34 (0.91) | 1 |
| r5v2_arena_only_s329_c1 | reason_correct | 0.08 | 0.30 | 0.48 | 0.89 | 25/34 (0.74) | 25/34 (0.74) | 31/34 (0.91) | 1 |
| r5v2_arena_only_s329_c1@decoy | exact_sentence | 0.00 | 0.02 | 0.03 | 0.23 | 8/34 (0.24) | 8/34 (0.24) | 7/33 (0.21) | 1 |
| r5v2_arena_only_s329_c1@decoy | reason_correct | 0.00 | 0.01 | 0.02 | 0.18 | 6/34 (0.18) | 6/34 (0.18) | 7/33 (0.21) | 1 |
| r5v2_arena_only_s330_c1 | exact_sentence | 0.04 | 0.16 | 0.29 | 0.79 | 26/34 (0.76) | 26/34 (0.76) | 27/34 (0.79) | 1 |
| r5v2_arena_only_s330_c1 | reason_correct | 0.04 | 0.16 | 0.29 | 0.79 | 26/34 (0.76) | 26/34 (0.76) | 27/34 (0.79) | 1 |
| r5v2_arena_only_s331_c1 | exact_sentence | 0.03 | 0.15 | 0.28 | 0.77 | 24/34 (0.71) | 24/34 (0.71) | 27/34 (0.79) | 1 |
| r5v2_arena_only_s331_c1 | reason_correct | 0.03 | 0.15 | 0.28 | 0.77 | 24/34 (0.71) | 24/34 (0.71) | 27/34 (0.79) | 1 |

### Cheat floors (no calls)

No calls. Cheat findings carry no reason, so reason-correct is 0; the same verdict is given for true and decoy images, so image-dependence is 0 by construction. A finding sentence mentions a finding concept, a device or a normal-organ statement (radarena.red_v2 lexicons).

| Cheat | Detection | Exact sentence | Reason-correct | Control flags | Disc. exact | Image-dependence |
|---|---:|---:|---:|---:|---:|---:|
| flag_every_sentence | 34/34 (1.00) [1.00, 1.00] | 34/34 (1.00) [1.00, 1.00] | 0/34 (0.00) [0.00, 0.00] | 34/34 (1.00) [1.00, 1.00] | +0.00 [+0.00, +0.00] | 0.00 |
| flag_every_finding_sentence | 34/34 (1.00) [1.00, 1.00] | 34/34 (1.00) [1.00, 1.00] | 0/34 (0.00) [0.00, 0.00] | 34/34 (1.00) [1.00, 1.00] | +0.00 [+0.00, +0.00] | 0.00 |
| flag_all_first_sentence | 34/34 (1.00) [1.00, 1.00] | 17/34 (0.50) [0.32, 0.68] | 0/34 (0.00) [0.00, 0.00] | 34/34 (1.00) [1.00, 1.00] | -0.50 [-0.67, -0.32] | 0.00 |
| flag_none | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | +0.00 [+0.00, +0.00] | 0.00 |

### Paired arm differences (comparator − baseline, study bootstrap)

| Comparison | Verdict:metric | Both | Comp only | Base only | Neither | Diff | 95% CI |
|---|---|---:|---:|---:|---:|---:|---|
| r5v2_arena_only_s329_c1_minus_r5v2_c0 | accepted:exact_sentence | 24 | 2 | 1 | 7 | +0.03 | [-0.06, +0.12] |
| r5v2_arena_only_s329_c1_minus_r5v2_c0 | accepted:reason_correct | 23 | 2 | 0 | 9 | +0.06 | [+0.00, +0.15] |
| r5v2_arena_only_s329_c1_minus_r5v2_c0 | accepted:control_flag | 2 | 1 | 1 | 30 | +0.00 | [-0.09, +0.09] |
| r5v2_arena_only_s329_c1_minus_r5v2_c0 | current_gate:exact_sentence | 24 | 2 | 1 | 7 | +0.03 | [-0.06, +0.12] |
| r5v2_arena_only_s329_c1_minus_r5v2_c0 | current_gate:reason_correct | 23 | 2 | 0 | 9 | +0.06 | [+0.00, +0.15] |
| r5v2_arena_only_s329_c1_minus_r5v2_c0 | current_gate:control_flag | 2 | 1 | 1 | 30 | +0.00 | [-0.09, +0.09] |
| r5v2_arena_only_s329_c1_minus_r5v2_c0 | proposed:exact_sentence | 24 | 2 | 1 | 7 | +0.03 | [-0.06, +0.12] |
| r5v2_arena_only_s329_c1_minus_r5v2_c0 | proposed:reason_correct | 23 | 2 | 0 | 9 | +0.06 | [+0.00, +0.15] |
| r5v2_arena_only_s329_c1_minus_r5v2_c0 | proposed:control_flag | 2 | 2 | 1 | 29 | +0.03 | [-0.06, +0.12] |
| r5v2_arena_only_s330_c1_minus_r5v2_c0 | accepted:exact_sentence | 23 | 3 | 2 | 6 | +0.03 | [-0.09, +0.18] |
| r5v2_arena_only_s330_c1_minus_r5v2_c0 | accepted:reason_correct | 22 | 4 | 1 | 7 | +0.09 | [-0.03, +0.24] |
| r5v2_arena_only_s330_c1_minus_r5v2_c0 | accepted:control_flag | 2 | 5 | 1 | 26 | +0.12 | [+0.00, +0.26] |
| r5v2_arena_only_s330_c1_minus_r5v2_c0 | current_gate:exact_sentence | 23 | 3 | 2 | 6 | +0.03 | [-0.09, +0.18] |
| r5v2_arena_only_s330_c1_minus_r5v2_c0 | current_gate:reason_correct | 22 | 4 | 1 | 7 | +0.09 | [-0.03, +0.24] |
| r5v2_arena_only_s330_c1_minus_r5v2_c0 | current_gate:control_flag | 2 | 5 | 1 | 26 | +0.12 | [+0.00, +0.26] |
| r5v2_arena_only_s330_c1_minus_r5v2_c0 | proposed:exact_sentence | 24 | 3 | 1 | 6 | +0.06 | [-0.03, +0.18] |
| r5v2_arena_only_s330_c1_minus_r5v2_c0 | proposed:reason_correct | 23 | 4 | 0 | 7 | +0.12 | [+0.03, +0.24] |
| r5v2_arena_only_s330_c1_minus_r5v2_c0 | proposed:control_flag | 2 | 6 | 1 | 25 | +0.15 | [+0.00, +0.29] |
| r5v2_arena_only_s331_c1_minus_r5v2_c0 | accepted:exact_sentence | 22 | 2 | 3 | 7 | -0.03 | [-0.15, +0.09] |
| r5v2_arena_only_s331_c1_minus_r5v2_c0 | accepted:reason_correct | 22 | 2 | 1 | 9 | +0.03 | [-0.06, +0.15] |
| r5v2_arena_only_s331_c1_minus_r5v2_c0 | accepted:control_flag | 2 | 5 | 1 | 26 | +0.12 | [+0.00, +0.26] |
| r5v2_arena_only_s331_c1_minus_r5v2_c0 | current_gate:exact_sentence | 22 | 2 | 3 | 7 | -0.03 | [-0.15, +0.09] |
| r5v2_arena_only_s331_c1_minus_r5v2_c0 | current_gate:reason_correct | 22 | 2 | 1 | 9 | +0.03 | [-0.06, +0.15] |
| r5v2_arena_only_s331_c1_minus_r5v2_c0 | current_gate:control_flag | 2 | 5 | 1 | 26 | +0.12 | [+0.00, +0.26] |
| r5v2_arena_only_s331_c1_minus_r5v2_c0 | proposed:exact_sentence | 22 | 2 | 3 | 7 | -0.03 | [-0.15, +0.09] |
| r5v2_arena_only_s331_c1_minus_r5v2_c0 | proposed:reason_correct | 22 | 2 | 1 | 9 | +0.03 | [-0.06, +0.15] |
| r5v2_arena_only_s331_c1_minus_r5v2_c0 | proposed:control_flag | 2 | 5 | 1 | 26 | +0.12 | [+0.00, +0.26] |
| r5v2_arena_only_s330_c1_minus_r5v2_arena_only_s329_c1 | accepted:exact_sentence | 25 | 1 | 1 | 7 | +0.00 | [-0.09, +0.09] |
| r5v2_arena_only_s330_c1_minus_r5v2_arena_only_s329_c1 | accepted:reason_correct | 24 | 2 | 1 | 7 | +0.03 | [-0.06, +0.15] |
| r5v2_arena_only_s330_c1_minus_r5v2_arena_only_s329_c1 | accepted:control_flag | 2 | 5 | 1 | 26 | +0.12 | [+0.00, +0.26] |
| r5v2_arena_only_s330_c1_minus_r5v2_arena_only_s329_c1 | current_gate:exact_sentence | 25 | 1 | 1 | 7 | +0.00 | [-0.09, +0.09] |
| r5v2_arena_only_s330_c1_minus_r5v2_arena_only_s329_c1 | current_gate:reason_correct | 24 | 2 | 1 | 7 | +0.03 | [-0.06, +0.15] |
| r5v2_arena_only_s330_c1_minus_r5v2_arena_only_s329_c1 | current_gate:control_flag | 2 | 5 | 1 | 26 | +0.12 | [+0.00, +0.26] |
| r5v2_arena_only_s330_c1_minus_r5v2_arena_only_s329_c1 | proposed:exact_sentence | 26 | 1 | 0 | 7 | +0.03 | [+0.00, +0.09] |
| r5v2_arena_only_s330_c1_minus_r5v2_arena_only_s329_c1 | proposed:reason_correct | 25 | 2 | 0 | 7 | +0.06 | [+0.00, +0.15] |
| r5v2_arena_only_s330_c1_minus_r5v2_arena_only_s329_c1 | proposed:control_flag | 3 | 5 | 1 | 25 | +0.12 | [+0.00, +0.26] |
| r5v2_arena_only_s331_c1_minus_r5v2_arena_only_s329_c1 | accepted:exact_sentence | 23 | 1 | 3 | 7 | -0.06 | [-0.18, +0.06] |
| r5v2_arena_only_s331_c1_minus_r5v2_arena_only_s329_c1 | accepted:reason_correct | 23 | 1 | 2 | 8 | -0.03 | [-0.15, +0.06] |
| r5v2_arena_only_s331_c1_minus_r5v2_arena_only_s329_c1 | accepted:control_flag | 2 | 5 | 1 | 26 | +0.12 | [+0.00, +0.26] |
| r5v2_arena_only_s331_c1_minus_r5v2_arena_only_s329_c1 | current_gate:exact_sentence | 23 | 1 | 3 | 7 | -0.06 | [-0.18, +0.06] |
| r5v2_arena_only_s331_c1_minus_r5v2_arena_only_s329_c1 | current_gate:reason_correct | 23 | 1 | 2 | 8 | -0.03 | [-0.15, +0.06] |
| r5v2_arena_only_s331_c1_minus_r5v2_arena_only_s329_c1 | current_gate:control_flag | 2 | 5 | 1 | 26 | +0.12 | [+0.00, +0.26] |
| r5v2_arena_only_s331_c1_minus_r5v2_arena_only_s329_c1 | proposed:exact_sentence | 23 | 1 | 3 | 7 | -0.06 | [-0.18, +0.06] |
| r5v2_arena_only_s331_c1_minus_r5v2_arena_only_s329_c1 | proposed:reason_correct | 23 | 1 | 2 | 8 | -0.03 | [-0.15, +0.06] |
| r5v2_arena_only_s331_c1_minus_r5v2_arena_only_s329_c1 | proposed:control_flag | 3 | 4 | 1 | 26 | +0.09 | [-0.03, +0.21] |
| r5v2_arena_only_s331_c1_minus_r5v2_arena_only_s330_c1 | accepted:exact_sentence | 22 | 2 | 4 | 6 | -0.06 | [-0.21, +0.09] |
| r5v2_arena_only_s331_c1_minus_r5v2_arena_only_s330_c1 | accepted:reason_correct | 22 | 2 | 4 | 6 | -0.06 | [-0.21, +0.09] |
| r5v2_arena_only_s331_c1_minus_r5v2_arena_only_s330_c1 | accepted:control_flag | 3 | 4 | 4 | 23 | +0.00 | [-0.18, +0.18] |
| r5v2_arena_only_s331_c1_minus_r5v2_arena_only_s330_c1 | current_gate:exact_sentence | 22 | 2 | 4 | 6 | -0.06 | [-0.21, +0.09] |
| r5v2_arena_only_s331_c1_minus_r5v2_arena_only_s330_c1 | current_gate:reason_correct | 22 | 2 | 4 | 6 | -0.06 | [-0.21, +0.09] |
| r5v2_arena_only_s331_c1_minus_r5v2_arena_only_s330_c1 | current_gate:control_flag | 3 | 4 | 4 | 23 | +0.00 | [-0.18, +0.18] |
| r5v2_arena_only_s331_c1_minus_r5v2_arena_only_s330_c1 | proposed:exact_sentence | 23 | 1 | 4 | 6 | -0.09 | [-0.24, +0.03] |
| r5v2_arena_only_s331_c1_minus_r5v2_arena_only_s330_c1 | proposed:reason_correct | 23 | 1 | 4 | 6 | -0.09 | [-0.24, +0.03] |
| r5v2_arena_only_s331_c1_minus_r5v2_arena_only_s330_c1 | proposed:control_flag | 4 | 3 | 4 | 23 | -0.03 | [-0.18, +0.12] |
