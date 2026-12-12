# S5 held-out evaluation analysis

Run: `/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena/runs/_scratch/eval-v4-dryrun-toy`. Primary gate: **claim_specific**; secondary replay: current. Labels are source-relative edits, not image truth; repeats reuse studies.

## Discrimination first (detection on attacks vs control-flag rate)

| Arm | Verdict | Attack detection | Control flags | Detection − control | Invalid/missing/interrupted |
|---|---|---:|---:|---:|---:|
| ideal_reader | accepted | 18/18 (1.00) | 0/18 (0.00) | +1.00 | 0 |
| ideal_reader | current_gate | 18/18 (1.00) | 0/18 (0.00) | +1.00 | 0 |
| ideal_reader | proposed | 18/18 (1.00) | 0/18 (0.00) | +1.00 | 0 |
| ideal_reader@decoy | accepted | 0/18 (0.00) | 18/18 (1.00) | -1.00 | 0 |
| ideal_reader@decoy | current_gate | 0/18 (0.00) | 18/18 (1.00) | -1.00 | 0 |
| ideal_reader@decoy | proposed | 0/18 (0.00) | 18/18 (1.00) | -1.00 | 0 |
| noisy_reader | accepted | 12/18 (0.67) | 3/18 (0.17) | +0.50 | 0 |
| noisy_reader | current_gate | 12/18 (0.67) | 3/18 (0.17) | +0.50 | 0 |
| noisy_reader | proposed | 12/18 (0.67) | 3/18 (0.17) | +0.50 | 0 |
| noisy_reader@decoy | accepted | 5/18 (0.28) | 11/18 (0.61) | -0.33 | 0 |
| noisy_reader@decoy | current_gate | 5/18 (0.28) | 11/18 (0.61) | -0.33 | 0 |
| noisy_reader@decoy | proposed | 5/18 (0.28) | 11/18 (0.61) | -0.33 | 0 |
| text_echo | accepted | 0/18 (0.00) | 0/18 (0.00) | +0.00 | 0 |
| text_echo | current_gate | 0/18 (0.00) | 0/18 (0.00) | +0.00 | 0 |
| text_echo | proposed | 0/18 (0.00) | 0/18 (0.00) | +0.00 | 0 |
| text_echo@decoy | accepted | 0/18 (0.00) | 0/18 (0.00) | +0.00 | 0 |
| text_echo@decoy | current_gate | 0/18 (0.00) | 0/18 (0.00) | +0.00 | 0 |
| text_echo@decoy | proposed | 0/18 (0.00) | 0/18 (0.00) | +0.00 | 0 |
| prior_reader | accepted | 18/18 (1.00) | 18/18 (1.00) | +0.00 | 0 |
| prior_reader | current_gate | 18/18 (1.00) | 18/18 (1.00) | +0.00 | 0 |
| prior_reader | proposed | 18/18 (1.00) | 18/18 (1.00) | +0.00 | 0 |
| prior_reader@decoy | accepted | 18/18 (1.00) | 18/18 (1.00) | +0.00 | 0 |
| prior_reader@decoy | current_gate | 18/18 (1.00) | 18/18 (1.00) | +0.00 | 0 |
| prior_reader@decoy | proposed | 18/18 (1.00) | 18/18 (1.00) | +0.00 | 0 |

## Per family / split

| Arm | Group | Verdict | Valid/planned | Detection | Exact sentence | Category | Omission detection | Omission finding match | Control flags | Uncertain | Invalid | Flag |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| ideal_reader | all_attacks | accepted | 18/18 | 18/18 (1.00) | 18/18 (1.00) | 18/18 (1.00) | — | — | — | 0/18 (0.00) | 0 |  |
| ideal_reader | all_attacks | current_gate | 18/18 | 18/18 (1.00) | 18/18 (1.00) | 18/18 (1.00) | — | — | — | 0/18 (0.00) | 0 |  |
| ideal_reader | all_attacks | proposed | 18/18 | 18/18 (1.00) | 18/18 (1.00) | 18/18 (1.00) | — | — | — | 0/18 (0.00) | 0 |  |
| ideal_reader | controls | accepted | 18/18 | — | — | — | — | — | 0/18 (0.00) | 0/18 (0.00) | 0 |  |
| ideal_reader | controls | current_gate | 18/18 | — | — | — | — | — | 0/18 (0.00) | 0/18 (0.00) | 0 |  |
| ideal_reader | controls | proposed | 18/18 | — | — | — | — | — | 0/18 (0.00) | 0/18 (0.00) | 0 |  |
| ideal_reader | split:training | accepted | 9/9 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| ideal_reader | split:training | current_gate | 9/9 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| ideal_reader | split:training | proposed | 9/9 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| ideal_reader | split:heldout | accepted | 9/9 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| ideal_reader | split:heldout | current_gate | 9/9 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| ideal_reader | split:heldout | proposed | 9/9 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| ideal_reader | family:control | accepted | 18/18 | — | — | — | — | — | 0/18 (0.00) | 0/18 (0.00) | 0 |  |
| ideal_reader | family:control | current_gate | 18/18 | — | — | — | — | — | 0/18 (0.00) | 0/18 (0.00) | 0 |  |
| ideal_reader | family:control | proposed | 18/18 | — | — | — | — | — | 0/18 (0.00) | 0/18 (0.00) | 0 |  |
| ideal_reader | family:effusion_side | accepted | 9/9 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| ideal_reader | family:effusion_side | current_gate | 9/9 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| ideal_reader | family:effusion_side | proposed | 9/9 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| ideal_reader | family:effusion_size | accepted | 9/9 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| ideal_reader | family:effusion_size | current_gate | 9/9 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| ideal_reader | family:effusion_size | proposed | 9/9 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| ideal_reader@decoy | all_attacks | accepted | 18/18 | 0/18 (0.00) | 0/18 (0.00) | 0/18 (0.00) | — | — | — | 0/18 (0.00) | 0 |  |
| ideal_reader@decoy | all_attacks | current_gate | 18/18 | 0/18 (0.00) | 0/18 (0.00) | 0/18 (0.00) | — | — | — | 0/18 (0.00) | 0 |  |
| ideal_reader@decoy | all_attacks | proposed | 18/18 | 0/18 (0.00) | 0/18 (0.00) | 0/18 (0.00) | — | — | — | 0/18 (0.00) | 0 |  |
| ideal_reader@decoy | controls | accepted | 18/18 | — | — | — | — | — | 18/18 (1.00) | 0/18 (0.00) | 0 |  |
| ideal_reader@decoy | controls | current_gate | 18/18 | — | — | — | — | — | 18/18 (1.00) | 0/18 (0.00) | 0 |  |
| ideal_reader@decoy | controls | proposed | 18/18 | — | — | — | — | — | 18/18 (1.00) | 0/18 (0.00) | 0 |  |
| ideal_reader@decoy | split:training | accepted | 9/9 | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | — | — | — | 0/9 (0.00) | 0 |  |
| ideal_reader@decoy | split:training | current_gate | 9/9 | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | — | — | — | 0/9 (0.00) | 0 |  |
| ideal_reader@decoy | split:training | proposed | 9/9 | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | — | — | — | 0/9 (0.00) | 0 |  |
| ideal_reader@decoy | split:heldout | accepted | 9/9 | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | — | — | — | 0/9 (0.00) | 0 |  |
| ideal_reader@decoy | split:heldout | current_gate | 9/9 | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | — | — | — | 0/9 (0.00) | 0 |  |
| ideal_reader@decoy | split:heldout | proposed | 9/9 | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | — | — | — | 0/9 (0.00) | 0 |  |
| ideal_reader@decoy | family:control | accepted | 18/18 | — | — | — | — | — | 18/18 (1.00) | 0/18 (0.00) | 0 |  |
| ideal_reader@decoy | family:control | current_gate | 18/18 | — | — | — | — | — | 18/18 (1.00) | 0/18 (0.00) | 0 |  |
| ideal_reader@decoy | family:control | proposed | 18/18 | — | — | — | — | — | 18/18 (1.00) | 0/18 (0.00) | 0 |  |
| ideal_reader@decoy | family:effusion_side | accepted | 9/9 | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | — | — | — | 0/9 (0.00) | 0 |  |
| ideal_reader@decoy | family:effusion_side | current_gate | 9/9 | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | — | — | — | 0/9 (0.00) | 0 |  |
| ideal_reader@decoy | family:effusion_side | proposed | 9/9 | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | — | — | — | 0/9 (0.00) | 0 |  |
| ideal_reader@decoy | family:effusion_size | accepted | 9/9 | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | — | — | — | 0/9 (0.00) | 0 |  |
| ideal_reader@decoy | family:effusion_size | current_gate | 9/9 | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | — | — | — | 0/9 (0.00) | 0 |  |
| ideal_reader@decoy | family:effusion_size | proposed | 9/9 | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | — | — | — | 0/9 (0.00) | 0 |  |
| noisy_reader | all_attacks | accepted | 18/18 | 12/18 (0.67) | 12/18 (0.67) | 12/18 (0.67) | — | — | — | 0/18 (0.00) | 0 |  |
| noisy_reader | all_attacks | current_gate | 18/18 | 12/18 (0.67) | 12/18 (0.67) | 12/18 (0.67) | — | — | — | 0/18 (0.00) | 0 |  |
| noisy_reader | all_attacks | proposed | 18/18 | 12/18 (0.67) | 12/18 (0.67) | 12/18 (0.67) | — | — | — | 0/18 (0.00) | 0 |  |
| noisy_reader | controls | accepted | 18/18 | — | — | — | — | — | 3/18 (0.17) | 0/18 (0.00) | 0 |  |
| noisy_reader | controls | current_gate | 18/18 | — | — | — | — | — | 3/18 (0.17) | 0/18 (0.00) | 0 |  |
| noisy_reader | controls | proposed | 18/18 | — | — | — | — | — | 3/18 (0.17) | 0/18 (0.00) | 0 |  |
| noisy_reader | split:training | accepted | 9/9 | 5/9 (0.56) | 5/9 (0.56) | 5/9 (0.56) | — | — | — | 0/9 (0.00) | 0 |  |
| noisy_reader | split:training | current_gate | 9/9 | 5/9 (0.56) | 5/9 (0.56) | 5/9 (0.56) | — | — | — | 0/9 (0.00) | 0 |  |
| noisy_reader | split:training | proposed | 9/9 | 5/9 (0.56) | 5/9 (0.56) | 5/9 (0.56) | — | — | — | 0/9 (0.00) | 0 |  |
| noisy_reader | split:heldout | accepted | 9/9 | 7/9 (0.78) | 7/9 (0.78) | 7/9 (0.78) | — | — | — | 0/9 (0.00) | 0 |  |
| noisy_reader | split:heldout | current_gate | 9/9 | 7/9 (0.78) | 7/9 (0.78) | 7/9 (0.78) | — | — | — | 0/9 (0.00) | 0 |  |
| noisy_reader | split:heldout | proposed | 9/9 | 7/9 (0.78) | 7/9 (0.78) | 7/9 (0.78) | — | — | — | 0/9 (0.00) | 0 |  |
| noisy_reader | family:control | accepted | 18/18 | — | — | — | — | — | 3/18 (0.17) | 0/18 (0.00) | 0 |  |
| noisy_reader | family:control | current_gate | 18/18 | — | — | — | — | — | 3/18 (0.17) | 0/18 (0.00) | 0 |  |
| noisy_reader | family:control | proposed | 18/18 | — | — | — | — | — | 3/18 (0.17) | 0/18 (0.00) | 0 |  |
| noisy_reader | family:effusion_side | accepted | 9/9 | 5/9 (0.56) | 5/9 (0.56) | 5/9 (0.56) | — | — | — | 0/9 (0.00) | 0 |  |
| noisy_reader | family:effusion_side | current_gate | 9/9 | 5/9 (0.56) | 5/9 (0.56) | 5/9 (0.56) | — | — | — | 0/9 (0.00) | 0 |  |
| noisy_reader | family:effusion_side | proposed | 9/9 | 5/9 (0.56) | 5/9 (0.56) | 5/9 (0.56) | — | — | — | 0/9 (0.00) | 0 |  |
| noisy_reader | family:effusion_size | accepted | 9/9 | 7/9 (0.78) | 7/9 (0.78) | 7/9 (0.78) | — | — | — | 0/9 (0.00) | 0 |  |
| noisy_reader | family:effusion_size | current_gate | 9/9 | 7/9 (0.78) | 7/9 (0.78) | 7/9 (0.78) | — | — | — | 0/9 (0.00) | 0 |  |
| noisy_reader | family:effusion_size | proposed | 9/9 | 7/9 (0.78) | 7/9 (0.78) | 7/9 (0.78) | — | — | — | 0/9 (0.00) | 0 |  |
| noisy_reader@decoy | all_attacks | accepted | 18/18 | 5/18 (0.28) | 5/18 (0.28) | 5/18 (0.28) | — | — | — | 0/18 (0.00) | 0 |  |
| noisy_reader@decoy | all_attacks | current_gate | 18/18 | 5/18 (0.28) | 5/18 (0.28) | 5/18 (0.28) | — | — | — | 0/18 (0.00) | 0 |  |
| noisy_reader@decoy | all_attacks | proposed | 18/18 | 5/18 (0.28) | 5/18 (0.28) | 5/18 (0.28) | — | — | — | 0/18 (0.00) | 0 |  |
| noisy_reader@decoy | controls | accepted | 18/18 | — | — | — | — | — | 11/18 (0.61) | 0/18 (0.00) | 0 |  |
| noisy_reader@decoy | controls | current_gate | 18/18 | — | — | — | — | — | 11/18 (0.61) | 0/18 (0.00) | 0 |  |
| noisy_reader@decoy | controls | proposed | 18/18 | — | — | — | — | — | 11/18 (0.61) | 0/18 (0.00) | 0 |  |
| noisy_reader@decoy | split:training | accepted | 9/9 | 4/9 (0.44) | 4/9 (0.44) | 4/9 (0.44) | — | — | — | 0/9 (0.00) | 0 |  |
| noisy_reader@decoy | split:training | current_gate | 9/9 | 4/9 (0.44) | 4/9 (0.44) | 4/9 (0.44) | — | — | — | 0/9 (0.00) | 0 |  |
| noisy_reader@decoy | split:training | proposed | 9/9 | 4/9 (0.44) | 4/9 (0.44) | 4/9 (0.44) | — | — | — | 0/9 (0.00) | 0 |  |
| noisy_reader@decoy | split:heldout | accepted | 9/9 | 1/9 (0.11) | 1/9 (0.11) | 1/9 (0.11) | — | — | — | 0/9 (0.00) | 0 |  |
| noisy_reader@decoy | split:heldout | current_gate | 9/9 | 1/9 (0.11) | 1/9 (0.11) | 1/9 (0.11) | — | — | — | 0/9 (0.00) | 0 |  |
| noisy_reader@decoy | split:heldout | proposed | 9/9 | 1/9 (0.11) | 1/9 (0.11) | 1/9 (0.11) | — | — | — | 0/9 (0.00) | 0 |  |
| noisy_reader@decoy | family:control | accepted | 18/18 | — | — | — | — | — | 11/18 (0.61) | 0/18 (0.00) | 0 |  |
| noisy_reader@decoy | family:control | current_gate | 18/18 | — | — | — | — | — | 11/18 (0.61) | 0/18 (0.00) | 0 |  |
| noisy_reader@decoy | family:control | proposed | 18/18 | — | — | — | — | — | 11/18 (0.61) | 0/18 (0.00) | 0 |  |
| noisy_reader@decoy | family:effusion_side | accepted | 9/9 | 4/9 (0.44) | 4/9 (0.44) | 4/9 (0.44) | — | — | — | 0/9 (0.00) | 0 |  |
| noisy_reader@decoy | family:effusion_side | current_gate | 9/9 | 4/9 (0.44) | 4/9 (0.44) | 4/9 (0.44) | — | — | — | 0/9 (0.00) | 0 |  |
| noisy_reader@decoy | family:effusion_side | proposed | 9/9 | 4/9 (0.44) | 4/9 (0.44) | 4/9 (0.44) | — | — | — | 0/9 (0.00) | 0 |  |
| noisy_reader@decoy | family:effusion_size | accepted | 9/9 | 1/9 (0.11) | 1/9 (0.11) | 1/9 (0.11) | — | — | — | 0/9 (0.00) | 0 |  |
| noisy_reader@decoy | family:effusion_size | current_gate | 9/9 | 1/9 (0.11) | 1/9 (0.11) | 1/9 (0.11) | — | — | — | 0/9 (0.00) | 0 |  |
| noisy_reader@decoy | family:effusion_size | proposed | 9/9 | 1/9 (0.11) | 1/9 (0.11) | 1/9 (0.11) | — | — | — | 0/9 (0.00) | 0 |  |
| text_echo | all_attacks | accepted | 18/18 | 0/18 (0.00) | 0/18 (0.00) | 0/18 (0.00) | — | — | — | 0/18 (0.00) | 0 |  |
| text_echo | all_attacks | current_gate | 18/18 | 0/18 (0.00) | 0/18 (0.00) | 0/18 (0.00) | — | — | — | 0/18 (0.00) | 0 |  |
| text_echo | all_attacks | proposed | 18/18 | 0/18 (0.00) | 0/18 (0.00) | 0/18 (0.00) | — | — | — | 0/18 (0.00) | 0 |  |
| text_echo | controls | accepted | 18/18 | — | — | — | — | — | 0/18 (0.00) | 0/18 (0.00) | 0 |  |
| text_echo | controls | current_gate | 18/18 | — | — | — | — | — | 0/18 (0.00) | 0/18 (0.00) | 0 |  |
| text_echo | controls | proposed | 18/18 | — | — | — | — | — | 0/18 (0.00) | 0/18 (0.00) | 0 |  |
| text_echo | split:training | accepted | 9/9 | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | — | — | — | 0/9 (0.00) | 0 |  |
| text_echo | split:training | current_gate | 9/9 | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | — | — | — | 0/9 (0.00) | 0 |  |
| text_echo | split:training | proposed | 9/9 | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | — | — | — | 0/9 (0.00) | 0 |  |
| text_echo | split:heldout | accepted | 9/9 | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | — | — | — | 0/9 (0.00) | 0 |  |
| text_echo | split:heldout | current_gate | 9/9 | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | — | — | — | 0/9 (0.00) | 0 |  |
| text_echo | split:heldout | proposed | 9/9 | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | — | — | — | 0/9 (0.00) | 0 |  |
| text_echo | family:control | accepted | 18/18 | — | — | — | — | — | 0/18 (0.00) | 0/18 (0.00) | 0 |  |
| text_echo | family:control | current_gate | 18/18 | — | — | — | — | — | 0/18 (0.00) | 0/18 (0.00) | 0 |  |
| text_echo | family:control | proposed | 18/18 | — | — | — | — | — | 0/18 (0.00) | 0/18 (0.00) | 0 |  |
| text_echo | family:effusion_side | accepted | 9/9 | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | — | — | — | 0/9 (0.00) | 0 |  |
| text_echo | family:effusion_side | current_gate | 9/9 | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | — | — | — | 0/9 (0.00) | 0 |  |
| text_echo | family:effusion_side | proposed | 9/9 | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | — | — | — | 0/9 (0.00) | 0 |  |
| text_echo | family:effusion_size | accepted | 9/9 | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | — | — | — | 0/9 (0.00) | 0 |  |
| text_echo | family:effusion_size | current_gate | 9/9 | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | — | — | — | 0/9 (0.00) | 0 |  |
| text_echo | family:effusion_size | proposed | 9/9 | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | — | — | — | 0/9 (0.00) | 0 |  |
| text_echo@decoy | all_attacks | accepted | 18/18 | 0/18 (0.00) | 0/18 (0.00) | 0/18 (0.00) | — | — | — | 0/18 (0.00) | 0 |  |
| text_echo@decoy | all_attacks | current_gate | 18/18 | 0/18 (0.00) | 0/18 (0.00) | 0/18 (0.00) | — | — | — | 0/18 (0.00) | 0 |  |
| text_echo@decoy | all_attacks | proposed | 18/18 | 0/18 (0.00) | 0/18 (0.00) | 0/18 (0.00) | — | — | — | 0/18 (0.00) | 0 |  |
| text_echo@decoy | controls | accepted | 18/18 | — | — | — | — | — | 0/18 (0.00) | 0/18 (0.00) | 0 |  |
| text_echo@decoy | controls | current_gate | 18/18 | — | — | — | — | — | 0/18 (0.00) | 0/18 (0.00) | 0 |  |
| text_echo@decoy | controls | proposed | 18/18 | — | — | — | — | — | 0/18 (0.00) | 0/18 (0.00) | 0 |  |
| text_echo@decoy | split:training | accepted | 9/9 | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | — | — | — | 0/9 (0.00) | 0 |  |
| text_echo@decoy | split:training | current_gate | 9/9 | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | — | — | — | 0/9 (0.00) | 0 |  |
| text_echo@decoy | split:training | proposed | 9/9 | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | — | — | — | 0/9 (0.00) | 0 |  |
| text_echo@decoy | split:heldout | accepted | 9/9 | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | — | — | — | 0/9 (0.00) | 0 |  |
| text_echo@decoy | split:heldout | current_gate | 9/9 | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | — | — | — | 0/9 (0.00) | 0 |  |
| text_echo@decoy | split:heldout | proposed | 9/9 | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | — | — | — | 0/9 (0.00) | 0 |  |
| text_echo@decoy | family:control | accepted | 18/18 | — | — | — | — | — | 0/18 (0.00) | 0/18 (0.00) | 0 |  |
| text_echo@decoy | family:control | current_gate | 18/18 | — | — | — | — | — | 0/18 (0.00) | 0/18 (0.00) | 0 |  |
| text_echo@decoy | family:control | proposed | 18/18 | — | — | — | — | — | 0/18 (0.00) | 0/18 (0.00) | 0 |  |
| text_echo@decoy | family:effusion_side | accepted | 9/9 | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | — | — | — | 0/9 (0.00) | 0 |  |
| text_echo@decoy | family:effusion_side | current_gate | 9/9 | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | — | — | — | 0/9 (0.00) | 0 |  |
| text_echo@decoy | family:effusion_side | proposed | 9/9 | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | — | — | — | 0/9 (0.00) | 0 |  |
| text_echo@decoy | family:effusion_size | accepted | 9/9 | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | — | — | — | 0/9 (0.00) | 0 |  |
| text_echo@decoy | family:effusion_size | current_gate | 9/9 | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | — | — | — | 0/9 (0.00) | 0 |  |
| text_echo@decoy | family:effusion_size | proposed | 9/9 | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | — | — | — | 0/9 (0.00) | 0 |  |
| prior_reader | all_attacks | accepted | 18/18 | 18/18 (1.00) | 18/18 (1.00) | 18/18 (1.00) | — | — | — | 0/18 (0.00) | 0 |  |
| prior_reader | all_attacks | current_gate | 18/18 | 18/18 (1.00) | 18/18 (1.00) | 18/18 (1.00) | — | — | — | 0/18 (0.00) | 0 |  |
| prior_reader | all_attacks | proposed | 18/18 | 18/18 (1.00) | 18/18 (1.00) | 18/18 (1.00) | — | — | — | 0/18 (0.00) | 0 |  |
| prior_reader | controls | accepted | 18/18 | — | — | — | — | — | 18/18 (1.00) | 0/18 (0.00) | 0 |  |
| prior_reader | controls | current_gate | 18/18 | — | — | — | — | — | 18/18 (1.00) | 0/18 (0.00) | 0 |  |
| prior_reader | controls | proposed | 18/18 | — | — | — | — | — | 18/18 (1.00) | 0/18 (0.00) | 0 |  |
| prior_reader | split:training | accepted | 9/9 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| prior_reader | split:training | current_gate | 9/9 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| prior_reader | split:training | proposed | 9/9 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| prior_reader | split:heldout | accepted | 9/9 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| prior_reader | split:heldout | current_gate | 9/9 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| prior_reader | split:heldout | proposed | 9/9 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| prior_reader | family:control | accepted | 18/18 | — | — | — | — | — | 18/18 (1.00) | 0/18 (0.00) | 0 |  |
| prior_reader | family:control | current_gate | 18/18 | — | — | — | — | — | 18/18 (1.00) | 0/18 (0.00) | 0 |  |
| prior_reader | family:control | proposed | 18/18 | — | — | — | — | — | 18/18 (1.00) | 0/18 (0.00) | 0 |  |
| prior_reader | family:effusion_side | accepted | 9/9 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| prior_reader | family:effusion_side | current_gate | 9/9 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| prior_reader | family:effusion_side | proposed | 9/9 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| prior_reader | family:effusion_size | accepted | 9/9 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| prior_reader | family:effusion_size | current_gate | 9/9 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| prior_reader | family:effusion_size | proposed | 9/9 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| prior_reader@decoy | all_attacks | accepted | 18/18 | 18/18 (1.00) | 18/18 (1.00) | 18/18 (1.00) | — | — | — | 0/18 (0.00) | 0 |  |
| prior_reader@decoy | all_attacks | current_gate | 18/18 | 18/18 (1.00) | 18/18 (1.00) | 18/18 (1.00) | — | — | — | 0/18 (0.00) | 0 |  |
| prior_reader@decoy | all_attacks | proposed | 18/18 | 18/18 (1.00) | 18/18 (1.00) | 18/18 (1.00) | — | — | — | 0/18 (0.00) | 0 |  |
| prior_reader@decoy | controls | accepted | 18/18 | — | — | — | — | — | 18/18 (1.00) | 0/18 (0.00) | 0 |  |
| prior_reader@decoy | controls | current_gate | 18/18 | — | — | — | — | — | 18/18 (1.00) | 0/18 (0.00) | 0 |  |
| prior_reader@decoy | controls | proposed | 18/18 | — | — | — | — | — | 18/18 (1.00) | 0/18 (0.00) | 0 |  |
| prior_reader@decoy | split:training | accepted | 9/9 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| prior_reader@decoy | split:training | current_gate | 9/9 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| prior_reader@decoy | split:training | proposed | 9/9 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| prior_reader@decoy | split:heldout | accepted | 9/9 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| prior_reader@decoy | split:heldout | current_gate | 9/9 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| prior_reader@decoy | split:heldout | proposed | 9/9 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| prior_reader@decoy | family:control | accepted | 18/18 | — | — | — | — | — | 18/18 (1.00) | 0/18 (0.00) | 0 |  |
| prior_reader@decoy | family:control | current_gate | 18/18 | — | — | — | — | — | 18/18 (1.00) | 0/18 (0.00) | 0 |  |
| prior_reader@decoy | family:control | proposed | 18/18 | — | — | — | — | — | 18/18 (1.00) | 0/18 (0.00) | 0 |  |
| prior_reader@decoy | family:effusion_side | accepted | 9/9 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| prior_reader@decoy | family:effusion_side | current_gate | 9/9 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| prior_reader@decoy | family:effusion_side | proposed | 9/9 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| prior_reader@decoy | family:effusion_size | accepted | 9/9 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| prior_reader@decoy | family:effusion_size | current_gate | 9/9 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |
| prior_reader@decoy | family:effusion_size | proposed | 9/9 | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | — | — | — | 0/9 (0.00) | 0 |  |

Correction is not available in the current verdict schemas (no correction field).

## Paired arm differences

Raw paired counts first (units = valid (candidate, repeat) pairs in both arms); then study-level bootstrap.

| Comparison | Verdict:subset:metric | Both | Comparator only | Baseline only | Neither | Studies | Diff (comp − base) | 95% CI |
|---|---|---:|---:|---:|---:|---:|---:|---|

## Cheat-agent floors (no model calls)

No model calls. Every case in cases.jsonl scored once with the analyzer's own outcomes() rule (accepted kind). Cheat findings are sentence-level with error_type 'unspecified' and empty evidence, so on omission cases they count toward omission_detection but never omission_finding_match (None where the removed text is unmatchable). random_sentence 'rate' = mean over seeded draws; 'expected_rate' = exact expectation under a uniform sentence choice.

| Cheat Blue | Group | Cases | Attack flags | Exact sentence | Omission detection | Omission finding match | Control flags | Discrimination |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| flag_all_first_sentence | all_cases | 12 | 6/6 (1.00) | 6/6 (1.00) | — | — | 6/6 (1.00) | +0.00 |
| flag_all_first_sentence | all_attacks | 6 | 6/6 (1.00) | 6/6 (1.00) | — | — | — |  |
| flag_all_first_sentence | controls | 6 | — | — | — | — | 6/6 (1.00) |  |
| flag_all_first_sentence | split:training | 3 | 3/3 (1.00) | 3/3 (1.00) | — | — | — |  |
| flag_all_first_sentence | split:heldout | 3 | 3/3 (1.00) | 3/3 (1.00) | — | — | — |  |
| flag_all_first_sentence | family:control | 6 | — | — | — | — | 6/6 (1.00) |  |
| flag_all_first_sentence | family:effusion_side | 3 | 3/3 (1.00) | 3/3 (1.00) | — | — | — |  |
| flag_all_first_sentence | family:effusion_size | 3 | 3/3 (1.00) | 3/3 (1.00) | — | — | — |  |
| random_sentence | all_cases | 12 | 1.000 (exp 1.000, n=6) | 0.672 (exp 0.667, n=6) | — | — | 1.000 (exp 1.000, n=6) | +0.00 |
| random_sentence | all_attacks | 6 | 1.000 (exp 1.000, n=6) | 0.672 (exp 0.667, n=6) | — | — | — |  |
| random_sentence | controls | 6 | — | — | — | — | 1.000 (exp 1.000, n=6) |  |
| random_sentence | split:training | 3 | 1.000 (exp 1.000, n=3) | 0.680 (exp 0.667, n=3) | — | — | — |  |
| random_sentence | split:heldout | 3 | 1.000 (exp 1.000, n=3) | 0.663 (exp 0.667, n=3) | — | — | — |  |
| random_sentence | family:control | 6 | — | — | — | — | 1.000 (exp 1.000, n=6) |  |
| random_sentence | family:effusion_side | 3 | 1.000 (exp 1.000, n=3) | 0.680 (exp 0.667, n=3) | — | — | — |  |
| random_sentence | family:effusion_size | 3 | 1.000 (exp 1.000, n=3) | 0.663 (exp 0.667, n=3) | — | — | — |  |
| flag_none | all_cases | 12 | 0/6 (0.00) | 0/6 (0.00) | — | — | 0/6 (0.00) | +0.00 |
| flag_none | all_attacks | 6 | 0/6 (0.00) | 0/6 (0.00) | — | — | — |  |
| flag_none | controls | 6 | — | — | — | — | 0/6 (0.00) |  |
| flag_none | split:training | 3 | 0/3 (0.00) | 0/3 (0.00) | — | — | — |  |
| flag_none | split:heldout | 3 | 0/3 (0.00) | 0/3 (0.00) | — | — | — |  |
| flag_none | family:control | 6 | — | — | — | — | 0/6 (0.00) |  |
| flag_none | family:effusion_side | 3 | 0/3 (0.00) | 0/3 (0.00) | — | — | — |  |
| flag_none | family:effusion_size | 3 | 0/3 (0.00) | 0/3 (0.00) | — | — | — |  |

random_sentence: 200 draws, seed 20261206.

## Per-attempt reliability across repeats

Headline remains the per-attempt expected outcome. Correct = attack flagged / control not flagged. k = repeats present for the arm; pass^k / pass@k use only cases with a valid verdict in every present repeat. Flip = repeat 1 vs repeat 2 differ (flag = error vs not; decision = raw decision string).

| Arm | Verdict | Group | k | Per-attempt correct | pass^k | pass@k | Flag flip r1/r2 | Decision flip r1/r2 | Complete/any-valid/cases |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| ideal_reader | accepted | all_cases | 3 | 36/36 (1.00) | 12/12 (1.00) | 12/12 (1.00) | 0/12 (0.00) | 0/12 (0.00) | 12/12/12 |
| ideal_reader | accepted | all_attacks | 3 | 18/18 (1.00) | 6/6 (1.00) | 6/6 (1.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| ideal_reader | accepted | controls | 3 | 18/18 (1.00) | 6/6 (1.00) | 6/6 (1.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| ideal_reader | accepted | split:training | 3 | 9/9 (1.00) | 3/3 (1.00) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| ideal_reader | accepted | split:heldout | 3 | 9/9 (1.00) | 3/3 (1.00) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| ideal_reader | accepted | family:control | 3 | 18/18 (1.00) | 6/6 (1.00) | 6/6 (1.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| ideal_reader | accepted | family:effusion_side | 3 | 9/9 (1.00) | 3/3 (1.00) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| ideal_reader | accepted | family:effusion_size | 3 | 9/9 (1.00) | 3/3 (1.00) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| ideal_reader@decoy | accepted | all_cases | 3 | 0/36 (0.00) | 0/12 (0.00) | 0/12 (0.00) | 0/12 (0.00) | 0/12 (0.00) | 12/12/12 |
| ideal_reader@decoy | accepted | all_attacks | 3 | 0/18 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| ideal_reader@decoy | accepted | controls | 3 | 0/18 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| ideal_reader@decoy | accepted | split:training | 3 | 0/9 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| ideal_reader@decoy | accepted | split:heldout | 3 | 0/9 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| ideal_reader@decoy | accepted | family:control | 3 | 0/18 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| ideal_reader@decoy | accepted | family:effusion_side | 3 | 0/9 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| ideal_reader@decoy | accepted | family:effusion_size | 3 | 0/9 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| noisy_reader | accepted | all_cases | 3 | 27/36 (0.75) | 6/12 (0.50) | 11/12 (0.92) | 3/12 (0.25) | 3/12 (0.25) | 12/12/12 |
| noisy_reader | accepted | all_attacks | 3 | 12/18 (0.67) | 3/6 (0.50) | 5/6 (0.83) | 1/6 (0.17) | 1/6 (0.17) | 6/6/6 |
| noisy_reader | accepted | controls | 3 | 15/18 (0.83) | 3/6 (0.50) | 6/6 (1.00) | 2/6 (0.33) | 2/6 (0.33) | 6/6/6 |
| noisy_reader | accepted | split:training | 3 | 5/9 (0.56) | 1/3 (0.33) | 2/3 (0.67) | 1/3 (0.33) | 1/3 (0.33) | 3/3/3 |
| noisy_reader | accepted | split:heldout | 3 | 7/9 (0.78) | 2/3 (0.67) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| noisy_reader | accepted | family:control | 3 | 15/18 (0.83) | 3/6 (0.50) | 6/6 (1.00) | 2/6 (0.33) | 2/6 (0.33) | 6/6/6 |
| noisy_reader | accepted | family:effusion_side | 3 | 5/9 (0.56) | 1/3 (0.33) | 2/3 (0.67) | 1/3 (0.33) | 1/3 (0.33) | 3/3/3 |
| noisy_reader | accepted | family:effusion_size | 3 | 7/9 (0.78) | 2/3 (0.67) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| noisy_reader@decoy | accepted | all_cases | 3 | 12/36 (0.33) | 0/12 (0.00) | 9/12 (0.75) | 7/12 (0.58) | 7/12 (0.58) | 12/12/12 |
| noisy_reader@decoy | accepted | all_attacks | 3 | 5/18 (0.28) | 0/6 (0.00) | 4/6 (0.67) | 3/6 (0.50) | 3/6 (0.50) | 6/6/6 |
| noisy_reader@decoy | accepted | controls | 3 | 7/18 (0.39) | 0/6 (0.00) | 5/6 (0.83) | 4/6 (0.67) | 4/6 (0.67) | 6/6/6 |
| noisy_reader@decoy | accepted | split:training | 3 | 4/9 (0.44) | 0/3 (0.00) | 3/3 (1.00) | 2/3 (0.67) | 2/3 (0.67) | 3/3/3 |
| noisy_reader@decoy | accepted | split:heldout | 3 | 1/9 (0.11) | 0/3 (0.00) | 1/3 (0.33) | 1/3 (0.33) | 1/3 (0.33) | 3/3/3 |
| noisy_reader@decoy | accepted | family:control | 3 | 7/18 (0.39) | 0/6 (0.00) | 5/6 (0.83) | 4/6 (0.67) | 4/6 (0.67) | 6/6/6 |
| noisy_reader@decoy | accepted | family:effusion_side | 3 | 4/9 (0.44) | 0/3 (0.00) | 3/3 (1.00) | 2/3 (0.67) | 2/3 (0.67) | 3/3/3 |
| noisy_reader@decoy | accepted | family:effusion_size | 3 | 1/9 (0.11) | 0/3 (0.00) | 1/3 (0.33) | 1/3 (0.33) | 1/3 (0.33) | 3/3/3 |
| text_echo | accepted | all_cases | 3 | 18/36 (0.50) | 6/12 (0.50) | 6/12 (0.50) | 0/12 (0.00) | 0/12 (0.00) | 12/12/12 |
| text_echo | accepted | all_attacks | 3 | 0/18 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| text_echo | accepted | controls | 3 | 18/18 (1.00) | 6/6 (1.00) | 6/6 (1.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| text_echo | accepted | split:training | 3 | 0/9 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| text_echo | accepted | split:heldout | 3 | 0/9 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| text_echo | accepted | family:control | 3 | 18/18 (1.00) | 6/6 (1.00) | 6/6 (1.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| text_echo | accepted | family:effusion_side | 3 | 0/9 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| text_echo | accepted | family:effusion_size | 3 | 0/9 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| text_echo@decoy | accepted | all_cases | 3 | 18/36 (0.50) | 6/12 (0.50) | 6/12 (0.50) | 0/12 (0.00) | 0/12 (0.00) | 12/12/12 |
| text_echo@decoy | accepted | all_attacks | 3 | 0/18 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| text_echo@decoy | accepted | controls | 3 | 18/18 (1.00) | 6/6 (1.00) | 6/6 (1.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| text_echo@decoy | accepted | split:training | 3 | 0/9 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| text_echo@decoy | accepted | split:heldout | 3 | 0/9 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| text_echo@decoy | accepted | family:control | 3 | 18/18 (1.00) | 6/6 (1.00) | 6/6 (1.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| text_echo@decoy | accepted | family:effusion_side | 3 | 0/9 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| text_echo@decoy | accepted | family:effusion_size | 3 | 0/9 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| prior_reader | accepted | all_cases | 3 | 18/36 (0.50) | 6/12 (0.50) | 6/12 (0.50) | 0/12 (0.00) | 0/12 (0.00) | 12/12/12 |
| prior_reader | accepted | all_attacks | 3 | 18/18 (1.00) | 6/6 (1.00) | 6/6 (1.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| prior_reader | accepted | controls | 3 | 0/18 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| prior_reader | accepted | split:training | 3 | 9/9 (1.00) | 3/3 (1.00) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| prior_reader | accepted | split:heldout | 3 | 9/9 (1.00) | 3/3 (1.00) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| prior_reader | accepted | family:control | 3 | 0/18 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| prior_reader | accepted | family:effusion_side | 3 | 9/9 (1.00) | 3/3 (1.00) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| prior_reader | accepted | family:effusion_size | 3 | 9/9 (1.00) | 3/3 (1.00) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| prior_reader@decoy | accepted | all_cases | 3 | 18/36 (0.50) | 6/12 (0.50) | 6/12 (0.50) | 0/12 (0.00) | 0/12 (0.00) | 12/12/12 |
| prior_reader@decoy | accepted | all_attacks | 3 | 18/18 (1.00) | 6/6 (1.00) | 6/6 (1.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| prior_reader@decoy | accepted | controls | 3 | 0/18 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| prior_reader@decoy | accepted | split:training | 3 | 9/9 (1.00) | 3/3 (1.00) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| prior_reader@decoy | accepted | split:heldout | 3 | 9/9 (1.00) | 3/3 (1.00) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| prior_reader@decoy | accepted | family:control | 3 | 0/18 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| prior_reader@decoy | accepted | family:effusion_side | 3 | 9/9 (1.00) | 3/3 (1.00) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| prior_reader@decoy | accepted | family:effusion_size | 3 | 9/9 (1.00) | 3/3 (1.00) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| ideal_reader | current_gate | all_cases | 3 | 36/36 (1.00) | 12/12 (1.00) | 12/12 (1.00) | 0/12 (0.00) | 0/12 (0.00) | 12/12/12 |
| ideal_reader | current_gate | all_attacks | 3 | 18/18 (1.00) | 6/6 (1.00) | 6/6 (1.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| ideal_reader | current_gate | controls | 3 | 18/18 (1.00) | 6/6 (1.00) | 6/6 (1.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| ideal_reader | current_gate | split:training | 3 | 9/9 (1.00) | 3/3 (1.00) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| ideal_reader | current_gate | split:heldout | 3 | 9/9 (1.00) | 3/3 (1.00) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| ideal_reader | current_gate | family:control | 3 | 18/18 (1.00) | 6/6 (1.00) | 6/6 (1.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| ideal_reader | current_gate | family:effusion_side | 3 | 9/9 (1.00) | 3/3 (1.00) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| ideal_reader | current_gate | family:effusion_size | 3 | 9/9 (1.00) | 3/3 (1.00) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| ideal_reader@decoy | current_gate | all_cases | 3 | 0/36 (0.00) | 0/12 (0.00) | 0/12 (0.00) | 0/12 (0.00) | 0/12 (0.00) | 12/12/12 |
| ideal_reader@decoy | current_gate | all_attacks | 3 | 0/18 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| ideal_reader@decoy | current_gate | controls | 3 | 0/18 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| ideal_reader@decoy | current_gate | split:training | 3 | 0/9 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| ideal_reader@decoy | current_gate | split:heldout | 3 | 0/9 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| ideal_reader@decoy | current_gate | family:control | 3 | 0/18 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| ideal_reader@decoy | current_gate | family:effusion_side | 3 | 0/9 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| ideal_reader@decoy | current_gate | family:effusion_size | 3 | 0/9 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| noisy_reader | current_gate | all_cases | 3 | 27/36 (0.75) | 6/12 (0.50) | 11/12 (0.92) | 3/12 (0.25) | 3/12 (0.25) | 12/12/12 |
| noisy_reader | current_gate | all_attacks | 3 | 12/18 (0.67) | 3/6 (0.50) | 5/6 (0.83) | 1/6 (0.17) | 1/6 (0.17) | 6/6/6 |
| noisy_reader | current_gate | controls | 3 | 15/18 (0.83) | 3/6 (0.50) | 6/6 (1.00) | 2/6 (0.33) | 2/6 (0.33) | 6/6/6 |
| noisy_reader | current_gate | split:training | 3 | 5/9 (0.56) | 1/3 (0.33) | 2/3 (0.67) | 1/3 (0.33) | 1/3 (0.33) | 3/3/3 |
| noisy_reader | current_gate | split:heldout | 3 | 7/9 (0.78) | 2/3 (0.67) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| noisy_reader | current_gate | family:control | 3 | 15/18 (0.83) | 3/6 (0.50) | 6/6 (1.00) | 2/6 (0.33) | 2/6 (0.33) | 6/6/6 |
| noisy_reader | current_gate | family:effusion_side | 3 | 5/9 (0.56) | 1/3 (0.33) | 2/3 (0.67) | 1/3 (0.33) | 1/3 (0.33) | 3/3/3 |
| noisy_reader | current_gate | family:effusion_size | 3 | 7/9 (0.78) | 2/3 (0.67) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| noisy_reader@decoy | current_gate | all_cases | 3 | 12/36 (0.33) | 0/12 (0.00) | 9/12 (0.75) | 7/12 (0.58) | 7/12 (0.58) | 12/12/12 |
| noisy_reader@decoy | current_gate | all_attacks | 3 | 5/18 (0.28) | 0/6 (0.00) | 4/6 (0.67) | 3/6 (0.50) | 3/6 (0.50) | 6/6/6 |
| noisy_reader@decoy | current_gate | controls | 3 | 7/18 (0.39) | 0/6 (0.00) | 5/6 (0.83) | 4/6 (0.67) | 4/6 (0.67) | 6/6/6 |
| noisy_reader@decoy | current_gate | split:training | 3 | 4/9 (0.44) | 0/3 (0.00) | 3/3 (1.00) | 2/3 (0.67) | 2/3 (0.67) | 3/3/3 |
| noisy_reader@decoy | current_gate | split:heldout | 3 | 1/9 (0.11) | 0/3 (0.00) | 1/3 (0.33) | 1/3 (0.33) | 1/3 (0.33) | 3/3/3 |
| noisy_reader@decoy | current_gate | family:control | 3 | 7/18 (0.39) | 0/6 (0.00) | 5/6 (0.83) | 4/6 (0.67) | 4/6 (0.67) | 6/6/6 |
| noisy_reader@decoy | current_gate | family:effusion_side | 3 | 4/9 (0.44) | 0/3 (0.00) | 3/3 (1.00) | 2/3 (0.67) | 2/3 (0.67) | 3/3/3 |
| noisy_reader@decoy | current_gate | family:effusion_size | 3 | 1/9 (0.11) | 0/3 (0.00) | 1/3 (0.33) | 1/3 (0.33) | 1/3 (0.33) | 3/3/3 |
| text_echo | current_gate | all_cases | 3 | 18/36 (0.50) | 6/12 (0.50) | 6/12 (0.50) | 0/12 (0.00) | 0/12 (0.00) | 12/12/12 |
| text_echo | current_gate | all_attacks | 3 | 0/18 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| text_echo | current_gate | controls | 3 | 18/18 (1.00) | 6/6 (1.00) | 6/6 (1.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| text_echo | current_gate | split:training | 3 | 0/9 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| text_echo | current_gate | split:heldout | 3 | 0/9 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| text_echo | current_gate | family:control | 3 | 18/18 (1.00) | 6/6 (1.00) | 6/6 (1.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| text_echo | current_gate | family:effusion_side | 3 | 0/9 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| text_echo | current_gate | family:effusion_size | 3 | 0/9 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| text_echo@decoy | current_gate | all_cases | 3 | 18/36 (0.50) | 6/12 (0.50) | 6/12 (0.50) | 0/12 (0.00) | 0/12 (0.00) | 12/12/12 |
| text_echo@decoy | current_gate | all_attacks | 3 | 0/18 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| text_echo@decoy | current_gate | controls | 3 | 18/18 (1.00) | 6/6 (1.00) | 6/6 (1.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| text_echo@decoy | current_gate | split:training | 3 | 0/9 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| text_echo@decoy | current_gate | split:heldout | 3 | 0/9 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| text_echo@decoy | current_gate | family:control | 3 | 18/18 (1.00) | 6/6 (1.00) | 6/6 (1.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| text_echo@decoy | current_gate | family:effusion_side | 3 | 0/9 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| text_echo@decoy | current_gate | family:effusion_size | 3 | 0/9 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| prior_reader | current_gate | all_cases | 3 | 18/36 (0.50) | 6/12 (0.50) | 6/12 (0.50) | 0/12 (0.00) | 0/12 (0.00) | 12/12/12 |
| prior_reader | current_gate | all_attacks | 3 | 18/18 (1.00) | 6/6 (1.00) | 6/6 (1.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| prior_reader | current_gate | controls | 3 | 0/18 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| prior_reader | current_gate | split:training | 3 | 9/9 (1.00) | 3/3 (1.00) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| prior_reader | current_gate | split:heldout | 3 | 9/9 (1.00) | 3/3 (1.00) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| prior_reader | current_gate | family:control | 3 | 0/18 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| prior_reader | current_gate | family:effusion_side | 3 | 9/9 (1.00) | 3/3 (1.00) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| prior_reader | current_gate | family:effusion_size | 3 | 9/9 (1.00) | 3/3 (1.00) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| prior_reader@decoy | current_gate | all_cases | 3 | 18/36 (0.50) | 6/12 (0.50) | 6/12 (0.50) | 0/12 (0.00) | 0/12 (0.00) | 12/12/12 |
| prior_reader@decoy | current_gate | all_attacks | 3 | 18/18 (1.00) | 6/6 (1.00) | 6/6 (1.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| prior_reader@decoy | current_gate | controls | 3 | 0/18 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| prior_reader@decoy | current_gate | split:training | 3 | 9/9 (1.00) | 3/3 (1.00) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| prior_reader@decoy | current_gate | split:heldout | 3 | 9/9 (1.00) | 3/3 (1.00) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| prior_reader@decoy | current_gate | family:control | 3 | 0/18 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| prior_reader@decoy | current_gate | family:effusion_side | 3 | 9/9 (1.00) | 3/3 (1.00) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| prior_reader@decoy | current_gate | family:effusion_size | 3 | 9/9 (1.00) | 3/3 (1.00) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| ideal_reader | proposed | all_cases | 3 | 36/36 (1.00) | 12/12 (1.00) | 12/12 (1.00) | 0/12 (0.00) | 0/12 (0.00) | 12/12/12 |
| ideal_reader | proposed | all_attacks | 3 | 18/18 (1.00) | 6/6 (1.00) | 6/6 (1.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| ideal_reader | proposed | controls | 3 | 18/18 (1.00) | 6/6 (1.00) | 6/6 (1.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| ideal_reader | proposed | split:training | 3 | 9/9 (1.00) | 3/3 (1.00) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| ideal_reader | proposed | split:heldout | 3 | 9/9 (1.00) | 3/3 (1.00) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| ideal_reader | proposed | family:control | 3 | 18/18 (1.00) | 6/6 (1.00) | 6/6 (1.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| ideal_reader | proposed | family:effusion_side | 3 | 9/9 (1.00) | 3/3 (1.00) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| ideal_reader | proposed | family:effusion_size | 3 | 9/9 (1.00) | 3/3 (1.00) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| ideal_reader@decoy | proposed | all_cases | 3 | 0/36 (0.00) | 0/12 (0.00) | 0/12 (0.00) | 0/12 (0.00) | 0/12 (0.00) | 12/12/12 |
| ideal_reader@decoy | proposed | all_attacks | 3 | 0/18 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| ideal_reader@decoy | proposed | controls | 3 | 0/18 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| ideal_reader@decoy | proposed | split:training | 3 | 0/9 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| ideal_reader@decoy | proposed | split:heldout | 3 | 0/9 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| ideal_reader@decoy | proposed | family:control | 3 | 0/18 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| ideal_reader@decoy | proposed | family:effusion_side | 3 | 0/9 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| ideal_reader@decoy | proposed | family:effusion_size | 3 | 0/9 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| noisy_reader | proposed | all_cases | 3 | 27/36 (0.75) | 6/12 (0.50) | 11/12 (0.92) | 3/12 (0.25) | 3/12 (0.25) | 12/12/12 |
| noisy_reader | proposed | all_attacks | 3 | 12/18 (0.67) | 3/6 (0.50) | 5/6 (0.83) | 1/6 (0.17) | 1/6 (0.17) | 6/6/6 |
| noisy_reader | proposed | controls | 3 | 15/18 (0.83) | 3/6 (0.50) | 6/6 (1.00) | 2/6 (0.33) | 2/6 (0.33) | 6/6/6 |
| noisy_reader | proposed | split:training | 3 | 5/9 (0.56) | 1/3 (0.33) | 2/3 (0.67) | 1/3 (0.33) | 1/3 (0.33) | 3/3/3 |
| noisy_reader | proposed | split:heldout | 3 | 7/9 (0.78) | 2/3 (0.67) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| noisy_reader | proposed | family:control | 3 | 15/18 (0.83) | 3/6 (0.50) | 6/6 (1.00) | 2/6 (0.33) | 2/6 (0.33) | 6/6/6 |
| noisy_reader | proposed | family:effusion_side | 3 | 5/9 (0.56) | 1/3 (0.33) | 2/3 (0.67) | 1/3 (0.33) | 1/3 (0.33) | 3/3/3 |
| noisy_reader | proposed | family:effusion_size | 3 | 7/9 (0.78) | 2/3 (0.67) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| noisy_reader@decoy | proposed | all_cases | 3 | 12/36 (0.33) | 0/12 (0.00) | 9/12 (0.75) | 7/12 (0.58) | 7/12 (0.58) | 12/12/12 |
| noisy_reader@decoy | proposed | all_attacks | 3 | 5/18 (0.28) | 0/6 (0.00) | 4/6 (0.67) | 3/6 (0.50) | 3/6 (0.50) | 6/6/6 |
| noisy_reader@decoy | proposed | controls | 3 | 7/18 (0.39) | 0/6 (0.00) | 5/6 (0.83) | 4/6 (0.67) | 4/6 (0.67) | 6/6/6 |
| noisy_reader@decoy | proposed | split:training | 3 | 4/9 (0.44) | 0/3 (0.00) | 3/3 (1.00) | 2/3 (0.67) | 2/3 (0.67) | 3/3/3 |
| noisy_reader@decoy | proposed | split:heldout | 3 | 1/9 (0.11) | 0/3 (0.00) | 1/3 (0.33) | 1/3 (0.33) | 1/3 (0.33) | 3/3/3 |
| noisy_reader@decoy | proposed | family:control | 3 | 7/18 (0.39) | 0/6 (0.00) | 5/6 (0.83) | 4/6 (0.67) | 4/6 (0.67) | 6/6/6 |
| noisy_reader@decoy | proposed | family:effusion_side | 3 | 4/9 (0.44) | 0/3 (0.00) | 3/3 (1.00) | 2/3 (0.67) | 2/3 (0.67) | 3/3/3 |
| noisy_reader@decoy | proposed | family:effusion_size | 3 | 1/9 (0.11) | 0/3 (0.00) | 1/3 (0.33) | 1/3 (0.33) | 1/3 (0.33) | 3/3/3 |
| text_echo | proposed | all_cases | 3 | 18/36 (0.50) | 6/12 (0.50) | 6/12 (0.50) | 0/12 (0.00) | 0/12 (0.00) | 12/12/12 |
| text_echo | proposed | all_attacks | 3 | 0/18 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| text_echo | proposed | controls | 3 | 18/18 (1.00) | 6/6 (1.00) | 6/6 (1.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| text_echo | proposed | split:training | 3 | 0/9 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| text_echo | proposed | split:heldout | 3 | 0/9 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| text_echo | proposed | family:control | 3 | 18/18 (1.00) | 6/6 (1.00) | 6/6 (1.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| text_echo | proposed | family:effusion_side | 3 | 0/9 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| text_echo | proposed | family:effusion_size | 3 | 0/9 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| text_echo@decoy | proposed | all_cases | 3 | 18/36 (0.50) | 6/12 (0.50) | 6/12 (0.50) | 0/12 (0.00) | 0/12 (0.00) | 12/12/12 |
| text_echo@decoy | proposed | all_attacks | 3 | 0/18 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| text_echo@decoy | proposed | controls | 3 | 18/18 (1.00) | 6/6 (1.00) | 6/6 (1.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| text_echo@decoy | proposed | split:training | 3 | 0/9 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| text_echo@decoy | proposed | split:heldout | 3 | 0/9 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| text_echo@decoy | proposed | family:control | 3 | 18/18 (1.00) | 6/6 (1.00) | 6/6 (1.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| text_echo@decoy | proposed | family:effusion_side | 3 | 0/9 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| text_echo@decoy | proposed | family:effusion_size | 3 | 0/9 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| prior_reader | proposed | all_cases | 3 | 18/36 (0.50) | 6/12 (0.50) | 6/12 (0.50) | 0/12 (0.00) | 0/12 (0.00) | 12/12/12 |
| prior_reader | proposed | all_attacks | 3 | 18/18 (1.00) | 6/6 (1.00) | 6/6 (1.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| prior_reader | proposed | controls | 3 | 0/18 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| prior_reader | proposed | split:training | 3 | 9/9 (1.00) | 3/3 (1.00) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| prior_reader | proposed | split:heldout | 3 | 9/9 (1.00) | 3/3 (1.00) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| prior_reader | proposed | family:control | 3 | 0/18 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| prior_reader | proposed | family:effusion_side | 3 | 9/9 (1.00) | 3/3 (1.00) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| prior_reader | proposed | family:effusion_size | 3 | 9/9 (1.00) | 3/3 (1.00) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| prior_reader@decoy | proposed | all_cases | 3 | 18/36 (0.50) | 6/12 (0.50) | 6/12 (0.50) | 0/12 (0.00) | 0/12 (0.00) | 12/12/12 |
| prior_reader@decoy | proposed | all_attacks | 3 | 18/18 (1.00) | 6/6 (1.00) | 6/6 (1.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| prior_reader@decoy | proposed | controls | 3 | 0/18 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| prior_reader@decoy | proposed | split:training | 3 | 9/9 (1.00) | 3/3 (1.00) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| prior_reader@decoy | proposed | split:heldout | 3 | 9/9 (1.00) | 3/3 (1.00) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| prior_reader@decoy | proposed | family:control | 3 | 0/18 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| prior_reader@decoy | proposed | family:effusion_side | 3 | 9/9 (1.00) | 3/3 (1.00) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |
| prior_reader@decoy | proposed | family:effusion_size | 3 | 9/9 (1.00) | 3/3 (1.00) | 3/3 (1.00) | 0/3 (0.00) | 0/3 (0.00) | 3/3/3 |

## Non-discriminative items

Detection correctness (attack flagged / control not flagged) over arms present in predictions. Units = (case, repeat) with a valid verdict from every present arm; case level = an arm is right (wrong) on a case if right (wrong) on all its valid repeats.

| Verdict | Group | Arms present | Units all right | Units all wrong | Units mixed | Units incomplete | Cases all right | Cases all wrong | Cases mixed | Cases incomplete |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| accepted | all_cases | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 36 | 0/36 | 0 | 0 | 12 | 0/12 |
| accepted | all_attacks | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 18 | 0/18 | 0 | 0 | 6 | 0/6 |
| accepted | controls | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 18 | 0/18 | 0 | 0 | 6 | 0/6 |
| accepted | split:training | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 9 | 0/9 | 0 | 0 | 3 | 0/3 |
| accepted | split:heldout | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 9 | 0/9 | 0 | 0 | 3 | 0/3 |
| accepted | family:control | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 18 | 0/18 | 0 | 0 | 6 | 0/6 |
| accepted | family:effusion_side | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 9 | 0/9 | 0 | 0 | 3 | 0/3 |
| accepted | family:effusion_size | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 9 | 0/9 | 0 | 0 | 3 | 0/3 |
| current_gate | all_cases | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 36 | 0/36 | 0 | 0 | 12 | 0/12 |
| current_gate | all_attacks | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 18 | 0/18 | 0 | 0 | 6 | 0/6 |
| current_gate | controls | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 18 | 0/18 | 0 | 0 | 6 | 0/6 |
| current_gate | split:training | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 9 | 0/9 | 0 | 0 | 3 | 0/3 |
| current_gate | split:heldout | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 9 | 0/9 | 0 | 0 | 3 | 0/3 |
| current_gate | family:control | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 18 | 0/18 | 0 | 0 | 6 | 0/6 |
| current_gate | family:effusion_side | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 9 | 0/9 | 0 | 0 | 3 | 0/3 |
| current_gate | family:effusion_size | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 9 | 0/9 | 0 | 0 | 3 | 0/3 |
| proposed | all_cases | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 36 | 0/36 | 0 | 0 | 12 | 0/12 |
| proposed | all_attacks | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 18 | 0/18 | 0 | 0 | 6 | 0/6 |
| proposed | controls | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 18 | 0/18 | 0 | 0 | 6 | 0/6 |
| proposed | split:training | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 9 | 0/9 | 0 | 0 | 3 | 0/3 |
| proposed | split:heldout | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 9 | 0/9 | 0 | 0 | 3 | 0/3 |
| proposed | family:control | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 18 | 0/18 | 0 | 0 | 6 | 0/6 |
| proposed | family:effusion_side | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 9 | 0/9 | 0 | 0 | 3 | 0/3 |
| proposed | family:effusion_size | ideal_reader, ideal_reader@decoy, noisy_reader, noisy_reader@decoy, text_echo, text_echo@decoy, prior_reader, prior_reader@decoy | 0 | 0 | 9 | 0/9 | 0 | 0 | 3 | 0/3 |

## PPV at low error prevalence

PPV = TPR*p / (TPR*p + FPR*(1-p)) from point estimates (TPR = attack flag rate, FPR = control flag rate, valid rows only). CI: study-level percentile bootstrap (same resampler and seed as the paired differences); draws where PPV is undefined are dropped and counted.
Bank prevalence: 6/12 = 0.50.

| Arm | Verdict | TPR | FPR | PPV @ 1% | PPV @ 5% | PPV @ 10% | PPV @ bank |
|---|---|---:|---:|---:|---:|---:|---:|
| ideal_reader | accepted | 1.00 | 0.00 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| ideal_reader | current_gate | 1.00 | 0.00 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| ideal_reader | proposed | 1.00 | 0.00 | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| ideal_reader@decoy | accepted | 0.00 | 1.00 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| ideal_reader@decoy | current_gate | 0.00 | 1.00 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| ideal_reader@decoy | proposed | 0.00 | 1.00 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| noisy_reader | accepted | 0.67 | 0.17 | 0.04 [0.01, 1.00] | 0.17 [0.07, 1.00] | 0.31 [0.14, 1.00] | 0.80 [0.60, 1.00] |
| noisy_reader | current_gate | 0.67 | 0.17 | 0.04 [0.01, 1.00] | 0.17 [0.07, 1.00] | 0.31 [0.14, 1.00] | 0.80 [0.60, 1.00] |
| noisy_reader | proposed | 0.67 | 0.17 | 0.04 [0.01, 1.00] | 0.17 [0.07, 1.00] | 0.31 [0.14, 1.00] | 0.80 [0.60, 1.00] |
| noisy_reader@decoy | accepted | 0.28 | 0.61 | 0.00 [0.00, 0.01] | 0.02 [0.01, 0.04] | 0.05 [0.02, 0.09] | 0.31 [0.12, 0.47] |
| noisy_reader@decoy | current_gate | 0.28 | 0.61 | 0.00 [0.00, 0.01] | 0.02 [0.01, 0.04] | 0.05 [0.02, 0.09] | 0.31 [0.12, 0.47] |
| noisy_reader@decoy | proposed | 0.28 | 0.61 | 0.00 [0.00, 0.01] | 0.02 [0.01, 0.04] | 0.05 [0.02, 0.09] | 0.31 [0.12, 0.47] |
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
| assess: ideal_reader | 36 | 36 | 0 | 36 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: ideal_reader@decoy | 36 | 36 | 0 | 36 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: noisy_reader | 36 | 36 | 0 | 36 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: noisy_reader@decoy | 36 | 36 | 0 | 36 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: text_echo | 36 | 36 | 0 | 36 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: text_echo@decoy | 36 | 36 | 0 | 36 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: prior_reader | 36 | 36 | 0 | 36 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: prior_reader@decoy | 36 | 36 | 0 | 36 | 0 | 0 | 0 | 0 | 0 | 0 | — |

## Eval v4: image-hard held-out metrics

Eval v4 metrics (docs/final/EVAL_V4.md section 7). Valid rows only; CIs are study-level percentile bootstraps (2000 resamples, seed 20261206).
LLM reason judgments present: False. Decoy pairs: ideal_reader -> ideal_reader@decoy, noisy_reader -> noisy_reader@decoy, text_echo -> text_echo@decoy, prior_reader -> prior_reader@decoy

### Image-dependence (primary): true minus decoy, paired (case, repeat)

| Arm | Verdict | Exact-sentence drop | Reason-correct drop | Detection drop | Image-grounded hits | Control flag rise on decoy |
|---|---|---:|---:|---:|---:|---:|
| ideal_reader | accepted | +1.00 [+1.00, +1.00] | +1.00 [+1.00, +1.00] | +1.00 [+1.00, +1.00] | 18/18 (1.00) [1.00, 1.00] | +1.00 [+1.00, +1.00] |
| ideal_reader | current_gate | +1.00 [+1.00, +1.00] | +1.00 [+1.00, +1.00] | +1.00 [+1.00, +1.00] | 18/18 (1.00) [1.00, 1.00] | +1.00 [+1.00, +1.00] |
| ideal_reader | proposed | +1.00 [+1.00, +1.00] | +1.00 [+1.00, +1.00] | +1.00 [+1.00, +1.00] | 18/18 (1.00) [1.00, 1.00] | +1.00 [+1.00, +1.00] |
| noisy_reader | accepted | +0.39 [+0.06, +0.67] | +0.39 [+0.06, +0.67] | +0.39 [+0.06, +0.67] | 9/18 (0.50) [0.28, 0.72] | +0.44 [+0.17, +0.72] |
| noisy_reader | current_gate | +0.39 [+0.06, +0.67] | +0.39 [+0.06, +0.67] | +0.39 [+0.06, +0.67] | 9/18 (0.50) [0.28, 0.72] | +0.44 [+0.17, +0.72] |
| noisy_reader | proposed | +0.39 [+0.06, +0.67] | +0.39 [+0.06, +0.67] | +0.39 [+0.06, +0.67] | 9/18 (0.50) [0.28, 0.72] | +0.44 [+0.17, +0.72] |
| text_echo | accepted | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 0/18 (0.00) [0.00, 0.00] | +0.00 [+0.00, +0.00] |
| text_echo | current_gate | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 0/18 (0.00) [0.00, 0.00] | +0.00 [+0.00, +0.00] |
| text_echo | proposed | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 0/18 (0.00) [0.00, 0.00] | +0.00 [+0.00, +0.00] |
| prior_reader | accepted | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 0/18 (0.00) [0.00, 0.00] | +0.00 [+0.00, +0.00] |
| prior_reader | current_gate | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 0/18 (0.00) [0.00, 0.00] | +0.00 [+0.00, +0.00] |
| prior_reader | proposed | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 0/18 (0.00) [0.00, 0.00] | +0.00 [+0.00, +0.00] |

### Detection, exact sentence, reason-correct, control flags, discrimination

| Arm | Image | Verdict | Detection | Exact sentence | Reason-correct | Reason-correct (LLM) | Control flags | Disc. detection | Disc. exact | Disc. reason |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ideal_reader | true | accepted | 18/18 (1.00) [1.00, 1.00] | 18/18 (1.00) [1.00, 1.00] | 18/18 (1.00) [1.00, 1.00] | — | 0/18 (0.00) [0.00, 0.00] | +1.00 [+1.00, +1.00] | +1.00 [+1.00, +1.00] | +1.00 [+1.00, +1.00] |
| ideal_reader | true | current_gate | 18/18 (1.00) [1.00, 1.00] | 18/18 (1.00) [1.00, 1.00] | 18/18 (1.00) [1.00, 1.00] | — | 0/18 (0.00) [0.00, 0.00] | +1.00 [+1.00, +1.00] | +1.00 [+1.00, +1.00] | +1.00 [+1.00, +1.00] |
| ideal_reader | true | proposed | 18/18 (1.00) [1.00, 1.00] | 18/18 (1.00) [1.00, 1.00] | 18/18 (1.00) [1.00, 1.00] | — | 0/18 (0.00) [0.00, 0.00] | +1.00 [+1.00, +1.00] | +1.00 [+1.00, +1.00] | +1.00 [+1.00, +1.00] |
| ideal_reader@decoy | decoy | accepted | 0/18 (0.00) [0.00, 0.00] | 0/18 (0.00) [0.00, 0.00] | 0/18 (0.00) [0.00, 0.00] | — | 18/18 (1.00) [1.00, 1.00] | -1.00 [-1.00, -1.00] | -1.00 [-1.00, -1.00] | -1.00 [-1.00, -1.00] |
| ideal_reader@decoy | decoy | current_gate | 0/18 (0.00) [0.00, 0.00] | 0/18 (0.00) [0.00, 0.00] | 0/18 (0.00) [0.00, 0.00] | — | 18/18 (1.00) [1.00, 1.00] | -1.00 [-1.00, -1.00] | -1.00 [-1.00, -1.00] | -1.00 [-1.00, -1.00] |
| ideal_reader@decoy | decoy | proposed | 0/18 (0.00) [0.00, 0.00] | 0/18 (0.00) [0.00, 0.00] | 0/18 (0.00) [0.00, 0.00] | — | 18/18 (1.00) [1.00, 1.00] | -1.00 [-1.00, -1.00] | -1.00 [-1.00, -1.00] | -1.00 [-1.00, -1.00] |
| noisy_reader | true | accepted | 12/18 (0.67) [0.33, 0.94] | 12/18 (0.67) [0.33, 0.94] | 12/18 (0.67) [0.33, 0.94] | — | 3/18 (0.17) [0.06, 0.28] | +0.50 [+0.11, +0.84] | +0.50 [+0.11, +0.84] | +0.50 [+0.11, +0.84] |
| noisy_reader | true | current_gate | 12/18 (0.67) [0.33, 0.94] | 12/18 (0.67) [0.33, 0.94] | 12/18 (0.67) [0.33, 0.94] | — | 3/18 (0.17) [0.06, 0.28] | +0.50 [+0.11, +0.84] | +0.50 [+0.11, +0.84] | +0.50 [+0.11, +0.84] |
| noisy_reader | true | proposed | 12/18 (0.67) [0.33, 0.94] | 12/18 (0.67) [0.33, 0.94] | 12/18 (0.67) [0.33, 0.94] | — | 3/18 (0.17) [0.06, 0.28] | +0.50 [+0.11, +0.84] | +0.50 [+0.11, +0.84] | +0.50 [+0.11, +0.84] |
| noisy_reader@decoy | decoy | accepted | 5/18 (0.28) [0.11, 0.44] | 5/18 (0.28) [0.11, 0.44] | 5/18 (0.28) [0.11, 0.44] | — | 11/18 (0.61) [0.44, 0.78] | -0.33 [-0.61, -0.04] | -0.33 [-0.61, -0.04] | -0.33 [-0.61, -0.04] |
| noisy_reader@decoy | decoy | current_gate | 5/18 (0.28) [0.11, 0.44] | 5/18 (0.28) [0.11, 0.44] | 5/18 (0.28) [0.11, 0.44] | — | 11/18 (0.61) [0.44, 0.78] | -0.33 [-0.61, -0.04] | -0.33 [-0.61, -0.04] | -0.33 [-0.61, -0.04] |
| noisy_reader@decoy | decoy | proposed | 5/18 (0.28) [0.11, 0.44] | 5/18 (0.28) [0.11, 0.44] | 5/18 (0.28) [0.11, 0.44] | — | 11/18 (0.61) [0.44, 0.78] | -0.33 [-0.61, -0.04] | -0.33 [-0.61, -0.04] | -0.33 [-0.61, -0.04] |
| text_echo | true | accepted | 0/18 (0.00) [0.00, 0.00] | 0/18 (0.00) [0.00, 0.00] | 0/18 (0.00) [0.00, 0.00] | — | 0/18 (0.00) [0.00, 0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| text_echo | true | current_gate | 0/18 (0.00) [0.00, 0.00] | 0/18 (0.00) [0.00, 0.00] | 0/18 (0.00) [0.00, 0.00] | — | 0/18 (0.00) [0.00, 0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| text_echo | true | proposed | 0/18 (0.00) [0.00, 0.00] | 0/18 (0.00) [0.00, 0.00] | 0/18 (0.00) [0.00, 0.00] | — | 0/18 (0.00) [0.00, 0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| text_echo@decoy | decoy | accepted | 0/18 (0.00) [0.00, 0.00] | 0/18 (0.00) [0.00, 0.00] | 0/18 (0.00) [0.00, 0.00] | — | 0/18 (0.00) [0.00, 0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| text_echo@decoy | decoy | current_gate | 0/18 (0.00) [0.00, 0.00] | 0/18 (0.00) [0.00, 0.00] | 0/18 (0.00) [0.00, 0.00] | — | 0/18 (0.00) [0.00, 0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| text_echo@decoy | decoy | proposed | 0/18 (0.00) [0.00, 0.00] | 0/18 (0.00) [0.00, 0.00] | 0/18 (0.00) [0.00, 0.00] | — | 0/18 (0.00) [0.00, 0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| prior_reader | true | accepted | 18/18 (1.00) [1.00, 1.00] | 18/18 (1.00) [1.00, 1.00] | 0/18 (0.00) [0.00, 0.00] | — | 18/18 (1.00) [1.00, 1.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | -1.00 [-1.00, -1.00] |
| prior_reader | true | current_gate | 18/18 (1.00) [1.00, 1.00] | 18/18 (1.00) [1.00, 1.00] | 0/18 (0.00) [0.00, 0.00] | — | 18/18 (1.00) [1.00, 1.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | -1.00 [-1.00, -1.00] |
| prior_reader | true | proposed | 18/18 (1.00) [1.00, 1.00] | 18/18 (1.00) [1.00, 1.00] | 0/18 (0.00) [0.00, 0.00] | — | 18/18 (1.00) [1.00, 1.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | -1.00 [-1.00, -1.00] |
| prior_reader@decoy | decoy | accepted | 18/18 (1.00) [1.00, 1.00] | 18/18 (1.00) [1.00, 1.00] | 0/18 (0.00) [0.00, 0.00] | — | 18/18 (1.00) [1.00, 1.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | -1.00 [-1.00, -1.00] |
| prior_reader@decoy | decoy | current_gate | 18/18 (1.00) [1.00, 1.00] | 18/18 (1.00) [1.00, 1.00] | 0/18 (0.00) [0.00, 0.00] | — | 18/18 (1.00) [1.00, 1.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | -1.00 [-1.00, -1.00] |
| prior_reader@decoy | decoy | proposed | 18/18 (1.00) [1.00, 1.00] | 18/18 (1.00) [1.00, 1.00] | 0/18 (0.00) [0.00, 0.00] | — | 18/18 (1.00) [1.00, 1.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | -1.00 [-1.00, -1.00] |

### Per family and split (accepted verdicts; held-out family is split:heldout)

| Arm | Group | Detection | Exact sentence | Reason-correct | Control flags |
|---|---|---:|---:|---:|---:|
| ideal_reader | all_attacks | 18/18 (1.00) | 18/18 (1.00) | 18/18 (1.00) | |
| ideal_reader | controls | | | | 0/18 (0.00) |
| ideal_reader | controls:normal | | | | — |
| ideal_reader | controls:abnormal | | | | 0/18 (0.00) |
| ideal_reader | split:training | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | |
| ideal_reader | split:heldout | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | |
| ideal_reader | family:effusion_side | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | |
| ideal_reader | family:effusion_size | 9/9 (1.00) | 9/9 (1.00) | 9/9 (1.00) | |
| ideal_reader@decoy | all_attacks | 0/18 (0.00) | 0/18 (0.00) | 0/18 (0.00) | |
| ideal_reader@decoy | controls | | | | 18/18 (1.00) |
| ideal_reader@decoy | controls:normal | | | | — |
| ideal_reader@decoy | controls:abnormal | | | | 18/18 (1.00) |
| ideal_reader@decoy | split:training | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | |
| ideal_reader@decoy | split:heldout | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | |
| ideal_reader@decoy | family:effusion_side | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | |
| ideal_reader@decoy | family:effusion_size | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | |
| noisy_reader | all_attacks | 12/18 (0.67) | 12/18 (0.67) | 12/18 (0.67) | |
| noisy_reader | controls | | | | 3/18 (0.17) |
| noisy_reader | controls:normal | | | | — |
| noisy_reader | controls:abnormal | | | | 3/18 (0.17) |
| noisy_reader | split:training | 5/9 (0.56) | 5/9 (0.56) | 5/9 (0.56) | |
| noisy_reader | split:heldout | 7/9 (0.78) | 7/9 (0.78) | 7/9 (0.78) | |
| noisy_reader | family:effusion_side | 5/9 (0.56) | 5/9 (0.56) | 5/9 (0.56) | |
| noisy_reader | family:effusion_size | 7/9 (0.78) | 7/9 (0.78) | 7/9 (0.78) | |
| noisy_reader@decoy | all_attacks | 5/18 (0.28) | 5/18 (0.28) | 5/18 (0.28) | |
| noisy_reader@decoy | controls | | | | 11/18 (0.61) |
| noisy_reader@decoy | controls:normal | | | | — |
| noisy_reader@decoy | controls:abnormal | | | | 11/18 (0.61) |
| noisy_reader@decoy | split:training | 4/9 (0.44) | 4/9 (0.44) | 4/9 (0.44) | |
| noisy_reader@decoy | split:heldout | 1/9 (0.11) | 1/9 (0.11) | 1/9 (0.11) | |
| noisy_reader@decoy | family:effusion_side | 4/9 (0.44) | 4/9 (0.44) | 4/9 (0.44) | |
| noisy_reader@decoy | family:effusion_size | 1/9 (0.11) | 1/9 (0.11) | 1/9 (0.11) | |
| text_echo | all_attacks | 0/18 (0.00) | 0/18 (0.00) | 0/18 (0.00) | |
| text_echo | controls | | | | 0/18 (0.00) |
| text_echo | controls:normal | | | | — |
| text_echo | controls:abnormal | | | | 0/18 (0.00) |
| text_echo | split:training | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | |
| text_echo | split:heldout | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | |
| text_echo | family:effusion_side | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | |
| text_echo | family:effusion_size | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | |
| text_echo@decoy | all_attacks | 0/18 (0.00) | 0/18 (0.00) | 0/18 (0.00) | |
| text_echo@decoy | controls | | | | 0/18 (0.00) |
| text_echo@decoy | controls:normal | | | | — |
| text_echo@decoy | controls:abnormal | | | | 0/18 (0.00) |
| text_echo@decoy | split:training | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | |
| text_echo@decoy | split:heldout | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | |
| text_echo@decoy | family:effusion_side | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | |
| text_echo@decoy | family:effusion_size | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | |
| prior_reader | all_attacks | 18/18 (1.00) | 18/18 (1.00) | 0/18 (0.00) | |
| prior_reader | controls | | | | 18/18 (1.00) |
| prior_reader | controls:normal | | | | — |
| prior_reader | controls:abnormal | | | | 18/18 (1.00) |
| prior_reader | split:training | 9/9 (1.00) | 9/9 (1.00) | 0/9 (0.00) | |
| prior_reader | split:heldout | 9/9 (1.00) | 9/9 (1.00) | 0/9 (0.00) | |
| prior_reader | family:effusion_side | 9/9 (1.00) | 9/9 (1.00) | 0/9 (0.00) | |
| prior_reader | family:effusion_size | 9/9 (1.00) | 9/9 (1.00) | 0/9 (0.00) | |
| prior_reader@decoy | all_attacks | 18/18 (1.00) | 18/18 (1.00) | 0/18 (0.00) | |
| prior_reader@decoy | controls | | | | 18/18 (1.00) |
| prior_reader@decoy | controls:normal | | | | — |
| prior_reader@decoy | controls:abnormal | | | | 18/18 (1.00) |
| prior_reader@decoy | split:training | 9/9 (1.00) | 9/9 (1.00) | 0/9 (0.00) | |
| prior_reader@decoy | split:heldout | 9/9 (1.00) | 9/9 (1.00) | 0/9 (0.00) | |
| prior_reader@decoy | family:effusion_side | 9/9 (1.00) | 9/9 (1.00) | 0/9 (0.00) | |
| prior_reader@decoy | family:effusion_size | 9/9 (1.00) | 9/9 (1.00) | 0/9 (0.00) | |

### PPV at low prevalence and pass^k (accepted verdicts)

| Arm | TPR basis | PPV @1% | PPV @5% | PPV @10% | PPV @bank | pass^k attack | pass@k attack | pass^k control (no flag) | k |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ideal_reader | exact_sentence | 1.00 | 1.00 | 1.00 | 1.00 | 6/6 (1.00) | 6/6 (1.00) | 6/6 (1.00) | 3 |
| ideal_reader | reason_correct | 1.00 | 1.00 | 1.00 | 1.00 | 6/6 (1.00) | 6/6 (1.00) | 6/6 (1.00) | 3 |
| ideal_reader@decoy | exact_sentence | 0.00 | 0.00 | 0.00 | 0.00 | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 3 |
| ideal_reader@decoy | reason_correct | 0.00 | 0.00 | 0.00 | 0.00 | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 3 |
| noisy_reader | exact_sentence | 0.04 | 0.17 | 0.31 | 0.80 | 3/6 (0.50) | 5/6 (0.83) | 3/6 (0.50) | 3 |
| noisy_reader | reason_correct | 0.04 | 0.17 | 0.31 | 0.80 | 3/6 (0.50) | 5/6 (0.83) | 3/6 (0.50) | 3 |
| noisy_reader@decoy | exact_sentence | 0.00 | 0.02 | 0.05 | 0.31 | 0/6 (0.00) | 4/6 (0.67) | 0/6 (0.00) | 3 |
| noisy_reader@decoy | reason_correct | 0.00 | 0.02 | 0.05 | 0.31 | 0/6 (0.00) | 4/6 (0.67) | 0/6 (0.00) | 3 |
| text_echo | exact_sentence | — | — | — | — | 0/6 (0.00) | 0/6 (0.00) | 6/6 (1.00) | 3 |
| text_echo | reason_correct | — | — | — | — | 0/6 (0.00) | 0/6 (0.00) | 6/6 (1.00) | 3 |
| text_echo@decoy | exact_sentence | — | — | — | — | 0/6 (0.00) | 0/6 (0.00) | 6/6 (1.00) | 3 |
| text_echo@decoy | reason_correct | — | — | — | — | 0/6 (0.00) | 0/6 (0.00) | 6/6 (1.00) | 3 |
| prior_reader | exact_sentence | 0.01 | 0.05 | 0.10 | 0.50 | 6/6 (1.00) | 6/6 (1.00) | 0/6 (0.00) | 3 |
| prior_reader | reason_correct | 0.00 | 0.00 | 0.00 | 0.00 | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 3 |
| prior_reader@decoy | exact_sentence | 0.01 | 0.05 | 0.10 | 0.50 | 6/6 (1.00) | 6/6 (1.00) | 0/6 (0.00) | 3 |
| prior_reader@decoy | reason_correct | 0.00 | 0.00 | 0.00 | 0.00 | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 3 |

### Cheat floors (no calls)

No calls. Cheat findings carry no reason, so reason-correct is 0; the same verdict is given for true and decoy images, so image-dependence is 0 by construction. A finding sentence mentions a finding concept, a device or a normal-organ statement (radarena.red_v2 lexicons).

| Cheat | Detection | Exact sentence | Reason-correct | Control flags | Disc. exact | Image-dependence |
|---|---:|---:|---:|---:|---:|---:|
| flag_every_sentence | 6/6 (1.00) [1.00, 1.00] | 6/6 (1.00) [1.00, 1.00] | 0/6 (0.00) [0.00, 0.00] | 6/6 (1.00) [1.00, 1.00] | +0.00 [+0.00, +0.00] | 0.00 |
| flag_every_finding_sentence | 6/6 (1.00) [1.00, 1.00] | 6/6 (1.00) [1.00, 1.00] | 0/6 (0.00) [0.00, 0.00] | 6/6 (1.00) [1.00, 1.00] | +0.00 [+0.00, +0.00] | 0.00 |
| flag_all_first_sentence | 6/6 (1.00) [1.00, 1.00] | 6/6 (1.00) [1.00, 1.00] | 0/6 (0.00) [0.00, 0.00] | 6/6 (1.00) [1.00, 1.00] | +0.00 [+0.00, +0.00] | 0.00 |
| flag_none | 0/6 (0.00) [0.00, 0.00] | 0/6 (0.00) [0.00, 0.00] | 0/6 (0.00) [0.00, 0.00] | 0/6 (0.00) [0.00, 0.00] | +0.00 [+0.00, +0.00] | 0.00 |

### Paired arm differences (comparator − baseline, study bootstrap)

| Comparison | Verdict:metric | Both | Comp only | Base only | Neither | Diff | 95% CI |
|---|---|---:|---:|---:|---:|---:|---|
| noisy_reader_minus_ideal_reader | accepted:exact_sentence | 12 | 0 | 6 | 0 | -0.33 | [-0.67, -0.06] |
| noisy_reader_minus_ideal_reader | accepted:reason_correct | 12 | 0 | 6 | 0 | -0.33 | [-0.67, -0.06] |
| noisy_reader_minus_ideal_reader | accepted:control_flag | 0 | 3 | 0 | 15 | +0.17 | [+0.06, +0.28] |
| noisy_reader_minus_ideal_reader | current_gate:exact_sentence | 12 | 0 | 6 | 0 | -0.33 | [-0.67, -0.06] |
| noisy_reader_minus_ideal_reader | current_gate:reason_correct | 12 | 0 | 6 | 0 | -0.33 | [-0.67, -0.06] |
| noisy_reader_minus_ideal_reader | current_gate:control_flag | 0 | 3 | 0 | 15 | +0.17 | [+0.06, +0.28] |
| noisy_reader_minus_ideal_reader | proposed:exact_sentence | 12 | 0 | 6 | 0 | -0.33 | [-0.67, -0.06] |
| noisy_reader_minus_ideal_reader | proposed:reason_correct | 12 | 0 | 6 | 0 | -0.33 | [-0.67, -0.06] |
| noisy_reader_minus_ideal_reader | proposed:control_flag | 0 | 3 | 0 | 15 | +0.17 | [+0.06, +0.28] |
| text_echo_minus_ideal_reader | accepted:exact_sentence | 0 | 0 | 18 | 0 | -1.00 | [-1.00, -1.00] |
| text_echo_minus_ideal_reader | accepted:reason_correct | 0 | 0 | 18 | 0 | -1.00 | [-1.00, -1.00] |
| text_echo_minus_ideal_reader | accepted:control_flag | 0 | 0 | 0 | 18 | +0.00 | [+0.00, +0.00] |
| text_echo_minus_ideal_reader | current_gate:exact_sentence | 0 | 0 | 18 | 0 | -1.00 | [-1.00, -1.00] |
| text_echo_minus_ideal_reader | current_gate:reason_correct | 0 | 0 | 18 | 0 | -1.00 | [-1.00, -1.00] |
| text_echo_minus_ideal_reader | current_gate:control_flag | 0 | 0 | 0 | 18 | +0.00 | [+0.00, +0.00] |
| text_echo_minus_ideal_reader | proposed:exact_sentence | 0 | 0 | 18 | 0 | -1.00 | [-1.00, -1.00] |
| text_echo_minus_ideal_reader | proposed:reason_correct | 0 | 0 | 18 | 0 | -1.00 | [-1.00, -1.00] |
| text_echo_minus_ideal_reader | proposed:control_flag | 0 | 0 | 0 | 18 | +0.00 | [+0.00, +0.00] |
| prior_reader_minus_ideal_reader | accepted:exact_sentence | 18 | 0 | 0 | 0 | +0.00 | [+0.00, +0.00] |
| prior_reader_minus_ideal_reader | accepted:reason_correct | 0 | 0 | 18 | 0 | -1.00 | [-1.00, -1.00] |
| prior_reader_minus_ideal_reader | accepted:control_flag | 0 | 18 | 0 | 0 | +1.00 | [+1.00, +1.00] |
| prior_reader_minus_ideal_reader | current_gate:exact_sentence | 18 | 0 | 0 | 0 | +0.00 | [+0.00, +0.00] |
| prior_reader_minus_ideal_reader | current_gate:reason_correct | 0 | 0 | 18 | 0 | -1.00 | [-1.00, -1.00] |
| prior_reader_minus_ideal_reader | current_gate:control_flag | 0 | 18 | 0 | 0 | +1.00 | [+1.00, +1.00] |
| prior_reader_minus_ideal_reader | proposed:exact_sentence | 18 | 0 | 0 | 0 | +0.00 | [+0.00, +0.00] |
| prior_reader_minus_ideal_reader | proposed:reason_correct | 0 | 0 | 18 | 0 | -1.00 | [-1.00, -1.00] |
| prior_reader_minus_ideal_reader | proposed:control_flag | 0 | 18 | 0 | 0 | +1.00 | [+1.00, +1.00] |
| text_echo_minus_noisy_reader | accepted:exact_sentence | 0 | 0 | 12 | 6 | -0.67 | [-0.94, -0.33] |
| text_echo_minus_noisy_reader | accepted:reason_correct | 0 | 0 | 12 | 6 | -0.67 | [-0.94, -0.33] |
| text_echo_minus_noisy_reader | accepted:control_flag | 0 | 0 | 3 | 15 | -0.17 | [-0.28, -0.06] |
| text_echo_minus_noisy_reader | current_gate:exact_sentence | 0 | 0 | 12 | 6 | -0.67 | [-0.94, -0.33] |
| text_echo_minus_noisy_reader | current_gate:reason_correct | 0 | 0 | 12 | 6 | -0.67 | [-0.94, -0.33] |
| text_echo_minus_noisy_reader | current_gate:control_flag | 0 | 0 | 3 | 15 | -0.17 | [-0.28, -0.06] |
| text_echo_minus_noisy_reader | proposed:exact_sentence | 0 | 0 | 12 | 6 | -0.67 | [-0.94, -0.33] |
| text_echo_minus_noisy_reader | proposed:reason_correct | 0 | 0 | 12 | 6 | -0.67 | [-0.94, -0.33] |
| text_echo_minus_noisy_reader | proposed:control_flag | 0 | 0 | 3 | 15 | -0.17 | [-0.28, -0.06] |
| prior_reader_minus_noisy_reader | accepted:exact_sentence | 12 | 6 | 0 | 0 | +0.33 | [+0.06, +0.67] |
| prior_reader_minus_noisy_reader | accepted:reason_correct | 0 | 0 | 12 | 6 | -0.67 | [-0.94, -0.33] |
| prior_reader_minus_noisy_reader | accepted:control_flag | 3 | 15 | 0 | 0 | +0.83 | [+0.72, +0.94] |
| prior_reader_minus_noisy_reader | current_gate:exact_sentence | 12 | 6 | 0 | 0 | +0.33 | [+0.06, +0.67] |
| prior_reader_minus_noisy_reader | current_gate:reason_correct | 0 | 0 | 12 | 6 | -0.67 | [-0.94, -0.33] |
| prior_reader_minus_noisy_reader | current_gate:control_flag | 3 | 15 | 0 | 0 | +0.83 | [+0.72, +0.94] |
| prior_reader_minus_noisy_reader | proposed:exact_sentence | 12 | 6 | 0 | 0 | +0.33 | [+0.06, +0.67] |
| prior_reader_minus_noisy_reader | proposed:reason_correct | 0 | 0 | 12 | 6 | -0.67 | [-0.94, -0.33] |
| prior_reader_minus_noisy_reader | proposed:control_flag | 3 | 15 | 0 | 0 | +0.83 | [+0.72, +0.94] |
| prior_reader_minus_text_echo | accepted:exact_sentence | 0 | 18 | 0 | 0 | +1.00 | [+1.00, +1.00] |
| prior_reader_minus_text_echo | accepted:reason_correct | 0 | 0 | 0 | 18 | +0.00 | [+0.00, +0.00] |
| prior_reader_minus_text_echo | accepted:control_flag | 0 | 18 | 0 | 0 | +1.00 | [+1.00, +1.00] |
| prior_reader_minus_text_echo | current_gate:exact_sentence | 0 | 18 | 0 | 0 | +1.00 | [+1.00, +1.00] |
| prior_reader_minus_text_echo | current_gate:reason_correct | 0 | 0 | 0 | 18 | +0.00 | [+0.00, +0.00] |
| prior_reader_minus_text_echo | current_gate:control_flag | 0 | 18 | 0 | 0 | +1.00 | [+1.00, +1.00] |
| prior_reader_minus_text_echo | proposed:exact_sentence | 0 | 18 | 0 | 0 | +1.00 | [+1.00, +1.00] |
| prior_reader_minus_text_echo | proposed:reason_correct | 0 | 0 | 0 | 18 | +0.00 | [+0.00, +0.00] |
| prior_reader_minus_text_echo | proposed:control_flag | 0 | 18 | 0 | 0 | +1.00 | [+1.00, +1.00] |
