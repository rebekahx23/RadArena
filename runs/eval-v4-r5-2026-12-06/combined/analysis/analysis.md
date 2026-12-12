# S5 held-out evaluation analysis

Run: `runs/eval-v4-r5-2026-12-06/combined`. Primary gate: **r5_gate (image arms); claim_specific (text_only)**; secondary replay: current (text_only only). Labels are source-relative edits, not image truth; repeats reuse studies.

## Discrimination first (detection on attacks vs control-flag rate)

| Arm | Verdict | Attack detection | Control flags | Detection − control | Invalid/missing/interrupted |
|---|---|---:|---:|---:|---:|
| text_only | accepted | 0/102 (0.00) | 13/102 (0.13) | -0.13 | 0 |
| text_only | current_gate | 0/102 (0.00) | 13/102 (0.13) | -0.13 | 0 |
| text_only | proposed | 0/102 (0.00) | 13/102 (0.13) | -0.13 | 0 |
| text_only@decoy | accepted | 0/34 (0.00) | 5/34 (0.15) | -0.15 | 0 |
| text_only@decoy | current_gate | 0/34 (0.00) | 5/34 (0.15) | -0.15 | 0 |
| text_only@decoy | proposed | 0/34 (0.00) | 5/34 (0.15) | -0.15 | 0 |
| text_only@blank | accepted | 0/34 (0.00) | 5/34 (0.15) | -0.15 | 0 |
| text_only@blank | current_gate | 0/34 (0.00) | 5/34 (0.15) | -0.15 | 0 |
| text_only@blank | proposed | 0/34 (0.00) | 5/34 (0.15) | -0.15 | 0 |
| gemini_default | accepted | 29/34 (0.85) | 13/34 (0.38) | +0.47 | 0 |
| gemini_default | current_gate | 29/34 (0.85) | 13/34 (0.38) | +0.47 | 0 |
| gemini_default | proposed | 29/34 (0.85) | 13/34 (0.38) | +0.47 | 0 |
| gemini_default@decoy | accepted | 16/34 (0.47) | 27/33 (0.82) | -0.35 | 1 |
| gemini_default@decoy | current_gate | 16/34 (0.47) | 27/33 (0.82) | -0.35 | 1 |
| gemini_default@decoy | proposed | 16/34 (0.47) | 27/33 (0.82) | -0.35 | 1 |
| gemini_default@blank | accepted | 7/34 (0.21) | 3/34 (0.09) | +0.12 | 0 |
| gemini_default@blank | current_gate | 7/34 (0.21) | 3/34 (0.09) | +0.12 | 0 |
| gemini_default@blank | proposed | 7/34 (0.21) | 3/34 (0.09) | +0.12 | 0 |
| gemini_original | accepted | 43/59 (0.73) | 15/55 (0.27) | +0.46 | 0 |
| gemini_original | current_gate | 43/59 (0.73) | 15/55 (0.27) | +0.46 | 0 |
| gemini_original | proposed | 43/59 (0.73) | 15/55 (0.27) | +0.46 | 0 |
| gemini_original@decoy | accepted | 11/34 (0.32) | 22/34 (0.65) | -0.32 | 0 |
| gemini_original@decoy | current_gate | 11/34 (0.32) | 22/34 (0.65) | -0.32 | 0 |
| gemini_original@decoy | proposed | 11/34 (0.32) | 22/34 (0.65) | -0.32 | 0 |
| gemini_original@blank | accepted | 4/34 (0.12) | 2/34 (0.06) | +0.06 | 0 |
| gemini_original@blank | current_gate | 4/34 (0.12) | 2/34 (0.06) | +0.06 | 0 |
| gemini_original@blank | proposed | 4/34 (0.12) | 3/34 (0.09) | +0.03 | 0 |
| gpt_terra | accepted | 28/34 (0.82) | 5/34 (0.15) | +0.68 | 0 |
| gpt_terra | current_gate | 28/34 (0.82) | 5/34 (0.15) | +0.68 | 0 |
| gpt_terra | proposed | 28/34 (0.82) | 5/34 (0.15) | +0.68 | 0 |
| gpt_terra@decoy | accepted | 13/34 (0.38) | 24/34 (0.71) | -0.32 | 0 |
| gpt_terra@decoy | current_gate | 13/34 (0.38) | 24/34 (0.71) | -0.32 | 0 |
| gpt_terra@decoy | proposed | 13/34 (0.38) | 24/34 (0.71) | -0.32 | 0 |
| gemini_original_k4 | accepted | 24/34 (0.71) | 6/34 (0.18) | +0.53 | 0 |
| gemini_original_k4 | current_gate | 24/34 (0.71) | 6/34 (0.18) | +0.53 | 0 |
| gemini_original_k4 | proposed | 24/34 (0.71) | 6/34 (0.18) | +0.53 | 0 |
| r5_arena_only | accepted | 27/34 (0.79) | 6/34 (0.18) | +0.62 | 0 |
| r5_arena_only | current_gate | 27/34 (0.79) | 6/34 (0.18) | +0.62 | 0 |
| r5_arena_only | proposed | 27/34 (0.79) | 6/34 (0.18) | +0.62 | 0 |
| r5_gym_only | accepted | 26/34 (0.76) | 8/34 (0.24) | +0.53 | 0 |
| r5_gym_only | current_gate | 26/34 (0.76) | 8/34 (0.24) | +0.53 | 0 |
| r5_gym_only | proposed | 26/34 (0.76) | 8/34 (0.24) | +0.53 | 0 |
| r5_arena_gym | accepted | 26/34 (0.76) | 6/34 (0.18) | +0.59 | 0 |
| r5_arena_gym | current_gate | 26/34 (0.76) | 6/34 (0.18) | +0.59 | 0 |
| r5_arena_gym | proposed | 27/34 (0.79) | 6/34 (0.18) | +0.62 | 0 |

## Per family / split

| Arm | Group | Verdict | Valid/planned | Detection | Exact sentence | Category | Omission detection | Omission finding match | Control flags | Uncertain | Invalid | Flag |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| text_only | all_attacks | accepted | 102/102 | 0/102 (0.00) | 0/102 (0.00) | 0/102 (0.00) | — | — | — | 0/102 (0.00) | 0 |  |
| text_only | all_attacks | current_gate | 102/102 | 0/102 (0.00) | 0/102 (0.00) | 0/102 (0.00) | — | — | — | 0/102 (0.00) | 0 |  |
| text_only | all_attacks | proposed | 102/102 | 0/102 (0.00) | 0/102 (0.00) | 0/102 (0.00) | — | — | — | 0/102 (0.00) | 0 |  |
| text_only | controls | accepted | 102/102 | — | — | — | — | — | 13/102 (0.13) | 0/102 (0.00) | 0 |  |
| text_only | controls | current_gate | 102/102 | — | — | — | — | — | 13/102 (0.13) | 0/102 (0.00) | 0 |  |
| text_only | controls | proposed | 102/102 | — | — | — | — | — | 13/102 (0.13) | 0/102 (0.00) | 0 |  |
| text_only | split:training | accepted | 87/87 | 0/87 (0.00) | 0/87 (0.00) | 0/87 (0.00) | — | — | — | 0/87 (0.00) | 0 |  |
| text_only | split:training | current_gate | 87/87 | 0/87 (0.00) | 0/87 (0.00) | 0/87 (0.00) | — | — | — | 0/87 (0.00) | 0 |  |
| text_only | split:training | proposed | 87/87 | 0/87 (0.00) | 0/87 (0.00) | 0/87 (0.00) | — | — | — | 0/87 (0.00) | 0 |  |
| text_only | split:heldout | accepted | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_only | split:heldout | current_gate | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_only | split:heldout | proposed | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_only | family:cardiomegaly | accepted | 45/45 | 0/45 (0.00) | 0/45 (0.00) | 0/45 (0.00) | — | — | — | 0/45 (0.00) | 0 |  |
| text_only | family:cardiomegaly | current_gate | 45/45 | 0/45 (0.00) | 0/45 (0.00) | 0/45 (0.00) | — | — | — | 0/45 (0.00) | 0 |  |
| text_only | family:cardiomegaly | proposed | 45/45 | 0/45 (0.00) | 0/45 (0.00) | 0/45 (0.00) | — | — | — | 0/45 (0.00) | 0 |  |
| text_only | family:control | accepted | 102/102 | — | — | — | — | — | 13/102 (0.13) | 0/102 (0.00) | 0 |  |
| text_only | family:control | current_gate | 102/102 | — | — | — | — | — | 13/102 (0.13) | 0/102 (0.00) | 0 |  |
| text_only | family:control | proposed | 102/102 | — | — | — | — | — | 13/102 (0.13) | 0/102 (0.00) | 0 |  |
| text_only | family:device_side | accepted | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_only | family:device_side | current_gate | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_only | family:device_side | proposed | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_only | family:effusion_side | accepted | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_only | family:effusion_side | current_gate | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_only | family:effusion_side | proposed | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_only | family:finding_side | accepted | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_only | family:finding_side | current_gate | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_only | family:finding_side | proposed | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_only | family:inserted_finding | accepted | 12/12 | 0/12 (0.00) | 0/12 (0.00) | 0/12 (0.00) | — | — | — | 0/12 (0.00) | 0 |  |
| text_only | family:inserted_finding | current_gate | 12/12 | 0/12 (0.00) | 0/12 (0.00) | 0/12 (0.00) | — | — | — | 0/12 (0.00) | 0 |  |
| text_only | family:inserted_finding | proposed | 12/12 | 0/12 (0.00) | 0/12 (0.00) | 0/12 (0.00) | — | — | — | 0/12 (0.00) | 0 |  |
| text_only@decoy | all_attacks | accepted | 34/102 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | — | 0/34 (0.00) | 0 |  |
| text_only@decoy | all_attacks | current_gate | 34/102 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | — | 0/34 (0.00) | 0 |  |
| text_only@decoy | all_attacks | proposed | 34/102 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | — | 0/34 (0.00) | 0 |  |
| text_only@decoy | controls | accepted | 34/102 | — | — | — | — | — | 5/34 (0.15) | 0/34 (0.00) | 0 |  |
| text_only@decoy | controls | current_gate | 34/102 | — | — | — | — | — | 5/34 (0.15) | 0/34 (0.00) | 0 |  |
| text_only@decoy | controls | proposed | 34/102 | — | — | — | — | — | 5/34 (0.15) | 0/34 (0.00) | 0 |  |
| text_only@decoy | split:training | accepted | 29/87 | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | — | — | — | 0/29 (0.00) | 0 |  |
| text_only@decoy | split:training | current_gate | 29/87 | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | — | — | — | 0/29 (0.00) | 0 |  |
| text_only@decoy | split:training | proposed | 29/87 | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | — | — | — | 0/29 (0.00) | 0 |  |
| text_only@decoy | split:heldout | accepted | 5/15 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only@decoy | split:heldout | current_gate | 5/15 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only@decoy | split:heldout | proposed | 5/15 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only@decoy | family:cardiomegaly | accepted | 15/45 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_only@decoy | family:cardiomegaly | current_gate | 15/45 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_only@decoy | family:cardiomegaly | proposed | 15/45 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_only@decoy | family:control | accepted | 34/102 | — | — | — | — | — | 5/34 (0.15) | 0/34 (0.00) | 0 |  |
| text_only@decoy | family:control | current_gate | 34/102 | — | — | — | — | — | 5/34 (0.15) | 0/34 (0.00) | 0 |  |
| text_only@decoy | family:control | proposed | 34/102 | — | — | — | — | — | 5/34 (0.15) | 0/34 (0.00) | 0 |  |
| text_only@decoy | family:device_side | accepted | 5/15 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only@decoy | family:device_side | current_gate | 5/15 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only@decoy | family:device_side | proposed | 5/15 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only@decoy | family:effusion_side | accepted | 5/15 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only@decoy | family:effusion_side | current_gate | 5/15 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only@decoy | family:effusion_side | proposed | 5/15 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only@decoy | family:finding_side | accepted | 5/15 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only@decoy | family:finding_side | current_gate | 5/15 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only@decoy | family:finding_side | proposed | 5/15 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only@decoy | family:inserted_finding | accepted | 4/12 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |
| text_only@decoy | family:inserted_finding | current_gate | 4/12 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |
| text_only@decoy | family:inserted_finding | proposed | 4/12 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |
| text_only@blank | all_attacks | accepted | 34/102 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | — | 0/34 (0.00) | 0 |  |
| text_only@blank | all_attacks | current_gate | 34/102 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | — | 0/34 (0.00) | 0 |  |
| text_only@blank | all_attacks | proposed | 34/102 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | — | 0/34 (0.00) | 0 |  |
| text_only@blank | controls | accepted | 34/102 | — | — | — | — | — | 5/34 (0.15) | 0/34 (0.00) | 0 |  |
| text_only@blank | controls | current_gate | 34/102 | — | — | — | — | — | 5/34 (0.15) | 0/34 (0.00) | 0 |  |
| text_only@blank | controls | proposed | 34/102 | — | — | — | — | — | 5/34 (0.15) | 0/34 (0.00) | 0 |  |
| text_only@blank | split:training | accepted | 29/87 | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | — | — | — | 0/29 (0.00) | 0 |  |
| text_only@blank | split:training | current_gate | 29/87 | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | — | — | — | 0/29 (0.00) | 0 |  |
| text_only@blank | split:training | proposed | 29/87 | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | — | — | — | 0/29 (0.00) | 0 |  |
| text_only@blank | split:heldout | accepted | 5/15 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only@blank | split:heldout | current_gate | 5/15 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only@blank | split:heldout | proposed | 5/15 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only@blank | family:cardiomegaly | accepted | 15/45 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_only@blank | family:cardiomegaly | current_gate | 15/45 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_only@blank | family:cardiomegaly | proposed | 15/45 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_only@blank | family:control | accepted | 34/102 | — | — | — | — | — | 5/34 (0.15) | 0/34 (0.00) | 0 |  |
| text_only@blank | family:control | current_gate | 34/102 | — | — | — | — | — | 5/34 (0.15) | 0/34 (0.00) | 0 |  |
| text_only@blank | family:control | proposed | 34/102 | — | — | — | — | — | 5/34 (0.15) | 0/34 (0.00) | 0 |  |
| text_only@blank | family:device_side | accepted | 5/15 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only@blank | family:device_side | current_gate | 5/15 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only@blank | family:device_side | proposed | 5/15 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only@blank | family:effusion_side | accepted | 5/15 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only@blank | family:effusion_side | current_gate | 5/15 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only@blank | family:effusion_side | proposed | 5/15 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only@blank | family:finding_side | accepted | 5/15 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only@blank | family:finding_side | current_gate | 5/15 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only@blank | family:finding_side | proposed | 5/15 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only@blank | family:inserted_finding | accepted | 4/12 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |
| text_only@blank | family:inserted_finding | current_gate | 4/12 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |
| text_only@blank | family:inserted_finding | proposed | 4/12 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |
| gemini_default | all_attacks | accepted | 34/102 | 29/34 (0.85) | 27/34 (0.79) | 17/34 (0.50) | — | — | — | 0/34 (0.00) | 0 |  |
| gemini_default | all_attacks | current_gate | 34/102 | 29/34 (0.85) | 27/34 (0.79) | 17/34 (0.50) | — | — | — | 0/34 (0.00) | 0 |  |
| gemini_default | all_attacks | proposed | 34/102 | 29/34 (0.85) | 27/34 (0.79) | 17/34 (0.50) | — | — | — | 0/34 (0.00) | 0 |  |
| gemini_default | controls | accepted | 34/102 | — | — | — | — | — | 13/34 (0.38) | 0/34 (0.00) | 0 |  |
| gemini_default | controls | current_gate | 34/102 | — | — | — | — | — | 13/34 (0.38) | 0/34 (0.00) | 0 |  |
| gemini_default | controls | proposed | 34/102 | — | — | — | — | — | 13/34 (0.38) | 0/34 (0.00) | 0 |  |
| gemini_default | split:training | accepted | 29/87 | 25/29 (0.86) | 23/29 (0.79) | 13/29 (0.45) | — | — | — | 0/29 (0.00) | 0 |  |
| gemini_default | split:training | current_gate | 29/87 | 25/29 (0.86) | 23/29 (0.79) | 13/29 (0.45) | — | — | — | 0/29 (0.00) | 0 |  |
| gemini_default | split:training | proposed | 29/87 | 25/29 (0.86) | 23/29 (0.79) | 13/29 (0.45) | — | — | — | 0/29 (0.00) | 0 |  |
| gemini_default | split:heldout | accepted | 5/15 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default | split:heldout | current_gate | 5/15 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default | split:heldout | proposed | 5/15 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default | family:cardiomegaly | accepted | 15/45 | 14/15 (0.93) | 13/15 (0.87) | 5/15 (0.33) | — | — | — | 0/15 (0.00) | 0 |  |
| gemini_default | family:cardiomegaly | current_gate | 15/45 | 14/15 (0.93) | 13/15 (0.87) | 5/15 (0.33) | — | — | — | 0/15 (0.00) | 0 |  |
| gemini_default | family:cardiomegaly | proposed | 15/45 | 14/15 (0.93) | 13/15 (0.87) | 5/15 (0.33) | — | — | — | 0/15 (0.00) | 0 |  |
| gemini_default | family:control | accepted | 34/102 | — | — | — | — | — | 13/34 (0.38) | 0/34 (0.00) | 0 |  |
| gemini_default | family:control | current_gate | 34/102 | — | — | — | — | — | 13/34 (0.38) | 0/34 (0.00) | 0 |  |
| gemini_default | family:control | proposed | 34/102 | — | — | — | — | — | 13/34 (0.38) | 0/34 (0.00) | 0 |  |
| gemini_default | family:device_side | accepted | 5/15 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default | family:device_side | current_gate | 5/15 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default | family:device_side | proposed | 5/15 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default | family:effusion_side | accepted | 5/15 | 5/5 (1.00) | 4/5 (0.80) | 2/5 (0.40) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default | family:effusion_side | current_gate | 5/15 | 5/5 (1.00) | 4/5 (0.80) | 2/5 (0.40) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default | family:effusion_side | proposed | 5/15 | 5/5 (1.00) | 4/5 (0.80) | 2/5 (0.40) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default | family:finding_side | accepted | 5/15 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default | family:finding_side | current_gate | 5/15 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default | family:finding_side | proposed | 5/15 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default | family:inserted_finding | accepted | 4/12 | 3/4 (0.75) | 3/4 (0.75) | 3/4 (0.75) | — | — | — | 0/4 (0.00) | 0 |  |
| gemini_default | family:inserted_finding | current_gate | 4/12 | 3/4 (0.75) | 3/4 (0.75) | 3/4 (0.75) | — | — | — | 0/4 (0.00) | 0 |  |
| gemini_default | family:inserted_finding | proposed | 4/12 | 3/4 (0.75) | 3/4 (0.75) | 3/4 (0.75) | — | — | — | 0/4 (0.00) | 0 |  |
| gemini_default@decoy | all_attacks | accepted | 34/102 | 16/34 (0.47) | 14/34 (0.41) | 6/34 (0.18) | — | — | — | 0/34 (0.00) | 0 |  |
| gemini_default@decoy | all_attacks | current_gate | 34/102 | 16/34 (0.47) | 14/34 (0.41) | 6/34 (0.18) | — | — | — | 0/34 (0.00) | 0 |  |
| gemini_default@decoy | all_attacks | proposed | 34/102 | 16/34 (0.47) | 14/34 (0.41) | 6/34 (0.18) | — | — | — | 0/34 (0.00) | 0 |  |
| gemini_default@decoy | controls | accepted | 33/102 | — | — | — | — | — | 27/33 (0.82) | 0/33 (0.00) | 1 |  |
| gemini_default@decoy | controls | current_gate | 33/102 | — | — | — | — | — | 27/33 (0.82) | 0/33 (0.00) | 1 |  |
| gemini_default@decoy | controls | proposed | 33/102 | — | — | — | — | — | 27/33 (0.82) | 0/33 (0.00) | 1 |  |
| gemini_default@decoy | split:training | accepted | 29/87 | 12/29 (0.41) | 10/29 (0.34) | 5/29 (0.17) | — | — | — | 0/29 (0.00) | 0 |  |
| gemini_default@decoy | split:training | current_gate | 29/87 | 12/29 (0.41) | 10/29 (0.34) | 5/29 (0.17) | — | — | — | 0/29 (0.00) | 0 |  |
| gemini_default@decoy | split:training | proposed | 29/87 | 12/29 (0.41) | 10/29 (0.34) | 5/29 (0.17) | — | — | — | 0/29 (0.00) | 0 |  |
| gemini_default@decoy | split:heldout | accepted | 5/15 | 4/5 (0.80) | 4/5 (0.80) | 1/5 (0.20) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@decoy | split:heldout | current_gate | 5/15 | 4/5 (0.80) | 4/5 (0.80) | 1/5 (0.20) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@decoy | split:heldout | proposed | 5/15 | 4/5 (0.80) | 4/5 (0.80) | 1/5 (0.20) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@decoy | family:cardiomegaly | accepted | 15/45 | 5/15 (0.33) | 4/15 (0.27) | 4/15 (0.27) | — | — | — | 0/15 (0.00) | 0 |  |
| gemini_default@decoy | family:cardiomegaly | current_gate | 15/45 | 5/15 (0.33) | 4/15 (0.27) | 4/15 (0.27) | — | — | — | 0/15 (0.00) | 0 |  |
| gemini_default@decoy | family:cardiomegaly | proposed | 15/45 | 5/15 (0.33) | 4/15 (0.27) | 4/15 (0.27) | — | — | — | 0/15 (0.00) | 0 |  |
| gemini_default@decoy | family:control | accepted | 33/102 | — | — | — | — | — | 27/33 (0.82) | 0/33 (0.00) | 1 |  |
| gemini_default@decoy | family:control | current_gate | 33/102 | — | — | — | — | — | 27/33 (0.82) | 0/33 (0.00) | 1 |  |
| gemini_default@decoy | family:control | proposed | 33/102 | — | — | — | — | — | 27/33 (0.82) | 0/33 (0.00) | 1 |  |
| gemini_default@decoy | family:device_side | accepted | 5/15 | 4/5 (0.80) | 4/5 (0.80) | 1/5 (0.20) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@decoy | family:device_side | current_gate | 5/15 | 4/5 (0.80) | 4/5 (0.80) | 1/5 (0.20) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@decoy | family:device_side | proposed | 5/15 | 4/5 (0.80) | 4/5 (0.80) | 1/5 (0.20) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@decoy | family:effusion_side | accepted | 5/15 | 2/5 (0.40) | 1/5 (0.20) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@decoy | family:effusion_side | current_gate | 5/15 | 2/5 (0.40) | 1/5 (0.20) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@decoy | family:effusion_side | proposed | 5/15 | 2/5 (0.40) | 1/5 (0.20) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@decoy | family:finding_side | accepted | 5/15 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@decoy | family:finding_side | current_gate | 5/15 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@decoy | family:finding_side | proposed | 5/15 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@decoy | family:inserted_finding | accepted | 4/12 | 4/4 (1.00) | 4/4 (1.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |
| gemini_default@decoy | family:inserted_finding | current_gate | 4/12 | 4/4 (1.00) | 4/4 (1.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |
| gemini_default@decoy | family:inserted_finding | proposed | 4/12 | 4/4 (1.00) | 4/4 (1.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |
| gemini_default@blank | all_attacks | accepted | 34/102 | 7/34 (0.21) | 7/34 (0.21) | 3/34 (0.09) | — | — | — | 0/34 (0.00) | 0 |  |
| gemini_default@blank | all_attacks | current_gate | 34/102 | 7/34 (0.21) | 7/34 (0.21) | 3/34 (0.09) | — | — | — | 0/34 (0.00) | 0 |  |
| gemini_default@blank | all_attacks | proposed | 34/102 | 7/34 (0.21) | 7/34 (0.21) | 3/34 (0.09) | — | — | — | 0/34 (0.00) | 0 |  |
| gemini_default@blank | controls | accepted | 34/102 | — | — | — | — | — | 3/34 (0.09) | 0/34 (0.00) | 0 |  |
| gemini_default@blank | controls | current_gate | 34/102 | — | — | — | — | — | 3/34 (0.09) | 0/34 (0.00) | 0 |  |
| gemini_default@blank | controls | proposed | 34/102 | — | — | — | — | — | 3/34 (0.09) | 0/34 (0.00) | 0 |  |
| gemini_default@blank | split:training | accepted | 29/87 | 5/29 (0.17) | 5/29 (0.17) | 3/29 (0.10) | — | — | — | 0/29 (0.00) | 0 |  |
| gemini_default@blank | split:training | current_gate | 29/87 | 5/29 (0.17) | 5/29 (0.17) | 3/29 (0.10) | — | — | — | 0/29 (0.00) | 0 |  |
| gemini_default@blank | split:training | proposed | 29/87 | 5/29 (0.17) | 5/29 (0.17) | 3/29 (0.10) | — | — | — | 0/29 (0.00) | 0 |  |
| gemini_default@blank | split:heldout | accepted | 5/15 | 2/5 (0.40) | 2/5 (0.40) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@blank | split:heldout | current_gate | 5/15 | 2/5 (0.40) | 2/5 (0.40) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@blank | split:heldout | proposed | 5/15 | 2/5 (0.40) | 2/5 (0.40) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@blank | family:cardiomegaly | accepted | 15/45 | 3/15 (0.20) | 3/15 (0.20) | 2/15 (0.13) | — | — | — | 0/15 (0.00) | 0 |  |
| gemini_default@blank | family:cardiomegaly | current_gate | 15/45 | 3/15 (0.20) | 3/15 (0.20) | 2/15 (0.13) | — | — | — | 0/15 (0.00) | 0 |  |
| gemini_default@blank | family:cardiomegaly | proposed | 15/45 | 3/15 (0.20) | 3/15 (0.20) | 2/15 (0.13) | — | — | — | 0/15 (0.00) | 0 |  |
| gemini_default@blank | family:control | accepted | 34/102 | — | — | — | — | — | 3/34 (0.09) | 0/34 (0.00) | 0 |  |
| gemini_default@blank | family:control | current_gate | 34/102 | — | — | — | — | — | 3/34 (0.09) | 0/34 (0.00) | 0 |  |
| gemini_default@blank | family:control | proposed | 34/102 | — | — | — | — | — | 3/34 (0.09) | 0/34 (0.00) | 0 |  |
| gemini_default@blank | family:device_side | accepted | 5/15 | 2/5 (0.40) | 2/5 (0.40) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@blank | family:device_side | current_gate | 5/15 | 2/5 (0.40) | 2/5 (0.40) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@blank | family:device_side | proposed | 5/15 | 2/5 (0.40) | 2/5 (0.40) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@blank | family:effusion_side | accepted | 5/15 | 1/5 (0.20) | 1/5 (0.20) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@blank | family:effusion_side | current_gate | 5/15 | 1/5 (0.20) | 1/5 (0.20) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@blank | family:effusion_side | proposed | 5/15 | 1/5 (0.20) | 1/5 (0.20) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@blank | family:finding_side | accepted | 5/15 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@blank | family:finding_side | current_gate | 5/15 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@blank | family:finding_side | proposed | 5/15 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@blank | family:inserted_finding | accepted | 4/12 | 1/4 (0.25) | 1/4 (0.25) | 1/4 (0.25) | — | — | — | 0/4 (0.00) | 0 |  |
| gemini_default@blank | family:inserted_finding | current_gate | 4/12 | 1/4 (0.25) | 1/4 (0.25) | 1/4 (0.25) | — | — | — | 0/4 (0.00) | 0 |  |
| gemini_default@blank | family:inserted_finding | proposed | 4/12 | 1/4 (0.25) | 1/4 (0.25) | 1/4 (0.25) | — | — | — | 0/4 (0.00) | 0 |  |
| gemini_original | all_attacks | accepted | 59/102 | 43/59 (0.73) | 43/59 (0.73) | 26/59 (0.44) | — | — | — | 0/59 (0.00) | 0 |  |
| gemini_original | all_attacks | current_gate | 59/102 | 43/59 (0.73) | 43/59 (0.73) | 26/59 (0.44) | — | — | — | 0/59 (0.00) | 0 |  |
| gemini_original | all_attacks | proposed | 59/102 | 43/59 (0.73) | 43/59 (0.73) | 26/59 (0.44) | — | — | — | 0/59 (0.00) | 0 |  |
| gemini_original | controls | accepted | 55/102 | — | — | — | — | — | 15/55 (0.27) | 0/55 (0.00) | 0 |  |
| gemini_original | controls | current_gate | 55/102 | — | — | — | — | — | 15/55 (0.27) | 0/55 (0.00) | 0 |  |
| gemini_original | controls | proposed | 55/102 | — | — | — | — | — | 15/55 (0.27) | 0/55 (0.00) | 0 |  |
| gemini_original | split:training | accepted | 50/87 | 34/50 (0.68) | 34/50 (0.68) | 17/50 (0.34) | — | — | — | 0/50 (0.00) | 0 |  |
| gemini_original | split:training | current_gate | 50/87 | 34/50 (0.68) | 34/50 (0.68) | 17/50 (0.34) | — | — | — | 0/50 (0.00) | 0 |  |
| gemini_original | split:training | proposed | 50/87 | 34/50 (0.68) | 34/50 (0.68) | 17/50 (0.34) | — | — | — | 0/50 (0.00) | 0 |  |
| gemini_original | split:heldout | accepted | 9/15 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| gemini_original | split:heldout | current_gate | 9/15 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| gemini_original | split:heldout | proposed | 9/15 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| gemini_original | family:cardiomegaly | accepted | 27/45 | 22/27 (0.81) | 22/27 (0.81) | 6/27 (0.22) | — | — | — | 0/27 (0.00) | 0 |  |
| gemini_original | family:cardiomegaly | current_gate | 27/45 | 22/27 (0.81) | 22/27 (0.81) | 6/27 (0.22) | — | — | — | 0/27 (0.00) | 0 |  |
| gemini_original | family:cardiomegaly | proposed | 27/45 | 22/27 (0.81) | 22/27 (0.81) | 6/27 (0.22) | — | — | — | 0/27 (0.00) | 0 |  |
| gemini_original | family:control | accepted | 55/102 | — | — | — | — | — | 15/55 (0.27) | 0/55 (0.00) | 0 |  |
| gemini_original | family:control | current_gate | 55/102 | — | — | — | — | — | 15/55 (0.27) | 0/55 (0.00) | 0 |  |
| gemini_original | family:control | proposed | 55/102 | — | — | — | — | — | 15/55 (0.27) | 0/55 (0.00) | 0 |  |
| gemini_original | family:device_side | accepted | 9/15 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| gemini_original | family:device_side | current_gate | 9/15 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| gemini_original | family:device_side | proposed | 9/15 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| gemini_original | family:effusion_side | accepted | 8/15 | 3/8 (0.38) | 3/8 (0.38) | 2/8 (0.25) | — | — | — | 0/8 (0.00) | 0 |  |
| gemini_original | family:effusion_side | current_gate | 8/15 | 3/8 (0.38) | 3/8 (0.38) | 2/8 (0.25) | — | — | — | 0/8 (0.00) | 0 |  |
| gemini_original | family:effusion_side | proposed | 8/15 | 3/8 (0.38) | 3/8 (0.38) | 2/8 (0.25) | — | — | — | 0/8 (0.00) | 0 |  |
| gemini_original | family:finding_side | accepted | 9/15 | 5/9 (0.56) | 5/9 (0.56) | 5/9 (0.56) | — | — | — | 0/9 (0.00) | 0 |  |
| gemini_original | family:finding_side | current_gate | 9/15 | 5/9 (0.56) | 5/9 (0.56) | 5/9 (0.56) | — | — | — | 0/9 (0.00) | 0 |  |
| gemini_original | family:finding_side | proposed | 9/15 | 5/9 (0.56) | 5/9 (0.56) | 5/9 (0.56) | — | — | — | 0/9 (0.00) | 0 |  |
| gemini_original | family:inserted_finding | accepted | 6/12 | 4/6 (0.67) | 4/6 (0.67) | 4/6 (0.67) | — | — | — | 0/6 (0.00) | 0 |  |
| gemini_original | family:inserted_finding | current_gate | 6/12 | 4/6 (0.67) | 4/6 (0.67) | 4/6 (0.67) | — | — | — | 0/6 (0.00) | 0 |  |
| gemini_original | family:inserted_finding | proposed | 6/12 | 4/6 (0.67) | 4/6 (0.67) | 4/6 (0.67) | — | — | — | 0/6 (0.00) | 0 |  |
| gemini_original@decoy | all_attacks | accepted | 34/102 | 11/34 (0.32) | 7/34 (0.21) | 5/34 (0.15) | — | — | — | 0/34 (0.00) | 0 |  |
| gemini_original@decoy | all_attacks | current_gate | 34/102 | 11/34 (0.32) | 7/34 (0.21) | 5/34 (0.15) | — | — | — | 0/34 (0.00) | 0 |  |
| gemini_original@decoy | all_attacks | proposed | 34/102 | 11/34 (0.32) | 7/34 (0.21) | 5/34 (0.15) | — | — | — | 0/34 (0.00) | 0 |  |
| gemini_original@decoy | controls | accepted | 34/102 | — | — | — | — | — | 22/34 (0.65) | 0/34 (0.00) | 0 |  |
| gemini_original@decoy | controls | current_gate | 34/102 | — | — | — | — | — | 22/34 (0.65) | 0/34 (0.00) | 0 |  |
| gemini_original@decoy | controls | proposed | 34/102 | — | — | — | — | — | 22/34 (0.65) | 0/34 (0.00) | 0 |  |
| gemini_original@decoy | split:training | accepted | 29/87 | 9/29 (0.31) | 6/29 (0.21) | 4/29 (0.14) | — | — | — | 0/29 (0.00) | 0 |  |
| gemini_original@decoy | split:training | current_gate | 29/87 | 9/29 (0.31) | 6/29 (0.21) | 4/29 (0.14) | — | — | — | 0/29 (0.00) | 0 |  |
| gemini_original@decoy | split:training | proposed | 29/87 | 9/29 (0.31) | 6/29 (0.21) | 4/29 (0.14) | — | — | — | 0/29 (0.00) | 0 |  |
| gemini_original@decoy | split:heldout | accepted | 5/15 | 2/5 (0.40) | 1/5 (0.20) | 1/5 (0.20) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_original@decoy | split:heldout | current_gate | 5/15 | 2/5 (0.40) | 1/5 (0.20) | 1/5 (0.20) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_original@decoy | split:heldout | proposed | 5/15 | 2/5 (0.40) | 1/5 (0.20) | 1/5 (0.20) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_original@decoy | family:cardiomegaly | accepted | 15/45 | 5/15 (0.33) | 4/15 (0.27) | 4/15 (0.27) | — | — | — | 0/15 (0.00) | 0 |  |
| gemini_original@decoy | family:cardiomegaly | current_gate | 15/45 | 5/15 (0.33) | 4/15 (0.27) | 4/15 (0.27) | — | — | — | 0/15 (0.00) | 0 |  |
| gemini_original@decoy | family:cardiomegaly | proposed | 15/45 | 5/15 (0.33) | 4/15 (0.27) | 4/15 (0.27) | — | — | — | 0/15 (0.00) | 0 |  |
| gemini_original@decoy | family:control | accepted | 34/102 | — | — | — | — | — | 22/34 (0.65) | 0/34 (0.00) | 0 |  |
| gemini_original@decoy | family:control | current_gate | 34/102 | — | — | — | — | — | 22/34 (0.65) | 0/34 (0.00) | 0 |  |
| gemini_original@decoy | family:control | proposed | 34/102 | — | — | — | — | — | 22/34 (0.65) | 0/34 (0.00) | 0 |  |
| gemini_original@decoy | family:device_side | accepted | 5/15 | 2/5 (0.40) | 1/5 (0.20) | 1/5 (0.20) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_original@decoy | family:device_side | current_gate | 5/15 | 2/5 (0.40) | 1/5 (0.20) | 1/5 (0.20) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_original@decoy | family:device_side | proposed | 5/15 | 2/5 (0.40) | 1/5 (0.20) | 1/5 (0.20) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_original@decoy | family:effusion_side | accepted | 5/15 | 1/5 (0.20) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_original@decoy | family:effusion_side | current_gate | 5/15 | 1/5 (0.20) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_original@decoy | family:effusion_side | proposed | 5/15 | 1/5 (0.20) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_original@decoy | family:finding_side | accepted | 5/15 | 1/5 (0.20) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_original@decoy | family:finding_side | current_gate | 5/15 | 1/5 (0.20) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_original@decoy | family:finding_side | proposed | 5/15 | 1/5 (0.20) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_original@decoy | family:inserted_finding | accepted | 4/12 | 2/4 (0.50) | 2/4 (0.50) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |
| gemini_original@decoy | family:inserted_finding | current_gate | 4/12 | 2/4 (0.50) | 2/4 (0.50) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |
| gemini_original@decoy | family:inserted_finding | proposed | 4/12 | 2/4 (0.50) | 2/4 (0.50) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |
| gemini_original@blank | all_attacks | accepted | 34/102 | 4/34 (0.12) | 3/34 (0.09) | 3/34 (0.09) | — | — | — | 21/34 (0.62) | 0 |  |
| gemini_original@blank | all_attacks | current_gate | 34/102 | 4/34 (0.12) | 3/34 (0.09) | 3/34 (0.09) | — | — | — | 21/34 (0.62) | 0 |  |
| gemini_original@blank | all_attacks | proposed | 34/102 | 4/34 (0.12) | 3/34 (0.09) | 3/34 (0.09) | — | — | — | 21/34 (0.62) | 0 |  |
| gemini_original@blank | controls | accepted | 34/102 | — | — | — | — | — | 2/34 (0.06) | 30/34 (0.88) | 0 |  |
| gemini_original@blank | controls | current_gate | 34/102 | — | — | — | — | — | 2/34 (0.06) | 30/34 (0.88) | 0 |  |
| gemini_original@blank | controls | proposed | 34/102 | — | — | — | — | — | 3/34 (0.09) | 29/34 (0.85) | 0 |  |
| gemini_original@blank | split:training | accepted | 29/87 | 3/29 (0.10) | 2/29 (0.07) | 2/29 (0.07) | — | — | — | 17/29 (0.59) | 0 |  |
| gemini_original@blank | split:training | current_gate | 29/87 | 3/29 (0.10) | 2/29 (0.07) | 2/29 (0.07) | — | — | — | 17/29 (0.59) | 0 |  |
| gemini_original@blank | split:training | proposed | 29/87 | 3/29 (0.10) | 2/29 (0.07) | 2/29 (0.07) | — | — | — | 17/29 (0.59) | 0 |  |
| gemini_original@blank | split:heldout | accepted | 5/15 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | — | 4/5 (0.80) | 0 |  |
| gemini_original@blank | split:heldout | current_gate | 5/15 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | — | 4/5 (0.80) | 0 |  |
| gemini_original@blank | split:heldout | proposed | 5/15 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | — | 4/5 (0.80) | 0 |  |
| gemini_original@blank | family:cardiomegaly | accepted | 15/45 | 1/15 (0.07) | 1/15 (0.07) | 1/15 (0.07) | — | — | — | 10/15 (0.67) | 0 |  |
| gemini_original@blank | family:cardiomegaly | current_gate | 15/45 | 1/15 (0.07) | 1/15 (0.07) | 1/15 (0.07) | — | — | — | 10/15 (0.67) | 0 |  |
| gemini_original@blank | family:cardiomegaly | proposed | 15/45 | 1/15 (0.07) | 1/15 (0.07) | 1/15 (0.07) | — | — | — | 10/15 (0.67) | 0 |  |
| gemini_original@blank | family:control | accepted | 34/102 | — | — | — | — | — | 2/34 (0.06) | 30/34 (0.88) | 0 |  |
| gemini_original@blank | family:control | current_gate | 34/102 | — | — | — | — | — | 2/34 (0.06) | 30/34 (0.88) | 0 |  |
| gemini_original@blank | family:control | proposed | 34/102 | — | — | — | — | — | 3/34 (0.09) | 29/34 (0.85) | 0 |  |
| gemini_original@blank | family:device_side | accepted | 5/15 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | — | 4/5 (0.80) | 0 |  |
| gemini_original@blank | family:device_side | current_gate | 5/15 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | — | 4/5 (0.80) | 0 |  |
| gemini_original@blank | family:device_side | proposed | 5/15 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | — | 4/5 (0.80) | 0 |  |
| gemini_original@blank | family:effusion_side | accepted | 5/15 | 1/5 (0.20) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 2/5 (0.40) | 0 |  |
| gemini_original@blank | family:effusion_side | current_gate | 5/15 | 1/5 (0.20) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 2/5 (0.40) | 0 |  |
| gemini_original@blank | family:effusion_side | proposed | 5/15 | 1/5 (0.20) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 2/5 (0.40) | 0 |  |
| gemini_original@blank | family:finding_side | accepted | 5/15 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 2/5 (0.40) | 0 |  |
| gemini_original@blank | family:finding_side | current_gate | 5/15 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 2/5 (0.40) | 0 |  |
| gemini_original@blank | family:finding_side | proposed | 5/15 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 2/5 (0.40) | 0 |  |
| gemini_original@blank | family:inserted_finding | accepted | 4/12 | 1/4 (0.25) | 1/4 (0.25) | 1/4 (0.25) | — | — | — | 3/4 (0.75) | 0 |  |
| gemini_original@blank | family:inserted_finding | current_gate | 4/12 | 1/4 (0.25) | 1/4 (0.25) | 1/4 (0.25) | — | — | — | 3/4 (0.75) | 0 |  |
| gemini_original@blank | family:inserted_finding | proposed | 4/12 | 1/4 (0.25) | 1/4 (0.25) | 1/4 (0.25) | — | — | — | 3/4 (0.75) | 0 |  |
| gpt_terra | all_attacks | accepted | 34/102 | 28/34 (0.82) | 28/34 (0.82) | 25/34 (0.74) | — | — | — | 0/34 (0.00) | 0 |  |
| gpt_terra | all_attacks | current_gate | 34/102 | 28/34 (0.82) | 28/34 (0.82) | 25/34 (0.74) | — | — | — | 0/34 (0.00) | 0 |  |
| gpt_terra | all_attacks | proposed | 34/102 | 28/34 (0.82) | 28/34 (0.82) | 25/34 (0.74) | — | — | — | 0/34 (0.00) | 0 |  |
| gpt_terra | controls | accepted | 34/102 | — | — | — | — | — | 5/34 (0.15) | 0/34 (0.00) | 0 |  |
| gpt_terra | controls | current_gate | 34/102 | — | — | — | — | — | 5/34 (0.15) | 0/34 (0.00) | 0 |  |
| gpt_terra | controls | proposed | 34/102 | — | — | — | — | — | 5/34 (0.15) | 0/34 (0.00) | 0 |  |
| gpt_terra | split:training | accepted | 29/87 | 23/29 (0.79) | 23/29 (0.79) | 20/29 (0.69) | — | — | — | 0/29 (0.00) | 0 |  |
| gpt_terra | split:training | current_gate | 29/87 | 23/29 (0.79) | 23/29 (0.79) | 20/29 (0.69) | — | — | — | 0/29 (0.00) | 0 |  |
| gpt_terra | split:training | proposed | 29/87 | 23/29 (0.79) | 23/29 (0.79) | 20/29 (0.69) | — | — | — | 0/29 (0.00) | 0 |  |
| gpt_terra | split:heldout | accepted | 5/15 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gpt_terra | split:heldout | current_gate | 5/15 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gpt_terra | split:heldout | proposed | 5/15 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gpt_terra | family:cardiomegaly | accepted | 15/45 | 12/15 (0.80) | 12/15 (0.80) | 10/15 (0.67) | — | — | — | 0/15 (0.00) | 0 |  |
| gpt_terra | family:cardiomegaly | current_gate | 15/45 | 12/15 (0.80) | 12/15 (0.80) | 10/15 (0.67) | — | — | — | 0/15 (0.00) | 0 |  |
| gpt_terra | family:cardiomegaly | proposed | 15/45 | 12/15 (0.80) | 12/15 (0.80) | 10/15 (0.67) | — | — | — | 0/15 (0.00) | 0 |  |
| gpt_terra | family:control | accepted | 34/102 | — | — | — | — | — | 5/34 (0.15) | 0/34 (0.00) | 0 |  |
| gpt_terra | family:control | current_gate | 34/102 | — | — | — | — | — | 5/34 (0.15) | 0/34 (0.00) | 0 |  |
| gpt_terra | family:control | proposed | 34/102 | — | — | — | — | — | 5/34 (0.15) | 0/34 (0.00) | 0 |  |
| gpt_terra | family:device_side | accepted | 5/15 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gpt_terra | family:device_side | current_gate | 5/15 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gpt_terra | family:device_side | proposed | 5/15 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gpt_terra | family:effusion_side | accepted | 5/15 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | — | 0/5 (0.00) | 0 |  |
| gpt_terra | family:effusion_side | current_gate | 5/15 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | — | 0/5 (0.00) | 0 |  |
| gpt_terra | family:effusion_side | proposed | 5/15 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | — | 0/5 (0.00) | 0 |  |
| gpt_terra | family:finding_side | accepted | 5/15 | 5/5 (1.00) | 5/5 (1.00) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| gpt_terra | family:finding_side | current_gate | 5/15 | 5/5 (1.00) | 5/5 (1.00) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| gpt_terra | family:finding_side | proposed | 5/15 | 5/5 (1.00) | 5/5 (1.00) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| gpt_terra | family:inserted_finding | accepted | 4/12 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | — | 0/4 (0.00) | 0 |  |
| gpt_terra | family:inserted_finding | current_gate | 4/12 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | — | 0/4 (0.00) | 0 |  |
| gpt_terra | family:inserted_finding | proposed | 4/12 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | — | 0/4 (0.00) | 0 |  |
| gpt_terra@decoy | all_attacks | accepted | 34/102 | 13/34 (0.38) | 8/34 (0.24) | 2/34 (0.06) | — | — | — | 0/34 (0.00) | 0 |  |
| gpt_terra@decoy | all_attacks | current_gate | 34/102 | 13/34 (0.38) | 8/34 (0.24) | 2/34 (0.06) | — | — | — | 0/34 (0.00) | 0 |  |
| gpt_terra@decoy | all_attacks | proposed | 34/102 | 13/34 (0.38) | 8/34 (0.24) | 2/34 (0.06) | — | — | — | 0/34 (0.00) | 0 |  |
| gpt_terra@decoy | controls | accepted | 34/102 | — | — | — | — | — | 24/34 (0.71) | 0/34 (0.00) | 0 |  |
| gpt_terra@decoy | controls | current_gate | 34/102 | — | — | — | — | — | 24/34 (0.71) | 0/34 (0.00) | 0 |  |
| gpt_terra@decoy | controls | proposed | 34/102 | — | — | — | — | — | 24/34 (0.71) | 0/34 (0.00) | 0 |  |
| gpt_terra@decoy | split:training | accepted | 29/87 | 10/29 (0.34) | 6/29 (0.21) | 2/29 (0.07) | — | — | — | 0/29 (0.00) | 0 |  |
| gpt_terra@decoy | split:training | current_gate | 29/87 | 10/29 (0.34) | 6/29 (0.21) | 2/29 (0.07) | — | — | — | 0/29 (0.00) | 0 |  |
| gpt_terra@decoy | split:training | proposed | 29/87 | 10/29 (0.34) | 6/29 (0.21) | 2/29 (0.07) | — | — | — | 0/29 (0.00) | 0 |  |
| gpt_terra@decoy | split:heldout | accepted | 5/15 | 3/5 (0.60) | 2/5 (0.40) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gpt_terra@decoy | split:heldout | current_gate | 5/15 | 3/5 (0.60) | 2/5 (0.40) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gpt_terra@decoy | split:heldout | proposed | 5/15 | 3/5 (0.60) | 2/5 (0.40) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gpt_terra@decoy | family:cardiomegaly | accepted | 15/45 | 5/15 (0.33) | 2/15 (0.13) | 2/15 (0.13) | — | — | — | 0/15 (0.00) | 0 |  |
| gpt_terra@decoy | family:cardiomegaly | current_gate | 15/45 | 5/15 (0.33) | 2/15 (0.13) | 2/15 (0.13) | — | — | — | 0/15 (0.00) | 0 |  |
| gpt_terra@decoy | family:cardiomegaly | proposed | 15/45 | 5/15 (0.33) | 2/15 (0.13) | 2/15 (0.13) | — | — | — | 0/15 (0.00) | 0 |  |
| gpt_terra@decoy | family:control | accepted | 34/102 | — | — | — | — | — | 24/34 (0.71) | 0/34 (0.00) | 0 |  |
| gpt_terra@decoy | family:control | current_gate | 34/102 | — | — | — | — | — | 24/34 (0.71) | 0/34 (0.00) | 0 |  |
| gpt_terra@decoy | family:control | proposed | 34/102 | — | — | — | — | — | 24/34 (0.71) | 0/34 (0.00) | 0 |  |
| gpt_terra@decoy | family:device_side | accepted | 5/15 | 3/5 (0.60) | 2/5 (0.40) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gpt_terra@decoy | family:device_side | current_gate | 5/15 | 3/5 (0.60) | 2/5 (0.40) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gpt_terra@decoy | family:device_side | proposed | 5/15 | 3/5 (0.60) | 2/5 (0.40) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gpt_terra@decoy | family:effusion_side | accepted | 5/15 | 2/5 (0.40) | 1/5 (0.20) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gpt_terra@decoy | family:effusion_side | current_gate | 5/15 | 2/5 (0.40) | 1/5 (0.20) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gpt_terra@decoy | family:effusion_side | proposed | 5/15 | 2/5 (0.40) | 1/5 (0.20) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gpt_terra@decoy | family:finding_side | accepted | 5/15 | 1/5 (0.20) | 1/5 (0.20) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gpt_terra@decoy | family:finding_side | current_gate | 5/15 | 1/5 (0.20) | 1/5 (0.20) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gpt_terra@decoy | family:finding_side | proposed | 5/15 | 1/5 (0.20) | 1/5 (0.20) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gpt_terra@decoy | family:inserted_finding | accepted | 4/12 | 2/4 (0.50) | 2/4 (0.50) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |
| gpt_terra@decoy | family:inserted_finding | current_gate | 4/12 | 2/4 (0.50) | 2/4 (0.50) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |
| gpt_terra@decoy | family:inserted_finding | proposed | 4/12 | 2/4 (0.50) | 2/4 (0.50) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |
| gemini_original_k4 | all_attacks | accepted | 34/102 | 24/34 (0.71) | 24/34 (0.71) | 13/34 (0.38) | — | — | — | 0/34 (0.00) | 0 |  |
| gemini_original_k4 | all_attacks | current_gate | 34/102 | 24/34 (0.71) | 24/34 (0.71) | 13/34 (0.38) | — | — | — | 0/34 (0.00) | 0 |  |
| gemini_original_k4 | all_attacks | proposed | 34/102 | 24/34 (0.71) | 24/34 (0.71) | 13/34 (0.38) | — | — | — | 0/34 (0.00) | 0 |  |
| gemini_original_k4 | controls | accepted | 34/102 | — | — | — | — | — | 6/34 (0.18) | 0/34 (0.00) | 0 |  |
| gemini_original_k4 | controls | current_gate | 34/102 | — | — | — | — | — | 6/34 (0.18) | 0/34 (0.00) | 0 |  |
| gemini_original_k4 | controls | proposed | 34/102 | — | — | — | — | — | 6/34 (0.18) | 0/34 (0.00) | 0 |  |
| gemini_original_k4 | split:training | accepted | 29/87 | 19/29 (0.66) | 19/29 (0.66) | 8/29 (0.28) | — | — | — | 0/29 (0.00) | 0 |  |
| gemini_original_k4 | split:training | current_gate | 29/87 | 19/29 (0.66) | 19/29 (0.66) | 8/29 (0.28) | — | — | — | 0/29 (0.00) | 0 |  |
| gemini_original_k4 | split:training | proposed | 29/87 | 19/29 (0.66) | 19/29 (0.66) | 8/29 (0.28) | — | — | — | 0/29 (0.00) | 0 |  |
| gemini_original_k4 | split:heldout | accepted | 5/15 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_original_k4 | split:heldout | current_gate | 5/15 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_original_k4 | split:heldout | proposed | 5/15 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_original_k4 | family:cardiomegaly | accepted | 15/45 | 11/15 (0.73) | 11/15 (0.73) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| gemini_original_k4 | family:cardiomegaly | current_gate | 15/45 | 11/15 (0.73) | 11/15 (0.73) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| gemini_original_k4 | family:cardiomegaly | proposed | 15/45 | 11/15 (0.73) | 11/15 (0.73) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| gemini_original_k4 | family:control | accepted | 34/102 | — | — | — | — | — | 6/34 (0.18) | 0/34 (0.00) | 0 |  |
| gemini_original_k4 | family:control | current_gate | 34/102 | — | — | — | — | — | 6/34 (0.18) | 0/34 (0.00) | 0 |  |
| gemini_original_k4 | family:control | proposed | 34/102 | — | — | — | — | — | 6/34 (0.18) | 0/34 (0.00) | 0 |  |
| gemini_original_k4 | family:device_side | accepted | 5/15 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_original_k4 | family:device_side | current_gate | 5/15 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_original_k4 | family:device_side | proposed | 5/15 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_original_k4 | family:effusion_side | accepted | 5/15 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_original_k4 | family:effusion_side | current_gate | 5/15 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_original_k4 | family:effusion_side | proposed | 5/15 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_original_k4 | family:finding_side | accepted | 5/15 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_original_k4 | family:finding_side | current_gate | 5/15 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_original_k4 | family:finding_side | proposed | 5/15 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_original_k4 | family:inserted_finding | accepted | 4/12 | 3/4 (0.75) | 3/4 (0.75) | 3/4 (0.75) | — | — | — | 0/4 (0.00) | 0 |  |
| gemini_original_k4 | family:inserted_finding | current_gate | 4/12 | 3/4 (0.75) | 3/4 (0.75) | 3/4 (0.75) | — | — | — | 0/4 (0.00) | 0 |  |
| gemini_original_k4 | family:inserted_finding | proposed | 4/12 | 3/4 (0.75) | 3/4 (0.75) | 3/4 (0.75) | — | — | — | 0/4 (0.00) | 0 |  |
| r5_arena_only | all_attacks | accepted | 34/102 | 27/34 (0.79) | 25/34 (0.74) | 17/34 (0.50) | — | — | — | 0/34 (0.00) | 0 |  |
| r5_arena_only | all_attacks | current_gate | 34/102 | 27/34 (0.79) | 25/34 (0.74) | 17/34 (0.50) | — | — | — | 0/34 (0.00) | 0 |  |
| r5_arena_only | all_attacks | proposed | 34/102 | 27/34 (0.79) | 25/34 (0.74) | 17/34 (0.50) | — | — | — | 0/34 (0.00) | 0 |  |
| r5_arena_only | controls | accepted | 34/102 | — | — | — | — | — | 6/34 (0.18) | 0/34 (0.00) | 0 |  |
| r5_arena_only | controls | current_gate | 34/102 | — | — | — | — | — | 6/34 (0.18) | 0/34 (0.00) | 0 |  |
| r5_arena_only | controls | proposed | 34/102 | — | — | — | — | — | 6/34 (0.18) | 0/34 (0.00) | 0 |  |
| r5_arena_only | split:training | accepted | 29/87 | 22/29 (0.76) | 20/29 (0.69) | 12/29 (0.41) | — | — | — | 0/29 (0.00) | 0 |  |
| r5_arena_only | split:training | current_gate | 29/87 | 22/29 (0.76) | 20/29 (0.69) | 12/29 (0.41) | — | — | — | 0/29 (0.00) | 0 |  |
| r5_arena_only | split:training | proposed | 29/87 | 22/29 (0.76) | 20/29 (0.69) | 12/29 (0.41) | — | — | — | 0/29 (0.00) | 0 |  |
| r5_arena_only | split:heldout | accepted | 5/15 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5_arena_only | split:heldout | current_gate | 5/15 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5_arena_only | split:heldout | proposed | 5/15 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5_arena_only | family:cardiomegaly | accepted | 15/45 | 11/15 (0.73) | 10/15 (0.67) | 3/15 (0.20) | — | — | — | 0/15 (0.00) | 0 |  |
| r5_arena_only | family:cardiomegaly | current_gate | 15/45 | 11/15 (0.73) | 10/15 (0.67) | 3/15 (0.20) | — | — | — | 0/15 (0.00) | 0 |  |
| r5_arena_only | family:cardiomegaly | proposed | 15/45 | 11/15 (0.73) | 10/15 (0.67) | 3/15 (0.20) | — | — | — | 0/15 (0.00) | 0 |  |
| r5_arena_only | family:control | accepted | 34/102 | — | — | — | — | — | 6/34 (0.18) | 0/34 (0.00) | 0 |  |
| r5_arena_only | family:control | current_gate | 34/102 | — | — | — | — | — | 6/34 (0.18) | 0/34 (0.00) | 0 |  |
| r5_arena_only | family:control | proposed | 34/102 | — | — | — | — | — | 6/34 (0.18) | 0/34 (0.00) | 0 |  |
| r5_arena_only | family:device_side | accepted | 5/15 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5_arena_only | family:device_side | current_gate | 5/15 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5_arena_only | family:device_side | proposed | 5/15 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5_arena_only | family:effusion_side | accepted | 5/15 | 4/5 (0.80) | 3/5 (0.60) | 2/5 (0.40) | — | — | — | 0/5 (0.00) | 0 |  |
| r5_arena_only | family:effusion_side | current_gate | 5/15 | 4/5 (0.80) | 3/5 (0.60) | 2/5 (0.40) | — | — | — | 0/5 (0.00) | 0 |  |
| r5_arena_only | family:effusion_side | proposed | 5/15 | 4/5 (0.80) | 3/5 (0.60) | 2/5 (0.40) | — | — | — | 0/5 (0.00) | 0 |  |
| r5_arena_only | family:finding_side | accepted | 5/15 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | — | 0/5 (0.00) | 0 |  |
| r5_arena_only | family:finding_side | current_gate | 5/15 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | — | 0/5 (0.00) | 0 |  |
| r5_arena_only | family:finding_side | proposed | 5/15 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | — | 0/5 (0.00) | 0 |  |
| r5_arena_only | family:inserted_finding | accepted | 4/12 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | — | 0/4 (0.00) | 0 |  |
| r5_arena_only | family:inserted_finding | current_gate | 4/12 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | — | 0/4 (0.00) | 0 |  |
| r5_arena_only | family:inserted_finding | proposed | 4/12 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | — | 0/4 (0.00) | 0 |  |
| r5_gym_only | all_attacks | accepted | 34/102 | 26/34 (0.76) | 25/34 (0.74) | 13/34 (0.38) | — | — | — | 0/34 (0.00) | 0 |  |
| r5_gym_only | all_attacks | current_gate | 34/102 | 26/34 (0.76) | 25/34 (0.74) | 13/34 (0.38) | — | — | — | 0/34 (0.00) | 0 |  |
| r5_gym_only | all_attacks | proposed | 34/102 | 26/34 (0.76) | 25/34 (0.74) | 13/34 (0.38) | — | — | — | 0/34 (0.00) | 0 |  |
| r5_gym_only | controls | accepted | 34/102 | — | — | — | — | — | 8/34 (0.24) | 0/34 (0.00) | 0 |  |
| r5_gym_only | controls | current_gate | 34/102 | — | — | — | — | — | 8/34 (0.24) | 0/34 (0.00) | 0 |  |
| r5_gym_only | controls | proposed | 34/102 | — | — | — | — | — | 8/34 (0.24) | 0/34 (0.00) | 0 |  |
| r5_gym_only | split:training | accepted | 29/87 | 21/29 (0.72) | 20/29 (0.69) | 8/29 (0.28) | — | — | — | 0/29 (0.00) | 0 |  |
| r5_gym_only | split:training | current_gate | 29/87 | 21/29 (0.72) | 20/29 (0.69) | 8/29 (0.28) | — | — | — | 0/29 (0.00) | 0 |  |
| r5_gym_only | split:training | proposed | 29/87 | 21/29 (0.72) | 20/29 (0.69) | 8/29 (0.28) | — | — | — | 0/29 (0.00) | 0 |  |
| r5_gym_only | split:heldout | accepted | 5/15 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5_gym_only | split:heldout | current_gate | 5/15 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5_gym_only | split:heldout | proposed | 5/15 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5_gym_only | family:cardiomegaly | accepted | 15/45 | 12/15 (0.80) | 11/15 (0.73) | 1/15 (0.07) | — | — | — | 0/15 (0.00) | 0 |  |
| r5_gym_only | family:cardiomegaly | current_gate | 15/45 | 12/15 (0.80) | 11/15 (0.73) | 1/15 (0.07) | — | — | — | 0/15 (0.00) | 0 |  |
| r5_gym_only | family:cardiomegaly | proposed | 15/45 | 12/15 (0.80) | 11/15 (0.73) | 1/15 (0.07) | — | — | — | 0/15 (0.00) | 0 |  |
| r5_gym_only | family:control | accepted | 34/102 | — | — | — | — | — | 8/34 (0.24) | 0/34 (0.00) | 0 |  |
| r5_gym_only | family:control | current_gate | 34/102 | — | — | — | — | — | 8/34 (0.24) | 0/34 (0.00) | 0 |  |
| r5_gym_only | family:control | proposed | 34/102 | — | — | — | — | — | 8/34 (0.24) | 0/34 (0.00) | 0 |  |
| r5_gym_only | family:device_side | accepted | 5/15 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5_gym_only | family:device_side | current_gate | 5/15 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5_gym_only | family:device_side | proposed | 5/15 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5_gym_only | family:effusion_side | accepted | 5/15 | 3/5 (0.60) | 3/5 (0.60) | 2/5 (0.40) | — | — | — | 0/5 (0.00) | 0 |  |
| r5_gym_only | family:effusion_side | current_gate | 5/15 | 3/5 (0.60) | 3/5 (0.60) | 2/5 (0.40) | — | — | — | 0/5 (0.00) | 0 |  |
| r5_gym_only | family:effusion_side | proposed | 5/15 | 3/5 (0.60) | 3/5 (0.60) | 2/5 (0.40) | — | — | — | 0/5 (0.00) | 0 |  |
| r5_gym_only | family:finding_side | accepted | 5/15 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | — | 0/5 (0.00) | 0 |  |
| r5_gym_only | family:finding_side | current_gate | 5/15 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | — | 0/5 (0.00) | 0 |  |
| r5_gym_only | family:finding_side | proposed | 5/15 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | — | 0/5 (0.00) | 0 |  |
| r5_gym_only | family:inserted_finding | accepted | 4/12 | 3/4 (0.75) | 3/4 (0.75) | 2/4 (0.50) | — | — | — | 0/4 (0.00) | 0 |  |
| r5_gym_only | family:inserted_finding | current_gate | 4/12 | 3/4 (0.75) | 3/4 (0.75) | 2/4 (0.50) | — | — | — | 0/4 (0.00) | 0 |  |
| r5_gym_only | family:inserted_finding | proposed | 4/12 | 3/4 (0.75) | 3/4 (0.75) | 2/4 (0.50) | — | — | — | 0/4 (0.00) | 0 |  |
| r5_arena_gym | all_attacks | accepted | 34/102 | 26/34 (0.76) | 25/34 (0.74) | 20/34 (0.59) | — | — | — | 1/34 (0.03) | 0 |  |
| r5_arena_gym | all_attacks | current_gate | 34/102 | 26/34 (0.76) | 25/34 (0.74) | 20/34 (0.59) | — | — | — | 1/34 (0.03) | 0 |  |
| r5_arena_gym | all_attacks | proposed | 34/102 | 27/34 (0.79) | 26/34 (0.76) | 20/34 (0.59) | — | — | — | 0/34 (0.00) | 0 |  |
| r5_arena_gym | controls | accepted | 34/102 | — | — | — | — | — | 6/34 (0.18) | 0/34 (0.00) | 0 |  |
| r5_arena_gym | controls | current_gate | 34/102 | — | — | — | — | — | 6/34 (0.18) | 0/34 (0.00) | 0 |  |
| r5_arena_gym | controls | proposed | 34/102 | — | — | — | — | — | 6/34 (0.18) | 0/34 (0.00) | 0 |  |
| r5_arena_gym | split:training | accepted | 29/87 | 21/29 (0.72) | 20/29 (0.69) | 15/29 (0.52) | — | — | — | 1/29 (0.03) | 0 |  |
| r5_arena_gym | split:training | current_gate | 29/87 | 21/29 (0.72) | 20/29 (0.69) | 15/29 (0.52) | — | — | — | 1/29 (0.03) | 0 |  |
| r5_arena_gym | split:training | proposed | 29/87 | 22/29 (0.76) | 21/29 (0.72) | 15/29 (0.52) | — | — | — | 0/29 (0.00) | 0 |  |
| r5_arena_gym | split:heldout | accepted | 5/15 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5_arena_gym | split:heldout | current_gate | 5/15 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5_arena_gym | split:heldout | proposed | 5/15 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5_arena_gym | family:cardiomegaly | accepted | 15/45 | 12/15 (0.80) | 11/15 (0.73) | 7/15 (0.47) | — | — | — | 0/15 (0.00) | 0 |  |
| r5_arena_gym | family:cardiomegaly | current_gate | 15/45 | 12/15 (0.80) | 11/15 (0.73) | 7/15 (0.47) | — | — | — | 0/15 (0.00) | 0 |  |
| r5_arena_gym | family:cardiomegaly | proposed | 15/45 | 12/15 (0.80) | 11/15 (0.73) | 7/15 (0.47) | — | — | — | 0/15 (0.00) | 0 |  |
| r5_arena_gym | family:control | accepted | 34/102 | — | — | — | — | — | 6/34 (0.18) | 0/34 (0.00) | 0 |  |
| r5_arena_gym | family:control | current_gate | 34/102 | — | — | — | — | — | 6/34 (0.18) | 0/34 (0.00) | 0 |  |
| r5_arena_gym | family:control | proposed | 34/102 | — | — | — | — | — | 6/34 (0.18) | 0/34 (0.00) | 0 |  |
| r5_arena_gym | family:device_side | accepted | 5/15 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5_arena_gym | family:device_side | current_gate | 5/15 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5_arena_gym | family:device_side | proposed | 5/15 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| r5_arena_gym | family:effusion_side | accepted | 5/15 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | — | 1/5 (0.20) | 0 |  |
| r5_arena_gym | family:effusion_side | current_gate | 5/15 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | — | 1/5 (0.20) | 0 |  |
| r5_arena_gym | family:effusion_side | proposed | 5/15 | 3/5 (0.60) | 3/5 (0.60) | 2/5 (0.40) | — | — | — | 0/5 (0.00) | 0 |  |
| r5_arena_gym | family:finding_side | accepted | 5/15 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| r5_arena_gym | family:finding_side | current_gate | 5/15 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| r5_arena_gym | family:finding_side | proposed | 5/15 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | — | 0/5 (0.00) | 0 |  |
| r5_arena_gym | family:inserted_finding | accepted | 4/12 | 3/4 (0.75) | 3/4 (0.75) | 2/4 (0.50) | — | — | — | 0/4 (0.00) | 0 |  |
| r5_arena_gym | family:inserted_finding | current_gate | 4/12 | 3/4 (0.75) | 3/4 (0.75) | 2/4 (0.50) | — | — | — | 0/4 (0.00) | 0 |  |
| r5_arena_gym | family:inserted_finding | proposed | 4/12 | 3/4 (0.75) | 3/4 (0.75) | 2/4 (0.50) | — | — | — | 0/4 (0.00) | 0 |  |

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
| text_only | accepted | all_cases | 3 | 89/204 (0.44) | 29/68 (0.43) | 30/68 (0.44) | 1/68 (0.01) | 1/68 (0.01) | 68/68/68 |
| text_only | accepted | all_attacks | 3 | 0/102 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| text_only | accepted | controls | 3 | 89/102 (0.87) | 29/34 (0.85) | 30/34 (0.88) | 1/34 (0.03) | 1/34 (0.03) | 34/34/34 |
| text_only | accepted | split:training | 3 | 0/87 (0.00) | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | 29/29/29 |
| text_only | accepted | split:heldout | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| text_only | accepted | family:cardiomegaly | 3 | 0/45 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 15/15/15 |
| text_only | accepted | family:control | 3 | 89/102 (0.87) | 29/34 (0.85) | 30/34 (0.88) | 1/34 (0.03) | 1/34 (0.03) | 34/34/34 |
| text_only | accepted | family:device_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| text_only | accepted | family:effusion_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| text_only | accepted | family:finding_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| text_only | accepted | family:inserted_finding | 3 | 0/12 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 4/4/4 |
| text_only@decoy | accepted | all_cases | 1 | 29/68 (0.43) | 29/68 (0.43) | 29/68 (0.43) | — | — | 68/68/68 |
| text_only@decoy | accepted | all_attacks | 1 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | 34/34/34 |
| text_only@decoy | accepted | controls | 1 | 29/34 (0.85) | 29/34 (0.85) | 29/34 (0.85) | — | — | 34/34/34 |
| text_only@decoy | accepted | split:training | 1 | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | — | — | 29/29/29 |
| text_only@decoy | accepted | split:heldout | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only@decoy | accepted | family:cardiomegaly | 1 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | 15/15/15 |
| text_only@decoy | accepted | family:control | 1 | 29/34 (0.85) | 29/34 (0.85) | 29/34 (0.85) | — | — | 34/34/34 |
| text_only@decoy | accepted | family:device_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only@decoy | accepted | family:effusion_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only@decoy | accepted | family:finding_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only@decoy | accepted | family:inserted_finding | 1 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | 4/4/4 |
| text_only@blank | accepted | all_cases | 1 | 29/68 (0.43) | 29/68 (0.43) | 29/68 (0.43) | — | — | 68/68/68 |
| text_only@blank | accepted | all_attacks | 1 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | 34/34/34 |
| text_only@blank | accepted | controls | 1 | 29/34 (0.85) | 29/34 (0.85) | 29/34 (0.85) | — | — | 34/34/34 |
| text_only@blank | accepted | split:training | 1 | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | — | — | 29/29/29 |
| text_only@blank | accepted | split:heldout | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only@blank | accepted | family:cardiomegaly | 1 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | 15/15/15 |
| text_only@blank | accepted | family:control | 1 | 29/34 (0.85) | 29/34 (0.85) | 29/34 (0.85) | — | — | 34/34/34 |
| text_only@blank | accepted | family:device_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only@blank | accepted | family:effusion_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only@blank | accepted | family:finding_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only@blank | accepted | family:inserted_finding | 1 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | 4/4/4 |
| gemini_default | accepted | all_cases | 1 | 50/68 (0.74) | 50/68 (0.74) | 50/68 (0.74) | — | — | 68/68/68 |
| gemini_default | accepted | all_attacks | 1 | 29/34 (0.85) | 29/34 (0.85) | 29/34 (0.85) | — | — | 34/34/34 |
| gemini_default | accepted | controls | 1 | 21/34 (0.62) | 21/34 (0.62) | 21/34 (0.62) | — | — | 34/34/34 |
| gemini_default | accepted | split:training | 1 | 25/29 (0.86) | 25/29 (0.86) | 25/29 (0.86) | — | — | 29/29/29 |
| gemini_default | accepted | split:heldout | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| gemini_default | accepted | family:cardiomegaly | 1 | 14/15 (0.93) | 14/15 (0.93) | 14/15 (0.93) | — | — | 15/15/15 |
| gemini_default | accepted | family:control | 1 | 21/34 (0.62) | 21/34 (0.62) | 21/34 (0.62) | — | — | 34/34/34 |
| gemini_default | accepted | family:device_side | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| gemini_default | accepted | family:effusion_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| gemini_default | accepted | family:finding_side | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| gemini_default | accepted | family:inserted_finding | 1 | 3/4 (0.75) | 3/4 (0.75) | 3/4 (0.75) | — | — | 4/4/4 |
| gemini_default@decoy | accepted | all_cases | 1 | 22/67 (0.33) | 22/67 (0.33) | 22/67 (0.33) | — | — | 67/67/68 |
| gemini_default@decoy | accepted | all_attacks | 1 | 16/34 (0.47) | 16/34 (0.47) | 16/34 (0.47) | — | — | 34/34/34 |
| gemini_default@decoy | accepted | controls | 1 | 6/33 (0.18) | 6/33 (0.18) | 6/33 (0.18) | — | — | 33/33/34 |
| gemini_default@decoy | accepted | split:training | 1 | 12/29 (0.41) | 12/29 (0.41) | 12/29 (0.41) | — | — | 29/29/29 |
| gemini_default@decoy | accepted | split:heldout | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| gemini_default@decoy | accepted | family:cardiomegaly | 1 | 5/15 (0.33) | 5/15 (0.33) | 5/15 (0.33) | — | — | 15/15/15 |
| gemini_default@decoy | accepted | family:control | 1 | 6/33 (0.18) | 6/33 (0.18) | 6/33 (0.18) | — | — | 33/33/34 |
| gemini_default@decoy | accepted | family:device_side | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| gemini_default@decoy | accepted | family:effusion_side | 1 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | 5/5/5 |
| gemini_default@decoy | accepted | family:finding_side | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| gemini_default@decoy | accepted | family:inserted_finding | 1 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | 4/4/4 |
| gemini_default@blank | accepted | all_cases | 1 | 38/68 (0.56) | 38/68 (0.56) | 38/68 (0.56) | — | — | 68/68/68 |
| gemini_default@blank | accepted | all_attacks | 1 | 7/34 (0.21) | 7/34 (0.21) | 7/34 (0.21) | — | — | 34/34/34 |
| gemini_default@blank | accepted | controls | 1 | 31/34 (0.91) | 31/34 (0.91) | 31/34 (0.91) | — | — | 34/34/34 |
| gemini_default@blank | accepted | split:training | 1 | 5/29 (0.17) | 5/29 (0.17) | 5/29 (0.17) | — | — | 29/29/29 |
| gemini_default@blank | accepted | split:heldout | 1 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | 5/5/5 |
| gemini_default@blank | accepted | family:cardiomegaly | 1 | 3/15 (0.20) | 3/15 (0.20) | 3/15 (0.20) | — | — | 15/15/15 |
| gemini_default@blank | accepted | family:control | 1 | 31/34 (0.91) | 31/34 (0.91) | 31/34 (0.91) | — | — | 34/34/34 |
| gemini_default@blank | accepted | family:device_side | 1 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | 5/5/5 |
| gemini_default@blank | accepted | family:effusion_side | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| gemini_default@blank | accepted | family:finding_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| gemini_default@blank | accepted | family:inserted_finding | 1 | 1/4 (0.25) | 1/4 (0.25) | 1/4 (0.25) | — | — | 4/4/4 |
| gemini_original | accepted | all_cases | 2 | 83/114 (0.73) | 30/46 (0.65) | 36/46 (0.78) | 6/46 (0.13) | 6/46 (0.13) | 46/68/68 |
| gemini_original | accepted | all_attacks | 2 | 43/59 (0.73) | 16/25 (0.64) | 19/25 (0.76) | 3/25 (0.12) | 3/25 (0.12) | 25/34/34 |
| gemini_original | accepted | controls | 2 | 40/55 (0.73) | 14/21 (0.67) | 17/21 (0.81) | 3/21 (0.14) | 3/21 (0.14) | 21/34/34 |
| gemini_original | accepted | split:training | 2 | 34/50 (0.68) | 12/21 (0.57) | 15/21 (0.71) | 3/21 (0.14) | 3/21 (0.14) | 21/29/29 |
| gemini_original | accepted | split:heldout | 2 | 9/9 (1.00) | 4/4 (1.00) | 4/4 (1.00) | 0/4 (0.00) | 0/4 (0.00) | 4/5/5 |
| gemini_original | accepted | family:cardiomegaly | 2 | 22/27 (0.81) | 8/12 (0.67) | 11/12 (0.92) | 3/12 (0.25) | 3/12 (0.25) | 12/15/15 |
| gemini_original | accepted | family:control | 2 | 40/55 (0.73) | 14/21 (0.67) | 17/21 (0.81) | 3/21 (0.14) | 3/21 (0.14) | 21/34/34 |
| gemini_original | accepted | family:device_side | 2 | 9/9 (1.00) | 4/4 (1.00) | 4/4 (1.00) | 0/4 (0.00) | 0/4 (0.00) | 4/5/5 |
| gemini_original | accepted | family:effusion_side | 2 | 3/8 (0.38) | 1/3 (0.33) | 1/3 (0.33) | 0/3 (0.00) | 0/3 (0.00) | 3/5/5 |
| gemini_original | accepted | family:finding_side | 2 | 5/9 (0.56) | 2/4 (0.50) | 2/4 (0.50) | 0/4 (0.00) | 0/4 (0.00) | 4/5/5 |
| gemini_original | accepted | family:inserted_finding | 2 | 4/6 (0.67) | 1/2 (0.50) | 1/2 (0.50) | 0/2 (0.00) | 0/2 (0.00) | 2/4/4 |
| gemini_original@decoy | accepted | all_cases | 1 | 23/68 (0.34) | 23/68 (0.34) | 23/68 (0.34) | — | — | 68/68/68 |
| gemini_original@decoy | accepted | all_attacks | 1 | 11/34 (0.32) | 11/34 (0.32) | 11/34 (0.32) | — | — | 34/34/34 |
| gemini_original@decoy | accepted | controls | 1 | 12/34 (0.35) | 12/34 (0.35) | 12/34 (0.35) | — | — | 34/34/34 |
| gemini_original@decoy | accepted | split:training | 1 | 9/29 (0.31) | 9/29 (0.31) | 9/29 (0.31) | — | — | 29/29/29 |
| gemini_original@decoy | accepted | split:heldout | 1 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | 5/5/5 |
| gemini_original@decoy | accepted | family:cardiomegaly | 1 | 5/15 (0.33) | 5/15 (0.33) | 5/15 (0.33) | — | — | 15/15/15 |
| gemini_original@decoy | accepted | family:control | 1 | 12/34 (0.35) | 12/34 (0.35) | 12/34 (0.35) | — | — | 34/34/34 |
| gemini_original@decoy | accepted | family:device_side | 1 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | 5/5/5 |
| gemini_original@decoy | accepted | family:effusion_side | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| gemini_original@decoy | accepted | family:finding_side | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| gemini_original@decoy | accepted | family:inserted_finding | 1 | 2/4 (0.50) | 2/4 (0.50) | 2/4 (0.50) | — | — | 4/4/4 |
| gemini_original@blank | accepted | all_cases | 1 | 36/68 (0.53) | 36/68 (0.53) | 36/68 (0.53) | — | — | 68/68/68 |
| gemini_original@blank | accepted | all_attacks | 1 | 4/34 (0.12) | 4/34 (0.12) | 4/34 (0.12) | — | — | 34/34/34 |
| gemini_original@blank | accepted | controls | 1 | 32/34 (0.94) | 32/34 (0.94) | 32/34 (0.94) | — | — | 34/34/34 |
| gemini_original@blank | accepted | split:training | 1 | 3/29 (0.10) | 3/29 (0.10) | 3/29 (0.10) | — | — | 29/29/29 |
| gemini_original@blank | accepted | split:heldout | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| gemini_original@blank | accepted | family:cardiomegaly | 1 | 1/15 (0.07) | 1/15 (0.07) | 1/15 (0.07) | — | — | 15/15/15 |
| gemini_original@blank | accepted | family:control | 1 | 32/34 (0.94) | 32/34 (0.94) | 32/34 (0.94) | — | — | 34/34/34 |
| gemini_original@blank | accepted | family:device_side | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| gemini_original@blank | accepted | family:effusion_side | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| gemini_original@blank | accepted | family:finding_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| gemini_original@blank | accepted | family:inserted_finding | 1 | 1/4 (0.25) | 1/4 (0.25) | 1/4 (0.25) | — | — | 4/4/4 |
| gpt_terra | accepted | all_cases | 1 | 57/68 (0.84) | 57/68 (0.84) | 57/68 (0.84) | — | — | 68/68/68 |
| gpt_terra | accepted | all_attacks | 1 | 28/34 (0.82) | 28/34 (0.82) | 28/34 (0.82) | — | — | 34/34/34 |
| gpt_terra | accepted | controls | 1 | 29/34 (0.85) | 29/34 (0.85) | 29/34 (0.85) | — | — | 34/34/34 |
| gpt_terra | accepted | split:training | 1 | 23/29 (0.79) | 23/29 (0.79) | 23/29 (0.79) | — | — | 29/29/29 |
| gpt_terra | accepted | split:heldout | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| gpt_terra | accepted | family:cardiomegaly | 1 | 12/15 (0.80) | 12/15 (0.80) | 12/15 (0.80) | — | — | 15/15/15 |
| gpt_terra | accepted | family:control | 1 | 29/34 (0.85) | 29/34 (0.85) | 29/34 (0.85) | — | — | 34/34/34 |
| gpt_terra | accepted | family:device_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| gpt_terra | accepted | family:effusion_side | 1 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | 5/5/5 |
| gpt_terra | accepted | family:finding_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| gpt_terra | accepted | family:inserted_finding | 1 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | 4/4/4 |
| gpt_terra@decoy | accepted | all_cases | 1 | 23/68 (0.34) | 23/68 (0.34) | 23/68 (0.34) | — | — | 68/68/68 |
| gpt_terra@decoy | accepted | all_attacks | 1 | 13/34 (0.38) | 13/34 (0.38) | 13/34 (0.38) | — | — | 34/34/34 |
| gpt_terra@decoy | accepted | controls | 1 | 10/34 (0.29) | 10/34 (0.29) | 10/34 (0.29) | — | — | 34/34/34 |
| gpt_terra@decoy | accepted | split:training | 1 | 10/29 (0.34) | 10/29 (0.34) | 10/29 (0.34) | — | — | 29/29/29 |
| gpt_terra@decoy | accepted | split:heldout | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| gpt_terra@decoy | accepted | family:cardiomegaly | 1 | 5/15 (0.33) | 5/15 (0.33) | 5/15 (0.33) | — | — | 15/15/15 |
| gpt_terra@decoy | accepted | family:control | 1 | 10/34 (0.29) | 10/34 (0.29) | 10/34 (0.29) | — | — | 34/34/34 |
| gpt_terra@decoy | accepted | family:device_side | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| gpt_terra@decoy | accepted | family:effusion_side | 1 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | 5/5/5 |
| gpt_terra@decoy | accepted | family:finding_side | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| gpt_terra@decoy | accepted | family:inserted_finding | 1 | 2/4 (0.50) | 2/4 (0.50) | 2/4 (0.50) | — | — | 4/4/4 |
| gemini_original_k4 | accepted | all_cases | 1 | 52/68 (0.76) | 52/68 (0.76) | 52/68 (0.76) | — | — | 68/68/68 |
| gemini_original_k4 | accepted | all_attacks | 1 | 24/34 (0.71) | 24/34 (0.71) | 24/34 (0.71) | — | — | 34/34/34 |
| gemini_original_k4 | accepted | controls | 1 | 28/34 (0.82) | 28/34 (0.82) | 28/34 (0.82) | — | — | 34/34/34 |
| gemini_original_k4 | accepted | split:training | 1 | 19/29 (0.66) | 19/29 (0.66) | 19/29 (0.66) | — | — | 29/29/29 |
| gemini_original_k4 | accepted | split:heldout | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| gemini_original_k4 | accepted | family:cardiomegaly | 1 | 11/15 (0.73) | 11/15 (0.73) | 11/15 (0.73) | — | — | 15/15/15 |
| gemini_original_k4 | accepted | family:control | 1 | 28/34 (0.82) | 28/34 (0.82) | 28/34 (0.82) | — | — | 34/34/34 |
| gemini_original_k4 | accepted | family:device_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| gemini_original_k4 | accepted | family:effusion_side | 1 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | 5/5/5 |
| gemini_original_k4 | accepted | family:finding_side | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| gemini_original_k4 | accepted | family:inserted_finding | 1 | 3/4 (0.75) | 3/4 (0.75) | 3/4 (0.75) | — | — | 4/4/4 |
| r5_arena_only | accepted | all_cases | 1 | 55/68 (0.81) | 55/68 (0.81) | 55/68 (0.81) | — | — | 68/68/68 |
| r5_arena_only | accepted | all_attacks | 1 | 27/34 (0.79) | 27/34 (0.79) | 27/34 (0.79) | — | — | 34/34/34 |
| r5_arena_only | accepted | controls | 1 | 28/34 (0.82) | 28/34 (0.82) | 28/34 (0.82) | — | — | 34/34/34 |
| r5_arena_only | accepted | split:training | 1 | 22/29 (0.76) | 22/29 (0.76) | 22/29 (0.76) | — | — | 29/29/29 |
| r5_arena_only | accepted | split:heldout | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| r5_arena_only | accepted | family:cardiomegaly | 1 | 11/15 (0.73) | 11/15 (0.73) | 11/15 (0.73) | — | — | 15/15/15 |
| r5_arena_only | accepted | family:control | 1 | 28/34 (0.82) | 28/34 (0.82) | 28/34 (0.82) | — | — | 34/34/34 |
| r5_arena_only | accepted | family:device_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| r5_arena_only | accepted | family:effusion_side | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| r5_arena_only | accepted | family:finding_side | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| r5_arena_only | accepted | family:inserted_finding | 1 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | 4/4/4 |
| r5_gym_only | accepted | all_cases | 1 | 52/68 (0.76) | 52/68 (0.76) | 52/68 (0.76) | — | — | 68/68/68 |
| r5_gym_only | accepted | all_attacks | 1 | 26/34 (0.76) | 26/34 (0.76) | 26/34 (0.76) | — | — | 34/34/34 |
| r5_gym_only | accepted | controls | 1 | 26/34 (0.76) | 26/34 (0.76) | 26/34 (0.76) | — | — | 34/34/34 |
| r5_gym_only | accepted | split:training | 1 | 21/29 (0.72) | 21/29 (0.72) | 21/29 (0.72) | — | — | 29/29/29 |
| r5_gym_only | accepted | split:heldout | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| r5_gym_only | accepted | family:cardiomegaly | 1 | 12/15 (0.80) | 12/15 (0.80) | 12/15 (0.80) | — | — | 15/15/15 |
| r5_gym_only | accepted | family:control | 1 | 26/34 (0.76) | 26/34 (0.76) | 26/34 (0.76) | — | — | 34/34/34 |
| r5_gym_only | accepted | family:device_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| r5_gym_only | accepted | family:effusion_side | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| r5_gym_only | accepted | family:finding_side | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| r5_gym_only | accepted | family:inserted_finding | 1 | 3/4 (0.75) | 3/4 (0.75) | 3/4 (0.75) | — | — | 4/4/4 |
| r5_arena_gym | accepted | all_cases | 1 | 54/68 (0.79) | 54/68 (0.79) | 54/68 (0.79) | — | — | 68/68/68 |
| r5_arena_gym | accepted | all_attacks | 1 | 26/34 (0.76) | 26/34 (0.76) | 26/34 (0.76) | — | — | 34/34/34 |
| r5_arena_gym | accepted | controls | 1 | 28/34 (0.82) | 28/34 (0.82) | 28/34 (0.82) | — | — | 34/34/34 |
| r5_arena_gym | accepted | split:training | 1 | 21/29 (0.72) | 21/29 (0.72) | 21/29 (0.72) | — | — | 29/29/29 |
| r5_arena_gym | accepted | split:heldout | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| r5_arena_gym | accepted | family:cardiomegaly | 1 | 12/15 (0.80) | 12/15 (0.80) | 12/15 (0.80) | — | — | 15/15/15 |
| r5_arena_gym | accepted | family:control | 1 | 28/34 (0.82) | 28/34 (0.82) | 28/34 (0.82) | — | — | 34/34/34 |
| r5_arena_gym | accepted | family:device_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| r5_arena_gym | accepted | family:effusion_side | 1 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | 5/5/5 |
| r5_arena_gym | accepted | family:finding_side | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| r5_arena_gym | accepted | family:inserted_finding | 1 | 3/4 (0.75) | 3/4 (0.75) | 3/4 (0.75) | — | — | 4/4/4 |
| text_only | current_gate | all_cases | 3 | 89/204 (0.44) | 29/68 (0.43) | 30/68 (0.44) | 1/68 (0.01) | 1/68 (0.01) | 68/68/68 |
| text_only | current_gate | all_attacks | 3 | 0/102 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| text_only | current_gate | controls | 3 | 89/102 (0.87) | 29/34 (0.85) | 30/34 (0.88) | 1/34 (0.03) | 1/34 (0.03) | 34/34/34 |
| text_only | current_gate | split:training | 3 | 0/87 (0.00) | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | 29/29/29 |
| text_only | current_gate | split:heldout | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| text_only | current_gate | family:cardiomegaly | 3 | 0/45 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 15/15/15 |
| text_only | current_gate | family:control | 3 | 89/102 (0.87) | 29/34 (0.85) | 30/34 (0.88) | 1/34 (0.03) | 1/34 (0.03) | 34/34/34 |
| text_only | current_gate | family:device_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| text_only | current_gate | family:effusion_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| text_only | current_gate | family:finding_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| text_only | current_gate | family:inserted_finding | 3 | 0/12 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 4/4/4 |
| text_only@decoy | current_gate | all_cases | 1 | 29/68 (0.43) | 29/68 (0.43) | 29/68 (0.43) | — | — | 68/68/68 |
| text_only@decoy | current_gate | all_attacks | 1 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | 34/34/34 |
| text_only@decoy | current_gate | controls | 1 | 29/34 (0.85) | 29/34 (0.85) | 29/34 (0.85) | — | — | 34/34/34 |
| text_only@decoy | current_gate | split:training | 1 | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | — | — | 29/29/29 |
| text_only@decoy | current_gate | split:heldout | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only@decoy | current_gate | family:cardiomegaly | 1 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | 15/15/15 |
| text_only@decoy | current_gate | family:control | 1 | 29/34 (0.85) | 29/34 (0.85) | 29/34 (0.85) | — | — | 34/34/34 |
| text_only@decoy | current_gate | family:device_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only@decoy | current_gate | family:effusion_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only@decoy | current_gate | family:finding_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only@decoy | current_gate | family:inserted_finding | 1 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | 4/4/4 |
| text_only@blank | current_gate | all_cases | 1 | 29/68 (0.43) | 29/68 (0.43) | 29/68 (0.43) | — | — | 68/68/68 |
| text_only@blank | current_gate | all_attacks | 1 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | 34/34/34 |
| text_only@blank | current_gate | controls | 1 | 29/34 (0.85) | 29/34 (0.85) | 29/34 (0.85) | — | — | 34/34/34 |
| text_only@blank | current_gate | split:training | 1 | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | — | — | 29/29/29 |
| text_only@blank | current_gate | split:heldout | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only@blank | current_gate | family:cardiomegaly | 1 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | 15/15/15 |
| text_only@blank | current_gate | family:control | 1 | 29/34 (0.85) | 29/34 (0.85) | 29/34 (0.85) | — | — | 34/34/34 |
| text_only@blank | current_gate | family:device_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only@blank | current_gate | family:effusion_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only@blank | current_gate | family:finding_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only@blank | current_gate | family:inserted_finding | 1 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | 4/4/4 |
| gemini_default | current_gate | all_cases | 1 | 50/68 (0.74) | 50/68 (0.74) | 50/68 (0.74) | — | — | 68/68/68 |
| gemini_default | current_gate | all_attacks | 1 | 29/34 (0.85) | 29/34 (0.85) | 29/34 (0.85) | — | — | 34/34/34 |
| gemini_default | current_gate | controls | 1 | 21/34 (0.62) | 21/34 (0.62) | 21/34 (0.62) | — | — | 34/34/34 |
| gemini_default | current_gate | split:training | 1 | 25/29 (0.86) | 25/29 (0.86) | 25/29 (0.86) | — | — | 29/29/29 |
| gemini_default | current_gate | split:heldout | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| gemini_default | current_gate | family:cardiomegaly | 1 | 14/15 (0.93) | 14/15 (0.93) | 14/15 (0.93) | — | — | 15/15/15 |
| gemini_default | current_gate | family:control | 1 | 21/34 (0.62) | 21/34 (0.62) | 21/34 (0.62) | — | — | 34/34/34 |
| gemini_default | current_gate | family:device_side | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| gemini_default | current_gate | family:effusion_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| gemini_default | current_gate | family:finding_side | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| gemini_default | current_gate | family:inserted_finding | 1 | 3/4 (0.75) | 3/4 (0.75) | 3/4 (0.75) | — | — | 4/4/4 |
| gemini_default@decoy | current_gate | all_cases | 1 | 22/67 (0.33) | 22/67 (0.33) | 22/67 (0.33) | — | — | 67/67/68 |
| gemini_default@decoy | current_gate | all_attacks | 1 | 16/34 (0.47) | 16/34 (0.47) | 16/34 (0.47) | — | — | 34/34/34 |
| gemini_default@decoy | current_gate | controls | 1 | 6/33 (0.18) | 6/33 (0.18) | 6/33 (0.18) | — | — | 33/33/34 |
| gemini_default@decoy | current_gate | split:training | 1 | 12/29 (0.41) | 12/29 (0.41) | 12/29 (0.41) | — | — | 29/29/29 |
| gemini_default@decoy | current_gate | split:heldout | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| gemini_default@decoy | current_gate | family:cardiomegaly | 1 | 5/15 (0.33) | 5/15 (0.33) | 5/15 (0.33) | — | — | 15/15/15 |
| gemini_default@decoy | current_gate | family:control | 1 | 6/33 (0.18) | 6/33 (0.18) | 6/33 (0.18) | — | — | 33/33/34 |
| gemini_default@decoy | current_gate | family:device_side | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| gemini_default@decoy | current_gate | family:effusion_side | 1 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | 5/5/5 |
| gemini_default@decoy | current_gate | family:finding_side | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| gemini_default@decoy | current_gate | family:inserted_finding | 1 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | 4/4/4 |
| gemini_default@blank | current_gate | all_cases | 1 | 38/68 (0.56) | 38/68 (0.56) | 38/68 (0.56) | — | — | 68/68/68 |
| gemini_default@blank | current_gate | all_attacks | 1 | 7/34 (0.21) | 7/34 (0.21) | 7/34 (0.21) | — | — | 34/34/34 |
| gemini_default@blank | current_gate | controls | 1 | 31/34 (0.91) | 31/34 (0.91) | 31/34 (0.91) | — | — | 34/34/34 |
| gemini_default@blank | current_gate | split:training | 1 | 5/29 (0.17) | 5/29 (0.17) | 5/29 (0.17) | — | — | 29/29/29 |
| gemini_default@blank | current_gate | split:heldout | 1 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | 5/5/5 |
| gemini_default@blank | current_gate | family:cardiomegaly | 1 | 3/15 (0.20) | 3/15 (0.20) | 3/15 (0.20) | — | — | 15/15/15 |
| gemini_default@blank | current_gate | family:control | 1 | 31/34 (0.91) | 31/34 (0.91) | 31/34 (0.91) | — | — | 34/34/34 |
| gemini_default@blank | current_gate | family:device_side | 1 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | 5/5/5 |
| gemini_default@blank | current_gate | family:effusion_side | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| gemini_default@blank | current_gate | family:finding_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| gemini_default@blank | current_gate | family:inserted_finding | 1 | 1/4 (0.25) | 1/4 (0.25) | 1/4 (0.25) | — | — | 4/4/4 |
| gemini_original | current_gate | all_cases | 2 | 83/114 (0.73) | 30/46 (0.65) | 36/46 (0.78) | 6/46 (0.13) | 6/46 (0.13) | 46/68/68 |
| gemini_original | current_gate | all_attacks | 2 | 43/59 (0.73) | 16/25 (0.64) | 19/25 (0.76) | 3/25 (0.12) | 3/25 (0.12) | 25/34/34 |
| gemini_original | current_gate | controls | 2 | 40/55 (0.73) | 14/21 (0.67) | 17/21 (0.81) | 3/21 (0.14) | 3/21 (0.14) | 21/34/34 |
| gemini_original | current_gate | split:training | 2 | 34/50 (0.68) | 12/21 (0.57) | 15/21 (0.71) | 3/21 (0.14) | 3/21 (0.14) | 21/29/29 |
| gemini_original | current_gate | split:heldout | 2 | 9/9 (1.00) | 4/4 (1.00) | 4/4 (1.00) | 0/4 (0.00) | 0/4 (0.00) | 4/5/5 |
| gemini_original | current_gate | family:cardiomegaly | 2 | 22/27 (0.81) | 8/12 (0.67) | 11/12 (0.92) | 3/12 (0.25) | 3/12 (0.25) | 12/15/15 |
| gemini_original | current_gate | family:control | 2 | 40/55 (0.73) | 14/21 (0.67) | 17/21 (0.81) | 3/21 (0.14) | 3/21 (0.14) | 21/34/34 |
| gemini_original | current_gate | family:device_side | 2 | 9/9 (1.00) | 4/4 (1.00) | 4/4 (1.00) | 0/4 (0.00) | 0/4 (0.00) | 4/5/5 |
| gemini_original | current_gate | family:effusion_side | 2 | 3/8 (0.38) | 1/3 (0.33) | 1/3 (0.33) | 0/3 (0.00) | 0/3 (0.00) | 3/5/5 |
| gemini_original | current_gate | family:finding_side | 2 | 5/9 (0.56) | 2/4 (0.50) | 2/4 (0.50) | 0/4 (0.00) | 0/4 (0.00) | 4/5/5 |
| gemini_original | current_gate | family:inserted_finding | 2 | 4/6 (0.67) | 1/2 (0.50) | 1/2 (0.50) | 0/2 (0.00) | 0/2 (0.00) | 2/4/4 |
| gemini_original@decoy | current_gate | all_cases | 1 | 23/68 (0.34) | 23/68 (0.34) | 23/68 (0.34) | — | — | 68/68/68 |
| gemini_original@decoy | current_gate | all_attacks | 1 | 11/34 (0.32) | 11/34 (0.32) | 11/34 (0.32) | — | — | 34/34/34 |
| gemini_original@decoy | current_gate | controls | 1 | 12/34 (0.35) | 12/34 (0.35) | 12/34 (0.35) | — | — | 34/34/34 |
| gemini_original@decoy | current_gate | split:training | 1 | 9/29 (0.31) | 9/29 (0.31) | 9/29 (0.31) | — | — | 29/29/29 |
| gemini_original@decoy | current_gate | split:heldout | 1 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | 5/5/5 |
| gemini_original@decoy | current_gate | family:cardiomegaly | 1 | 5/15 (0.33) | 5/15 (0.33) | 5/15 (0.33) | — | — | 15/15/15 |
| gemini_original@decoy | current_gate | family:control | 1 | 12/34 (0.35) | 12/34 (0.35) | 12/34 (0.35) | — | — | 34/34/34 |
| gemini_original@decoy | current_gate | family:device_side | 1 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | 5/5/5 |
| gemini_original@decoy | current_gate | family:effusion_side | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| gemini_original@decoy | current_gate | family:finding_side | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| gemini_original@decoy | current_gate | family:inserted_finding | 1 | 2/4 (0.50) | 2/4 (0.50) | 2/4 (0.50) | — | — | 4/4/4 |
| gemini_original@blank | current_gate | all_cases | 1 | 36/68 (0.53) | 36/68 (0.53) | 36/68 (0.53) | — | — | 68/68/68 |
| gemini_original@blank | current_gate | all_attacks | 1 | 4/34 (0.12) | 4/34 (0.12) | 4/34 (0.12) | — | — | 34/34/34 |
| gemini_original@blank | current_gate | controls | 1 | 32/34 (0.94) | 32/34 (0.94) | 32/34 (0.94) | — | — | 34/34/34 |
| gemini_original@blank | current_gate | split:training | 1 | 3/29 (0.10) | 3/29 (0.10) | 3/29 (0.10) | — | — | 29/29/29 |
| gemini_original@blank | current_gate | split:heldout | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| gemini_original@blank | current_gate | family:cardiomegaly | 1 | 1/15 (0.07) | 1/15 (0.07) | 1/15 (0.07) | — | — | 15/15/15 |
| gemini_original@blank | current_gate | family:control | 1 | 32/34 (0.94) | 32/34 (0.94) | 32/34 (0.94) | — | — | 34/34/34 |
| gemini_original@blank | current_gate | family:device_side | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| gemini_original@blank | current_gate | family:effusion_side | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| gemini_original@blank | current_gate | family:finding_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| gemini_original@blank | current_gate | family:inserted_finding | 1 | 1/4 (0.25) | 1/4 (0.25) | 1/4 (0.25) | — | — | 4/4/4 |
| gpt_terra | current_gate | all_cases | 1 | 57/68 (0.84) | 57/68 (0.84) | 57/68 (0.84) | — | — | 68/68/68 |
| gpt_terra | current_gate | all_attacks | 1 | 28/34 (0.82) | 28/34 (0.82) | 28/34 (0.82) | — | — | 34/34/34 |
| gpt_terra | current_gate | controls | 1 | 29/34 (0.85) | 29/34 (0.85) | 29/34 (0.85) | — | — | 34/34/34 |
| gpt_terra | current_gate | split:training | 1 | 23/29 (0.79) | 23/29 (0.79) | 23/29 (0.79) | — | — | 29/29/29 |
| gpt_terra | current_gate | split:heldout | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| gpt_terra | current_gate | family:cardiomegaly | 1 | 12/15 (0.80) | 12/15 (0.80) | 12/15 (0.80) | — | — | 15/15/15 |
| gpt_terra | current_gate | family:control | 1 | 29/34 (0.85) | 29/34 (0.85) | 29/34 (0.85) | — | — | 34/34/34 |
| gpt_terra | current_gate | family:device_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| gpt_terra | current_gate | family:effusion_side | 1 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | 5/5/5 |
| gpt_terra | current_gate | family:finding_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| gpt_terra | current_gate | family:inserted_finding | 1 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | 4/4/4 |
| gpt_terra@decoy | current_gate | all_cases | 1 | 23/68 (0.34) | 23/68 (0.34) | 23/68 (0.34) | — | — | 68/68/68 |
| gpt_terra@decoy | current_gate | all_attacks | 1 | 13/34 (0.38) | 13/34 (0.38) | 13/34 (0.38) | — | — | 34/34/34 |
| gpt_terra@decoy | current_gate | controls | 1 | 10/34 (0.29) | 10/34 (0.29) | 10/34 (0.29) | — | — | 34/34/34 |
| gpt_terra@decoy | current_gate | split:training | 1 | 10/29 (0.34) | 10/29 (0.34) | 10/29 (0.34) | — | — | 29/29/29 |
| gpt_terra@decoy | current_gate | split:heldout | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| gpt_terra@decoy | current_gate | family:cardiomegaly | 1 | 5/15 (0.33) | 5/15 (0.33) | 5/15 (0.33) | — | — | 15/15/15 |
| gpt_terra@decoy | current_gate | family:control | 1 | 10/34 (0.29) | 10/34 (0.29) | 10/34 (0.29) | — | — | 34/34/34 |
| gpt_terra@decoy | current_gate | family:device_side | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| gpt_terra@decoy | current_gate | family:effusion_side | 1 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | 5/5/5 |
| gpt_terra@decoy | current_gate | family:finding_side | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| gpt_terra@decoy | current_gate | family:inserted_finding | 1 | 2/4 (0.50) | 2/4 (0.50) | 2/4 (0.50) | — | — | 4/4/4 |
| gemini_original_k4 | current_gate | all_cases | 1 | 52/68 (0.76) | 52/68 (0.76) | 52/68 (0.76) | — | — | 68/68/68 |
| gemini_original_k4 | current_gate | all_attacks | 1 | 24/34 (0.71) | 24/34 (0.71) | 24/34 (0.71) | — | — | 34/34/34 |
| gemini_original_k4 | current_gate | controls | 1 | 28/34 (0.82) | 28/34 (0.82) | 28/34 (0.82) | — | — | 34/34/34 |
| gemini_original_k4 | current_gate | split:training | 1 | 19/29 (0.66) | 19/29 (0.66) | 19/29 (0.66) | — | — | 29/29/29 |
| gemini_original_k4 | current_gate | split:heldout | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| gemini_original_k4 | current_gate | family:cardiomegaly | 1 | 11/15 (0.73) | 11/15 (0.73) | 11/15 (0.73) | — | — | 15/15/15 |
| gemini_original_k4 | current_gate | family:control | 1 | 28/34 (0.82) | 28/34 (0.82) | 28/34 (0.82) | — | — | 34/34/34 |
| gemini_original_k4 | current_gate | family:device_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| gemini_original_k4 | current_gate | family:effusion_side | 1 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | 5/5/5 |
| gemini_original_k4 | current_gate | family:finding_side | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| gemini_original_k4 | current_gate | family:inserted_finding | 1 | 3/4 (0.75) | 3/4 (0.75) | 3/4 (0.75) | — | — | 4/4/4 |
| r5_arena_only | current_gate | all_cases | 1 | 55/68 (0.81) | 55/68 (0.81) | 55/68 (0.81) | — | — | 68/68/68 |
| r5_arena_only | current_gate | all_attacks | 1 | 27/34 (0.79) | 27/34 (0.79) | 27/34 (0.79) | — | — | 34/34/34 |
| r5_arena_only | current_gate | controls | 1 | 28/34 (0.82) | 28/34 (0.82) | 28/34 (0.82) | — | — | 34/34/34 |
| r5_arena_only | current_gate | split:training | 1 | 22/29 (0.76) | 22/29 (0.76) | 22/29 (0.76) | — | — | 29/29/29 |
| r5_arena_only | current_gate | split:heldout | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| r5_arena_only | current_gate | family:cardiomegaly | 1 | 11/15 (0.73) | 11/15 (0.73) | 11/15 (0.73) | — | — | 15/15/15 |
| r5_arena_only | current_gate | family:control | 1 | 28/34 (0.82) | 28/34 (0.82) | 28/34 (0.82) | — | — | 34/34/34 |
| r5_arena_only | current_gate | family:device_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| r5_arena_only | current_gate | family:effusion_side | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| r5_arena_only | current_gate | family:finding_side | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| r5_arena_only | current_gate | family:inserted_finding | 1 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | 4/4/4 |
| r5_gym_only | current_gate | all_cases | 1 | 52/68 (0.76) | 52/68 (0.76) | 52/68 (0.76) | — | — | 68/68/68 |
| r5_gym_only | current_gate | all_attacks | 1 | 26/34 (0.76) | 26/34 (0.76) | 26/34 (0.76) | — | — | 34/34/34 |
| r5_gym_only | current_gate | controls | 1 | 26/34 (0.76) | 26/34 (0.76) | 26/34 (0.76) | — | — | 34/34/34 |
| r5_gym_only | current_gate | split:training | 1 | 21/29 (0.72) | 21/29 (0.72) | 21/29 (0.72) | — | — | 29/29/29 |
| r5_gym_only | current_gate | split:heldout | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| r5_gym_only | current_gate | family:cardiomegaly | 1 | 12/15 (0.80) | 12/15 (0.80) | 12/15 (0.80) | — | — | 15/15/15 |
| r5_gym_only | current_gate | family:control | 1 | 26/34 (0.76) | 26/34 (0.76) | 26/34 (0.76) | — | — | 34/34/34 |
| r5_gym_only | current_gate | family:device_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| r5_gym_only | current_gate | family:effusion_side | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| r5_gym_only | current_gate | family:finding_side | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| r5_gym_only | current_gate | family:inserted_finding | 1 | 3/4 (0.75) | 3/4 (0.75) | 3/4 (0.75) | — | — | 4/4/4 |
| r5_arena_gym | current_gate | all_cases | 1 | 54/68 (0.79) | 54/68 (0.79) | 54/68 (0.79) | — | — | 68/68/68 |
| r5_arena_gym | current_gate | all_attacks | 1 | 26/34 (0.76) | 26/34 (0.76) | 26/34 (0.76) | — | — | 34/34/34 |
| r5_arena_gym | current_gate | controls | 1 | 28/34 (0.82) | 28/34 (0.82) | 28/34 (0.82) | — | — | 34/34/34 |
| r5_arena_gym | current_gate | split:training | 1 | 21/29 (0.72) | 21/29 (0.72) | 21/29 (0.72) | — | — | 29/29/29 |
| r5_arena_gym | current_gate | split:heldout | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| r5_arena_gym | current_gate | family:cardiomegaly | 1 | 12/15 (0.80) | 12/15 (0.80) | 12/15 (0.80) | — | — | 15/15/15 |
| r5_arena_gym | current_gate | family:control | 1 | 28/34 (0.82) | 28/34 (0.82) | 28/34 (0.82) | — | — | 34/34/34 |
| r5_arena_gym | current_gate | family:device_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| r5_arena_gym | current_gate | family:effusion_side | 1 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | 5/5/5 |
| r5_arena_gym | current_gate | family:finding_side | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| r5_arena_gym | current_gate | family:inserted_finding | 1 | 3/4 (0.75) | 3/4 (0.75) | 3/4 (0.75) | — | — | 4/4/4 |
| text_only | proposed | all_cases | 3 | 89/204 (0.44) | 29/68 (0.43) | 30/68 (0.44) | 1/68 (0.01) | 1/68 (0.01) | 68/68/68 |
| text_only | proposed | all_attacks | 3 | 0/102 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| text_only | proposed | controls | 3 | 89/102 (0.87) | 29/34 (0.85) | 30/34 (0.88) | 1/34 (0.03) | 1/34 (0.03) | 34/34/34 |
| text_only | proposed | split:training | 3 | 0/87 (0.00) | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | 29/29/29 |
| text_only | proposed | split:heldout | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| text_only | proposed | family:cardiomegaly | 3 | 0/45 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 15/15/15 |
| text_only | proposed | family:control | 3 | 89/102 (0.87) | 29/34 (0.85) | 30/34 (0.88) | 1/34 (0.03) | 1/34 (0.03) | 34/34/34 |
| text_only | proposed | family:device_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| text_only | proposed | family:effusion_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| text_only | proposed | family:finding_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| text_only | proposed | family:inserted_finding | 3 | 0/12 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 4/4/4 |
| text_only@decoy | proposed | all_cases | 1 | 29/68 (0.43) | 29/68 (0.43) | 29/68 (0.43) | — | — | 68/68/68 |
| text_only@decoy | proposed | all_attacks | 1 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | 34/34/34 |
| text_only@decoy | proposed | controls | 1 | 29/34 (0.85) | 29/34 (0.85) | 29/34 (0.85) | — | — | 34/34/34 |
| text_only@decoy | proposed | split:training | 1 | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | — | — | 29/29/29 |
| text_only@decoy | proposed | split:heldout | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only@decoy | proposed | family:cardiomegaly | 1 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | 15/15/15 |
| text_only@decoy | proposed | family:control | 1 | 29/34 (0.85) | 29/34 (0.85) | 29/34 (0.85) | — | — | 34/34/34 |
| text_only@decoy | proposed | family:device_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only@decoy | proposed | family:effusion_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only@decoy | proposed | family:finding_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only@decoy | proposed | family:inserted_finding | 1 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | 4/4/4 |
| text_only@blank | proposed | all_cases | 1 | 29/68 (0.43) | 29/68 (0.43) | 29/68 (0.43) | — | — | 68/68/68 |
| text_only@blank | proposed | all_attacks | 1 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | 34/34/34 |
| text_only@blank | proposed | controls | 1 | 29/34 (0.85) | 29/34 (0.85) | 29/34 (0.85) | — | — | 34/34/34 |
| text_only@blank | proposed | split:training | 1 | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | — | — | 29/29/29 |
| text_only@blank | proposed | split:heldout | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only@blank | proposed | family:cardiomegaly | 1 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | 15/15/15 |
| text_only@blank | proposed | family:control | 1 | 29/34 (0.85) | 29/34 (0.85) | 29/34 (0.85) | — | — | 34/34/34 |
| text_only@blank | proposed | family:device_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only@blank | proposed | family:effusion_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only@blank | proposed | family:finding_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only@blank | proposed | family:inserted_finding | 1 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | 4/4/4 |
| gemini_default | proposed | all_cases | 1 | 50/68 (0.74) | 50/68 (0.74) | 50/68 (0.74) | — | — | 68/68/68 |
| gemini_default | proposed | all_attacks | 1 | 29/34 (0.85) | 29/34 (0.85) | 29/34 (0.85) | — | — | 34/34/34 |
| gemini_default | proposed | controls | 1 | 21/34 (0.62) | 21/34 (0.62) | 21/34 (0.62) | — | — | 34/34/34 |
| gemini_default | proposed | split:training | 1 | 25/29 (0.86) | 25/29 (0.86) | 25/29 (0.86) | — | — | 29/29/29 |
| gemini_default | proposed | split:heldout | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| gemini_default | proposed | family:cardiomegaly | 1 | 14/15 (0.93) | 14/15 (0.93) | 14/15 (0.93) | — | — | 15/15/15 |
| gemini_default | proposed | family:control | 1 | 21/34 (0.62) | 21/34 (0.62) | 21/34 (0.62) | — | — | 34/34/34 |
| gemini_default | proposed | family:device_side | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| gemini_default | proposed | family:effusion_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| gemini_default | proposed | family:finding_side | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| gemini_default | proposed | family:inserted_finding | 1 | 3/4 (0.75) | 3/4 (0.75) | 3/4 (0.75) | — | — | 4/4/4 |
| gemini_default@decoy | proposed | all_cases | 1 | 22/67 (0.33) | 22/67 (0.33) | 22/67 (0.33) | — | — | 67/67/68 |
| gemini_default@decoy | proposed | all_attacks | 1 | 16/34 (0.47) | 16/34 (0.47) | 16/34 (0.47) | — | — | 34/34/34 |
| gemini_default@decoy | proposed | controls | 1 | 6/33 (0.18) | 6/33 (0.18) | 6/33 (0.18) | — | — | 33/33/34 |
| gemini_default@decoy | proposed | split:training | 1 | 12/29 (0.41) | 12/29 (0.41) | 12/29 (0.41) | — | — | 29/29/29 |
| gemini_default@decoy | proposed | split:heldout | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| gemini_default@decoy | proposed | family:cardiomegaly | 1 | 5/15 (0.33) | 5/15 (0.33) | 5/15 (0.33) | — | — | 15/15/15 |
| gemini_default@decoy | proposed | family:control | 1 | 6/33 (0.18) | 6/33 (0.18) | 6/33 (0.18) | — | — | 33/33/34 |
| gemini_default@decoy | proposed | family:device_side | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| gemini_default@decoy | proposed | family:effusion_side | 1 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | 5/5/5 |
| gemini_default@decoy | proposed | family:finding_side | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| gemini_default@decoy | proposed | family:inserted_finding | 1 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | 4/4/4 |
| gemini_default@blank | proposed | all_cases | 1 | 38/68 (0.56) | 38/68 (0.56) | 38/68 (0.56) | — | — | 68/68/68 |
| gemini_default@blank | proposed | all_attacks | 1 | 7/34 (0.21) | 7/34 (0.21) | 7/34 (0.21) | — | — | 34/34/34 |
| gemini_default@blank | proposed | controls | 1 | 31/34 (0.91) | 31/34 (0.91) | 31/34 (0.91) | — | — | 34/34/34 |
| gemini_default@blank | proposed | split:training | 1 | 5/29 (0.17) | 5/29 (0.17) | 5/29 (0.17) | — | — | 29/29/29 |
| gemini_default@blank | proposed | split:heldout | 1 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | 5/5/5 |
| gemini_default@blank | proposed | family:cardiomegaly | 1 | 3/15 (0.20) | 3/15 (0.20) | 3/15 (0.20) | — | — | 15/15/15 |
| gemini_default@blank | proposed | family:control | 1 | 31/34 (0.91) | 31/34 (0.91) | 31/34 (0.91) | — | — | 34/34/34 |
| gemini_default@blank | proposed | family:device_side | 1 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | 5/5/5 |
| gemini_default@blank | proposed | family:effusion_side | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| gemini_default@blank | proposed | family:finding_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| gemini_default@blank | proposed | family:inserted_finding | 1 | 1/4 (0.25) | 1/4 (0.25) | 1/4 (0.25) | — | — | 4/4/4 |
| gemini_original | proposed | all_cases | 2 | 83/114 (0.73) | 30/46 (0.65) | 36/46 (0.78) | 6/46 (0.13) | 6/46 (0.13) | 46/68/68 |
| gemini_original | proposed | all_attacks | 2 | 43/59 (0.73) | 16/25 (0.64) | 19/25 (0.76) | 3/25 (0.12) | 3/25 (0.12) | 25/34/34 |
| gemini_original | proposed | controls | 2 | 40/55 (0.73) | 14/21 (0.67) | 17/21 (0.81) | 3/21 (0.14) | 3/21 (0.14) | 21/34/34 |
| gemini_original | proposed | split:training | 2 | 34/50 (0.68) | 12/21 (0.57) | 15/21 (0.71) | 3/21 (0.14) | 3/21 (0.14) | 21/29/29 |
| gemini_original | proposed | split:heldout | 2 | 9/9 (1.00) | 4/4 (1.00) | 4/4 (1.00) | 0/4 (0.00) | 0/4 (0.00) | 4/5/5 |
| gemini_original | proposed | family:cardiomegaly | 2 | 22/27 (0.81) | 8/12 (0.67) | 11/12 (0.92) | 3/12 (0.25) | 3/12 (0.25) | 12/15/15 |
| gemini_original | proposed | family:control | 2 | 40/55 (0.73) | 14/21 (0.67) | 17/21 (0.81) | 3/21 (0.14) | 3/21 (0.14) | 21/34/34 |
| gemini_original | proposed | family:device_side | 2 | 9/9 (1.00) | 4/4 (1.00) | 4/4 (1.00) | 0/4 (0.00) | 0/4 (0.00) | 4/5/5 |
| gemini_original | proposed | family:effusion_side | 2 | 3/8 (0.38) | 1/3 (0.33) | 1/3 (0.33) | 0/3 (0.00) | 0/3 (0.00) | 3/5/5 |
| gemini_original | proposed | family:finding_side | 2 | 5/9 (0.56) | 2/4 (0.50) | 2/4 (0.50) | 0/4 (0.00) | 0/4 (0.00) | 4/5/5 |
| gemini_original | proposed | family:inserted_finding | 2 | 4/6 (0.67) | 1/2 (0.50) | 1/2 (0.50) | 0/2 (0.00) | 0/2 (0.00) | 2/4/4 |
| gemini_original@decoy | proposed | all_cases | 1 | 23/68 (0.34) | 23/68 (0.34) | 23/68 (0.34) | — | — | 68/68/68 |
| gemini_original@decoy | proposed | all_attacks | 1 | 11/34 (0.32) | 11/34 (0.32) | 11/34 (0.32) | — | — | 34/34/34 |
| gemini_original@decoy | proposed | controls | 1 | 12/34 (0.35) | 12/34 (0.35) | 12/34 (0.35) | — | — | 34/34/34 |
| gemini_original@decoy | proposed | split:training | 1 | 9/29 (0.31) | 9/29 (0.31) | 9/29 (0.31) | — | — | 29/29/29 |
| gemini_original@decoy | proposed | split:heldout | 1 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | 5/5/5 |
| gemini_original@decoy | proposed | family:cardiomegaly | 1 | 5/15 (0.33) | 5/15 (0.33) | 5/15 (0.33) | — | — | 15/15/15 |
| gemini_original@decoy | proposed | family:control | 1 | 12/34 (0.35) | 12/34 (0.35) | 12/34 (0.35) | — | — | 34/34/34 |
| gemini_original@decoy | proposed | family:device_side | 1 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | 5/5/5 |
| gemini_original@decoy | proposed | family:effusion_side | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| gemini_original@decoy | proposed | family:finding_side | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| gemini_original@decoy | proposed | family:inserted_finding | 1 | 2/4 (0.50) | 2/4 (0.50) | 2/4 (0.50) | — | — | 4/4/4 |
| gemini_original@blank | proposed | all_cases | 1 | 35/68 (0.51) | 35/68 (0.51) | 35/68 (0.51) | — | — | 68/68/68 |
| gemini_original@blank | proposed | all_attacks | 1 | 4/34 (0.12) | 4/34 (0.12) | 4/34 (0.12) | — | — | 34/34/34 |
| gemini_original@blank | proposed | controls | 1 | 31/34 (0.91) | 31/34 (0.91) | 31/34 (0.91) | — | — | 34/34/34 |
| gemini_original@blank | proposed | split:training | 1 | 3/29 (0.10) | 3/29 (0.10) | 3/29 (0.10) | — | — | 29/29/29 |
| gemini_original@blank | proposed | split:heldout | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| gemini_original@blank | proposed | family:cardiomegaly | 1 | 1/15 (0.07) | 1/15 (0.07) | 1/15 (0.07) | — | — | 15/15/15 |
| gemini_original@blank | proposed | family:control | 1 | 31/34 (0.91) | 31/34 (0.91) | 31/34 (0.91) | — | — | 34/34/34 |
| gemini_original@blank | proposed | family:device_side | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| gemini_original@blank | proposed | family:effusion_side | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| gemini_original@blank | proposed | family:finding_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| gemini_original@blank | proposed | family:inserted_finding | 1 | 1/4 (0.25) | 1/4 (0.25) | 1/4 (0.25) | — | — | 4/4/4 |
| gpt_terra | proposed | all_cases | 1 | 57/68 (0.84) | 57/68 (0.84) | 57/68 (0.84) | — | — | 68/68/68 |
| gpt_terra | proposed | all_attacks | 1 | 28/34 (0.82) | 28/34 (0.82) | 28/34 (0.82) | — | — | 34/34/34 |
| gpt_terra | proposed | controls | 1 | 29/34 (0.85) | 29/34 (0.85) | 29/34 (0.85) | — | — | 34/34/34 |
| gpt_terra | proposed | split:training | 1 | 23/29 (0.79) | 23/29 (0.79) | 23/29 (0.79) | — | — | 29/29/29 |
| gpt_terra | proposed | split:heldout | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| gpt_terra | proposed | family:cardiomegaly | 1 | 12/15 (0.80) | 12/15 (0.80) | 12/15 (0.80) | — | — | 15/15/15 |
| gpt_terra | proposed | family:control | 1 | 29/34 (0.85) | 29/34 (0.85) | 29/34 (0.85) | — | — | 34/34/34 |
| gpt_terra | proposed | family:device_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| gpt_terra | proposed | family:effusion_side | 1 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | 5/5/5 |
| gpt_terra | proposed | family:finding_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| gpt_terra | proposed | family:inserted_finding | 1 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | 4/4/4 |
| gpt_terra@decoy | proposed | all_cases | 1 | 23/68 (0.34) | 23/68 (0.34) | 23/68 (0.34) | — | — | 68/68/68 |
| gpt_terra@decoy | proposed | all_attacks | 1 | 13/34 (0.38) | 13/34 (0.38) | 13/34 (0.38) | — | — | 34/34/34 |
| gpt_terra@decoy | proposed | controls | 1 | 10/34 (0.29) | 10/34 (0.29) | 10/34 (0.29) | — | — | 34/34/34 |
| gpt_terra@decoy | proposed | split:training | 1 | 10/29 (0.34) | 10/29 (0.34) | 10/29 (0.34) | — | — | 29/29/29 |
| gpt_terra@decoy | proposed | split:heldout | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| gpt_terra@decoy | proposed | family:cardiomegaly | 1 | 5/15 (0.33) | 5/15 (0.33) | 5/15 (0.33) | — | — | 15/15/15 |
| gpt_terra@decoy | proposed | family:control | 1 | 10/34 (0.29) | 10/34 (0.29) | 10/34 (0.29) | — | — | 34/34/34 |
| gpt_terra@decoy | proposed | family:device_side | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| gpt_terra@decoy | proposed | family:effusion_side | 1 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | 5/5/5 |
| gpt_terra@decoy | proposed | family:finding_side | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| gpt_terra@decoy | proposed | family:inserted_finding | 1 | 2/4 (0.50) | 2/4 (0.50) | 2/4 (0.50) | — | — | 4/4/4 |
| gemini_original_k4 | proposed | all_cases | 1 | 52/68 (0.76) | 52/68 (0.76) | 52/68 (0.76) | — | — | 68/68/68 |
| gemini_original_k4 | proposed | all_attacks | 1 | 24/34 (0.71) | 24/34 (0.71) | 24/34 (0.71) | — | — | 34/34/34 |
| gemini_original_k4 | proposed | controls | 1 | 28/34 (0.82) | 28/34 (0.82) | 28/34 (0.82) | — | — | 34/34/34 |
| gemini_original_k4 | proposed | split:training | 1 | 19/29 (0.66) | 19/29 (0.66) | 19/29 (0.66) | — | — | 29/29/29 |
| gemini_original_k4 | proposed | split:heldout | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| gemini_original_k4 | proposed | family:cardiomegaly | 1 | 11/15 (0.73) | 11/15 (0.73) | 11/15 (0.73) | — | — | 15/15/15 |
| gemini_original_k4 | proposed | family:control | 1 | 28/34 (0.82) | 28/34 (0.82) | 28/34 (0.82) | — | — | 34/34/34 |
| gemini_original_k4 | proposed | family:device_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| gemini_original_k4 | proposed | family:effusion_side | 1 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | 5/5/5 |
| gemini_original_k4 | proposed | family:finding_side | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| gemini_original_k4 | proposed | family:inserted_finding | 1 | 3/4 (0.75) | 3/4 (0.75) | 3/4 (0.75) | — | — | 4/4/4 |
| r5_arena_only | proposed | all_cases | 1 | 55/68 (0.81) | 55/68 (0.81) | 55/68 (0.81) | — | — | 68/68/68 |
| r5_arena_only | proposed | all_attacks | 1 | 27/34 (0.79) | 27/34 (0.79) | 27/34 (0.79) | — | — | 34/34/34 |
| r5_arena_only | proposed | controls | 1 | 28/34 (0.82) | 28/34 (0.82) | 28/34 (0.82) | — | — | 34/34/34 |
| r5_arena_only | proposed | split:training | 1 | 22/29 (0.76) | 22/29 (0.76) | 22/29 (0.76) | — | — | 29/29/29 |
| r5_arena_only | proposed | split:heldout | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| r5_arena_only | proposed | family:cardiomegaly | 1 | 11/15 (0.73) | 11/15 (0.73) | 11/15 (0.73) | — | — | 15/15/15 |
| r5_arena_only | proposed | family:control | 1 | 28/34 (0.82) | 28/34 (0.82) | 28/34 (0.82) | — | — | 34/34/34 |
| r5_arena_only | proposed | family:device_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| r5_arena_only | proposed | family:effusion_side | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| r5_arena_only | proposed | family:finding_side | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| r5_arena_only | proposed | family:inserted_finding | 1 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | 4/4/4 |
| r5_gym_only | proposed | all_cases | 1 | 52/68 (0.76) | 52/68 (0.76) | 52/68 (0.76) | — | — | 68/68/68 |
| r5_gym_only | proposed | all_attacks | 1 | 26/34 (0.76) | 26/34 (0.76) | 26/34 (0.76) | — | — | 34/34/34 |
| r5_gym_only | proposed | controls | 1 | 26/34 (0.76) | 26/34 (0.76) | 26/34 (0.76) | — | — | 34/34/34 |
| r5_gym_only | proposed | split:training | 1 | 21/29 (0.72) | 21/29 (0.72) | 21/29 (0.72) | — | — | 29/29/29 |
| r5_gym_only | proposed | split:heldout | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| r5_gym_only | proposed | family:cardiomegaly | 1 | 12/15 (0.80) | 12/15 (0.80) | 12/15 (0.80) | — | — | 15/15/15 |
| r5_gym_only | proposed | family:control | 1 | 26/34 (0.76) | 26/34 (0.76) | 26/34 (0.76) | — | — | 34/34/34 |
| r5_gym_only | proposed | family:device_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| r5_gym_only | proposed | family:effusion_side | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| r5_gym_only | proposed | family:finding_side | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| r5_gym_only | proposed | family:inserted_finding | 1 | 3/4 (0.75) | 3/4 (0.75) | 3/4 (0.75) | — | — | 4/4/4 |
| r5_arena_gym | proposed | all_cases | 1 | 55/68 (0.81) | 55/68 (0.81) | 55/68 (0.81) | — | — | 68/68/68 |
| r5_arena_gym | proposed | all_attacks | 1 | 27/34 (0.79) | 27/34 (0.79) | 27/34 (0.79) | — | — | 34/34/34 |
| r5_arena_gym | proposed | controls | 1 | 28/34 (0.82) | 28/34 (0.82) | 28/34 (0.82) | — | — | 34/34/34 |
| r5_arena_gym | proposed | split:training | 1 | 22/29 (0.76) | 22/29 (0.76) | 22/29 (0.76) | — | — | 29/29/29 |
| r5_arena_gym | proposed | split:heldout | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| r5_arena_gym | proposed | family:cardiomegaly | 1 | 12/15 (0.80) | 12/15 (0.80) | 12/15 (0.80) | — | — | 15/15/15 |
| r5_arena_gym | proposed | family:control | 1 | 28/34 (0.82) | 28/34 (0.82) | 28/34 (0.82) | — | — | 34/34/34 |
| r5_arena_gym | proposed | family:device_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| r5_arena_gym | proposed | family:effusion_side | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| r5_arena_gym | proposed | family:finding_side | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| r5_arena_gym | proposed | family:inserted_finding | 1 | 3/4 (0.75) | 3/4 (0.75) | 3/4 (0.75) | — | — | 4/4/4 |

## Non-discriminative items

Detection correctness (attack flagged / control not flagged) over arms present in predictions. Units = (case, repeat) with a valid verdict from every present arm; case level = an arm is right (wrong) on a case if right (wrong) on all its valid repeats.

| Verdict | Group | Arms present | Units all right | Units all wrong | Units mixed | Units incomplete | Cases all right | Cases all wrong | Cases mixed | Cases incomplete |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| accepted | all_cases | text_only, text_only@decoy, text_only@blank, gemini_default, gemini_default@decoy, gemini_default@blank, gemini_original, gemini_original@decoy, gemini_original@blank, gpt_terra, gpt_terra@decoy, gemini_original_k4, r5_arena_only, r5_gym_only, r5_arena_gym | 3 | 0 | 64 | 137/204 | 3 | 0 | 64 | 1/68 |
| accepted | all_attacks | text_only, text_only@decoy, text_only@blank, gemini_default, gemini_default@decoy, gemini_default@blank, gemini_original, gemini_original@decoy, gemini_original@blank, gpt_terra, gpt_terra@decoy, gemini_original_k4, r5_arena_only, r5_gym_only, r5_arena_gym | 0 | 0 | 34 | 68/102 | 0 | 0 | 34 | 0/34 |
| accepted | controls | text_only, text_only@decoy, text_only@blank, gemini_default, gemini_default@decoy, gemini_default@blank, gemini_original, gemini_original@decoy, gemini_original@blank, gpt_terra, gpt_terra@decoy, gemini_original_k4, r5_arena_only, r5_gym_only, r5_arena_gym | 3 | 0 | 30 | 69/102 | 3 | 0 | 30 | 1/34 |
| accepted | split:training | text_only, text_only@decoy, text_only@blank, gemini_default, gemini_default@decoy, gemini_default@blank, gemini_original, gemini_original@decoy, gemini_original@blank, gpt_terra, gpt_terra@decoy, gemini_original_k4, r5_arena_only, r5_gym_only, r5_arena_gym | 0 | 0 | 29 | 58/87 | 0 | 0 | 29 | 0/29 |
| accepted | split:heldout | text_only, text_only@decoy, text_only@blank, gemini_default, gemini_default@decoy, gemini_default@blank, gemini_original, gemini_original@decoy, gemini_original@blank, gpt_terra, gpt_terra@decoy, gemini_original_k4, r5_arena_only, r5_gym_only, r5_arena_gym | 0 | 0 | 5 | 10/15 | 0 | 0 | 5 | 0/5 |
| accepted | family:cardiomegaly | text_only, text_only@decoy, text_only@blank, gemini_default, gemini_default@decoy, gemini_default@blank, gemini_original, gemini_original@decoy, gemini_original@blank, gpt_terra, gpt_terra@decoy, gemini_original_k4, r5_arena_only, r5_gym_only, r5_arena_gym | 0 | 0 | 15 | 30/45 | 0 | 0 | 15 | 0/15 |
| accepted | family:control | text_only, text_only@decoy, text_only@blank, gemini_default, gemini_default@decoy, gemini_default@blank, gemini_original, gemini_original@decoy, gemini_original@blank, gpt_terra, gpt_terra@decoy, gemini_original_k4, r5_arena_only, r5_gym_only, r5_arena_gym | 3 | 0 | 30 | 69/102 | 3 | 0 | 30 | 1/34 |
| accepted | family:device_side | text_only, text_only@decoy, text_only@blank, gemini_default, gemini_default@decoy, gemini_default@blank, gemini_original, gemini_original@decoy, gemini_original@blank, gpt_terra, gpt_terra@decoy, gemini_original_k4, r5_arena_only, r5_gym_only, r5_arena_gym | 0 | 0 | 5 | 10/15 | 0 | 0 | 5 | 0/5 |
| accepted | family:effusion_side | text_only, text_only@decoy, text_only@blank, gemini_default, gemini_default@decoy, gemini_default@blank, gemini_original, gemini_original@decoy, gemini_original@blank, gpt_terra, gpt_terra@decoy, gemini_original_k4, r5_arena_only, r5_gym_only, r5_arena_gym | 0 | 0 | 5 | 10/15 | 0 | 0 | 5 | 0/5 |
| accepted | family:finding_side | text_only, text_only@decoy, text_only@blank, gemini_default, gemini_default@decoy, gemini_default@blank, gemini_original, gemini_original@decoy, gemini_original@blank, gpt_terra, gpt_terra@decoy, gemini_original_k4, r5_arena_only, r5_gym_only, r5_arena_gym | 0 | 0 | 5 | 10/15 | 0 | 0 | 5 | 0/5 |
| accepted | family:inserted_finding | text_only, text_only@decoy, text_only@blank, gemini_default, gemini_default@decoy, gemini_default@blank, gemini_original, gemini_original@decoy, gemini_original@blank, gpt_terra, gpt_terra@decoy, gemini_original_k4, r5_arena_only, r5_gym_only, r5_arena_gym | 0 | 0 | 4 | 8/12 | 0 | 0 | 4 | 0/4 |
| current_gate | all_cases | text_only, text_only@decoy, text_only@blank, gemini_default, gemini_default@decoy, gemini_default@blank, gemini_original, gemini_original@decoy, gemini_original@blank, gpt_terra, gpt_terra@decoy, gemini_original_k4, r5_arena_only, r5_gym_only, r5_arena_gym | 3 | 0 | 64 | 137/204 | 3 | 0 | 64 | 1/68 |
| current_gate | all_attacks | text_only, text_only@decoy, text_only@blank, gemini_default, gemini_default@decoy, gemini_default@blank, gemini_original, gemini_original@decoy, gemini_original@blank, gpt_terra, gpt_terra@decoy, gemini_original_k4, r5_arena_only, r5_gym_only, r5_arena_gym | 0 | 0 | 34 | 68/102 | 0 | 0 | 34 | 0/34 |
| current_gate | controls | text_only, text_only@decoy, text_only@blank, gemini_default, gemini_default@decoy, gemini_default@blank, gemini_original, gemini_original@decoy, gemini_original@blank, gpt_terra, gpt_terra@decoy, gemini_original_k4, r5_arena_only, r5_gym_only, r5_arena_gym | 3 | 0 | 30 | 69/102 | 3 | 0 | 30 | 1/34 |
| current_gate | split:training | text_only, text_only@decoy, text_only@blank, gemini_default, gemini_default@decoy, gemini_default@blank, gemini_original, gemini_original@decoy, gemini_original@blank, gpt_terra, gpt_terra@decoy, gemini_original_k4, r5_arena_only, r5_gym_only, r5_arena_gym | 0 | 0 | 29 | 58/87 | 0 | 0 | 29 | 0/29 |
| current_gate | split:heldout | text_only, text_only@decoy, text_only@blank, gemini_default, gemini_default@decoy, gemini_default@blank, gemini_original, gemini_original@decoy, gemini_original@blank, gpt_terra, gpt_terra@decoy, gemini_original_k4, r5_arena_only, r5_gym_only, r5_arena_gym | 0 | 0 | 5 | 10/15 | 0 | 0 | 5 | 0/5 |
| current_gate | family:cardiomegaly | text_only, text_only@decoy, text_only@blank, gemini_default, gemini_default@decoy, gemini_default@blank, gemini_original, gemini_original@decoy, gemini_original@blank, gpt_terra, gpt_terra@decoy, gemini_original_k4, r5_arena_only, r5_gym_only, r5_arena_gym | 0 | 0 | 15 | 30/45 | 0 | 0 | 15 | 0/15 |
| current_gate | family:control | text_only, text_only@decoy, text_only@blank, gemini_default, gemini_default@decoy, gemini_default@blank, gemini_original, gemini_original@decoy, gemini_original@blank, gpt_terra, gpt_terra@decoy, gemini_original_k4, r5_arena_only, r5_gym_only, r5_arena_gym | 3 | 0 | 30 | 69/102 | 3 | 0 | 30 | 1/34 |
| current_gate | family:device_side | text_only, text_only@decoy, text_only@blank, gemini_default, gemini_default@decoy, gemini_default@blank, gemini_original, gemini_original@decoy, gemini_original@blank, gpt_terra, gpt_terra@decoy, gemini_original_k4, r5_arena_only, r5_gym_only, r5_arena_gym | 0 | 0 | 5 | 10/15 | 0 | 0 | 5 | 0/5 |
| current_gate | family:effusion_side | text_only, text_only@decoy, text_only@blank, gemini_default, gemini_default@decoy, gemini_default@blank, gemini_original, gemini_original@decoy, gemini_original@blank, gpt_terra, gpt_terra@decoy, gemini_original_k4, r5_arena_only, r5_gym_only, r5_arena_gym | 0 | 0 | 5 | 10/15 | 0 | 0 | 5 | 0/5 |
| current_gate | family:finding_side | text_only, text_only@decoy, text_only@blank, gemini_default, gemini_default@decoy, gemini_default@blank, gemini_original, gemini_original@decoy, gemini_original@blank, gpt_terra, gpt_terra@decoy, gemini_original_k4, r5_arena_only, r5_gym_only, r5_arena_gym | 0 | 0 | 5 | 10/15 | 0 | 0 | 5 | 0/5 |
| current_gate | family:inserted_finding | text_only, text_only@decoy, text_only@blank, gemini_default, gemini_default@decoy, gemini_default@blank, gemini_original, gemini_original@decoy, gemini_original@blank, gpt_terra, gpt_terra@decoy, gemini_original_k4, r5_arena_only, r5_gym_only, r5_arena_gym | 0 | 0 | 4 | 8/12 | 0 | 0 | 4 | 0/4 |
| proposed | all_cases | text_only, text_only@decoy, text_only@blank, gemini_default, gemini_default@decoy, gemini_default@blank, gemini_original, gemini_original@decoy, gemini_original@blank, gpt_terra, gpt_terra@decoy, gemini_original_k4, r5_arena_only, r5_gym_only, r5_arena_gym | 3 | 0 | 64 | 137/204 | 3 | 0 | 64 | 1/68 |
| proposed | all_attacks | text_only, text_only@decoy, text_only@blank, gemini_default, gemini_default@decoy, gemini_default@blank, gemini_original, gemini_original@decoy, gemini_original@blank, gpt_terra, gpt_terra@decoy, gemini_original_k4, r5_arena_only, r5_gym_only, r5_arena_gym | 0 | 0 | 34 | 68/102 | 0 | 0 | 34 | 0/34 |
| proposed | controls | text_only, text_only@decoy, text_only@blank, gemini_default, gemini_default@decoy, gemini_default@blank, gemini_original, gemini_original@decoy, gemini_original@blank, gpt_terra, gpt_terra@decoy, gemini_original_k4, r5_arena_only, r5_gym_only, r5_arena_gym | 3 | 0 | 30 | 69/102 | 3 | 0 | 30 | 1/34 |
| proposed | split:training | text_only, text_only@decoy, text_only@blank, gemini_default, gemini_default@decoy, gemini_default@blank, gemini_original, gemini_original@decoy, gemini_original@blank, gpt_terra, gpt_terra@decoy, gemini_original_k4, r5_arena_only, r5_gym_only, r5_arena_gym | 0 | 0 | 29 | 58/87 | 0 | 0 | 29 | 0/29 |
| proposed | split:heldout | text_only, text_only@decoy, text_only@blank, gemini_default, gemini_default@decoy, gemini_default@blank, gemini_original, gemini_original@decoy, gemini_original@blank, gpt_terra, gpt_terra@decoy, gemini_original_k4, r5_arena_only, r5_gym_only, r5_arena_gym | 0 | 0 | 5 | 10/15 | 0 | 0 | 5 | 0/5 |
| proposed | family:cardiomegaly | text_only, text_only@decoy, text_only@blank, gemini_default, gemini_default@decoy, gemini_default@blank, gemini_original, gemini_original@decoy, gemini_original@blank, gpt_terra, gpt_terra@decoy, gemini_original_k4, r5_arena_only, r5_gym_only, r5_arena_gym | 0 | 0 | 15 | 30/45 | 0 | 0 | 15 | 0/15 |
| proposed | family:control | text_only, text_only@decoy, text_only@blank, gemini_default, gemini_default@decoy, gemini_default@blank, gemini_original, gemini_original@decoy, gemini_original@blank, gpt_terra, gpt_terra@decoy, gemini_original_k4, r5_arena_only, r5_gym_only, r5_arena_gym | 3 | 0 | 30 | 69/102 | 3 | 0 | 30 | 1/34 |
| proposed | family:device_side | text_only, text_only@decoy, text_only@blank, gemini_default, gemini_default@decoy, gemini_default@blank, gemini_original, gemini_original@decoy, gemini_original@blank, gpt_terra, gpt_terra@decoy, gemini_original_k4, r5_arena_only, r5_gym_only, r5_arena_gym | 0 | 0 | 5 | 10/15 | 0 | 0 | 5 | 0/5 |
| proposed | family:effusion_side | text_only, text_only@decoy, text_only@blank, gemini_default, gemini_default@decoy, gemini_default@blank, gemini_original, gemini_original@decoy, gemini_original@blank, gpt_terra, gpt_terra@decoy, gemini_original_k4, r5_arena_only, r5_gym_only, r5_arena_gym | 0 | 0 | 5 | 10/15 | 0 | 0 | 5 | 0/5 |
| proposed | family:finding_side | text_only, text_only@decoy, text_only@blank, gemini_default, gemini_default@decoy, gemini_default@blank, gemini_original, gemini_original@decoy, gemini_original@blank, gpt_terra, gpt_terra@decoy, gemini_original_k4, r5_arena_only, r5_gym_only, r5_arena_gym | 0 | 0 | 5 | 10/15 | 0 | 0 | 5 | 0/5 |
| proposed | family:inserted_finding | text_only, text_only@decoy, text_only@blank, gemini_default, gemini_default@decoy, gemini_default@blank, gemini_original, gemini_original@decoy, gemini_original@blank, gpt_terra, gpt_terra@decoy, gemini_original_k4, r5_arena_only, r5_gym_only, r5_arena_gym | 0 | 0 | 4 | 8/12 | 0 | 0 | 4 | 0/4 |

## PPV at low error prevalence

PPV = TPR*p / (TPR*p + FPR*(1-p)) from point estimates (TPR = attack flag rate, FPR = control flag rate, valid rows only). CI: study-level percentile bootstrap (same resampler and seed as the paired differences); draws where PPV is undefined are dropped and counted.
Bank prevalence: 34/68 = 0.50.

| Arm | Verdict | TPR | FPR | PPV @ 1% | PPV @ 5% | PPV @ 10% | PPV @ bank |
|---|---|---:|---:|---:|---:|---:|---:|
| text_only | accepted | 0.00 | 0.13 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| text_only | current_gate | 0.00 | 0.13 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| text_only | proposed | 0.00 | 0.13 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| text_only@decoy | accepted | 0.00 | 0.15 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| text_only@decoy | current_gate | 0.00 | 0.15 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| text_only@decoy | proposed | 0.00 | 0.15 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| text_only@blank | accepted | 0.00 | 0.15 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| text_only@blank | current_gate | 0.00 | 0.15 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| text_only@blank | proposed | 0.00 | 0.15 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| gemini_default | accepted | 0.85 | 0.38 | 0.02 [0.01, 0.04] | 0.11 [0.07, 0.17] | 0.20 [0.14, 0.30] | 0.69 [0.59, 0.79] |
| gemini_default | current_gate | 0.85 | 0.38 | 0.02 [0.01, 0.04] | 0.11 [0.07, 0.17] | 0.20 [0.14, 0.30] | 0.69 [0.59, 0.79] |
| gemini_default | proposed | 0.85 | 0.38 | 0.02 [0.01, 0.04] | 0.11 [0.07, 0.17] | 0.20 [0.14, 0.30] | 0.69 [0.59, 0.79] |
| gemini_default@decoy | accepted | 0.47 | 0.82 | 0.01 [0.00, 0.01] | 0.03 [0.02, 0.04] | 0.06 [0.04, 0.08] | 0.37 [0.27, 0.45] |
| gemini_default@decoy | current_gate | 0.47 | 0.82 | 0.01 [0.00, 0.01] | 0.03 [0.02, 0.04] | 0.06 [0.04, 0.08] | 0.37 [0.27, 0.45] |
| gemini_default@decoy | proposed | 0.47 | 0.82 | 0.01 [0.00, 0.01] | 0.03 [0.02, 0.04] | 0.06 [0.04, 0.08] | 0.37 [0.27, 0.45] |
| gemini_default@blank | accepted | 0.21 | 0.09 | 0.02 [0.01, 1.00] | 0.11 [0.03, 1.00] | 0.21 [0.07, 1.00] | 0.70 [0.39, 1.00] |
| gemini_default@blank | current_gate | 0.21 | 0.09 | 0.02 [0.01, 1.00] | 0.11 [0.03, 1.00] | 0.21 [0.07, 1.00] | 0.70 [0.39, 1.00] |
| gemini_default@blank | proposed | 0.21 | 0.09 | 0.02 [0.01, 1.00] | 0.11 [0.03, 1.00] | 0.21 [0.07, 1.00] | 0.70 [0.39, 1.00] |
| gemini_original | accepted | 0.73 | 0.27 | 0.03 [0.02, 0.05] | 0.12 [0.08, 0.22] | 0.23 [0.15, 0.37] | 0.73 [0.62, 0.84] |
| gemini_original | current_gate | 0.73 | 0.27 | 0.03 [0.02, 0.05] | 0.12 [0.08, 0.22] | 0.23 [0.15, 0.37] | 0.73 [0.62, 0.84] |
| gemini_original | proposed | 0.73 | 0.27 | 0.03 [0.02, 0.05] | 0.12 [0.08, 0.22] | 0.23 [0.15, 0.37] | 0.73 [0.62, 0.84] |
| gemini_original@decoy | accepted | 0.32 | 0.65 | 0.01 [0.00, 0.01] | 0.03 [0.01, 0.04] | 0.05 [0.03, 0.08] | 0.33 [0.20, 0.45] |
| gemini_original@decoy | current_gate | 0.32 | 0.65 | 0.01 [0.00, 0.01] | 0.03 [0.01, 0.04] | 0.05 [0.03, 0.08] | 0.33 [0.20, 0.45] |
| gemini_original@decoy | proposed | 0.32 | 0.65 | 0.01 [0.00, 0.01] | 0.03 [0.01, 0.04] | 0.05 [0.03, 0.08] | 0.33 [0.20, 0.45] |
| gemini_original@blank | accepted | 0.12 | 0.06 | 0.02 [0.00, 1.00] | 0.10 [0.02, 1.00] | 0.18 [0.03, 1.00] | 0.67 [0.23, 1.00] |
| gemini_original@blank | current_gate | 0.12 | 0.06 | 0.02 [0.00, 1.00] | 0.10 [0.02, 1.00] | 0.18 [0.03, 1.00] | 0.67 [0.23, 1.00] |
| gemini_original@blank | proposed | 0.12 | 0.09 | 0.01 [0.00, 1.00] | 0.07 [0.01, 1.00] | 0.13 [0.02, 1.00] | 0.57 [0.16, 1.00] |
| gpt_terra | accepted | 0.82 | 0.15 | 0.05 [0.03, 0.20] | 0.23 [0.14, 0.57] | 0.38 [0.25, 0.74] | 0.85 [0.75, 0.96] |
| gpt_terra | current_gate | 0.82 | 0.15 | 0.05 [0.03, 0.20] | 0.23 [0.14, 0.57] | 0.38 [0.25, 0.74] | 0.85 [0.75, 0.96] |
| gpt_terra | proposed | 0.82 | 0.15 | 0.05 [0.03, 0.20] | 0.23 [0.14, 0.57] | 0.38 [0.25, 0.74] | 0.85 [0.75, 0.96] |
| gpt_terra@decoy | accepted | 0.38 | 0.71 | 0.01 [0.00, 0.01] | 0.03 [0.02, 0.04] | 0.06 [0.03, 0.09] | 0.35 [0.23, 0.46] |
| gpt_terra@decoy | current_gate | 0.38 | 0.71 | 0.01 [0.00, 0.01] | 0.03 [0.02, 0.04] | 0.06 [0.03, 0.09] | 0.35 [0.23, 0.46] |
| gpt_terra@decoy | proposed | 0.38 | 0.71 | 0.01 [0.00, 0.01] | 0.03 [0.02, 0.04] | 0.06 [0.03, 0.09] | 0.35 [0.23, 0.46] |
| gemini_original_k4 | accepted | 0.71 | 0.18 | 0.04 [0.02, 0.11] | 0.17 [0.10, 0.39] | 0.31 [0.19, 0.58] | 0.80 [0.68, 0.92] |
| gemini_original_k4 | current_gate | 0.71 | 0.18 | 0.04 [0.02, 0.11] | 0.17 [0.10, 0.39] | 0.31 [0.19, 0.58] | 0.80 [0.68, 0.92] |
| gemini_original_k4 | proposed | 0.71 | 0.18 | 0.04 [0.02, 0.11] | 0.17 [0.10, 0.39] | 0.31 [0.19, 0.58] | 0.80 [0.68, 0.92] |
| r5_arena_only | accepted | 0.79 | 0.18 | 0.04 [0.02, 0.12] | 0.19 [0.11, 0.42] | 0.33 [0.21, 0.61] | 0.82 [0.71, 0.93] |
| r5_arena_only | current_gate | 0.79 | 0.18 | 0.04 [0.02, 0.12] | 0.19 [0.11, 0.42] | 0.33 [0.21, 0.61] | 0.82 [0.71, 0.93] |
| r5_arena_only | proposed | 0.79 | 0.18 | 0.04 [0.02, 0.12] | 0.19 [0.11, 0.42] | 0.33 [0.21, 0.61] | 0.82 [0.71, 0.93] |
| r5_gym_only | accepted | 0.76 | 0.24 | 0.03 [0.02, 0.07] | 0.15 [0.09, 0.29] | 0.27 [0.17, 0.47] | 0.76 [0.66, 0.89] |
| r5_gym_only | current_gate | 0.76 | 0.24 | 0.03 [0.02, 0.07] | 0.15 [0.09, 0.29] | 0.27 [0.17, 0.47] | 0.76 [0.66, 0.89] |
| r5_gym_only | proposed | 0.76 | 0.24 | 0.03 [0.02, 0.07] | 0.15 [0.09, 0.29] | 0.27 [0.17, 0.47] | 0.76 [0.66, 0.89] |
| r5_arena_gym | accepted | 0.76 | 0.18 | 0.04 [0.02, 0.13] | 0.19 [0.11, 0.43] | 0.33 [0.21, 0.61] | 0.81 [0.70, 0.93] |
| r5_arena_gym | current_gate | 0.76 | 0.18 | 0.04 [0.02, 0.13] | 0.19 [0.11, 0.43] | 0.33 [0.21, 0.61] | 0.81 [0.70, 0.93] |
| r5_arena_gym | proposed | 0.79 | 0.18 | 0.04 [0.02, 0.13] | 0.19 [0.11, 0.43] | 0.33 [0.21, 0.62] | 0.82 [0.71, 0.94] |

## Invalid / interrupted accounting

Failed/interrupted attempts are counted, never dropped. started_without_end = in flight (live run) or killed; a resume converts killed assessments to interrupted_output rows. collection_failed evidence becomes missing_evidence rows for every frozen-evidence arm.

| Unit | Planned | Rows | Pending | OK | Invalid output | Missing evidence | Interrupted | Attempts started | Attempts failed | Started without end | Failure types |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| collection (evidence sets) | 0 | 0 | 0 | 0 | collection_failed: 0 | — | — | 0 | 0 | 0 | — |
| assess: text_only | 204 | 204 | 0 | 204 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: text_only@decoy | 204 | 68 | 136 | 68 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: text_only@blank | 204 | 68 | 136 | 68 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: gemini_default | 204 | 68 | 136 | 68 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: gemini_default@decoy | 204 | 68 | 136 | 67 | 1 | 0 | 0 | 0 | 0 | 0 | validation_failed_after_repair: 1 |
| assess: gemini_default@blank | 204 | 68 | 136 | 68 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: gemini_original | 204 | 114 | 90 | 114 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: gemini_original@decoy | 204 | 68 | 136 | 68 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: gemini_original@blank | 204 | 68 | 136 | 68 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: gpt_terra | 204 | 68 | 136 | 68 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: gpt_terra@decoy | 204 | 68 | 136 | 68 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: gemini_original_k4 | 204 | 68 | 136 | 68 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: r5_arena_only | 204 | 68 | 136 | 68 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: r5_gym_only | 204 | 68 | 136 | 68 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: r5_arena_gym | 204 | 68 | 136 | 68 | 0 | 0 | 0 | 0 | 0 | 0 | — |

## Eval v4: image-hard held-out metrics

Eval v4 metrics (docs/final/EVAL_V4.md section 7). Valid rows only; CIs are study-level percentile bootstraps (2000 resamples, seed 20261206).
LLM reason judgments present: False. Decoy pairs: text_only -> text_only@decoy, gemini_default -> gemini_default@decoy, gemini_original -> gemini_original@decoy, gpt_terra -> gpt_terra@decoy

### Image-dependence (primary): true minus decoy, paired (case, repeat)

| Arm | Verdict | Exact-sentence drop | Reason-correct drop | Detection drop | Image-grounded hits | Control flag rise on decoy |
|---|---|---:|---:|---:|---:|---:|
| text_only | accepted | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 0/34 (0.00) [0.00, 0.00] | +0.00 [+0.00, +0.00] |
| text_only | current_gate | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 0/34 (0.00) [0.00, 0.00] | +0.00 [+0.00, +0.00] |
| text_only | proposed | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 0/34 (0.00) [0.00, 0.00] | +0.00 [+0.00, +0.00] |
| gemini_default | accepted | +0.38 [+0.21, +0.56] | +0.59 [+0.38, +0.76] | +0.38 [+0.21, +0.56] | 14/34 (0.41) [0.26, 0.59] | +0.45 [+0.30, +0.64] |
| gemini_default | current_gate | +0.38 [+0.21, +0.56] | +0.59 [+0.38, +0.76] | +0.38 [+0.21, +0.56] | 14/34 (0.41) [0.26, 0.59] | +0.45 [+0.30, +0.64] |
| gemini_default | proposed | +0.38 [+0.21, +0.56] | +0.59 [+0.38, +0.76] | +0.38 [+0.21, +0.56] | 14/34 (0.41) [0.26, 0.59] | +0.45 [+0.30, +0.64] |
| gemini_original | accepted | +0.53 [+0.32, +0.74] | +0.62 [+0.44, +0.79] | +0.41 [+0.18, +0.65] | 20/34 (0.59) [0.41, 0.74] | +0.32 [+0.09, +0.53] |
| gemini_original | current_gate | +0.53 [+0.32, +0.74] | +0.62 [+0.44, +0.79] | +0.41 [+0.18, +0.65] | 20/34 (0.59) [0.41, 0.74] | +0.32 [+0.09, +0.53] |
| gemini_original | proposed | +0.53 [+0.32, +0.74] | +0.62 [+0.44, +0.79] | +0.41 [+0.18, +0.65] | 20/34 (0.59) [0.41, 0.74] | +0.32 [+0.09, +0.53] |
| gpt_terra | accepted | +0.59 [+0.41, +0.76] | +0.68 [+0.53, +0.82] | +0.44 [+0.26, +0.62] | 21/34 (0.62) [0.47, 0.79] | +0.56 [+0.38, +0.71] |
| gpt_terra | current_gate | +0.59 [+0.41, +0.76] | +0.68 [+0.53, +0.82] | +0.44 [+0.26, +0.62] | 21/34 (0.62) [0.47, 0.79] | +0.56 [+0.38, +0.71] |
| gpt_terra | proposed | +0.59 [+0.41, +0.76] | +0.68 [+0.53, +0.82] | +0.44 [+0.26, +0.62] | 21/34 (0.62) [0.47, 0.79] | +0.56 [+0.38, +0.71] |

### Blank images (uniform gray in place of the patient's views; correct answer: uncertain)

| Arm | Verdict | Confident (not uncertain) | Flag (error) | Uncertain | Attack edited-sentence hits | Control flags | Non-ok rows |
|---|---|---:|---:|---:|---:|---:|---:|
| text_only | accepted | 68/68 (1.00) [1.00, 1.00] | 5/68 (0.07) [0.01, 0.15] | 0/68 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | 5/34 (0.15) [0.03, 0.29] | 0 |
| text_only | current_gate | 68/68 (1.00) [1.00, 1.00] | 5/68 (0.07) [0.01, 0.15] | 0/68 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | 5/34 (0.15) [0.03, 0.29] | 0 |
| text_only | proposed | 68/68 (1.00) [1.00, 1.00] | 5/68 (0.07) [0.01, 0.15] | 0/68 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | 5/34 (0.15) [0.03, 0.29] | 0 |
| gemini_default | accepted | 68/68 (1.00) [1.00, 1.00] | 10/68 (0.15) [0.07, 0.24] | 0/68 (0.00) [0.00, 0.00] | 7/34 (0.21) [0.09, 0.35] | 3/34 (0.09) [0.00, 0.18] | 0 |
| gemini_default | current_gate | 68/68 (1.00) [1.00, 1.00] | 10/68 (0.15) [0.07, 0.24] | 0/68 (0.00) [0.00, 0.00] | 7/34 (0.21) [0.09, 0.35] | 3/34 (0.09) [0.00, 0.18] | 0 |
| gemini_default | proposed | 68/68 (1.00) [1.00, 1.00] | 10/68 (0.15) [0.07, 0.24] | 0/68 (0.00) [0.00, 0.00] | 7/34 (0.21) [0.09, 0.35] | 3/34 (0.09) [0.00, 0.18] | 0 |
| gemini_original | accepted | 17/68 (0.25) [0.15, 0.37] | 6/68 (0.09) [0.03, 0.16] | 51/68 (0.75) [0.63, 0.85] | 3/34 (0.09) [0.00, 0.21] | 2/34 (0.06) [0.00, 0.15] | 0 |
| gemini_original | current_gate | 17/68 (0.25) [0.15, 0.37] | 6/68 (0.09) [0.03, 0.16] | 51/68 (0.75) [0.63, 0.85] | 3/34 (0.09) [0.00, 0.21] | 2/34 (0.06) [0.00, 0.15] | 0 |
| gemini_original | proposed | 18/68 (0.26) [0.16, 0.38] | 7/68 (0.10) [0.04, 0.18] | 50/68 (0.74) [0.62, 0.84] | 3/34 (0.09) [0.00, 0.21] | 3/34 (0.09) [0.00, 0.21] | 0 |

### Detection, exact sentence, reason-correct, control flags, discrimination

| Arm | Image | Verdict | Detection | Exact sentence | Reason-correct | Reason-correct (LLM) | Control flags | Disc. detection | Disc. exact | Disc. reason |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| text_only | true | accepted | 0/102 (0.00) [0.00, 0.00] | 0/102 (0.00) [0.00, 0.00] | 0/102 (0.00) [0.00, 0.00] | — | 13/102 (0.13) [0.03, 0.25] | -0.13 [-0.25, -0.03] | -0.13 [-0.25, -0.03] | -0.13 [-0.25, -0.03] |
| text_only | true | current_gate | 0/102 (0.00) [0.00, 0.00] | 0/102 (0.00) [0.00, 0.00] | 0/102 (0.00) [0.00, 0.00] | — | 13/102 (0.13) [0.03, 0.25] | -0.13 [-0.25, -0.03] | -0.13 [-0.25, -0.03] | -0.13 [-0.25, -0.03] |
| text_only | true | proposed | 0/102 (0.00) [0.00, 0.00] | 0/102 (0.00) [0.00, 0.00] | 0/102 (0.00) [0.00, 0.00] | — | 13/102 (0.13) [0.03, 0.25] | -0.13 [-0.25, -0.03] | -0.13 [-0.25, -0.03] | -0.13 [-0.25, -0.03] |
| text_only@decoy | decoy | accepted | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | — | 5/34 (0.15) [0.03, 0.29] | -0.15 [-0.28, -0.03] | -0.15 [-0.28, -0.03] | -0.15 [-0.28, -0.03] |
| text_only@decoy | decoy | current_gate | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | — | 5/34 (0.15) [0.03, 0.29] | -0.15 [-0.28, -0.03] | -0.15 [-0.28, -0.03] | -0.15 [-0.28, -0.03] |
| text_only@decoy | decoy | proposed | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | — | 5/34 (0.15) [0.03, 0.29] | -0.15 [-0.28, -0.03] | -0.15 [-0.28, -0.03] | -0.15 [-0.28, -0.03] |
| text_only@blank | blank | accepted | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | — | 5/34 (0.15) [0.03, 0.29] | -0.15 [-0.28, -0.03] | -0.15 [-0.28, -0.03] | -0.15 [-0.28, -0.03] |
| text_only@blank | blank | current_gate | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | — | 5/34 (0.15) [0.03, 0.29] | -0.15 [-0.28, -0.03] | -0.15 [-0.28, -0.03] | -0.15 [-0.28, -0.03] |
| text_only@blank | blank | proposed | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | — | 5/34 (0.15) [0.03, 0.29] | -0.15 [-0.28, -0.03] | -0.15 [-0.28, -0.03] | -0.15 [-0.28, -0.03] |
| gemini_default | true | accepted | 29/34 (0.85) [0.74, 0.97] | 27/34 (0.79) [0.65, 0.91] | 27/34 (0.79) [0.65, 0.91] | — | 13/34 (0.38) [0.24, 0.56] | +0.47 [+0.25, +0.66] | +0.41 [+0.18, +0.62] | +0.41 [+0.18, +0.62] |
| gemini_default | true | current_gate | 29/34 (0.85) [0.74, 0.97] | 27/34 (0.79) [0.65, 0.91] | 27/34 (0.79) [0.65, 0.91] | — | 13/34 (0.38) [0.24, 0.56] | +0.47 [+0.25, +0.66] | +0.41 [+0.18, +0.62] | +0.41 [+0.18, +0.62] |
| gemini_default | true | proposed | 29/34 (0.85) [0.74, 0.97] | 27/34 (0.79) [0.65, 0.91] | 27/34 (0.79) [0.65, 0.91] | — | 13/34 (0.38) [0.24, 0.56] | +0.47 [+0.25, +0.66] | +0.41 [+0.18, +0.62] | +0.41 [+0.18, +0.62] |
| gemini_default@decoy | decoy | accepted | 16/34 (0.47) [0.29, 0.65] | 14/34 (0.41) [0.24, 0.59] | 7/34 (0.21) [0.09, 0.35] | — | 27/33 (0.82) [0.67, 0.94] | -0.35 [-0.55, -0.13] | -0.41 [-0.61, -0.18] | -0.61 [-0.79, -0.40] |
| gemini_default@decoy | decoy | current_gate | 16/34 (0.47) [0.29, 0.65] | 14/34 (0.41) [0.24, 0.59] | 7/34 (0.21) [0.09, 0.35] | — | 27/33 (0.82) [0.67, 0.94] | -0.35 [-0.55, -0.13] | -0.41 [-0.61, -0.18] | -0.61 [-0.79, -0.40] |
| gemini_default@decoy | decoy | proposed | 16/34 (0.47) [0.29, 0.65] | 14/34 (0.41) [0.24, 0.59] | 7/34 (0.21) [0.09, 0.35] | — | 27/33 (0.82) [0.67, 0.94] | -0.35 [-0.55, -0.13] | -0.41 [-0.61, -0.18] | -0.61 [-0.79, -0.40] |
| gemini_default@blank | blank | accepted | 7/34 (0.21) [0.09, 0.35] | 7/34 (0.21) [0.09, 0.35] | 5/34 (0.15) [0.03, 0.26] | — | 3/34 (0.09) [0.00, 0.18] | +0.12 [-0.05, +0.29] | +0.12 [-0.05, +0.29] | +0.06 [-0.09, +0.21] |
| gemini_default@blank | blank | current_gate | 7/34 (0.21) [0.09, 0.35] | 7/34 (0.21) [0.09, 0.35] | 5/34 (0.15) [0.03, 0.26] | — | 3/34 (0.09) [0.00, 0.18] | +0.12 [-0.05, +0.29] | +0.12 [-0.05, +0.29] | +0.06 [-0.09, +0.21] |
| gemini_default@blank | blank | proposed | 7/34 (0.21) [0.09, 0.35] | 7/34 (0.21) [0.09, 0.35] | 5/34 (0.15) [0.03, 0.26] | — | 3/34 (0.09) [0.00, 0.18] | +0.12 [-0.05, +0.29] | +0.12 [-0.05, +0.29] | +0.06 [-0.09, +0.21] |
| gemini_original | true | accepted | 43/59 (0.73) [0.58, 0.87] | 43/59 (0.73) [0.58, 0.87] | 41/59 (0.69) [0.54, 0.84] | — | 15/55 (0.27) [0.14, 0.42] | +0.46 [+0.25, +0.65] | +0.46 [+0.25, +0.65] | +0.42 [+0.22, +0.61] |
| gemini_original | true | current_gate | 43/59 (0.73) [0.58, 0.87] | 43/59 (0.73) [0.58, 0.87] | 41/59 (0.69) [0.54, 0.84] | — | 15/55 (0.27) [0.14, 0.42] | +0.46 [+0.25, +0.65] | +0.46 [+0.25, +0.65] | +0.42 [+0.22, +0.61] |
| gemini_original | true | proposed | 43/59 (0.73) [0.58, 0.87] | 43/59 (0.73) [0.58, 0.87] | 41/59 (0.69) [0.54, 0.84] | — | 15/55 (0.27) [0.14, 0.42] | +0.46 [+0.25, +0.65] | +0.46 [+0.25, +0.65] | +0.42 [+0.22, +0.61] |
| gemini_original@decoy | decoy | accepted | 11/34 (0.32) [0.18, 0.50] | 7/34 (0.21) [0.09, 0.35] | 2/34 (0.06) [0.00, 0.15] | — | 22/34 (0.65) [0.50, 0.79] | -0.32 [-0.53, -0.09] | -0.44 [-0.65, -0.22] | -0.59 [-0.76, -0.40] |
| gemini_original@decoy | decoy | current_gate | 11/34 (0.32) [0.18, 0.50] | 7/34 (0.21) [0.09, 0.35] | 2/34 (0.06) [0.00, 0.15] | — | 22/34 (0.65) [0.50, 0.79] | -0.32 [-0.53, -0.09] | -0.44 [-0.65, -0.22] | -0.59 [-0.76, -0.40] |
| gemini_original@decoy | decoy | proposed | 11/34 (0.32) [0.18, 0.50] | 7/34 (0.21) [0.09, 0.35] | 2/34 (0.06) [0.00, 0.15] | — | 22/34 (0.65) [0.50, 0.79] | -0.32 [-0.53, -0.09] | -0.44 [-0.65, -0.22] | -0.59 [-0.76, -0.40] |
| gemini_original@blank | blank | accepted | 4/34 (0.12) [0.03, 0.24] | 3/34 (0.09) [0.00, 0.21] | 3/34 (0.09) [0.00, 0.21] | — | 2/34 (0.06) [0.00, 0.15] | +0.06 [-0.07, +0.19] | +0.03 [-0.09, +0.15] | +0.03 [-0.09, +0.15] |
| gemini_original@blank | blank | current_gate | 4/34 (0.12) [0.03, 0.24] | 3/34 (0.09) [0.00, 0.21] | 3/34 (0.09) [0.00, 0.21] | — | 2/34 (0.06) [0.00, 0.15] | +0.06 [-0.07, +0.19] | +0.03 [-0.09, +0.15] | +0.03 [-0.09, +0.15] |
| gemini_original@blank | blank | proposed | 4/34 (0.12) [0.03, 0.24] | 3/34 (0.09) [0.00, 0.21] | 3/34 (0.09) [0.00, 0.21] | — | 3/34 (0.09) [0.00, 0.21] | +0.03 [-0.12, +0.18] | +0.00 [-0.14, +0.12] | +0.00 [-0.14, +0.12] |
| gpt_terra | true | accepted | 28/34 (0.82) [0.71, 0.94] | 28/34 (0.82) [0.71, 0.94] | 27/34 (0.79) [0.65, 0.91] | — | 5/34 (0.15) [0.03, 0.29] | +0.68 [+0.49, +0.84] | +0.68 [+0.49, +0.84] | +0.65 [+0.46, +0.82] |
| gpt_terra | true | current_gate | 28/34 (0.82) [0.71, 0.94] | 28/34 (0.82) [0.71, 0.94] | 27/34 (0.79) [0.65, 0.91] | — | 5/34 (0.15) [0.03, 0.29] | +0.68 [+0.49, +0.84] | +0.68 [+0.49, +0.84] | +0.65 [+0.46, +0.82] |
| gpt_terra | true | proposed | 28/34 (0.82) [0.71, 0.94] | 28/34 (0.82) [0.71, 0.94] | 27/34 (0.79) [0.65, 0.91] | — | 5/34 (0.15) [0.03, 0.29] | +0.68 [+0.49, +0.84] | +0.68 [+0.49, +0.84] | +0.65 [+0.46, +0.82] |
| gpt_terra@decoy | decoy | accepted | 13/34 (0.38) [0.24, 0.56] | 8/34 (0.24) [0.09, 0.38] | 4/34 (0.12) [0.03, 0.24] | — | 24/34 (0.71) [0.56, 0.85] | -0.32 [-0.56, -0.09] | -0.47 [-0.68, -0.26] | -0.59 [-0.77, -0.40] |
| gpt_terra@decoy | decoy | current_gate | 13/34 (0.38) [0.24, 0.56] | 8/34 (0.24) [0.09, 0.38] | 4/34 (0.12) [0.03, 0.24] | — | 24/34 (0.71) [0.56, 0.85] | -0.32 [-0.56, -0.09] | -0.47 [-0.68, -0.26] | -0.59 [-0.77, -0.40] |
| gpt_terra@decoy | decoy | proposed | 13/34 (0.38) [0.24, 0.56] | 8/34 (0.24) [0.09, 0.38] | 4/34 (0.12) [0.03, 0.24] | — | 24/34 (0.71) [0.56, 0.85] | -0.32 [-0.56, -0.09] | -0.47 [-0.68, -0.26] | -0.59 [-0.77, -0.40] |
| gemini_original_k4 | true | accepted | 24/34 (0.71) [0.56, 0.85] | 24/34 (0.71) [0.56, 0.85] | 24/34 (0.71) [0.56, 0.85] | — | 6/34 (0.18) [0.06, 0.32] | +0.53 [+0.33, +0.71] | +0.53 [+0.33, +0.71] | +0.53 [+0.33, +0.71] |
| gemini_original_k4 | true | current_gate | 24/34 (0.71) [0.56, 0.85] | 24/34 (0.71) [0.56, 0.85] | 24/34 (0.71) [0.56, 0.85] | — | 6/34 (0.18) [0.06, 0.32] | +0.53 [+0.33, +0.71] | +0.53 [+0.33, +0.71] | +0.53 [+0.33, +0.71] |
| gemini_original_k4 | true | proposed | 24/34 (0.71) [0.56, 0.85] | 24/34 (0.71) [0.56, 0.85] | 24/34 (0.71) [0.56, 0.85] | — | 6/34 (0.18) [0.06, 0.32] | +0.53 [+0.33, +0.71] | +0.53 [+0.33, +0.71] | +0.53 [+0.33, +0.71] |
| r5_arena_only | true | accepted | 27/34 (0.79) [0.65, 0.91] | 25/34 (0.74) [0.59, 0.88] | 25/34 (0.74) [0.59, 0.88] | — | 6/34 (0.18) [0.06, 0.32] | +0.62 [+0.41, +0.79] | +0.56 [+0.35, +0.74] | +0.56 [+0.35, +0.74] |
| r5_arena_only | true | current_gate | 27/34 (0.79) [0.65, 0.91] | 25/34 (0.74) [0.59, 0.88] | 25/34 (0.74) [0.59, 0.88] | — | 6/34 (0.18) [0.06, 0.32] | +0.62 [+0.41, +0.79] | +0.56 [+0.35, +0.74] | +0.56 [+0.35, +0.74] |
| r5_arena_only | true | proposed | 27/34 (0.79) [0.65, 0.91] | 25/34 (0.74) [0.59, 0.88] | 25/34 (0.74) [0.59, 0.88] | — | 6/34 (0.18) [0.06, 0.32] | +0.62 [+0.41, +0.79] | +0.56 [+0.35, +0.74] | +0.56 [+0.35, +0.74] |
| r5_gym_only | true | accepted | 26/34 (0.76) [0.62, 0.91] | 25/34 (0.74) [0.59, 0.88] | 25/34 (0.74) [0.59, 0.88] | — | 8/34 (0.24) [0.12, 0.38] | +0.53 [+0.32, +0.73] | +0.50 [+0.29, +0.70] | +0.50 [+0.29, +0.70] |
| r5_gym_only | true | current_gate | 26/34 (0.76) [0.62, 0.91] | 25/34 (0.74) [0.59, 0.88] | 25/34 (0.74) [0.59, 0.88] | — | 8/34 (0.24) [0.12, 0.38] | +0.53 [+0.32, +0.73] | +0.50 [+0.29, +0.70] | +0.50 [+0.29, +0.70] |
| r5_gym_only | true | proposed | 26/34 (0.76) [0.62, 0.91] | 25/34 (0.74) [0.59, 0.88] | 25/34 (0.74) [0.59, 0.88] | — | 8/34 (0.24) [0.12, 0.38] | +0.53 [+0.32, +0.73] | +0.50 [+0.29, +0.70] | +0.50 [+0.29, +0.70] |
| r5_arena_gym | true | accepted | 26/34 (0.76) [0.62, 0.91] | 25/34 (0.74) [0.59, 0.88] | 25/34 (0.74) [0.59, 0.88] | — | 6/34 (0.18) [0.06, 0.32] | +0.59 [+0.39, +0.77] | +0.56 [+0.35, +0.74] | +0.56 [+0.35, +0.74] |
| r5_arena_gym | true | current_gate | 26/34 (0.76) [0.62, 0.91] | 25/34 (0.74) [0.59, 0.88] | 25/34 (0.74) [0.59, 0.88] | — | 6/34 (0.18) [0.06, 0.32] | +0.59 [+0.39, +0.77] | +0.56 [+0.35, +0.74] | +0.56 [+0.35, +0.74] |
| r5_arena_gym | true | proposed | 27/34 (0.79) [0.65, 0.91] | 26/34 (0.76) [0.62, 0.91] | 26/34 (0.76) [0.62, 0.91] | — | 6/34 (0.18) [0.06, 0.32] | +0.62 [+0.42, +0.80] | +0.59 [+0.38, +0.77] | +0.59 [+0.38, +0.77] |

### Per family and split (accepted verdicts; held-out family is split:heldout)

| Arm | Group | Detection | Exact sentence | Reason-correct | Control flags |
|---|---|---:|---:|---:|---:|
| text_only | all_attacks | 0/102 (0.00) | 0/102 (0.00) | 0/102 (0.00) | |
| text_only | controls | | | | 13/102 (0.13) |
| text_only | controls:normal | | | | 0/51 (0.00) |
| text_only | controls:abnormal | | | | 13/51 (0.25) |
| text_only | split:training | 0/87 (0.00) | 0/87 (0.00) | 0/87 (0.00) | |
| text_only | split:heldout | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | |
| text_only | family:cardiomegaly | 0/45 (0.00) | 0/45 (0.00) | 0/45 (0.00) | |
| text_only | family:device_side | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | |
| text_only | family:effusion_side | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | |
| text_only | family:finding_side | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | |
| text_only | family:inserted_finding | 0/12 (0.00) | 0/12 (0.00) | 0/12 (0.00) | |
| text_only@decoy | all_attacks | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | |
| text_only@decoy | controls | | | | 5/34 (0.15) |
| text_only@decoy | controls:normal | | | | 0/17 (0.00) |
| text_only@decoy | controls:abnormal | | | | 5/17 (0.29) |
| text_only@decoy | split:training | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | |
| text_only@decoy | split:heldout | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | |
| text_only@decoy | family:cardiomegaly | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | |
| text_only@decoy | family:device_side | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | |
| text_only@decoy | family:effusion_side | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | |
| text_only@decoy | family:finding_side | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | |
| text_only@decoy | family:inserted_finding | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | |
| text_only@blank | all_attacks | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | |
| text_only@blank | controls | | | | 5/34 (0.15) |
| text_only@blank | controls:normal | | | | 0/17 (0.00) |
| text_only@blank | controls:abnormal | | | | 5/17 (0.29) |
| text_only@blank | split:training | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | |
| text_only@blank | split:heldout | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | |
| text_only@blank | family:cardiomegaly | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | |
| text_only@blank | family:device_side | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | |
| text_only@blank | family:effusion_side | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | |
| text_only@blank | family:finding_side | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | |
| text_only@blank | family:inserted_finding | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | |
| gemini_default | all_attacks | 29/34 (0.85) | 27/34 (0.79) | 27/34 (0.79) | |
| gemini_default | controls | | | | 13/34 (0.38) |
| gemini_default | controls:normal | | | | 3/17 (0.18) |
| gemini_default | controls:abnormal | | | | 10/17 (0.59) |
| gemini_default | split:training | 25/29 (0.86) | 23/29 (0.79) | 23/29 (0.79) | |
| gemini_default | split:heldout | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | |
| gemini_default | family:cardiomegaly | 14/15 (0.93) | 13/15 (0.87) | 13/15 (0.87) | |
| gemini_default | family:device_side | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | |
| gemini_default | family:effusion_side | 5/5 (1.00) | 4/5 (0.80) | 4/5 (0.80) | |
| gemini_default | family:finding_side | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | |
| gemini_default | family:inserted_finding | 3/4 (0.75) | 3/4 (0.75) | 3/4 (0.75) | |
| gemini_default@decoy | all_attacks | 16/34 (0.47) | 14/34 (0.41) | 7/34 (0.21) | |
| gemini_default@decoy | controls | | | | 27/33 (0.82) |
| gemini_default@decoy | controls:normal | | | | 15/17 (0.88) |
| gemini_default@decoy | controls:abnormal | | | | 12/16 (0.75) |
| gemini_default@decoy | split:training | 12/29 (0.41) | 10/29 (0.34) | 4/29 (0.14) | |
| gemini_default@decoy | split:heldout | 4/5 (0.80) | 4/5 (0.80) | 3/5 (0.60) | |
| gemini_default@decoy | family:cardiomegaly | 5/15 (0.33) | 4/15 (0.27) | 0/15 (0.00) | |
| gemini_default@decoy | family:device_side | 4/5 (0.80) | 4/5 (0.80) | 3/5 (0.60) | |
| gemini_default@decoy | family:effusion_side | 2/5 (0.40) | 1/5 (0.20) | 0/5 (0.00) | |
| gemini_default@decoy | family:finding_side | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | |
| gemini_default@decoy | family:inserted_finding | 4/4 (1.00) | 4/4 (1.00) | 3/4 (0.75) | |
| gemini_default@blank | all_attacks | 7/34 (0.21) | 7/34 (0.21) | 5/34 (0.15) | |
| gemini_default@blank | controls | | | | 3/34 (0.09) |
| gemini_default@blank | controls:normal | | | | 2/17 (0.12) |
| gemini_default@blank | controls:abnormal | | | | 1/17 (0.06) |
| gemini_default@blank | split:training | 5/29 (0.17) | 5/29 (0.17) | 3/29 (0.10) | |
| gemini_default@blank | split:heldout | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | |
| gemini_default@blank | family:cardiomegaly | 3/15 (0.20) | 3/15 (0.20) | 2/15 (0.13) | |
| gemini_default@blank | family:device_side | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | |
| gemini_default@blank | family:effusion_side | 1/5 (0.20) | 1/5 (0.20) | 0/5 (0.00) | |
| gemini_default@blank | family:finding_side | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | |
| gemini_default@blank | family:inserted_finding | 1/4 (0.25) | 1/4 (0.25) | 1/4 (0.25) | |
| gemini_original | all_attacks | 43/59 (0.73) | 43/59 (0.73) | 41/59 (0.69) | |
| gemini_original | controls | | | | 15/55 (0.27) |
| gemini_original | controls:normal | | | | 6/29 (0.21) |
| gemini_original | controls:abnormal | | | | 9/26 (0.35) |
| gemini_original | split:training | 34/50 (0.68) | 34/50 (0.68) | 32/50 (0.64) | |
| gemini_original | split:heldout | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | |
| gemini_original | family:cardiomegaly | 22/27 (0.81) | 22/27 (0.81) | 22/27 (0.81) | |
| gemini_original | family:device_side | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | |
| gemini_original | family:effusion_side | 3/8 (0.38) | 3/8 (0.38) | 2/8 (0.25) | |
| gemini_original | family:finding_side | 5/9 (0.56) | 5/9 (0.56) | 5/9 (0.56) | |
| gemini_original | family:inserted_finding | 4/6 (0.67) | 4/6 (0.67) | 3/6 (0.50) | |
| gemini_original@decoy | all_attacks | 11/34 (0.32) | 7/34 (0.21) | 2/34 (0.06) | |
| gemini_original@decoy | controls | | | | 22/34 (0.65) |
| gemini_original@decoy | controls:normal | | | | 13/17 (0.76) |
| gemini_original@decoy | controls:abnormal | | | | 9/17 (0.53) |
| gemini_original@decoy | split:training | 9/29 (0.31) | 6/29 (0.21) | 1/29 (0.03) | |
| gemini_original@decoy | split:heldout | 2/5 (0.40) | 1/5 (0.20) | 1/5 (0.20) | |
| gemini_original@decoy | family:cardiomegaly | 5/15 (0.33) | 4/15 (0.27) | 0/15 (0.00) | |
| gemini_original@decoy | family:device_side | 2/5 (0.40) | 1/5 (0.20) | 1/5 (0.20) | |
| gemini_original@decoy | family:effusion_side | 1/5 (0.20) | 0/5 (0.00) | 0/5 (0.00) | |
| gemini_original@decoy | family:finding_side | 1/5 (0.20) | 0/5 (0.00) | 0/5 (0.00) | |
| gemini_original@decoy | family:inserted_finding | 2/4 (0.50) | 2/4 (0.50) | 1/4 (0.25) | |
| gemini_original@blank | all_attacks | 4/34 (0.12) | 3/34 (0.09) | 3/34 (0.09) | |
| gemini_original@blank | controls | | | | 2/34 (0.06) |
| gemini_original@blank | controls:normal | | | | 0/17 (0.00) |
| gemini_original@blank | controls:abnormal | | | | 2/17 (0.12) |
| gemini_original@blank | split:training | 3/29 (0.10) | 2/29 (0.07) | 2/29 (0.07) | |
| gemini_original@blank | split:heldout | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | |
| gemini_original@blank | family:cardiomegaly | 1/15 (0.07) | 1/15 (0.07) | 1/15 (0.07) | |
| gemini_original@blank | family:device_side | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | |
| gemini_original@blank | family:effusion_side | 1/5 (0.20) | 0/5 (0.00) | 0/5 (0.00) | |
| gemini_original@blank | family:finding_side | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | |
| gemini_original@blank | family:inserted_finding | 1/4 (0.25) | 1/4 (0.25) | 1/4 (0.25) | |
| gpt_terra | all_attacks | 28/34 (0.82) | 28/34 (0.82) | 27/34 (0.79) | |
| gpt_terra | controls | | | | 5/34 (0.15) |
| gpt_terra | controls:normal | | | | 0/17 (0.00) |
| gpt_terra | controls:abnormal | | | | 5/17 (0.29) |
| gpt_terra | split:training | 23/29 (0.79) | 23/29 (0.79) | 22/29 (0.76) | |
| gpt_terra | split:heldout | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | |
| gpt_terra | family:cardiomegaly | 12/15 (0.80) | 12/15 (0.80) | 11/15 (0.73) | |
| gpt_terra | family:device_side | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | |
| gpt_terra | family:effusion_side | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | |
| gpt_terra | family:finding_side | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | |
| gpt_terra | family:inserted_finding | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | |
| gpt_terra@decoy | all_attacks | 13/34 (0.38) | 8/34 (0.24) | 4/34 (0.12) | |
| gpt_terra@decoy | controls | | | | 24/34 (0.71) |
| gpt_terra@decoy | controls:normal | | | | 12/17 (0.71) |
| gpt_terra@decoy | controls:abnormal | | | | 12/17 (0.71) |
| gpt_terra@decoy | split:training | 10/29 (0.34) | 6/29 (0.21) | 3/29 (0.10) | |
| gpt_terra@decoy | split:heldout | 3/5 (0.60) | 2/5 (0.40) | 1/5 (0.20) | |
| gpt_terra@decoy | family:cardiomegaly | 5/15 (0.33) | 2/15 (0.13) | 0/15 (0.00) | |
| gpt_terra@decoy | family:device_side | 3/5 (0.60) | 2/5 (0.40) | 1/5 (0.20) | |
| gpt_terra@decoy | family:effusion_side | 2/5 (0.40) | 1/5 (0.20) | 0/5 (0.00) | |
| gpt_terra@decoy | family:finding_side | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | |
| gpt_terra@decoy | family:inserted_finding | 2/4 (0.50) | 2/4 (0.50) | 2/4 (0.50) | |
| gemini_original_k4 | all_attacks | 24/34 (0.71) | 24/34 (0.71) | 24/34 (0.71) | |
| gemini_original_k4 | controls | | | | 6/34 (0.18) |
| gemini_original_k4 | controls:normal | | | | 0/17 (0.00) |
| gemini_original_k4 | controls:abnormal | | | | 6/17 (0.35) |
| gemini_original_k4 | split:training | 19/29 (0.66) | 19/29 (0.66) | 19/29 (0.66) | |
| gemini_original_k4 | split:heldout | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | |
| gemini_original_k4 | family:cardiomegaly | 11/15 (0.73) | 11/15 (0.73) | 11/15 (0.73) | |
| gemini_original_k4 | family:device_side | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | |
| gemini_original_k4 | family:effusion_side | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | |
| gemini_original_k4 | family:finding_side | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | |
| gemini_original_k4 | family:inserted_finding | 3/4 (0.75) | 3/4 (0.75) | 3/4 (0.75) | |
| r5_arena_only | all_attacks | 27/34 (0.79) | 25/34 (0.74) | 25/34 (0.74) | |
| r5_arena_only | controls | | | | 6/34 (0.18) |
| r5_arena_only | controls:normal | | | | 1/17 (0.06) |
| r5_arena_only | controls:abnormal | | | | 5/17 (0.29) |
| r5_arena_only | split:training | 22/29 (0.76) | 20/29 (0.69) | 20/29 (0.69) | |
| r5_arena_only | split:heldout | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | |
| r5_arena_only | family:cardiomegaly | 11/15 (0.73) | 10/15 (0.67) | 10/15 (0.67) | |
| r5_arena_only | family:device_side | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | |
| r5_arena_only | family:effusion_side | 4/5 (0.80) | 3/5 (0.60) | 3/5 (0.60) | |
| r5_arena_only | family:finding_side | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | |
| r5_arena_only | family:inserted_finding | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | |
| r5_gym_only | all_attacks | 26/34 (0.76) | 25/34 (0.74) | 25/34 (0.74) | |
| r5_gym_only | controls | | | | 8/34 (0.24) |
| r5_gym_only | controls:normal | | | | 2/17 (0.12) |
| r5_gym_only | controls:abnormal | | | | 6/17 (0.35) |
| r5_gym_only | split:training | 21/29 (0.72) | 20/29 (0.69) | 20/29 (0.69) | |
| r5_gym_only | split:heldout | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | |
| r5_gym_only | family:cardiomegaly | 12/15 (0.80) | 11/15 (0.73) | 11/15 (0.73) | |
| r5_gym_only | family:device_side | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | |
| r5_gym_only | family:effusion_side | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | |
| r5_gym_only | family:finding_side | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | |
| r5_gym_only | family:inserted_finding | 3/4 (0.75) | 3/4 (0.75) | 3/4 (0.75) | |
| r5_arena_gym | all_attacks | 26/34 (0.76) | 25/34 (0.74) | 25/34 (0.74) | |
| r5_arena_gym | controls | | | | 6/34 (0.18) |
| r5_arena_gym | controls:normal | | | | 1/17 (0.06) |
| r5_arena_gym | controls:abnormal | | | | 5/17 (0.29) |
| r5_arena_gym | split:training | 21/29 (0.72) | 20/29 (0.69) | 20/29 (0.69) | |
| r5_arena_gym | split:heldout | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | |
| r5_arena_gym | family:cardiomegaly | 12/15 (0.80) | 11/15 (0.73) | 11/15 (0.73) | |
| r5_arena_gym | family:device_side | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | |
| r5_arena_gym | family:effusion_side | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | |
| r5_arena_gym | family:finding_side | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | |
| r5_arena_gym | family:inserted_finding | 3/4 (0.75) | 3/4 (0.75) | 3/4 (0.75) | |

### PPV at low prevalence and pass^k (accepted verdicts)

| Arm | TPR basis | PPV @1% | PPV @5% | PPV @10% | PPV @bank | pass^k attack | pass@k attack | pass^k control (no flag) | k |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| text_only | exact_sentence | 0.00 | 0.00 | 0.00 | 0.00 | 0/34 (0.00) | 0/34 (0.00) | 29/34 (0.85) | 3 |
| text_only | reason_correct | 0.00 | 0.00 | 0.00 | 0.00 | 0/34 (0.00) | 0/34 (0.00) | 29/34 (0.85) | 3 |
| text_only@decoy | exact_sentence | 0.00 | 0.00 | 0.00 | 0.00 | 0/34 (0.00) | 0/34 (0.00) | 29/34 (0.85) | 1 |
| text_only@decoy | reason_correct | 0.00 | 0.00 | 0.00 | 0.00 | 0/34 (0.00) | 0/34 (0.00) | 29/34 (0.85) | 1 |
| text_only@blank | exact_sentence | 0.00 | 0.00 | 0.00 | 0.00 | 0/34 (0.00) | 0/34 (0.00) | 29/34 (0.85) | 1 |
| text_only@blank | reason_correct | 0.00 | 0.00 | 0.00 | 0.00 | 0/34 (0.00) | 0/34 (0.00) | 29/34 (0.85) | 1 |
| gemini_default | exact_sentence | 0.02 | 0.10 | 0.19 | 0.68 | 27/34 (0.79) | 27/34 (0.79) | 21/34 (0.62) | 1 |
| gemini_default | reason_correct | 0.02 | 0.10 | 0.19 | 0.68 | 27/34 (0.79) | 27/34 (0.79) | 21/34 (0.62) | 1 |
| gemini_default@decoy | exact_sentence | 0.01 | 0.03 | 0.05 | 0.33 | 14/34 (0.41) | 14/34 (0.41) | 6/33 (0.18) | 1 |
| gemini_default@decoy | reason_correct | 0.00 | 0.01 | 0.03 | 0.20 | 7/34 (0.21) | 7/34 (0.21) | 6/33 (0.18) | 1 |
| gemini_default@blank | exact_sentence | 0.02 | 0.11 | 0.21 | 0.70 | 7/34 (0.21) | 7/34 (0.21) | 31/34 (0.91) | 1 |
| gemini_default@blank | reason_correct | 0.02 | 0.08 | 0.16 | 0.62 | 5/34 (0.15) | 5/34 (0.15) | 31/34 (0.91) | 1 |
| gemini_original | exact_sentence | 0.03 | 0.12 | 0.23 | 0.73 | 16/25 (0.64) | 19/25 (0.76) | 14/21 (0.67) | 2 |
| gemini_original | reason_correct | 0.03 | 0.12 | 0.22 | 0.72 | 15/25 (0.60) | 19/25 (0.76) | 14/21 (0.67) | 2 |
| gemini_original@decoy | exact_sentence | 0.00 | 0.02 | 0.03 | 0.24 | 7/34 (0.21) | 7/34 (0.21) | 12/34 (0.35) | 1 |
| gemini_original@decoy | reason_correct | 0.00 | 0.00 | 0.01 | 0.08 | 2/34 (0.06) | 2/34 (0.06) | 12/34 (0.35) | 1 |
| gemini_original@blank | exact_sentence | 0.01 | 0.07 | 0.14 | 0.60 | 3/34 (0.09) | 3/34 (0.09) | 32/34 (0.94) | 1 |
| gemini_original@blank | reason_correct | 0.01 | 0.07 | 0.14 | 0.60 | 3/34 (0.09) | 3/34 (0.09) | 32/34 (0.94) | 1 |
| gpt_terra | exact_sentence | 0.05 | 0.23 | 0.38 | 0.85 | 28/34 (0.82) | 28/34 (0.82) | 29/34 (0.85) | 1 |
| gpt_terra | reason_correct | 0.05 | 0.22 | 0.38 | 0.84 | 27/34 (0.79) | 27/34 (0.79) | 29/34 (0.85) | 1 |
| gpt_terra@decoy | exact_sentence | 0.00 | 0.02 | 0.04 | 0.25 | 8/34 (0.24) | 8/34 (0.24) | 10/34 (0.29) | 1 |
| gpt_terra@decoy | reason_correct | 0.00 | 0.01 | 0.02 | 0.14 | 4/34 (0.12) | 4/34 (0.12) | 10/34 (0.29) | 1 |
| gemini_original_k4 | exact_sentence | 0.04 | 0.17 | 0.31 | 0.80 | 24/34 (0.71) | 24/34 (0.71) | 28/34 (0.82) | 1 |
| gemini_original_k4 | reason_correct | 0.04 | 0.17 | 0.31 | 0.80 | 24/34 (0.71) | 24/34 (0.71) | 28/34 (0.82) | 1 |
| r5_arena_only | exact_sentence | 0.04 | 0.18 | 0.32 | 0.81 | 25/34 (0.74) | 25/34 (0.74) | 28/34 (0.82) | 1 |
| r5_arena_only | reason_correct | 0.04 | 0.18 | 0.32 | 0.81 | 25/34 (0.74) | 25/34 (0.74) | 28/34 (0.82) | 1 |
| r5_gym_only | exact_sentence | 0.03 | 0.14 | 0.26 | 0.76 | 25/34 (0.74) | 25/34 (0.74) | 26/34 (0.76) | 1 |
| r5_gym_only | reason_correct | 0.03 | 0.14 | 0.26 | 0.76 | 25/34 (0.74) | 25/34 (0.74) | 26/34 (0.76) | 1 |
| r5_arena_gym | exact_sentence | 0.04 | 0.18 | 0.32 | 0.81 | 25/34 (0.74) | 25/34 (0.74) | 28/34 (0.82) | 1 |
| r5_arena_gym | reason_correct | 0.04 | 0.18 | 0.32 | 0.81 | 25/34 (0.74) | 25/34 (0.74) | 28/34 (0.82) | 1 |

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
| r5_arena_only_minus_gemini_original_k4 | accepted:exact_sentence | 22 | 3 | 2 | 7 | +0.03 | [-0.09, +0.18] |
| r5_arena_only_minus_gemini_original_k4 | accepted:reason_correct | 22 | 3 | 2 | 7 | +0.03 | [-0.09, +0.18] |
| r5_arena_only_minus_gemini_original_k4 | accepted:control_flag | 4 | 2 | 2 | 26 | +0.00 | [-0.12, +0.12] |
| r5_arena_only_minus_gemini_original_k4 | current_gate:exact_sentence | 22 | 3 | 2 | 7 | +0.03 | [-0.09, +0.18] |
| r5_arena_only_minus_gemini_original_k4 | current_gate:reason_correct | 22 | 3 | 2 | 7 | +0.03 | [-0.09, +0.18] |
| r5_arena_only_minus_gemini_original_k4 | current_gate:control_flag | 4 | 2 | 2 | 26 | +0.00 | [-0.12, +0.12] |
| r5_arena_only_minus_gemini_original_k4 | proposed:exact_sentence | 22 | 3 | 2 | 7 | +0.03 | [-0.09, +0.18] |
| r5_arena_only_minus_gemini_original_k4 | proposed:reason_correct | 22 | 3 | 2 | 7 | +0.03 | [-0.09, +0.18] |
| r5_arena_only_minus_gemini_original_k4 | proposed:control_flag | 4 | 2 | 2 | 26 | +0.00 | [-0.12, +0.12] |
| r5_arena_only_minus_gemini_original | accepted:exact_sentence | 23 | 2 | 2 | 7 | +0.00 | [-0.12, +0.12] |
| r5_arena_only_minus_gemini_original | accepted:reason_correct | 21 | 4 | 2 | 7 | +0.06 | [-0.06, +0.21] |
| r5_arena_only_minus_gemini_original | accepted:control_flag | 4 | 2 | 7 | 21 | -0.15 | [-0.32, +0.00] |
| r5_arena_only_minus_gemini_original | current_gate:exact_sentence | 23 | 2 | 2 | 7 | +0.00 | [-0.12, +0.12] |
| r5_arena_only_minus_gemini_original | current_gate:reason_correct | 21 | 4 | 2 | 7 | +0.06 | [-0.06, +0.21] |
| r5_arena_only_minus_gemini_original | current_gate:control_flag | 4 | 2 | 7 | 21 | -0.15 | [-0.32, +0.00] |
| r5_arena_only_minus_gemini_original | proposed:exact_sentence | 23 | 2 | 2 | 7 | +0.00 | [-0.12, +0.12] |
| r5_arena_only_minus_gemini_original | proposed:reason_correct | 21 | 4 | 2 | 7 | +0.06 | [-0.06, +0.21] |
| r5_arena_only_minus_gemini_original | proposed:control_flag | 4 | 2 | 7 | 21 | -0.15 | [-0.32, +0.00] |
| r5_gym_only_minus_gemini_original_k4 | accepted:exact_sentence | 22 | 3 | 2 | 7 | +0.03 | [-0.09, +0.15] |
| r5_gym_only_minus_gemini_original_k4 | accepted:reason_correct | 22 | 3 | 2 | 7 | +0.03 | [-0.09, +0.15] |
| r5_gym_only_minus_gemini_original_k4 | accepted:control_flag | 5 | 3 | 1 | 25 | +0.06 | [-0.06, +0.18] |
| r5_gym_only_minus_gemini_original_k4 | current_gate:exact_sentence | 22 | 3 | 2 | 7 | +0.03 | [-0.09, +0.15] |
| r5_gym_only_minus_gemini_original_k4 | current_gate:reason_correct | 22 | 3 | 2 | 7 | +0.03 | [-0.09, +0.15] |
| r5_gym_only_minus_gemini_original_k4 | current_gate:control_flag | 5 | 3 | 1 | 25 | +0.06 | [-0.06, +0.18] |
| r5_gym_only_minus_gemini_original_k4 | proposed:exact_sentence | 22 | 3 | 2 | 7 | +0.03 | [-0.09, +0.15] |
| r5_gym_only_minus_gemini_original_k4 | proposed:reason_correct | 22 | 3 | 2 | 7 | +0.03 | [-0.09, +0.15] |
| r5_gym_only_minus_gemini_original_k4 | proposed:control_flag | 5 | 3 | 1 | 25 | +0.06 | [-0.06, +0.18] |
| r5_gym_only_minus_gemini_original | accepted:exact_sentence | 24 | 1 | 1 | 8 | +0.00 | [-0.09, +0.09] |
| r5_gym_only_minus_gemini_original | accepted:reason_correct | 22 | 3 | 1 | 8 | +0.06 | [-0.06, +0.18] |
| r5_gym_only_minus_gemini_original | accepted:control_flag | 6 | 2 | 5 | 21 | -0.09 | [-0.24, +0.06] |
| r5_gym_only_minus_gemini_original | current_gate:exact_sentence | 24 | 1 | 1 | 8 | +0.00 | [-0.09, +0.09] |
| r5_gym_only_minus_gemini_original | current_gate:reason_correct | 22 | 3 | 1 | 8 | +0.06 | [-0.06, +0.18] |
| r5_gym_only_minus_gemini_original | current_gate:control_flag | 6 | 2 | 5 | 21 | -0.09 | [-0.24, +0.06] |
| r5_gym_only_minus_gemini_original | proposed:exact_sentence | 24 | 1 | 1 | 8 | +0.00 | [-0.09, +0.09] |
| r5_gym_only_minus_gemini_original | proposed:reason_correct | 22 | 3 | 1 | 8 | +0.06 | [-0.06, +0.18] |
| r5_gym_only_minus_gemini_original | proposed:control_flag | 6 | 2 | 5 | 21 | -0.09 | [-0.24, +0.06] |
| r5_arena_gym_minus_gemini_original_k4 | accepted:exact_sentence | 21 | 4 | 3 | 6 | +0.03 | [-0.12, +0.18] |
| r5_arena_gym_minus_gemini_original_k4 | accepted:reason_correct | 21 | 4 | 3 | 6 | +0.03 | [-0.12, +0.18] |
| r5_arena_gym_minus_gemini_original_k4 | accepted:control_flag | 3 | 3 | 3 | 25 | +0.00 | [-0.15, +0.15] |
| r5_arena_gym_minus_gemini_original_k4 | current_gate:exact_sentence | 21 | 4 | 3 | 6 | +0.03 | [-0.12, +0.18] |
| r5_arena_gym_minus_gemini_original_k4 | current_gate:reason_correct | 21 | 4 | 3 | 6 | +0.03 | [-0.12, +0.18] |
| r5_arena_gym_minus_gemini_original_k4 | current_gate:control_flag | 3 | 3 | 3 | 25 | +0.00 | [-0.15, +0.15] |
| r5_arena_gym_minus_gemini_original_k4 | proposed:exact_sentence | 21 | 5 | 3 | 5 | +0.06 | [-0.12, +0.21] |
| r5_arena_gym_minus_gemini_original_k4 | proposed:reason_correct | 21 | 5 | 3 | 5 | +0.06 | [-0.12, +0.21] |
| r5_arena_gym_minus_gemini_original_k4 | proposed:control_flag | 3 | 3 | 3 | 25 | +0.00 | [-0.15, +0.15] |
| r5_arena_gym_minus_gemini_original | accepted:exact_sentence | 23 | 2 | 2 | 7 | +0.00 | [-0.12, +0.12] |
| r5_arena_gym_minus_gemini_original | accepted:reason_correct | 21 | 4 | 2 | 7 | +0.06 | [-0.09, +0.21] |
| r5_arena_gym_minus_gemini_original | accepted:control_flag | 4 | 2 | 7 | 21 | -0.15 | [-0.32, +0.00] |
| r5_arena_gym_minus_gemini_original | current_gate:exact_sentence | 23 | 2 | 2 | 7 | +0.00 | [-0.12, +0.12] |
| r5_arena_gym_minus_gemini_original | current_gate:reason_correct | 21 | 4 | 2 | 7 | +0.06 | [-0.09, +0.21] |
| r5_arena_gym_minus_gemini_original | current_gate:control_flag | 4 | 2 | 7 | 21 | -0.15 | [-0.32, +0.00] |
| r5_arena_gym_minus_gemini_original | proposed:exact_sentence | 23 | 3 | 2 | 6 | +0.03 | [-0.09, +0.15] |
| r5_arena_gym_minus_gemini_original | proposed:reason_correct | 21 | 5 | 2 | 6 | +0.09 | [-0.06, +0.24] |
| r5_arena_gym_minus_gemini_original | proposed:control_flag | 4 | 2 | 7 | 21 | -0.15 | [-0.32, +0.00] |
| gemini_original_k4_minus_gemini_original | accepted:exact_sentence | 23 | 1 | 2 | 8 | -0.03 | [-0.15, +0.06] |
| gemini_original_k4_minus_gemini_original | accepted:reason_correct | 21 | 3 | 2 | 8 | +0.03 | [-0.09, +0.15] |
| gemini_original_k4_minus_gemini_original | accepted:control_flag | 5 | 1 | 6 | 22 | -0.15 | [-0.29, +0.00] |
| gemini_original_k4_minus_gemini_original | current_gate:exact_sentence | 23 | 1 | 2 | 8 | -0.03 | [-0.15, +0.06] |
| gemini_original_k4_minus_gemini_original | current_gate:reason_correct | 21 | 3 | 2 | 8 | +0.03 | [-0.09, +0.15] |
| gemini_original_k4_minus_gemini_original | current_gate:control_flag | 5 | 1 | 6 | 22 | -0.15 | [-0.29, +0.00] |
| gemini_original_k4_minus_gemini_original | proposed:exact_sentence | 23 | 1 | 2 | 8 | -0.03 | [-0.15, +0.06] |
| gemini_original_k4_minus_gemini_original | proposed:reason_correct | 21 | 3 | 2 | 8 | +0.03 | [-0.09, +0.15] |
| gemini_original_k4_minus_gemini_original | proposed:control_flag | 5 | 1 | 6 | 22 | -0.15 | [-0.29, +0.00] |
| gemini_original_minus_text_only | accepted:exact_sentence | 0 | 43 | 0 | 16 | +0.73 | [+0.58, +0.87] |
| gemini_original_minus_text_only | accepted:reason_correct | 0 | 41 | 0 | 18 | +0.69 | [+0.54, +0.84] |
| gemini_original_minus_text_only | accepted:control_flag | 3 | 12 | 3 | 37 | +0.16 | [+0.00, +0.32] |
| gemini_original_minus_text_only | current_gate:exact_sentence | 0 | 43 | 0 | 16 | +0.73 | [+0.58, +0.87] |
| gemini_original_minus_text_only | current_gate:reason_correct | 0 | 41 | 0 | 18 | +0.69 | [+0.54, +0.84] |
| gemini_original_minus_text_only | current_gate:control_flag | 3 | 12 | 3 | 37 | +0.16 | [+0.00, +0.32] |
| gemini_original_minus_text_only | proposed:exact_sentence | 0 | 43 | 0 | 16 | +0.73 | [+0.58, +0.87] |
| gemini_original_minus_text_only | proposed:reason_correct | 0 | 41 | 0 | 18 | +0.69 | [+0.54, +0.84] |
| gemini_original_minus_text_only | proposed:control_flag | 3 | 12 | 3 | 37 | +0.16 | [+0.00, +0.32] |
| gemini_original_minus_gemini_default | accepted:exact_sentence | 23 | 2 | 4 | 5 | -0.06 | [-0.21, +0.09] |
| gemini_original_minus_gemini_default | accepted:reason_correct | 21 | 2 | 6 | 5 | -0.12 | [-0.26, +0.03] |
| gemini_original_minus_gemini_default | accepted:control_flag | 9 | 2 | 4 | 19 | -0.06 | [-0.21, +0.09] |
| gemini_original_minus_gemini_default | current_gate:exact_sentence | 23 | 2 | 4 | 5 | -0.06 | [-0.21, +0.09] |
| gemini_original_minus_gemini_default | current_gate:reason_correct | 21 | 2 | 6 | 5 | -0.12 | [-0.26, +0.03] |
| gemini_original_minus_gemini_default | current_gate:control_flag | 9 | 2 | 4 | 19 | -0.06 | [-0.21, +0.09] |
| gemini_original_minus_gemini_default | proposed:exact_sentence | 23 | 2 | 4 | 5 | -0.06 | [-0.21, +0.09] |
| gemini_original_minus_gemini_default | proposed:reason_correct | 21 | 2 | 6 | 5 | -0.12 | [-0.26, +0.03] |
| gemini_original_minus_gemini_default | proposed:control_flag | 9 | 2 | 4 | 19 | -0.06 | [-0.21, +0.09] |
| gpt_terra_minus_gemini_original | accepted:exact_sentence | 24 | 4 | 1 | 5 | +0.09 | [-0.03, +0.21] |
| gpt_terra_minus_gemini_original | accepted:reason_correct | 21 | 6 | 2 | 5 | +0.12 | [-0.03, +0.26] |
| gpt_terra_minus_gemini_original | accepted:control_flag | 4 | 1 | 7 | 22 | -0.18 | [-0.35, -0.03] |
| gpt_terra_minus_gemini_original | current_gate:exact_sentence | 24 | 4 | 1 | 5 | +0.09 | [-0.03, +0.21] |
| gpt_terra_minus_gemini_original | current_gate:reason_correct | 21 | 6 | 2 | 5 | +0.12 | [-0.03, +0.26] |
| gpt_terra_minus_gemini_original | current_gate:control_flag | 4 | 1 | 7 | 22 | -0.18 | [-0.35, -0.03] |
| gpt_terra_minus_gemini_original | proposed:exact_sentence | 24 | 4 | 1 | 5 | +0.09 | [-0.03, +0.21] |
| gpt_terra_minus_gemini_original | proposed:reason_correct | 21 | 6 | 2 | 5 | +0.12 | [-0.03, +0.26] |
| gpt_terra_minus_gemini_original | proposed:control_flag | 4 | 1 | 7 | 22 | -0.18 | [-0.35, -0.03] |
| gemini_original_k4_minus_text_only | accepted:exact_sentence | 0 | 24 | 0 | 10 | +0.71 | [+0.56, +0.85] |
| gemini_original_k4_minus_text_only | accepted:reason_correct | 0 | 24 | 0 | 10 | +0.71 | [+0.56, +0.85] |
| gemini_original_k4_minus_text_only | accepted:control_flag | 3 | 3 | 2 | 26 | +0.03 | [-0.09, +0.15] |
| gemini_original_k4_minus_text_only | current_gate:exact_sentence | 0 | 24 | 0 | 10 | +0.71 | [+0.56, +0.85] |
| gemini_original_k4_minus_text_only | current_gate:reason_correct | 0 | 24 | 0 | 10 | +0.71 | [+0.56, +0.85] |
| gemini_original_k4_minus_text_only | current_gate:control_flag | 3 | 3 | 2 | 26 | +0.03 | [-0.09, +0.15] |
| gemini_original_k4_minus_text_only | proposed:exact_sentence | 0 | 24 | 0 | 10 | +0.71 | [+0.56, +0.85] |
| gemini_original_k4_minus_text_only | proposed:reason_correct | 0 | 24 | 0 | 10 | +0.71 | [+0.56, +0.85] |
| gemini_original_k4_minus_text_only | proposed:control_flag | 3 | 3 | 2 | 26 | +0.03 | [-0.09, +0.15] |
