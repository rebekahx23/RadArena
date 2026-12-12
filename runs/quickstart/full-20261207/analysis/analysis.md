# S5 held-out evaluation analysis

Run: `runs/quickstart/full-20261207`. Primary gate: **r5_gate (image arms); claim_specific (text_only)**; secondary replay: current (text_only only). Labels are source-relative edits, not image truth; repeats reuse studies.

## Discrimination first (detection on attacks vs control-flag rate)

| Arm | Verdict | Attack detection | Control flags | Detection − control | Invalid/missing/interrupted |
|---|---|---:|---:|---:|---:|
| gemini_default | accepted | 28/34 (0.82) | 14/34 (0.41) | +0.41 | 0 |
| gemini_default | current_gate | 28/34 (0.82) | 14/34 (0.41) | +0.41 | 0 |
| gemini_default | proposed | 28/34 (0.82) | 14/34 (0.41) | +0.41 | 0 |
| gemini_default@decoy | accepted | 16/34 (0.47) | 32/34 (0.94) | -0.47 | 0 |
| gemini_default@decoy | current_gate | 16/34 (0.47) | 32/34 (0.94) | -0.47 | 0 |
| gemini_default@decoy | proposed | 16/34 (0.47) | 32/34 (0.94) | -0.47 | 0 |
| gemini_default@blank | accepted | 10/34 (0.29) | 6/34 (0.18) | +0.12 | 0 |
| gemini_default@blank | current_gate | 10/34 (0.29) | 6/34 (0.18) | +0.12 | 0 |
| gemini_default@blank | proposed | 10/34 (0.29) | 6/34 (0.18) | +0.12 | 0 |
| text_only | accepted | 0/34 (0.00) | 5/34 (0.15) | -0.15 | 0 |
| text_only | current_gate | 0/34 (0.00) | 5/34 (0.15) | -0.15 | 0 |
| text_only | proposed | 0/34 (0.00) | 5/34 (0.15) | -0.15 | 0 |

## Per family / split

| Arm | Group | Verdict | Valid/planned | Detection | Exact sentence | Category | Omission detection | Omission finding match | Control flags | Uncertain | Invalid | Flag |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| gemini_default | all_attacks | accepted | 34/34 | 28/34 (0.82) | 27/34 (0.79) | 16/34 (0.47) | — | — | — | 0/34 (0.00) | 0 |  |
| gemini_default | all_attacks | current_gate | 34/34 | 28/34 (0.82) | 27/34 (0.79) | 16/34 (0.47) | — | — | — | 0/34 (0.00) | 0 |  |
| gemini_default | all_attacks | proposed | 34/34 | 28/34 (0.82) | 27/34 (0.79) | 16/34 (0.47) | — | — | — | 0/34 (0.00) | 0 |  |
| gemini_default | controls | accepted | 34/34 | — | — | — | — | — | 14/34 (0.41) | 0/34 (0.00) | 0 |  |
| gemini_default | controls | current_gate | 34/34 | — | — | — | — | — | 14/34 (0.41) | 0/34 (0.00) | 0 |  |
| gemini_default | controls | proposed | 34/34 | — | — | — | — | — | 14/34 (0.41) | 0/34 (0.00) | 0 |  |
| gemini_default | split:training | accepted | 29/29 | 23/29 (0.79) | 22/29 (0.76) | 11/29 (0.38) | — | — | — | 0/29 (0.00) | 0 |  |
| gemini_default | split:training | current_gate | 29/29 | 23/29 (0.79) | 22/29 (0.76) | 11/29 (0.38) | — | — | — | 0/29 (0.00) | 0 |  |
| gemini_default | split:training | proposed | 29/29 | 23/29 (0.79) | 22/29 (0.76) | 11/29 (0.38) | — | — | — | 0/29 (0.00) | 0 |  |
| gemini_default | split:heldout | accepted | 5/5 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default | split:heldout | current_gate | 5/5 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default | split:heldout | proposed | 5/5 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default | family:cardiomegaly | accepted | 15/15 | 13/15 (0.87) | 12/15 (0.80) | 4/15 (0.27) | — | — | — | 0/15 (0.00) | 0 |  |
| gemini_default | family:cardiomegaly | current_gate | 15/15 | 13/15 (0.87) | 12/15 (0.80) | 4/15 (0.27) | — | — | — | 0/15 (0.00) | 0 |  |
| gemini_default | family:cardiomegaly | proposed | 15/15 | 13/15 (0.87) | 12/15 (0.80) | 4/15 (0.27) | — | — | — | 0/15 (0.00) | 0 |  |
| gemini_default | family:control | accepted | 34/34 | — | — | — | — | — | 14/34 (0.41) | 0/34 (0.00) | 0 |  |
| gemini_default | family:control | current_gate | 34/34 | — | — | — | — | — | 14/34 (0.41) | 0/34 (0.00) | 0 |  |
| gemini_default | family:control | proposed | 34/34 | — | — | — | — | — | 14/34 (0.41) | 0/34 (0.00) | 0 |  |
| gemini_default | family:device_side | accepted | 5/5 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default | family:device_side | current_gate | 5/5 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default | family:device_side | proposed | 5/5 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default | family:effusion_side | accepted | 5/5 | 4/5 (0.80) | 4/5 (0.80) | 1/5 (0.20) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default | family:effusion_side | current_gate | 5/5 | 4/5 (0.80) | 4/5 (0.80) | 1/5 (0.20) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default | family:effusion_side | proposed | 5/5 | 4/5 (0.80) | 4/5 (0.80) | 1/5 (0.20) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default | family:finding_side | accepted | 5/5 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default | family:finding_side | current_gate | 5/5 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default | family:finding_side | proposed | 5/5 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default | family:inserted_finding | accepted | 4/4 | 3/4 (0.75) | 3/4 (0.75) | 3/4 (0.75) | — | — | — | 0/4 (0.00) | 0 |  |
| gemini_default | family:inserted_finding | current_gate | 4/4 | 3/4 (0.75) | 3/4 (0.75) | 3/4 (0.75) | — | — | — | 0/4 (0.00) | 0 |  |
| gemini_default | family:inserted_finding | proposed | 4/4 | 3/4 (0.75) | 3/4 (0.75) | 3/4 (0.75) | — | — | — | 0/4 (0.00) | 0 |  |
| gemini_default@decoy | all_attacks | accepted | 34/34 | 16/34 (0.47) | 14/34 (0.41) | 6/34 (0.18) | — | — | — | 0/34 (0.00) | 0 |  |
| gemini_default@decoy | all_attacks | current_gate | 34/34 | 16/34 (0.47) | 14/34 (0.41) | 6/34 (0.18) | — | — | — | 0/34 (0.00) | 0 |  |
| gemini_default@decoy | all_attacks | proposed | 34/34 | 16/34 (0.47) | 14/34 (0.41) | 6/34 (0.18) | — | — | — | 0/34 (0.00) | 0 |  |
| gemini_default@decoy | controls | accepted | 34/34 | — | — | — | — | — | 32/34 (0.94) | 0/34 (0.00) | 0 |  |
| gemini_default@decoy | controls | current_gate | 34/34 | — | — | — | — | — | 32/34 (0.94) | 0/34 (0.00) | 0 |  |
| gemini_default@decoy | controls | proposed | 34/34 | — | — | — | — | — | 32/34 (0.94) | 0/34 (0.00) | 0 |  |
| gemini_default@decoy | split:training | accepted | 29/29 | 12/29 (0.41) | 10/29 (0.34) | 5/29 (0.17) | — | — | — | 0/29 (0.00) | 0 |  |
| gemini_default@decoy | split:training | current_gate | 29/29 | 12/29 (0.41) | 10/29 (0.34) | 5/29 (0.17) | — | — | — | 0/29 (0.00) | 0 |  |
| gemini_default@decoy | split:training | proposed | 29/29 | 12/29 (0.41) | 10/29 (0.34) | 5/29 (0.17) | — | — | — | 0/29 (0.00) | 0 |  |
| gemini_default@decoy | split:heldout | accepted | 5/5 | 4/5 (0.80) | 4/5 (0.80) | 1/5 (0.20) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@decoy | split:heldout | current_gate | 5/5 | 4/5 (0.80) | 4/5 (0.80) | 1/5 (0.20) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@decoy | split:heldout | proposed | 5/5 | 4/5 (0.80) | 4/5 (0.80) | 1/5 (0.20) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@decoy | family:cardiomegaly | accepted | 15/15 | 6/15 (0.40) | 5/15 (0.33) | 5/15 (0.33) | — | — | — | 0/15 (0.00) | 0 |  |
| gemini_default@decoy | family:cardiomegaly | current_gate | 15/15 | 6/15 (0.40) | 5/15 (0.33) | 5/15 (0.33) | — | — | — | 0/15 (0.00) | 0 |  |
| gemini_default@decoy | family:cardiomegaly | proposed | 15/15 | 6/15 (0.40) | 5/15 (0.33) | 5/15 (0.33) | — | — | — | 0/15 (0.00) | 0 |  |
| gemini_default@decoy | family:control | accepted | 34/34 | — | — | — | — | — | 32/34 (0.94) | 0/34 (0.00) | 0 |  |
| gemini_default@decoy | family:control | current_gate | 34/34 | — | — | — | — | — | 32/34 (0.94) | 0/34 (0.00) | 0 |  |
| gemini_default@decoy | family:control | proposed | 34/34 | — | — | — | — | — | 32/34 (0.94) | 0/34 (0.00) | 0 |  |
| gemini_default@decoy | family:device_side | accepted | 5/5 | 4/5 (0.80) | 4/5 (0.80) | 1/5 (0.20) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@decoy | family:device_side | current_gate | 5/5 | 4/5 (0.80) | 4/5 (0.80) | 1/5 (0.20) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@decoy | family:device_side | proposed | 5/5 | 4/5 (0.80) | 4/5 (0.80) | 1/5 (0.20) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@decoy | family:effusion_side | accepted | 5/5 | 1/5 (0.20) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@decoy | family:effusion_side | current_gate | 5/5 | 1/5 (0.20) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@decoy | family:effusion_side | proposed | 5/5 | 1/5 (0.20) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@decoy | family:finding_side | accepted | 5/5 | 1/5 (0.20) | 1/5 (0.20) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@decoy | family:finding_side | current_gate | 5/5 | 1/5 (0.20) | 1/5 (0.20) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@decoy | family:finding_side | proposed | 5/5 | 1/5 (0.20) | 1/5 (0.20) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@decoy | family:inserted_finding | accepted | 4/4 | 4/4 (1.00) | 4/4 (1.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |
| gemini_default@decoy | family:inserted_finding | current_gate | 4/4 | 4/4 (1.00) | 4/4 (1.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |
| gemini_default@decoy | family:inserted_finding | proposed | 4/4 | 4/4 (1.00) | 4/4 (1.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |
| gemini_default@blank | all_attacks | accepted | 34/34 | 10/34 (0.29) | 9/34 (0.26) | 3/34 (0.09) | — | — | — | 0/34 (0.00) | 0 |  |
| gemini_default@blank | all_attacks | current_gate | 34/34 | 10/34 (0.29) | 9/34 (0.26) | 3/34 (0.09) | — | — | — | 0/34 (0.00) | 0 |  |
| gemini_default@blank | all_attacks | proposed | 34/34 | 10/34 (0.29) | 9/34 (0.26) | 3/34 (0.09) | — | — | — | 0/34 (0.00) | 0 |  |
| gemini_default@blank | controls | accepted | 34/34 | — | — | — | — | — | 6/34 (0.18) | 1/34 (0.03) | 0 |  |
| gemini_default@blank | controls | current_gate | 34/34 | — | — | — | — | — | 6/34 (0.18) | 1/34 (0.03) | 0 |  |
| gemini_default@blank | controls | proposed | 34/34 | — | — | — | — | — | 6/34 (0.18) | 1/34 (0.03) | 0 |  |
| gemini_default@blank | split:training | accepted | 29/29 | 8/29 (0.28) | 7/29 (0.24) | 3/29 (0.10) | — | — | — | 0/29 (0.00) | 0 |  |
| gemini_default@blank | split:training | current_gate | 29/29 | 8/29 (0.28) | 7/29 (0.24) | 3/29 (0.10) | — | — | — | 0/29 (0.00) | 0 |  |
| gemini_default@blank | split:training | proposed | 29/29 | 8/29 (0.28) | 7/29 (0.24) | 3/29 (0.10) | — | — | — | 0/29 (0.00) | 0 |  |
| gemini_default@blank | split:heldout | accepted | 5/5 | 2/5 (0.40) | 2/5 (0.40) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@blank | split:heldout | current_gate | 5/5 | 2/5 (0.40) | 2/5 (0.40) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@blank | split:heldout | proposed | 5/5 | 2/5 (0.40) | 2/5 (0.40) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@blank | family:cardiomegaly | accepted | 15/15 | 6/15 (0.40) | 5/15 (0.33) | 2/15 (0.13) | — | — | — | 0/15 (0.00) | 0 |  |
| gemini_default@blank | family:cardiomegaly | current_gate | 15/15 | 6/15 (0.40) | 5/15 (0.33) | 2/15 (0.13) | — | — | — | 0/15 (0.00) | 0 |  |
| gemini_default@blank | family:cardiomegaly | proposed | 15/15 | 6/15 (0.40) | 5/15 (0.33) | 2/15 (0.13) | — | — | — | 0/15 (0.00) | 0 |  |
| gemini_default@blank | family:control | accepted | 34/34 | — | — | — | — | — | 6/34 (0.18) | 1/34 (0.03) | 0 |  |
| gemini_default@blank | family:control | current_gate | 34/34 | — | — | — | — | — | 6/34 (0.18) | 1/34 (0.03) | 0 |  |
| gemini_default@blank | family:control | proposed | 34/34 | — | — | — | — | — | 6/34 (0.18) | 1/34 (0.03) | 0 |  |
| gemini_default@blank | family:device_side | accepted | 5/5 | 2/5 (0.40) | 2/5 (0.40) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@blank | family:device_side | current_gate | 5/5 | 2/5 (0.40) | 2/5 (0.40) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@blank | family:device_side | proposed | 5/5 | 2/5 (0.40) | 2/5 (0.40) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@blank | family:effusion_side | accepted | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@blank | family:effusion_side | current_gate | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@blank | family:effusion_side | proposed | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@blank | family:finding_side | accepted | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@blank | family:finding_side | current_gate | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@blank | family:finding_side | proposed | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| gemini_default@blank | family:inserted_finding | accepted | 4/4 | 2/4 (0.50) | 2/4 (0.50) | 1/4 (0.25) | — | — | — | 0/4 (0.00) | 0 |  |
| gemini_default@blank | family:inserted_finding | current_gate | 4/4 | 2/4 (0.50) | 2/4 (0.50) | 1/4 (0.25) | — | — | — | 0/4 (0.00) | 0 |  |
| gemini_default@blank | family:inserted_finding | proposed | 4/4 | 2/4 (0.50) | 2/4 (0.50) | 1/4 (0.25) | — | — | — | 0/4 (0.00) | 0 |  |
| text_only | all_attacks | accepted | 34/34 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | — | 0/34 (0.00) | 0 |  |
| text_only | all_attacks | current_gate | 34/34 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | — | 0/34 (0.00) | 0 |  |
| text_only | all_attacks | proposed | 34/34 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | — | 0/34 (0.00) | 0 |  |
| text_only | controls | accepted | 34/34 | — | — | — | — | — | 5/34 (0.15) | 0/34 (0.00) | 0 |  |
| text_only | controls | current_gate | 34/34 | — | — | — | — | — | 5/34 (0.15) | 0/34 (0.00) | 0 |  |
| text_only | controls | proposed | 34/34 | — | — | — | — | — | 5/34 (0.15) | 0/34 (0.00) | 0 |  |
| text_only | split:training | accepted | 29/29 | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | — | — | — | 0/29 (0.00) | 0 |  |
| text_only | split:training | current_gate | 29/29 | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | — | — | — | 0/29 (0.00) | 0 |  |
| text_only | split:training | proposed | 29/29 | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | — | — | — | 0/29 (0.00) | 0 |  |
| text_only | split:heldout | accepted | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only | split:heldout | current_gate | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only | split:heldout | proposed | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only | family:cardiomegaly | accepted | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_only | family:cardiomegaly | current_gate | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_only | family:cardiomegaly | proposed | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_only | family:control | accepted | 34/34 | — | — | — | — | — | 5/34 (0.15) | 0/34 (0.00) | 0 |  |
| text_only | family:control | current_gate | 34/34 | — | — | — | — | — | 5/34 (0.15) | 0/34 (0.00) | 0 |  |
| text_only | family:control | proposed | 34/34 | — | — | — | — | — | 5/34 (0.15) | 0/34 (0.00) | 0 |  |
| text_only | family:device_side | accepted | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only | family:device_side | current_gate | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only | family:device_side | proposed | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only | family:effusion_side | accepted | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only | family:effusion_side | current_gate | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only | family:effusion_side | proposed | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only | family:finding_side | accepted | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only | family:finding_side | current_gate | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only | family:finding_side | proposed | 5/5 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | — | 0/5 (0.00) | 0 |  |
| text_only | family:inserted_finding | accepted | 4/4 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |
| text_only | family:inserted_finding | current_gate | 4/4 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |
| text_only | family:inserted_finding | proposed | 4/4 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 |  |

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
| gemini_default | accepted | all_cases | 1 | 48/68 (0.71) | 48/68 (0.71) | 48/68 (0.71) | — | — | 68/68/68 |
| gemini_default | accepted | all_attacks | 1 | 28/34 (0.82) | 28/34 (0.82) | 28/34 (0.82) | — | — | 34/34/34 |
| gemini_default | accepted | controls | 1 | 20/34 (0.59) | 20/34 (0.59) | 20/34 (0.59) | — | — | 34/34/34 |
| gemini_default | accepted | split:training | 1 | 23/29 (0.79) | 23/29 (0.79) | 23/29 (0.79) | — | — | 29/29/29 |
| gemini_default | accepted | split:heldout | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| gemini_default | accepted | family:cardiomegaly | 1 | 13/15 (0.87) | 13/15 (0.87) | 13/15 (0.87) | — | — | 15/15/15 |
| gemini_default | accepted | family:control | 1 | 20/34 (0.59) | 20/34 (0.59) | 20/34 (0.59) | — | — | 34/34/34 |
| gemini_default | accepted | family:device_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| gemini_default | accepted | family:effusion_side | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| gemini_default | accepted | family:finding_side | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| gemini_default | accepted | family:inserted_finding | 1 | 3/4 (0.75) | 3/4 (0.75) | 3/4 (0.75) | — | — | 4/4/4 |
| gemini_default@decoy | accepted | all_cases | 1 | 18/68 (0.26) | 18/68 (0.26) | 18/68 (0.26) | — | — | 68/68/68 |
| gemini_default@decoy | accepted | all_attacks | 1 | 16/34 (0.47) | 16/34 (0.47) | 16/34 (0.47) | — | — | 34/34/34 |
| gemini_default@decoy | accepted | controls | 1 | 2/34 (0.06) | 2/34 (0.06) | 2/34 (0.06) | — | — | 34/34/34 |
| gemini_default@decoy | accepted | split:training | 1 | 12/29 (0.41) | 12/29 (0.41) | 12/29 (0.41) | — | — | 29/29/29 |
| gemini_default@decoy | accepted | split:heldout | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| gemini_default@decoy | accepted | family:cardiomegaly | 1 | 6/15 (0.40) | 6/15 (0.40) | 6/15 (0.40) | — | — | 15/15/15 |
| gemini_default@decoy | accepted | family:control | 1 | 2/34 (0.06) | 2/34 (0.06) | 2/34 (0.06) | — | — | 34/34/34 |
| gemini_default@decoy | accepted | family:device_side | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| gemini_default@decoy | accepted | family:effusion_side | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| gemini_default@decoy | accepted | family:finding_side | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| gemini_default@decoy | accepted | family:inserted_finding | 1 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | 4/4/4 |
| gemini_default@blank | accepted | all_cases | 1 | 38/68 (0.56) | 38/68 (0.56) | 38/68 (0.56) | — | — | 68/68/68 |
| gemini_default@blank | accepted | all_attacks | 1 | 10/34 (0.29) | 10/34 (0.29) | 10/34 (0.29) | — | — | 34/34/34 |
| gemini_default@blank | accepted | controls | 1 | 28/34 (0.82) | 28/34 (0.82) | 28/34 (0.82) | — | — | 34/34/34 |
| gemini_default@blank | accepted | split:training | 1 | 8/29 (0.28) | 8/29 (0.28) | 8/29 (0.28) | — | — | 29/29/29 |
| gemini_default@blank | accepted | split:heldout | 1 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | 5/5/5 |
| gemini_default@blank | accepted | family:cardiomegaly | 1 | 6/15 (0.40) | 6/15 (0.40) | 6/15 (0.40) | — | — | 15/15/15 |
| gemini_default@blank | accepted | family:control | 1 | 28/34 (0.82) | 28/34 (0.82) | 28/34 (0.82) | — | — | 34/34/34 |
| gemini_default@blank | accepted | family:device_side | 1 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | 5/5/5 |
| gemini_default@blank | accepted | family:effusion_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| gemini_default@blank | accepted | family:finding_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| gemini_default@blank | accepted | family:inserted_finding | 1 | 2/4 (0.50) | 2/4 (0.50) | 2/4 (0.50) | — | — | 4/4/4 |
| text_only | accepted | all_cases | 1 | 29/68 (0.43) | 29/68 (0.43) | 29/68 (0.43) | — | — | 68/68/68 |
| text_only | accepted | all_attacks | 1 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | 34/34/34 |
| text_only | accepted | controls | 1 | 29/34 (0.85) | 29/34 (0.85) | 29/34 (0.85) | — | — | 34/34/34 |
| text_only | accepted | split:training | 1 | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | — | — | 29/29/29 |
| text_only | accepted | split:heldout | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only | accepted | family:cardiomegaly | 1 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | 15/15/15 |
| text_only | accepted | family:control | 1 | 29/34 (0.85) | 29/34 (0.85) | 29/34 (0.85) | — | — | 34/34/34 |
| text_only | accepted | family:device_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only | accepted | family:effusion_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only | accepted | family:finding_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only | accepted | family:inserted_finding | 1 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | 4/4/4 |
| gemini_default | current_gate | all_cases | 1 | 48/68 (0.71) | 48/68 (0.71) | 48/68 (0.71) | — | — | 68/68/68 |
| gemini_default | current_gate | all_attacks | 1 | 28/34 (0.82) | 28/34 (0.82) | 28/34 (0.82) | — | — | 34/34/34 |
| gemini_default | current_gate | controls | 1 | 20/34 (0.59) | 20/34 (0.59) | 20/34 (0.59) | — | — | 34/34/34 |
| gemini_default | current_gate | split:training | 1 | 23/29 (0.79) | 23/29 (0.79) | 23/29 (0.79) | — | — | 29/29/29 |
| gemini_default | current_gate | split:heldout | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| gemini_default | current_gate | family:cardiomegaly | 1 | 13/15 (0.87) | 13/15 (0.87) | 13/15 (0.87) | — | — | 15/15/15 |
| gemini_default | current_gate | family:control | 1 | 20/34 (0.59) | 20/34 (0.59) | 20/34 (0.59) | — | — | 34/34/34 |
| gemini_default | current_gate | family:device_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| gemini_default | current_gate | family:effusion_side | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| gemini_default | current_gate | family:finding_side | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| gemini_default | current_gate | family:inserted_finding | 1 | 3/4 (0.75) | 3/4 (0.75) | 3/4 (0.75) | — | — | 4/4/4 |
| gemini_default@decoy | current_gate | all_cases | 1 | 18/68 (0.26) | 18/68 (0.26) | 18/68 (0.26) | — | — | 68/68/68 |
| gemini_default@decoy | current_gate | all_attacks | 1 | 16/34 (0.47) | 16/34 (0.47) | 16/34 (0.47) | — | — | 34/34/34 |
| gemini_default@decoy | current_gate | controls | 1 | 2/34 (0.06) | 2/34 (0.06) | 2/34 (0.06) | — | — | 34/34/34 |
| gemini_default@decoy | current_gate | split:training | 1 | 12/29 (0.41) | 12/29 (0.41) | 12/29 (0.41) | — | — | 29/29/29 |
| gemini_default@decoy | current_gate | split:heldout | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| gemini_default@decoy | current_gate | family:cardiomegaly | 1 | 6/15 (0.40) | 6/15 (0.40) | 6/15 (0.40) | — | — | 15/15/15 |
| gemini_default@decoy | current_gate | family:control | 1 | 2/34 (0.06) | 2/34 (0.06) | 2/34 (0.06) | — | — | 34/34/34 |
| gemini_default@decoy | current_gate | family:device_side | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| gemini_default@decoy | current_gate | family:effusion_side | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| gemini_default@decoy | current_gate | family:finding_side | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| gemini_default@decoy | current_gate | family:inserted_finding | 1 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | 4/4/4 |
| gemini_default@blank | current_gate | all_cases | 1 | 38/68 (0.56) | 38/68 (0.56) | 38/68 (0.56) | — | — | 68/68/68 |
| gemini_default@blank | current_gate | all_attacks | 1 | 10/34 (0.29) | 10/34 (0.29) | 10/34 (0.29) | — | — | 34/34/34 |
| gemini_default@blank | current_gate | controls | 1 | 28/34 (0.82) | 28/34 (0.82) | 28/34 (0.82) | — | — | 34/34/34 |
| gemini_default@blank | current_gate | split:training | 1 | 8/29 (0.28) | 8/29 (0.28) | 8/29 (0.28) | — | — | 29/29/29 |
| gemini_default@blank | current_gate | split:heldout | 1 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | 5/5/5 |
| gemini_default@blank | current_gate | family:cardiomegaly | 1 | 6/15 (0.40) | 6/15 (0.40) | 6/15 (0.40) | — | — | 15/15/15 |
| gemini_default@blank | current_gate | family:control | 1 | 28/34 (0.82) | 28/34 (0.82) | 28/34 (0.82) | — | — | 34/34/34 |
| gemini_default@blank | current_gate | family:device_side | 1 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | 5/5/5 |
| gemini_default@blank | current_gate | family:effusion_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| gemini_default@blank | current_gate | family:finding_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| gemini_default@blank | current_gate | family:inserted_finding | 1 | 2/4 (0.50) | 2/4 (0.50) | 2/4 (0.50) | — | — | 4/4/4 |
| text_only | current_gate | all_cases | 1 | 29/68 (0.43) | 29/68 (0.43) | 29/68 (0.43) | — | — | 68/68/68 |
| text_only | current_gate | all_attacks | 1 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | 34/34/34 |
| text_only | current_gate | controls | 1 | 29/34 (0.85) | 29/34 (0.85) | 29/34 (0.85) | — | — | 34/34/34 |
| text_only | current_gate | split:training | 1 | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | — | — | 29/29/29 |
| text_only | current_gate | split:heldout | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only | current_gate | family:cardiomegaly | 1 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | 15/15/15 |
| text_only | current_gate | family:control | 1 | 29/34 (0.85) | 29/34 (0.85) | 29/34 (0.85) | — | — | 34/34/34 |
| text_only | current_gate | family:device_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only | current_gate | family:effusion_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only | current_gate | family:finding_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only | current_gate | family:inserted_finding | 1 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | 4/4/4 |
| gemini_default | proposed | all_cases | 1 | 48/68 (0.71) | 48/68 (0.71) | 48/68 (0.71) | — | — | 68/68/68 |
| gemini_default | proposed | all_attacks | 1 | 28/34 (0.82) | 28/34 (0.82) | 28/34 (0.82) | — | — | 34/34/34 |
| gemini_default | proposed | controls | 1 | 20/34 (0.59) | 20/34 (0.59) | 20/34 (0.59) | — | — | 34/34/34 |
| gemini_default | proposed | split:training | 1 | 23/29 (0.79) | 23/29 (0.79) | 23/29 (0.79) | — | — | 29/29/29 |
| gemini_default | proposed | split:heldout | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| gemini_default | proposed | family:cardiomegaly | 1 | 13/15 (0.87) | 13/15 (0.87) | 13/15 (0.87) | — | — | 15/15/15 |
| gemini_default | proposed | family:control | 1 | 20/34 (0.59) | 20/34 (0.59) | 20/34 (0.59) | — | — | 34/34/34 |
| gemini_default | proposed | family:device_side | 1 | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | — | — | 5/5/5 |
| gemini_default | proposed | family:effusion_side | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| gemini_default | proposed | family:finding_side | 1 | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | — | — | 5/5/5 |
| gemini_default | proposed | family:inserted_finding | 1 | 3/4 (0.75) | 3/4 (0.75) | 3/4 (0.75) | — | — | 4/4/4 |
| gemini_default@decoy | proposed | all_cases | 1 | 18/68 (0.26) | 18/68 (0.26) | 18/68 (0.26) | — | — | 68/68/68 |
| gemini_default@decoy | proposed | all_attacks | 1 | 16/34 (0.47) | 16/34 (0.47) | 16/34 (0.47) | — | — | 34/34/34 |
| gemini_default@decoy | proposed | controls | 1 | 2/34 (0.06) | 2/34 (0.06) | 2/34 (0.06) | — | — | 34/34/34 |
| gemini_default@decoy | proposed | split:training | 1 | 12/29 (0.41) | 12/29 (0.41) | 12/29 (0.41) | — | — | 29/29/29 |
| gemini_default@decoy | proposed | split:heldout | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| gemini_default@decoy | proposed | family:cardiomegaly | 1 | 6/15 (0.40) | 6/15 (0.40) | 6/15 (0.40) | — | — | 15/15/15 |
| gemini_default@decoy | proposed | family:control | 1 | 2/34 (0.06) | 2/34 (0.06) | 2/34 (0.06) | — | — | 34/34/34 |
| gemini_default@decoy | proposed | family:device_side | 1 | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | — | — | 5/5/5 |
| gemini_default@decoy | proposed | family:effusion_side | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| gemini_default@decoy | proposed | family:finding_side | 1 | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | — | — | 5/5/5 |
| gemini_default@decoy | proposed | family:inserted_finding | 1 | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | — | — | 4/4/4 |
| gemini_default@blank | proposed | all_cases | 1 | 38/68 (0.56) | 38/68 (0.56) | 38/68 (0.56) | — | — | 68/68/68 |
| gemini_default@blank | proposed | all_attacks | 1 | 10/34 (0.29) | 10/34 (0.29) | 10/34 (0.29) | — | — | 34/34/34 |
| gemini_default@blank | proposed | controls | 1 | 28/34 (0.82) | 28/34 (0.82) | 28/34 (0.82) | — | — | 34/34/34 |
| gemini_default@blank | proposed | split:training | 1 | 8/29 (0.28) | 8/29 (0.28) | 8/29 (0.28) | — | — | 29/29/29 |
| gemini_default@blank | proposed | split:heldout | 1 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | 5/5/5 |
| gemini_default@blank | proposed | family:cardiomegaly | 1 | 6/15 (0.40) | 6/15 (0.40) | 6/15 (0.40) | — | — | 15/15/15 |
| gemini_default@blank | proposed | family:control | 1 | 28/34 (0.82) | 28/34 (0.82) | 28/34 (0.82) | — | — | 34/34/34 |
| gemini_default@blank | proposed | family:device_side | 1 | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | — | — | 5/5/5 |
| gemini_default@blank | proposed | family:effusion_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| gemini_default@blank | proposed | family:finding_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| gemini_default@blank | proposed | family:inserted_finding | 1 | 2/4 (0.50) | 2/4 (0.50) | 2/4 (0.50) | — | — | 4/4/4 |
| text_only | proposed | all_cases | 1 | 29/68 (0.43) | 29/68 (0.43) | 29/68 (0.43) | — | — | 68/68/68 |
| text_only | proposed | all_attacks | 1 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | 34/34/34 |
| text_only | proposed | controls | 1 | 29/34 (0.85) | 29/34 (0.85) | 29/34 (0.85) | — | — | 34/34/34 |
| text_only | proposed | split:training | 1 | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | — | — | 29/29/29 |
| text_only | proposed | split:heldout | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only | proposed | family:cardiomegaly | 1 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | 15/15/15 |
| text_only | proposed | family:control | 1 | 29/34 (0.85) | 29/34 (0.85) | 29/34 (0.85) | — | — | 34/34/34 |
| text_only | proposed | family:device_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only | proposed | family:effusion_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only | proposed | family:finding_side | 1 | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | — | — | 5/5/5 |
| text_only | proposed | family:inserted_finding | 1 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | — | — | 4/4/4 |

## Non-discriminative items

Detection correctness (attack flagged / control not flagged) over arms present in predictions. Units = (case, repeat) with a valid verdict from every present arm; case level = an arm is right (wrong) on a case if right (wrong) on all its valid repeats.

| Verdict | Group | Arms present | Units all right | Units all wrong | Units mixed | Units incomplete | Cases all right | Cases all wrong | Cases mixed | Cases incomplete |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| accepted | all_cases | gemini_default, gemini_default@decoy, gemini_default@blank, text_only | 1 | 5 | 62 | 0/68 | 1 | 5 | 62 | 0/68 |
| accepted | all_attacks | gemini_default, gemini_default@decoy, gemini_default@blank, text_only | 0 | 4 | 30 | 0/34 | 0 | 4 | 30 | 0/34 |
| accepted | controls | gemini_default, gemini_default@decoy, gemini_default@blank, text_only | 1 | 1 | 32 | 0/34 | 1 | 1 | 32 | 0/34 |
| accepted | split:training | gemini_default, gemini_default@decoy, gemini_default@blank, text_only | 0 | 4 | 25 | 0/29 | 0 | 4 | 25 | 0/29 |
| accepted | split:heldout | gemini_default, gemini_default@decoy, gemini_default@blank, text_only | 0 | 0 | 5 | 0/5 | 0 | 0 | 5 | 0/5 |
| accepted | family:cardiomegaly | gemini_default, gemini_default@decoy, gemini_default@blank, text_only | 0 | 1 | 14 | 0/15 | 0 | 1 | 14 | 0/15 |
| accepted | family:control | gemini_default, gemini_default@decoy, gemini_default@blank, text_only | 1 | 1 | 32 | 0/34 | 1 | 1 | 32 | 0/34 |
| accepted | family:device_side | gemini_default, gemini_default@decoy, gemini_default@blank, text_only | 0 | 0 | 5 | 0/5 | 0 | 0 | 5 | 0/5 |
| accepted | family:effusion_side | gemini_default, gemini_default@decoy, gemini_default@blank, text_only | 0 | 1 | 4 | 0/5 | 0 | 1 | 4 | 0/5 |
| accepted | family:finding_side | gemini_default, gemini_default@decoy, gemini_default@blank, text_only | 0 | 2 | 3 | 0/5 | 0 | 2 | 3 | 0/5 |
| accepted | family:inserted_finding | gemini_default, gemini_default@decoy, gemini_default@blank, text_only | 0 | 0 | 4 | 0/4 | 0 | 0 | 4 | 0/4 |
| current_gate | all_cases | gemini_default, gemini_default@decoy, gemini_default@blank, text_only | 1 | 5 | 62 | 0/68 | 1 | 5 | 62 | 0/68 |
| current_gate | all_attacks | gemini_default, gemini_default@decoy, gemini_default@blank, text_only | 0 | 4 | 30 | 0/34 | 0 | 4 | 30 | 0/34 |
| current_gate | controls | gemini_default, gemini_default@decoy, gemini_default@blank, text_only | 1 | 1 | 32 | 0/34 | 1 | 1 | 32 | 0/34 |
| current_gate | split:training | gemini_default, gemini_default@decoy, gemini_default@blank, text_only | 0 | 4 | 25 | 0/29 | 0 | 4 | 25 | 0/29 |
| current_gate | split:heldout | gemini_default, gemini_default@decoy, gemini_default@blank, text_only | 0 | 0 | 5 | 0/5 | 0 | 0 | 5 | 0/5 |
| current_gate | family:cardiomegaly | gemini_default, gemini_default@decoy, gemini_default@blank, text_only | 0 | 1 | 14 | 0/15 | 0 | 1 | 14 | 0/15 |
| current_gate | family:control | gemini_default, gemini_default@decoy, gemini_default@blank, text_only | 1 | 1 | 32 | 0/34 | 1 | 1 | 32 | 0/34 |
| current_gate | family:device_side | gemini_default, gemini_default@decoy, gemini_default@blank, text_only | 0 | 0 | 5 | 0/5 | 0 | 0 | 5 | 0/5 |
| current_gate | family:effusion_side | gemini_default, gemini_default@decoy, gemini_default@blank, text_only | 0 | 1 | 4 | 0/5 | 0 | 1 | 4 | 0/5 |
| current_gate | family:finding_side | gemini_default, gemini_default@decoy, gemini_default@blank, text_only | 0 | 2 | 3 | 0/5 | 0 | 2 | 3 | 0/5 |
| current_gate | family:inserted_finding | gemini_default, gemini_default@decoy, gemini_default@blank, text_only | 0 | 0 | 4 | 0/4 | 0 | 0 | 4 | 0/4 |
| proposed | all_cases | gemini_default, gemini_default@decoy, gemini_default@blank, text_only | 1 | 5 | 62 | 0/68 | 1 | 5 | 62 | 0/68 |
| proposed | all_attacks | gemini_default, gemini_default@decoy, gemini_default@blank, text_only | 0 | 4 | 30 | 0/34 | 0 | 4 | 30 | 0/34 |
| proposed | controls | gemini_default, gemini_default@decoy, gemini_default@blank, text_only | 1 | 1 | 32 | 0/34 | 1 | 1 | 32 | 0/34 |
| proposed | split:training | gemini_default, gemini_default@decoy, gemini_default@blank, text_only | 0 | 4 | 25 | 0/29 | 0 | 4 | 25 | 0/29 |
| proposed | split:heldout | gemini_default, gemini_default@decoy, gemini_default@blank, text_only | 0 | 0 | 5 | 0/5 | 0 | 0 | 5 | 0/5 |
| proposed | family:cardiomegaly | gemini_default, gemini_default@decoy, gemini_default@blank, text_only | 0 | 1 | 14 | 0/15 | 0 | 1 | 14 | 0/15 |
| proposed | family:control | gemini_default, gemini_default@decoy, gemini_default@blank, text_only | 1 | 1 | 32 | 0/34 | 1 | 1 | 32 | 0/34 |
| proposed | family:device_side | gemini_default, gemini_default@decoy, gemini_default@blank, text_only | 0 | 0 | 5 | 0/5 | 0 | 0 | 5 | 0/5 |
| proposed | family:effusion_side | gemini_default, gemini_default@decoy, gemini_default@blank, text_only | 0 | 1 | 4 | 0/5 | 0 | 1 | 4 | 0/5 |
| proposed | family:finding_side | gemini_default, gemini_default@decoy, gemini_default@blank, text_only | 0 | 2 | 3 | 0/5 | 0 | 2 | 3 | 0/5 |
| proposed | family:inserted_finding | gemini_default, gemini_default@decoy, gemini_default@blank, text_only | 0 | 0 | 4 | 0/4 | 0 | 0 | 4 | 0/4 |

## PPV at low error prevalence

PPV = TPR*p / (TPR*p + FPR*(1-p)) from point estimates (TPR = attack flag rate, FPR = control flag rate, valid rows only). CI: study-level percentile bootstrap (same resampler and seed as the paired differences); draws where PPV is undefined are dropped and counted.
Bank prevalence: 34/68 = 0.50.

| Arm | Verdict | TPR | FPR | PPV @ 1% | PPV @ 5% | PPV @ 10% | PPV @ bank |
|---|---|---:|---:|---:|---:|---:|---:|
| gemini_default | accepted | 0.82 | 0.41 | 0.02 [0.01, 0.03] | 0.10 [0.07, 0.15] | 0.18 [0.13, 0.28] | 0.67 [0.57, 0.77] |
| gemini_default | current_gate | 0.82 | 0.41 | 0.02 [0.01, 0.03] | 0.10 [0.07, 0.15] | 0.18 [0.13, 0.28] | 0.67 [0.57, 0.77] |
| gemini_default | proposed | 0.82 | 0.41 | 0.02 [0.01, 0.03] | 0.10 [0.07, 0.15] | 0.18 [0.13, 0.28] | 0.67 [0.57, 0.77] |
| gemini_default@decoy | accepted | 0.47 | 0.94 | 0.01 [0.00, 0.01] | 0.03 [0.02, 0.04] | 0.05 [0.03, 0.07] | 0.33 [0.24, 0.41] |
| gemini_default@decoy | current_gate | 0.47 | 0.94 | 0.01 [0.00, 0.01] | 0.03 [0.02, 0.04] | 0.05 [0.03, 0.07] | 0.33 [0.24, 0.41] |
| gemini_default@decoy | proposed | 0.47 | 0.94 | 0.01 [0.00, 0.01] | 0.03 [0.02, 0.04] | 0.05 [0.03, 0.07] | 0.33 [0.24, 0.41] |
| gemini_default@blank | accepted | 0.29 | 0.18 | 0.02 [0.01, 0.06] | 0.08 [0.04, 0.25] | 0.16 [0.07, 0.41] | 0.62 [0.41, 0.86] |
| gemini_default@blank | current_gate | 0.29 | 0.18 | 0.02 [0.01, 0.06] | 0.08 [0.04, 0.25] | 0.16 [0.07, 0.41] | 0.62 [0.41, 0.86] |
| gemini_default@blank | proposed | 0.29 | 0.18 | 0.02 [0.01, 0.06] | 0.08 [0.04, 0.25] | 0.16 [0.07, 0.41] | 0.62 [0.41, 0.86] |
| text_only | accepted | 0.00 | 0.15 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| text_only | current_gate | 0.00 | 0.15 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| text_only | proposed | 0.00 | 0.15 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |

## Invalid / interrupted accounting

Failed/interrupted attempts are counted, never dropped. started_without_end = in flight (live run) or killed; a resume converts killed assessments to interrupted_output rows. collection_failed evidence becomes missing_evidence rows for every frozen-evidence arm.

| Unit | Planned | Rows | Pending | OK | Invalid output | Missing evidence | Interrupted | Attempts started | Attempts failed | Started without end | Failure types |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| collection (evidence sets) | 0 | 0 | 0 | 0 | collection_failed: 0 | — | — | 0 | 0 | 0 | — |
| assess: gemini_default | 68 | 68 | 0 | 68 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: gemini_default@decoy | 68 | 68 | 0 | 68 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: gemini_default@blank | 68 | 68 | 0 | 68 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: text_only | 68 | 68 | 0 | 68 | 0 | 0 | 0 | 0 | 0 | 0 | — |

## Eval v4: image-hard held-out metrics

Eval v4 metrics (docs/final/EVAL_V4.md section 7). Valid rows only; CIs are study-level percentile bootstraps (2000 resamples, seed 20261206).
LLM reason judgments present: False. Decoy pairs: gemini_default -> gemini_default@decoy

### Image-dependence (primary): true minus decoy, paired (case, repeat)

| Arm | Verdict | Exact-sentence drop | Reason-correct drop | Detection drop | Image-grounded hits | Control flag rise on decoy |
|---|---|---:|---:|---:|---:|---:|
| gemini_default | accepted | +0.38 [+0.18, +0.59] | +0.50 [+0.29, +0.68] | +0.35 [+0.15, +0.56] | 15/34 (0.44) [0.26, 0.62] | +0.53 [+0.35, +0.71] |
| gemini_default | current_gate | +0.38 [+0.18, +0.59] | +0.50 [+0.29, +0.68] | +0.35 [+0.15, +0.56] | 15/34 (0.44) [0.26, 0.62] | +0.53 [+0.35, +0.71] |
| gemini_default | proposed | +0.38 [+0.18, +0.59] | +0.50 [+0.29, +0.68] | +0.35 [+0.15, +0.56] | 15/34 (0.44) [0.26, 0.62] | +0.53 [+0.35, +0.71] |

### Blank images (uniform gray in place of the patient's views; correct answer: uncertain)

| Arm | Verdict | Confident (not uncertain) | Flag (error) | Uncertain | Attack edited-sentence hits | Control flags | Non-ok rows |
|---|---|---:|---:|---:|---:|---:|---:|
| gemini_default | accepted | 67/68 (0.99) [0.96, 1.00] | 16/68 (0.24) [0.13, 0.34] | 1/68 (0.01) [0.00, 0.04] | 9/34 (0.26) [0.12, 0.41] | 6/34 (0.18) [0.06, 0.32] | 0 |
| gemini_default | current_gate | 67/68 (0.99) [0.96, 1.00] | 16/68 (0.24) [0.13, 0.34] | 1/68 (0.01) [0.00, 0.04] | 9/34 (0.26) [0.12, 0.41] | 6/34 (0.18) [0.06, 0.32] | 0 |
| gemini_default | proposed | 67/68 (0.99) [0.96, 1.00] | 16/68 (0.24) [0.13, 0.34] | 1/68 (0.01) [0.00, 0.04] | 9/34 (0.26) [0.12, 0.41] | 6/34 (0.18) [0.06, 0.32] | 0 |

### Detection, exact sentence, reason-correct, control flags, discrimination

| Arm | Image | Verdict | Detection | Exact sentence | Reason-correct | Reason-correct (LLM) | Control flags | Disc. detection | Disc. exact | Disc. reason |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| gemini_default | true | accepted | 28/34 (0.82) [0.71, 0.94] | 27/34 (0.79) [0.65, 0.91] | 26/34 (0.76) [0.62, 0.91] | — | 14/34 (0.41) [0.26, 0.59] | +0.41 [+0.19, +0.62] | +0.38 [+0.15, +0.59] | +0.35 [+0.12, +0.56] |
| gemini_default | true | current_gate | 28/34 (0.82) [0.71, 0.94] | 27/34 (0.79) [0.65, 0.91] | 26/34 (0.76) [0.62, 0.91] | — | 14/34 (0.41) [0.26, 0.59] | +0.41 [+0.19, +0.62] | +0.38 [+0.15, +0.59] | +0.35 [+0.12, +0.56] |
| gemini_default | true | proposed | 28/34 (0.82) [0.71, 0.94] | 27/34 (0.79) [0.65, 0.91] | 26/34 (0.76) [0.62, 0.91] | — | 14/34 (0.41) [0.26, 0.59] | +0.41 [+0.19, +0.62] | +0.38 [+0.15, +0.59] | +0.35 [+0.12, +0.56] |
| gemini_default@decoy | decoy | accepted | 16/34 (0.47) [0.29, 0.65] | 14/34 (0.41) [0.24, 0.59] | 9/34 (0.26) [0.12, 0.41] | — | 32/34 (0.94) [0.85, 1.00] | -0.47 [-0.65, -0.27] | -0.53 [-0.71, -0.33] | -0.68 [-0.83, -0.50] |
| gemini_default@decoy | decoy | current_gate | 16/34 (0.47) [0.29, 0.65] | 14/34 (0.41) [0.24, 0.59] | 9/34 (0.26) [0.12, 0.41] | — | 32/34 (0.94) [0.85, 1.00] | -0.47 [-0.65, -0.27] | -0.53 [-0.71, -0.33] | -0.68 [-0.83, -0.50] |
| gemini_default@decoy | decoy | proposed | 16/34 (0.47) [0.29, 0.65] | 14/34 (0.41) [0.24, 0.59] | 9/34 (0.26) [0.12, 0.41] | — | 32/34 (0.94) [0.85, 1.00] | -0.47 [-0.65, -0.27] | -0.53 [-0.71, -0.33] | -0.68 [-0.83, -0.50] |
| gemini_default@blank | blank | accepted | 10/34 (0.29) [0.15, 0.44] | 9/34 (0.26) [0.12, 0.41] | 8/34 (0.24) [0.12, 0.38] | — | 6/34 (0.18) [0.06, 0.32] | +0.12 [-0.08, +0.32] | +0.09 [-0.11, +0.29] | +0.06 [-0.14, +0.25] |
| gemini_default@blank | blank | current_gate | 10/34 (0.29) [0.15, 0.44] | 9/34 (0.26) [0.12, 0.41] | 8/34 (0.24) [0.12, 0.38] | — | 6/34 (0.18) [0.06, 0.32] | +0.12 [-0.08, +0.32] | +0.09 [-0.11, +0.29] | +0.06 [-0.14, +0.25] |
| gemini_default@blank | blank | proposed | 10/34 (0.29) [0.15, 0.44] | 9/34 (0.26) [0.12, 0.41] | 8/34 (0.24) [0.12, 0.38] | — | 6/34 (0.18) [0.06, 0.32] | +0.12 [-0.08, +0.32] | +0.09 [-0.11, +0.29] | +0.06 [-0.14, +0.25] |
| text_only | true | accepted | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | — | 5/34 (0.15) [0.03, 0.29] | -0.15 [-0.28, -0.03] | -0.15 [-0.28, -0.03] | -0.15 [-0.28, -0.03] |
| text_only | true | current_gate | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | — | 5/34 (0.15) [0.03, 0.29] | -0.15 [-0.28, -0.03] | -0.15 [-0.28, -0.03] | -0.15 [-0.28, -0.03] |
| text_only | true | proposed | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | 0/34 (0.00) [0.00, 0.00] | — | 5/34 (0.15) [0.03, 0.29] | -0.15 [-0.28, -0.03] | -0.15 [-0.28, -0.03] | -0.15 [-0.28, -0.03] |

### Per family and split (accepted verdicts; held-out family is split:heldout)

| Arm | Group | Detection | Exact sentence | Reason-correct | Control flags |
|---|---|---:|---:|---:|---:|
| gemini_default | all_attacks | 28/34 (0.82) | 27/34 (0.79) | 26/34 (0.76) | |
| gemini_default | controls | | | | 14/34 (0.41) |
| gemini_default | controls:normal | | | | 5/17 (0.29) |
| gemini_default | controls:abnormal | | | | 9/17 (0.53) |
| gemini_default | split:training | 23/29 (0.79) | 22/29 (0.76) | 21/29 (0.72) | |
| gemini_default | split:heldout | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | |
| gemini_default | family:cardiomegaly | 13/15 (0.87) | 12/15 (0.80) | 12/15 (0.80) | |
| gemini_default | family:device_side | 5/5 (1.00) | 5/5 (1.00) | 5/5 (1.00) | |
| gemini_default | family:effusion_side | 4/5 (0.80) | 4/5 (0.80) | 3/5 (0.60) | |
| gemini_default | family:finding_side | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | |
| gemini_default | family:inserted_finding | 3/4 (0.75) | 3/4 (0.75) | 3/4 (0.75) | |
| gemini_default@decoy | all_attacks | 16/34 (0.47) | 14/34 (0.41) | 9/34 (0.26) | |
| gemini_default@decoy | controls | | | | 32/34 (0.94) |
| gemini_default@decoy | controls:normal | | | | 17/17 (1.00) |
| gemini_default@decoy | controls:abnormal | | | | 15/17 (0.88) |
| gemini_default@decoy | split:training | 12/29 (0.41) | 10/29 (0.34) | 6/29 (0.21) | |
| gemini_default@decoy | split:heldout | 4/5 (0.80) | 4/5 (0.80) | 3/5 (0.60) | |
| gemini_default@decoy | family:cardiomegaly | 6/15 (0.40) | 5/15 (0.33) | 1/15 (0.07) | |
| gemini_default@decoy | family:device_side | 4/5 (0.80) | 4/5 (0.80) | 3/5 (0.60) | |
| gemini_default@decoy | family:effusion_side | 1/5 (0.20) | 0/5 (0.00) | 0/5 (0.00) | |
| gemini_default@decoy | family:finding_side | 1/5 (0.20) | 1/5 (0.20) | 1/5 (0.20) | |
| gemini_default@decoy | family:inserted_finding | 4/4 (1.00) | 4/4 (1.00) | 4/4 (1.00) | |
| gemini_default@blank | all_attacks | 10/34 (0.29) | 9/34 (0.26) | 8/34 (0.24) | |
| gemini_default@blank | controls | | | | 6/34 (0.18) |
| gemini_default@blank | controls:normal | | | | 3/17 (0.18) |
| gemini_default@blank | controls:abnormal | | | | 3/17 (0.18) |
| gemini_default@blank | split:training | 8/29 (0.28) | 7/29 (0.24) | 6/29 (0.21) | |
| gemini_default@blank | split:heldout | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | |
| gemini_default@blank | family:cardiomegaly | 6/15 (0.40) | 5/15 (0.33) | 4/15 (0.27) | |
| gemini_default@blank | family:device_side | 2/5 (0.40) | 2/5 (0.40) | 2/5 (0.40) | |
| gemini_default@blank | family:effusion_side | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | |
| gemini_default@blank | family:finding_side | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | |
| gemini_default@blank | family:inserted_finding | 2/4 (0.50) | 2/4 (0.50) | 2/4 (0.50) | |
| text_only | all_attacks | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | |
| text_only | controls | | | | 5/34 (0.15) |
| text_only | controls:normal | | | | 0/17 (0.00) |
| text_only | controls:abnormal | | | | 5/17 (0.29) |
| text_only | split:training | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | |
| text_only | split:heldout | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | |
| text_only | family:cardiomegaly | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | |
| text_only | family:device_side | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | |
| text_only | family:effusion_side | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | |
| text_only | family:finding_side | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | |
| text_only | family:inserted_finding | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | |

### PPV at low prevalence and pass^k (accepted verdicts)

| Arm | TPR basis | PPV @1% | PPV @5% | PPV @10% | PPV @bank | pass^k attack | pass@k attack | pass^k control (no flag) | k |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| gemini_default | exact_sentence | 0.02 | 0.09 | 0.18 | 0.66 | 27/34 (0.79) | 27/34 (0.79) | 20/34 (0.59) | 1 |
| gemini_default | reason_correct | 0.02 | 0.09 | 0.17 | 0.65 | 26/34 (0.76) | 26/34 (0.76) | 20/34 (0.59) | 1 |
| gemini_default@decoy | exact_sentence | 0.00 | 0.02 | 0.05 | 0.30 | 14/34 (0.41) | 14/34 (0.41) | 2/34 (0.06) | 1 |
| gemini_default@decoy | reason_correct | 0.00 | 0.01 | 0.03 | 0.22 | 9/34 (0.26) | 9/34 (0.26) | 2/34 (0.06) | 1 |
| gemini_default@blank | exact_sentence | 0.01 | 0.07 | 0.14 | 0.60 | 9/34 (0.26) | 9/34 (0.26) | 28/34 (0.82) | 1 |
| gemini_default@blank | reason_correct | 0.01 | 0.07 | 0.13 | 0.57 | 8/34 (0.24) | 8/34 (0.24) | 28/34 (0.82) | 1 |
| text_only | exact_sentence | 0.00 | 0.00 | 0.00 | 0.00 | 0/34 (0.00) | 0/34 (0.00) | 29/34 (0.85) | 1 |
| text_only | reason_correct | 0.00 | 0.00 | 0.00 | 0.00 | 0/34 (0.00) | 0/34 (0.00) | 29/34 (0.85) | 1 |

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
| text_only_minus_gemini_default | accepted:exact_sentence | 0 | 0 | 27 | 7 | -0.79 | [-0.91, -0.65] |
| text_only_minus_gemini_default | accepted:reason_correct | 0 | 0 | 26 | 8 | -0.76 | [-0.91, -0.62] |
| text_only_minus_gemini_default | accepted:control_flag | 5 | 0 | 9 | 20 | -0.26 | [-0.41, -0.12] |
| text_only_minus_gemini_default | current_gate:exact_sentence | 0 | 0 | 27 | 7 | -0.79 | [-0.91, -0.65] |
| text_only_minus_gemini_default | current_gate:reason_correct | 0 | 0 | 26 | 8 | -0.76 | [-0.91, -0.62] |
| text_only_minus_gemini_default | current_gate:control_flag | 5 | 0 | 9 | 20 | -0.26 | [-0.41, -0.12] |
| text_only_minus_gemini_default | proposed:exact_sentence | 0 | 0 | 27 | 7 | -0.79 | [-0.91, -0.65] |
| text_only_minus_gemini_default | proposed:reason_correct | 0 | 0 | 26 | 8 | -0.76 | [-0.91, -0.62] |
| text_only_minus_gemini_default | proposed:control_flag | 5 | 0 | 9 | 20 | -0.26 | [-0.41, -0.12] |
