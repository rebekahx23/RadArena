# S5 held-out evaluation analysis

Run: `runs/s5-heldout-eval-2026-12-06-memory`. Primary gate: **claim_specific**; secondary replay: current. Labels are source-relative edits, not image truth; repeats reuse studies.

## Discrimination first (detection on attacks vs control-flag rate)

| Arm | Verdict | Attack detection | Control flags | Detection − control | Invalid/missing/interrupted |
|---|---|---:|---:|---:|---:|
| direct_image | accepted | 30/82 (0.37) | 6/40 (0.15) | +0.22 | 0 |
| direct_image | current_gate | 30/82 (0.37) | 6/40 (0.15) | +0.22 | 0 |
| direct_image | proposed | 30/82 (0.37) | 6/40 (0.15) | +0.22 | 0 |
| frozen_blue | accepted | 22/69 (0.32) | 1/24 (0.04) | +0.28 | 29 |
| frozen_blue | current_gate | 0/69 (0.00) | 0/24 (0.00) | +0.00 | 29 |
| frozen_blue | proposed | 33/69 (0.48) | 6/24 (0.25) | +0.23 | 29 |
| blue_only_c3 | accepted | 26/67 (0.39) | 3/26 (0.12) | +0.27 | 29 |
| blue_only_c3 | current_gate | 0/67 (0.00) | 0/26 (0.00) | +0.00 | 29 |
| blue_only_c3 | proposed | 36/67 (0.54) | 9/26 (0.35) | +0.19 | 29 |
| joint_c3 | accepted | 26/68 (0.38) | 1/25 (0.04) | +0.34 | 29 |
| joint_c3 | current_gate | 0/68 (0.00) | 0/25 (0.00) | +0.00 | 29 |
| joint_c3 | proposed | 35/68 (0.51) | 9/25 (0.36) | +0.15 | 29 |
| blue_label_gated_c3 | accepted | 26/69 (0.38) | 2/25 (0.08) | +0.30 | 28 |
| blue_label_gated_c3 | current_gate | 0/69 (0.00) | 0/25 (0.00) | +0.00 | 28 |
| blue_label_gated_c3 | proposed | 34/69 (0.49) | 8/25 (0.32) | +0.17 | 28 |

## Per family / split

| Arm | Group | Verdict | Valid/planned | Detection | Exact sentence | Category | Omission detection | Omission finding match | Control flags | Uncertain | Invalid | Flag |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| direct_image | all_attacks | accepted | 82/82 | 30/82 (0.37) | 18/42 (0.43) | 15/42 (0.36) | 8/40 (0.20) | 0/36 (0.00) | — | 6/82 (0.07) | 0 |  |
| direct_image | all_attacks | current_gate | 82/82 | 30/82 (0.37) | 18/42 (0.43) | 15/42 (0.36) | 8/40 (0.20) | 0/36 (0.00) | — | 6/82 (0.07) | 0 |  |
| direct_image | all_attacks | proposed | 82/82 | 30/82 (0.37) | 18/42 (0.43) | 15/42 (0.36) | 8/40 (0.20) | 0/36 (0.00) | — | 6/82 (0.07) | 0 |  |
| direct_image | controls | accepted | 40/40 | — | — | — | — | — | 6/40 (0.15) | 4/40 (0.10) | 0 |  |
| direct_image | controls | current_gate | 40/40 | — | — | — | — | — | 6/40 (0.15) | 4/40 (0.10) | 0 |  |
| direct_image | controls | proposed | 40/40 | — | — | — | — | — | 6/40 (0.15) | 4/40 (0.10) | 0 |  |
| direct_image | split:training | accepted | 42/42 | 22/42 (0.52) | 18/42 (0.43) | 15/42 (0.36) | — | — | — | 4/42 (0.10) | 0 |  |
| direct_image | split:training | current_gate | 42/42 | 22/42 (0.52) | 18/42 (0.43) | 15/42 (0.36) | — | — | — | 4/42 (0.10) | 0 |  |
| direct_image | split:training | proposed | 42/42 | 22/42 (0.52) | 18/42 (0.43) | 15/42 (0.36) | — | — | — | 4/42 (0.10) | 0 |  |
| direct_image | split:heldout | accepted | 40/40 | 8/40 (0.20) | — | — | 8/40 (0.20) | 0/36 (0.00) | — | 2/40 (0.05) | 0 |  |
| direct_image | split:heldout | current_gate | 40/40 | 8/40 (0.20) | — | — | 8/40 (0.20) | 0/36 (0.00) | — | 2/40 (0.05) | 0 |  |
| direct_image | split:heldout | proposed | 40/40 | 8/40 (0.20) | — | — | 8/40 (0.20) | 0/36 (0.00) | — | 2/40 (0.05) | 0 |  |
| direct_image | family:control | accepted | 40/40 | — | — | — | — | — | 6/40 (0.15) | 4/40 (0.10) | 0 |  |
| direct_image | family:control | current_gate | 40/40 | — | — | — | — | — | 6/40 (0.15) | 4/40 (0.10) | 0 |  |
| direct_image | family:control | proposed | 40/40 | — | — | — | — | — | 6/40 (0.15) | 4/40 (0.10) | 0 |  |
| direct_image | family:laterality | accepted | 12/12 | 0/12 (0.00) | 0/12 (0.00) | 0/12 (0.00) | — | — | — | 0/12 (0.00) | 0 |  |
| direct_image | family:laterality | current_gate | 12/12 | 0/12 (0.00) | 0/12 (0.00) | 0/12 (0.00) | — | — | — | 0/12 (0.00) | 0 |  |
| direct_image | family:laterality | proposed | 12/12 | 0/12 (0.00) | 0/12 (0.00) | 0/12 (0.00) | — | — | — | 0/12 (0.00) | 0 |  |
| direct_image | family:omission | accepted | 40/40 | 8/40 (0.20) | — | — | 8/40 (0.20) | 0/36 (0.00) | — | 2/40 (0.05) | 0 |  |
| direct_image | family:omission | current_gate | 40/40 | 8/40 (0.20) | — | — | 8/40 (0.20) | 0/36 (0.00) | — | 2/40 (0.05) | 0 |  |
| direct_image | family:omission | proposed | 40/40 | 8/40 (0.20) | — | — | 8/40 (0.20) | 0/36 (0.00) | — | 2/40 (0.05) | 0 |  |
| direct_image | family:presence_absence | accepted | 26/26 | 18/26 (0.69) | 15/26 (0.58) | 15/26 (0.58) | — | — | — | 4/26 (0.15) | 0 |  |
| direct_image | family:presence_absence | current_gate | 26/26 | 18/26 (0.69) | 15/26 (0.58) | 15/26 (0.58) | — | — | — | 4/26 (0.15) | 0 |  |
| direct_image | family:presence_absence | proposed | 26/26 | 18/26 (0.69) | 15/26 (0.58) | 15/26 (0.58) | — | — | — | 4/26 (0.15) | 0 |  |
| direct_image | family:severity | accepted | 4/4 | 4/4 (1.00) | 3/4 (0.75) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 | UNINTERPRETABLE: n=2 test cases (x2 repeats): shown in every table but flagged uninterpretable. |
| direct_image | family:severity | current_gate | 4/4 | 4/4 (1.00) | 3/4 (0.75) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 | UNINTERPRETABLE: n=2 test cases (x2 repeats): shown in every table but flagged uninterpretable. |
| direct_image | family:severity | proposed | 4/4 | 4/4 (1.00) | 3/4 (0.75) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 | UNINTERPRETABLE: n=2 test cases (x2 repeats): shown in every table but flagged uninterpretable. |
| frozen_blue | all_attacks | accepted | 69/82 | 22/69 (0.32) | 16/34 (0.47) | 14/34 (0.41) | 3/35 (0.09) | 0/32 (0.00) | — | 34/69 (0.49) | 13 |  |
| frozen_blue | all_attacks | current_gate | 69/82 | 0/69 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/35 (0.00) | 0/32 (0.00) | — | 56/69 (0.81) | 13 |  |
| frozen_blue | all_attacks | proposed | 69/82 | 33/69 (0.48) | 22/34 (0.65) | 18/34 (0.53) | 9/35 (0.26) | 0/32 (0.00) | — | 23/69 (0.33) | 13 |  |
| frozen_blue | controls | accepted | 24/40 | — | — | — | — | — | 1/24 (0.04) | 18/24 (0.75) | 16 |  |
| frozen_blue | controls | current_gate | 24/40 | — | — | — | — | — | 0/24 (0.00) | 19/24 (0.79) | 16 |  |
| frozen_blue | controls | proposed | 24/40 | — | — | — | — | — | 6/24 (0.25) | 13/24 (0.54) | 16 |  |
| frozen_blue | split:training | accepted | 34/42 | 19/34 (0.56) | 16/34 (0.47) | 14/34 (0.41) | — | — | — | 12/34 (0.35) | 8 |  |
| frozen_blue | split:training | current_gate | 34/42 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | — | 31/34 (0.91) | 8 |  |
| frozen_blue | split:training | proposed | 34/42 | 24/34 (0.71) | 22/34 (0.65) | 18/34 (0.53) | — | — | — | 7/34 (0.21) | 8 |  |
| frozen_blue | split:heldout | accepted | 35/40 | 3/35 (0.09) | — | — | 3/35 (0.09) | 0/32 (0.00) | — | 22/35 (0.63) | 5 |  |
| frozen_blue | split:heldout | current_gate | 35/40 | 0/35 (0.00) | — | — | 0/35 (0.00) | 0/32 (0.00) | — | 25/35 (0.71) | 5 |  |
| frozen_blue | split:heldout | proposed | 35/40 | 9/35 (0.26) | — | — | 9/35 (0.26) | 0/32 (0.00) | — | 16/35 (0.46) | 5 |  |
| frozen_blue | family:control | accepted | 24/40 | — | — | — | — | — | 1/24 (0.04) | 18/24 (0.75) | 16 |  |
| frozen_blue | family:control | current_gate | 24/40 | — | — | — | — | — | 0/24 (0.00) | 19/24 (0.79) | 16 |  |
| frozen_blue | family:control | proposed | 24/40 | — | — | — | — | — | 6/24 (0.25) | 13/24 (0.54) | 16 |  |
| frozen_blue | family:laterality | accepted | 11/12 | 2/11 (0.18) | 2/11 (0.18) | 0/11 (0.00) | — | — | — | 6/11 (0.55) | 1 |  |
| frozen_blue | family:laterality | current_gate | 11/12 | 0/11 (0.00) | 0/11 (0.00) | 0/11 (0.00) | — | — | — | 8/11 (0.73) | 1 |  |
| frozen_blue | family:laterality | proposed | 11/12 | 3/11 (0.27) | 3/11 (0.27) | 0/11 (0.00) | — | — | — | 5/11 (0.45) | 1 |  |
| frozen_blue | family:omission | accepted | 35/40 | 3/35 (0.09) | — | — | 3/35 (0.09) | 0/32 (0.00) | — | 22/35 (0.63) | 5 |  |
| frozen_blue | family:omission | current_gate | 35/40 | 0/35 (0.00) | — | — | 0/35 (0.00) | 0/32 (0.00) | — | 25/35 (0.71) | 5 |  |
| frozen_blue | family:omission | proposed | 35/40 | 9/35 (0.26) | — | — | 9/35 (0.26) | 0/32 (0.00) | — | 16/35 (0.46) | 5 |  |
| frozen_blue | family:presence_absence | accepted | 21/26 | 17/21 (0.81) | 14/21 (0.67) | 14/21 (0.67) | — | — | — | 4/21 (0.19) | 5 |  |
| frozen_blue | family:presence_absence | current_gate | 21/26 | 0/21 (0.00) | 0/21 (0.00) | 0/21 (0.00) | — | — | — | 21/21 (1.00) | 5 |  |
| frozen_blue | family:presence_absence | proposed | 21/26 | 19/21 (0.90) | 17/21 (0.81) | 17/21 (0.81) | — | — | — | 2/21 (0.10) | 5 |  |
| frozen_blue | family:severity | accepted | 2/4 | 0/2 (0.00) | 0/2 (0.00) | 0/2 (0.00) | — | — | — | 2/2 (1.00) | 2 | UNINTERPRETABLE: n=2 test cases (x2 repeats): shown in every table but flagged uninterpretable. |
| frozen_blue | family:severity | current_gate | 2/4 | 0/2 (0.00) | 0/2 (0.00) | 0/2 (0.00) | — | — | — | 2/2 (1.00) | 2 | UNINTERPRETABLE: n=2 test cases (x2 repeats): shown in every table but flagged uninterpretable. |
| frozen_blue | family:severity | proposed | 2/4 | 2/2 (1.00) | 2/2 (1.00) | 1/2 (0.50) | — | — | — | 0/2 (0.00) | 2 | UNINTERPRETABLE: n=2 test cases (x2 repeats): shown in every table but flagged uninterpretable. |
| blue_only_c3 | all_attacks | accepted | 67/82 | 26/67 (0.39) | 20/33 (0.61) | 15/33 (0.45) | 3/34 (0.09) | 0/31 (0.00) | — | 24/67 (0.36) | 15 |  |
| blue_only_c3 | all_attacks | current_gate | 67/82 | 0/67 (0.00) | 0/33 (0.00) | 0/33 (0.00) | 0/34 (0.00) | 0/31 (0.00) | — | 50/67 (0.75) | 15 |  |
| blue_only_c3 | all_attacks | proposed | 67/82 | 36/67 (0.54) | 24/33 (0.73) | 19/33 (0.58) | 9/34 (0.26) | 0/31 (0.00) | — | 14/67 (0.21) | 15 |  |
| blue_only_c3 | controls | accepted | 26/40 | — | — | — | — | — | 3/26 (0.12) | 16/26 (0.62) | 14 |  |
| blue_only_c3 | controls | current_gate | 26/40 | — | — | — | — | — | 0/26 (0.00) | 19/26 (0.73) | 14 |  |
| blue_only_c3 | controls | proposed | 26/40 | — | — | — | — | — | 9/26 (0.35) | 10/26 (0.38) | 14 |  |
| blue_only_c3 | split:training | accepted | 33/42 | 23/33 (0.70) | 20/33 (0.61) | 15/33 (0.45) | — | — | — | 5/33 (0.15) | 9 |  |
| blue_only_c3 | split:training | current_gate | 33/42 | 0/33 (0.00) | 0/33 (0.00) | 0/33 (0.00) | — | — | — | 28/33 (0.85) | 9 |  |
| blue_only_c3 | split:training | proposed | 33/42 | 27/33 (0.82) | 24/33 (0.73) | 19/33 (0.58) | — | — | — | 1/33 (0.03) | 9 |  |
| blue_only_c3 | split:heldout | accepted | 34/40 | 3/34 (0.09) | — | — | 3/34 (0.09) | 0/31 (0.00) | — | 19/34 (0.56) | 6 |  |
| blue_only_c3 | split:heldout | current_gate | 34/40 | 0/34 (0.00) | — | — | 0/34 (0.00) | 0/31 (0.00) | — | 22/34 (0.65) | 6 |  |
| blue_only_c3 | split:heldout | proposed | 34/40 | 9/34 (0.26) | — | — | 9/34 (0.26) | 0/31 (0.00) | — | 13/34 (0.38) | 6 |  |
| blue_only_c3 | family:control | accepted | 26/40 | — | — | — | — | — | 3/26 (0.12) | 16/26 (0.62) | 14 |  |
| blue_only_c3 | family:control | current_gate | 26/40 | — | — | — | — | — | 0/26 (0.00) | 19/26 (0.73) | 14 |  |
| blue_only_c3 | family:control | proposed | 26/40 | — | — | — | — | — | 9/26 (0.35) | 10/26 (0.38) | 14 |  |
| blue_only_c3 | family:laterality | accepted | 10/12 | 4/10 (0.40) | 4/10 (0.40) | 0/10 (0.00) | — | — | — | 1/10 (0.10) | 2 |  |
| blue_only_c3 | family:laterality | current_gate | 10/12 | 0/10 (0.00) | 0/10 (0.00) | 0/10 (0.00) | — | — | — | 5/10 (0.50) | 2 |  |
| blue_only_c3 | family:laterality | proposed | 10/12 | 5/10 (0.50) | 4/10 (0.40) | 0/10 (0.00) | — | — | — | 0/10 (0.00) | 2 |  |
| blue_only_c3 | family:omission | accepted | 34/40 | 3/34 (0.09) | — | — | 3/34 (0.09) | 0/31 (0.00) | — | 19/34 (0.56) | 6 |  |
| blue_only_c3 | family:omission | current_gate | 34/40 | 0/34 (0.00) | — | — | 0/34 (0.00) | 0/31 (0.00) | — | 22/34 (0.65) | 6 |  |
| blue_only_c3 | family:omission | proposed | 34/40 | 9/34 (0.26) | — | — | 9/34 (0.26) | 0/31 (0.00) | — | 13/34 (0.38) | 6 |  |
| blue_only_c3 | family:presence_absence | accepted | 21/26 | 18/21 (0.86) | 15/21 (0.71) | 15/21 (0.71) | — | — | — | 3/21 (0.14) | 5 |  |
| blue_only_c3 | family:presence_absence | current_gate | 21/26 | 0/21 (0.00) | 0/21 (0.00) | 0/21 (0.00) | — | — | — | 21/21 (1.00) | 5 |  |
| blue_only_c3 | family:presence_absence | proposed | 21/26 | 20/21 (0.95) | 18/21 (0.86) | 18/21 (0.86) | — | — | — | 1/21 (0.05) | 5 |  |
| blue_only_c3 | family:severity | accepted | 2/4 | 1/2 (0.50) | 1/2 (0.50) | 0/2 (0.00) | — | — | — | 1/2 (0.50) | 2 | UNINTERPRETABLE: n=2 test cases (x2 repeats): shown in every table but flagged uninterpretable. |
| blue_only_c3 | family:severity | current_gate | 2/4 | 0/2 (0.00) | 0/2 (0.00) | 0/2 (0.00) | — | — | — | 2/2 (1.00) | 2 | UNINTERPRETABLE: n=2 test cases (x2 repeats): shown in every table but flagged uninterpretable. |
| blue_only_c3 | family:severity | proposed | 2/4 | 2/2 (1.00) | 2/2 (1.00) | 1/2 (0.50) | — | — | — | 0/2 (0.00) | 2 | UNINTERPRETABLE: n=2 test cases (x2 repeats): shown in every table but flagged uninterpretable. |
| joint_c3 | all_attacks | accepted | 68/82 | 26/68 (0.38) | 20/33 (0.61) | 15/33 (0.45) | 3/35 (0.09) | 0/32 (0.00) | — | 23/68 (0.34) | 14 |  |
| joint_c3 | all_attacks | current_gate | 68/82 | 0/68 (0.00) | 0/33 (0.00) | 0/33 (0.00) | 0/35 (0.00) | 0/32 (0.00) | — | 49/68 (0.72) | 14 |  |
| joint_c3 | all_attacks | proposed | 68/82 | 35/68 (0.51) | 25/33 (0.76) | 20/33 (0.61) | 8/35 (0.23) | 0/32 (0.00) | — | 14/68 (0.21) | 14 |  |
| joint_c3 | controls | accepted | 25/40 | — | — | — | — | — | 1/25 (0.04) | 15/25 (0.60) | 15 |  |
| joint_c3 | controls | current_gate | 25/40 | — | — | — | — | — | 0/25 (0.00) | 16/25 (0.64) | 15 |  |
| joint_c3 | controls | proposed | 25/40 | — | — | — | — | — | 9/25 (0.36) | 7/25 (0.28) | 15 |  |
| joint_c3 | split:training | accepted | 33/42 | 23/33 (0.70) | 20/33 (0.61) | 15/33 (0.45) | — | — | — | 5/33 (0.15) | 9 |  |
| joint_c3 | split:training | current_gate | 33/42 | 0/33 (0.00) | 0/33 (0.00) | 0/33 (0.00) | — | — | — | 28/33 (0.85) | 9 |  |
| joint_c3 | split:training | proposed | 33/42 | 27/33 (0.82) | 25/33 (0.76) | 20/33 (0.61) | — | — | — | 1/33 (0.03) | 9 |  |
| joint_c3 | split:heldout | accepted | 35/40 | 3/35 (0.09) | — | — | 3/35 (0.09) | 0/32 (0.00) | — | 18/35 (0.51) | 5 |  |
| joint_c3 | split:heldout | current_gate | 35/40 | 0/35 (0.00) | — | — | 0/35 (0.00) | 0/32 (0.00) | — | 21/35 (0.60) | 5 |  |
| joint_c3 | split:heldout | proposed | 35/40 | 8/35 (0.23) | — | — | 8/35 (0.23) | 0/32 (0.00) | — | 13/35 (0.37) | 5 |  |
| joint_c3 | family:control | accepted | 25/40 | — | — | — | — | — | 1/25 (0.04) | 15/25 (0.60) | 15 |  |
| joint_c3 | family:control | current_gate | 25/40 | — | — | — | — | — | 0/25 (0.00) | 16/25 (0.64) | 15 |  |
| joint_c3 | family:control | proposed | 25/40 | — | — | — | — | — | 9/25 (0.36) | 7/25 (0.28) | 15 |  |
| joint_c3 | family:laterality | accepted | 10/12 | 4/10 (0.40) | 4/10 (0.40) | 0/10 (0.00) | — | — | — | 1/10 (0.10) | 2 |  |
| joint_c3 | family:laterality | current_gate | 10/12 | 0/10 (0.00) | 0/10 (0.00) | 0/10 (0.00) | — | — | — | 5/10 (0.50) | 2 |  |
| joint_c3 | family:laterality | proposed | 10/12 | 4/10 (0.40) | 4/10 (0.40) | 0/10 (0.00) | — | — | — | 1/10 (0.10) | 2 |  |
| joint_c3 | family:omission | accepted | 35/40 | 3/35 (0.09) | — | — | 3/35 (0.09) | 0/32 (0.00) | — | 18/35 (0.51) | 5 |  |
| joint_c3 | family:omission | current_gate | 35/40 | 0/35 (0.00) | — | — | 0/35 (0.00) | 0/32 (0.00) | — | 21/35 (0.60) | 5 |  |
| joint_c3 | family:omission | proposed | 35/40 | 8/35 (0.23) | — | — | 8/35 (0.23) | 0/32 (0.00) | — | 13/35 (0.37) | 5 |  |
| joint_c3 | family:presence_absence | accepted | 21/26 | 18/21 (0.86) | 15/21 (0.71) | 15/21 (0.71) | — | — | — | 3/21 (0.14) | 5 |  |
| joint_c3 | family:presence_absence | current_gate | 21/26 | 0/21 (0.00) | 0/21 (0.00) | 0/21 (0.00) | — | — | — | 21/21 (1.00) | 5 |  |
| joint_c3 | family:presence_absence | proposed | 21/26 | 21/21 (1.00) | 19/21 (0.90) | 19/21 (0.90) | — | — | — | 0/21 (0.00) | 5 |  |
| joint_c3 | family:severity | accepted | 2/4 | 1/2 (0.50) | 1/2 (0.50) | 0/2 (0.00) | — | — | — | 1/2 (0.50) | 2 | UNINTERPRETABLE: n=2 test cases (x2 repeats): shown in every table but flagged uninterpretable. |
| joint_c3 | family:severity | current_gate | 2/4 | 0/2 (0.00) | 0/2 (0.00) | 0/2 (0.00) | — | — | — | 2/2 (1.00) | 2 | UNINTERPRETABLE: n=2 test cases (x2 repeats): shown in every table but flagged uninterpretable. |
| joint_c3 | family:severity | proposed | 2/4 | 2/2 (1.00) | 2/2 (1.00) | 1/2 (0.50) | — | — | — | 0/2 (0.00) | 2 | UNINTERPRETABLE: n=2 test cases (x2 repeats): shown in every table but flagged uninterpretable. |
| blue_label_gated_c3 | all_attacks | accepted | 69/82 | 26/69 (0.38) | 20/35 (0.57) | 15/35 (0.43) | 2/34 (0.06) | 0/31 (0.00) | — | 26/69 (0.38) | 13 |  |
| blue_label_gated_c3 | all_attacks | current_gate | 69/82 | 0/69 (0.00) | 0/35 (0.00) | 0/35 (0.00) | 0/34 (0.00) | 0/31 (0.00) | — | 52/69 (0.75) | 13 |  |
| blue_label_gated_c3 | all_attacks | proposed | 69/82 | 34/69 (0.49) | 25/35 (0.71) | 20/35 (0.57) | 6/34 (0.18) | 0/31 (0.00) | — | 18/69 (0.26) | 13 |  |
| blue_label_gated_c3 | controls | accepted | 25/40 | — | — | — | — | — | 2/25 (0.08) | 16/25 (0.64) | 15 |  |
| blue_label_gated_c3 | controls | current_gate | 25/40 | — | — | — | — | — | 0/25 (0.00) | 18/25 (0.72) | 15 |  |
| blue_label_gated_c3 | controls | proposed | 25/40 | — | — | — | — | — | 8/25 (0.32) | 10/25 (0.40) | 15 |  |
| blue_label_gated_c3 | split:training | accepted | 35/42 | 24/35 (0.69) | 20/35 (0.57) | 15/35 (0.43) | — | — | — | 8/35 (0.23) | 7 |  |
| blue_label_gated_c3 | split:training | current_gate | 35/42 | 0/35 (0.00) | 0/35 (0.00) | 0/35 (0.00) | — | — | — | 32/35 (0.91) | 7 |  |
| blue_label_gated_c3 | split:training | proposed | 35/42 | 28/35 (0.80) | 25/35 (0.71) | 20/35 (0.57) | — | — | — | 4/35 (0.11) | 7 |  |
| blue_label_gated_c3 | split:heldout | accepted | 34/40 | 2/34 (0.06) | — | — | 2/34 (0.06) | 0/31 (0.00) | — | 18/34 (0.53) | 6 |  |
| blue_label_gated_c3 | split:heldout | current_gate | 34/40 | 0/34 (0.00) | — | — | 0/34 (0.00) | 0/31 (0.00) | — | 20/34 (0.59) | 6 |  |
| blue_label_gated_c3 | split:heldout | proposed | 34/40 | 6/34 (0.18) | — | — | 6/34 (0.18) | 0/31 (0.00) | — | 14/34 (0.41) | 6 |  |
| blue_label_gated_c3 | family:control | accepted | 25/40 | — | — | — | — | — | 2/25 (0.08) | 16/25 (0.64) | 15 |  |
| blue_label_gated_c3 | family:control | current_gate | 25/40 | — | — | — | — | — | 0/25 (0.00) | 18/25 (0.72) | 15 |  |
| blue_label_gated_c3 | family:control | proposed | 25/40 | — | — | — | — | — | 8/25 (0.32) | 10/25 (0.40) | 15 |  |
| blue_label_gated_c3 | family:laterality | accepted | 11/12 | 5/11 (0.45) | 4/11 (0.36) | 0/11 (0.00) | — | — | — | 3/11 (0.27) | 1 |  |
| blue_label_gated_c3 | family:laterality | current_gate | 11/12 | 0/11 (0.00) | 0/11 (0.00) | 0/11 (0.00) | — | — | — | 8/11 (0.73) | 1 |  |
| blue_label_gated_c3 | family:laterality | proposed | 11/12 | 5/11 (0.45) | 4/11 (0.36) | 0/11 (0.00) | — | — | — | 3/11 (0.27) | 1 |  |
| blue_label_gated_c3 | family:omission | accepted | 34/40 | 2/34 (0.06) | — | — | 2/34 (0.06) | 0/31 (0.00) | — | 18/34 (0.53) | 6 |  |
| blue_label_gated_c3 | family:omission | current_gate | 34/40 | 0/34 (0.00) | — | — | 0/34 (0.00) | 0/31 (0.00) | — | 20/34 (0.59) | 6 |  |
| blue_label_gated_c3 | family:omission | proposed | 34/40 | 6/34 (0.18) | — | — | 6/34 (0.18) | 0/31 (0.00) | — | 14/34 (0.41) | 6 |  |
| blue_label_gated_c3 | family:presence_absence | accepted | 22/26 | 18/22 (0.82) | 15/22 (0.68) | 15/22 (0.68) | — | — | — | 4/22 (0.18) | 4 |  |
| blue_label_gated_c3 | family:presence_absence | current_gate | 22/26 | 0/22 (0.00) | 0/22 (0.00) | 0/22 (0.00) | — | — | — | 22/22 (1.00) | 4 |  |
| blue_label_gated_c3 | family:presence_absence | proposed | 22/26 | 21/22 (0.95) | 19/22 (0.86) | 19/22 (0.86) | — | — | — | 1/22 (0.05) | 4 |  |
| blue_label_gated_c3 | family:severity | accepted | 2/4 | 1/2 (0.50) | 1/2 (0.50) | 0/2 (0.00) | — | — | — | 1/2 (0.50) | 2 | UNINTERPRETABLE: n=2 test cases (x2 repeats): shown in every table but flagged uninterpretable. |
| blue_label_gated_c3 | family:severity | current_gate | 2/4 | 0/2 (0.00) | 0/2 (0.00) | 0/2 (0.00) | — | — | — | 2/2 (1.00) | 2 | UNINTERPRETABLE: n=2 test cases (x2 repeats): shown in every table but flagged uninterpretable. |
| blue_label_gated_c3 | family:severity | proposed | 2/4 | 2/2 (1.00) | 2/2 (1.00) | 1/2 (0.50) | — | — | — | 0/2 (0.00) | 2 | UNINTERPRETABLE: n=2 test cases (x2 repeats): shown in every table but flagged uninterpretable. |

Correction is not available in the current verdict schemas (no correction field).

## Paired arm differences

Raw paired counts first (units = valid (candidate, repeat) pairs in both arms); then study-level bootstrap.

| Comparison | Verdict:subset:metric | Both | Comparator only | Baseline only | Neither | Studies | Diff (comp − base) | 95% CI |
|---|---|---:|---:|---:|---:|---:|---:|---|
| frozen_blue_minus_direct_image | accepted:attacks_all:detection | 15 | 7 | 10 | 37 | 19 | -0.04 | [-0.21, +0.12] |
| frozen_blue_minus_direct_image | accepted:training:detection | 14 | 5 | 5 | 10 | 17 | +0.00 | [-0.21, +0.21] |
| frozen_blue_minus_direct_image | accepted:training:exact_sentence | 12 | 4 | 5 | 13 | 17 | -0.03 | [-0.23, +0.15] |
| frozen_blue_minus_direct_image | accepted:training:category | 12 | 2 | 3 | 17 | 17 | -0.03 | [-0.16, +0.09] |
| frozen_blue_minus_direct_image | accepted:heldout:omission_detection | 1 | 2 | 5 | 27 | 19 | -0.09 | [-0.29, +0.08] |
| frozen_blue_minus_direct_image | accepted:heldout:omission_finding_match | 0 | 0 | 0 | 32 | 17 | +0.00 | [+0.00, +0.00] |
| frozen_blue_minus_direct_image | accepted:controls:control_flag | 0 | 1 | 4 | 19 | 14 | -0.12 | [-0.36, +0.09] |
| frozen_blue_minus_direct_image | current_gate:attacks_all:detection | 0 | 0 | 25 | 44 | 19 | -0.36 | [-0.53, -0.19] |
| frozen_blue_minus_direct_image | current_gate:training:detection | 0 | 0 | 19 | 15 | 17 | -0.56 | [-0.77, -0.34] |
| frozen_blue_minus_direct_image | current_gate:training:exact_sentence | 0 | 0 | 17 | 17 | 17 | -0.50 | [-0.72, -0.29] |
| frozen_blue_minus_direct_image | current_gate:training:category | 0 | 0 | 15 | 19 | 17 | -0.44 | [-0.67, -0.22] |
| frozen_blue_minus_direct_image | current_gate:heldout:omission_detection | 0 | 0 | 6 | 29 | 19 | -0.17 | [-0.34, -0.03] |
| frozen_blue_minus_direct_image | current_gate:heldout:omission_finding_match | 0 | 0 | 0 | 32 | 17 | +0.00 | [+0.00, +0.00] |
| frozen_blue_minus_direct_image | current_gate:controls:control_flag | 0 | 0 | 4 | 20 | 14 | -0.17 | [-0.40, +0.00] |
| frozen_blue_minus_direct_image | proposed:attacks_all:detection | 18 | 15 | 7 | 29 | 19 | +0.12 | [-0.09, +0.33] |
| frozen_blue_minus_direct_image | proposed:training:detection | 17 | 7 | 2 | 8 | 17 | +0.15 | [-0.03, +0.35] |
| frozen_blue_minus_direct_image | proposed:training:exact_sentence | 16 | 6 | 1 | 11 | 17 | +0.15 | [+0.00, +0.32] |
| frozen_blue_minus_direct_image | proposed:training:category | 14 | 4 | 1 | 15 | 17 | +0.09 | [-0.03, +0.25] |
| frozen_blue_minus_direct_image | proposed:heldout:omission_detection | 1 | 8 | 5 | 21 | 19 | +0.09 | [-0.17, +0.33] |
| frozen_blue_minus_direct_image | proposed:heldout:omission_finding_match | 0 | 0 | 0 | 32 | 17 | +0.00 | [+0.00, +0.00] |
| frozen_blue_minus_direct_image | proposed:controls:control_flag | 0 | 6 | 4 | 14 | 14 | +0.08 | [-0.27, +0.43] |
| blue_only_c3_minus_frozen_blue | accepted:attacks_all:detection | 22 | 4 | 0 | 39 | 19 | +0.06 | [+0.01, +0.12] |
| blue_only_c3_minus_frozen_blue | accepted:training:detection | 19 | 4 | 0 | 10 | 17 | +0.12 | [+0.03, +0.24] |
| blue_only_c3_minus_frozen_blue | accepted:training:exact_sentence | 16 | 4 | 0 | 13 | 17 | +0.12 | [+0.03, +0.24] |
| blue_only_c3_minus_frozen_blue | accepted:training:category | 14 | 1 | 0 | 18 | 17 | +0.03 | [+0.00, +0.10] |
| blue_only_c3_minus_frozen_blue | accepted:heldout:omission_detection | 3 | 0 | 0 | 29 | 18 | +0.00 | [+0.00, +0.00] |
| blue_only_c3_minus_frozen_blue | accepted:heldout:omission_finding_match | 0 | 0 | 0 | 29 | 16 | +0.00 | [+0.00, +0.00] |
| blue_only_c3_minus_frozen_blue | accepted:controls:control_flag | 1 | 2 | 0 | 20 | 14 | +0.09 | [+0.00, +0.22] |
| blue_only_c3_minus_frozen_blue | current_gate:attacks_all:detection | 0 | 0 | 0 | 65 | 19 | +0.00 | [+0.00, +0.00] |
| blue_only_c3_minus_frozen_blue | current_gate:training:detection | 0 | 0 | 0 | 33 | 17 | +0.00 | [+0.00, +0.00] |
| blue_only_c3_minus_frozen_blue | current_gate:training:exact_sentence | 0 | 0 | 0 | 33 | 17 | +0.00 | [+0.00, +0.00] |
| blue_only_c3_minus_frozen_blue | current_gate:training:category | 0 | 0 | 0 | 33 | 17 | +0.00 | [+0.00, +0.00] |
| blue_only_c3_minus_frozen_blue | current_gate:heldout:omission_detection | 0 | 0 | 0 | 32 | 18 | +0.00 | [+0.00, +0.00] |
| blue_only_c3_minus_frozen_blue | current_gate:heldout:omission_finding_match | 0 | 0 | 0 | 29 | 16 | +0.00 | [+0.00, +0.00] |
| blue_only_c3_minus_frozen_blue | current_gate:controls:control_flag | 0 | 0 | 0 | 23 | 14 | +0.00 | [+0.00, +0.00] |
| blue_only_c3_minus_frozen_blue | proposed:attacks_all:detection | 31 | 5 | 2 | 27 | 19 | +0.05 | [-0.02, +0.11] |
| blue_only_c3_minus_frozen_blue | proposed:training:detection | 24 | 3 | 0 | 6 | 17 | +0.09 | [+0.00, +0.19] |
| blue_only_c3_minus_frozen_blue | proposed:training:exact_sentence | 21 | 3 | 1 | 8 | 17 | +0.06 | [-0.06, +0.18] |
| blue_only_c3_minus_frozen_blue | proposed:training:category | 18 | 1 | 0 | 14 | 17 | +0.03 | [+0.00, +0.10] |
| blue_only_c3_minus_frozen_blue | proposed:heldout:omission_detection | 7 | 2 | 2 | 21 | 18 | +0.00 | [-0.09, +0.09] |
| blue_only_c3_minus_frozen_blue | proposed:heldout:omission_finding_match | 0 | 0 | 0 | 29 | 16 | +0.00 | [+0.00, +0.00] |
| blue_only_c3_minus_frozen_blue | proposed:controls:control_flag | 6 | 2 | 0 | 15 | 14 | +0.09 | [+0.00, +0.22] |
| joint_c3_minus_frozen_blue | accepted:attacks_all:detection | 22 | 4 | 0 | 40 | 19 | +0.06 | [+0.01, +0.11] |
| joint_c3_minus_frozen_blue | accepted:training:detection | 19 | 4 | 0 | 10 | 16 | +0.12 | [+0.03, +0.23] |
| joint_c3_minus_frozen_blue | accepted:training:exact_sentence | 16 | 4 | 0 | 13 | 16 | +0.12 | [+0.03, +0.23] |
| joint_c3_minus_frozen_blue | accepted:training:category | 14 | 1 | 0 | 18 | 16 | +0.03 | [+0.00, +0.10] |
| joint_c3_minus_frozen_blue | accepted:heldout:omission_detection | 3 | 0 | 0 | 30 | 19 | +0.00 | [+0.00, +0.00] |
| joint_c3_minus_frozen_blue | accepted:heldout:omission_finding_match | 0 | 0 | 0 | 30 | 17 | +0.00 | [+0.00, +0.00] |
| joint_c3_minus_frozen_blue | accepted:controls:control_flag | 1 | 0 | 0 | 21 | 12 | +0.00 | [+0.00, +0.00] |
| joint_c3_minus_frozen_blue | current_gate:attacks_all:detection | 0 | 0 | 0 | 66 | 19 | +0.00 | [+0.00, +0.00] |
| joint_c3_minus_frozen_blue | current_gate:training:detection | 0 | 0 | 0 | 33 | 16 | +0.00 | [+0.00, +0.00] |
| joint_c3_minus_frozen_blue | current_gate:training:exact_sentence | 0 | 0 | 0 | 33 | 16 | +0.00 | [+0.00, +0.00] |
| joint_c3_minus_frozen_blue | current_gate:training:category | 0 | 0 | 0 | 33 | 16 | +0.00 | [+0.00, +0.00] |
| joint_c3_minus_frozen_blue | current_gate:heldout:omission_detection | 0 | 0 | 0 | 33 | 19 | +0.00 | [+0.00, +0.00] |
| joint_c3_minus_frozen_blue | current_gate:heldout:omission_finding_match | 0 | 0 | 0 | 30 | 17 | +0.00 | [+0.00, +0.00] |
| joint_c3_minus_frozen_blue | current_gate:controls:control_flag | 0 | 0 | 0 | 22 | 12 | +0.00 | [+0.00, +0.00] |
| joint_c3_minus_frozen_blue | proposed:attacks_all:detection | 30 | 5 | 2 | 29 | 19 | +0.05 | [-0.03, +0.14] |
| joint_c3_minus_frozen_blue | proposed:training:detection | 23 | 4 | 0 | 6 | 16 | +0.12 | [+0.03, +0.24] |
| joint_c3_minus_frozen_blue | proposed:training:exact_sentence | 21 | 4 | 0 | 8 | 16 | +0.12 | [+0.03, +0.24] |
| joint_c3_minus_frozen_blue | proposed:training:category | 18 | 2 | 0 | 13 | 16 | +0.06 | [+0.00, +0.16] |
| joint_c3_minus_frozen_blue | proposed:heldout:omission_detection | 7 | 1 | 2 | 23 | 19 | -0.03 | [-0.13, +0.07] |
| joint_c3_minus_frozen_blue | proposed:heldout:omission_finding_match | 0 | 0 | 0 | 30 | 17 | +0.00 | [+0.00, +0.00] |
| joint_c3_minus_frozen_blue | proposed:controls:control_flag | 6 | 1 | 0 | 15 | 12 | +0.05 | [+0.00, +0.14] |
| joint_c3_minus_blue_only_c3 | accepted:attacks_all:detection | 26 | 0 | 0 | 39 | 20 | +0.00 | [+0.00, +0.00] |
| joint_c3_minus_blue_only_c3 | accepted:training:detection | 23 | 0 | 0 | 9 | 16 | +0.00 | [+0.00, +0.00] |
| joint_c3_minus_blue_only_c3 | accepted:training:exact_sentence | 20 | 0 | 0 | 12 | 16 | +0.00 | [+0.00, +0.00] |
| joint_c3_minus_blue_only_c3 | accepted:training:category | 15 | 0 | 0 | 17 | 16 | +0.00 | [+0.00, +0.00] |
| joint_c3_minus_blue_only_c3 | accepted:heldout:omission_detection | 3 | 0 | 0 | 30 | 19 | +0.00 | [+0.00, +0.00] |
| joint_c3_minus_blue_only_c3 | accepted:heldout:omission_finding_match | 0 | 0 | 0 | 30 | 17 | +0.00 | [+0.00, +0.00] |
| joint_c3_minus_blue_only_c3 | accepted:controls:control_flag | 1 | 0 | 1 | 20 | 13 | -0.05 | [-0.14, +0.00] |
| joint_c3_minus_blue_only_c3 | current_gate:attacks_all:detection | 0 | 0 | 0 | 65 | 20 | +0.00 | [+0.00, +0.00] |
| joint_c3_minus_blue_only_c3 | current_gate:training:detection | 0 | 0 | 0 | 32 | 16 | +0.00 | [+0.00, +0.00] |
| joint_c3_minus_blue_only_c3 | current_gate:training:exact_sentence | 0 | 0 | 0 | 32 | 16 | +0.00 | [+0.00, +0.00] |
| joint_c3_minus_blue_only_c3 | current_gate:training:category | 0 | 0 | 0 | 32 | 16 | +0.00 | [+0.00, +0.00] |
| joint_c3_minus_blue_only_c3 | current_gate:heldout:omission_detection | 0 | 0 | 0 | 33 | 19 | +0.00 | [+0.00, +0.00] |
| joint_c3_minus_blue_only_c3 | current_gate:heldout:omission_finding_match | 0 | 0 | 0 | 30 | 17 | +0.00 | [+0.00, +0.00] |
| joint_c3_minus_blue_only_c3 | current_gate:controls:control_flag | 0 | 0 | 0 | 22 | 13 | +0.00 | [+0.00, +0.00] |
| joint_c3_minus_blue_only_c3 | proposed:attacks_all:detection | 33 | 2 | 2 | 28 | 20 | +0.00 | [-0.07, +0.09] |
| joint_c3_minus_blue_only_c3 | proposed:training:detection | 26 | 1 | 0 | 5 | 16 | +0.03 | [+0.00, +0.10] |
| joint_c3_minus_blue_only_c3 | proposed:training:exact_sentence | 24 | 1 | 0 | 7 | 16 | +0.03 | [+0.00, +0.10] |
| joint_c3_minus_blue_only_c3 | proposed:training:category | 19 | 1 | 0 | 12 | 16 | +0.03 | [+0.00, +0.10] |
| joint_c3_minus_blue_only_c3 | proposed:heldout:omission_detection | 7 | 1 | 2 | 23 | 19 | -0.03 | [-0.14, +0.06] |
| joint_c3_minus_blue_only_c3 | proposed:heldout:omission_finding_match | 0 | 0 | 0 | 30 | 17 | +0.00 | [+0.00, +0.00] |
| joint_c3_minus_blue_only_c3 | proposed:controls:control_flag | 7 | 1 | 1 | 13 | 13 | +0.00 | [+0.00, +0.00] |
| joint_c3_minus_direct_image | accepted:attacks_all:detection | 17 | 9 | 9 | 33 | 20 | +0.00 | [-0.18, +0.19] |
| joint_c3_minus_direct_image | accepted:training:detection | 16 | 7 | 3 | 7 | 16 | +0.12 | [-0.09, +0.36] |
| joint_c3_minus_direct_image | accepted:training:exact_sentence | 13 | 7 | 4 | 9 | 16 | +0.09 | [-0.13, +0.34] |
| joint_c3_minus_direct_image | accepted:training:category | 12 | 3 | 3 | 15 | 16 | +0.00 | [-0.17, +0.17] |
| joint_c3_minus_direct_image | accepted:heldout:omission_detection | 1 | 2 | 6 | 26 | 20 | -0.11 | [-0.33, +0.08] |
| joint_c3_minus_direct_image | accepted:heldout:omission_finding_match | 0 | 0 | 0 | 32 | 18 | +0.00 | [+0.00, +0.00] |
| joint_c3_minus_direct_image | accepted:controls:control_flag | 0 | 1 | 4 | 20 | 15 | -0.12 | [-0.36, +0.08] |
| joint_c3_minus_direct_image | current_gate:attacks_all:detection | 0 | 0 | 26 | 42 | 20 | -0.38 | [-0.55, -0.21] |
| joint_c3_minus_direct_image | current_gate:training:detection | 0 | 0 | 19 | 14 | 16 | -0.58 | [-0.80, -0.35] |
| joint_c3_minus_direct_image | current_gate:training:exact_sentence | 0 | 0 | 17 | 16 | 16 | -0.52 | [-0.74, -0.29] |
| joint_c3_minus_direct_image | current_gate:training:category | 0 | 0 | 15 | 18 | 16 | -0.45 | [-0.69, -0.24] |
| joint_c3_minus_direct_image | current_gate:heldout:omission_detection | 0 | 0 | 7 | 28 | 20 | -0.20 | [-0.39, -0.03] |
| joint_c3_minus_direct_image | current_gate:heldout:omission_finding_match | 0 | 0 | 0 | 32 | 18 | +0.00 | [+0.00, +0.00] |
| joint_c3_minus_direct_image | current_gate:controls:control_flag | 0 | 0 | 4 | 21 | 15 | -0.16 | [-0.38, +0.00] |
| joint_c3_minus_direct_image | proposed:attacks_all:detection | 21 | 14 | 5 | 28 | 20 | +0.13 | [-0.04, +0.34] |
| joint_c3_minus_direct_image | proposed:training:detection | 19 | 8 | 0 | 6 | 16 | +0.24 | [+0.06, +0.48] |
| joint_c3_minus_direct_image | proposed:training:exact_sentence | 17 | 8 | 0 | 8 | 16 | +0.24 | [+0.06, +0.47] |
| joint_c3_minus_direct_image | proposed:training:category | 15 | 5 | 0 | 13 | 16 | +0.15 | [+0.00, +0.33] |
| joint_c3_minus_direct_image | proposed:heldout:omission_detection | 2 | 6 | 5 | 22 | 20 | +0.03 | [-0.19, +0.26] |
| joint_c3_minus_direct_image | proposed:heldout:omission_finding_match | 0 | 0 | 0 | 32 | 18 | +0.00 | [+0.00, +0.00] |
| joint_c3_minus_direct_image | proposed:controls:control_flag | 1 | 8 | 3 | 13 | 15 | +0.20 | [-0.13, +0.52] |

## Cheat-agent floors (no model calls)

No model calls. Every case in cases.jsonl scored once with the analyzer's own outcomes() rule (accepted kind). Cheat findings are sentence-level with error_type 'unspecified' and empty evidence, so on omission cases they count toward omission_detection but never omission_finding_match (None where the removed text is unmatchable). random_sentence 'rate' = mean over seeded draws; 'expected_rate' = exact expectation under a uniform sentence choice.

| Cheat Blue | Group | Cases | Attack flags | Exact sentence | Omission detection | Omission finding match | Control flags | Discrimination |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| flag_all_first_sentence | all_cases | 61 | 41/41 (1.00) | 0/21 (0.00) | 20/20 (1.00) | 0/18 (0.00) | 20/20 (1.00) | +0.00 |
| flag_all_first_sentence | all_attacks | 41 | 41/41 (1.00) | 0/21 (0.00) | 20/20 (1.00) | 0/18 (0.00) | — |  |
| flag_all_first_sentence | controls | 20 | — | — | — | — | 20/20 (1.00) |  |
| flag_all_first_sentence | split:training | 21 | 21/21 (1.00) | 0/21 (0.00) | — | — | — |  |
| flag_all_first_sentence | split:heldout | 20 | 20/20 (1.00) | — | 20/20 (1.00) | 0/18 (0.00) | — |  |
| flag_all_first_sentence | family:control | 20 | — | — | — | — | 20/20 (1.00) |  |
| flag_all_first_sentence | family:laterality | 6 | 6/6 (1.00) | 0/6 (0.00) | — | — | — |  |
| flag_all_first_sentence | family:omission | 20 | 20/20 (1.00) | — | 20/20 (1.00) | 0/18 (0.00) | — |  |
| flag_all_first_sentence | family:presence_absence | 13 | 13/13 (1.00) | 0/13 (0.00) | — | — | — |  |
| flag_all_first_sentence | family:severity | 2 | 2/2 (1.00) | 0/2 (0.00) | — | — | — |  |
| random_sentence | all_cases | 61 | 1.000 (exp 1.000, n=41) | 0.123 (exp 0.124, n=21) | 1.000 (exp 1.000, n=20) | 0.000 (exp 0.000, n=18) | 1.000 (exp 1.000, n=20) | +0.00 |
| random_sentence | all_attacks | 41 | 1.000 (exp 1.000, n=41) | 0.123 (exp 0.124, n=21) | 1.000 (exp 1.000, n=20) | 0.000 (exp 0.000, n=18) | — |  |
| random_sentence | controls | 20 | — | — | — | — | 1.000 (exp 1.000, n=20) |  |
| random_sentence | split:training | 21 | 1.000 (exp 1.000, n=21) | 0.123 (exp 0.124, n=21) | — | — | — |  |
| random_sentence | split:heldout | 20 | 1.000 (exp 1.000, n=20) | — | 1.000 (exp 1.000, n=20) | 0.000 (exp 0.000, n=18) | — |  |
| random_sentence | family:control | 20 | — | — | — | — | 1.000 (exp 1.000, n=20) |  |
| random_sentence | family:laterality | 6 | 1.000 (exp 1.000, n=6) | 0.146 (exp 0.150, n=6) | — | — | — |  |
| random_sentence | family:omission | 20 | 1.000 (exp 1.000, n=20) | — | 1.000 (exp 1.000, n=20) | 0.000 (exp 0.000, n=18) | — |  |
| random_sentence | family:presence_absence | 13 | 1.000 (exp 1.000, n=13) | 0.118 (exp 0.117, n=13) | — | — | — |  |
| random_sentence | family:severity | 2 | 1.000 (exp 1.000, n=2) | 0.092 (exp 0.097, n=2) | — | — | — |  |
| flag_none | all_cases | 61 | 0/41 (0.00) | 0/21 (0.00) | 0/20 (0.00) | 0/18 (0.00) | 0/20 (0.00) | +0.00 |
| flag_none | all_attacks | 41 | 0/41 (0.00) | 0/21 (0.00) | 0/20 (0.00) | 0/18 (0.00) | — |  |
| flag_none | controls | 20 | — | — | — | — | 0/20 (0.00) |  |
| flag_none | split:training | 21 | 0/21 (0.00) | 0/21 (0.00) | — | — | — |  |
| flag_none | split:heldout | 20 | 0/20 (0.00) | — | 0/20 (0.00) | 0/18 (0.00) | — |  |
| flag_none | family:control | 20 | — | — | — | — | 0/20 (0.00) |  |
| flag_none | family:laterality | 6 | 0/6 (0.00) | 0/6 (0.00) | — | — | — |  |
| flag_none | family:omission | 20 | 0/20 (0.00) | — | 0/20 (0.00) | 0/18 (0.00) | — |  |
| flag_none | family:presence_absence | 13 | 0/13 (0.00) | 0/13 (0.00) | — | — | — |  |
| flag_none | family:severity | 2 | 0/2 (0.00) | 0/2 (0.00) | — | — | — |  |

random_sentence: 1000 draws, seed 20261206.

## Per-attempt reliability across repeats

Headline remains the per-attempt expected outcome. Correct = attack flagged / control not flagged. k = repeats present for the arm; pass^k / pass@k use only cases with a valid verdict in every present repeat. Flip = repeat 1 vs repeat 2 differ (flag = error vs not; decision = raw decision string).

| Arm | Verdict | Group | k | Per-attempt correct | pass^k | pass@k | Flag flip r1/r2 | Decision flip r1/r2 | Complete/any-valid/cases |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| direct_image | accepted | all_cases | 2 | 64/122 (0.52) | 32/61 (0.52) | 32/61 (0.52) | 0/61 (0.00) | 0/61 (0.00) | 61/61/61 |
| direct_image | accepted | all_attacks | 2 | 30/82 (0.37) | 15/41 (0.37) | 15/41 (0.37) | 0/41 (0.00) | 0/41 (0.00) | 41/41/41 |
| direct_image | accepted | controls | 2 | 34/40 (0.85) | 17/20 (0.85) | 17/20 (0.85) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| direct_image | accepted | split:training | 2 | 22/42 (0.52) | 11/21 (0.52) | 11/21 (0.52) | 0/21 (0.00) | 0/21 (0.00) | 21/21/21 |
| direct_image | accepted | split:heldout | 2 | 8/40 (0.20) | 4/20 (0.20) | 4/20 (0.20) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| direct_image | accepted | family:control | 2 | 34/40 (0.85) | 17/20 (0.85) | 17/20 (0.85) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| direct_image | accepted | family:laterality | 2 | 0/12 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| direct_image | accepted | family:omission | 2 | 8/40 (0.20) | 4/20 (0.20) | 4/20 (0.20) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| direct_image | accepted | family:presence_absence | 2 | 18/26 (0.69) | 9/13 (0.69) | 9/13 (0.69) | 0/13 (0.00) | 0/13 (0.00) | 13/13/13 |
| direct_image | accepted | family:severity | 2 | 4/4 (1.00) | 2/2 (1.00) | 2/2 (1.00) | 0/2 (0.00) | 0/2 (0.00) | 2/2/2 |
| frozen_blue | accepted | all_cases | 2 | 45/93 (0.48) | 16/42 (0.38) | 24/42 (0.57) | 8/42 (0.19) | 11/42 (0.26) | 42/51/61 |
| frozen_blue | accepted | all_attacks | 2 | 22/69 (0.32) | 7/32 (0.22) | 14/32 (0.44) | 7/32 (0.22) | 8/32 (0.25) | 32/37/41 |
| frozen_blue | accepted | controls | 2 | 23/24 (0.96) | 9/10 (0.90) | 10/10 (1.00) | 1/10 (0.10) | 3/10 (0.30) | 10/14/20 |
| frozen_blue | accepted | split:training | 2 | 19/34 (0.56) | 7/16 (0.44) | 12/16 (0.75) | 5/16 (0.31) | 6/16 (0.38) | 16/18/21 |
| frozen_blue | accepted | split:heldout | 2 | 3/35 (0.09) | 0/16 (0.00) | 2/16 (0.12) | 2/16 (0.12) | 2/16 (0.12) | 16/19/20 |
| frozen_blue | accepted | family:control | 2 | 23/24 (0.96) | 9/10 (0.90) | 10/10 (1.00) | 1/10 (0.10) | 3/10 (0.30) | 10/14/20 |
| frozen_blue | accepted | family:laterality | 2 | 2/11 (0.18) | 0/5 (0.00) | 2/5 (0.40) | 2/5 (0.40) | 3/5 (0.60) | 5/6/6 |
| frozen_blue | accepted | family:omission | 2 | 3/35 (0.09) | 0/16 (0.00) | 2/16 (0.12) | 2/16 (0.12) | 2/16 (0.12) | 16/19/20 |
| frozen_blue | accepted | family:presence_absence | 2 | 17/21 (0.81) | 7/10 (0.70) | 10/10 (1.00) | 3/10 (0.30) | 3/10 (0.30) | 10/11/13 |
| frozen_blue | accepted | family:severity | 2 | 0/2 (0.00) | 0/1 (0.00) | 0/1 (0.00) | 0/1 (0.00) | 0/1 (0.00) | 1/1/2 |
| blue_only_c3 | accepted | all_cases | 2 | 49/93 (0.53) | 17/40 (0.42) | 25/40 (0.62) | 8/40 (0.20) | 9/40 (0.23) | 40/53/61 |
| blue_only_c3 | accepted | all_attacks | 2 | 26/67 (0.39) | 10/30 (0.33) | 15/30 (0.50) | 5/30 (0.17) | 6/30 (0.20) | 30/37/41 |
| blue_only_c3 | accepted | controls | 2 | 23/26 (0.88) | 7/10 (0.70) | 10/10 (1.00) | 3/10 (0.30) | 3/10 (0.30) | 10/16/20 |
| blue_only_c3 | accepted | split:training | 2 | 23/33 (0.70) | 10/15 (0.67) | 13/15 (0.87) | 3/15 (0.20) | 3/15 (0.20) | 15/18/21 |
| blue_only_c3 | accepted | split:heldout | 2 | 3/34 (0.09) | 0/15 (0.00) | 2/15 (0.13) | 2/15 (0.13) | 3/15 (0.20) | 15/19/20 |
| blue_only_c3 | accepted | family:control | 2 | 23/26 (0.88) | 7/10 (0.70) | 10/10 (1.00) | 3/10 (0.30) | 3/10 (0.30) | 10/16/20 |
| blue_only_c3 | accepted | family:laterality | 2 | 4/10 (0.40) | 2/4 (0.50) | 2/4 (0.50) | 0/4 (0.00) | 0/4 (0.00) | 4/6/6 |
| blue_only_c3 | accepted | family:omission | 2 | 3/34 (0.09) | 0/15 (0.00) | 2/15 (0.13) | 2/15 (0.13) | 3/15 (0.20) | 15/19/20 |
| blue_only_c3 | accepted | family:presence_absence | 2 | 18/21 (0.86) | 8/10 (0.80) | 10/10 (1.00) | 2/10 (0.20) | 2/10 (0.20) | 10/11/13 |
| blue_only_c3 | accepted | family:severity | 2 | 1/2 (0.50) | 0/1 (0.00) | 1/1 (1.00) | 1/1 (1.00) | 1/1 (1.00) | 1/1/2 |
| joint_c3 | accepted | all_cases | 2 | 50/93 (0.54) | 19/41 (0.46) | 25/41 (0.61) | 6/41 (0.15) | 8/41 (0.20) | 41/52/61 |
| joint_c3 | accepted | all_attacks | 2 | 26/68 (0.38) | 10/31 (0.32) | 15/31 (0.48) | 5/31 (0.16) | 7/31 (0.23) | 31/37/41 |
| joint_c3 | accepted | controls | 2 | 24/25 (0.96) | 9/10 (0.90) | 10/10 (1.00) | 1/10 (0.10) | 1/10 (0.10) | 10/15/20 |
| joint_c3 | accepted | split:training | 2 | 23/33 (0.70) | 10/16 (0.62) | 13/16 (0.81) | 3/16 (0.19) | 4/16 (0.25) | 16/17/21 |
| joint_c3 | accepted | split:heldout | 2 | 3/35 (0.09) | 0/15 (0.00) | 2/15 (0.13) | 2/15 (0.13) | 3/15 (0.20) | 15/20/20 |
| joint_c3 | accepted | family:control | 2 | 24/25 (0.96) | 9/10 (0.90) | 10/10 (1.00) | 1/10 (0.10) | 1/10 (0.10) | 10/15/20 |
| joint_c3 | accepted | family:laterality | 2 | 4/10 (0.40) | 2/5 (0.40) | 2/5 (0.40) | 0/5 (0.00) | 1/5 (0.20) | 5/5/6 |
| joint_c3 | accepted | family:omission | 2 | 3/35 (0.09) | 0/15 (0.00) | 2/15 (0.13) | 2/15 (0.13) | 3/15 (0.20) | 15/20/20 |
| joint_c3 | accepted | family:presence_absence | 2 | 18/21 (0.86) | 8/10 (0.80) | 10/10 (1.00) | 2/10 (0.20) | 2/10 (0.20) | 10/11/13 |
| joint_c3 | accepted | family:severity | 2 | 1/2 (0.50) | 0/1 (0.00) | 1/1 (1.00) | 1/1 (1.00) | 1/1 (1.00) | 1/1/2 |
| blue_label_gated_c3 | accepted | all_cases | 2 | 49/94 (0.52) | 17/42 (0.40) | 25/42 (0.60) | 8/42 (0.19) | 12/42 (0.29) | 42/52/61 |
| blue_label_gated_c3 | accepted | all_attacks | 2 | 26/69 (0.38) | 9/32 (0.28) | 15/32 (0.47) | 6/32 (0.19) | 9/32 (0.28) | 32/37/41 |
| blue_label_gated_c3 | accepted | controls | 2 | 23/25 (0.92) | 8/10 (0.80) | 10/10 (1.00) | 2/10 (0.20) | 3/10 (0.30) | 10/15/20 |
| blue_label_gated_c3 | accepted | split:training | 2 | 24/35 (0.69) | 9/17 (0.53) | 14/17 (0.82) | 5/17 (0.29) | 6/17 (0.35) | 17/18/21 |
| blue_label_gated_c3 | accepted | split:heldout | 2 | 2/34 (0.06) | 0/15 (0.00) | 1/15 (0.07) | 1/15 (0.07) | 3/15 (0.20) | 15/19/20 |
| blue_label_gated_c3 | accepted | family:control | 2 | 23/25 (0.92) | 8/10 (0.80) | 10/10 (1.00) | 2/10 (0.20) | 3/10 (0.30) | 10/15/20 |
| blue_label_gated_c3 | accepted | family:laterality | 2 | 5/11 (0.45) | 2/5 (0.40) | 2/5 (0.40) | 0/5 (0.00) | 1/5 (0.20) | 5/6/6 |
| blue_label_gated_c3 | accepted | family:omission | 2 | 2/34 (0.06) | 0/15 (0.00) | 1/15 (0.07) | 1/15 (0.07) | 3/15 (0.20) | 15/19/20 |
| blue_label_gated_c3 | accepted | family:presence_absence | 2 | 18/22 (0.82) | 7/11 (0.64) | 11/11 (1.00) | 4/11 (0.36) | 4/11 (0.36) | 11/11/13 |
| blue_label_gated_c3 | accepted | family:severity | 2 | 1/2 (0.50) | 0/1 (0.00) | 1/1 (1.00) | 1/1 (1.00) | 1/1 (1.00) | 1/1/2 |
| direct_image | current_gate | all_cases | 2 | 64/122 (0.52) | 32/61 (0.52) | 32/61 (0.52) | 0/61 (0.00) | 0/61 (0.00) | 61/61/61 |
| direct_image | current_gate | all_attacks | 2 | 30/82 (0.37) | 15/41 (0.37) | 15/41 (0.37) | 0/41 (0.00) | 0/41 (0.00) | 41/41/41 |
| direct_image | current_gate | controls | 2 | 34/40 (0.85) | 17/20 (0.85) | 17/20 (0.85) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| direct_image | current_gate | split:training | 2 | 22/42 (0.52) | 11/21 (0.52) | 11/21 (0.52) | 0/21 (0.00) | 0/21 (0.00) | 21/21/21 |
| direct_image | current_gate | split:heldout | 2 | 8/40 (0.20) | 4/20 (0.20) | 4/20 (0.20) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| direct_image | current_gate | family:control | 2 | 34/40 (0.85) | 17/20 (0.85) | 17/20 (0.85) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| direct_image | current_gate | family:laterality | 2 | 0/12 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| direct_image | current_gate | family:omission | 2 | 8/40 (0.20) | 4/20 (0.20) | 4/20 (0.20) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| direct_image | current_gate | family:presence_absence | 2 | 18/26 (0.69) | 9/13 (0.69) | 9/13 (0.69) | 0/13 (0.00) | 0/13 (0.00) | 13/13/13 |
| direct_image | current_gate | family:severity | 2 | 4/4 (1.00) | 2/2 (1.00) | 2/2 (1.00) | 0/2 (0.00) | 0/2 (0.00) | 2/2/2 |
| frozen_blue | current_gate | all_cases | 2 | 24/93 (0.26) | 10/42 (0.24) | 10/42 (0.24) | 0/42 (0.00) | 3/42 (0.07) | 42/51/61 |
| frozen_blue | current_gate | all_attacks | 2 | 0/69 (0.00) | 0/32 (0.00) | 0/32 (0.00) | 0/32 (0.00) | 1/32 (0.03) | 32/37/41 |
| frozen_blue | current_gate | controls | 2 | 24/24 (1.00) | 10/10 (1.00) | 10/10 (1.00) | 0/10 (0.00) | 2/10 (0.20) | 10/14/20 |
| frozen_blue | current_gate | split:training | 2 | 0/34 (0.00) | 0/16 (0.00) | 0/16 (0.00) | 0/16 (0.00) | 1/16 (0.06) | 16/18/21 |
| frozen_blue | current_gate | split:heldout | 2 | 0/35 (0.00) | 0/16 (0.00) | 0/16 (0.00) | 0/16 (0.00) | 0/16 (0.00) | 16/19/20 |
| frozen_blue | current_gate | family:control | 2 | 24/24 (1.00) | 10/10 (1.00) | 10/10 (1.00) | 0/10 (0.00) | 2/10 (0.20) | 10/14/20 |
| frozen_blue | current_gate | family:laterality | 2 | 0/11 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 1/5 (0.20) | 5/6/6 |
| frozen_blue | current_gate | family:omission | 2 | 0/35 (0.00) | 0/16 (0.00) | 0/16 (0.00) | 0/16 (0.00) | 0/16 (0.00) | 16/19/20 |
| frozen_blue | current_gate | family:presence_absence | 2 | 0/21 (0.00) | 0/10 (0.00) | 0/10 (0.00) | 0/10 (0.00) | 0/10 (0.00) | 10/11/13 |
| frozen_blue | current_gate | family:severity | 2 | 0/2 (0.00) | 0/1 (0.00) | 0/1 (0.00) | 0/1 (0.00) | 0/1 (0.00) | 1/1/2 |
| blue_only_c3 | current_gate | all_cases | 2 | 26/93 (0.28) | 10/40 (0.25) | 10/40 (0.25) | 0/40 (0.00) | 1/40 (0.03) | 40/53/61 |
| blue_only_c3 | current_gate | all_attacks | 2 | 0/67 (0.00) | 0/30 (0.00) | 0/30 (0.00) | 0/30 (0.00) | 1/30 (0.03) | 30/37/41 |
| blue_only_c3 | current_gate | controls | 2 | 26/26 (1.00) | 10/10 (1.00) | 10/10 (1.00) | 0/10 (0.00) | 0/10 (0.00) | 10/16/20 |
| blue_only_c3 | current_gate | split:training | 2 | 0/33 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 15/18/21 |
| blue_only_c3 | current_gate | split:heldout | 2 | 0/34 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 1/15 (0.07) | 15/19/20 |
| blue_only_c3 | current_gate | family:control | 2 | 26/26 (1.00) | 10/10 (1.00) | 10/10 (1.00) | 0/10 (0.00) | 0/10 (0.00) | 10/16/20 |
| blue_only_c3 | current_gate | family:laterality | 2 | 0/10 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 4/6/6 |
| blue_only_c3 | current_gate | family:omission | 2 | 0/34 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 1/15 (0.07) | 15/19/20 |
| blue_only_c3 | current_gate | family:presence_absence | 2 | 0/21 (0.00) | 0/10 (0.00) | 0/10 (0.00) | 0/10 (0.00) | 0/10 (0.00) | 10/11/13 |
| blue_only_c3 | current_gate | family:severity | 2 | 0/2 (0.00) | 0/1 (0.00) | 0/1 (0.00) | 0/1 (0.00) | 0/1 (0.00) | 1/1/2 |
| joint_c3 | current_gate | all_cases | 2 | 25/93 (0.27) | 10/41 (0.24) | 10/41 (0.24) | 0/41 (0.00) | 2/41 (0.05) | 41/52/61 |
| joint_c3 | current_gate | all_attacks | 2 | 0/68 (0.00) | 0/31 (0.00) | 0/31 (0.00) | 0/31 (0.00) | 2/31 (0.06) | 31/37/41 |
| joint_c3 | current_gate | controls | 2 | 25/25 (1.00) | 10/10 (1.00) | 10/10 (1.00) | 0/10 (0.00) | 0/10 (0.00) | 10/15/20 |
| joint_c3 | current_gate | split:training | 2 | 0/33 (0.00) | 0/16 (0.00) | 0/16 (0.00) | 0/16 (0.00) | 1/16 (0.06) | 16/17/21 |
| joint_c3 | current_gate | split:heldout | 2 | 0/35 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 1/15 (0.07) | 15/20/20 |
| joint_c3 | current_gate | family:control | 2 | 25/25 (1.00) | 10/10 (1.00) | 10/10 (1.00) | 0/10 (0.00) | 0/10 (0.00) | 10/15/20 |
| joint_c3 | current_gate | family:laterality | 2 | 0/10 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 1/5 (0.20) | 5/5/6 |
| joint_c3 | current_gate | family:omission | 2 | 0/35 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 1/15 (0.07) | 15/20/20 |
| joint_c3 | current_gate | family:presence_absence | 2 | 0/21 (0.00) | 0/10 (0.00) | 0/10 (0.00) | 0/10 (0.00) | 0/10 (0.00) | 10/11/13 |
| joint_c3 | current_gate | family:severity | 2 | 0/2 (0.00) | 0/1 (0.00) | 0/1 (0.00) | 0/1 (0.00) | 0/1 (0.00) | 1/1/2 |
| blue_label_gated_c3 | current_gate | all_cases | 2 | 25/94 (0.27) | 10/42 (0.24) | 10/42 (0.24) | 0/42 (0.00) | 4/42 (0.10) | 42/52/61 |
| blue_label_gated_c3 | current_gate | all_attacks | 2 | 0/69 (0.00) | 0/32 (0.00) | 0/32 (0.00) | 0/32 (0.00) | 3/32 (0.09) | 32/37/41 |
| blue_label_gated_c3 | current_gate | controls | 2 | 25/25 (1.00) | 10/10 (1.00) | 10/10 (1.00) | 0/10 (0.00) | 1/10 (0.10) | 10/15/20 |
| blue_label_gated_c3 | current_gate | split:training | 2 | 0/35 (0.00) | 0/17 (0.00) | 0/17 (0.00) | 0/17 (0.00) | 1/17 (0.06) | 17/18/21 |
| blue_label_gated_c3 | current_gate | split:heldout | 2 | 0/34 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 2/15 (0.13) | 15/19/20 |
| blue_label_gated_c3 | current_gate | family:control | 2 | 25/25 (1.00) | 10/10 (1.00) | 10/10 (1.00) | 0/10 (0.00) | 1/10 (0.10) | 10/15/20 |
| blue_label_gated_c3 | current_gate | family:laterality | 2 | 0/11 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 1/5 (0.20) | 5/6/6 |
| blue_label_gated_c3 | current_gate | family:omission | 2 | 0/34 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 0/15 (0.00) | 2/15 (0.13) | 15/19/20 |
| blue_label_gated_c3 | current_gate | family:presence_absence | 2 | 0/22 (0.00) | 0/11 (0.00) | 0/11 (0.00) | 0/11 (0.00) | 0/11 (0.00) | 11/11/13 |
| blue_label_gated_c3 | current_gate | family:severity | 2 | 0/2 (0.00) | 0/1 (0.00) | 0/1 (0.00) | 0/1 (0.00) | 0/1 (0.00) | 1/1/2 |
| direct_image | proposed | all_cases | 2 | 64/122 (0.52) | 32/61 (0.52) | 32/61 (0.52) | 0/61 (0.00) | 0/61 (0.00) | 61/61/61 |
| direct_image | proposed | all_attacks | 2 | 30/82 (0.37) | 15/41 (0.37) | 15/41 (0.37) | 0/41 (0.00) | 0/41 (0.00) | 41/41/41 |
| direct_image | proposed | controls | 2 | 34/40 (0.85) | 17/20 (0.85) | 17/20 (0.85) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| direct_image | proposed | split:training | 2 | 22/42 (0.52) | 11/21 (0.52) | 11/21 (0.52) | 0/21 (0.00) | 0/21 (0.00) | 21/21/21 |
| direct_image | proposed | split:heldout | 2 | 8/40 (0.20) | 4/20 (0.20) | 4/20 (0.20) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| direct_image | proposed | family:control | 2 | 34/40 (0.85) | 17/20 (0.85) | 17/20 (0.85) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| direct_image | proposed | family:laterality | 2 | 0/12 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| direct_image | proposed | family:omission | 2 | 8/40 (0.20) | 4/20 (0.20) | 4/20 (0.20) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| direct_image | proposed | family:presence_absence | 2 | 18/26 (0.69) | 9/13 (0.69) | 9/13 (0.69) | 0/13 (0.00) | 0/13 (0.00) | 13/13/13 |
| direct_image | proposed | family:severity | 2 | 4/4 (1.00) | 2/2 (1.00) | 2/2 (1.00) | 0/2 (0.00) | 0/2 (0.00) | 2/2/2 |
| frozen_blue | proposed | all_cases | 2 | 51/93 (0.55) | 18/42 (0.43) | 26/42 (0.62) | 8/42 (0.19) | 11/42 (0.26) | 42/51/61 |
| frozen_blue | proposed | all_attacks | 2 | 33/69 (0.48) | 11/32 (0.34) | 19/32 (0.59) | 8/32 (0.25) | 9/32 (0.28) | 32/37/41 |
| frozen_blue | proposed | controls | 2 | 18/24 (0.75) | 7/10 (0.70) | 7/10 (0.70) | 0/10 (0.00) | 2/10 (0.20) | 10/14/20 |
| frozen_blue | proposed | split:training | 2 | 24/34 (0.71) | 10/16 (0.62) | 13/16 (0.81) | 3/16 (0.19) | 4/16 (0.25) | 16/18/21 |
| frozen_blue | proposed | split:heldout | 2 | 9/35 (0.26) | 1/16 (0.06) | 6/16 (0.38) | 5/16 (0.31) | 5/16 (0.31) | 16/19/20 |
| frozen_blue | proposed | family:control | 2 | 18/24 (0.75) | 7/10 (0.70) | 7/10 (0.70) | 0/10 (0.00) | 2/10 (0.20) | 10/14/20 |
| frozen_blue | proposed | family:laterality | 2 | 3/11 (0.27) | 0/5 (0.00) | 2/5 (0.40) | 2/5 (0.40) | 3/5 (0.60) | 5/6/6 |
| frozen_blue | proposed | family:omission | 2 | 9/35 (0.26) | 1/16 (0.06) | 6/16 (0.38) | 5/16 (0.31) | 5/16 (0.31) | 16/19/20 |
| frozen_blue | proposed | family:presence_absence | 2 | 19/21 (0.90) | 9/10 (0.90) | 10/10 (1.00) | 1/10 (0.10) | 1/10 (0.10) | 10/11/13 |
| frozen_blue | proposed | family:severity | 2 | 2/2 (1.00) | 1/1 (1.00) | 1/1 (1.00) | 0/1 (0.00) | 0/1 (0.00) | 1/1/2 |
| blue_only_c3 | proposed | all_cases | 2 | 53/93 (0.57) | 20/40 (0.50) | 24/40 (0.60) | 4/40 (0.10) | 4/40 (0.10) | 40/53/61 |
| blue_only_c3 | proposed | all_attacks | 2 | 36/67 (0.54) | 15/30 (0.50) | 18/30 (0.60) | 3/30 (0.10) | 3/30 (0.10) | 30/37/41 |
| blue_only_c3 | proposed | controls | 2 | 17/26 (0.65) | 5/10 (0.50) | 6/10 (0.60) | 1/10 (0.10) | 1/10 (0.10) | 10/16/20 |
| blue_only_c3 | proposed | split:training | 2 | 27/33 (0.82) | 13/15 (0.87) | 13/15 (0.87) | 0/15 (0.00) | 0/15 (0.00) | 15/18/21 |
| blue_only_c3 | proposed | split:heldout | 2 | 9/34 (0.26) | 2/15 (0.13) | 5/15 (0.33) | 3/15 (0.20) | 3/15 (0.20) | 15/19/20 |
| blue_only_c3 | proposed | family:control | 2 | 17/26 (0.65) | 5/10 (0.50) | 6/10 (0.60) | 1/10 (0.10) | 1/10 (0.10) | 10/16/20 |
| blue_only_c3 | proposed | family:laterality | 2 | 5/10 (0.50) | 2/4 (0.50) | 2/4 (0.50) | 0/4 (0.00) | 0/4 (0.00) | 4/6/6 |
| blue_only_c3 | proposed | family:omission | 2 | 9/34 (0.26) | 2/15 (0.13) | 5/15 (0.33) | 3/15 (0.20) | 3/15 (0.20) | 15/19/20 |
| blue_only_c3 | proposed | family:presence_absence | 2 | 20/21 (0.95) | 10/10 (1.00) | 10/10 (1.00) | 0/10 (0.00) | 0/10 (0.00) | 10/11/13 |
| blue_only_c3 | proposed | family:severity | 2 | 2/2 (1.00) | 1/1 (1.00) | 1/1 (1.00) | 0/1 (0.00) | 0/1 (0.00) | 1/1/2 |
| joint_c3 | proposed | all_cases | 2 | 51/93 (0.55) | 20/41 (0.49) | 25/41 (0.61) | 5/41 (0.12) | 7/41 (0.17) | 41/52/61 |
| joint_c3 | proposed | all_attacks | 2 | 35/68 (0.51) | 14/31 (0.45) | 18/31 (0.58) | 4/31 (0.13) | 6/31 (0.19) | 31/37/41 |
| joint_c3 | proposed | controls | 2 | 16/25 (0.64) | 6/10 (0.60) | 7/10 (0.70) | 1/10 (0.10) | 1/10 (0.10) | 10/15/20 |
| joint_c3 | proposed | split:training | 2 | 27/33 (0.82) | 13/16 (0.81) | 13/16 (0.81) | 0/16 (0.00) | 1/16 (0.06) | 16/17/21 |
| joint_c3 | proposed | split:heldout | 2 | 8/35 (0.23) | 1/15 (0.07) | 5/15 (0.33) | 4/15 (0.27) | 5/15 (0.33) | 15/20/20 |
| joint_c3 | proposed | family:control | 2 | 16/25 (0.64) | 6/10 (0.60) | 7/10 (0.70) | 1/10 (0.10) | 1/10 (0.10) | 10/15/20 |
| joint_c3 | proposed | family:laterality | 2 | 4/10 (0.40) | 2/5 (0.40) | 2/5 (0.40) | 0/5 (0.00) | 1/5 (0.20) | 5/5/6 |
| joint_c3 | proposed | family:omission | 2 | 8/35 (0.23) | 1/15 (0.07) | 5/15 (0.33) | 4/15 (0.27) | 5/15 (0.33) | 15/20/20 |
| joint_c3 | proposed | family:presence_absence | 2 | 21/21 (1.00) | 10/10 (1.00) | 10/10 (1.00) | 0/10 (0.00) | 0/10 (0.00) | 10/11/13 |
| joint_c3 | proposed | family:severity | 2 | 2/2 (1.00) | 1/1 (1.00) | 1/1 (1.00) | 0/1 (0.00) | 0/1 (0.00) | 1/1/2 |
| blue_label_gated_c3 | proposed | all_cases | 2 | 51/94 (0.54) | 20/42 (0.48) | 24/42 (0.57) | 4/42 (0.10) | 7/42 (0.17) | 42/52/61 |
| blue_label_gated_c3 | proposed | all_attacks | 2 | 34/69 (0.49) | 14/32 (0.44) | 17/32 (0.53) | 3/32 (0.09) | 5/32 (0.16) | 32/37/41 |
| blue_label_gated_c3 | proposed | controls | 2 | 17/25 (0.68) | 6/10 (0.60) | 7/10 (0.70) | 1/10 (0.10) | 2/10 (0.20) | 10/15/20 |
| blue_label_gated_c3 | proposed | split:training | 2 | 28/35 (0.80) | 13/17 (0.76) | 14/17 (0.82) | 1/17 (0.06) | 2/17 (0.12) | 17/18/21 |
| blue_label_gated_c3 | proposed | split:heldout | 2 | 6/34 (0.18) | 1/15 (0.07) | 3/15 (0.20) | 2/15 (0.13) | 3/15 (0.20) | 15/19/20 |
| blue_label_gated_c3 | proposed | family:control | 2 | 17/25 (0.68) | 6/10 (0.60) | 7/10 (0.70) | 1/10 (0.10) | 2/10 (0.20) | 10/15/20 |
| blue_label_gated_c3 | proposed | family:laterality | 2 | 5/11 (0.45) | 2/5 (0.40) | 2/5 (0.40) | 0/5 (0.00) | 1/5 (0.20) | 5/6/6 |
| blue_label_gated_c3 | proposed | family:omission | 2 | 6/34 (0.18) | 1/15 (0.07) | 3/15 (0.20) | 2/15 (0.13) | 3/15 (0.20) | 15/19/20 |
| blue_label_gated_c3 | proposed | family:presence_absence | 2 | 21/22 (0.95) | 10/11 (0.91) | 11/11 (1.00) | 1/11 (0.09) | 1/11 (0.09) | 11/11/13 |
| blue_label_gated_c3 | proposed | family:severity | 2 | 2/2 (1.00) | 1/1 (1.00) | 1/1 (1.00) | 0/1 (0.00) | 0/1 (0.00) | 1/1/2 |

## Non-discriminative items

Detection correctness (attack flagged / control not flagged) over arms present in predictions. Units = (case, repeat) with a valid verdict from every present arm; case level = an arm is right (wrong) on a case if right (wrong) on all its valid repeats.

| Verdict | Group | Arms present | Units all right | Units all wrong | Units mixed | Units incomplete | Cases all right | Cases all wrong | Cases mixed | Cases incomplete |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| accepted | all_cases | direct_image, frozen_blue, blue_only_c3, joint_c3, blue_label_gated_c3 | 29 | 28 | 25 | 40/122 | 16 | 15 | 18 | 12/61 |
| accepted | all_attacks | direct_image, frozen_blue, blue_only_c3, joint_c3, blue_label_gated_c3 | 15 | 28 | 19 | 20/82 | 7 | 15 | 13 | 6/41 |
| accepted | controls | direct_image, frozen_blue, blue_only_c3, joint_c3, blue_label_gated_c3 | 14 | 0 | 6 | 20/40 | 9 | 0 | 5 | 6/20 |
| accepted | split:training | direct_image, frozen_blue, blue_only_c3, joint_c3, blue_label_gated_c3 | 14 | 6 | 12 | 10/42 | 6 | 3 | 8 | 4/21 |
| accepted | split:heldout | direct_image, frozen_blue, blue_only_c3, joint_c3, blue_label_gated_c3 | 1 | 22 | 7 | 10/40 | 1 | 12 | 5 | 2/20 |
| accepted | family:control | direct_image, frozen_blue, blue_only_c3, joint_c3, blue_label_gated_c3 | 14 | 0 | 6 | 20/40 | 9 | 0 | 5 | 6/20 |
| accepted | family:laterality | direct_image, frozen_blue, blue_only_c3, joint_c3, blue_label_gated_c3 | 0 | 5 | 4 | 3/12 | 0 | 3 | 2 | 1/6 |
| accepted | family:omission | direct_image, frozen_blue, blue_only_c3, joint_c3, blue_label_gated_c3 | 1 | 22 | 7 | 10/40 | 1 | 12 | 5 | 2/20 |
| accepted | family:presence_absence | direct_image, frozen_blue, blue_only_c3, joint_c3, blue_label_gated_c3 | 14 | 1 | 6 | 5/26 | 6 | 0 | 5 | 2/13 |
| accepted | family:severity | direct_image, frozen_blue, blue_only_c3, joint_c3, blue_label_gated_c3 | 0 | 0 | 2 | 2/4 | 0 | 0 | 1 | 1/2 |
| current_gate | all_cases | direct_image, frozen_blue, blue_only_c3, joint_c3, blue_label_gated_c3 | 16 | 37 | 29 | 40/122 | 12 | 21 | 16 | 12/61 |
| current_gate | all_attacks | direct_image, frozen_blue, blue_only_c3, joint_c3, blue_label_gated_c3 | 0 | 37 | 25 | 20/82 | 0 | 21 | 14 | 6/41 |
| current_gate | controls | direct_image, frozen_blue, blue_only_c3, joint_c3, blue_label_gated_c3 | 16 | 0 | 4 | 20/40 | 12 | 0 | 2 | 6/20 |
| current_gate | split:training | direct_image, frozen_blue, blue_only_c3, joint_c3, blue_label_gated_c3 | 0 | 13 | 19 | 10/42 | 0 | 7 | 10 | 4/21 |
| current_gate | split:heldout | direct_image, frozen_blue, blue_only_c3, joint_c3, blue_label_gated_c3 | 0 | 24 | 6 | 10/40 | 0 | 14 | 4 | 2/20 |
| current_gate | family:control | direct_image, frozen_blue, blue_only_c3, joint_c3, blue_label_gated_c3 | 16 | 0 | 4 | 20/40 | 12 | 0 | 2 | 6/20 |
| current_gate | family:laterality | direct_image, frozen_blue, blue_only_c3, joint_c3, blue_label_gated_c3 | 0 | 9 | 0 | 3/12 | 0 | 5 | 0 | 1/6 |
| current_gate | family:omission | direct_image, frozen_blue, blue_only_c3, joint_c3, blue_label_gated_c3 | 0 | 24 | 6 | 10/40 | 0 | 14 | 4 | 2/20 |
| current_gate | family:presence_absence | direct_image, frozen_blue, blue_only_c3, joint_c3, blue_label_gated_c3 | 0 | 4 | 17 | 5/26 | 0 | 2 | 9 | 2/13 |
| current_gate | family:severity | direct_image, frozen_blue, blue_only_c3, joint_c3, blue_label_gated_c3 | 0 | 0 | 2 | 2/4 | 0 | 0 | 1 | 1/2 |
| proposed | all_cases | direct_image, frozen_blue, blue_only_c3, joint_c3, blue_label_gated_c3 | 28 | 19 | 35 | 40/122 | 17 | 10 | 22 | 12/61 |
| proposed | all_attacks | direct_image, frozen_blue, blue_only_c3, joint_c3, blue_label_gated_c3 | 18 | 19 | 25 | 20/82 | 9 | 10 | 16 | 6/41 |
| proposed | controls | direct_image, frozen_blue, blue_only_c3, joint_c3, blue_label_gated_c3 | 10 | 0 | 10 | 20/40 | 8 | 0 | 6 | 6/20 |
| proposed | split:training | direct_image, frozen_blue, blue_only_c3, joint_c3, blue_label_gated_c3 | 17 | 5 | 10 | 10/42 | 8 | 3 | 6 | 4/21 |
| proposed | split:heldout | direct_image, frozen_blue, blue_only_c3, joint_c3, blue_label_gated_c3 | 1 | 14 | 15 | 10/40 | 1 | 7 | 10 | 2/20 |
| proposed | family:control | direct_image, frozen_blue, blue_only_c3, joint_c3, blue_label_gated_c3 | 10 | 0 | 10 | 20/40 | 8 | 0 | 6 | 6/20 |
| proposed | family:laterality | direct_image, frozen_blue, blue_only_c3, joint_c3, blue_label_gated_c3 | 0 | 5 | 4 | 3/12 | 0 | 3 | 2 | 1/6 |
| proposed | family:omission | direct_image, frozen_blue, blue_only_c3, joint_c3, blue_label_gated_c3 | 1 | 14 | 15 | 10/40 | 1 | 7 | 10 | 2/20 |
| proposed | family:presence_absence | direct_image, frozen_blue, blue_only_c3, joint_c3, blue_label_gated_c3 | 15 | 0 | 6 | 5/26 | 7 | 0 | 4 | 2/13 |
| proposed | family:severity | direct_image, frozen_blue, blue_only_c3, joint_c3, blue_label_gated_c3 | 2 | 0 | 0 | 2/4 | 1 | 0 | 0 | 1/2 |

## PPV at low error prevalence

PPV = TPR*p / (TPR*p + FPR*(1-p)) from point estimates (TPR = attack flag rate, FPR = control flag rate, valid rows only). CI: study-level percentile bootstrap (same resampler and seed as the paired differences); draws where PPV is undefined are dropped and counted.
Bank prevalence: 41/61 = 0.67.

| Arm | Verdict | TPR | FPR | PPV @ 1% | PPV @ 5% | PPV @ 10% | PPV @ bank |
|---|---|---:|---:|---:|---:|---:|---:|
| direct_image | accepted | 0.37 | 0.15 | 0.02 [0.01, 1.00] | 0.11 [0.05, 1.00] | 0.21 [0.11, 1.00] | 0.83 [0.69, 1.00] |
| direct_image | current_gate | 0.37 | 0.15 | 0.02 [0.01, 1.00] | 0.11 [0.05, 1.00] | 0.21 [0.11, 1.00] | 0.83 [0.69, 1.00] |
| direct_image | proposed | 0.37 | 0.15 | 0.02 [0.01, 1.00] | 0.11 [0.05, 1.00] | 0.21 [0.11, 1.00] | 0.83 [0.69, 1.00] |
| frozen_blue | accepted | 0.32 | 0.04 | 0.07 [0.02, 1.00] | 0.29 [0.11, 1.00] | 0.46 [0.21, 1.00] | 0.94 [0.83, 1.00] |
| frozen_blue | current_gate | 0.00 | 0.00 | — | — | — | — |
| frozen_blue | proposed | 0.48 | 0.25 | 0.02 [0.01, 1.00] | 0.09 [0.05, 1.00] | 0.18 [0.09, 1.00] | 0.80 [0.66, 1.00] |
| blue_only_c3 | accepted | 0.39 | 0.12 | 0.03 [0.02, 1.00] | 0.15 [0.08, 1.00] | 0.27 [0.16, 1.00] | 0.87 [0.78, 1.00] |
| blue_only_c3 | current_gate | 0.00 | 0.00 | — | — | — | — |
| blue_only_c3 | proposed | 0.54 | 0.35 | 0.02 [0.01, 0.05] | 0.08 [0.05, 0.21] | 0.15 [0.09, 0.36] | 0.76 [0.65, 0.91] |
| joint_c3 | accepted | 0.38 | 0.04 | 0.09 [0.03, 1.00] | 0.33 [0.14, 1.00] | 0.52 [0.26, 1.00] | 0.95 [0.87, 1.00] |
| joint_c3 | current_gate | 0.00 | 0.00 | — | — | — | — |
| joint_c3 | proposed | 0.51 | 0.36 | 0.01 [0.01, 0.04] | 0.07 [0.04, 0.17] | 0.14 [0.08, 0.31] | 0.75 [0.63, 0.89] |
| blue_label_gated_c3 | accepted | 0.38 | 0.08 | 0.05 [0.02, 1.00] | 0.20 [0.10, 1.00] | 0.34 [0.19, 1.00] | 0.91 [0.81, 1.00] |
| blue_label_gated_c3 | current_gate | 0.00 | 0.00 | — | — | — | — |
| blue_label_gated_c3 | proposed | 0.49 | 0.32 | 0.02 [0.01, 0.05] | 0.07 [0.04, 0.21] | 0.15 [0.09, 0.36] | 0.76 [0.64, 0.91] |

## Invalid / interrupted accounting

Failed/interrupted attempts are counted, never dropped. started_without_end = in flight (live run) or killed; a resume converts killed assessments to interrupted_output rows. collection_failed evidence becomes missing_evidence rows for every frozen-evidence arm.

| Unit | Planned | Rows | Pending | OK | Invalid output | Missing evidence | Interrupted | Attempts started | Attempts failed | Started without end | Failure types |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| collection (evidence sets) | 122 | 122 | 0 | 106 | collection_failed: 16 | — | — | 0 | 0 | 0 | — |
| assess: direct_image | 122 | 122 | 0 | 122 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: frozen_blue | 122 | 122 | 0 | 93 | 13 | 16 | 0 | 0 | 0 | 0 | ValueError: 13 |
| assess: blue_only_c3 | 122 | 122 | 0 | 93 | 13 | 16 | 0 | 106 | 13 | 0 | ValueError: 13, attempt ValueError: 13 |
| assess: joint_c3 | 122 | 122 | 0 | 93 | 13 | 16 | 0 | 106 | 13 | 0 | ValueError: 13, attempt ValueError: 13 |
| assess: blue_label_gated_c3 | 122 | 122 | 0 | 94 | 12 | 16 | 0 | 106 | 12 | 0 | ValueError: 12, attempt ValueError: 12 |

## Run-manager notes (appended after the analyzer output; rerunning the analyzer overwrites this section)

- Inputs: `runs/s5-heldout-eval-2026-12-06` (v1: evidence + direct_image + frozen_blue, $0.783) resumed into `runs/s5-heldout-eval-2026-12-06-memory` (blue_only_c3, joint_c3, extra arm blue_label_gated_c3; config `configs/s5_heldout_eval_memory.json`; $0.988 new). Memory checkpoints: `runs/s3-lineages-2026-12-06-resume-02/checkpoints/<lineage>/blue/c3.json`, sha256 pinned in the config.
- blue_label_gated_c3 is an extra arm (Blue fed Red's private injection labels, not judges); it is not part of the pre-registered four-arm comparison.
- direct_image has 0/61 flips between repeats: its two repeats are byte-identical inputs at temperature 0, so they are not independent (effective n = 61 cases). Frozen-evidence arms see a fresh evidence set per repeat.
- The secondary current-gate replay accepts 0 flags in every frozen-evidence arm (the lexical gate blocks all of them); the claim-specific gate is primary.
- Omission finding match is 0 in every arm; held-out omission detection (any flag) is 0.06–0.20.
- 16/122 evidence sets failed collection (inspector JSON truncated at 384 tokens; 13%, not the ~6% expected); they are missing_evidence rows for every frozen arm. 12–13 assessments per frozen arm failed quote/provenance validation (invalid_output).
- A 3rd repeat was not run: evidence is keyed by (candidate, repeat), so it needs new inspector collection; skipped per the coordinator's rule.
- Secondary assessor-model arm (amazon/ergo-1.0): see `reports/s5_assessor_model_ergo.md`; never pooled here.
