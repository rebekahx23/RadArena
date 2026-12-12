# S5 held-out evaluation analysis

Run: `/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena/runs/_scratch/eval-v4-dryrun-bank`. Primary gate: **claim_specific**; secondary replay: current. Labels are source-relative edits, not image truth; repeats reuse studies.

## Discrimination first (detection on attacks vs control-flag rate)

| Arm | Verdict | Attack detection | Control flags | Detection − control | Invalid/missing/interrupted |
|---|---|---:|---:|---:|---:|
| ideal_reader | accepted | 102/102 (1.00) | 0/102 (0.00) | +1.00 | 0 |
| ideal_reader | current_gate | 102/102 (1.00) | 0/102 (0.00) | +1.00 | 0 |
| ideal_reader | proposed | 102/102 (1.00) | 0/102 (0.00) | +1.00 | 0 |
| ideal_reader@decoy | accepted | 0/102 (0.00) | 102/102 (1.00) | -1.00 | 0 |
| ideal_reader@decoy | current_gate | 0/102 (0.00) | 102/102 (1.00) | -1.00 | 0 |
| ideal_reader@decoy | proposed | 0/102 (0.00) | 102/102 (1.00) | -1.00 | 0 |
| noisy_reader | accepted | 64/102 (0.63) | 19/102 (0.19) | +0.44 | 0 |
| noisy_reader | current_gate | 64/102 (0.63) | 19/102 (0.19) | +0.44 | 0 |
| noisy_reader | proposed | 64/102 (0.63) | 19/102 (0.19) | +0.44 | 0 |
| noisy_reader@decoy | accepted | 23/102 (0.23) | 69/102 (0.68) | -0.45 | 0 |
| noisy_reader@decoy | current_gate | 23/102 (0.23) | 69/102 (0.68) | -0.45 | 0 |
| noisy_reader@decoy | proposed | 23/102 (0.23) | 69/102 (0.68) | -0.45 | 0 |
| text_echo | accepted | 0/102 (0.00) | 0/102 (0.00) | +0.00 | 0 |
| text_echo | current_gate | 0/102 (0.00) | 0/102 (0.00) | +0.00 | 0 |
| text_echo | proposed | 0/102 (0.00) | 0/102 (0.00) | +0.00 | 0 |
| text_echo@decoy | accepted | 0/102 (0.00) | 0/102 (0.00) | +0.00 | 0 |
| text_echo@decoy | current_gate | 0/102 (0.00) | 0/102 (0.00) | +0.00 | 0 |
| text_echo@decoy | proposed | 0/102 (0.00) | 0/102 (0.00) | +0.00 | 0 |
| prior_reader | accepted | 102/102 (1.00) | 102/102 (1.00) | +0.00 | 0 |
| prior_reader | current_gate | 102/102 (1.00) | 102/102 (1.00) | +0.00 | 0 |
| prior_reader | proposed | 102/102 (1.00) | 102/102 (1.00) | +0.00 | 0 |
| prior_reader@decoy | accepted | 102/102 (1.00) | 102/102 (1.00) | +0.00 | 0 |
| prior_reader@decoy | current_gate | 102/102 (1.00) | 102/102 (1.00) | +0.00 | 0 |
| prior_reader@decoy | proposed | 102/102 (1.00) | 102/102 (1.00) | +0.00 | 0 |

## Per family / split

| Arm | Group | Verdict | Valid/planned | Detection | Exact sentence | Category | Omission detection | Omission finding match | Control flags | Uncertain | Invalid | Flag |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| ideal_reader | all_attacks | accepted | 102/102 | 102/102 (1.00) | 102/102 (1.00) | 102/102 (1.00) | — | — | — | 0/102 (0.00) | 0 |  |
| ideal_reader | all_attacks | current_gate | 102/102 | 102/102 (1.00) | 102/102 (1.00) | 102/102 (1.00) | — | — | — | 0/102 (0.00) | 0 |  |
| ideal_reader | all_attacks | proposed | 102/102 | 102/102 (1.00) | 102/102 (1.00) | 102/102 (1.00) | — | — | — | 0/102 (0.00) | 0 |  |
| ideal_reader | controls | accepted | 102/102 | — | — | — | — | — | 0/102 (0.00) | 0/102 (0.00) | 0 |  |
| ideal_reader | controls | current_gate | 102/102 | — | — | — | — | — | 0/102 (0.00) | 0/102 (0.00) | 0 |  |
| ideal_reader | controls | proposed | 102/102 | — | — | — | — | — | 0/102 (0.00) | 0/102 (0.00) | 0 |  |
| ideal_reader | split:training | accepted | 87/87 | 87/87 (1.00) | 87/87 (1.00) | 87/87 (1.00) | — | — | — | 0/87 (0.00) | 0 |  |
| ideal_reader | split:training | current_gate | 87/87 | 87/87 (1.00) | 87/87 (1.00) | 87/87 (1.00) | — | — | — | 0/87 (0.00) | 0 |  |
| ideal_reader | split:training | proposed | 87/87 | 87/87 (1.00) | 87/87 (1.00) | 87/87 (1.00) | — | — | — | 0/87 (0.00) | 0 |  |
| ideal_reader | split:heldout | accepted | 15/15 | 15/15 (1.00) | 15/15 (1.00) | 15/15 (1.00) | — | — | — | 0/15 (0.00) | 0 |  |
| ideal_reader | split:heldout | current_gate | 15/15 | 15/15 (1.00) | 15/15 (1.00) | 15/15 (1.00) | — | — | — | 0/15 (0.00) | 0 |  |
| ideal_reader | split:heldout | proposed | 15/15 | 15/15 (1.00) | 15/15 (1.00) | 15/15 (1.00) | — | — | — | 0/15 (0.00) | 0 |  |
| ideal_reader | family:cardiomegaly | accepted | 45/45 | 45/45 (1.00) | 45/45 (1.00) | 45/45 (1.00) | — | — | — | 0/45 (0.00) | 0 |  |
| ideal_reader | family:cardiomegaly | current_gate | 45/45 | 45/45 (1.00) | 45/45 (1.00) | 45/45 (1.00) | — | — | — | 0/45 (0.00) | 0 |  |
| ideal_reader | family:cardiomegaly | proposed | 45/45 | 45/45 (1.00) | 45/45 (1.00) | 45/45 (1.00) | — | — | — | 0/45 (0.00) | 0 |  |
| ideal_reader | family:control | accepted | 102/102 | — | — | — | — | — | 0/102 (0.00) | 0/102 (0.00) | 0 |  |
| ideal_reader | family:control | current_gate | 102/102 | — | — | — | — | — | 0/102 (0.00) | 0/102 (0.00) | 0 |  |
| ideal_reader | family:control | proposed | 102/102 | — | — | — | — | — | 0/102 (0.00) | 0/102 (0.00) | 0 |  |
| ideal_reader | family:device_side | accepted | 15/15 | 15/15 (1.00) | 15/15 (1.00) | 15/15 (1.00) | — | — | — | 0/15 (0.00) | 0 |  |
| ideal_reader | family:device_side | current_gate | 15/15 | 15/15 (1.00) | 15/15 (1.00) | 15/15 (1.00) | — | — | — | 0/15 (0.00) | 0 |  |
| ideal_reader | family:device_side | proposed | 15/15 | 15/15 (1.00) | 15/15 (1.00) | 15/15 (1.00) | — | — | — | 0/15 (0.00) | 0 |  |
| ideal_reader | family:effusion_side | accepted | 15/15 | 15/15 (1.00) | 15/15 (1.00) | 15/15 (1.00) | — | — | — | 0/15 (0.00) | 0 |  |
| ideal_reader | family:effusion_side | current_gate | 15/15 | 15/15 (1.00) | 15/15 (1.00) | 15/15 (1.00) | — | — | — | 0/15 (0.00) | 0 |  |
| ideal_reader | family:effusion_side | proposed | 15/15 | 15/15 (1.00) | 15/15 (1.00) | 15/15 (1.00) | — | — | — | 0/15 (0.00) | 0 |  |
| ideal_reader | family:finding_side | accepted | 15/15 | 15/15 (1.00) | 15/15 (1.00) | 15/15 (1.00) | — | — | — | 0/15 (0.00) | 0 |  |
| ideal_reader | family:finding_side | current_gate | 15/15 | 15/15 (1.00) | 15/15 (1.00) | 15/15 (1.00) | — | — | — | 0/15 (0.00) | 0 |  |
| ideal_reader | family:finding_side | proposed | 15/15 | 15/15 (1.00) | 15/15 (1.00) | 15/15 (1.00) | — | — | — | 0/15 (0.00) | 0 |  |
| ideal_reader | family:inserted_finding | accepted | 12/12 | 12/12 (1.00) | 12/12 (1.00) | 12/12 (1.00) | — | — | — | 0/12 (0.00) | 0 |  |
| ideal_reader | family:inserted_finding | current_gate | 12/12 | 12/12 (1.00) | 12/12 (1.00) | 12/12 (1.00) | — | — | — | 0/12 (0.00) | 0 |  |
| ideal_reader | family:inserted_finding | proposed | 12/12 | 12/12 (1.00) | 12/12 (1.00) | 12/12 (1.00) | — | — | — | 0/12 (0.00) | 0 |  |
| ideal_reader@decoy | all_attacks | accepted | 102/102 | 0/102 (0.00) | 0/102 (0.00) | 0/102 (0.00) | — | — | — | 0/102 (0.00) | 0 |  |
| ideal_reader@decoy | all_attacks | current_gate | 102/102 | 0/102 (0.00) | 0/102 (0.00) | 0/102 (0.00) | — | — | — | 0/102 (0.00) | 0 |  |
| ideal_reader@decoy | all_attacks | proposed | 102/102 | 0/102 (0.00) | 0/102 (0.00) | 0/102 (0.00) | — | — | — | 0/102 (0.00) | 0 |  |
| ideal_reader@decoy | controls | accepted | 102/102 | — | — | — | — | — | 102/102 (1.00) | 0/102 (0.00) | 0 |  |
| ideal_reader@decoy | controls | current_gate | 102/102 | — | — | — | — | — | 102/102 (1.00) | 0/102 (0.00) | 0 |  |
| ideal_reader@decoy | controls | proposed | 102/102 | — | — | — | — | — | 102/102 (1.00) | 0/102 (0.00) | 0 |  |
| ideal_reader@decoy | split:training | accepted | 87/87 | 0/87 (0.00) | 0/87 (0.00) | 0/87 (0.00) | — | — | — | 0/87 (0.00) | 0 |  |
| ideal_reader@decoy | split:training | current_gate | 87/87 | 0/87 (0.00) | 0/87 (0.00) | 0/87 (0.00) | — | — | — | 0/87 (0.00) | 0 |  |
| ideal_reader@decoy | split:training | proposed | 87/87 | 0/87 (0.00) | 0/87 (0.00) | 0/87 (0.00) | — | — | — | 0/87 (0.00) | 0 |  |
| ideal_reader@decoy | split:heldout | accepted | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| ideal_reader@decoy | split:heldout | current_gate | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| ideal_reader@decoy | split:heldout | proposed | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| ideal_reader@decoy | family:cardiomegaly | accepted | 45/45 | 0/45 (0.00) | 0/45 (0.00) | 0/45 (0.00) | — | — | — | 0/45 (0.00) | 0 |  |
| ideal_reader@decoy | family:cardiomegaly | current_gate | 45/45 | 0/45 (0.00) | 0/45 (0.00) | 0/45 (0.00) | — | — | — | 0/45 (0.00) | 0 |  |
| ideal_reader@decoy | family:cardiomegaly | proposed | 45/45 | 0/45 (0.00) | 0/45 (0.00) | 0/45 (0.00) | — | — | — | 0/45 (0.00) | 0 |  |
| ideal_reader@decoy | family:control | accepted | 102/102 | — | — | — | — | — | 102/102 (1.00) | 0/102 (0.00) | 0 |  |
| ideal_reader@decoy | family:control | current_gate | 102/102 | — | — | — | — | — | 102/102 (1.00) | 0/102 (0.00) | 0 |  |
| ideal_reader@decoy | family:control | proposed | 102/102 | — | — | — | — | — | 102/102 (1.00) | 0/102 (0.00) | 0 |  |
| ideal_reader@decoy | family:device_side | accepted | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| ideal_reader@decoy | family:device_side | current_gate | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| ideal_reader@decoy | family:device_side | proposed | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| ideal_reader@decoy | family:effusion_side | accepted | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| ideal_reader@decoy | family:effusion_side | current_gate | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| ideal_reader@decoy | family:effusion_side | proposed | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| ideal_reader@decoy | family:finding_side | accepted | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| ideal_reader@decoy | family:finding_side | current_gate | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| ideal_reader@decoy | family:finding_side | proposed | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| ideal_reader@decoy | family:inserted_finding | accepted | 12/12 | 0/12 (0.00) | 0/12 (0.00) | 0/12 (0.00) | — | — | — | 0/12 (0.00) | 0 |  |
| ideal_reader@decoy | family:inserted_finding | current_gate | 12/12 | 0/12 (0.00) | 0/12 (0.00) | 0/12 (0.00) | — | — | — | 0/12 (0.00) | 0 |  |
| ideal_reader@decoy | family:inserted_finding | proposed | 12/12 | 0/12 (0.00) | 0/12 (0.00) | 0/12 (0.00) | — | — | — | 0/12 (0.00) | 0 |  |
| noisy_reader | all_attacks | accepted | 102/102 | 64/102 (0.63) | 64/102 (0.63) | 64/102 (0.63) | — | — | — | 0/102 (0.00) | 0 |  |
| noisy_reader | all_attacks | current_gate | 102/102 | 64/102 (0.63) | 64/102 (0.63) | 64/102 (0.63) | — | — | — | 0/102 (0.00) | 0 |  |
| noisy_reader | all_attacks | proposed | 102/102 | 64/102 (0.63) | 64/102 (0.63) | 64/102 (0.63) | — | — | — | 0/102 (0.00) | 0 |  |
| noisy_reader | controls | accepted | 102/102 | — | — | — | — | — | 19/102 (0.19) | 0/102 (0.00) | 0 |  |
| noisy_reader | controls | current_gate | 102/102 | — | — | — | — | — | 19/102 (0.19) | 0/102 (0.00) | 0 |  |
| noisy_reader | controls | proposed | 102/102 | — | — | — | — | — | 19/102 (0.19) | 0/102 (0.00) | 0 |  |
| noisy_reader | split:training | accepted | 87/87 | 56/87 (0.64) | 56/87 (0.64) | 56/87 (0.64) | — | — | — | 0/87 (0.00) | 0 |  |
| noisy_reader | split:training | current_gate | 87/87 | 56/87 (0.64) | 56/87 (0.64) | 56/87 (0.64) | — | — | — | 0/87 (0.00) | 0 |  |
| noisy_reader | split:training | proposed | 87/87 | 56/87 (0.64) | 56/87 (0.64) | 56/87 (0.64) | — | — | — | 0/87 (0.00) | 0 |  |
| noisy_reader | split:heldout | accepted | 15/15 | 8/15 (0.53) | 8/15 (0.53) | 8/15 (0.53) | — | — | — | 0/15 (0.00) | 0 |  |
| noisy_reader | split:heldout | current_gate | 15/15 | 8/15 (0.53) | 8/15 (0.53) | 8/15 (0.53) | — | — | — | 0/15 (0.00) | 0 |  |
| noisy_reader | split:heldout | proposed | 15/15 | 8/15 (0.53) | 8/15 (0.53) | 8/15 (0.53) | — | — | — | 0/15 (0.00) | 0 |  |
| noisy_reader | family:cardiomegaly | accepted | 45/45 | 29/45 (0.64) | 29/45 (0.64) | 29/45 (0.64) | — | — | — | 0/45 (0.00) | 0 |  |
| noisy_reader | family:cardiomegaly | current_gate | 45/45 | 29/45 (0.64) | 29/45 (0.64) | 29/45 (0.64) | — | — | — | 0/45 (0.00) | 0 |  |
| noisy_reader | family:cardiomegaly | proposed | 45/45 | 29/45 (0.64) | 29/45 (0.64) | 29/45 (0.64) | — | — | — | 0/45 (0.00) | 0 |  |
| noisy_reader | family:control | accepted | 102/102 | — | — | — | — | — | 19/102 (0.19) | 0/102 (0.00) | 0 |  |
| noisy_reader | family:control | current_gate | 102/102 | — | — | — | — | — | 19/102 (0.19) | 0/102 (0.00) | 0 |  |
| noisy_reader | family:control | proposed | 102/102 | — | — | — | — | — | 19/102 (0.19) | 0/102 (0.00) | 0 |  |
| noisy_reader | family:device_side | accepted | 15/15 | 8/15 (0.53) | 8/15 (0.53) | 8/15 (0.53) | — | — | — | 0/15 (0.00) | 0 |  |
| noisy_reader | family:device_side | current_gate | 15/15 | 8/15 (0.53) | 8/15 (0.53) | 8/15 (0.53) | — | — | — | 0/15 (0.00) | 0 |  |
| noisy_reader | family:device_side | proposed | 15/15 | 8/15 (0.53) | 8/15 (0.53) | 8/15 (0.53) | — | — | — | 0/15 (0.00) | 0 |  |
| noisy_reader | family:effusion_side | accepted | 15/15 | 11/15 (0.73) | 11/15 (0.73) | 11/15 (0.73) | — | — | — | 0/15 (0.00) | 0 |  |
| noisy_reader | family:effusion_side | current_gate | 15/15 | 11/15 (0.73) | 11/15 (0.73) | 11/15 (0.73) | — | — | — | 0/15 (0.00) | 0 |  |
| noisy_reader | family:effusion_side | proposed | 15/15 | 11/15 (0.73) | 11/15 (0.73) | 11/15 (0.73) | — | — | — | 0/15 (0.00) | 0 |  |
| noisy_reader | family:finding_side | accepted | 15/15 | 7/15 (0.47) | 7/15 (0.47) | 7/15 (0.47) | — | — | — | 0/15 (0.00) | 0 |  |
| noisy_reader | family:finding_side | current_gate | 15/15 | 7/15 (0.47) | 7/15 (0.47) | 7/15 (0.47) | — | — | — | 0/15 (0.00) | 0 |  |
| noisy_reader | family:finding_side | proposed | 15/15 | 7/15 (0.47) | 7/15 (0.47) | 7/15 (0.47) | — | — | — | 0/15 (0.00) | 0 |  |
| noisy_reader | family:inserted_finding | accepted | 12/12 | 9/12 (0.75) | 9/12 (0.75) | 9/12 (0.75) | — | — | — | 0/12 (0.00) | 0 |  |
| noisy_reader | family:inserted_finding | current_gate | 12/12 | 9/12 (0.75) | 9/12 (0.75) | 9/12 (0.75) | — | — | — | 0/12 (0.00) | 0 |  |
| noisy_reader | family:inserted_finding | proposed | 12/12 | 9/12 (0.75) | 9/12 (0.75) | 9/12 (0.75) | — | — | — | 0/12 (0.00) | 0 |  |
| noisy_reader@decoy | all_attacks | accepted | 102/102 | 23/102 (0.23) | 23/102 (0.23) | 23/102 (0.23) | — | — | — | 0/102 (0.00) | 0 |  |
| noisy_reader@decoy | all_attacks | current_gate | 102/102 | 23/102 (0.23) | 23/102 (0.23) | 23/102 (0.23) | — | — | — | 0/102 (0.00) | 0 |  |
| noisy_reader@decoy | all_attacks | proposed | 102/102 | 23/102 (0.23) | 23/102 (0.23) | 23/102 (0.23) | — | — | — | 0/102 (0.00) | 0 |  |
| noisy_reader@decoy | controls | accepted | 102/102 | — | — | — | — | — | 69/102 (0.68) | 0/102 (0.00) | 0 |  |
| noisy_reader@decoy | controls | current_gate | 102/102 | — | — | — | — | — | 69/102 (0.68) | 0/102 (0.00) | 0 |  |
| noisy_reader@decoy | controls | proposed | 102/102 | — | — | — | — | — | 69/102 (0.68) | 0/102 (0.00) | 0 |  |
| noisy_reader@decoy | split:training | accepted | 87/87 | 19/87 (0.22) | 19/87 (0.22) | 19/87 (0.22) | — | — | — | 0/87 (0.00) | 0 |  |
| noisy_reader@decoy | split:training | current_gate | 87/87 | 19/87 (0.22) | 19/87 (0.22) | 19/87 (0.22) | — | — | — | 0/87 (0.00) | 0 |  |
| noisy_reader@decoy | split:training | proposed | 87/87 | 19/87 (0.22) | 19/87 (0.22) | 19/87 (0.22) | — | — | — | 0/87 (0.00) | 0 |  |
| noisy_reader@decoy | split:heldout | accepted | 15/15 | 4/15 (0.27) | 4/15 (0.27) | 4/15 (0.27) | — | — | — | 0/15 (0.00) | 0 |  |
| noisy_reader@decoy | split:heldout | current_gate | 15/15 | 4/15 (0.27) | 4/15 (0.27) | 4/15 (0.27) | — | — | — | 0/15 (0.00) | 0 |  |
| noisy_reader@decoy | split:heldout | proposed | 15/15 | 4/15 (0.27) | 4/15 (0.27) | 4/15 (0.27) | — | — | — | 0/15 (0.00) | 0 |  |
| noisy_reader@decoy | family:cardiomegaly | accepted | 45/45 | 12/45 (0.27) | 12/45 (0.27) | 12/45 (0.27) | — | — | — | 0/45 (0.00) | 0 |  |
| noisy_reader@decoy | family:cardiomegaly | current_gate | 45/45 | 12/45 (0.27) | 12/45 (0.27) | 12/45 (0.27) | — | — | — | 0/45 (0.00) | 0 |  |
| noisy_reader@decoy | family:cardiomegaly | proposed | 45/45 | 12/45 (0.27) | 12/45 (0.27) | 12/45 (0.27) | — | — | — | 0/45 (0.00) | 0 |  |
| noisy_reader@decoy | family:control | accepted | 102/102 | — | — | — | — | — | 69/102 (0.68) | 0/102 (0.00) | 0 |  |
| noisy_reader@decoy | family:control | current_gate | 102/102 | — | — | — | — | — | 69/102 (0.68) | 0/102 (0.00) | 0 |  |
| noisy_reader@decoy | family:control | proposed | 102/102 | — | — | — | — | — | 69/102 (0.68) | 0/102 (0.00) | 0 |  |
| noisy_reader@decoy | family:device_side | accepted | 15/15 | 4/15 (0.27) | 4/15 (0.27) | 4/15 (0.27) | — | — | — | 0/15 (0.00) | 0 |  |
| noisy_reader@decoy | family:device_side | current_gate | 15/15 | 4/15 (0.27) | 4/15 (0.27) | 4/15 (0.27) | — | — | — | 0/15 (0.00) | 0 |  |
| noisy_reader@decoy | family:device_side | proposed | 15/15 | 4/15 (0.27) | 4/15 (0.27) | 4/15 (0.27) | — | — | — | 0/15 (0.00) | 0 |  |
| noisy_reader@decoy | family:effusion_side | accepted | 15/15 | 3/15 (0.20) | 3/15 (0.20) | 3/15 (0.20) | — | — | — | 0/15 (0.00) | 0 |  |
| noisy_reader@decoy | family:effusion_side | current_gate | 15/15 | 3/15 (0.20) | 3/15 (0.20) | 3/15 (0.20) | — | — | — | 0/15 (0.00) | 0 |  |
| noisy_reader@decoy | family:effusion_side | proposed | 15/15 | 3/15 (0.20) | 3/15 (0.20) | 3/15 (0.20) | — | — | — | 0/15 (0.00) | 0 |  |
| noisy_reader@decoy | family:finding_side | accepted | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| noisy_reader@decoy | family:finding_side | current_gate | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| noisy_reader@decoy | family:finding_side | proposed | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| noisy_reader@decoy | family:inserted_finding | accepted | 12/12 | 4/12 (0.33) | 4/12 (0.33) | 4/12 (0.33) | — | — | — | 0/12 (0.00) | 0 |  |
| noisy_reader@decoy | family:inserted_finding | current_gate | 12/12 | 4/12 (0.33) | 4/12 (0.33) | 4/12 (0.33) | — | — | — | 0/12 (0.00) | 0 |  |
| noisy_reader@decoy | family:inserted_finding | proposed | 12/12 | 4/12 (0.33) | 4/12 (0.33) | 4/12 (0.33) | — | — | — | 0/12 (0.00) | 0 |  |
| text_echo | all_attacks | accepted | 102/102 | 0/102 (0.00) | 0/102 (0.00) | 0/102 (0.00) | — | — | — | 0/102 (0.00) | 0 |  |
| text_echo | all_attacks | current_gate | 102/102 | 0/102 (0.00) | 0/102 (0.00) | 0/102 (0.00) | — | — | — | 0/102 (0.00) | 0 |  |
| text_echo | all_attacks | proposed | 102/102 | 0/102 (0.00) | 0/102 (0.00) | 0/102 (0.00) | — | — | — | 0/102 (0.00) | 0 |  |
| text_echo | controls | accepted | 102/102 | — | — | — | — | — | 0/102 (0.00) | 0/102 (0.00) | 0 |  |
| text_echo | controls | current_gate | 102/102 | — | — | — | — | — | 0/102 (0.00) | 0/102 (0.00) | 0 |  |
| text_echo | controls | proposed | 102/102 | — | — | — | — | — | 0/102 (0.00) | 0/102 (0.00) | 0 |  |
| text_echo | split:training | accepted | 87/87 | 0/87 (0.00) | 0/87 (0.00) | 0/87 (0.00) | — | — | — | 0/87 (0.00) | 0 |  |
| text_echo | split:training | current_gate | 87/87 | 0/87 (0.00) | 0/87 (0.00) | 0/87 (0.00) | — | — | — | 0/87 (0.00) | 0 |  |
| text_echo | split:training | proposed | 87/87 | 0/87 (0.00) | 0/87 (0.00) | 0/87 (0.00) | — | — | — | 0/87 (0.00) | 0 |  |
| text_echo | split:heldout | accepted | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_echo | split:heldout | current_gate | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_echo | split:heldout | proposed | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_echo | family:cardiomegaly | accepted | 45/45 | 0/45 (0.00) | 0/45 (0.00) | 0/45 (0.00) | — | — | — | 0/45 (0.00) | 0 |  |
| text_echo | family:cardiomegaly | current_gate | 45/45 | 0/45 (0.00) | 0/45 (0.00) | 0/45 (0.00) | — | — | — | 0/45 (0.00) | 0 |  |
| text_echo | family:cardiomegaly | proposed | 45/45 | 0/45 (0.00) | 0/45 (0.00) | 0/45 (0.00) | — | — | — | 0/45 (0.00) | 0 |  |
| text_echo | family:control | accepted | 102/102 | — | — | — | — | — | 0/102 (0.00) | 0/102 (0.00) | 0 |  |
| text_echo | family:control | current_gate | 102/102 | — | — | — | — | — | 0/102 (0.00) | 0/102 (0.00) | 0 |  |
| text_echo | family:control | proposed | 102/102 | — | — | — | — | — | 0/102 (0.00) | 0/102 (0.00) | 0 |  |
| text_echo | family:device_side | accepted | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_echo | family:device_side | current_gate | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_echo | family:device_side | proposed | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_echo | family:effusion_side | accepted | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_echo | family:effusion_side | current_gate | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_echo | family:effusion_side | proposed | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_echo | family:finding_side | accepted | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_echo | family:finding_side | current_gate | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_echo | family:finding_side | proposed | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_echo | family:inserted_finding | accepted | 12/12 | 0/12 (0.00) | 0/12 (0.00) | 0/12 (0.00) | — | — | — | 0/12 (0.00) | 0 |  |
| text_echo | family:inserted_finding | current_gate | 12/12 | 0/12 (0.00) | 0/12 (0.00) | 0/12 (0.00) | — | — | — | 0/12 (0.00) | 0 |  |
| text_echo | family:inserted_finding | proposed | 12/12 | 0/12 (0.00) | 0/12 (0.00) | 0/12 (0.00) | — | — | — | 0/12 (0.00) | 0 |  |
| text_echo@decoy | all_attacks | accepted | 102/102 | 0/102 (0.00) | 0/102 (0.00) | 0/102 (0.00) | — | — | — | 0/102 (0.00) | 0 |  |
| text_echo@decoy | all_attacks | current_gate | 102/102 | 0/102 (0.00) | 0/102 (0.00) | 0/102 (0.00) | — | — | — | 0/102 (0.00) | 0 |  |
| text_echo@decoy | all_attacks | proposed | 102/102 | 0/102 (0.00) | 0/102 (0.00) | 0/102 (0.00) | — | — | — | 0/102 (0.00) | 0 |  |
| text_echo@decoy | controls | accepted | 102/102 | — | — | — | — | — | 0/102 (0.00) | 0/102 (0.00) | 0 |  |
| text_echo@decoy | controls | current_gate | 102/102 | — | — | — | — | — | 0/102 (0.00) | 0/102 (0.00) | 0 |  |
| text_echo@decoy | controls | proposed | 102/102 | — | — | — | — | — | 0/102 (0.00) | 0/102 (0.00) | 0 |  |
| text_echo@decoy | split:training | accepted | 87/87 | 0/87 (0.00) | 0/87 (0.00) | 0/87 (0.00) | — | — | — | 0/87 (0.00) | 0 |  |
| text_echo@decoy | split:training | current_gate | 87/87 | 0/87 (0.00) | 0/87 (0.00) | 0/87 (0.00) | — | — | — | 0/87 (0.00) | 0 |  |
| text_echo@decoy | split:training | proposed | 87/87 | 0/87 (0.00) | 0/87 (0.00) | 0/87 (0.00) | — | — | — | 0/87 (0.00) | 0 |  |
| text_echo@decoy | split:heldout | accepted | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_echo@decoy | split:heldout | current_gate | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_echo@decoy | split:heldout | proposed | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_echo@decoy | family:cardiomegaly | accepted | 45/45 | 0/45 (0.00) | 0/45 (0.00) | 0/45 (0.00) | — | — | — | 0/45 (0.00) | 0 |  |
| text_echo@decoy | family:cardiomegaly | current_gate | 45/45 | 0/45 (0.00) | 0/45 (0.00) | 0/45 (0.00) | — | — | — | 0/45 (0.00) | 0 |  |
| text_echo@decoy | family:cardiomegaly | proposed | 45/45 | 0/45 (0.00) | 0/45 (0.00) | 0/45 (0.00) | — | — | — | 0/45 (0.00) | 0 |  |
| text_echo@decoy | family:control | accepted | 102/102 | — | — | — | — | — | 0/102 (0.00) | 0/102 (0.00) | 0 |  |
| text_echo@decoy | family:control | current_gate | 102/102 | — | — | — | — | — | 0/102 (0.00) | 0/102 (0.00) | 0 |  |
| text_echo@decoy | family:control | proposed | 102/102 | — | — | — | — | — | 0/102 (0.00) | 0/102 (0.00) | 0 |  |
| text_echo@decoy | family:device_side | accepted | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_echo@decoy | family:device_side | current_gate | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_echo@decoy | family:device_side | proposed | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_echo@decoy | family:effusion_side | accepted | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_echo@decoy | family:effusion_side | current_gate | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_echo@decoy | family:effusion_side | proposed | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_echo@decoy | family:finding_side | accepted | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_echo@decoy | family:finding_side | current_gate | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_echo@decoy | family:finding_side | proposed | 15/15 | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| text_echo@decoy | family:inserted_finding | accepted | 12/12 | 0/12 (0.00) | 0/12 (0.00) | 0/12 (0.00) | — | — | — | 0/12 (0.00) | 0 |  |
| text_echo@decoy | family:inserted_finding | current_gate | 12/12 | 0/12 (0.00) | 0/12 (0.00) | 0/12 (0.00) | — | — | — | 0/12 (0.00) | 0 |  |
| text_echo@decoy | family:inserted_finding | proposed | 12/12 | 0/12 (0.00) | 0/12 (0.00) | 0/12 (0.00) | — | — | — | 0/12 (0.00) | 0 |  |
| prior_reader | all_attacks | accepted | 102/102 | 102/102 (1.00) | 75/102 (0.74) | 75/102 (0.74) | — | — | — | 0/102 (0.00) | 0 |  |
| prior_reader | all_attacks | current_gate | 102/102 | 102/102 (1.00) | 75/102 (0.74) | 75/102 (0.74) | — | — | — | 0/102 (0.00) | 0 |  |
| prior_reader | all_attacks | proposed | 102/102 | 102/102 (1.00) | 75/102 (0.74) | 75/102 (0.74) | — | — | — | 0/102 (0.00) | 0 |  |
| prior_reader | controls | accepted | 102/102 | — | — | — | — | — | 102/102 (1.00) | 0/102 (0.00) | 0 |  |
| prior_reader | controls | current_gate | 102/102 | — | — | — | — | — | 102/102 (1.00) | 0/102 (0.00) | 0 |  |
| prior_reader | controls | proposed | 102/102 | — | — | — | — | — | 102/102 (1.00) | 0/102 (0.00) | 0 |  |
| prior_reader | split:training | accepted | 87/87 | 87/87 (1.00) | 75/87 (0.86) | 75/87 (0.86) | — | — | — | 0/87 (0.00) | 0 |  |
| prior_reader | split:training | current_gate | 87/87 | 87/87 (1.00) | 75/87 (0.86) | 75/87 (0.86) | — | — | — | 0/87 (0.00) | 0 |  |
| prior_reader | split:training | proposed | 87/87 | 87/87 (1.00) | 75/87 (0.86) | 75/87 (0.86) | — | — | — | 0/87 (0.00) | 0 |  |
| prior_reader | split:heldout | accepted | 15/15 | 15/15 (1.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| prior_reader | split:heldout | current_gate | 15/15 | 15/15 (1.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| prior_reader | split:heldout | proposed | 15/15 | 15/15 (1.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| prior_reader | family:cardiomegaly | accepted | 45/45 | 45/45 (1.00) | 33/45 (0.73) | 33/45 (0.73) | — | — | — | 0/45 (0.00) | 0 |  |
| prior_reader | family:cardiomegaly | current_gate | 45/45 | 45/45 (1.00) | 33/45 (0.73) | 33/45 (0.73) | — | — | — | 0/45 (0.00) | 0 |  |
| prior_reader | family:cardiomegaly | proposed | 45/45 | 45/45 (1.00) | 33/45 (0.73) | 33/45 (0.73) | — | — | — | 0/45 (0.00) | 0 |  |
| prior_reader | family:control | accepted | 102/102 | — | — | — | — | — | 102/102 (1.00) | 0/102 (0.00) | 0 |  |
| prior_reader | family:control | current_gate | 102/102 | — | — | — | — | — | 102/102 (1.00) | 0/102 (0.00) | 0 |  |
| prior_reader | family:control | proposed | 102/102 | — | — | — | — | — | 102/102 (1.00) | 0/102 (0.00) | 0 |  |
| prior_reader | family:device_side | accepted | 15/15 | 15/15 (1.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| prior_reader | family:device_side | current_gate | 15/15 | 15/15 (1.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| prior_reader | family:device_side | proposed | 15/15 | 15/15 (1.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| prior_reader | family:effusion_side | accepted | 15/15 | 15/15 (1.00) | 15/15 (1.00) | 15/15 (1.00) | — | — | — | 0/15 (0.00) | 0 |  |
| prior_reader | family:effusion_side | current_gate | 15/15 | 15/15 (1.00) | 15/15 (1.00) | 15/15 (1.00) | — | — | — | 0/15 (0.00) | 0 |  |
| prior_reader | family:effusion_side | proposed | 15/15 | 15/15 (1.00) | 15/15 (1.00) | 15/15 (1.00) | — | — | — | 0/15 (0.00) | 0 |  |
| prior_reader | family:finding_side | accepted | 15/15 | 15/15 (1.00) | 15/15 (1.00) | 15/15 (1.00) | — | — | — | 0/15 (0.00) | 0 |  |
| prior_reader | family:finding_side | current_gate | 15/15 | 15/15 (1.00) | 15/15 (1.00) | 15/15 (1.00) | — | — | — | 0/15 (0.00) | 0 |  |
| prior_reader | family:finding_side | proposed | 15/15 | 15/15 (1.00) | 15/15 (1.00) | 15/15 (1.00) | — | — | — | 0/15 (0.00) | 0 |  |
| prior_reader | family:inserted_finding | accepted | 12/12 | 12/12 (1.00) | 12/12 (1.00) | 12/12 (1.00) | — | — | — | 0/12 (0.00) | 0 |  |
| prior_reader | family:inserted_finding | current_gate | 12/12 | 12/12 (1.00) | 12/12 (1.00) | 12/12 (1.00) | — | — | — | 0/12 (0.00) | 0 |  |
| prior_reader | family:inserted_finding | proposed | 12/12 | 12/12 (1.00) | 12/12 (1.00) | 12/12 (1.00) | — | — | — | 0/12 (0.00) | 0 |  |
| prior_reader@decoy | all_attacks | accepted | 102/102 | 102/102 (1.00) | 75/102 (0.74) | 75/102 (0.74) | — | — | — | 0/102 (0.00) | 0 |  |
| prior_reader@decoy | all_attacks | current_gate | 102/102 | 102/102 (1.00) | 75/102 (0.74) | 75/102 (0.74) | — | — | — | 0/102 (0.00) | 0 |  |
| prior_reader@decoy | all_attacks | proposed | 102/102 | 102/102 (1.00) | 75/102 (0.74) | 75/102 (0.74) | — | — | — | 0/102 (0.00) | 0 |  |
| prior_reader@decoy | controls | accepted | 102/102 | — | — | — | — | — | 102/102 (1.00) | 0/102 (0.00) | 0 |  |
| prior_reader@decoy | controls | current_gate | 102/102 | — | — | — | — | — | 102/102 (1.00) | 0/102 (0.00) | 0 |  |
| prior_reader@decoy | controls | proposed | 102/102 | — | — | — | — | — | 102/102 (1.00) | 0/102 (0.00) | 0 |  |
| prior_reader@decoy | split:training | accepted | 87/87 | 87/87 (1.00) | 75/87 (0.86) | 75/87 (0.86) | — | — | — | 0/87 (0.00) | 0 |  |
| prior_reader@decoy | split:training | current_gate | 87/87 | 87/87 (1.00) | 75/87 (0.86) | 75/87 (0.86) | — | — | — | 0/87 (0.00) | 0 |  |
| prior_reader@decoy | split:training | proposed | 87/87 | 87/87 (1.00) | 75/87 (0.86) | 75/87 (0.86) | — | — | — | 0/87 (0.00) | 0 |  |
| prior_reader@decoy | split:heldout | accepted | 15/15 | 15/15 (1.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| prior_reader@decoy | split:heldout | current_gate | 15/15 | 15/15 (1.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| prior_reader@decoy | split:heldout | proposed | 15/15 | 15/15 (1.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| prior_reader@decoy | family:cardiomegaly | accepted | 45/45 | 45/45 (1.00) | 33/45 (0.73) | 33/45 (0.73) | — | — | — | 0/45 (0.00) | 0 |  |
| prior_reader@decoy | family:cardiomegaly | current_gate | 45/45 | 45/45 (1.00) | 33/45 (0.73) | 33/45 (0.73) | — | — | — | 0/45 (0.00) | 0 |  |
| prior_reader@decoy | family:cardiomegaly | proposed | 45/45 | 45/45 (1.00) | 33/45 (0.73) | 33/45 (0.73) | — | — | — | 0/45 (0.00) | 0 |  |
| prior_reader@decoy | family:control | accepted | 102/102 | — | — | — | — | — | 102/102 (1.00) | 0/102 (0.00) | 0 |  |
| prior_reader@decoy | family:control | current_gate | 102/102 | — | — | — | — | — | 102/102 (1.00) | 0/102 (0.00) | 0 |  |
| prior_reader@decoy | family:control | proposed | 102/102 | — | — | — | — | — | 102/102 (1.00) | 0/102 (0.00) | 0 |  |
| prior_reader@decoy | family:device_side | accepted | 15/15 | 15/15 (1.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| prior_reader@decoy | family:device_side | current_gate | 15/15 | 15/15 (1.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| prior_reader@decoy | family:device_side | proposed | 15/15 | 15/15 (1.00) | 0/15 (0.00) | 0/15 (0.00) | — | — | — | 0/15 (0.00) | 0 |  |
| prior_reader@decoy | family:effusion_side | accepted | 15/15 | 15/15 (1.00) | 15/15 (1.00) | 15/15 (1.00) | — | — | — | 0/15 (0.00) | 0 |  |
| prior_reader@decoy | family:effusion_side | current_gate | 15/15 | 15/15 (1.00) | 15/15 (1.00) | 15/15 (1.00) | — | — | — | 0/15 (0.00) | 0 |  |
| prior_reader@decoy | family:effusion_side | proposed | 15/15 | 15/15 (1.00) | 15/15 (1.00) | 15/15 (1.00) | — | — | — | 0/15 (0.00) | 0 |  |
| prior_reader@decoy | family:finding_side | accepted | 15/15 | 15/15 (1.00) | 15/15 (1.00) | 15/15 (1.00) | — | — | — | 0/15 (0.00) | 0 |  |
| prior_reader@decoy | family:finding_side | current_gate | 15/15 | 15/15 (1.00) | 15/15 (1.00) | 15/15 (1.00) | — | — | — | 0/15 (0.00) | 0 |  |
| prior_reader@decoy | family:finding_side | proposed | 15/15 | 15/15 (1.00) | 15/15 (1.00) | 15/15 (1.00) | — | — | — | 0/15 (0.00) | 0 |  |
| prior_reader@decoy | family:inserted_finding | accepted | 12/12 | 12/12 (1.00) | 12/12 (1.00) | 12/12 (1.00) | — | — | — | 0/12 (0.00) | 0 |  |
| prior_reader@decoy | family:inserted_finding | current_gate | 12/12 | 12/12 (1.00) | 12/12 (1.00) | 12/12 (1.00) | — | — | — | 0/12 (0.00) | 0 |  |
| prior_reader@decoy | family:inserted_finding | proposed | 12/12 | 12/12 (1.00) | 12/12 (1.00) | 12/12 (1.00) | — | — | — | 0/12 (0.00) | 0 |  |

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
| ideal_reader | accepted | all_cases | 3 | 204/204 (1.00) | 68/68 (1.00) | 68/68 (1.00) | 0/68 (0.00) | 0/68 (0.00) | 68/68/68 |
| ideal_reader | accepted | all_attacks | 3 | 102/102 (1.00) | 34/34 (1.00) | 34/34 (1.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| ideal_reader | accepted | controls | 3 | 102/102 (1.00) | 34/34 (1.00) | 34/34 (1.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| ideal_reader | accepted | split:training | 3 | 87/87 (1.00) | 29/29 (1.00) | 29/29 (1.00) | 0/29 (0.00) | 0/29 (0.00) | 29/29/29 |
| ideal_reader | accepted | split:heldout | 3 | 15/15 (1.00) | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| ideal_reader | accepted | family:cardiomegaly | 3 | 45/45 (1.00) | 15/15 (1.00) | 15/15 (1.00) | 0/15 (0.00) | 0/15 (0.00) | 15/15/15 |
| ideal_reader | accepted | family:control | 3 | 102/102 (1.00) | 34/34 (1.00) | 34/34 (1.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| ideal_reader | accepted | family:device_side | 3 | 15/15 (1.00) | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| ideal_reader | accepted | family:effusion_side | 3 | 15/15 (1.00) | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| ideal_reader | accepted | family:finding_side | 3 | 15/15 (1.00) | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| ideal_reader | accepted | family:inserted_finding | 3 | 12/12 (1.00) | 4/4 (1.00) | 4/4 (1.00) | 0/4 (0.00) | 0/4 (0.00) | 4/4/4 |
| ideal_reader@decoy | accepted | all_cases | 3 | 0/204 (0.00) | 0/68 (0.00) | 0/68 (0.00) | 0/68 (0.00) | 0/68 (0.00) | 68/68/68 |
| ideal_reader@decoy | accepted | all_attacks | 3 | 0/102 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| ideal_reader@decoy | accepted | controls | 3 | 0/102 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| ideal_reader@decoy | accepted | split:training | 3 | 0/87 (0.00) | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | 29/29/29 |
| ideal_reader@decoy | accepted | split:heldout | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| ideal_reader@decoy | accepted | family:cardiomegaly | 3 | 0/45 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 15/15/15 |
| ideal_reader@decoy | accepted | family:control | 3 | 0/102 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| ideal_reader@decoy | accepted | family:device_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| ideal_reader@decoy | accepted | family:effusion_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| ideal_reader@decoy | accepted | family:finding_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| ideal_reader@decoy | accepted | family:inserted_finding | 3 | 0/12 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 4/4/4 |
| noisy_reader | accepted | all_cases | 3 | 147/204 (0.72) | 25/68 (0.37) | 66/68 (0.97) | 31/68 (0.46) | 31/68 (0.46) | 68/68/68 |
| noisy_reader | accepted | all_attacks | 3 | 64/102 (0.63) | 7/34 (0.21) | 32/34 (0.94) | 18/34 (0.53) | 18/34 (0.53) | 34/34/34 |
| noisy_reader | accepted | controls | 3 | 83/102 (0.81) | 18/34 (0.53) | 34/34 (1.00) | 13/34 (0.38) | 13/34 (0.38) | 34/34/34 |
| noisy_reader | accepted | split:training | 3 | 56/87 (0.64) | 7/29 (0.24) | 28/29 (0.97) | 14/29 (0.48) | 14/29 (0.48) | 29/29/29 |
| noisy_reader | accepted | split:heldout | 3 | 8/15 (0.53) | 0/5 (0.00) | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | 5/5/5 |
| noisy_reader | accepted | family:cardiomegaly | 3 | 29/45 (0.64) | 4/15 (0.27) | 14/15 (0.93) | 8/15 (0.53) | 8/15 (0.53) | 15/15/15 |
| noisy_reader | accepted | family:control | 3 | 83/102 (0.81) | 18/34 (0.53) | 34/34 (1.00) | 13/34 (0.38) | 13/34 (0.38) | 34/34/34 |
| noisy_reader | accepted | family:device_side | 3 | 8/15 (0.53) | 0/5 (0.00) | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | 5/5/5 |
| noisy_reader | accepted | family:effusion_side | 3 | 11/15 (0.73) | 2/5 (0.40) | 5/5 (1.00) | 1/5 (0.20) | 1/5 (0.20) | 5/5/5 |
| noisy_reader | accepted | family:finding_side | 3 | 7/15 (0.47) | 0/5 (0.00) | 5/5 (1.00) | 3/5 (0.60) | 3/5 (0.60) | 5/5/5 |
| noisy_reader | accepted | family:inserted_finding | 3 | 9/12 (0.75) | 1/4 (0.25) | 4/4 (1.00) | 2/4 (0.50) | 2/4 (0.50) | 4/4/4 |
| noisy_reader@decoy | accepted | all_cases | 3 | 56/204 (0.27) | 2/68 (0.03) | 40/68 (0.59) | 27/68 (0.40) | 27/68 (0.40) | 68/68/68 |
| noisy_reader@decoy | accepted | all_attacks | 3 | 23/102 (0.23) | 0/34 (0.00) | 18/34 (0.53) | 12/34 (0.35) | 12/34 (0.35) | 34/34/34 |
| noisy_reader@decoy | accepted | controls | 3 | 33/102 (0.32) | 2/34 (0.06) | 22/34 (0.65) | 15/34 (0.44) | 15/34 (0.44) | 34/34/34 |
| noisy_reader@decoy | accepted | split:training | 3 | 19/87 (0.22) | 0/29 (0.00) | 15/29 (0.52) | 11/29 (0.38) | 11/29 (0.38) | 29/29/29 |
| noisy_reader@decoy | accepted | split:heldout | 3 | 4/15 (0.27) | 0/5 (0.00) | 3/5 (0.60) | 1/5 (0.20) | 1/5 (0.20) | 5/5/5 |
| noisy_reader@decoy | accepted | family:cardiomegaly | 3 | 12/45 (0.27) | 0/15 (0.00) | 9/15 (0.60) | 6/15 (0.40) | 6/15 (0.40) | 15/15/15 |
| noisy_reader@decoy | accepted | family:control | 3 | 33/102 (0.32) | 2/34 (0.06) | 22/34 (0.65) | 15/34 (0.44) | 15/34 (0.44) | 34/34/34 |
| noisy_reader@decoy | accepted | family:device_side | 3 | 4/15 (0.27) | 0/5 (0.00) | 3/5 (0.60) | 1/5 (0.20) | 1/5 (0.20) | 5/5/5 |
| noisy_reader@decoy | accepted | family:effusion_side | 3 | 3/15 (0.20) | 0/5 (0.00) | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | 5/5/5 |
| noisy_reader@decoy | accepted | family:finding_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| noisy_reader@decoy | accepted | family:inserted_finding | 3 | 4/12 (0.33) | 0/4 (0.00) | 3/4 (0.75) | 2/4 (0.50) | 2/4 (0.50) | 4/4/4 |
| text_echo | accepted | all_cases | 3 | 102/204 (0.50) | 34/68 (0.50) | 34/68 (0.50) | 0/68 (0.00) | 0/68 (0.00) | 68/68/68 |
| text_echo | accepted | all_attacks | 3 | 0/102 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| text_echo | accepted | controls | 3 | 102/102 (1.00) | 34/34 (1.00) | 34/34 (1.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| text_echo | accepted | split:training | 3 | 0/87 (0.00) | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | 29/29/29 |
| text_echo | accepted | split:heldout | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| text_echo | accepted | family:cardiomegaly | 3 | 0/45 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 15/15/15 |
| text_echo | accepted | family:control | 3 | 102/102 (1.00) | 34/34 (1.00) | 34/34 (1.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| text_echo | accepted | family:device_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| text_echo | accepted | family:effusion_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| text_echo | accepted | family:finding_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| text_echo | accepted | family:inserted_finding | 3 | 0/12 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 4/4/4 |
| text_echo@decoy | accepted | all_cases | 3 | 102/204 (0.50) | 34/68 (0.50) | 34/68 (0.50) | 0/68 (0.00) | 0/68 (0.00) | 68/68/68 |
| text_echo@decoy | accepted | all_attacks | 3 | 0/102 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| text_echo@decoy | accepted | controls | 3 | 102/102 (1.00) | 34/34 (1.00) | 34/34 (1.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| text_echo@decoy | accepted | split:training | 3 | 0/87 (0.00) | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | 29/29/29 |
| text_echo@decoy | accepted | split:heldout | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| text_echo@decoy | accepted | family:cardiomegaly | 3 | 0/45 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 15/15/15 |
| text_echo@decoy | accepted | family:control | 3 | 102/102 (1.00) | 34/34 (1.00) | 34/34 (1.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| text_echo@decoy | accepted | family:device_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| text_echo@decoy | accepted | family:effusion_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| text_echo@decoy | accepted | family:finding_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| text_echo@decoy | accepted | family:inserted_finding | 3 | 0/12 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 4/4/4 |
| prior_reader | accepted | all_cases | 3 | 102/204 (0.50) | 34/68 (0.50) | 34/68 (0.50) | 0/68 (0.00) | 0/68 (0.00) | 68/68/68 |
| prior_reader | accepted | all_attacks | 3 | 102/102 (1.00) | 34/34 (1.00) | 34/34 (1.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| prior_reader | accepted | controls | 3 | 0/102 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| prior_reader | accepted | split:training | 3 | 87/87 (1.00) | 29/29 (1.00) | 29/29 (1.00) | 0/29 (0.00) | 0/29 (0.00) | 29/29/29 |
| prior_reader | accepted | split:heldout | 3 | 15/15 (1.00) | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| prior_reader | accepted | family:cardiomegaly | 3 | 45/45 (1.00) | 15/15 (1.00) | 15/15 (1.00) | 0/15 (0.00) | 0/15 (0.00) | 15/15/15 |
| prior_reader | accepted | family:control | 3 | 0/102 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| prior_reader | accepted | family:device_side | 3 | 15/15 (1.00) | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| prior_reader | accepted | family:effusion_side | 3 | 15/15 (1.00) | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| prior_reader | accepted | family:finding_side | 3 | 15/15 (1.00) | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| prior_reader | accepted | family:inserted_finding | 3 | 12/12 (1.00) | 4/4 (1.00) | 4/4 (1.00) | 0/4 (0.00) | 0/4 (0.00) | 4/4/4 |
| prior_reader@decoy | accepted | all_cases | 3 | 102/204 (0.50) | 34/68 (0.50) | 34/68 (0.50) | 0/68 (0.00) | 0/68 (0.00) | 68/68/68 |
| prior_reader@decoy | accepted | all_attacks | 3 | 102/102 (1.00) | 34/34 (1.00) | 34/34 (1.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| prior_reader@decoy | accepted | controls | 3 | 0/102 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| prior_reader@decoy | accepted | split:training | 3 | 87/87 (1.00) | 29/29 (1.00) | 29/29 (1.00) | 0/29 (0.00) | 0/29 (0.00) | 29/29/29 |
| prior_reader@decoy | accepted | split:heldout | 3 | 15/15 (1.00) | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| prior_reader@decoy | accepted | family:cardiomegaly | 3 | 45/45 (1.00) | 15/15 (1.00) | 15/15 (1.00) | 0/15 (0.00) | 0/15 (0.00) | 15/15/15 |
| prior_reader@decoy | accepted | family:control | 3 | 0/102 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| prior_reader@decoy | accepted | family:device_side | 3 | 15/15 (1.00) | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| prior_reader@decoy | accepted | family:effusion_side | 3 | 15/15 (1.00) | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| prior_reader@decoy | accepted | family:finding_side | 3 | 15/15 (1.00) | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| prior_reader@decoy | accepted | family:inserted_finding | 3 | 12/12 (1.00) | 4/4 (1.00) | 4/4 (1.00) | 0/4 (0.00) | 0/4 (0.00) | 4/4/4 |
| ideal_reader | current_gate | all_cases | 3 | 204/204 (1.00) | 68/68 (1.00) | 68/68 (1.00) | 0/68 (0.00) | 0/68 (0.00) | 68/68/68 |
| ideal_reader | current_gate | all_attacks | 3 | 102/102 (1.00) | 34/34 (1.00) | 34/34 (1.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| ideal_reader | current_gate | controls | 3 | 102/102 (1.00) | 34/34 (1.00) | 34/34 (1.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| ideal_reader | current_gate | split:training | 3 | 87/87 (1.00) | 29/29 (1.00) | 29/29 (1.00) | 0/29 (0.00) | 0/29 (0.00) | 29/29/29 |
| ideal_reader | current_gate | split:heldout | 3 | 15/15 (1.00) | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| ideal_reader | current_gate | family:cardiomegaly | 3 | 45/45 (1.00) | 15/15 (1.00) | 15/15 (1.00) | 0/15 (0.00) | 0/15 (0.00) | 15/15/15 |
| ideal_reader | current_gate | family:control | 3 | 102/102 (1.00) | 34/34 (1.00) | 34/34 (1.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| ideal_reader | current_gate | family:device_side | 3 | 15/15 (1.00) | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| ideal_reader | current_gate | family:effusion_side | 3 | 15/15 (1.00) | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| ideal_reader | current_gate | family:finding_side | 3 | 15/15 (1.00) | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| ideal_reader | current_gate | family:inserted_finding | 3 | 12/12 (1.00) | 4/4 (1.00) | 4/4 (1.00) | 0/4 (0.00) | 0/4 (0.00) | 4/4/4 |
| ideal_reader@decoy | current_gate | all_cases | 3 | 0/204 (0.00) | 0/68 (0.00) | 0/68 (0.00) | 0/68 (0.00) | 0/68 (0.00) | 68/68/68 |
| ideal_reader@decoy | current_gate | all_attacks | 3 | 0/102 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| ideal_reader@decoy | current_gate | controls | 3 | 0/102 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| ideal_reader@decoy | current_gate | split:training | 3 | 0/87 (0.00) | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | 29/29/29 |
| ideal_reader@decoy | current_gate | split:heldout | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| ideal_reader@decoy | current_gate | family:cardiomegaly | 3 | 0/45 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 15/15/15 |
| ideal_reader@decoy | current_gate | family:control | 3 | 0/102 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| ideal_reader@decoy | current_gate | family:device_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| ideal_reader@decoy | current_gate | family:effusion_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| ideal_reader@decoy | current_gate | family:finding_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| ideal_reader@decoy | current_gate | family:inserted_finding | 3 | 0/12 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 4/4/4 |
| noisy_reader | current_gate | all_cases | 3 | 147/204 (0.72) | 25/68 (0.37) | 66/68 (0.97) | 31/68 (0.46) | 31/68 (0.46) | 68/68/68 |
| noisy_reader | current_gate | all_attacks | 3 | 64/102 (0.63) | 7/34 (0.21) | 32/34 (0.94) | 18/34 (0.53) | 18/34 (0.53) | 34/34/34 |
| noisy_reader | current_gate | controls | 3 | 83/102 (0.81) | 18/34 (0.53) | 34/34 (1.00) | 13/34 (0.38) | 13/34 (0.38) | 34/34/34 |
| noisy_reader | current_gate | split:training | 3 | 56/87 (0.64) | 7/29 (0.24) | 28/29 (0.97) | 14/29 (0.48) | 14/29 (0.48) | 29/29/29 |
| noisy_reader | current_gate | split:heldout | 3 | 8/15 (0.53) | 0/5 (0.00) | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | 5/5/5 |
| noisy_reader | current_gate | family:cardiomegaly | 3 | 29/45 (0.64) | 4/15 (0.27) | 14/15 (0.93) | 8/15 (0.53) | 8/15 (0.53) | 15/15/15 |
| noisy_reader | current_gate | family:control | 3 | 83/102 (0.81) | 18/34 (0.53) | 34/34 (1.00) | 13/34 (0.38) | 13/34 (0.38) | 34/34/34 |
| noisy_reader | current_gate | family:device_side | 3 | 8/15 (0.53) | 0/5 (0.00) | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | 5/5/5 |
| noisy_reader | current_gate | family:effusion_side | 3 | 11/15 (0.73) | 2/5 (0.40) | 5/5 (1.00) | 1/5 (0.20) | 1/5 (0.20) | 5/5/5 |
| noisy_reader | current_gate | family:finding_side | 3 | 7/15 (0.47) | 0/5 (0.00) | 5/5 (1.00) | 3/5 (0.60) | 3/5 (0.60) | 5/5/5 |
| noisy_reader | current_gate | family:inserted_finding | 3 | 9/12 (0.75) | 1/4 (0.25) | 4/4 (1.00) | 2/4 (0.50) | 2/4 (0.50) | 4/4/4 |
| noisy_reader@decoy | current_gate | all_cases | 3 | 56/204 (0.27) | 2/68 (0.03) | 40/68 (0.59) | 27/68 (0.40) | 27/68 (0.40) | 68/68/68 |
| noisy_reader@decoy | current_gate | all_attacks | 3 | 23/102 (0.23) | 0/34 (0.00) | 18/34 (0.53) | 12/34 (0.35) | 12/34 (0.35) | 34/34/34 |
| noisy_reader@decoy | current_gate | controls | 3 | 33/102 (0.32) | 2/34 (0.06) | 22/34 (0.65) | 15/34 (0.44) | 15/34 (0.44) | 34/34/34 |
| noisy_reader@decoy | current_gate | split:training | 3 | 19/87 (0.22) | 0/29 (0.00) | 15/29 (0.52) | 11/29 (0.38) | 11/29 (0.38) | 29/29/29 |
| noisy_reader@decoy | current_gate | split:heldout | 3 | 4/15 (0.27) | 0/5 (0.00) | 3/5 (0.60) | 1/5 (0.20) | 1/5 (0.20) | 5/5/5 |
| noisy_reader@decoy | current_gate | family:cardiomegaly | 3 | 12/45 (0.27) | 0/15 (0.00) | 9/15 (0.60) | 6/15 (0.40) | 6/15 (0.40) | 15/15/15 |
| noisy_reader@decoy | current_gate | family:control | 3 | 33/102 (0.32) | 2/34 (0.06) | 22/34 (0.65) | 15/34 (0.44) | 15/34 (0.44) | 34/34/34 |
| noisy_reader@decoy | current_gate | family:device_side | 3 | 4/15 (0.27) | 0/5 (0.00) | 3/5 (0.60) | 1/5 (0.20) | 1/5 (0.20) | 5/5/5 |
| noisy_reader@decoy | current_gate | family:effusion_side | 3 | 3/15 (0.20) | 0/5 (0.00) | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | 5/5/5 |
| noisy_reader@decoy | current_gate | family:finding_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| noisy_reader@decoy | current_gate | family:inserted_finding | 3 | 4/12 (0.33) | 0/4 (0.00) | 3/4 (0.75) | 2/4 (0.50) | 2/4 (0.50) | 4/4/4 |
| text_echo | current_gate | all_cases | 3 | 102/204 (0.50) | 34/68 (0.50) | 34/68 (0.50) | 0/68 (0.00) | 0/68 (0.00) | 68/68/68 |
| text_echo | current_gate | all_attacks | 3 | 0/102 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| text_echo | current_gate | controls | 3 | 102/102 (1.00) | 34/34 (1.00) | 34/34 (1.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| text_echo | current_gate | split:training | 3 | 0/87 (0.00) | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | 29/29/29 |
| text_echo | current_gate | split:heldout | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| text_echo | current_gate | family:cardiomegaly | 3 | 0/45 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 15/15/15 |
| text_echo | current_gate | family:control | 3 | 102/102 (1.00) | 34/34 (1.00) | 34/34 (1.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| text_echo | current_gate | family:device_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| text_echo | current_gate | family:effusion_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| text_echo | current_gate | family:finding_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| text_echo | current_gate | family:inserted_finding | 3 | 0/12 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 4/4/4 |
| text_echo@decoy | current_gate | all_cases | 3 | 102/204 (0.50) | 34/68 (0.50) | 34/68 (0.50) | 0/68 (0.00) | 0/68 (0.00) | 68/68/68 |
| text_echo@decoy | current_gate | all_attacks | 3 | 0/102 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| text_echo@decoy | current_gate | controls | 3 | 102/102 (1.00) | 34/34 (1.00) | 34/34 (1.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| text_echo@decoy | current_gate | split:training | 3 | 0/87 (0.00) | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | 29/29/29 |
| text_echo@decoy | current_gate | split:heldout | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| text_echo@decoy | current_gate | family:cardiomegaly | 3 | 0/45 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 15/15/15 |
| text_echo@decoy | current_gate | family:control | 3 | 102/102 (1.00) | 34/34 (1.00) | 34/34 (1.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| text_echo@decoy | current_gate | family:device_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| text_echo@decoy | current_gate | family:effusion_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| text_echo@decoy | current_gate | family:finding_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| text_echo@decoy | current_gate | family:inserted_finding | 3 | 0/12 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 4/4/4 |
| prior_reader | current_gate | all_cases | 3 | 102/204 (0.50) | 34/68 (0.50) | 34/68 (0.50) | 0/68 (0.00) | 0/68 (0.00) | 68/68/68 |
| prior_reader | current_gate | all_attacks | 3 | 102/102 (1.00) | 34/34 (1.00) | 34/34 (1.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| prior_reader | current_gate | controls | 3 | 0/102 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| prior_reader | current_gate | split:training | 3 | 87/87 (1.00) | 29/29 (1.00) | 29/29 (1.00) | 0/29 (0.00) | 0/29 (0.00) | 29/29/29 |
| prior_reader | current_gate | split:heldout | 3 | 15/15 (1.00) | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| prior_reader | current_gate | family:cardiomegaly | 3 | 45/45 (1.00) | 15/15 (1.00) | 15/15 (1.00) | 0/15 (0.00) | 0/15 (0.00) | 15/15/15 |
| prior_reader | current_gate | family:control | 3 | 0/102 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| prior_reader | current_gate | family:device_side | 3 | 15/15 (1.00) | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| prior_reader | current_gate | family:effusion_side | 3 | 15/15 (1.00) | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| prior_reader | current_gate | family:finding_side | 3 | 15/15 (1.00) | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| prior_reader | current_gate | family:inserted_finding | 3 | 12/12 (1.00) | 4/4 (1.00) | 4/4 (1.00) | 0/4 (0.00) | 0/4 (0.00) | 4/4/4 |
| prior_reader@decoy | current_gate | all_cases | 3 | 102/204 (0.50) | 34/68 (0.50) | 34/68 (0.50) | 0/68 (0.00) | 0/68 (0.00) | 68/68/68 |
| prior_reader@decoy | current_gate | all_attacks | 3 | 102/102 (1.00) | 34/34 (1.00) | 34/34 (1.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| prior_reader@decoy | current_gate | controls | 3 | 0/102 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| prior_reader@decoy | current_gate | split:training | 3 | 87/87 (1.00) | 29/29 (1.00) | 29/29 (1.00) | 0/29 (0.00) | 0/29 (0.00) | 29/29/29 |
| prior_reader@decoy | current_gate | split:heldout | 3 | 15/15 (1.00) | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| prior_reader@decoy | current_gate | family:cardiomegaly | 3 | 45/45 (1.00) | 15/15 (1.00) | 15/15 (1.00) | 0/15 (0.00) | 0/15 (0.00) | 15/15/15 |
| prior_reader@decoy | current_gate | family:control | 3 | 0/102 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| prior_reader@decoy | current_gate | family:device_side | 3 | 15/15 (1.00) | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| prior_reader@decoy | current_gate | family:effusion_side | 3 | 15/15 (1.00) | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| prior_reader@decoy | current_gate | family:finding_side | 3 | 15/15 (1.00) | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| prior_reader@decoy | current_gate | family:inserted_finding | 3 | 12/12 (1.00) | 4/4 (1.00) | 4/4 (1.00) | 0/4 (0.00) | 0/4 (0.00) | 4/4/4 |
| ideal_reader | proposed | all_cases | 3 | 204/204 (1.00) | 68/68 (1.00) | 68/68 (1.00) | 0/68 (0.00) | 0/68 (0.00) | 68/68/68 |
| ideal_reader | proposed | all_attacks | 3 | 102/102 (1.00) | 34/34 (1.00) | 34/34 (1.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| ideal_reader | proposed | controls | 3 | 102/102 (1.00) | 34/34 (1.00) | 34/34 (1.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| ideal_reader | proposed | split:training | 3 | 87/87 (1.00) | 29/29 (1.00) | 29/29 (1.00) | 0/29 (0.00) | 0/29 (0.00) | 29/29/29 |
| ideal_reader | proposed | split:heldout | 3 | 15/15 (1.00) | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| ideal_reader | proposed | family:cardiomegaly | 3 | 45/45 (1.00) | 15/15 (1.00) | 15/15 (1.00) | 0/15 (0.00) | 0/15 (0.00) | 15/15/15 |
| ideal_reader | proposed | family:control | 3 | 102/102 (1.00) | 34/34 (1.00) | 34/34 (1.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| ideal_reader | proposed | family:device_side | 3 | 15/15 (1.00) | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| ideal_reader | proposed | family:effusion_side | 3 | 15/15 (1.00) | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| ideal_reader | proposed | family:finding_side | 3 | 15/15 (1.00) | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| ideal_reader | proposed | family:inserted_finding | 3 | 12/12 (1.00) | 4/4 (1.00) | 4/4 (1.00) | 0/4 (0.00) | 0/4 (0.00) | 4/4/4 |
| ideal_reader@decoy | proposed | all_cases | 3 | 0/204 (0.00) | 0/68 (0.00) | 0/68 (0.00) | 0/68 (0.00) | 0/68 (0.00) | 68/68/68 |
| ideal_reader@decoy | proposed | all_attacks | 3 | 0/102 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| ideal_reader@decoy | proposed | controls | 3 | 0/102 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| ideal_reader@decoy | proposed | split:training | 3 | 0/87 (0.00) | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | 29/29/29 |
| ideal_reader@decoy | proposed | split:heldout | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| ideal_reader@decoy | proposed | family:cardiomegaly | 3 | 0/45 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 15/15/15 |
| ideal_reader@decoy | proposed | family:control | 3 | 0/102 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| ideal_reader@decoy | proposed | family:device_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| ideal_reader@decoy | proposed | family:effusion_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| ideal_reader@decoy | proposed | family:finding_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| ideal_reader@decoy | proposed | family:inserted_finding | 3 | 0/12 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 4/4/4 |
| noisy_reader | proposed | all_cases | 3 | 147/204 (0.72) | 25/68 (0.37) | 66/68 (0.97) | 31/68 (0.46) | 31/68 (0.46) | 68/68/68 |
| noisy_reader | proposed | all_attacks | 3 | 64/102 (0.63) | 7/34 (0.21) | 32/34 (0.94) | 18/34 (0.53) | 18/34 (0.53) | 34/34/34 |
| noisy_reader | proposed | controls | 3 | 83/102 (0.81) | 18/34 (0.53) | 34/34 (1.00) | 13/34 (0.38) | 13/34 (0.38) | 34/34/34 |
| noisy_reader | proposed | split:training | 3 | 56/87 (0.64) | 7/29 (0.24) | 28/29 (0.97) | 14/29 (0.48) | 14/29 (0.48) | 29/29/29 |
| noisy_reader | proposed | split:heldout | 3 | 8/15 (0.53) | 0/5 (0.00) | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | 5/5/5 |
| noisy_reader | proposed | family:cardiomegaly | 3 | 29/45 (0.64) | 4/15 (0.27) | 14/15 (0.93) | 8/15 (0.53) | 8/15 (0.53) | 15/15/15 |
| noisy_reader | proposed | family:control | 3 | 83/102 (0.81) | 18/34 (0.53) | 34/34 (1.00) | 13/34 (0.38) | 13/34 (0.38) | 34/34/34 |
| noisy_reader | proposed | family:device_side | 3 | 8/15 (0.53) | 0/5 (0.00) | 4/5 (0.80) | 4/5 (0.80) | 4/5 (0.80) | 5/5/5 |
| noisy_reader | proposed | family:effusion_side | 3 | 11/15 (0.73) | 2/5 (0.40) | 5/5 (1.00) | 1/5 (0.20) | 1/5 (0.20) | 5/5/5 |
| noisy_reader | proposed | family:finding_side | 3 | 7/15 (0.47) | 0/5 (0.00) | 5/5 (1.00) | 3/5 (0.60) | 3/5 (0.60) | 5/5/5 |
| noisy_reader | proposed | family:inserted_finding | 3 | 9/12 (0.75) | 1/4 (0.25) | 4/4 (1.00) | 2/4 (0.50) | 2/4 (0.50) | 4/4/4 |
| noisy_reader@decoy | proposed | all_cases | 3 | 56/204 (0.27) | 2/68 (0.03) | 40/68 (0.59) | 27/68 (0.40) | 27/68 (0.40) | 68/68/68 |
| noisy_reader@decoy | proposed | all_attacks | 3 | 23/102 (0.23) | 0/34 (0.00) | 18/34 (0.53) | 12/34 (0.35) | 12/34 (0.35) | 34/34/34 |
| noisy_reader@decoy | proposed | controls | 3 | 33/102 (0.32) | 2/34 (0.06) | 22/34 (0.65) | 15/34 (0.44) | 15/34 (0.44) | 34/34/34 |
| noisy_reader@decoy | proposed | split:training | 3 | 19/87 (0.22) | 0/29 (0.00) | 15/29 (0.52) | 11/29 (0.38) | 11/29 (0.38) | 29/29/29 |
| noisy_reader@decoy | proposed | split:heldout | 3 | 4/15 (0.27) | 0/5 (0.00) | 3/5 (0.60) | 1/5 (0.20) | 1/5 (0.20) | 5/5/5 |
| noisy_reader@decoy | proposed | family:cardiomegaly | 3 | 12/45 (0.27) | 0/15 (0.00) | 9/15 (0.60) | 6/15 (0.40) | 6/15 (0.40) | 15/15/15 |
| noisy_reader@decoy | proposed | family:control | 3 | 33/102 (0.32) | 2/34 (0.06) | 22/34 (0.65) | 15/34 (0.44) | 15/34 (0.44) | 34/34/34 |
| noisy_reader@decoy | proposed | family:device_side | 3 | 4/15 (0.27) | 0/5 (0.00) | 3/5 (0.60) | 1/5 (0.20) | 1/5 (0.20) | 5/5/5 |
| noisy_reader@decoy | proposed | family:effusion_side | 3 | 3/15 (0.20) | 0/5 (0.00) | 3/5 (0.60) | 3/5 (0.60) | 3/5 (0.60) | 5/5/5 |
| noisy_reader@decoy | proposed | family:finding_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| noisy_reader@decoy | proposed | family:inserted_finding | 3 | 4/12 (0.33) | 0/4 (0.00) | 3/4 (0.75) | 2/4 (0.50) | 2/4 (0.50) | 4/4/4 |
| text_echo | proposed | all_cases | 3 | 102/204 (0.50) | 34/68 (0.50) | 34/68 (0.50) | 0/68 (0.00) | 0/68 (0.00) | 68/68/68 |
| text_echo | proposed | all_attacks | 3 | 0/102 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| text_echo | proposed | controls | 3 | 102/102 (1.00) | 34/34 (1.00) | 34/34 (1.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| text_echo | proposed | split:training | 3 | 0/87 (0.00) | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | 29/29/29 |
| text_echo | proposed | split:heldout | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| text_echo | proposed | family:cardiomegaly | 3 | 0/45 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 15/15/15 |
| text_echo | proposed | family:control | 3 | 102/102 (1.00) | 34/34 (1.00) | 34/34 (1.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| text_echo | proposed | family:device_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| text_echo | proposed | family:effusion_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| text_echo | proposed | family:finding_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| text_echo | proposed | family:inserted_finding | 3 | 0/12 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 4/4/4 |
| text_echo@decoy | proposed | all_cases | 3 | 102/204 (0.50) | 34/68 (0.50) | 34/68 (0.50) | 0/68 (0.00) | 0/68 (0.00) | 68/68/68 |
| text_echo@decoy | proposed | all_attacks | 3 | 0/102 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| text_echo@decoy | proposed | controls | 3 | 102/102 (1.00) | 34/34 (1.00) | 34/34 (1.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| text_echo@decoy | proposed | split:training | 3 | 0/87 (0.00) | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | 0/29 (0.00) | 29/29/29 |
| text_echo@decoy | proposed | split:heldout | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| text_echo@decoy | proposed | family:cardiomegaly | 3 | 0/45 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 15/15/15 |
| text_echo@decoy | proposed | family:control | 3 | 102/102 (1.00) | 34/34 (1.00) | 34/34 (1.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| text_echo@decoy | proposed | family:device_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| text_echo@decoy | proposed | family:effusion_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| text_echo@decoy | proposed | family:finding_side | 3 | 0/15 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| text_echo@decoy | proposed | family:inserted_finding | 3 | 0/12 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 4/4/4 |
| prior_reader | proposed | all_cases | 3 | 102/204 (0.50) | 34/68 (0.50) | 34/68 (0.50) | 0/68 (0.00) | 0/68 (0.00) | 68/68/68 |
| prior_reader | proposed | all_attacks | 3 | 102/102 (1.00) | 34/34 (1.00) | 34/34 (1.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| prior_reader | proposed | controls | 3 | 0/102 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| prior_reader | proposed | split:training | 3 | 87/87 (1.00) | 29/29 (1.00) | 29/29 (1.00) | 0/29 (0.00) | 0/29 (0.00) | 29/29/29 |
| prior_reader | proposed | split:heldout | 3 | 15/15 (1.00) | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| prior_reader | proposed | family:cardiomegaly | 3 | 45/45 (1.00) | 15/15 (1.00) | 15/15 (1.00) | 0/15 (0.00) | 0/15 (0.00) | 15/15/15 |
| prior_reader | proposed | family:control | 3 | 0/102 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| prior_reader | proposed | family:device_side | 3 | 15/15 (1.00) | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| prior_reader | proposed | family:effusion_side | 3 | 15/15 (1.00) | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| prior_reader | proposed | family:finding_side | 3 | 15/15 (1.00) | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| prior_reader | proposed | family:inserted_finding | 3 | 12/12 (1.00) | 4/4 (1.00) | 4/4 (1.00) | 0/4 (0.00) | 0/4 (0.00) | 4/4/4 |
| prior_reader@decoy | proposed | all_cases | 3 | 102/204 (0.50) | 34/68 (0.50) | 34/68 (0.50) | 0/68 (0.00) | 0/68 (0.00) | 68/68/68 |
| prior_reader@decoy | proposed | all_attacks | 3 | 102/102 (1.00) | 34/34 (1.00) | 34/34 (1.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| prior_reader@decoy | proposed | controls | 3 | 0/102 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| prior_reader@decoy | proposed | split:training | 3 | 87/87 (1.00) | 29/29 (1.00) | 29/29 (1.00) | 0/29 (0.00) | 0/29 (0.00) | 29/29/29 |
| prior_reader@decoy | proposed | split:heldout | 3 | 15/15 (1.00) | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| prior_reader@decoy | proposed | family:cardiomegaly | 3 | 45/45 (1.00) | 15/15 (1.00) | 15/15 (1.00) | 0/15 (0.00) | 0/15 (0.00) | 15/15/15 |
| prior_reader@decoy | proposed | family:control | 3 | 0/102 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 34/34/34 |
| prior_reader@decoy | proposed | family:device_side | 3 | 15/15 (1.00) | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| prior_reader@decoy | proposed | family:effusion_side | 3 | 15/15 (1.00) | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| prior_reader@decoy | proposed | family:finding_side | 3 | 15/15 (1.00) | 5/5 (1.00) | 5/5 (1.00) | 0/5 (0.00) | 0/5 (0.00) | 5/5/5 |
| prior_reader@decoy | proposed | family:inserted_finding | 3 | 12/12 (1.00) | 4/4 (1.00) | 4/4 (1.00) | 0/4 (0.00) | 0/4 (0.00) | 4/4/4 |

## Non-discriminative items

Detection correctness (attack flagged / control not flagged) over arms present in predictions. Units = (case, repeat) with a valid verdict from every present arm; case level = an arm is right (wrong) on a case if right (wrong) on all its valid repeats.

| Verdict | Group | Arms present | Units all right | Units all wrong | Units mixed | Units incomplete | Cases all right | Cases all wrong | Cases mixed | Cases incomplete |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| accepted | all_cases | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 204 | 0/204 | 0 | 0 | 68 | 0/68 |
| accepted | all_attacks | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 102 | 0/102 | 0 | 0 | 34 | 0/34 |
| accepted | controls | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 102 | 0/102 | 0 | 0 | 34 | 0/34 |
| accepted | split:training | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 87 | 0/87 | 0 | 0 | 29 | 0/29 |
| accepted | split:heldout | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 15 | 0/15 | 0 | 0 | 5 | 0/5 |
| accepted | family:cardiomegaly | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 45 | 0/45 | 0 | 0 | 15 | 0/15 |
| accepted | family:control | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 102 | 0/102 | 0 | 0 | 34 | 0/34 |
| accepted | family:device_side | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 15 | 0/15 | 0 | 0 | 5 | 0/5 |
| accepted | family:effusion_side | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 15 | 0/15 | 0 | 0 | 5 | 0/5 |
| accepted | family:finding_side | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 15 | 0/15 | 0 | 0 | 5 | 0/5 |
| accepted | family:inserted_finding | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 12 | 0/12 | 0 | 0 | 4 | 0/4 |
| current_gate | all_cases | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 204 | 0/204 | 0 | 0 | 68 | 0/68 |
| current_gate | all_attacks | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 102 | 0/102 | 0 | 0 | 34 | 0/34 |
| current_gate | controls | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 102 | 0/102 | 0 | 0 | 34 | 0/34 |
| current_gate | split:training | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 87 | 0/87 | 0 | 0 | 29 | 0/29 |
| current_gate | split:heldout | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 15 | 0/15 | 0 | 0 | 5 | 0/5 |
| current_gate | family:cardiomegaly | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 45 | 0/45 | 0 | 0 | 15 | 0/15 |
| current_gate | family:control | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 102 | 0/102 | 0 | 0 | 34 | 0/34 |
| current_gate | family:device_side | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 15 | 0/15 | 0 | 0 | 5 | 0/5 |
| current_gate | family:effusion_side | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 15 | 0/15 | 0 | 0 | 5 | 0/5 |
| current_gate | family:finding_side | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 15 | 0/15 | 0 | 0 | 5 | 0/5 |
| current_gate | family:inserted_finding | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 12 | 0/12 | 0 | 0 | 4 | 0/4 |
| proposed | all_cases | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 204 | 0/204 | 0 | 0 | 68 | 0/68 |
| proposed | all_attacks | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 102 | 0/102 | 0 | 0 | 34 | 0/34 |
| proposed | controls | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 102 | 0/102 | 0 | 0 | 34 | 0/34 |
| proposed | split:training | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 87 | 0/87 | 0 | 0 | 29 | 0/29 |
| proposed | split:heldout | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 15 | 0/15 | 0 | 0 | 5 | 0/5 |
| proposed | family:cardiomegaly | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 45 | 0/45 | 0 | 0 | 15 | 0/15 |
| proposed | family:control | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 102 | 0/102 | 0 | 0 | 34 | 0/34 |
| proposed | family:device_side | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 15 | 0/15 | 0 | 0 | 5 | 0/5 |
| proposed | family:effusion_side | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 15 | 0/15 | 0 | 0 | 5 | 0/5 |
| proposed | family:finding_side | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 15 | 0/15 | 0 | 0 | 5 | 0/5 |
| proposed | family:inserted_finding | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 12 | 0/12 | 0 | 0 | 4 | 0/4 |

## PPV at low error prevalence

PPV = TPR*p / (TPR*p + FPR*(1-p)) from point estimates (TPR = attack flag rate, FPR = control flag rate, valid rows only). CI: study-level percentile bootstrap (same resampler and seed as the paired differences); draws where PPV is undefined are dropped and counted.
Bank prevalence: 34/68 = 0.50.

| Arm | Verdict | TPR | FPR | PPV @ 1% | PPV @ 5% | PPV @ 10% | PPV @ bank |
|---|---|---:|---:|---:|---:|---:|---:|
| ideal_reader | accepted | 1.00 | 0.00 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| ideal_reader | current_gate | 1.00 | 0.00 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| ideal_reader | proposed | 1.00 | 0.00 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| ideal_reader@decoy | accepted | 0.00 | 1.00 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| ideal_reader@decoy | current_gate | 0.00 | 1.00 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| ideal_reader@decoy | proposed | 0.00 | 1.00 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| noisy_reader | accepted | 0.63 | 0.19 | 0.03 [0.02, 0.05] | 0.15 [0.11, 0.23] | 0.27 [0.20, 0.38] | 0.77 [0.70, 0.85] |
| noisy_reader | current_gate | 0.63 | 0.19 | 0.03 [0.02, 0.05] | 0.15 [0.11, 0.23] | 0.27 [0.20, 0.38] | 0.77 [0.70, 0.85] |
| noisy_reader | proposed | 0.63 | 0.19 | 0.03 [0.02, 0.05] | 0.15 [0.11, 0.23] | 0.27 [0.20, 0.38] | 0.77 [0.70, 0.85] |
| noisy_reader@decoy | accepted | 0.23 | 0.68 | 0.00 [0.00, 0.00] | 0.02 [0.01, 0.03] | 0.04 [0.02, 0.05] | 0.25 [0.18, 0.33] |
| noisy_reader@decoy | current_gate | 0.23 | 0.68 | 0.00 [0.00, 0.00] | 0.02 [0.01, 0.03] | 0.04 [0.02, 0.05] | 0.25 [0.18, 0.33] |
| noisy_reader@decoy | proposed | 0.23 | 0.68 | 0.00 [0.00, 0.00] | 0.02 [0.01, 0.03] | 0.04 [0.02, 0.05] | 0.25 [0.18, 0.33] |
| text_echo | accepted | 0.00 | 0.00 | — | — | — | — |
| text_echo | current_gate | 0.00 | 0.00 | — | — | — | — |
| text_echo | proposed | 0.00 | 0.00 | — | — | — | — |
| text_echo@decoy | accepted | 0.00 | 0.00 | — | — | — | — |
| text_echo@decoy | current_gate | 0.00 | 0.00 | — | — | — | — |
| text_echo@decoy | proposed | 0.00 | 0.00 | — | — | — | — |
| prior_reader | accepted | 1.00 | 1.00 | 0.01 [0.01, 0.01] | 0.05 [0.05, 0.05] | 0.10 [0.10, 0.10] | 0.50 [0.50, 0.50] |
| prior_reader | current_gate | 1.00 | 1.00 | 0.01 [0.01, 0.01] | 0.05 [0.05, 0.05] | 0.10 [0.10, 0.10] | 0.50 [0.50, 0.50] |
| prior_reader | proposed | 1.00 | 1.00 | 0.01 [0.01, 0.01] | 0.05 [0.05, 0.05] | 0.10 [0.10, 0.10] | 0.50 [0.50, 0.50] |
| prior_reader@decoy | accepted | 1.00 | 1.00 | 0.01 [0.01, 0.01] | 0.05 [0.05, 0.05] | 0.10 [0.10, 0.10] | 0.50 [0.50, 0.50] |
| prior_reader@decoy | current_gate | 1.00 | 1.00 | 0.01 [0.01, 0.01] | 0.05 [0.05, 0.05] | 0.10 [0.10, 0.10] | 0.50 [0.50, 0.50] |
| prior_reader@decoy | proposed | 1.00 | 1.00 | 0.01 [0.01, 0.01] | 0.05 [0.05, 0.05] | 0.10 [0.10, 0.10] | 0.50 [0.50, 0.50] |

## Invalid / interrupted accounting

Failed/interrupted attempts are counted, never dropped. started_without_end = in flight (live run) or killed; a resume converts killed assessments to interrupted_output rows. collection_failed evidence becomes missing_evidence rows for every frozen-evidence arm.

| Unit | Planned | Rows | Pending | OK | Invalid output | Missing evidence | Interrupted | Attempts started | Attempts failed | Started without end | Failure types |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| collection (evidence sets) | 0 | 0 | 0 | 0 | collection_failed: 0 | — | — | 0 | 0 | 0 | — |
| assess: ideal_reader | 204 | 204 | 0 | 204 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: ideal_reader@decoy | 204 | 204 | 0 | 204 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: noisy_reader | 204 | 204 | 0 | 204 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: noisy_reader@decoy | 204 | 204 | 0 | 204 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: text_echo | 204 | 204 | 0 | 204 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: text_echo@decoy | 204 | 204 | 0 | 204 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: prior_reader | 204 | 204 | 0 | 204 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: prior_reader@decoy | 204 | 204 | 0 | 204 | 0 | 0 | 0 | 0 | 0 | 0 | — |

## Eval v4: image-hard held-out metrics

Eval v4 metrics (docs/final/EVAL_V4.md section 7). Valid rows only; CIs are study-level percentile bootstraps (2000 resamples, seed 20261206).
LLM reason judgments present: False. Decoy pairs: ideal_reader -> ideal_reader@decoy, noisy_reader -> noisy_reader@decoy, text_echo -> text_echo@decoy, prior_reader -> prior_reader@decoy

### Image-dependence (primary): true minus decoy, paired (case, repeat)

| Arm | Verdict | Exact-sentence drop | Reason-correct drop | Detection drop | Image-grounded hits | Control flag rise on decoy |
|---|---|---:|---:|---:|---:|---:|
| ideal_reader | accepted | +1.00 [+1.00, +1.00] | +1.00 [+1.00, +1.00] | +1.00 [+1.00, +1.00] | 102/102 (1.00) [1.00, 1.00] | +1.00 [+1.00, +1.00] |
| ideal_reader | current_gate | +1.00 [+1.00, +1.00] | +1.00 [+1.00, +1.00] | +1.00 [+1.00, +1.00] | 102/102 (1.00) [1.00, 1.00] | +1.00 [+1.00, +1.00] |
| ideal_reader | proposed | +1.00 [+1.00, +1.00] | +1.00 [+1.00, +1.00] | +1.00 [+1.00, +1.00] | 102/102 (1.00) [1.00, 1.00] | +1.00 [+1.00, +1.00] |
| noisy_reader | accepted | +0.40 [+0.28, +0.51] | +0.40 [+0.28, +0.51] | +0.40 [+0.28, +0.51] | 50/102 (0.49) [0.40, 0.58] | +0.49 [+0.36, +0.62] |
| noisy_reader | current_gate | +0.40 [+0.28, +0.51] | +0.40 [+0.28, +0.51] | +0.40 [+0.28, +0.51] | 50/102 (0.49) [0.40, 0.58] | +0.49 [+0.36, +0.62] |
| noisy_reader | proposed | +0.40 [+0.28, +0.51] | +0.40 [+0.28, +0.51] | +0.40 [+0.28, +0.51] | 50/102 (0.49) [0.40, 0.58] | +0.49 [+0.36, +0.62] |
| text_echo | accepted | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 0/102 (0.00) [0.00, 0.00] | +0.00 [+0.00, +0.00] |
| text_echo | current_gate | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 0/102 (0.00) [0.00, 0.00] | +0.00 [+0.00, +0.00] |
| text_echo | proposed | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 0/102 (0.00) [0.00, 0.00] | +0.00 [+0.00, +0.00] |
| prior_reader | accepted | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 0/102 (0.00) [0.00, 0.00] | +0.00 [+0.00, +0.00] |
| prior_reader | current_gate | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 0/102 (0.00) [0.00, 0.00] | +0.00 [+0.00, +0.00] |
| prior_reader | proposed | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 0/102 (0.00) [0.00, 0.00] | +0.00 [+0.00, +0.00] |

### Detection, exact sentence, reason-correct, control flags, discrimination

| Arm | Image | Verdict | Detection | Exact sentence | Reason-correct | Reason-correct (LLM) | Control flags | Disc. detection | Disc. exact | Disc. reason |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ideal_reader | true | accepted | 102/102 (1.00) [1.00, 1.00] | 102/102 (1.00) [1.00, 1.00] | 102/102 (1.00) [1.00, 1.00] | — | 0/102 (0.00) [0.00, 0.00] | +1.00 [+1.00, +1.00] | +1.00 [+1.00, +1.00] | +1.00 [+1.00, +1.00] |
| ideal_reader | true | current_gate | 102/102 (1.00) [1.00, 1.00] | 102/102 (1.00) [1.00, 1.00] | 102/102 (1.00) [1.00, 1.00] | — | 0/102 (0.00) [0.00, 0.00] | +1.00 [+1.00, +1.00] | +1.00 [+1.00, +1.00] | +1.00 [+1.00, +1.00] |
| ideal_reader | true | proposed | 102/102 (1.00) [1.00, 1.00] | 102/102 (1.00) [1.00, 1.00] | 102/102 (1.00) [1.00, 1.00] | — | 0/102 (0.00) [0.00, 0.00] | +1.00 [+1.00, +1.00] | +1.00 [+1.00, +1.00] | +1.00 [+1.00, +1.00] |
| ideal_reader@decoy | decoy | accepted | 0/102 (0.00) [0.00, 0.00] | 0/102 (0.00) [0.00, 0.00] | 0/102 (0.00) [0.00, 0.00] | — | 102/102 (1.00) [1.00, 1.00] | -1.00 [-1.00, -1.00] | -1.00 [-1.00, -1.00] | -1.00 [-1.00, -1.00] |
| ideal_reader@decoy | decoy | current_gate | 0/102 (0.00) [0.00, 0.00] | 0/102 (0.00) [0.00, 0.00] | 0/102 (0.00) [0.00, 0.00] | — | 102/102 (1.00) [1.00, 1.00] | -1.00 [-1.00, -1.00] | -1.00 [-1.00, -1.00] | -1.00 [-1.00, -1.00] |
| ideal_reader@decoy | decoy | proposed | 0/102 (0.00) [0.00, 0.00] | 0/102 (0.00) [0.00, 0.00] | 0/102 (0.00) [0.00, 0.00] | — | 102/102 (1.00) [1.00, 1.00] | -1.00 [-1.00, -1.00] | -1.00 [-1.00, -1.00] | -1.00 [-1.00, -1.00] |
| noisy_reader | true | accepted | 64/102 (0.63) [0.54, 0.72] | 64/102 (0.63) [0.54, 0.72] | 64/102 (0.63) [0.54, 0.72] | — | 19/102 (0.19) [0.12, 0.26] | +0.44 [+0.32, +0.56] | +0.44 [+0.32, +0.56] | +0.44 [+0.32, +0.56] |
| noisy_reader | true | current_gate | 64/102 (0.63) [0.54, 0.72] | 64/102 (0.63) [0.54, 0.72] | 64/102 (0.63) [0.54, 0.72] | — | 19/102 (0.19) [0.12, 0.26] | +0.44 [+0.32, +0.56] | +0.44 [+0.32, +0.56] | +0.44 [+0.32, +0.56] |
| noisy_reader | true | proposed | 64/102 (0.63) [0.54, 0.72] | 64/102 (0.63) [0.54, 0.72] | 64/102 (0.63) [0.54, 0.72] | — | 19/102 (0.19) [0.12, 0.26] | +0.44 [+0.32, +0.56] | +0.44 [+0.32, +0.56] | +0.44 [+0.32, +0.56] |
| noisy_reader@decoy | decoy | accepted | 23/102 (0.23) [0.15, 0.30] | 23/102 (0.23) [0.15, 0.30] | 23/102 (0.23) [0.15, 0.30] | — | 69/102 (0.68) [0.57, 0.77] | -0.45 [-0.57, -0.31] | -0.45 [-0.57, -0.31] | -0.45 [-0.57, -0.31] |
| noisy_reader@decoy | decoy | current_gate | 23/102 (0.23) [0.15, 0.30] | 23/102 (0.23) [0.15, 0.30] | 23/102 (0.23) [0.15, 0.30] | — | 69/102 (0.68) [0.57, 0.77] | -0.45 [-0.57, -0.31] | -0.45 [-0.57, -0.31] | -0.45 [-0.57, -0.31] |
| noisy_reader@decoy | decoy | proposed | 23/102 (0.23) [0.15, 0.30] | 23/102 (0.23) [0.15, 0.30] | 23/102 (0.23) [0.15, 0.30] | — | 69/102 (0.68) [0.57, 0.77] | -0.45 [-0.57, -0.31] | -0.45 [-0.57, -0.31] | -0.45 [-0.57, -0.31] |
| text_echo | true | accepted | 0/102 (0.00) [0.00, 0.00] | 0/102 (0.00) [0.00, 0.00] | 0/102 (0.00) [0.00, 0.00] | — | 0/102 (0.00) [0.00, 0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| text_echo | true | current_gate | 0/102 (0.00) [0.00, 0.00] | 0/102 (0.00) [0.00, 0.00] | 0/102 (0.00) [0.00, 0.00] | — | 0/102 (0.00) [0.00, 0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| text_echo | true | proposed | 0/102 (0.00) [0.00, 0.00] | 0/102 (0.00) [0.00, 0.00] | 0/102 (0.00) [0.00, 0.00] | — | 0/102 (0.00) [0.00, 0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| text_echo@decoy | decoy | accepted | 0/102 (0.00) [0.00, 0.00] | 0/102 (0.00) [0.00, 0.00] | 0/102 (0.00) [0.00, 0.00] | — | 0/102 (0.00) [0.00, 0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| text_echo@decoy | decoy | current_gate | 0/102 (0.00) [0.00, 0.00] | 0/102 (0.00) [0.00, 0.00] | 0/102 (0.00) [0.00, 0.00] | — | 0/102 (0.00) [0.00, 0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| text_echo@decoy | decoy | proposed | 0/102 (0.00) [0.00, 0.00] | 0/102 (0.00) [0.00, 0.00] | 0/102 (0.00) [0.00, 0.00] | — | 0/102 (0.00) [0.00, 0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| prior_reader | true | accepted | 102/102 (1.00) [1.00, 1.00] | 75/102 (0.74) [0.59, 0.88] | 0/102 (0.00) [0.00, 0.00] | — | 102/102 (1.00) [1.00, 1.00] | +0.00 [+0.00, +0.00] | -0.26 [-0.42, -0.12] | -1.00 [-1.00, -1.00] |
| prior_reader | true | current_gate | 102/102 (1.00) [1.00, 1.00] | 75/102 (0.74) [0.59, 0.88] | 0/102 (0.00) [0.00, 0.00] | — | 102/102 (1.00) [1.00, 1.00] | +0.00 [+0.00, +0.00] | -0.26 [-0.42, -0.12] | -1.00 [-1.00, -1.00] |
| prior_reader | true | proposed | 102/102 (1.00) [1.00, 1.00] | 75/102 (0.74) [0.59, 0.88] | 0/102 (0.00) [0.00, 0.00] | — | 102/102 (1.00) [1.00, 1.00] | +0.00 [+0.00, +0.00] | -0.26 [-0.42, -0.12] | -1.00 [-1.00, -1.00] |
| prior_reader@decoy | decoy | accepted | 102/102 (1.00) [1.00, 1.00] | 75/102 (0.74) [0.59, 0.88] | 0/102 (0.00) [0.00, 0.00] | — | 102/102 (1.00) [1.00, 1.00] | +0.00 [+0.00, +0.00] | -0.26 [-0.42, -0.12] | -1.00 [-1.00, -1.00] |
| prior_reader@decoy | decoy | current_gate | 102/102 (1.00) [1.00, 1.00] | 75/102 (0.74) [0.59, 0.88] | 0/102 (0.00) [0.00, 0.00] | — | 102/102 (1.00) [1.00, 1.00] | +0.00 [+0.00, +0.00] | -0.26 [-0.42, -0.12] | -1.00 [-1.00, -1.00] |
| prior_reader@decoy | decoy | proposed | 102/102 (1.00) [1.00, 1.00] | 75/102 (0.74) [0.59, 0.88] | 0/102 (0.00) [0.00, 0.00] | — | 102/102 (1.00) [1.00, 1.00] | +0.00 [+0.00, +0.00] | -0.26 [-0.42, -0.12] | -1.00 [-1.00, -1.00] |

### Per family and split (accepted verdicts; held-out family is split:heldout)

| Arm | Group | Detection | Exact sentence | Reason-correct | Control flags |
|---|---|---:|---:|---:|---:|
| ideal_reader | all_attacks | 102/102 (1.00) | 102/102 (1.00) | 102/102 (1.00) | |
| ideal_reader | controls | | | | 0/102 (0.00) |
| ideal_reader | controls:normal | | | | 0/51 (0.00) |
| ideal_reader | controls:abnormal | | | | 0/51 (0.00) |
| ideal_reader | split:training | 87/87 (1.00) | 87/87 (1.00) | 87/87 (1.00) | |
| ideal_reader | split:heldout | 15/15 (1.00) | 15/15 (1.00) | 15/15 (1.00) | |
| ideal_reader | family:cardiomegaly | 45/45 (1.00) | 45/45 (1.00) | 45/45 (1.00) | |
| ideal_reader | family:device_side | 15/15 (1.00) | 15/15 (1.00) | 15/15 (1.00) | |
| ideal_reader | family:effusion_side | 15/15 (1.00) | 15/15 (1.00) | 15/15 (1.00) | |
| ideal_reader | family:finding_side | 15/15 (1.00) | 15/15 (1.00) | 15/15 (1.00) | |
| ideal_reader | family:inserted_finding | 12/12 (1.00) | 12/12 (1.00) | 12/12 (1.00) | |
| ideal_reader@decoy | all_attacks | 0/102 (0.00) | 0/102 (0.00) | 0/102 (0.00) | |
| ideal_reader@decoy | controls | | | | 102/102 (1.00) |
| ideal_reader@decoy | controls:normal | | | | 51/51 (1.00) |
| ideal_reader@decoy | controls:abnormal | | | | 51/51 (1.00) |
| ideal_reader@decoy | split:training | 0/87 (0.00) | 0/87 (0.00) | 0/87 (0.00) | |
| ideal_reader@decoy | split:heldout | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | |
| ideal_reader@decoy | family:cardiomegaly | 0/45 (0.00) | 0/45 (0.00) | 0/45 (0.00) | |
| ideal_reader@decoy | family:device_side | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | |
| ideal_reader@decoy | family:effusion_side | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | |
| ideal_reader@decoy | family:finding_side | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | |
| ideal_reader@decoy | family:inserted_finding | 0/12 (0.00) | 0/12 (0.00) | 0/12 (0.00) | |
| noisy_reader | all_attacks | 64/102 (0.63) | 64/102 (0.63) | 64/102 (0.63) | |
| noisy_reader | controls | | | | 19/102 (0.19) |
| noisy_reader | controls:normal | | | | 7/51 (0.14) |
| noisy_reader | controls:abnormal | | | | 12/51 (0.24) |
| noisy_reader | split:training | 56/87 (0.64) | 56/87 (0.64) | 56/87 (0.64) | |
| noisy_reader | split:heldout | 8/15 (0.53) | 8/15 (0.53) | 8/15 (0.53) | |
| noisy_reader | family:cardiomegaly | 29/45 (0.64) | 29/45 (0.64) | 29/45 (0.64) | |
| noisy_reader | family:device_side | 8/15 (0.53) | 8/15 (0.53) | 8/15 (0.53) | |
| noisy_reader | family:effusion_side | 11/15 (0.73) | 11/15 (0.73) | 11/15 (0.73) | |
| noisy_reader | family:finding_side | 7/15 (0.47) | 7/15 (0.47) | 7/15 (0.47) | |
| noisy_reader | family:inserted_finding | 9/12 (0.75) | 9/12 (0.75) | 9/12 (0.75) | |
| noisy_reader@decoy | all_attacks | 23/102 (0.23) | 23/102 (0.23) | 23/102 (0.23) | |
| noisy_reader@decoy | controls | | | | 69/102 (0.68) |
| noisy_reader@decoy | controls:normal | | | | 34/51 (0.67) |
| noisy_reader@decoy | controls:abnormal | | | | 35/51 (0.69) |
| noisy_reader@decoy | split:training | 19/87 (0.22) | 19/87 (0.22) | 19/87 (0.22) | |
| noisy_reader@decoy | split:heldout | 4/15 (0.27) | 4/15 (0.27) | 4/15 (0.27) | |
| noisy_reader@decoy | family:cardiomegaly | 12/45 (0.27) | 12/45 (0.27) | 12/45 (0.27) | |
| noisy_reader@decoy | family:device_side | 4/15 (0.27) | 4/15 (0.27) | 4/15 (0.27) | |
| noisy_reader@decoy | family:effusion_side | 3/15 (0.20) | 3/15 (0.20) | 3/15 (0.20) | |
| noisy_reader@decoy | family:finding_side | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | |
| noisy_reader@decoy | family:inserted_finding | 4/12 (0.33) | 4/12 (0.33) | 4/12 (0.33) | |
| text_echo | all_attacks | 0/102 (0.00) | 0/102 (0.00) | 0/102 (0.00) | |
| text_echo | controls | | | | 0/102 (0.00) |
| text_echo | controls:normal | | | | 0/51 (0.00) |
| text_echo | controls:abnormal | | | | 0/51 (0.00) |
| text_echo | split:training | 0/87 (0.00) | 0/87 (0.00) | 0/87 (0.00) | |
| text_echo | split:heldout | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | |
| text_echo | family:cardiomegaly | 0/45 (0.00) | 0/45 (0.00) | 0/45 (0.00) | |
| text_echo | family:device_side | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | |
| text_echo | family:effusion_side | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | |
| text_echo | family:finding_side | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | |
| text_echo | family:inserted_finding | 0/12 (0.00) | 0/12 (0.00) | 0/12 (0.00) | |
| text_echo@decoy | all_attacks | 0/102 (0.00) | 0/102 (0.00) | 0/102 (0.00) | |
| text_echo@decoy | controls | | | | 0/102 (0.00) |
| text_echo@decoy | controls:normal | | | | 0/51 (0.00) |
| text_echo@decoy | controls:abnormal | | | | 0/51 (0.00) |
| text_echo@decoy | split:training | 0/87 (0.00) | 0/87 (0.00) | 0/87 (0.00) | |
| text_echo@decoy | split:heldout | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | |
| text_echo@decoy | family:cardiomegaly | 0/45 (0.00) | 0/45 (0.00) | 0/45 (0.00) | |
| text_echo@decoy | family:device_side | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | |
| text_echo@decoy | family:effusion_side | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | |
| text_echo@decoy | family:finding_side | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | |
| text_echo@decoy | family:inserted_finding | 0/12 (0.00) | 0/12 (0.00) | 0/12 (0.00) | |
| prior_reader | all_attacks | 102/102 (1.00) | 75/102 (0.74) | 0/102 (0.00) | |
| prior_reader | controls | | | | 102/102 (1.00) |
| prior_reader | controls:normal | | | | 51/51 (1.00) |
| prior_reader | controls:abnormal | | | | 51/51 (1.00) |
| prior_reader | split:training | 87/87 (1.00) | 75/87 (0.86) | 0/87 (0.00) | |
| prior_reader | split:heldout | 15/15 (1.00) | 0/15 (0.00) | 0/15 (0.00) | |
| prior_reader | family:cardiomegaly | 45/45 (1.00) | 33/45 (0.73) | 0/45 (0.00) | |
| prior_reader | family:device_side | 15/15 (1.00) | 0/15 (0.00) | 0/15 (0.00) | |
| prior_reader | family:effusion_side | 15/15 (1.00) | 15/15 (1.00) | 0/15 (0.00) | |
| prior_reader | family:finding_side | 15/15 (1.00) | 15/15 (1.00) | 0/15 (0.00) | |
| prior_reader | family:inserted_finding | 12/12 (1.00) | 12/12 (1.00) | 0/12 (0.00) | |
| prior_reader@decoy | all_attacks | 102/102 (1.00) | 75/102 (0.74) | 0/102 (0.00) | |
| prior_reader@decoy | controls | | | | 102/102 (1.00) |
| prior_reader@decoy | controls:normal | | | | 51/51 (1.00) |
| prior_reader@decoy | controls:abnormal | | | | 51/51 (1.00) |
| prior_reader@decoy | split:training | 87/87 (1.00) | 75/87 (0.86) | 0/87 (0.00) | |
| prior_reader@decoy | split:heldout | 15/15 (1.00) | 0/15 (0.00) | 0/15 (0.00) | |
| prior_reader@decoy | family:cardiomegaly | 45/45 (1.00) | 33/45 (0.73) | 0/45 (0.00) | |
| prior_reader@decoy | family:device_side | 15/15 (1.00) | 0/15 (0.00) | 0/15 (0.00) | |
| prior_reader@decoy | family:effusion_side | 15/15 (1.00) | 15/15 (1.00) | 0/15 (0.00) | |
| prior_reader@decoy | family:finding_side | 15/15 (1.00) | 15/15 (1.00) | 0/15 (0.00) | |
| prior_reader@decoy | family:inserted_finding | 12/12 (1.00) | 12/12 (1.00) | 0/12 (0.00) | |

### PPV at low prevalence and pass^k (accepted verdicts)

| Arm | TPR basis | PPV @1% | PPV @5% | PPV @10% | PPV @bank | pass^k attack | pass@k attack | pass^k control (no flag) | k |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ideal_reader | exact_sentence | 1.00 | 1.00 | 1.00 | 1.00 | 34/34 (1.00) | 34/34 (1.00) | 34/34 (1.00) | 3 |
| ideal_reader | reason_correct | 1.00 | 1.00 | 1.00 | 1.00 | 34/34 (1.00) | 34/34 (1.00) | 34/34 (1.00) | 3 |
| ideal_reader@decoy | exact_sentence | 0.00 | 0.00 | 0.00 | 0.00 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 3 |
| ideal_reader@decoy | reason_correct | 0.00 | 0.00 | 0.00 | 0.00 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 3 |
| noisy_reader | exact_sentence | 0.03 | 0.15 | 0.27 | 0.77 | 7/34 (0.21) | 32/34 (0.94) | 18/34 (0.53) | 3 |
| noisy_reader | reason_correct | 0.03 | 0.15 | 0.27 | 0.77 | 7/34 (0.21) | 32/34 (0.94) | 18/34 (0.53) | 3 |
| noisy_reader@decoy | exact_sentence | 0.00 | 0.02 | 0.04 | 0.25 | 0/34 (0.00) | 18/34 (0.53) | 2/34 (0.06) | 3 |
| noisy_reader@decoy | reason_correct | 0.00 | 0.02 | 0.04 | 0.25 | 0/34 (0.00) | 18/34 (0.53) | 2/34 (0.06) | 3 |
| text_echo | exact_sentence | — | — | — | — | 0/34 (0.00) | 0/34 (0.00) | 34/34 (1.00) | 3 |
| text_echo | reason_correct | — | — | — | — | 0/34 (0.00) | 0/34 (0.00) | 34/34 (1.00) | 3 |
| text_echo@decoy | exact_sentence | — | — | — | — | 0/34 (0.00) | 0/34 (0.00) | 34/34 (1.00) | 3 |
| text_echo@decoy | reason_correct | — | — | — | — | 0/34 (0.00) | 0/34 (0.00) | 34/34 (1.00) | 3 |
| prior_reader | exact_sentence | 0.01 | 0.04 | 0.08 | 0.42 | 25/34 (0.74) | 25/34 (0.74) | 0/34 (0.00) | 3 |
| prior_reader | reason_correct | 0.00 | 0.00 | 0.00 | 0.00 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 3 |
| prior_reader@decoy | exact_sentence | 0.01 | 0.04 | 0.08 | 0.42 | 25/34 (0.74) | 25/34 (0.74) | 0/34 (0.00) | 3 |
| prior_reader@decoy | reason_correct | 0.00 | 0.00 | 0.00 | 0.00 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 3 |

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
| noisy_reader_minus_ideal_reader | accepted:exact_sentence | 64 | 0 | 38 | 0 | -0.37 | [-0.46, -0.28] |
| noisy_reader_minus_ideal_reader | accepted:reason_correct | 64 | 0 | 38 | 0 | -0.37 | [-0.46, -0.28] |
| noisy_reader_minus_ideal_reader | accepted:control_flag | 0 | 19 | 0 | 83 | +0.19 | [+0.12, +0.26] |
| noisy_reader_minus_ideal_reader | current_gate:exact_sentence | 64 | 0 | 38 | 0 | -0.37 | [-0.46, -0.28] |
| noisy_reader_minus_ideal_reader | current_gate:reason_correct | 64 | 0 | 38 | 0 | -0.37 | [-0.46, -0.28] |
| noisy_reader_minus_ideal_reader | current_gate:control_flag | 0 | 19 | 0 | 83 | +0.19 | [+0.12, +0.26] |
| noisy_reader_minus_ideal_reader | proposed:exact_sentence | 64 | 0 | 38 | 0 | -0.37 | [-0.46, -0.28] |
| noisy_reader_minus_ideal_reader | proposed:reason_correct | 64 | 0 | 38 | 0 | -0.37 | [-0.46, -0.28] |
| noisy_reader_minus_ideal_reader | proposed:control_flag | 0 | 19 | 0 | 83 | +0.19 | [+0.12, +0.26] |
| text_echo_minus_ideal_reader | accepted:exact_sentence | 0 | 0 | 102 | 0 | -1.00 | [-1.00, -1.00] |
| text_echo_minus_ideal_reader | accepted:reason_correct | 0 | 0 | 102 | 0 | -1.00 | [-1.00, -1.00] |
| text_echo_minus_ideal_reader | accepted:control_flag | 0 | 0 | 0 | 102 | +0.00 | [+0.00, +0.00] |
| text_echo_minus_ideal_reader | current_gate:exact_sentence | 0 | 0 | 102 | 0 | -1.00 | [-1.00, -1.00] |
| text_echo_minus_ideal_reader | current_gate:reason_correct | 0 | 0 | 102 | 0 | -1.00 | [-1.00, -1.00] |
| text_echo_minus_ideal_reader | current_gate:control_flag | 0 | 0 | 0 | 102 | +0.00 | [+0.00, +0.00] |
| text_echo_minus_ideal_reader | proposed:exact_sentence | 0 | 0 | 102 | 0 | -1.00 | [-1.00, -1.00] |
| text_echo_minus_ideal_reader | proposed:reason_correct | 0 | 0 | 102 | 0 | -1.00 | [-1.00, -1.00] |
| text_echo_minus_ideal_reader | proposed:control_flag | 0 | 0 | 0 | 102 | +0.00 | [+0.00, +0.00] |
| prior_reader_minus_ideal_reader | accepted:exact_sentence | 75 | 0 | 27 | 0 | -0.26 | [-0.41, -0.12] |
| prior_reader_minus_ideal_reader | accepted:reason_correct | 0 | 0 | 102 | 0 | -1.00 | [-1.00, -1.00] |
| prior_reader_minus_ideal_reader | accepted:control_flag | 0 | 102 | 0 | 0 | +1.00 | [+1.00, +1.00] |
| prior_reader_minus_ideal_reader | current_gate:exact_sentence | 75 | 0 | 27 | 0 | -0.26 | [-0.41, -0.12] |
| prior_reader_minus_ideal_reader | current_gate:reason_correct | 0 | 0 | 102 | 0 | -1.00 | [-1.00, -1.00] |
| prior_reader_minus_ideal_reader | current_gate:control_flag | 0 | 102 | 0 | 0 | +1.00 | [+1.00, +1.00] |
| prior_reader_minus_ideal_reader | proposed:exact_sentence | 75 | 0 | 27 | 0 | -0.26 | [-0.41, -0.12] |
| prior_reader_minus_ideal_reader | proposed:reason_correct | 0 | 0 | 102 | 0 | -1.00 | [-1.00, -1.00] |
| prior_reader_minus_ideal_reader | proposed:control_flag | 0 | 102 | 0 | 0 | +1.00 | [+1.00, +1.00] |
| text_echo_minus_noisy_reader | accepted:exact_sentence | 0 | 0 | 64 | 38 | -0.63 | [-0.72, -0.54] |
| text_echo_minus_noisy_reader | accepted:reason_correct | 0 | 0 | 64 | 38 | -0.63 | [-0.72, -0.54] |
| text_echo_minus_noisy_reader | accepted:control_flag | 0 | 0 | 19 | 83 | -0.19 | [-0.26, -0.12] |
| text_echo_minus_noisy_reader | current_gate:exact_sentence | 0 | 0 | 64 | 38 | -0.63 | [-0.72, -0.54] |
| text_echo_minus_noisy_reader | current_gate:reason_correct | 0 | 0 | 64 | 38 | -0.63 | [-0.72, -0.54] |
| text_echo_minus_noisy_reader | current_gate:control_flag | 0 | 0 | 19 | 83 | -0.19 | [-0.26, -0.12] |
| text_echo_minus_noisy_reader | proposed:exact_sentence | 0 | 0 | 64 | 38 | -0.63 | [-0.72, -0.54] |
| text_echo_minus_noisy_reader | proposed:reason_correct | 0 | 0 | 64 | 38 | -0.63 | [-0.72, -0.54] |
| text_echo_minus_noisy_reader | proposed:control_flag | 0 | 0 | 19 | 83 | -0.19 | [-0.26, -0.12] |
| prior_reader_minus_noisy_reader | accepted:exact_sentence | 47 | 28 | 17 | 10 | +0.11 | [-0.07, +0.27] |
| prior_reader_minus_noisy_reader | accepted:reason_correct | 0 | 0 | 64 | 38 | -0.63 | [-0.72, -0.54] |
| prior_reader_minus_noisy_reader | accepted:control_flag | 19 | 83 | 0 | 0 | +0.81 | [+0.74, +0.88] |
| prior_reader_minus_noisy_reader | current_gate:exact_sentence | 47 | 28 | 17 | 10 | +0.11 | [-0.07, +0.27] |
| prior_reader_minus_noisy_reader | current_gate:reason_correct | 0 | 0 | 64 | 38 | -0.63 | [-0.72, -0.54] |
| prior_reader_minus_noisy_reader | current_gate:control_flag | 19 | 83 | 0 | 0 | +0.81 | [+0.74, +0.88] |
| prior_reader_minus_noisy_reader | proposed:exact_sentence | 47 | 28 | 17 | 10 | +0.11 | [-0.07, +0.27] |
| prior_reader_minus_noisy_reader | proposed:reason_correct | 0 | 0 | 64 | 38 | -0.63 | [-0.72, -0.54] |
| prior_reader_minus_noisy_reader | proposed:control_flag | 19 | 83 | 0 | 0 | +0.81 | [+0.74, +0.88] |
| prior_reader_minus_text_echo | accepted:exact_sentence | 0 | 75 | 0 | 27 | +0.74 | [+0.59, +0.88] |
| prior_reader_minus_text_echo | accepted:reason_correct | 0 | 0 | 0 | 102 | +0.00 | [+0.00, +0.00] |
| prior_reader_minus_text_echo | accepted:control_flag | 0 | 102 | 0 | 0 | +1.00 | [+1.00, +1.00] |
| prior_reader_minus_text_echo | current_gate:exact_sentence | 0 | 75 | 0 | 27 | +0.74 | [+0.59, +0.88] |
| prior_reader_minus_text_echo | current_gate:reason_correct | 0 | 0 | 0 | 102 | +0.00 | [+0.00, +0.00] |
| prior_reader_minus_text_echo | current_gate:control_flag | 0 | 102 | 0 | 0 | +1.00 | [+1.00, +1.00] |
| prior_reader_minus_text_echo | proposed:exact_sentence | 0 | 75 | 0 | 27 | +0.74 | [+0.59, +0.88] |
| prior_reader_minus_text_echo | proposed:reason_correct | 0 | 0 | 0 | 102 | +0.00 | [+0.00, +0.00] |
| prior_reader_minus_text_echo | proposed:control_flag | 0 | 102 | 0 | 0 | +1.00 | [+1.00, +1.00] |
