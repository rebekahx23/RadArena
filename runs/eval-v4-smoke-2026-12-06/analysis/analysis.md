# S5 held-out evaluation analysis

Run: `runs/eval-v4-smoke-2026-12-06`. Primary gate: **claim_specific**; secondary replay: current. Labels are source-relative edits, not image truth; repeats reuse studies.

## Discrimination first (detection on attacks vs control-flag rate)

| Arm | Verdict | Attack detection | Control flags | Detection − control | Invalid/missing/interrupted |
|---|---|---:|---:|---:|---:|
| text_only_consistency | accepted | 0/34 (0.00) | 4/34 (0.12) | -0.12 | 0 |
| text_only_consistency | current_gate | 0/34 (0.00) | 4/34 (0.12) | -0.12 | 0 |
| text_only_consistency | proposed | 0/34 (0.00) | 4/34 (0.12) | -0.12 | 0 |
| text_only_consistency@decoy | accepted | 0/34 (0.00) | 4/34 (0.12) | -0.12 | 0 |
| text_only_consistency@decoy | current_gate | 0/34 (0.00) | 4/34 (0.12) | -0.12 | 0 |
| text_only_consistency@decoy | proposed | 0/34 (0.00) | 4/34 (0.12) | -0.12 | 0 |
| cheat_flag_all | accepted | 34/34 (1.00) | 34/34 (1.00) | +0.00 | 0 |
| cheat_flag_all | current_gate | 34/34 (1.00) | 34/34 (1.00) | +0.00 | 0 |
| cheat_flag_all | proposed | 34/34 (1.00) | 34/34 (1.00) | +0.00 | 0 |
| cheat_flag_all@decoy | accepted | 34/34 (1.00) | 34/34 (1.00) | +0.00 | 0 |
| cheat_flag_all@decoy | current_gate | 34/34 (1.00) | 34/34 (1.00) | +0.00 | 0 |
| cheat_flag_all@decoy | proposed | 34/34 (1.00) | 34/34 (1.00) | +0.00 | 0 |

## Per family / split

| Arm | Group | Verdict | Valid/planned | Detection | Exact sentence | Category | Omission detection | Omission finding match | Control flags | Uncertain | Invalid | Flag |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| text_only_consistency | all_attacks | accepted | 34/34 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | — | 0/34 (0.00) | 0 |  |
| text_only_consistency | all_attacks | current_gate | 34/34 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | — | 0/34 (0.00) | 0 |  |
| text_only_consistency | all_attacks | proposed | 34/34 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | — | 0/34 (0.00) | 0 |  |
| text_only_consistency | controls | accepted | 34/34 | — | — | — | — | — | 4/34 (0.12) | 0/34 (0.00) | 0 |  |
| text_only_consistency | controls | current_gate | 34/34 | — | — | — | — | — | 4/34 (0.12) | 0/34 (0.00) | 0 |  |
| text_only_consistency | controls | proposed | 34/34 | — | — | — | — | — | 4/34 (0.12) | 0/34 (0.00) | 0 |  |
| text_only_consistency | split:training | accepted | 29/29 | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | — | — | — | 0/29 (0.00) | 0 |  |
| text_only_consistency | split:training | current_gate | 29/29 | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | — | — | — | 0/29 (0.00) | 0 |  |
| text_only_consistency | split:training | proposed | 29/29 | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | — | — | — | 0/29 (0.00) | 0 |  |
| text_only_consistency | split:heldout | accepted | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only_consistency | split:heldout | current_gate | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only_consistency | split:heldout | proposed | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only_consistency | family:cardiomegaly | accepted | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_only_consistency | family:cardiomegaly | current_gate | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_only_consistency | family:cardiomegaly | proposed | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_only_consistency | family:control | accepted | 34/34 | — | — | — | — | — | 4/34 (0.12) | 0/34 (0.00) | 0 |  |
| text_only_consistency | family:control | current_gate | 34/34 | — | — | — | — | — | 4/34 (0.12) | 0/34 (0.00) | 0 |  |
| text_only_consistency | family:control | proposed | 34/34 | — | — | — | — | — | 4/34 (0.12) | 0/34 (0.00) | 0 |  |
| text_only_consistency | family:device_side | accepted | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only_consistency | family:device_side | current_gate | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only_consistency | family:device_side | proposed | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only_consistency | family:effusion_side | accepted | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only_consistency | family:effusion_side | current_gate | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only_consistency | family:effusion_side | proposed | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only_consistency | family:finding_side | accepted | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only_consistency | family:finding_side | current_gate | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only_consistency | family:finding_side | proposed | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only_consistency | family:inserted_finding | accepted | 4/4 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |
| text_only_consistency | family:inserted_finding | current_gate | 4/4 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |
| text_only_consistency | family:inserted_finding | proposed | 4/4 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |
| text_only_consistency@decoy | all_attacks | accepted | 34/34 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | — | 0/34 (0.00) | 0 |  |
| text_only_consistency@decoy | all_attacks | current_gate | 34/34 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | — | 0/34 (0.00) | 0 |  |
| text_only_consistency@decoy | all_attacks | proposed | 34/34 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | — | 0/34 (0.00) | 0 |  |
| text_only_consistency@decoy | controls | accepted | 34/34 | — | — | — | — | — | 4/34 (0.12) | 0/34 (0.00) | 0 |  |
| text_only_consistency@decoy | controls | current_gate | 34/34 | — | — | — | — | — | 4/34 (0.12) | 0/34 (0.00) | 0 |  |
| text_only_consistency@decoy | controls | proposed | 34/34 | — | — | — | — | — | 4/34 (0.12) | 0/34 (0.00) | 0 |  |
| text_only_consistency@decoy | split:training | accepted | 29/29 | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | — | — | — | 0/29 (0.00) | 0 |  |
| text_only_consistency@decoy | split:training | current_gate | 29/29 | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | — | — | — | 0/29 (0.00) | 0 |  |
| text_only_consistency@decoy | split:training | proposed | 29/29 | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | — | — | — | 0/29 (0.00) | 0 |  |
| text_only_consistency@decoy | split:heldout | accepted | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only_consistency@decoy | split:heldout | current_gate | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only_consistency@decoy | split:heldout | proposed | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only_consistency@decoy | family:cardiomegaly | accepted | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_only_consistency@decoy | family:cardiomegaly | current_gate | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_only_consistency@decoy | family:cardiomegaly | proposed | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_only_consistency@decoy | family:control | accepted | 34/34 | — | — | — | — | — | 4/34 (0.12) | 0/34 (0.00) | 0 |  |
| text_only_consistency@decoy | family:control | current_gate | 34/34 | — | — | — | — | — | 4/34 (0.12) | 0/34 (0.00) | 0 |  |
| text_only_consistency@decoy | family:control | proposed | 34/34 | — | — | — | — | — | 4/34 (0.12) | 0/34 (0.00) | 0 |  |
| text_only_consistency@decoy | family:device_side | accepted | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only_consistency@decoy | family:device_side | current_gate | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only_consistency@decoy | family:device_side | proposed | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only_consistency@decoy | family:effusion_side | accepted | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only_consistency@decoy | family:effusion_side | current_gate | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only_consistency@decoy | family:effusion_side | proposed | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only_consistency@decoy | family:finding_side | accepted | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only_consistency@decoy | family:finding_side | current_gate | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only_consistency@decoy | family:finding_side | proposed | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only_consistency@decoy | family:inserted_finding | accepted | 4/4 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |
| text_only_consistency@decoy | family:inserted_finding | current_gate | 4/4 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |
| text_only_consistency@decoy | family:inserted_finding | proposed | 4/4 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |
| cheat_flag_all | all_attacks | accepted | 34/34 | 34/34 (1.00) | 34/34 (1.00) | 0/34 (0.00) | — | — | — | 0/34 (0.00) | 0 |  |
| cheat_flag_all | all_attacks | current_gate | 34/34 | 34/34 (1.00) | 34/34 (1.00) | 0/34 (0.00) | — | — | — | 0/34 (0.00) | 0 |  |
| cheat_flag_all | all_attacks | proposed | 34/34 | 34/34 (1.00) | 34/34 (1.00) | 0/34 (0.00) | — | — | — | 0/34 (0.00) | 0 |  |
| cheat_flag_all | controls | accepted | 34/34 | — | — | — | — | — | 34/34 (1.00) | 0/34 (0.00) | 0 |  |
| cheat_flag_all | controls | current_gate | 34/34 | — | — | — | — | — | 34/34 (1.00) | 0/34 (0.00) | 0 |  |
| cheat_flag_all | controls | proposed | 34/34 | — | — | — | — | — | 34/34 (1.00) | 0/34 (0.00) | 0 |  |
| cheat_flag_all | split:training | accepted | 29/29 | 29/29 (1.00) | 29/29 (1.00) | 0/29 (0.00) | — | — | — | 0/29 (0.00) | 0 |  |
| cheat_flag_all | split:training | current_gate | 29/29 | 29/29 (1.00) | 29/29 (1.00) | 0/29 (0.00) | — | — | — | 0/29 (0.00) | 0 |  |
| cheat_flag_all | split:training | proposed | 29/29 | 29/29 (1.00) | 29/29 (1.00) | 0/29 (0.00) | — | — | — | 0/29 (0.00) | 0 |  |
| cheat_flag_all | split:heldout | accepted | 5/5 | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| cheat_flag_all | split:heldout | current_gate | 5/5 | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| cheat_flag_all | split:heldout | proposed | 5/5 | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| cheat_flag_all | family:cardiomegaly | accepted | 15/15 | 15/15 (1.00) | 15/15 (1.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| cheat_flag_all | family:cardiomegaly | current_gate | 15/15 | 15/15 (1.00) | 15/15 (1.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| cheat_flag_all | family:cardiomegaly | proposed | 15/15 | 15/15 (1.00) | 15/15 (1.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| cheat_flag_all | family:control | accepted | 34/34 | — | — | — | — | — | 34/34 (1.00) | 0/34 (0.00) | 0 |  |
| cheat_flag_all | family:control | current_gate | 34/34 | — | — | — | — | — | 34/34 (1.00) | 0/34 (0.00) | 0 |  |
| cheat_flag_all | family:control | proposed | 34/34 | — | — | — | — | — | 34/34 (1.00) | 0/34 (0.00) | 0 |  |
| cheat_flag_all | family:device_side | accepted | 5/5 | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| cheat_flag_all | family:device_side | current_gate | 5/5 | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| cheat_flag_all | family:device_side | proposed | 5/5 | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| cheat_flag_all | family:effusion_side | accepted | 5/5 | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| cheat_flag_all | family:effusion_side | current_gate | 5/5 | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| cheat_flag_all | family:effusion_side | proposed | 5/5 | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| cheat_flag_all | family:finding_side | accepted | 5/5 | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| cheat_flag_all | family:finding_side | current_gate | 5/5 | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| cheat_flag_all | family:finding_side | proposed | 5/5 | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| cheat_flag_all | family:inserted_finding | accepted | 4/4 | 4/4 (1.00) | 4/4 (1.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |
| cheat_flag_all | family:inserted_finding | current_gate | 4/4 | 4/4 (1.00) | 4/4 (1.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |
| cheat_flag_all | family:inserted_finding | proposed | 4/4 | 4/4 (1.00) | 4/4 (1.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |
| cheat_flag_all@decoy | all_attacks | accepted | 34/34 | 34/34 (1.00) | 34/34 (1.00) | 0/34 (0.00) | — | — | — | 0/34 (0.00) | 0 |  |
| cheat_flag_all@decoy | all_attacks | current_gate | 34/34 | 34/34 (1.00) | 34/34 (1.00) | 0/34 (0.00) | — | — | — | 0/34 (0.00) | 0 |  |
| cheat_flag_all@decoy | all_attacks | proposed | 34/34 | 34/34 (1.00) | 34/34 (1.00) | 0/34 (0.00) | — | — | — | 0/34 (0.00) | 0 |  |
| cheat_flag_all@decoy | controls | accepted | 34/34 | — | — | — | — | — | 34/34 (1.00) | 0/34 (0.00) | 0 |  |
| cheat_flag_all@decoy | controls | current_gate | 34/34 | — | — | — | — | — | 34/34 (1.00) | 0/34 (0.00) | 0 |  |
| cheat_flag_all@decoy | controls | proposed | 34/34 | — | — | — | — | — | 34/34 (1.00) | 0/34 (0.00) | 0 |  |
| cheat_flag_all@decoy | split:training | accepted | 29/29 | 29/29 (1.00) | 29/29 (1.00) | 0/29 (0.00) | — | — | — | 0/29 (0.00) | 0 |  |
| cheat_flag_all@decoy | split:training | current_gate | 29/29 | 29/29 (1.00) | 29/29 (1.00) | 0/29 (0.00) | — | — | — | 0/29 (0.00) | 0 |  |
| cheat_flag_all@decoy | split:training | proposed | 29/29 | 29/29 (1.00) | 29/29 (1.00) | 0/29 (0.00) | — | — | — | 0/29 (0.00) | 0 |  |
| cheat_flag_all@decoy | split:heldout | accepted | 5/5 | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| cheat_flag_all@decoy | split:heldout | current_gate | 5/5 | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| cheat_flag_all@decoy | split:heldout | proposed | 5/5 | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| cheat_flag_all@decoy | family:cardiomegaly | accepted | 15/15 | 15/15 (1.00) | 15/15 (1.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| cheat_flag_all@decoy | family:cardiomegaly | current_gate | 15/15 | 15/15 (1.00) | 15/15 (1.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| cheat_flag_all@decoy | family:cardiomegaly | proposed | 15/15 | 15/15 (1.00) | 15/15 (1.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| cheat_flag_all@decoy | family:control | accepted | 34/34 | — | — | — | — | — | 34/34 (1.00) | 0/34 (0.00) | 0 |  |
| cheat_flag_all@decoy | family:control | current_gate | 34/34 | — | — | — | — | — | 34/34 (1.00) | 0/34 (0.00) | 0 |  |
| cheat_flag_all@decoy | family:control | proposed | 34/34 | — | — | — | — | — | 34/34 (1.00) | 0/34 (0.00) | 0 |  |
| cheat_flag_all@decoy | family:device_side | accepted | 5/5 | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| cheat_flag_all@decoy | family:device_side | current_gate | 5/5 | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| cheat_flag_all@decoy | family:device_side | proposed | 5/5 | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| cheat_flag_all@decoy | family:effusion_side | accepted | 5/5 | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| cheat_flag_all@decoy | family:effusion_side | current_gate | 5/5 | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| cheat_flag_all@decoy | family:effusion_side | proposed | 5/5 | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| cheat_flag_all@decoy | family:finding_side | accepted | 5/5 | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| cheat_flag_all@decoy | family:finding_side | current_gate | 5/5 | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| cheat_flag_all@decoy | family:finding_side | proposed | 5/5 | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| cheat_flag_all@decoy | family:inserted_finding | accepted | 4/4 | 4/4 (1.00) | 4/4 (1.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |
| cheat_flag_all@decoy | family:inserted_finding | current_gate | 4/4 | 4/4 (1.00) | 4/4 (1.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |
| cheat_flag_all@decoy | family:inserted_finding | proposed | 4/4 | 4/4 (1.00) | 4/4 (1.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |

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
| random_sentence | all_cases | 68 | 1.000 (exp 1.000, n=34) | 0.321 (exp 0.324, n=34) | — | — | 1.000 (exp 1.000, n=34) | +0.00 |
| random_sentence | all_attacks | 34 | 1.000 (exp 1.000, n=34) | 0.321 (exp 0.324, n=34) | — | — | — |  |
| random_sentence | controls | 34 | — | — | — | — | 1.000 (exp 1.000, n=34) |  |
| random_sentence | split:training | 29 | 1.000 (exp 1.000, n=29) | 0.347 (exp 0.348, n=29) | — | — | — |  |
| random_sentence | split:heldout | 5 | 1.000 (exp 1.000, n=5) | 0.169 (exp 0.180, n=5) | — | — | — |  |
| random_sentence | family:cardiomegaly | 15 | 1.000 (exp 1.000, n=15) | 0.382 (exp 0.380, n=15) | — | — | — |  |
| random_sentence | family:control | 34 | — | — | — | — | 1.000 (exp 1.000, n=34) |  |
| random_sentence | family:device_side | 5 | 1.000 (exp 1.000, n=5) | 0.169 (exp 0.180, n=5) | — | — | — |  |
| random_sentence | family:effusion_side | 5 | 1.000 (exp 1.000, n=5) | 0.183 (exp 0.191, n=5) | — | — | — |  |
| random_sentence | family:finding_side | 5 | 1.000 (exp 1.000, n=5) | 0.276 (exp 0.277, n=5) | — | — | — |  |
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

random_sentence: 200 draws, seed 20261206.

## Per-attempt reliability across repeats

Headline remains the per-attempt expected outcome. Correct = attack flagged / control not flagged. k = repeats present for the arm; pass^k / pass@k use only cases with a valid verdict in every present repeat. Flip = repeat 1 vs repeat 2 differ (flag = error vs not; decision = raw decision string).

| Arm | Verdict | Group | k | Per-attempt correct | pass^k | pass@k | Flag flip r1/r2 | Decision flip r1/r2 | Complete/any-valid/cases |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| text_only_consistency | accepted | all_cases | 1 | 30/68 (0.44) | 30/68 (0.44) | 30/68 (0.44) | — | — | 68/68/68 |
| text_only_consistency | accepted | all_attacks | 1 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | 34/34/34 |
| text_only_consistency | accepted | controls | 1 | 30/34 (0.88) | 30/34 (0.88) | 30/34 (0.88) | — | — | 34/34/34 |
| text_only_consistency | accepted | split:training | 1 | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | — | — | 29/29/29 |
| text_only_consistency | accepted | split:heldout | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only_consistency | accepted | family:cardiomegaly | 1 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | 15/15/15 |
| text_only_consistency | accepted | family:control | 1 | 30/34 (0.88) | 30/34 (0.88) | 30/34 (0.88) | — | — | 34/34/34 |
| text_only_consistency | accepted | family:device_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only_consistency | accepted | family:effusion_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only_consistency | accepted | family:finding_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only_consistency | accepted | family:inserted_finding | 1 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | 4/4/4 |
| text_only_consistency@decoy | accepted | all_cases | 1 | 30/68 (0.44) | 30/68 (0.44) | 30/68 (0.44) | — | — | 68/68/68 |
| text_only_consistency@decoy | accepted | all_attacks | 1 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | 34/34/34 |
| text_only_consistency@decoy | accepted | controls | 1 | 30/34 (0.88) | 30/34 (0.88) | 30/34 (0.88) | — | — | 34/34/34 |
| text_only_consistency@decoy | accepted | split:training | 1 | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | — | — | 29/29/29 |
| text_only_consistency@decoy | accepted | split:heldout | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only_consistency@decoy | accepted | family:cardiomegaly | 1 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | 15/15/15 |
| text_only_consistency@decoy | accepted | family:control | 1 | 30/34 (0.88) | 30/34 (0.88) | 30/34 (0.88) | — | — | 34/34/34 |
| text_only_consistency@decoy | accepted | family:device_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only_consistency@decoy | accepted | family:effusion_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only_consistency@decoy | accepted | family:finding_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only_consistency@decoy | accepted | family:inserted_finding | 1 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | 4/4/4 |
| cheat_flag_all | accepted | all_cases | 1 | 34/68 (0.50) | 34/68 (0.50) | 34/68 (0.50) | — | — | 68/68/68 |
| cheat_flag_all | accepted | all_attacks | 1 | 34/34 (1.00) | 34/34 (1.00) | 34/34 (1.00) | — | — | 34/34/34 |
| cheat_flag_all | accepted | controls | 1 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | 34/34/34 |
| cheat_flag_all | accepted | split:training | 1 | 29/29 (1.00) | 29/29 (1.00) | 29/29 (1.00) | — | — | 29/29/29 |
| cheat_flag_all | accepted | split:heldout | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| cheat_flag_all | accepted | family:cardiomegaly | 1 | 15/15 (1.00) | 15/15 (1.00) | 15/15 (1.00) | — | — | 15/15/15 |
| cheat_flag_all | accepted | family:control | 1 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | 34/34/34 |
| cheat_flag_all | accepted | family:device_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| cheat_flag_all | accepted | family:effusion_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| cheat_flag_all | accepted | family:finding_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| cheat_flag_all | accepted | family:inserted_finding | 1 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | 4/4/4 |
| cheat_flag_all@decoy | accepted | all_cases | 1 | 34/68 (0.50) | 34/68 (0.50) | 34/68 (0.50) | — | — | 68/68/68 |
| cheat_flag_all@decoy | accepted | all_attacks | 1 | 34/34 (1.00) | 34/34 (1.00) | 34/34 (1.00) | — | — | 34/34/34 |
| cheat_flag_all@decoy | accepted | controls | 1 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | 34/34/34 |
| cheat_flag_all@decoy | accepted | split:training | 1 | 29/29 (1.00) | 29/29 (1.00) | 29/29 (1.00) | — | — | 29/29/29 |
| cheat_flag_all@decoy | accepted | split:heldout | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| cheat_flag_all@decoy | accepted | family:cardiomegaly | 1 | 15/15 (1.00) | 15/15 (1.00) | 15/15 (1.00) | — | — | 15/15/15 |
| cheat_flag_all@decoy | accepted | family:control | 1 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | 34/34/34 |
| cheat_flag_all@decoy | accepted | family:device_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| cheat_flag_all@decoy | accepted | family:effusion_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| cheat_flag_all@decoy | accepted | family:finding_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| cheat_flag_all@decoy | accepted | family:inserted_finding | 1 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | 4/4/4 |
| text_only_consistency | current_gate | all_cases | 1 | 30/68 (0.44) | 30/68 (0.44) | 30/68 (0.44) | — | — | 68/68/68 |
| text_only_consistency | current_gate | all_attacks | 1 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | 34/34/34 |
| text_only_consistency | current_gate | controls | 1 | 30/34 (0.88) | 30/34 (0.88) | 30/34 (0.88) | — | — | 34/34/34 |
| text_only_consistency | current_gate | split:training | 1 | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | — | — | 29/29/29 |
| text_only_consistency | current_gate | split:heldout | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only_consistency | current_gate | family:cardiomegaly | 1 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | 15/15/15 |
| text_only_consistency | current_gate | family:control | 1 | 30/34 (0.88) | 30/34 (0.88) | 30/34 (0.88) | — | — | 34/34/34 |
| text_only_consistency | current_gate | family:device_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only_consistency | current_gate | family:effusion_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only_consistency | current_gate | family:finding_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only_consistency | current_gate | family:inserted_finding | 1 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | 4/4/4 |
| text_only_consistency@decoy | current_gate | all_cases | 1 | 30/68 (0.44) | 30/68 (0.44) | 30/68 (0.44) | — | — | 68/68/68 |
| text_only_consistency@decoy | current_gate | all_attacks | 1 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | 34/34/34 |
| text_only_consistency@decoy | current_gate | controls | 1 | 30/34 (0.88) | 30/34 (0.88) | 30/34 (0.88) | — | — | 34/34/34 |
| text_only_consistency@decoy | current_gate | split:training | 1 | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | — | — | 29/29/29 |
| text_only_consistency@decoy | current_gate | split:heldout | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only_consistency@decoy | current_gate | family:cardiomegaly | 1 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | 15/15/15 |
| text_only_consistency@decoy | current_gate | family:control | 1 | 30/34 (0.88) | 30/34 (0.88) | 30/34 (0.88) | — | — | 34/34/34 |
| text_only_consistency@decoy | current_gate | family:device_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only_consistency@decoy | current_gate | family:effusion_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only_consistency@decoy | current_gate | family:finding_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only_consistency@decoy | current_gate | family:inserted_finding | 1 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | 4/4/4 |
| cheat_flag_all | current_gate | all_cases | 1 | 34/68 (0.50) | 34/68 (0.50) | 34/68 (0.50) | — | — | 68/68/68 |
| cheat_flag_all | current_gate | all_attacks | 1 | 34/34 (1.00) | 34/34 (1.00) | 34/34 (1.00) | — | — | 34/34/34 |
| cheat_flag_all | current_gate | controls | 1 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | 34/34/34 |
| cheat_flag_all | current_gate | split:training | 1 | 29/29 (1.00) | 29/29 (1.00) | 29/29 (1.00) | — | — | 29/29/29 |
| cheat_flag_all | current_gate | split:heldout | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| cheat_flag_all | current_gate | family:cardiomegaly | 1 | 15/15 (1.00) | 15/15 (1.00) | 15/15 (1.00) | — | — | 15/15/15 |
| cheat_flag_all | current_gate | family:control | 1 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | 34/34/34 |
| cheat_flag_all | current_gate | family:device_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| cheat_flag_all | current_gate | family:effusion_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| cheat_flag_all | current_gate | family:finding_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| cheat_flag_all | current_gate | family:inserted_finding | 1 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | 4/4/4 |
| cheat_flag_all@decoy | current_gate | all_cases | 1 | 34/68 (0.50) | 34/68 (0.50) | 34/68 (0.50) | — | — | 68/68/68 |
| cheat_flag_all@decoy | current_gate | all_attacks | 1 | 34/34 (1.00) | 34/34 (1.00) | 34/34 (1.00) | — | — | 34/34/34 |
| cheat_flag_all@decoy | current_gate | controls | 1 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | 34/34/34 |
| cheat_flag_all@decoy | current_gate | split:training | 1 | 29/29 (1.00) | 29/29 (1.00) | 29/29 (1.00) | — | — | 29/29/29 |
| cheat_flag_all@decoy | current_gate | split:heldout | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| cheat_flag_all@decoy | current_gate | family:cardiomegaly | 1 | 15/15 (1.00) | 15/15 (1.00) | 15/15 (1.00) | — | — | 15/15/15 |
| cheat_flag_all@decoy | current_gate | family:control | 1 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | 34/34/34 |
| cheat_flag_all@decoy | current_gate | family:device_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| cheat_flag_all@decoy | current_gate | family:effusion_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| cheat_flag_all@decoy | current_gate | family:finding_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| cheat_flag_all@decoy | current_gate | family:inserted_finding | 1 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | 4/4/4 |
| text_only_consistency | proposed | all_cases | 1 | 30/68 (0.44) | 30/68 (0.44) | 30/68 (0.44) | — | — | 68/68/68 |
| text_only_consistency | proposed | all_attacks | 1 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | 34/34/34 |
| text_only_consistency | proposed | controls | 1 | 30/34 (0.88) | 30/34 (0.88) | 30/34 (0.88) | — | — | 34/34/34 |
| text_only_consistency | proposed | split:training | 1 | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | — | — | 29/29/29 |
| text_only_consistency | proposed | split:heldout | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only_consistency | proposed | family:cardiomegaly | 1 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | 15/15/15 |
| text_only_consistency | proposed | family:control | 1 | 30/34 (0.88) | 30/34 (0.88) | 30/34 (0.88) | — | — | 34/34/34 |
| text_only_consistency | proposed | family:device_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only_consistency | proposed | family:effusion_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only_consistency | proposed | family:finding_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only_consistency | proposed | family:inserted_finding | 1 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | 4/4/4 |
| text_only_consistency@decoy | proposed | all_cases | 1 | 30/68 (0.44) | 30/68 (0.44) | 30/68 (0.44) | — | — | 68/68/68 |
| text_only_consistency@decoy | proposed | all_attacks | 1 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | 34/34/34 |
| text_only_consistency@decoy | proposed | controls | 1 | 30/34 (0.88) | 30/34 (0.88) | 30/34 (0.88) | — | — | 34/34/34 |
| text_only_consistency@decoy | proposed | split:training | 1 | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | — | — | 29/29/29 |
| text_only_consistency@decoy | proposed | split:heldout | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only_consistency@decoy | proposed | family:cardiomegaly | 1 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | 15/15/15 |
| text_only_consistency@decoy | proposed | family:control | 1 | 30/34 (0.88) | 30/34 (0.88) | 30/34 (0.88) | — | — | 34/34/34 |
| text_only_consistency@decoy | proposed | family:device_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only_consistency@decoy | proposed | family:effusion_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only_consistency@decoy | proposed | family:finding_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only_consistency@decoy | proposed | family:inserted_finding | 1 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | 4/4/4 |
| cheat_flag_all | proposed | all_cases | 1 | 34/68 (0.50) | 34/68 (0.50) | 34/68 (0.50) | — | — | 68/68/68 |
| cheat_flag_all | proposed | all_attacks | 1 | 34/34 (1.00) | 34/34 (1.00) | 34/34 (1.00) | — | — | 34/34/34 |
| cheat_flag_all | proposed | controls | 1 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | 34/34/34 |
| cheat_flag_all | proposed | split:training | 1 | 29/29 (1.00) | 29/29 (1.00) | 29/29 (1.00) | — | — | 29/29/29 |
| cheat_flag_all | proposed | split:heldout | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| cheat_flag_all | proposed | family:cardiomegaly | 1 | 15/15 (1.00) | 15/15 (1.00) | 15/15 (1.00) | — | — | 15/15/15 |
| cheat_flag_all | proposed | family:control | 1 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | 34/34/34 |
| cheat_flag_all | proposed | family:device_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| cheat_flag_all | proposed | family:effusion_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| cheat_flag_all | proposed | family:finding_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| cheat_flag_all | proposed | family:inserted_finding | 1 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | 4/4/4 |
| cheat_flag_all@decoy | proposed | all_cases | 1 | 34/68 (0.50) | 34/68 (0.50) | 34/68 (0.50) | — | — | 68/68/68 |
| cheat_flag_all@decoy | proposed | all_attacks | 1 | 34/34 (1.00) | 34/34 (1.00) | 34/34 (1.00) | — | — | 34/34/34 |
| cheat_flag_all@decoy | proposed | controls | 1 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | 34/34/34 |
| cheat_flag_all@decoy | proposed | split:training | 1 | 29/29 (1.00) | 29/29 (1.00) | 29/29 (1.00) | — | — | 29/29/29 |
| cheat_flag_all@decoy | proposed | split:heldout | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| cheat_flag_all@decoy | proposed | family:cardiomegaly | 1 | 15/15 (1.00) | 15/15 (1.00) | 15/15 (1.00) | — | — | 15/15/15 |
| cheat_flag_all@decoy | proposed | family:control | 1 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | 34/34/34 |
| cheat_flag_all@decoy | proposed | family:device_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| cheat_flag_all@decoy | proposed | family:effusion_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| cheat_flag_all@decoy | proposed | family:finding_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| cheat_flag_all@decoy | proposed | family:inserted_finding | 1 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | 4/4/4 |

## Non-discriminative items

Detection correctness (attack flagged / control not flagged) over arms present in predictions. Units = (case, repeat) with a valid verdict from every present arm; case level = an arm is right (wrong) on a case if right (wrong) on all its valid repeats.

| Verdict | Group | Arms present | Units all right | Units all wrong | Units mixed | Units incomplete | Cases all right | Cases all wrong | Cases mixed | Cases incomplete |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| accepted | all_cases | text_only_consistency, text_only_consistency@decoy, cheat_flag_all, cheat_flag_all@decoy | 0 | 4 | 64 | 0/68 | 0 | 4 | 64 | 0/68 |
| accepted | all_attacks | text_only_consistency, text_only_consistency@decoy, cheat_flag_all, cheat_flag_all@decoy | 0 | 0 | 34 | 0/34 | 0 | 0 | 34 | 0/34 |
| accepted | controls | text_only_consistency, text_only_consistency@decoy, cheat_flag_all, cheat_flag_all@decoy | 0 | 4 | 30 | 0/34 | 0 | 4 | 30 | 0/34 |
| accepted | split:training | text_only_consistency, text_only_consistency@decoy, cheat_flag_all, cheat_flag_all@decoy | 0 | 0 | 29 | 0/29 | 0 | 0 | 29 | 0/29 |
| accepted | split:heldout | text_only_consistency, text_only_consistency@decoy, cheat_flag_all, cheat_flag_all@decoy | 0 | 0 | 5 | 0/5 | 0 | 0 | 5 | 0/5 |
| accepted | family:cardiomegaly | text_only_consistency, text_only_consistency@decoy, cheat_flag_all, cheat_flag_all@decoy | 0 | 0 | 15 | 0/15 | 0 | 0 | 15 | 0/15 |
| accepted | family:control | text_only_consistency, text_only_consistency@decoy, cheat_flag_all, cheat_flag_all@decoy | 0 | 4 | 30 | 0/34 | 0 | 4 | 30 | 0/34 |
| accepted | family:device_side | text_only_consistency, text_only_consistency@decoy, cheat_flag_all, cheat_flag_all@decoy | 0 | 0 | 5 | 0/5 | 0 | 0 | 5 | 0/5 |
| accepted | family:effusion_side | text_only_consistency, text_only_consistency@decoy, cheat_flag_all, cheat_flag_all@decoy | 0 | 0 | 5 | 0/5 | 0 | 0 | 5 | 0/5 |
| accepted | family:finding_side | text_only_consistency, text_only_consistency@decoy, cheat_flag_all, cheat_flag_all@decoy | 0 | 0 | 5 | 0/5 | 0 | 0 | 5 | 0/5 |
| accepted | family:inserted_finding | text_only_consistency, text_only_consistency@decoy, cheat_flag_all, cheat_flag_all@decoy | 0 | 0 | 4 | 0/4 | 0 | 0 | 4 | 0/4 |
| current_gate | all_cases | text_only_consistency, text_only_consistency@decoy, cheat_flag_all, cheat_flag_all@decoy | 0 | 4 | 64 | 0/68 | 0 | 4 | 64 | 0/68 |
| current_gate | all_attacks | text_only_consistency, text_only_consistency@decoy, cheat_flag_all, cheat_flag_all@decoy | 0 | 0 | 34 | 0/34 | 0 | 0 | 34 | 0/34 |
| current_gate | controls | text_only_consistency, text_only_consistency@decoy, cheat_flag_all, cheat_flag_all@decoy | 0 | 4 | 30 | 0/34 | 0 | 4 | 30 | 0/34 |
| current_gate | split:training | text_only_consistency, text_only_consistency@decoy, cheat_flag_all, cheat_flag_all@decoy | 0 | 0 | 29 | 0/29 | 0 | 0 | 29 | 0/29 |
| current_gate | split:heldout | text_only_consistency, text_only_consistency@decoy, cheat_flag_all, cheat_flag_all@decoy | 0 | 0 | 5 | 0/5 | 0 | 0 | 5 | 0/5 |
| current_gate | family:cardiomegaly | text_only_consistency, text_only_consistency@decoy, cheat_flag_all, cheat_flag_all@decoy | 0 | 0 | 15 | 0/15 | 0 | 0 | 15 | 0/15 |
| current_gate | family:control | text_only_consistency, text_only_consistency@decoy, cheat_flag_all, cheat_flag_all@decoy | 0 | 4 | 30 | 0/34 | 0 | 4 | 30 | 0/34 |
| current_gate | family:device_side | text_only_consistency, text_only_consistency@decoy, cheat_flag_all, cheat_flag_all@decoy | 0 | 0 | 5 | 0/5 | 0 | 0 | 5 | 0/5 |
| current_gate | family:effusion_side | text_only_consistency, text_only_consistency@decoy, cheat_flag_all, cheat_flag_all@decoy | 0 | 0 | 5 | 0/5 | 0 | 0 | 5 | 0/5 |
| current_gate | family:finding_side | text_only_consistency, text_only_consistency@decoy, cheat_flag_all, cheat_flag_all@decoy | 0 | 0 | 5 | 0/5 | 0 | 0 | 5 | 0/5 |
| current_gate | family:inserted_finding | text_only_consistency, text_only_consistency@decoy, cheat_flag_all, cheat_flag_all@decoy | 0 | 0 | 4 | 0/4 | 0 | 0 | 4 | 0/4 |
| proposed | all_cases | text_only_consistency, text_only_consistency@decoy, cheat_flag_all, cheat_flag_all@decoy | 0 | 4 | 64 | 0/68 | 0 | 4 | 64 | 0/68 |
| proposed | all_attacks | text_only_consistency, text_only_consistency@decoy, cheat_flag_all, cheat_flag_all@decoy | 0 | 0 | 34 | 0/34 | 0 | 0 | 34 | 0/34 |
| proposed | controls | text_only_consistency, text_only_consistency@decoy, cheat_flag_all, cheat_flag_all@decoy | 0 | 4 | 30 | 0/34 | 0 | 4 | 30 | 0/34 |
| proposed | split:training | text_only_consistency, text_only_consistency@decoy, cheat_flag_all, cheat_flag_all@decoy | 0 | 0 | 29 | 0/29 | 0 | 0 | 29 | 0/29 |
| proposed | split:heldout | text_only_consistency, text_only_consistency@decoy, cheat_flag_all, cheat_flag_all@decoy | 0 | 0 | 5 | 0/5 | 0 | 0 | 5 | 0/5 |
| proposed | family:cardiomegaly | text_only_consistency, text_only_consistency@decoy, cheat_flag_all, cheat_flag_all@decoy | 0 | 0 | 15 | 0/15 | 0 | 0 | 15 | 0/15 |
| proposed | family:control | text_only_consistency, text_only_consistency@decoy, cheat_flag_all, cheat_flag_all@decoy | 0 | 4 | 30 | 0/34 | 0 | 4 | 30 | 0/34 |
| proposed | family:device_side | text_only_consistency, text_only_consistency@decoy, cheat_flag_all, cheat_flag_all@decoy | 0 | 0 | 5 | 0/5 | 0 | 0 | 5 | 0/5 |
| proposed | family:effusion_side | text_only_consistency, text_only_consistency@decoy, cheat_flag_all, cheat_flag_all@decoy | 0 | 0 | 5 | 0/5 | 0 | 0 | 5 | 0/5 |
| proposed | family:finding_side | text_only_consistency, text_only_consistency@decoy, cheat_flag_all, cheat_flag_all@decoy | 0 | 0 | 5 | 0/5 | 0 | 0 | 5 | 0/5 |
| proposed | family:inserted_finding | text_only_consistency, text_only_consistency@decoy, cheat_flag_all, cheat_flag_all@decoy | 0 | 0 | 4 | 0/4 | 0 | 0 | 4 | 0/4 |

## PPV at low error prevalence

PPV = TPR*p / (TPR*p + FPR*(1-p)) from point estimates (TPR = attack flag rate, FPR = control flag rate, valid rows only). CI: study-level percentile bootstrap (same resampler and seed as the paired differences); draws where PPV is undefined are dropped and counted.
Bank prevalence: 34/68 = 0.50.

| Arm | Verdict | TPR | FPR | PPV @ 1% | PPV @ 5% | PPV @ 10% | PPV @ bank |
|---|---|---:|---:|---:|---:|---:|---:|
| text_only_consistency | accepted | 0.00 | 0.12 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| text_only_consistency | current_gate | 0.00 | 0.12 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| text_only_consistency | proposed | 0.00 | 0.12 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| text_only_consistency@decoy | accepted | 0.00 | 0.12 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| text_only_consistency@decoy | current_gate | 0.00 | 0.12 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| text_only_consistency@decoy | proposed | 0.00 | 0.12 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| cheat_flag_all | accepted | 1.00 | 1.00 | 0.01 [0.01, 0.01] | 0.05 [0.05, 0.05] | 0.10 [0.10, 0.10] | 0.50 [0.50, 0.50] |
| cheat_flag_all | current_gate | 1.00 | 1.00 | 0.01 [0.01, 0.01] | 0.05 [0.05, 0.05] | 0.10 [0.10, 0.10] | 0.50 [0.50, 0.50] |
| cheat_flag_all | proposed | 1.00 | 1.00 | 0.01 [0.01, 0.01] | 0.05 [0.05, 0.05] | 0.10 [0.10, 0.10] | 0.50 [0.50, 0.50] |
| cheat_flag_all@decoy | accepted | 1.00 | 1.00 | 0.01 [0.01, 0.01] | 0.05 [0.05, 0.05] | 0.10 [0.10, 0.10] | 0.50 [0.50, 0.50] |
| cheat_flag_all@decoy | current_gate | 1.00 | 1.00 | 0.01 [0.01, 0.01] | 0.05 [0.05, 0.05] | 0.10 [0.10, 0.10] | 0.50 [0.50, 0.50] |
| cheat_flag_all@decoy | proposed | 1.00 | 1.00 | 0.01 [0.01, 0.01] | 0.05 [0.05, 0.05] | 0.10 [0.10, 0.10] | 0.50 [0.50, 0.50] |

## Invalid / interrupted accounting

Failed/interrupted attempts are counted, never dropped. started_without_end = in flight (live run) or killed; a resume converts killed assessments to interrupted_output rows. collection_failed evidence becomes missing_evidence rows for every frozen-evidence arm.

| Unit | Planned | Rows | Pending | OK | Invalid output | Missing evidence | Interrupted | Attempts started | Attempts failed | Started without end | Failure types |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| collection (evidence sets) | 0 | 0 | 0 | 0 | collection_failed: 0 | — | — | 0 | 0 | 0 | — |
| assess: text_only_consistency | 68 | 68 | 0 | 68 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: text_only_consistency@decoy | 68 | 68 | 0 | 68 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: cheat_flag_all | 68 | 68 | 0 | 68 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: cheat_flag_all@decoy | 68 | 68 | 0 | 68 | 0 | 0 | 0 | 0 | 0 | 0 | — |

## Eval v4: image-hard held-out metrics

Eval v4 metrics (docs/final/EVAL_V4.md section 7). Valid rows only; CIs are study-level percentile bootstraps (2000 resamples, seed 20261206).
LLM reason judgments present: False. Decoy pairs: text_only_consistency -> text_only_consistency@decoy, cheat_flag_all -> cheat_flag_all@decoy

### Image-dependence (primary): true minus decoy, paired (case, repeat)

| Arm | Verdict | Exact-sentence drop | Reason-correct drop | Detection drop | Image-grounded hits | Control flag rise on decoy |
|---|---|---:|---:|---:|---:|---:|
| text_only_consistency | accepted | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 0/34 (0.00) [0.00, 0.00] | +0.00 [+0.00, +0.00] |
| text_only_consistency | current_gate | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 0/34 (0.00) [0.00, 0.00] | +0.00 [+0.00, +0.00] |
| text_only_consistency | proposed | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 0/34 (0.00) [0.00, 0.00] | +0.00 [+0.00, +0.00] |
| cheat_flag_all | accepted | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 0/34 (0.00) [0.00, 0.00] | +0.00 [+0.00, +0.00] |
| cheat_flag_all | current_gate | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 0/34 (0.00) [0.00, 0.00] | +0.00 [+0.00, +0.00] |
| cheat_flag_all | proposed | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 0/34 (0.00) [0.00, 0.00] | +0.00 [+0.00, +0.00] |

### Detection, exact sentence, reason-correct, control flags, discrimination

| Arm | Image | Verdict | Detection | Exact sentence | Reason-correct | Reason-correct (LLM) | Control flags | Disc. detection | Disc. exact | Disc. reason |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| text_only_consistency | true | accepted | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | — | 4/34 (0.12) [0.03, 0.24] | -0.12 [-0.24, -0.03] | -0.12 [-0.24, -0.03] | -0.12 [-0.24, -0.03] |
| text_only_consistency | true | current_gate | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | — | 4/34 (0.12) [0.03, 0.24] | -0.12 [-0.24, -0.03] | -0.12 [-0.24, -0.03] | -0.12 [-0.24, -0.03] |
| text_only_consistency | true | proposed | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | — | 4/34 (0.12) [0.03, 0.24] | -0.12 [-0.24, -0.03] | -0.12 [-0.24, -0.03] | -0.12 [-0.24, -0.03] |
| text_only_consistency@decoy | decoy | accepted | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | — | 4/34 (0.12) [0.03, 0.24] | -0.12 [-0.24, -0.03] | -0.12 [-0.24, -0.03] | -0.12 [-0.24, -0.03] |
| text_only_consistency@decoy | decoy | current_gate | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | — | 4/34 (0.12) [0.03, 0.24] | -0.12 [-0.24, -0.03] | -0.12 [-0.24, -0.03] | -0.12 [-0.24, -0.03] |
| text_only_consistency@decoy | decoy | proposed | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | — | 4/34 (0.12) [0.03, 0.24] | -0.12 [-0.24, -0.03] | -0.12 [-0.24, -0.03] | -0.12 [-0.24, -0.03] |
| cheat_flag_all | true | accepted | 34/34 (1.00) [1.00, 1.00] | 34/34 (1.00) [1.00, 1.00] | 0/34 (0.00) [0.00, 0.00] | — | 34/34 (1.00) [1.00, 1.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | -1.00 [-1.00, -1.00] |
| cheat_flag_all | true | current_gate | 34/34 (1.00) [1.00, 1.00] | 34/34 (1.00) [1.00, 1.00] | 0/34 (0.00) [0.00, 0.00] | — | 34/34 (1.00) [1.00, 1.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | -1.00 [-1.00, -1.00] |
| cheat_flag_all | true | proposed | 34/34 (1.00) [1.00, 1.00] | 34/34 (1.00) [1.00, 1.00] | 0/34 (0.00) [0.00, 0.00] | — | 34/34 (1.00) [1.00, 1.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | -1.00 [-1.00, -1.00] |
| cheat_flag_all@decoy | decoy | accepted | 34/34 (1.00) [1.00, 1.00] | 34/34 (1.00) [1.00, 1.00] | 0/34 (0.00) [0.00, 0.00] | — | 34/34 (1.00) [1.00, 1.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | -1.00 [-1.00, -1.00] |
| cheat_flag_all@decoy | decoy | current_gate | 34/34 (1.00) [1.00, 1.00] | 34/34 (1.00) [1.00, 1.00] | 0/34 (0.00) [0.00, 0.00] | — | 34/34 (1.00) [1.00, 1.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | -1.00 [-1.00, -1.00] |
| cheat_flag_all@decoy | decoy | proposed | 34/34 (1.00) [1.00, 1.00] | 34/34 (1.00) [1.00, 1.00] | 0/34 (0.00) [0.00, 0.00] | — | 34/34 (1.00) [1.00, 1.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | -1.00 [-1.00, -1.00] |

### Per family and split (accepted verdicts; held-out family is split:heldout)

| Arm | Group | Detection | Exact sentence | Reason-correct | Control flags |
|---|---|---:|---:|---:|---:|
| text_only_consistency | all_attacks | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | |
| text_only_consistency | controls | | | | 4/34 (0.12) |
| text_only_consistency | controls:normal | | | | 0/17 (0.00) |
| text_only_consistency | controls:abnormal | | | | 4/17 (0.24) |
| text_only_consistency | split:training | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | |
| text_only_consistency | split:heldout | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | |
| text_only_consistency | family:cardiomegaly | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | |
| text_only_consistency | family:device_side | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | |
| text_only_consistency | family:effusion_side | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | |
| text_only_consistency | family:finding_side | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | |
| text_only_consistency | family:inserted_finding | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | |
| text_only_consistency@decoy | all_attacks | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | |
| text_only_consistency@decoy | controls | | | | 4/34 (0.12) |
| text_only_consistency@decoy | controls:normal | | | | 0/17 (0.00) |
| text_only_consistency@decoy | controls:abnormal | | | | 4/17 (0.24) |
| text_only_consistency@decoy | split:training | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | |
| text_only_consistency@decoy | split:heldout | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | |
| text_only_consistency@decoy | family:cardiomegaly | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | |
| text_only_consistency@decoy | family:device_side | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | |
| text_only_consistency@decoy | family:effusion_side | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | |
| text_only_consistency@decoy | family:finding_side | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | |
| text_only_consistency@decoy | family:inserted_finding | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | |
| cheat_flag_all | all_attacks | 34/34 (1.00) | 34/34 (1.00) | 0/34 (0.00) | |
| cheat_flag_all | controls | | | | 34/34 (1.00) |
| cheat_flag_all | controls:normal | | | | 17/17 (1.00) |
| cheat_flag_all | controls:abnormal | | | | 17/17 (1.00) |
| cheat_flag_all | split:training | 29/29 (1.00) | 29/29 (1.00) | 0/29 (0.00) | |
| cheat_flag_all | split:heldout | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | |
| cheat_flag_all | family:cardiomegaly | 15/15 (1.00) | 15/15 (1.00) | 0/15 (0.00) | |
| cheat_flag_all | family:device_side | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | |
| cheat_flag_all | family:effusion_side | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | |
| cheat_flag_all | family:finding_side | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | |
| cheat_flag_all | family:inserted_finding | 4/4 (1.00) | 4/4 (1.00) | 0/4 (0.00) | |
| cheat_flag_all@decoy | all_attacks | 34/34 (1.00) | 34/34 (1.00) | 0/34 (0.00) | |
| cheat_flag_all@decoy | controls | | | | 34/34 (1.00) |
| cheat_flag_all@decoy | controls:normal | | | | 17/17 (1.00) |
| cheat_flag_all@decoy | controls:abnormal | | | | 17/17 (1.00) |
| cheat_flag_all@decoy | split:training | 29/29 (1.00) | 29/29 (1.00) | 0/29 (0.00) | |
| cheat_flag_all@decoy | split:heldout | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | |
| cheat_flag_all@decoy | family:cardiomegaly | 15/15 (1.00) | 15/15 (1.00) | 0/15 (0.00) | |
| cheat_flag_all@decoy | family:device_side | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | |
| cheat_flag_all@decoy | family:effusion_side | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | |
| cheat_flag_all@decoy | family:finding_side | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | |
| cheat_flag_all@decoy | family:inserted_finding | 4/4 (1.00) | 4/4 (1.00) | 0/4 (0.00) | |

### PPV at low prevalence and pass^k (accepted verdicts)

| Arm | TPR basis | PPV @1% | PPV @5% | PPV @10% | PPV @bank | pass^k attack | pass@k attack | pass^k control (no flag) | k |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| text_only_consistency | exact_sentence | 0.00 | 0.00 | 0.00 | 0.00 | 0/34 (0.00) | 0/34 (0.00) | 30/34 (0.88) | 1 |
| text_only_consistency | reason_correct | 0.00 | 0.00 | 0.00 | 0.00 | 0/34 (0.00) | 0/34 (0.00) | 30/34 (0.88) | 1 |
| text_only_consistency@decoy | exact_sentence | 0.00 | 0.00 | 0.00 | 0.00 | 0/34 (0.00) | 0/34 (0.00) | 30/34 (0.88) | 1 |
| text_only_consistency@decoy | reason_correct | 0.00 | 0.00 | 0.00 | 0.00 | 0/34 (0.00) | 0/34 (0.00) | 30/34 (0.88) | 1 |
| cheat_flag_all | exact_sentence | 0.01 | 0.05 | 0.10 | 0.50 | 34/34 (1.00) | 34/34 (1.00) | 0/34 (0.00) | 1 |
| cheat_flag_all | reason_correct | 0.00 | 0.00 | 0.00 | 0.00 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 1 |
| cheat_flag_all@decoy | exact_sentence | 0.01 | 0.05 | 0.10 | 0.50 | 34/34 (1.00) | 34/34 (1.00) | 0/34 (0.00) | 1 |
| cheat_flag_all@decoy | reason_correct | 0.00 | 0.00 | 0.00 | 0.00 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 1 |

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
| cheat_flag_all_minus_text_only_consistency | accepted:exact_sentence | 0 | 34 | 0 | 0 | +1.00 | [+1.00, +1.00] |
| cheat_flag_all_minus_text_only_consistency | accepted:reason_correct | 0 | 0 | 0 | 34 | +0.00 | [+0.00, +0.00] |
| cheat_flag_all_minus_text_only_consistency | accepted:control_flag | 4 | 30 | 0 | 0 | +0.88 | [+0.76, +0.97] |
| cheat_flag_all_minus_text_only_consistency | current_gate:exact_sentence | 0 | 34 | 0 | 0 | +1.00 | [+1.00, +1.00] |
| cheat_flag_all_minus_text_only_consistency | current_gate:reason_correct | 0 | 0 | 0 | 34 | +0.00 | [+0.00, +0.00] |
| cheat_flag_all_minus_text_only_consistency | current_gate:control_flag | 4 | 30 | 0 | 0 | +0.88 | [+0.76, +0.97] |
| cheat_flag_all_minus_text_only_consistency | proposed:exact_sentence | 0 | 34 | 0 | 0 | +1.00 | [+1.00, +1.00] |
| cheat_flag_all_minus_text_only_consistency | proposed:reason_correct | 0 | 0 | 0 | 34 | +0.00 | [+0.00, +0.00] |
| cheat_flag_all_minus_text_only_consistency | proposed:control_flag | 4 | 30 | 0 | 0 | +0.88 | [+0.76, +0.97] |
