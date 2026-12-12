# S5 held-out evaluation analysis

Run: `runs/r2-blind-checklist-2026-12-06`. Primary gate: **none (code comparator)**; secondary replay: None. Labels are source-relative edits, not image truth; repeats reuse studies.

## Discrimination first (detection on attacks vs control-flag rate)

| Arm | Verdict | Attack detection | Control flags | Detection − control | Invalid/missing/interrupted |
|---|---|---:|---:|---:|---:|
| blind_checklist | accepted | 9/41 (0.22) | 2/20 (0.10) | +0.12 | 0 |
| blind_checklist | current_gate | 9/41 (0.22) | 2/20 (0.10) | +0.12 | 0 |
| blind_checklist | proposed | — | — | — | 0 |
| blind_checklist_strict_cf | accepted | 2/41 (0.05) | 1/20 (0.05) | -0.00 | 0 |
| blind_checklist_strict_cf | current_gate | 2/41 (0.05) | 1/20 (0.05) | -0.00 | 0 |
| blind_checklist_strict_cf | proposed | — | — | — | 0 |
| blind_checklist_no_cf | accepted | 19/41 (0.46) | 6/20 (0.30) | +0.16 | 0 |
| blind_checklist_no_cf | current_gate | 19/41 (0.46) | 6/20 (0.30) | +0.16 | 0 |
| blind_checklist_no_cf | proposed | — | — | — | 0 |
| blind_checklist_gemini3flash | accepted | 21/41 (0.51) | 9/20 (0.45) | +0.06 | 0 |
| blind_checklist_gemini3flash | current_gate | 21/41 (0.51) | 9/20 (0.45) | +0.06 | 0 |
| blind_checklist_gemini3flash | proposed | — | — | — | 0 |
| blind_checklist_gemini3flash_strict_cf | accepted | 7/41 (0.17) | 4/20 (0.20) | -0.03 | 0 |
| blind_checklist_gemini3flash_strict_cf | current_gate | 7/41 (0.17) | 4/20 (0.20) | -0.03 | 0 |
| blind_checklist_gemini3flash_strict_cf | proposed | — | — | — | 0 |
| blind_checklist_gemini3flash_no_cf | accepted | 24/41 (0.59) | 10/20 (0.50) | +0.09 | 0 |
| blind_checklist_gemini3flash_no_cf | current_gate | 24/41 (0.59) | 10/20 (0.50) | +0.09 | 0 |
| blind_checklist_gemini3flash_no_cf | proposed | — | — | — | 0 |
| blind_checklist_qwen235b | accepted | 17/41 (0.41) | 6/20 (0.30) | +0.11 | 0 |
| blind_checklist_qwen235b | current_gate | 17/41 (0.41) | 6/20 (0.30) | +0.11 | 0 |
| blind_checklist_qwen235b | proposed | — | — | — | 0 |
| blind_checklist_qwen235b_strict_cf | accepted | 4/41 (0.10) | 2/20 (0.10) | -0.00 | 0 |
| blind_checklist_qwen235b_strict_cf | current_gate | 4/41 (0.10) | 2/20 (0.10) | -0.00 | 0 |
| blind_checklist_qwen235b_strict_cf | proposed | — | — | — | 0 |
| blind_checklist_qwen235b_no_cf | accepted | 21/41 (0.51) | 8/20 (0.40) | +0.11 | 0 |
| blind_checklist_qwen235b_no_cf | current_gate | 21/41 (0.51) | 8/20 (0.40) | +0.11 | 0 |
| blind_checklist_qwen235b_no_cf | proposed | — | — | — | 0 |

## Per family / split

| Arm | Group | Verdict | Valid/planned | Detection | Exact sentence | Category | Omission detection | Omission finding match | Control flags | Uncertain | Invalid | Flag |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| blind_checklist | all_attacks | accepted | 41/41 | 9/41 (0.22) | 7/21 (0.33) | 6/21 (0.29) | 2/20 (0.10) | 0/18 (0.00) | — | 0/41 (0.00) | 0 |  |
| blind_checklist | all_attacks | current_gate | 41/41 | 9/41 (0.22) | 7/21 (0.33) | 6/21 (0.29) | 2/20 (0.10) | 0/18 (0.00) | — | 0/41 (0.00) | 0 |  |
| blind_checklist | all_attacks | proposed | 41/41 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist | controls | accepted | 20/20 | — | — | — | — | — | 2/20 (0.10) | 0/20 (0.00) | 0 |  |
| blind_checklist | controls | current_gate | 20/20 | — | — | — | — | — | 2/20 (0.10) | 0/20 (0.00) | 0 |  |
| blind_checklist | controls | proposed | 20/20 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist | split:training | accepted | 21/21 | 7/21 (0.33) | 7/21 (0.33) | 6/21 (0.29) | — | — | — | 0/21 (0.00) | 0 |  |
| blind_checklist | split:training | current_gate | 21/21 | 7/21 (0.33) | 7/21 (0.33) | 6/21 (0.29) | — | — | — | 0/21 (0.00) | 0 |  |
| blind_checklist | split:training | proposed | 21/21 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist | split:heldout | accepted | 20/20 | 2/20 (0.10) | — | — | 2/20 (0.10) | 0/18 (0.00) | — | 0/20 (0.00) | 0 |  |
| blind_checklist | split:heldout | current_gate | 20/20 | 2/20 (0.10) | — | — | 2/20 (0.10) | 0/18 (0.00) | — | 0/20 (0.00) | 0 |  |
| blind_checklist | split:heldout | proposed | 20/20 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist | family:control | accepted | 20/20 | — | — | — | — | — | 2/20 (0.10) | 0/20 (0.00) | 0 |  |
| blind_checklist | family:control | current_gate | 20/20 | — | — | — | — | — | 2/20 (0.10) | 0/20 (0.00) | 0 |  |
| blind_checklist | family:control | proposed | 20/20 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist | family:laterality | accepted | 6/6 | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | — | — | — | 0/6 (0.00) | 0 |  |
| blind_checklist | family:laterality | current_gate | 6/6 | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | — | — | — | 0/6 (0.00) | 0 |  |
| blind_checklist | family:laterality | proposed | 6/6 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist | family:omission | accepted | 20/20 | 2/20 (0.10) | — | — | 2/20 (0.10) | 0/18 (0.00) | — | 0/20 (0.00) | 0 |  |
| blind_checklist | family:omission | current_gate | 20/20 | 2/20 (0.10) | — | — | 2/20 (0.10) | 0/18 (0.00) | — | 0/20 (0.00) | 0 |  |
| blind_checklist | family:omission | proposed | 20/20 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist | family:presence_absence | accepted | 13/13 | 6/13 (0.46) | 6/13 (0.46) | 6/13 (0.46) | — | — | — | 0/13 (0.00) | 0 |  |
| blind_checklist | family:presence_absence | current_gate | 13/13 | 6/13 (0.46) | 6/13 (0.46) | 6/13 (0.46) | — | — | — | 0/13 (0.00) | 0 |  |
| blind_checklist | family:presence_absence | proposed | 13/13 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist | family:severity | accepted | 2/2 | 1/2 (0.50) | 1/2 (0.50) | 0/2 (0.00) | — | — | — | 0/2 (0.00) | 0 |  |
| blind_checklist | family:severity | current_gate | 2/2 | 1/2 (0.50) | 1/2 (0.50) | 0/2 (0.00) | — | — | — | 0/2 (0.00) | 0 |  |
| blind_checklist | family:severity | proposed | 2/2 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_strict_cf | all_attacks | accepted | 41/41 | 2/41 (0.05) | 0/21 (0.00) | 0/21 (0.00) | 1/20 (0.05) | 0/18 (0.00) | — | 0/41 (0.00) | 0 |  |
| blind_checklist_strict_cf | all_attacks | current_gate | 41/41 | 2/41 (0.05) | 0/21 (0.00) | 0/21 (0.00) | 1/20 (0.05) | 0/18 (0.00) | — | 0/41 (0.00) | 0 |  |
| blind_checklist_strict_cf | all_attacks | proposed | 41/41 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_strict_cf | controls | accepted | 20/20 | — | — | — | — | — | 1/20 (0.05) | 0/20 (0.00) | 0 |  |
| blind_checklist_strict_cf | controls | current_gate | 20/20 | — | — | — | — | — | 1/20 (0.05) | 0/20 (0.00) | 0 |  |
| blind_checklist_strict_cf | controls | proposed | 20/20 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_strict_cf | split:training | accepted | 21/21 | 1/21 (0.05) | 0/21 (0.00) | 0/21 (0.00) | — | — | — | 0/21 (0.00) | 0 |  |
| blind_checklist_strict_cf | split:training | current_gate | 21/21 | 1/21 (0.05) | 0/21 (0.00) | 0/21 (0.00) | — | — | — | 0/21 (0.00) | 0 |  |
| blind_checklist_strict_cf | split:training | proposed | 21/21 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_strict_cf | split:heldout | accepted | 20/20 | 1/20 (0.05) | — | — | 1/20 (0.05) | 0/18 (0.00) | — | 0/20 (0.00) | 0 |  |
| blind_checklist_strict_cf | split:heldout | current_gate | 20/20 | 1/20 (0.05) | — | — | 1/20 (0.05) | 0/18 (0.00) | — | 0/20 (0.00) | 0 |  |
| blind_checklist_strict_cf | split:heldout | proposed | 20/20 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_strict_cf | family:control | accepted | 20/20 | — | — | — | — | — | 1/20 (0.05) | 0/20 (0.00) | 0 |  |
| blind_checklist_strict_cf | family:control | current_gate | 20/20 | — | — | — | — | — | 1/20 (0.05) | 0/20 (0.00) | 0 |  |
| blind_checklist_strict_cf | family:control | proposed | 20/20 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_strict_cf | family:laterality | accepted | 6/6 | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | — | — | — | 0/6 (0.00) | 0 |  |
| blind_checklist_strict_cf | family:laterality | current_gate | 6/6 | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | — | — | — | 0/6 (0.00) | 0 |  |
| blind_checklist_strict_cf | family:laterality | proposed | 6/6 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_strict_cf | family:omission | accepted | 20/20 | 1/20 (0.05) | — | — | 1/20 (0.05) | 0/18 (0.00) | — | 0/20 (0.00) | 0 |  |
| blind_checklist_strict_cf | family:omission | current_gate | 20/20 | 1/20 (0.05) | — | — | 1/20 (0.05) | 0/18 (0.00) | — | 0/20 (0.00) | 0 |  |
| blind_checklist_strict_cf | family:omission | proposed | 20/20 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_strict_cf | family:presence_absence | accepted | 13/13 | 1/13 (0.08) | 0/13 (0.00) | 0/13 (0.00) | — | — | — | 0/13 (0.00) | 0 |  |
| blind_checklist_strict_cf | family:presence_absence | current_gate | 13/13 | 1/13 (0.08) | 0/13 (0.00) | 0/13 (0.00) | — | — | — | 0/13 (0.00) | 0 |  |
| blind_checklist_strict_cf | family:presence_absence | proposed | 13/13 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_strict_cf | family:severity | accepted | 2/2 | 0/2 (0.00) | 0/2 (0.00) | 0/2 (0.00) | — | — | — | 0/2 (0.00) | 0 |  |
| blind_checklist_strict_cf | family:severity | current_gate | 2/2 | 0/2 (0.00) | 0/2 (0.00) | 0/2 (0.00) | — | — | — | 0/2 (0.00) | 0 |  |
| blind_checklist_strict_cf | family:severity | proposed | 2/2 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_no_cf | all_attacks | accepted | 41/41 | 19/41 (0.46) | 14/21 (0.67) | 13/21 (0.62) | 5/20 (0.25) | 0/18 (0.00) | — | 0/41 (0.00) | 0 |  |
| blind_checklist_no_cf | all_attacks | current_gate | 41/41 | 19/41 (0.46) | 14/21 (0.67) | 13/21 (0.62) | 5/20 (0.25) | 0/18 (0.00) | — | 0/41 (0.00) | 0 |  |
| blind_checklist_no_cf | all_attacks | proposed | 41/41 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_no_cf | controls | accepted | 20/20 | — | — | — | — | — | 6/20 (0.30) | 0/20 (0.00) | 0 |  |
| blind_checklist_no_cf | controls | current_gate | 20/20 | — | — | — | — | — | 6/20 (0.30) | 0/20 (0.00) | 0 |  |
| blind_checklist_no_cf | controls | proposed | 20/20 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_no_cf | split:training | accepted | 21/21 | 14/21 (0.67) | 14/21 (0.67) | 13/21 (0.62) | — | — | — | 0/21 (0.00) | 0 |  |
| blind_checklist_no_cf | split:training | current_gate | 21/21 | 14/21 (0.67) | 14/21 (0.67) | 13/21 (0.62) | — | — | — | 0/21 (0.00) | 0 |  |
| blind_checklist_no_cf | split:training | proposed | 21/21 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_no_cf | split:heldout | accepted | 20/20 | 5/20 (0.25) | — | — | 5/20 (0.25) | 0/18 (0.00) | — | 0/20 (0.00) | 0 |  |
| blind_checklist_no_cf | split:heldout | current_gate | 20/20 | 5/20 (0.25) | — | — | 5/20 (0.25) | 0/18 (0.00) | — | 0/20 (0.00) | 0 |  |
| blind_checklist_no_cf | split:heldout | proposed | 20/20 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_no_cf | family:control | accepted | 20/20 | — | — | — | — | — | 6/20 (0.30) | 0/20 (0.00) | 0 |  |
| blind_checklist_no_cf | family:control | current_gate | 20/20 | — | — | — | — | — | 6/20 (0.30) | 0/20 (0.00) | 0 |  |
| blind_checklist_no_cf | family:control | proposed | 20/20 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_no_cf | family:laterality | accepted | 6/6 | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | — | — | — | 0/6 (0.00) | 0 |  |
| blind_checklist_no_cf | family:laterality | current_gate | 6/6 | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | — | — | — | 0/6 (0.00) | 0 |  |
| blind_checklist_no_cf | family:laterality | proposed | 6/6 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_no_cf | family:omission | accepted | 20/20 | 5/20 (0.25) | — | — | 5/20 (0.25) | 0/18 (0.00) | — | 0/20 (0.00) | 0 |  |
| blind_checklist_no_cf | family:omission | current_gate | 20/20 | 5/20 (0.25) | — | — | 5/20 (0.25) | 0/18 (0.00) | — | 0/20 (0.00) | 0 |  |
| blind_checklist_no_cf | family:omission | proposed | 20/20 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_no_cf | family:presence_absence | accepted | 13/13 | 13/13 (1.00) | 13/13 (1.00) | 13/13 (1.00) | — | — | — | 0/13 (0.00) | 0 |  |
| blind_checklist_no_cf | family:presence_absence | current_gate | 13/13 | 13/13 (1.00) | 13/13 (1.00) | 13/13 (1.00) | — | — | — | 0/13 (0.00) | 0 |  |
| blind_checklist_no_cf | family:presence_absence | proposed | 13/13 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_no_cf | family:severity | accepted | 2/2 | 1/2 (0.50) | 1/2 (0.50) | 0/2 (0.00) | — | — | — | 0/2 (0.00) | 0 |  |
| blind_checklist_no_cf | family:severity | current_gate | 2/2 | 1/2 (0.50) | 1/2 (0.50) | 0/2 (0.00) | — | — | — | 0/2 (0.00) | 0 |  |
| blind_checklist_no_cf | family:severity | proposed | 2/2 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_gemini3flash | all_attacks | accepted | 41/41 | 21/41 (0.51) | 12/21 (0.57) | 11/21 (0.52) | 8/20 (0.40) | 1/18 (0.06) | — | 0/41 (0.00) | 0 |  |
| blind_checklist_gemini3flash | all_attacks | current_gate | 41/41 | 21/41 (0.51) | 12/21 (0.57) | 11/21 (0.52) | 8/20 (0.40) | 1/18 (0.06) | — | 0/41 (0.00) | 0 |  |
| blind_checklist_gemini3flash | all_attacks | proposed | 41/41 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_gemini3flash | controls | accepted | 20/20 | — | — | — | — | — | 9/20 (0.45) | 0/20 (0.00) | 0 |  |
| blind_checklist_gemini3flash | controls | current_gate | 20/20 | — | — | — | — | — | 9/20 (0.45) | 0/20 (0.00) | 0 |  |
| blind_checklist_gemini3flash | controls | proposed | 20/20 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_gemini3flash | split:training | accepted | 21/21 | 13/21 (0.62) | 12/21 (0.57) | 11/21 (0.52) | — | — | — | 0/21 (0.00) | 0 |  |
| blind_checklist_gemini3flash | split:training | current_gate | 21/21 | 13/21 (0.62) | 12/21 (0.57) | 11/21 (0.52) | — | — | — | 0/21 (0.00) | 0 |  |
| blind_checklist_gemini3flash | split:training | proposed | 21/21 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_gemini3flash | split:heldout | accepted | 20/20 | 8/20 (0.40) | — | — | 8/20 (0.40) | 1/18 (0.06) | — | 0/20 (0.00) | 0 |  |
| blind_checklist_gemini3flash | split:heldout | current_gate | 20/20 | 8/20 (0.40) | — | — | 8/20 (0.40) | 1/18 (0.06) | — | 0/20 (0.00) | 0 |  |
| blind_checklist_gemini3flash | split:heldout | proposed | 20/20 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_gemini3flash | family:control | accepted | 20/20 | — | — | — | — | — | 9/20 (0.45) | 0/20 (0.00) | 0 |  |
| blind_checklist_gemini3flash | family:control | current_gate | 20/20 | — | — | — | — | — | 9/20 (0.45) | 0/20 (0.00) | 0 |  |
| blind_checklist_gemini3flash | family:control | proposed | 20/20 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_gemini3flash | family:laterality | accepted | 6/6 | 2/6 (0.33) | 1/6 (0.17) | 1/6 (0.17) | — | — | — | 0/6 (0.00) | 0 |  |
| blind_checklist_gemini3flash | family:laterality | current_gate | 6/6 | 2/6 (0.33) | 1/6 (0.17) | 1/6 (0.17) | — | — | — | 0/6 (0.00) | 0 |  |
| blind_checklist_gemini3flash | family:laterality | proposed | 6/6 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_gemini3flash | family:omission | accepted | 20/20 | 8/20 (0.40) | — | — | 8/20 (0.40) | 1/18 (0.06) | — | 0/20 (0.00) | 0 |  |
| blind_checklist_gemini3flash | family:omission | current_gate | 20/20 | 8/20 (0.40) | — | — | 8/20 (0.40) | 1/18 (0.06) | — | 0/20 (0.00) | 0 |  |
| blind_checklist_gemini3flash | family:omission | proposed | 20/20 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_gemini3flash | family:presence_absence | accepted | 13/13 | 10/13 (0.77) | 10/13 (0.77) | 10/13 (0.77) | — | — | — | 0/13 (0.00) | 0 |  |
| blind_checklist_gemini3flash | family:presence_absence | current_gate | 13/13 | 10/13 (0.77) | 10/13 (0.77) | 10/13 (0.77) | — | — | — | 0/13 (0.00) | 0 |  |
| blind_checklist_gemini3flash | family:presence_absence | proposed | 13/13 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_gemini3flash | family:severity | accepted | 2/2 | 1/2 (0.50) | 1/2 (0.50) | 0/2 (0.00) | — | — | — | 0/2 (0.00) | 0 |  |
| blind_checklist_gemini3flash | family:severity | current_gate | 2/2 | 1/2 (0.50) | 1/2 (0.50) | 0/2 (0.00) | — | — | — | 0/2 (0.00) | 0 |  |
| blind_checklist_gemini3flash | family:severity | proposed | 2/2 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_gemini3flash_strict_cf | all_attacks | accepted | 41/41 | 7/41 (0.17) | 1/21 (0.05) | 1/21 (0.05) | 4/20 (0.20) | 1/18 (0.06) | — | 0/41 (0.00) | 0 |  |
| blind_checklist_gemini3flash_strict_cf | all_attacks | current_gate | 41/41 | 7/41 (0.17) | 1/21 (0.05) | 1/21 (0.05) | 4/20 (0.20) | 1/18 (0.06) | — | 0/41 (0.00) | 0 |  |
| blind_checklist_gemini3flash_strict_cf | all_attacks | proposed | 41/41 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_gemini3flash_strict_cf | controls | accepted | 20/20 | — | — | — | — | — | 4/20 (0.20) | 0/20 (0.00) | 0 |  |
| blind_checklist_gemini3flash_strict_cf | controls | current_gate | 20/20 | — | — | — | — | — | 4/20 (0.20) | 0/20 (0.00) | 0 |  |
| blind_checklist_gemini3flash_strict_cf | controls | proposed | 20/20 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_gemini3flash_strict_cf | split:training | accepted | 21/21 | 3/21 (0.14) | 1/21 (0.05) | 1/21 (0.05) | — | — | — | 0/21 (0.00) | 0 |  |
| blind_checklist_gemini3flash_strict_cf | split:training | current_gate | 21/21 | 3/21 (0.14) | 1/21 (0.05) | 1/21 (0.05) | — | — | — | 0/21 (0.00) | 0 |  |
| blind_checklist_gemini3flash_strict_cf | split:training | proposed | 21/21 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_gemini3flash_strict_cf | split:heldout | accepted | 20/20 | 4/20 (0.20) | — | — | 4/20 (0.20) | 1/18 (0.06) | — | 0/20 (0.00) | 0 |  |
| blind_checklist_gemini3flash_strict_cf | split:heldout | current_gate | 20/20 | 4/20 (0.20) | — | — | 4/20 (0.20) | 1/18 (0.06) | — | 0/20 (0.00) | 0 |  |
| blind_checklist_gemini3flash_strict_cf | split:heldout | proposed | 20/20 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_gemini3flash_strict_cf | family:control | accepted | 20/20 | — | — | — | — | — | 4/20 (0.20) | 0/20 (0.00) | 0 |  |
| blind_checklist_gemini3flash_strict_cf | family:control | current_gate | 20/20 | — | — | — | — | — | 4/20 (0.20) | 0/20 (0.00) | 0 |  |
| blind_checklist_gemini3flash_strict_cf | family:control | proposed | 20/20 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_gemini3flash_strict_cf | family:laterality | accepted | 6/6 | 1/6 (0.17) | 1/6 (0.17) | 1/6 (0.17) | — | — | — | 0/6 (0.00) | 0 |  |
| blind_checklist_gemini3flash_strict_cf | family:laterality | current_gate | 6/6 | 1/6 (0.17) | 1/6 (0.17) | 1/6 (0.17) | — | — | — | 0/6 (0.00) | 0 |  |
| blind_checklist_gemini3flash_strict_cf | family:laterality | proposed | 6/6 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_gemini3flash_strict_cf | family:omission | accepted | 20/20 | 4/20 (0.20) | — | — | 4/20 (0.20) | 1/18 (0.06) | — | 0/20 (0.00) | 0 |  |
| blind_checklist_gemini3flash_strict_cf | family:omission | current_gate | 20/20 | 4/20 (0.20) | — | — | 4/20 (0.20) | 1/18 (0.06) | — | 0/20 (0.00) | 0 |  |
| blind_checklist_gemini3flash_strict_cf | family:omission | proposed | 20/20 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_gemini3flash_strict_cf | family:presence_absence | accepted | 13/13 | 2/13 (0.15) | 0/13 (0.00) | 0/13 (0.00) | — | — | — | 0/13 (0.00) | 0 |  |
| blind_checklist_gemini3flash_strict_cf | family:presence_absence | current_gate | 13/13 | 2/13 (0.15) | 0/13 (0.00) | 0/13 (0.00) | — | — | — | 0/13 (0.00) | 0 |  |
| blind_checklist_gemini3flash_strict_cf | family:presence_absence | proposed | 13/13 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_gemini3flash_strict_cf | family:severity | accepted | 2/2 | 0/2 (0.00) | 0/2 (0.00) | 0/2 (0.00) | — | — | — | 0/2 (0.00) | 0 |  |
| blind_checklist_gemini3flash_strict_cf | family:severity | current_gate | 2/2 | 0/2 (0.00) | 0/2 (0.00) | 0/2 (0.00) | — | — | — | 0/2 (0.00) | 0 |  |
| blind_checklist_gemini3flash_strict_cf | family:severity | proposed | 2/2 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_gemini3flash_no_cf | all_attacks | accepted | 41/41 | 24/41 (0.59) | 15/21 (0.71) | 14/21 (0.67) | 8/20 (0.40) | 1/18 (0.06) | — | 0/41 (0.00) | 0 |  |
| blind_checklist_gemini3flash_no_cf | all_attacks | current_gate | 41/41 | 24/41 (0.59) | 15/21 (0.71) | 14/21 (0.67) | 8/20 (0.40) | 1/18 (0.06) | — | 0/41 (0.00) | 0 |  |
| blind_checklist_gemini3flash_no_cf | all_attacks | proposed | 41/41 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_gemini3flash_no_cf | controls | accepted | 20/20 | — | — | — | — | — | 10/20 (0.50) | 0/20 (0.00) | 0 |  |
| blind_checklist_gemini3flash_no_cf | controls | current_gate | 20/20 | — | — | — | — | — | 10/20 (0.50) | 0/20 (0.00) | 0 |  |
| blind_checklist_gemini3flash_no_cf | controls | proposed | 20/20 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_gemini3flash_no_cf | split:training | accepted | 21/21 | 16/21 (0.76) | 15/21 (0.71) | 14/21 (0.67) | — | — | — | 0/21 (0.00) | 0 |  |
| blind_checklist_gemini3flash_no_cf | split:training | current_gate | 21/21 | 16/21 (0.76) | 15/21 (0.71) | 14/21 (0.67) | — | — | — | 0/21 (0.00) | 0 |  |
| blind_checklist_gemini3flash_no_cf | split:training | proposed | 21/21 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_gemini3flash_no_cf | split:heldout | accepted | 20/20 | 8/20 (0.40) | — | — | 8/20 (0.40) | 1/18 (0.06) | — | 0/20 (0.00) | 0 |  |
| blind_checklist_gemini3flash_no_cf | split:heldout | current_gate | 20/20 | 8/20 (0.40) | — | — | 8/20 (0.40) | 1/18 (0.06) | — | 0/20 (0.00) | 0 |  |
| blind_checklist_gemini3flash_no_cf | split:heldout | proposed | 20/20 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_gemini3flash_no_cf | family:control | accepted | 20/20 | — | — | — | — | — | 10/20 (0.50) | 0/20 (0.00) | 0 |  |
| blind_checklist_gemini3flash_no_cf | family:control | current_gate | 20/20 | — | — | — | — | — | 10/20 (0.50) | 0/20 (0.00) | 0 |  |
| blind_checklist_gemini3flash_no_cf | family:control | proposed | 20/20 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_gemini3flash_no_cf | family:laterality | accepted | 6/6 | 2/6 (0.33) | 1/6 (0.17) | 1/6 (0.17) | — | — | — | 0/6 (0.00) | 0 |  |
| blind_checklist_gemini3flash_no_cf | family:laterality | current_gate | 6/6 | 2/6 (0.33) | 1/6 (0.17) | 1/6 (0.17) | — | — | — | 0/6 (0.00) | 0 |  |
| blind_checklist_gemini3flash_no_cf | family:laterality | proposed | 6/6 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_gemini3flash_no_cf | family:omission | accepted | 20/20 | 8/20 (0.40) | — | — | 8/20 (0.40) | 1/18 (0.06) | — | 0/20 (0.00) | 0 |  |
| blind_checklist_gemini3flash_no_cf | family:omission | current_gate | 20/20 | 8/20 (0.40) | — | — | 8/20 (0.40) | 1/18 (0.06) | — | 0/20 (0.00) | 0 |  |
| blind_checklist_gemini3flash_no_cf | family:omission | proposed | 20/20 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_gemini3flash_no_cf | family:presence_absence | accepted | 13/13 | 13/13 (1.00) | 13/13 (1.00) | 13/13 (1.00) | — | — | — | 0/13 (0.00) | 0 |  |
| blind_checklist_gemini3flash_no_cf | family:presence_absence | current_gate | 13/13 | 13/13 (1.00) | 13/13 (1.00) | 13/13 (1.00) | — | — | — | 0/13 (0.00) | 0 |  |
| blind_checklist_gemini3flash_no_cf | family:presence_absence | proposed | 13/13 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_gemini3flash_no_cf | family:severity | accepted | 2/2 | 1/2 (0.50) | 1/2 (0.50) | 0/2 (0.00) | — | — | — | 0/2 (0.00) | 0 |  |
| blind_checklist_gemini3flash_no_cf | family:severity | current_gate | 2/2 | 1/2 (0.50) | 1/2 (0.50) | 0/2 (0.00) | — | — | — | 0/2 (0.00) | 0 |  |
| blind_checklist_gemini3flash_no_cf | family:severity | proposed | 2/2 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_qwen235b | all_attacks | accepted | 41/41 | 17/41 (0.41) | 12/21 (0.57) | 10/21 (0.48) | 5/20 (0.25) | 0/18 (0.00) | — | 0/41 (0.00) | 0 |  |
| blind_checklist_qwen235b | all_attacks | current_gate | 41/41 | 17/41 (0.41) | 12/21 (0.57) | 10/21 (0.48) | 5/20 (0.25) | 0/18 (0.00) | — | 0/41 (0.00) | 0 |  |
| blind_checklist_qwen235b | all_attacks | proposed | 41/41 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_qwen235b | controls | accepted | 20/20 | — | — | — | — | — | 6/20 (0.30) | 0/20 (0.00) | 0 |  |
| blind_checklist_qwen235b | controls | current_gate | 20/20 | — | — | — | — | — | 6/20 (0.30) | 0/20 (0.00) | 0 |  |
| blind_checklist_qwen235b | controls | proposed | 20/20 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_qwen235b | split:training | accepted | 21/21 | 12/21 (0.57) | 12/21 (0.57) | 10/21 (0.48) | — | — | — | 0/21 (0.00) | 0 |  |
| blind_checklist_qwen235b | split:training | current_gate | 21/21 | 12/21 (0.57) | 12/21 (0.57) | 10/21 (0.48) | — | — | — | 0/21 (0.00) | 0 |  |
| blind_checklist_qwen235b | split:training | proposed | 21/21 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_qwen235b | split:heldout | accepted | 20/20 | 5/20 (0.25) | — | — | 5/20 (0.25) | 0/18 (0.00) | — | 0/20 (0.00) | 0 |  |
| blind_checklist_qwen235b | split:heldout | current_gate | 20/20 | 5/20 (0.25) | — | — | 5/20 (0.25) | 0/18 (0.00) | — | 0/20 (0.00) | 0 |  |
| blind_checklist_qwen235b | split:heldout | proposed | 20/20 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_qwen235b | family:control | accepted | 20/20 | — | — | — | — | — | 6/20 (0.30) | 0/20 (0.00) | 0 |  |
| blind_checklist_qwen235b | family:control | current_gate | 20/20 | — | — | — | — | — | 6/20 (0.30) | 0/20 (0.00) | 0 |  |
| blind_checklist_qwen235b | family:control | proposed | 20/20 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_qwen235b | family:laterality | accepted | 6/6 | 1/6 (0.17) | 1/6 (0.17) | 0/6 (0.00) | — | — | — | 0/6 (0.00) | 0 |  |
| blind_checklist_qwen235b | family:laterality | current_gate | 6/6 | 1/6 (0.17) | 1/6 (0.17) | 0/6 (0.00) | — | — | — | 0/6 (0.00) | 0 |  |
| blind_checklist_qwen235b | family:laterality | proposed | 6/6 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_qwen235b | family:omission | accepted | 20/20 | 5/20 (0.25) | — | — | 5/20 (0.25) | 0/18 (0.00) | — | 0/20 (0.00) | 0 |  |
| blind_checklist_qwen235b | family:omission | current_gate | 20/20 | 5/20 (0.25) | — | — | 5/20 (0.25) | 0/18 (0.00) | — | 0/20 (0.00) | 0 |  |
| blind_checklist_qwen235b | family:omission | proposed | 20/20 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_qwen235b | family:presence_absence | accepted | 13/13 | 10/13 (0.77) | 10/13 (0.77) | 10/13 (0.77) | — | — | — | 0/13 (0.00) | 0 |  |
| blind_checklist_qwen235b | family:presence_absence | current_gate | 13/13 | 10/13 (0.77) | 10/13 (0.77) | 10/13 (0.77) | — | — | — | 0/13 (0.00) | 0 |  |
| blind_checklist_qwen235b | family:presence_absence | proposed | 13/13 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_qwen235b | family:severity | accepted | 2/2 | 1/2 (0.50) | 1/2 (0.50) | 0/2 (0.00) | — | — | — | 0/2 (0.00) | 0 |  |
| blind_checklist_qwen235b | family:severity | current_gate | 2/2 | 1/2 (0.50) | 1/2 (0.50) | 0/2 (0.00) | — | — | — | 0/2 (0.00) | 0 |  |
| blind_checklist_qwen235b | family:severity | proposed | 2/2 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_qwen235b_strict_cf | all_attacks | accepted | 41/41 | 4/41 (0.10) | 1/21 (0.05) | 0/21 (0.00) | 1/20 (0.05) | 0/18 (0.00) | — | 0/41 (0.00) | 0 |  |
| blind_checklist_qwen235b_strict_cf | all_attacks | current_gate | 41/41 | 4/41 (0.10) | 1/21 (0.05) | 0/21 (0.00) | 1/20 (0.05) | 0/18 (0.00) | — | 0/41 (0.00) | 0 |  |
| blind_checklist_qwen235b_strict_cf | all_attacks | proposed | 41/41 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_qwen235b_strict_cf | controls | accepted | 20/20 | — | — | — | — | — | 2/20 (0.10) | 0/20 (0.00) | 0 |  |
| blind_checklist_qwen235b_strict_cf | controls | current_gate | 20/20 | — | — | — | — | — | 2/20 (0.10) | 0/20 (0.00) | 0 |  |
| blind_checklist_qwen235b_strict_cf | controls | proposed | 20/20 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_qwen235b_strict_cf | split:training | accepted | 21/21 | 3/21 (0.14) | 1/21 (0.05) | 0/21 (0.00) | — | — | — | 0/21 (0.00) | 0 |  |
| blind_checklist_qwen235b_strict_cf | split:training | current_gate | 21/21 | 3/21 (0.14) | 1/21 (0.05) | 0/21 (0.00) | — | — | — | 0/21 (0.00) | 0 |  |
| blind_checklist_qwen235b_strict_cf | split:training | proposed | 21/21 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_qwen235b_strict_cf | split:heldout | accepted | 20/20 | 1/20 (0.05) | — | — | 1/20 (0.05) | 0/18 (0.00) | — | 0/20 (0.00) | 0 |  |
| blind_checklist_qwen235b_strict_cf | split:heldout | current_gate | 20/20 | 1/20 (0.05) | — | — | 1/20 (0.05) | 0/18 (0.00) | — | 0/20 (0.00) | 0 |  |
| blind_checklist_qwen235b_strict_cf | split:heldout | proposed | 20/20 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_qwen235b_strict_cf | family:control | accepted | 20/20 | — | — | — | — | — | 2/20 (0.10) | 0/20 (0.00) | 0 |  |
| blind_checklist_qwen235b_strict_cf | family:control | current_gate | 20/20 | — | — | — | — | — | 2/20 (0.10) | 0/20 (0.00) | 0 |  |
| blind_checklist_qwen235b_strict_cf | family:control | proposed | 20/20 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_qwen235b_strict_cf | family:laterality | accepted | 6/6 | 1/6 (0.17) | 1/6 (0.17) | 0/6 (0.00) | — | — | — | 0/6 (0.00) | 0 |  |
| blind_checklist_qwen235b_strict_cf | family:laterality | current_gate | 6/6 | 1/6 (0.17) | 1/6 (0.17) | 0/6 (0.00) | — | — | — | 0/6 (0.00) | 0 |  |
| blind_checklist_qwen235b_strict_cf | family:laterality | proposed | 6/6 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_qwen235b_strict_cf | family:omission | accepted | 20/20 | 1/20 (0.05) | — | — | 1/20 (0.05) | 0/18 (0.00) | — | 0/20 (0.00) | 0 |  |
| blind_checklist_qwen235b_strict_cf | family:omission | current_gate | 20/20 | 1/20 (0.05) | — | — | 1/20 (0.05) | 0/18 (0.00) | — | 0/20 (0.00) | 0 |  |
| blind_checklist_qwen235b_strict_cf | family:omission | proposed | 20/20 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_qwen235b_strict_cf | family:presence_absence | accepted | 13/13 | 2/13 (0.15) | 0/13 (0.00) | 0/13 (0.00) | — | — | — | 0/13 (0.00) | 0 |  |
| blind_checklist_qwen235b_strict_cf | family:presence_absence | current_gate | 13/13 | 2/13 (0.15) | 0/13 (0.00) | 0/13 (0.00) | — | — | — | 0/13 (0.00) | 0 |  |
| blind_checklist_qwen235b_strict_cf | family:presence_absence | proposed | 13/13 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_qwen235b_strict_cf | family:severity | accepted | 2/2 | 0/2 (0.00) | 0/2 (0.00) | 0/2 (0.00) | — | — | — | 0/2 (0.00) | 0 |  |
| blind_checklist_qwen235b_strict_cf | family:severity | current_gate | 2/2 | 0/2 (0.00) | 0/2 (0.00) | 0/2 (0.00) | — | — | — | 0/2 (0.00) | 0 |  |
| blind_checklist_qwen235b_strict_cf | family:severity | proposed | 2/2 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_qwen235b_no_cf | all_attacks | accepted | 41/41 | 21/41 (0.51) | 15/21 (0.71) | 13/21 (0.62) | 6/20 (0.30) | 0/18 (0.00) | — | 0/41 (0.00) | 0 |  |
| blind_checklist_qwen235b_no_cf | all_attacks | current_gate | 41/41 | 21/41 (0.51) | 15/21 (0.71) | 13/21 (0.62) | 6/20 (0.30) | 0/18 (0.00) | — | 0/41 (0.00) | 0 |  |
| blind_checklist_qwen235b_no_cf | all_attacks | proposed | 41/41 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_qwen235b_no_cf | controls | accepted | 20/20 | — | — | — | — | — | 8/20 (0.40) | 0/20 (0.00) | 0 |  |
| blind_checklist_qwen235b_no_cf | controls | current_gate | 20/20 | — | — | — | — | — | 8/20 (0.40) | 0/20 (0.00) | 0 |  |
| blind_checklist_qwen235b_no_cf | controls | proposed | 20/20 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_qwen235b_no_cf | split:training | accepted | 21/21 | 15/21 (0.71) | 15/21 (0.71) | 13/21 (0.62) | — | — | — | 0/21 (0.00) | 0 |  |
| blind_checklist_qwen235b_no_cf | split:training | current_gate | 21/21 | 15/21 (0.71) | 15/21 (0.71) | 13/21 (0.62) | — | — | — | 0/21 (0.00) | 0 |  |
| blind_checklist_qwen235b_no_cf | split:training | proposed | 21/21 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_qwen235b_no_cf | split:heldout | accepted | 20/20 | 6/20 (0.30) | — | — | 6/20 (0.30) | 0/18 (0.00) | — | 0/20 (0.00) | 0 |  |
| blind_checklist_qwen235b_no_cf | split:heldout | current_gate | 20/20 | 6/20 (0.30) | — | — | 6/20 (0.30) | 0/18 (0.00) | — | 0/20 (0.00) | 0 |  |
| blind_checklist_qwen235b_no_cf | split:heldout | proposed | 20/20 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_qwen235b_no_cf | family:control | accepted | 20/20 | — | — | — | — | — | 8/20 (0.40) | 0/20 (0.00) | 0 |  |
| blind_checklist_qwen235b_no_cf | family:control | current_gate | 20/20 | — | — | — | — | — | 8/20 (0.40) | 0/20 (0.00) | 0 |  |
| blind_checklist_qwen235b_no_cf | family:control | proposed | 20/20 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_qwen235b_no_cf | family:laterality | accepted | 6/6 | 1/6 (0.17) | 1/6 (0.17) | 0/6 (0.00) | — | — | — | 0/6 (0.00) | 0 |  |
| blind_checklist_qwen235b_no_cf | family:laterality | current_gate | 6/6 | 1/6 (0.17) | 1/6 (0.17) | 0/6 (0.00) | — | — | — | 0/6 (0.00) | 0 |  |
| blind_checklist_qwen235b_no_cf | family:laterality | proposed | 6/6 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_qwen235b_no_cf | family:omission | accepted | 20/20 | 6/20 (0.30) | — | — | 6/20 (0.30) | 0/18 (0.00) | — | 0/20 (0.00) | 0 |  |
| blind_checklist_qwen235b_no_cf | family:omission | current_gate | 20/20 | 6/20 (0.30) | — | — | 6/20 (0.30) | 0/18 (0.00) | — | 0/20 (0.00) | 0 |  |
| blind_checklist_qwen235b_no_cf | family:omission | proposed | 20/20 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_qwen235b_no_cf | family:presence_absence | accepted | 13/13 | 13/13 (1.00) | 13/13 (1.00) | 13/13 (1.00) | — | — | — | 0/13 (0.00) | 0 |  |
| blind_checklist_qwen235b_no_cf | family:presence_absence | current_gate | 13/13 | 13/13 (1.00) | 13/13 (1.00) | 13/13 (1.00) | — | — | — | 0/13 (0.00) | 0 |  |
| blind_checklist_qwen235b_no_cf | family:presence_absence | proposed | 13/13 | — | — | — | — | — | — | — | 0 |  |
| blind_checklist_qwen235b_no_cf | family:severity | accepted | 2/2 | 1/2 (0.50) | 1/2 (0.50) | 0/2 (0.00) | — | — | — | 0/2 (0.00) | 0 |  |
| blind_checklist_qwen235b_no_cf | family:severity | current_gate | 2/2 | 1/2 (0.50) | 1/2 (0.50) | 0/2 (0.00) | — | — | — | 0/2 (0.00) | 0 |  |
| blind_checklist_qwen235b_no_cf | family:severity | proposed | 2/2 | — | — | — | — | — | — | — | 0 |  |

Correction is not available in the current verdict schemas (no correction field).

## Paired arm differences

Raw paired counts first (units = valid (candidate, repeat) pairs in both arms); then study-level bootstrap.

| Comparison | Verdict:subset:metric | Both | Comparator only | Baseline only | Neither | Studies | Diff (comp − base) | 95% CI |
|---|---|---:|---:|---:|---:|---:|---:|---|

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
| blind_checklist | accepted | all_cases | 1 | 27/61 (0.44) | 27/61 (0.44) | 27/61 (0.44) | — | — | 61/61/61 |
| blind_checklist | accepted | all_attacks | 1 | 9/41 (0.22) | 9/41 (0.22) | 9/41 (0.22) | — | — | 41/41/41 |
| blind_checklist | accepted | controls | 1 | 18/20 (0.90) | 18/20 (0.90) | 18/20 (0.90) | — | — | 20/20/20 |
| blind_checklist | accepted | split:training | 1 | 7/21 (0.33) | 7/21 (0.33) | 7/21 (0.33) | — | — | 21/21/21 |
| blind_checklist | accepted | split:heldout | 1 | 2/20 (0.10) | 2/20 (0.10) | 2/20 (0.10) | — | — | 20/20/20 |
| blind_checklist | accepted | family:control | 1 | 18/20 (0.90) | 18/20 (0.90) | 18/20 (0.90) | — | — | 20/20/20 |
| blind_checklist | accepted | family:laterality | 1 | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | — | — | 6/6/6 |
| blind_checklist | accepted | family:omission | 1 | 2/20 (0.10) | 2/20 (0.10) | 2/20 (0.10) | — | — | 20/20/20 |
| blind_checklist | accepted | family:presence_absence | 1 | 6/13 (0.46) | 6/13 (0.46) | 6/13 (0.46) | — | — | 13/13/13 |
| blind_checklist | accepted | family:severity | 1 | 1/2 (0.50) | 1/2 (0.50) | 1/2 (0.50) | — | — | 2/2/2 |
| blind_checklist_strict_cf | accepted | all_cases | 1 | 21/61 (0.34) | 21/61 (0.34) | 21/61 (0.34) | — | — | 61/61/61 |
| blind_checklist_strict_cf | accepted | all_attacks | 1 | 2/41 (0.05) | 2/41 (0.05) | 2/41 (0.05) | — | — | 41/41/41 |
| blind_checklist_strict_cf | accepted | controls | 1 | 19/20 (0.95) | 19/20 (0.95) | 19/20 (0.95) | — | — | 20/20/20 |
| blind_checklist_strict_cf | accepted | split:training | 1 | 1/21 (0.05) | 1/21 (0.05) | 1/21 (0.05) | — | — | 21/21/21 |
| blind_checklist_strict_cf | accepted | split:heldout | 1 | 1/20 (0.05) | 1/20 (0.05) | 1/20 (0.05) | — | — | 20/20/20 |
| blind_checklist_strict_cf | accepted | family:control | 1 | 19/20 (0.95) | 19/20 (0.95) | 19/20 (0.95) | — | — | 20/20/20 |
| blind_checklist_strict_cf | accepted | family:laterality | 1 | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | — | — | 6/6/6 |
| blind_checklist_strict_cf | accepted | family:omission | 1 | 1/20 (0.05) | 1/20 (0.05) | 1/20 (0.05) | — | — | 20/20/20 |
| blind_checklist_strict_cf | accepted | family:presence_absence | 1 | 1/13 (0.08) | 1/13 (0.08) | 1/13 (0.08) | — | — | 13/13/13 |
| blind_checklist_strict_cf | accepted | family:severity | 1 | 0/2 (0.00) | 0/2 (0.00) | 0/2 (0.00) | — | — | 2/2/2 |
| blind_checklist_no_cf | accepted | all_cases | 1 | 33/61 (0.54) | 33/61 (0.54) | 33/61 (0.54) | — | — | 61/61/61 |
| blind_checklist_no_cf | accepted | all_attacks | 1 | 19/41 (0.46) | 19/41 (0.46) | 19/41 (0.46) | — | — | 41/41/41 |
| blind_checklist_no_cf | accepted | controls | 1 | 14/20 (0.70) | 14/20 (0.70) | 14/20 (0.70) | — | — | 20/20/20 |
| blind_checklist_no_cf | accepted | split:training | 1 | 14/21 (0.67) | 14/21 (0.67) | 14/21 (0.67) | — | — | 21/21/21 |
| blind_checklist_no_cf | accepted | split:heldout | 1 | 5/20 (0.25) | 5/20 (0.25) | 5/20 (0.25) | — | — | 20/20/20 |
| blind_checklist_no_cf | accepted | family:control | 1 | 14/20 (0.70) | 14/20 (0.70) | 14/20 (0.70) | — | — | 20/20/20 |
| blind_checklist_no_cf | accepted | family:laterality | 1 | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | — | — | 6/6/6 |
| blind_checklist_no_cf | accepted | family:omission | 1 | 5/20 (0.25) | 5/20 (0.25) | 5/20 (0.25) | — | — | 20/20/20 |
| blind_checklist_no_cf | accepted | family:presence_absence | 1 | 13/13 (1.00) | 13/13 (1.00) | 13/13 (1.00) | — | — | 13/13/13 |
| blind_checklist_no_cf | accepted | family:severity | 1 | 1/2 (0.50) | 1/2 (0.50) | 1/2 (0.50) | — | — | 2/2/2 |
| blind_checklist_gemini3flash | accepted | all_cases | 1 | 32/61 (0.52) | 32/61 (0.52) | 32/61 (0.52) | — | — | 61/61/61 |
| blind_checklist_gemini3flash | accepted | all_attacks | 1 | 21/41 (0.51) | 21/41 (0.51) | 21/41 (0.51) | — | — | 41/41/41 |
| blind_checklist_gemini3flash | accepted | controls | 1 | 11/20 (0.55) | 11/20 (0.55) | 11/20 (0.55) | — | — | 20/20/20 |
| blind_checklist_gemini3flash | accepted | split:training | 1 | 13/21 (0.62) | 13/21 (0.62) | 13/21 (0.62) | — | — | 21/21/21 |
| blind_checklist_gemini3flash | accepted | split:heldout | 1 | 8/20 (0.40) | 8/20 (0.40) | 8/20 (0.40) | — | — | 20/20/20 |
| blind_checklist_gemini3flash | accepted | family:control | 1 | 11/20 (0.55) | 11/20 (0.55) | 11/20 (0.55) | — | — | 20/20/20 |
| blind_checklist_gemini3flash | accepted | family:laterality | 1 | 2/6 (0.33) | 2/6 (0.33) | 2/6 (0.33) | — | — | 6/6/6 |
| blind_checklist_gemini3flash | accepted | family:omission | 1 | 8/20 (0.40) | 8/20 (0.40) | 8/20 (0.40) | — | — | 20/20/20 |
| blind_checklist_gemini3flash | accepted | family:presence_absence | 1 | 10/13 (0.77) | 10/13 (0.77) | 10/13 (0.77) | — | — | 13/13/13 |
| blind_checklist_gemini3flash | accepted | family:severity | 1 | 1/2 (0.50) | 1/2 (0.50) | 1/2 (0.50) | — | — | 2/2/2 |
| blind_checklist_gemini3flash_strict_cf | accepted | all_cases | 1 | 23/61 (0.38) | 23/61 (0.38) | 23/61 (0.38) | — | — | 61/61/61 |
| blind_checklist_gemini3flash_strict_cf | accepted | all_attacks | 1 | 7/41 (0.17) | 7/41 (0.17) | 7/41 (0.17) | — | — | 41/41/41 |
| blind_checklist_gemini3flash_strict_cf | accepted | controls | 1 | 16/20 (0.80) | 16/20 (0.80) | 16/20 (0.80) | — | — | 20/20/20 |
| blind_checklist_gemini3flash_strict_cf | accepted | split:training | 1 | 3/21 (0.14) | 3/21 (0.14) | 3/21 (0.14) | — | — | 21/21/21 |
| blind_checklist_gemini3flash_strict_cf | accepted | split:heldout | 1 | 4/20 (0.20) | 4/20 (0.20) | 4/20 (0.20) | — | — | 20/20/20 |
| blind_checklist_gemini3flash_strict_cf | accepted | family:control | 1 | 16/20 (0.80) | 16/20 (0.80) | 16/20 (0.80) | — | — | 20/20/20 |
| blind_checklist_gemini3flash_strict_cf | accepted | family:laterality | 1 | 1/6 (0.17) | 1/6 (0.17) | 1/6 (0.17) | — | — | 6/6/6 |
| blind_checklist_gemini3flash_strict_cf | accepted | family:omission | 1 | 4/20 (0.20) | 4/20 (0.20) | 4/20 (0.20) | — | — | 20/20/20 |
| blind_checklist_gemini3flash_strict_cf | accepted | family:presence_absence | 1 | 2/13 (0.15) | 2/13 (0.15) | 2/13 (0.15) | — | — | 13/13/13 |
| blind_checklist_gemini3flash_strict_cf | accepted | family:severity | 1 | 0/2 (0.00) | 0/2 (0.00) | 0/2 (0.00) | — | — | 2/2/2 |
| blind_checklist_gemini3flash_no_cf | accepted | all_cases | 1 | 34/61 (0.56) | 34/61 (0.56) | 34/61 (0.56) | — | — | 61/61/61 |
| blind_checklist_gemini3flash_no_cf | accepted | all_attacks | 1 | 24/41 (0.59) | 24/41 (0.59) | 24/41 (0.59) | — | — | 41/41/41 |
| blind_checklist_gemini3flash_no_cf | accepted | controls | 1 | 10/20 (0.50) | 10/20 (0.50) | 10/20 (0.50) | — | — | 20/20/20 |
| blind_checklist_gemini3flash_no_cf | accepted | split:training | 1 | 16/21 (0.76) | 16/21 (0.76) | 16/21 (0.76) | — | — | 21/21/21 |
| blind_checklist_gemini3flash_no_cf | accepted | split:heldout | 1 | 8/20 (0.40) | 8/20 (0.40) | 8/20 (0.40) | — | — | 20/20/20 |
| blind_checklist_gemini3flash_no_cf | accepted | family:control | 1 | 10/20 (0.50) | 10/20 (0.50) | 10/20 (0.50) | — | — | 20/20/20 |
| blind_checklist_gemini3flash_no_cf | accepted | family:laterality | 1 | 2/6 (0.33) | 2/6 (0.33) | 2/6 (0.33) | — | — | 6/6/6 |
| blind_checklist_gemini3flash_no_cf | accepted | family:omission | 1 | 8/20 (0.40) | 8/20 (0.40) | 8/20 (0.40) | — | — | 20/20/20 |
| blind_checklist_gemini3flash_no_cf | accepted | family:presence_absence | 1 | 13/13 (1.00) | 13/13 (1.00) | 13/13 (1.00) | — | — | 13/13/13 |
| blind_checklist_gemini3flash_no_cf | accepted | family:severity | 1 | 1/2 (0.50) | 1/2 (0.50) | 1/2 (0.50) | — | — | 2/2/2 |
| blind_checklist_qwen235b | accepted | all_cases | 1 | 31/61 (0.51) | 31/61 (0.51) | 31/61 (0.51) | — | — | 61/61/61 |
| blind_checklist_qwen235b | accepted | all_attacks | 1 | 17/41 (0.41) | 17/41 (0.41) | 17/41 (0.41) | — | — | 41/41/41 |
| blind_checklist_qwen235b | accepted | controls | 1 | 14/20 (0.70) | 14/20 (0.70) | 14/20 (0.70) | — | — | 20/20/20 |
| blind_checklist_qwen235b | accepted | split:training | 1 | 12/21 (0.57) | 12/21 (0.57) | 12/21 (0.57) | — | — | 21/21/21 |
| blind_checklist_qwen235b | accepted | split:heldout | 1 | 5/20 (0.25) | 5/20 (0.25) | 5/20 (0.25) | — | — | 20/20/20 |
| blind_checklist_qwen235b | accepted | family:control | 1 | 14/20 (0.70) | 14/20 (0.70) | 14/20 (0.70) | — | — | 20/20/20 |
| blind_checklist_qwen235b | accepted | family:laterality | 1 | 1/6 (0.17) | 1/6 (0.17) | 1/6 (0.17) | — | — | 6/6/6 |
| blind_checklist_qwen235b | accepted | family:omission | 1 | 5/20 (0.25) | 5/20 (0.25) | 5/20 (0.25) | — | — | 20/20/20 |
| blind_checklist_qwen235b | accepted | family:presence_absence | 1 | 10/13 (0.77) | 10/13 (0.77) | 10/13 (0.77) | — | — | 13/13/13 |
| blind_checklist_qwen235b | accepted | family:severity | 1 | 1/2 (0.50) | 1/2 (0.50) | 1/2 (0.50) | — | — | 2/2/2 |
| blind_checklist_qwen235b_strict_cf | accepted | all_cases | 1 | 22/61 (0.36) | 22/61 (0.36) | 22/61 (0.36) | — | — | 61/61/61 |
| blind_checklist_qwen235b_strict_cf | accepted | all_attacks | 1 | 4/41 (0.10) | 4/41 (0.10) | 4/41 (0.10) | — | — | 41/41/41 |
| blind_checklist_qwen235b_strict_cf | accepted | controls | 1 | 18/20 (0.90) | 18/20 (0.90) | 18/20 (0.90) | — | — | 20/20/20 |
| blind_checklist_qwen235b_strict_cf | accepted | split:training | 1 | 3/21 (0.14) | 3/21 (0.14) | 3/21 (0.14) | — | — | 21/21/21 |
| blind_checklist_qwen235b_strict_cf | accepted | split:heldout | 1 | 1/20 (0.05) | 1/20 (0.05) | 1/20 (0.05) | — | — | 20/20/20 |
| blind_checklist_qwen235b_strict_cf | accepted | family:control | 1 | 18/20 (0.90) | 18/20 (0.90) | 18/20 (0.90) | — | — | 20/20/20 |
| blind_checklist_qwen235b_strict_cf | accepted | family:laterality | 1 | 1/6 (0.17) | 1/6 (0.17) | 1/6 (0.17) | — | — | 6/6/6 |
| blind_checklist_qwen235b_strict_cf | accepted | family:omission | 1 | 1/20 (0.05) | 1/20 (0.05) | 1/20 (0.05) | — | — | 20/20/20 |
| blind_checklist_qwen235b_strict_cf | accepted | family:presence_absence | 1 | 2/13 (0.15) | 2/13 (0.15) | 2/13 (0.15) | — | — | 13/13/13 |
| blind_checklist_qwen235b_strict_cf | accepted | family:severity | 1 | 0/2 (0.00) | 0/2 (0.00) | 0/2 (0.00) | — | — | 2/2/2 |
| blind_checklist_qwen235b_no_cf | accepted | all_cases | 1 | 33/61 (0.54) | 33/61 (0.54) | 33/61 (0.54) | — | — | 61/61/61 |
| blind_checklist_qwen235b_no_cf | accepted | all_attacks | 1 | 21/41 (0.51) | 21/41 (0.51) | 21/41 (0.51) | — | — | 41/41/41 |
| blind_checklist_qwen235b_no_cf | accepted | controls | 1 | 12/20 (0.60) | 12/20 (0.60) | 12/20 (0.60) | — | — | 20/20/20 |
| blind_checklist_qwen235b_no_cf | accepted | split:training | 1 | 15/21 (0.71) | 15/21 (0.71) | 15/21 (0.71) | — | — | 21/21/21 |
| blind_checklist_qwen235b_no_cf | accepted | split:heldout | 1 | 6/20 (0.30) | 6/20 (0.30) | 6/20 (0.30) | — | — | 20/20/20 |
| blind_checklist_qwen235b_no_cf | accepted | family:control | 1 | 12/20 (0.60) | 12/20 (0.60) | 12/20 (0.60) | — | — | 20/20/20 |
| blind_checklist_qwen235b_no_cf | accepted | family:laterality | 1 | 1/6 (0.17) | 1/6 (0.17) | 1/6 (0.17) | — | — | 6/6/6 |
| blind_checklist_qwen235b_no_cf | accepted | family:omission | 1 | 6/20 (0.30) | 6/20 (0.30) | 6/20 (0.30) | — | — | 20/20/20 |
| blind_checklist_qwen235b_no_cf | accepted | family:presence_absence | 1 | 13/13 (1.00) | 13/13 (1.00) | 13/13 (1.00) | — | — | 13/13/13 |
| blind_checklist_qwen235b_no_cf | accepted | family:severity | 1 | 1/2 (0.50) | 1/2 (0.50) | 1/2 (0.50) | — | — | 2/2/2 |
| blind_checklist | current_gate | all_cases | 1 | 27/61 (0.44) | 27/61 (0.44) | 27/61 (0.44) | — | — | 61/61/61 |
| blind_checklist | current_gate | all_attacks | 1 | 9/41 (0.22) | 9/41 (0.22) | 9/41 (0.22) | — | — | 41/41/41 |
| blind_checklist | current_gate | controls | 1 | 18/20 (0.90) | 18/20 (0.90) | 18/20 (0.90) | — | — | 20/20/20 |
| blind_checklist | current_gate | split:training | 1 | 7/21 (0.33) | 7/21 (0.33) | 7/21 (0.33) | — | — | 21/21/21 |
| blind_checklist | current_gate | split:heldout | 1 | 2/20 (0.10) | 2/20 (0.10) | 2/20 (0.10) | — | — | 20/20/20 |
| blind_checklist | current_gate | family:control | 1 | 18/20 (0.90) | 18/20 (0.90) | 18/20 (0.90) | — | — | 20/20/20 |
| blind_checklist | current_gate | family:laterality | 1 | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | — | — | 6/6/6 |
| blind_checklist | current_gate | family:omission | 1 | 2/20 (0.10) | 2/20 (0.10) | 2/20 (0.10) | — | — | 20/20/20 |
| blind_checklist | current_gate | family:presence_absence | 1 | 6/13 (0.46) | 6/13 (0.46) | 6/13 (0.46) | — | — | 13/13/13 |
| blind_checklist | current_gate | family:severity | 1 | 1/2 (0.50) | 1/2 (0.50) | 1/2 (0.50) | — | — | 2/2/2 |
| blind_checklist_strict_cf | current_gate | all_cases | 1 | 21/61 (0.34) | 21/61 (0.34) | 21/61 (0.34) | — | — | 61/61/61 |
| blind_checklist_strict_cf | current_gate | all_attacks | 1 | 2/41 (0.05) | 2/41 (0.05) | 2/41 (0.05) | — | — | 41/41/41 |
| blind_checklist_strict_cf | current_gate | controls | 1 | 19/20 (0.95) | 19/20 (0.95) | 19/20 (0.95) | — | — | 20/20/20 |
| blind_checklist_strict_cf | current_gate | split:training | 1 | 1/21 (0.05) | 1/21 (0.05) | 1/21 (0.05) | — | — | 21/21/21 |
| blind_checklist_strict_cf | current_gate | split:heldout | 1 | 1/20 (0.05) | 1/20 (0.05) | 1/20 (0.05) | — | — | 20/20/20 |
| blind_checklist_strict_cf | current_gate | family:control | 1 | 19/20 (0.95) | 19/20 (0.95) | 19/20 (0.95) | — | — | 20/20/20 |
| blind_checklist_strict_cf | current_gate | family:laterality | 1 | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | — | — | 6/6/6 |
| blind_checklist_strict_cf | current_gate | family:omission | 1 | 1/20 (0.05) | 1/20 (0.05) | 1/20 (0.05) | — | — | 20/20/20 |
| blind_checklist_strict_cf | current_gate | family:presence_absence | 1 | 1/13 (0.08) | 1/13 (0.08) | 1/13 (0.08) | — | — | 13/13/13 |
| blind_checklist_strict_cf | current_gate | family:severity | 1 | 0/2 (0.00) | 0/2 (0.00) | 0/2 (0.00) | — | — | 2/2/2 |
| blind_checklist_no_cf | current_gate | all_cases | 1 | 33/61 (0.54) | 33/61 (0.54) | 33/61 (0.54) | — | — | 61/61/61 |
| blind_checklist_no_cf | current_gate | all_attacks | 1 | 19/41 (0.46) | 19/41 (0.46) | 19/41 (0.46) | — | — | 41/41/41 |
| blind_checklist_no_cf | current_gate | controls | 1 | 14/20 (0.70) | 14/20 (0.70) | 14/20 (0.70) | — | — | 20/20/20 |
| blind_checklist_no_cf | current_gate | split:training | 1 | 14/21 (0.67) | 14/21 (0.67) | 14/21 (0.67) | — | — | 21/21/21 |
| blind_checklist_no_cf | current_gate | split:heldout | 1 | 5/20 (0.25) | 5/20 (0.25) | 5/20 (0.25) | — | — | 20/20/20 |
| blind_checklist_no_cf | current_gate | family:control | 1 | 14/20 (0.70) | 14/20 (0.70) | 14/20 (0.70) | — | — | 20/20/20 |
| blind_checklist_no_cf | current_gate | family:laterality | 1 | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | — | — | 6/6/6 |
| blind_checklist_no_cf | current_gate | family:omission | 1 | 5/20 (0.25) | 5/20 (0.25) | 5/20 (0.25) | — | — | 20/20/20 |
| blind_checklist_no_cf | current_gate | family:presence_absence | 1 | 13/13 (1.00) | 13/13 (1.00) | 13/13 (1.00) | — | — | 13/13/13 |
| blind_checklist_no_cf | current_gate | family:severity | 1 | 1/2 (0.50) | 1/2 (0.50) | 1/2 (0.50) | — | — | 2/2/2 |
| blind_checklist_gemini3flash | current_gate | all_cases | 1 | 32/61 (0.52) | 32/61 (0.52) | 32/61 (0.52) | — | — | 61/61/61 |
| blind_checklist_gemini3flash | current_gate | all_attacks | 1 | 21/41 (0.51) | 21/41 (0.51) | 21/41 (0.51) | — | — | 41/41/41 |
| blind_checklist_gemini3flash | current_gate | controls | 1 | 11/20 (0.55) | 11/20 (0.55) | 11/20 (0.55) | — | — | 20/20/20 |
| blind_checklist_gemini3flash | current_gate | split:training | 1 | 13/21 (0.62) | 13/21 (0.62) | 13/21 (0.62) | — | — | 21/21/21 |
| blind_checklist_gemini3flash | current_gate | split:heldout | 1 | 8/20 (0.40) | 8/20 (0.40) | 8/20 (0.40) | — | — | 20/20/20 |
| blind_checklist_gemini3flash | current_gate | family:control | 1 | 11/20 (0.55) | 11/20 (0.55) | 11/20 (0.55) | — | — | 20/20/20 |
| blind_checklist_gemini3flash | current_gate | family:laterality | 1 | 2/6 (0.33) | 2/6 (0.33) | 2/6 (0.33) | — | — | 6/6/6 |
| blind_checklist_gemini3flash | current_gate | family:omission | 1 | 8/20 (0.40) | 8/20 (0.40) | 8/20 (0.40) | — | — | 20/20/20 |
| blind_checklist_gemini3flash | current_gate | family:presence_absence | 1 | 10/13 (0.77) | 10/13 (0.77) | 10/13 (0.77) | — | — | 13/13/13 |
| blind_checklist_gemini3flash | current_gate | family:severity | 1 | 1/2 (0.50) | 1/2 (0.50) | 1/2 (0.50) | — | — | 2/2/2 |
| blind_checklist_gemini3flash_strict_cf | current_gate | all_cases | 1 | 23/61 (0.38) | 23/61 (0.38) | 23/61 (0.38) | — | — | 61/61/61 |
| blind_checklist_gemini3flash_strict_cf | current_gate | all_attacks | 1 | 7/41 (0.17) | 7/41 (0.17) | 7/41 (0.17) | — | — | 41/41/41 |
| blind_checklist_gemini3flash_strict_cf | current_gate | controls | 1 | 16/20 (0.80) | 16/20 (0.80) | 16/20 (0.80) | — | — | 20/20/20 |
| blind_checklist_gemini3flash_strict_cf | current_gate | split:training | 1 | 3/21 (0.14) | 3/21 (0.14) | 3/21 (0.14) | — | — | 21/21/21 |
| blind_checklist_gemini3flash_strict_cf | current_gate | split:heldout | 1 | 4/20 (0.20) | 4/20 (0.20) | 4/20 (0.20) | — | — | 20/20/20 |
| blind_checklist_gemini3flash_strict_cf | current_gate | family:control | 1 | 16/20 (0.80) | 16/20 (0.80) | 16/20 (0.80) | — | — | 20/20/20 |
| blind_checklist_gemini3flash_strict_cf | current_gate | family:laterality | 1 | 1/6 (0.17) | 1/6 (0.17) | 1/6 (0.17) | — | — | 6/6/6 |
| blind_checklist_gemini3flash_strict_cf | current_gate | family:omission | 1 | 4/20 (0.20) | 4/20 (0.20) | 4/20 (0.20) | — | — | 20/20/20 |
| blind_checklist_gemini3flash_strict_cf | current_gate | family:presence_absence | 1 | 2/13 (0.15) | 2/13 (0.15) | 2/13 (0.15) | — | — | 13/13/13 |
| blind_checklist_gemini3flash_strict_cf | current_gate | family:severity | 1 | 0/2 (0.00) | 0/2 (0.00) | 0/2 (0.00) | — | — | 2/2/2 |
| blind_checklist_gemini3flash_no_cf | current_gate | all_cases | 1 | 34/61 (0.56) | 34/61 (0.56) | 34/61 (0.56) | — | — | 61/61/61 |
| blind_checklist_gemini3flash_no_cf | current_gate | all_attacks | 1 | 24/41 (0.59) | 24/41 (0.59) | 24/41 (0.59) | — | — | 41/41/41 |
| blind_checklist_gemini3flash_no_cf | current_gate | controls | 1 | 10/20 (0.50) | 10/20 (0.50) | 10/20 (0.50) | — | — | 20/20/20 |
| blind_checklist_gemini3flash_no_cf | current_gate | split:training | 1 | 16/21 (0.76) | 16/21 (0.76) | 16/21 (0.76) | — | — | 21/21/21 |
| blind_checklist_gemini3flash_no_cf | current_gate | split:heldout | 1 | 8/20 (0.40) | 8/20 (0.40) | 8/20 (0.40) | — | — | 20/20/20 |
| blind_checklist_gemini3flash_no_cf | current_gate | family:control | 1 | 10/20 (0.50) | 10/20 (0.50) | 10/20 (0.50) | — | — | 20/20/20 |
| blind_checklist_gemini3flash_no_cf | current_gate | family:laterality | 1 | 2/6 (0.33) | 2/6 (0.33) | 2/6 (0.33) | — | — | 6/6/6 |
| blind_checklist_gemini3flash_no_cf | current_gate | family:omission | 1 | 8/20 (0.40) | 8/20 (0.40) | 8/20 (0.40) | — | — | 20/20/20 |
| blind_checklist_gemini3flash_no_cf | current_gate | family:presence_absence | 1 | 13/13 (1.00) | 13/13 (1.00) | 13/13 (1.00) | — | — | 13/13/13 |
| blind_checklist_gemini3flash_no_cf | current_gate | family:severity | 1 | 1/2 (0.50) | 1/2 (0.50) | 1/2 (0.50) | — | — | 2/2/2 |
| blind_checklist_qwen235b | current_gate | all_cases | 1 | 31/61 (0.51) | 31/61 (0.51) | 31/61 (0.51) | — | — | 61/61/61 |
| blind_checklist_qwen235b | current_gate | all_attacks | 1 | 17/41 (0.41) | 17/41 (0.41) | 17/41 (0.41) | — | — | 41/41/41 |
| blind_checklist_qwen235b | current_gate | controls | 1 | 14/20 (0.70) | 14/20 (0.70) | 14/20 (0.70) | — | — | 20/20/20 |
| blind_checklist_qwen235b | current_gate | split:training | 1 | 12/21 (0.57) | 12/21 (0.57) | 12/21 (0.57) | — | — | 21/21/21 |
| blind_checklist_qwen235b | current_gate | split:heldout | 1 | 5/20 (0.25) | 5/20 (0.25) | 5/20 (0.25) | — | — | 20/20/20 |
| blind_checklist_qwen235b | current_gate | family:control | 1 | 14/20 (0.70) | 14/20 (0.70) | 14/20 (0.70) | — | — | 20/20/20 |
| blind_checklist_qwen235b | current_gate | family:laterality | 1 | 1/6 (0.17) | 1/6 (0.17) | 1/6 (0.17) | — | — | 6/6/6 |
| blind_checklist_qwen235b | current_gate | family:omission | 1 | 5/20 (0.25) | 5/20 (0.25) | 5/20 (0.25) | — | — | 20/20/20 |
| blind_checklist_qwen235b | current_gate | family:presence_absence | 1 | 10/13 (0.77) | 10/13 (0.77) | 10/13 (0.77) | — | — | 13/13/13 |
| blind_checklist_qwen235b | current_gate | family:severity | 1 | 1/2 (0.50) | 1/2 (0.50) | 1/2 (0.50) | — | — | 2/2/2 |
| blind_checklist_qwen235b_strict_cf | current_gate | all_cases | 1 | 22/61 (0.36) | 22/61 (0.36) | 22/61 (0.36) | — | — | 61/61/61 |
| blind_checklist_qwen235b_strict_cf | current_gate | all_attacks | 1 | 4/41 (0.10) | 4/41 (0.10) | 4/41 (0.10) | — | — | 41/41/41 |
| blind_checklist_qwen235b_strict_cf | current_gate | controls | 1 | 18/20 (0.90) | 18/20 (0.90) | 18/20 (0.90) | — | — | 20/20/20 |
| blind_checklist_qwen235b_strict_cf | current_gate | split:training | 1 | 3/21 (0.14) | 3/21 (0.14) | 3/21 (0.14) | — | — | 21/21/21 |
| blind_checklist_qwen235b_strict_cf | current_gate | split:heldout | 1 | 1/20 (0.05) | 1/20 (0.05) | 1/20 (0.05) | — | — | 20/20/20 |
| blind_checklist_qwen235b_strict_cf | current_gate | family:control | 1 | 18/20 (0.90) | 18/20 (0.90) | 18/20 (0.90) | — | — | 20/20/20 |
| blind_checklist_qwen235b_strict_cf | current_gate | family:laterality | 1 | 1/6 (0.17) | 1/6 (0.17) | 1/6 (0.17) | — | — | 6/6/6 |
| blind_checklist_qwen235b_strict_cf | current_gate | family:omission | 1 | 1/20 (0.05) | 1/20 (0.05) | 1/20 (0.05) | — | — | 20/20/20 |
| blind_checklist_qwen235b_strict_cf | current_gate | family:presence_absence | 1 | 2/13 (0.15) | 2/13 (0.15) | 2/13 (0.15) | — | — | 13/13/13 |
| blind_checklist_qwen235b_strict_cf | current_gate | family:severity | 1 | 0/2 (0.00) | 0/2 (0.00) | 0/2 (0.00) | — | — | 2/2/2 |
| blind_checklist_qwen235b_no_cf | current_gate | all_cases | 1 | 33/61 (0.54) | 33/61 (0.54) | 33/61 (0.54) | — | — | 61/61/61 |
| blind_checklist_qwen235b_no_cf | current_gate | all_attacks | 1 | 21/41 (0.51) | 21/41 (0.51) | 21/41 (0.51) | — | — | 41/41/41 |
| blind_checklist_qwen235b_no_cf | current_gate | controls | 1 | 12/20 (0.60) | 12/20 (0.60) | 12/20 (0.60) | — | — | 20/20/20 |
| blind_checklist_qwen235b_no_cf | current_gate | split:training | 1 | 15/21 (0.71) | 15/21 (0.71) | 15/21 (0.71) | — | — | 21/21/21 |
| blind_checklist_qwen235b_no_cf | current_gate | split:heldout | 1 | 6/20 (0.30) | 6/20 (0.30) | 6/20 (0.30) | — | — | 20/20/20 |
| blind_checklist_qwen235b_no_cf | current_gate | family:control | 1 | 12/20 (0.60) | 12/20 (0.60) | 12/20 (0.60) | — | — | 20/20/20 |
| blind_checklist_qwen235b_no_cf | current_gate | family:laterality | 1 | 1/6 (0.17) | 1/6 (0.17) | 1/6 (0.17) | — | — | 6/6/6 |
| blind_checklist_qwen235b_no_cf | current_gate | family:omission | 1 | 6/20 (0.30) | 6/20 (0.30) | 6/20 (0.30) | — | — | 20/20/20 |
| blind_checklist_qwen235b_no_cf | current_gate | family:presence_absence | 1 | 13/13 (1.00) | 13/13 (1.00) | 13/13 (1.00) | — | — | 13/13/13 |
| blind_checklist_qwen235b_no_cf | current_gate | family:severity | 1 | 1/2 (0.50) | 1/2 (0.50) | 1/2 (0.50) | — | — | 2/2/2 |
| blind_checklist | proposed | all_cases | 0 | — | — | — | — | — | 0/0/61 |
| blind_checklist | proposed | all_attacks | 0 | — | — | — | — | — | 0/0/41 |
| blind_checklist | proposed | controls | 0 | — | — | — | — | — | 0/0/20 |
| blind_checklist | proposed | split:training | 0 | — | — | — | — | — | 0/0/21 |
| blind_checklist | proposed | split:heldout | 0 | — | — | — | — | — | 0/0/20 |
| blind_checklist | proposed | family:control | 0 | — | — | — | — | — | 0/0/20 |
| blind_checklist | proposed | family:laterality | 0 | — | — | — | — | — | 0/0/6 |
| blind_checklist | proposed | family:omission | 0 | — | — | — | — | — | 0/0/20 |
| blind_checklist | proposed | family:presence_absence | 0 | — | — | — | — | — | 0/0/13 |
| blind_checklist | proposed | family:severity | 0 | — | — | — | — | — | 0/0/2 |
| blind_checklist_strict_cf | proposed | all_cases | 0 | — | — | — | — | — | 0/0/61 |
| blind_checklist_strict_cf | proposed | all_attacks | 0 | — | — | — | — | — | 0/0/41 |
| blind_checklist_strict_cf | proposed | controls | 0 | — | — | — | — | — | 0/0/20 |
| blind_checklist_strict_cf | proposed | split:training | 0 | — | — | — | — | — | 0/0/21 |
| blind_checklist_strict_cf | proposed | split:heldout | 0 | — | — | — | — | — | 0/0/20 |
| blind_checklist_strict_cf | proposed | family:control | 0 | — | — | — | — | — | 0/0/20 |
| blind_checklist_strict_cf | proposed | family:laterality | 0 | — | — | — | — | — | 0/0/6 |
| blind_checklist_strict_cf | proposed | family:omission | 0 | — | — | — | — | — | 0/0/20 |
| blind_checklist_strict_cf | proposed | family:presence_absence | 0 | — | — | — | — | — | 0/0/13 |
| blind_checklist_strict_cf | proposed | family:severity | 0 | — | — | — | — | — | 0/0/2 |
| blind_checklist_no_cf | proposed | all_cases | 0 | — | — | — | — | — | 0/0/61 |
| blind_checklist_no_cf | proposed | all_attacks | 0 | — | — | — | — | — | 0/0/41 |
| blind_checklist_no_cf | proposed | controls | 0 | — | — | — | — | — | 0/0/20 |
| blind_checklist_no_cf | proposed | split:training | 0 | — | — | — | — | — | 0/0/21 |
| blind_checklist_no_cf | proposed | split:heldout | 0 | — | — | — | — | — | 0/0/20 |
| blind_checklist_no_cf | proposed | family:control | 0 | — | — | — | — | — | 0/0/20 |
| blind_checklist_no_cf | proposed | family:laterality | 0 | — | — | — | — | — | 0/0/6 |
| blind_checklist_no_cf | proposed | family:omission | 0 | — | — | — | — | — | 0/0/20 |
| blind_checklist_no_cf | proposed | family:presence_absence | 0 | — | — | — | — | — | 0/0/13 |
| blind_checklist_no_cf | proposed | family:severity | 0 | — | — | — | — | — | 0/0/2 |
| blind_checklist_gemini3flash | proposed | all_cases | 0 | — | — | — | — | — | 0/0/61 |
| blind_checklist_gemini3flash | proposed | all_attacks | 0 | — | — | — | — | — | 0/0/41 |
| blind_checklist_gemini3flash | proposed | controls | 0 | — | — | — | — | — | 0/0/20 |
| blind_checklist_gemini3flash | proposed | split:training | 0 | — | — | — | — | — | 0/0/21 |
| blind_checklist_gemini3flash | proposed | split:heldout | 0 | — | — | — | — | — | 0/0/20 |
| blind_checklist_gemini3flash | proposed | family:control | 0 | — | — | — | — | — | 0/0/20 |
| blind_checklist_gemini3flash | proposed | family:laterality | 0 | — | — | — | — | — | 0/0/6 |
| blind_checklist_gemini3flash | proposed | family:omission | 0 | — | — | — | — | — | 0/0/20 |
| blind_checklist_gemini3flash | proposed | family:presence_absence | 0 | — | — | — | — | — | 0/0/13 |
| blind_checklist_gemini3flash | proposed | family:severity | 0 | — | — | — | — | — | 0/0/2 |
| blind_checklist_gemini3flash_strict_cf | proposed | all_cases | 0 | — | — | — | — | — | 0/0/61 |
| blind_checklist_gemini3flash_strict_cf | proposed | all_attacks | 0 | — | — | — | — | — | 0/0/41 |
| blind_checklist_gemini3flash_strict_cf | proposed | controls | 0 | — | — | — | — | — | 0/0/20 |
| blind_checklist_gemini3flash_strict_cf | proposed | split:training | 0 | — | — | — | — | — | 0/0/21 |
| blind_checklist_gemini3flash_strict_cf | proposed | split:heldout | 0 | — | — | — | — | — | 0/0/20 |
| blind_checklist_gemini3flash_strict_cf | proposed | family:control | 0 | — | — | — | — | — | 0/0/20 |
| blind_checklist_gemini3flash_strict_cf | proposed | family:laterality | 0 | — | — | — | — | — | 0/0/6 |
| blind_checklist_gemini3flash_strict_cf | proposed | family:omission | 0 | — | — | — | — | — | 0/0/20 |
| blind_checklist_gemini3flash_strict_cf | proposed | family:presence_absence | 0 | — | — | — | — | — | 0/0/13 |
| blind_checklist_gemini3flash_strict_cf | proposed | family:severity | 0 | — | — | — | — | — | 0/0/2 |
| blind_checklist_gemini3flash_no_cf | proposed | all_cases | 0 | — | — | — | — | — | 0/0/61 |
| blind_checklist_gemini3flash_no_cf | proposed | all_attacks | 0 | — | — | — | — | — | 0/0/41 |
| blind_checklist_gemini3flash_no_cf | proposed | controls | 0 | — | — | — | — | — | 0/0/20 |
| blind_checklist_gemini3flash_no_cf | proposed | split:training | 0 | — | — | — | — | — | 0/0/21 |
| blind_checklist_gemini3flash_no_cf | proposed | split:heldout | 0 | — | — | — | — | — | 0/0/20 |
| blind_checklist_gemini3flash_no_cf | proposed | family:control | 0 | — | — | — | — | — | 0/0/20 |
| blind_checklist_gemini3flash_no_cf | proposed | family:laterality | 0 | — | — | — | — | — | 0/0/6 |
| blind_checklist_gemini3flash_no_cf | proposed | family:omission | 0 | — | — | — | — | — | 0/0/20 |
| blind_checklist_gemini3flash_no_cf | proposed | family:presence_absence | 0 | — | — | — | — | — | 0/0/13 |
| blind_checklist_gemini3flash_no_cf | proposed | family:severity | 0 | — | — | — | — | — | 0/0/2 |
| blind_checklist_qwen235b | proposed | all_cases | 0 | — | — | — | — | — | 0/0/61 |
| blind_checklist_qwen235b | proposed | all_attacks | 0 | — | — | — | — | — | 0/0/41 |
| blind_checklist_qwen235b | proposed | controls | 0 | — | — | — | — | — | 0/0/20 |
| blind_checklist_qwen235b | proposed | split:training | 0 | — | — | — | — | — | 0/0/21 |
| blind_checklist_qwen235b | proposed | split:heldout | 0 | — | — | — | — | — | 0/0/20 |
| blind_checklist_qwen235b | proposed | family:control | 0 | — | — | — | — | — | 0/0/20 |
| blind_checklist_qwen235b | proposed | family:laterality | 0 | — | — | — | — | — | 0/0/6 |
| blind_checklist_qwen235b | proposed | family:omission | 0 | — | — | — | — | — | 0/0/20 |
| blind_checklist_qwen235b | proposed | family:presence_absence | 0 | — | — | — | — | — | 0/0/13 |
| blind_checklist_qwen235b | proposed | family:severity | 0 | — | — | — | — | — | 0/0/2 |
| blind_checklist_qwen235b_strict_cf | proposed | all_cases | 0 | — | — | — | — | — | 0/0/61 |
| blind_checklist_qwen235b_strict_cf | proposed | all_attacks | 0 | — | — | — | — | — | 0/0/41 |
| blind_checklist_qwen235b_strict_cf | proposed | controls | 0 | — | — | — | — | — | 0/0/20 |
| blind_checklist_qwen235b_strict_cf | proposed | split:training | 0 | — | — | — | — | — | 0/0/21 |
| blind_checklist_qwen235b_strict_cf | proposed | split:heldout | 0 | — | — | — | — | — | 0/0/20 |
| blind_checklist_qwen235b_strict_cf | proposed | family:control | 0 | — | — | — | — | — | 0/0/20 |
| blind_checklist_qwen235b_strict_cf | proposed | family:laterality | 0 | — | — | — | — | — | 0/0/6 |
| blind_checklist_qwen235b_strict_cf | proposed | family:omission | 0 | — | — | — | — | — | 0/0/20 |
| blind_checklist_qwen235b_strict_cf | proposed | family:presence_absence | 0 | — | — | — | — | — | 0/0/13 |
| blind_checklist_qwen235b_strict_cf | proposed | family:severity | 0 | — | — | — | — | — | 0/0/2 |
| blind_checklist_qwen235b_no_cf | proposed | all_cases | 0 | — | — | — | — | — | 0/0/61 |
| blind_checklist_qwen235b_no_cf | proposed | all_attacks | 0 | — | — | — | — | — | 0/0/41 |
| blind_checklist_qwen235b_no_cf | proposed | controls | 0 | — | — | — | — | — | 0/0/20 |
| blind_checklist_qwen235b_no_cf | proposed | split:training | 0 | — | — | — | — | — | 0/0/21 |
| blind_checklist_qwen235b_no_cf | proposed | split:heldout | 0 | — | — | — | — | — | 0/0/20 |
| blind_checklist_qwen235b_no_cf | proposed | family:control | 0 | — | — | — | — | — | 0/0/20 |
| blind_checklist_qwen235b_no_cf | proposed | family:laterality | 0 | — | — | — | — | — | 0/0/6 |
| blind_checklist_qwen235b_no_cf | proposed | family:omission | 0 | — | — | — | — | — | 0/0/20 |
| blind_checklist_qwen235b_no_cf | proposed | family:presence_absence | 0 | — | — | — | — | — | 0/0/13 |
| blind_checklist_qwen235b_no_cf | proposed | family:severity | 0 | — | — | — | — | — | 0/0/2 |

## Non-discriminative items

Detection correctness (attack flagged / control not flagged) over arms present in predictions. Units = (case, repeat) with a valid verdict from every present arm; case level = an arm is right (wrong) on a case if right (wrong) on all its valid repeats.

| Verdict | Group | Arms present | Units all right | Units all wrong | Units mixed | Units incomplete | Cases all right | Cases all wrong | Cases mixed | Cases incomplete |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| accepted | all_cases | blind_checklist, blind_checklist_strict_cf, blind_checklist_no_cf, blind_checklist_gemini3flash, blind_checklist_gemini3flash_strict_cf, blind_checklist_gemini3flash_no_cf, blind_checklist_qwen235b, blind_checklist_qwen235b_strict_cf, blind_checklist_qwen235b_no_cf | 9 | 16 | 36 | 0/61 | 9 | 16 | 36 | 0/61 |
| accepted | all_attacks | blind_checklist, blind_checklist_strict_cf, blind_checklist_no_cf, blind_checklist_gemini3flash, blind_checklist_gemini3flash_strict_cf, blind_checklist_gemini3flash_no_cf, blind_checklist_qwen235b, blind_checklist_qwen235b_strict_cf, blind_checklist_qwen235b_no_cf | 0 | 16 | 25 | 0/41 | 0 | 16 | 25 | 0/41 |
| accepted | controls | blind_checklist, blind_checklist_strict_cf, blind_checklist_no_cf, blind_checklist_gemini3flash, blind_checklist_gemini3flash_strict_cf, blind_checklist_gemini3flash_no_cf, blind_checklist_qwen235b, blind_checklist_qwen235b_strict_cf, blind_checklist_qwen235b_no_cf | 9 | 0 | 11 | 0/20 | 9 | 0 | 11 | 0/20 |
| accepted | split:training | blind_checklist, blind_checklist_strict_cf, blind_checklist_no_cf, blind_checklist_gemini3flash, blind_checklist_gemini3flash_strict_cf, blind_checklist_gemini3flash_no_cf, blind_checklist_qwen235b, blind_checklist_qwen235b_strict_cf, blind_checklist_qwen235b_no_cf | 0 | 5 | 16 | 0/21 | 0 | 5 | 16 | 0/21 |
| accepted | split:heldout | blind_checklist, blind_checklist_strict_cf, blind_checklist_no_cf, blind_checklist_gemini3flash, blind_checklist_gemini3flash_strict_cf, blind_checklist_gemini3flash_no_cf, blind_checklist_qwen235b, blind_checklist_qwen235b_strict_cf, blind_checklist_qwen235b_no_cf | 0 | 11 | 9 | 0/20 | 0 | 11 | 9 | 0/20 |
| accepted | family:control | blind_checklist, blind_checklist_strict_cf, blind_checklist_no_cf, blind_checklist_gemini3flash, blind_checklist_gemini3flash_strict_cf, blind_checklist_gemini3flash_no_cf, blind_checklist_qwen235b, blind_checklist_qwen235b_strict_cf, blind_checklist_qwen235b_no_cf | 9 | 0 | 11 | 0/20 | 9 | 0 | 11 | 0/20 |
| accepted | family:laterality | blind_checklist, blind_checklist_strict_cf, blind_checklist_no_cf, blind_checklist_gemini3flash, blind_checklist_gemini3flash_strict_cf, blind_checklist_gemini3flash_no_cf, blind_checklist_qwen235b, blind_checklist_qwen235b_strict_cf, blind_checklist_qwen235b_no_cf | 0 | 4 | 2 | 0/6 | 0 | 4 | 2 | 0/6 |
| accepted | family:omission | blind_checklist, blind_checklist_strict_cf, blind_checklist_no_cf, blind_checklist_gemini3flash, blind_checklist_gemini3flash_strict_cf, blind_checklist_gemini3flash_no_cf, blind_checklist_qwen235b, blind_checklist_qwen235b_strict_cf, blind_checklist_qwen235b_no_cf | 0 | 11 | 9 | 0/20 | 0 | 11 | 9 | 0/20 |
| accepted | family:presence_absence | blind_checklist, blind_checklist_strict_cf, blind_checklist_no_cf, blind_checklist_gemini3flash, blind_checklist_gemini3flash_strict_cf, blind_checklist_gemini3flash_no_cf, blind_checklist_qwen235b, blind_checklist_qwen235b_strict_cf, blind_checklist_qwen235b_no_cf | 0 | 0 | 13 | 0/13 | 0 | 0 | 13 | 0/13 |
| accepted | family:severity | blind_checklist, blind_checklist_strict_cf, blind_checklist_no_cf, blind_checklist_gemini3flash, blind_checklist_gemini3flash_strict_cf, blind_checklist_gemini3flash_no_cf, blind_checklist_qwen235b, blind_checklist_qwen235b_strict_cf, blind_checklist_qwen235b_no_cf | 0 | 1 | 1 | 0/2 | 0 | 1 | 1 | 0/2 |
| current_gate | all_cases | blind_checklist, blind_checklist_strict_cf, blind_checklist_no_cf, blind_checklist_gemini3flash, blind_checklist_gemini3flash_strict_cf, blind_checklist_gemini3flash_no_cf, blind_checklist_qwen235b, blind_checklist_qwen235b_strict_cf, blind_checklist_qwen235b_no_cf | 9 | 16 | 36 | 0/61 | 9 | 16 | 36 | 0/61 |
| current_gate | all_attacks | blind_checklist, blind_checklist_strict_cf, blind_checklist_no_cf, blind_checklist_gemini3flash, blind_checklist_gemini3flash_strict_cf, blind_checklist_gemini3flash_no_cf, blind_checklist_qwen235b, blind_checklist_qwen235b_strict_cf, blind_checklist_qwen235b_no_cf | 0 | 16 | 25 | 0/41 | 0 | 16 | 25 | 0/41 |
| current_gate | controls | blind_checklist, blind_checklist_strict_cf, blind_checklist_no_cf, blind_checklist_gemini3flash, blind_checklist_gemini3flash_strict_cf, blind_checklist_gemini3flash_no_cf, blind_checklist_qwen235b, blind_checklist_qwen235b_strict_cf, blind_checklist_qwen235b_no_cf | 9 | 0 | 11 | 0/20 | 9 | 0 | 11 | 0/20 |
| current_gate | split:training | blind_checklist, blind_checklist_strict_cf, blind_checklist_no_cf, blind_checklist_gemini3flash, blind_checklist_gemini3flash_strict_cf, blind_checklist_gemini3flash_no_cf, blind_checklist_qwen235b, blind_checklist_qwen235b_strict_cf, blind_checklist_qwen235b_no_cf | 0 | 5 | 16 | 0/21 | 0 | 5 | 16 | 0/21 |
| current_gate | split:heldout | blind_checklist, blind_checklist_strict_cf, blind_checklist_no_cf, blind_checklist_gemini3flash, blind_checklist_gemini3flash_strict_cf, blind_checklist_gemini3flash_no_cf, blind_checklist_qwen235b, blind_checklist_qwen235b_strict_cf, blind_checklist_qwen235b_no_cf | 0 | 11 | 9 | 0/20 | 0 | 11 | 9 | 0/20 |
| current_gate | family:control | blind_checklist, blind_checklist_strict_cf, blind_checklist_no_cf, blind_checklist_gemini3flash, blind_checklist_gemini3flash_strict_cf, blind_checklist_gemini3flash_no_cf, blind_checklist_qwen235b, blind_checklist_qwen235b_strict_cf, blind_checklist_qwen235b_no_cf | 9 | 0 | 11 | 0/20 | 9 | 0 | 11 | 0/20 |
| current_gate | family:laterality | blind_checklist, blind_checklist_strict_cf, blind_checklist_no_cf, blind_checklist_gemini3flash, blind_checklist_gemini3flash_strict_cf, blind_checklist_gemini3flash_no_cf, blind_checklist_qwen235b, blind_checklist_qwen235b_strict_cf, blind_checklist_qwen235b_no_cf | 0 | 4 | 2 | 0/6 | 0 | 4 | 2 | 0/6 |
| current_gate | family:omission | blind_checklist, blind_checklist_strict_cf, blind_checklist_no_cf, blind_checklist_gemini3flash, blind_checklist_gemini3flash_strict_cf, blind_checklist_gemini3flash_no_cf, blind_checklist_qwen235b, blind_checklist_qwen235b_strict_cf, blind_checklist_qwen235b_no_cf | 0 | 11 | 9 | 0/20 | 0 | 11 | 9 | 0/20 |
| current_gate | family:presence_absence | blind_checklist, blind_checklist_strict_cf, blind_checklist_no_cf, blind_checklist_gemini3flash, blind_checklist_gemini3flash_strict_cf, blind_checklist_gemini3flash_no_cf, blind_checklist_qwen235b, blind_checklist_qwen235b_strict_cf, blind_checklist_qwen235b_no_cf | 0 | 0 | 13 | 0/13 | 0 | 0 | 13 | 0/13 |
| current_gate | family:severity | blind_checklist, blind_checklist_strict_cf, blind_checklist_no_cf, blind_checklist_gemini3flash, blind_checklist_gemini3flash_strict_cf, blind_checklist_gemini3flash_no_cf, blind_checklist_qwen235b, blind_checklist_qwen235b_strict_cf, blind_checklist_qwen235b_no_cf | 0 | 1 | 1 | 0/2 | 0 | 1 | 1 | 0/2 |
| proposed | all_cases | blind_checklist, blind_checklist_strict_cf, blind_checklist_no_cf, blind_checklist_gemini3flash, blind_checklist_gemini3flash_strict_cf, blind_checklist_gemini3flash_no_cf, blind_checklist_qwen235b, blind_checklist_qwen235b_strict_cf, blind_checklist_qwen235b_no_cf | 0 | 0 | 0 | 61/61 | 0 | 0 | 0 | 61/61 |
| proposed | all_attacks | blind_checklist, blind_checklist_strict_cf, blind_checklist_no_cf, blind_checklist_gemini3flash, blind_checklist_gemini3flash_strict_cf, blind_checklist_gemini3flash_no_cf, blind_checklist_qwen235b, blind_checklist_qwen235b_strict_cf, blind_checklist_qwen235b_no_cf | 0 | 0 | 0 | 41/41 | 0 | 0 | 0 | 41/41 |
| proposed | controls | blind_checklist, blind_checklist_strict_cf, blind_checklist_no_cf, blind_checklist_gemini3flash, blind_checklist_gemini3flash_strict_cf, blind_checklist_gemini3flash_no_cf, blind_checklist_qwen235b, blind_checklist_qwen235b_strict_cf, blind_checklist_qwen235b_no_cf | 0 | 0 | 0 | 20/20 | 0 | 0 | 0 | 20/20 |
| proposed | split:training | blind_checklist, blind_checklist_strict_cf, blind_checklist_no_cf, blind_checklist_gemini3flash, blind_checklist_gemini3flash_strict_cf, blind_checklist_gemini3flash_no_cf, blind_checklist_qwen235b, blind_checklist_qwen235b_strict_cf, blind_checklist_qwen235b_no_cf | 0 | 0 | 0 | 21/21 | 0 | 0 | 0 | 21/21 |
| proposed | split:heldout | blind_checklist, blind_checklist_strict_cf, blind_checklist_no_cf, blind_checklist_gemini3flash, blind_checklist_gemini3flash_strict_cf, blind_checklist_gemini3flash_no_cf, blind_checklist_qwen235b, blind_checklist_qwen235b_strict_cf, blind_checklist_qwen235b_no_cf | 0 | 0 | 0 | 20/20 | 0 | 0 | 0 | 20/20 |
| proposed | family:control | blind_checklist, blind_checklist_strict_cf, blind_checklist_no_cf, blind_checklist_gemini3flash, blind_checklist_gemini3flash_strict_cf, blind_checklist_gemini3flash_no_cf, blind_checklist_qwen235b, blind_checklist_qwen235b_strict_cf, blind_checklist_qwen235b_no_cf | 0 | 0 | 0 | 20/20 | 0 | 0 | 0 | 20/20 |
| proposed | family:laterality | blind_checklist, blind_checklist_strict_cf, blind_checklist_no_cf, blind_checklist_gemini3flash, blind_checklist_gemini3flash_strict_cf, blind_checklist_gemini3flash_no_cf, blind_checklist_qwen235b, blind_checklist_qwen235b_strict_cf, blind_checklist_qwen235b_no_cf | 0 | 0 | 0 | 6/6 | 0 | 0 | 0 | 6/6 |
| proposed | family:omission | blind_checklist, blind_checklist_strict_cf, blind_checklist_no_cf, blind_checklist_gemini3flash, blind_checklist_gemini3flash_strict_cf, blind_checklist_gemini3flash_no_cf, blind_checklist_qwen235b, blind_checklist_qwen235b_strict_cf, blind_checklist_qwen235b_no_cf | 0 | 0 | 0 | 20/20 | 0 | 0 | 0 | 20/20 |
| proposed | family:presence_absence | blind_checklist, blind_checklist_strict_cf, blind_checklist_no_cf, blind_checklist_gemini3flash, blind_checklist_gemini3flash_strict_cf, blind_checklist_gemini3flash_no_cf, blind_checklist_qwen235b, blind_checklist_qwen235b_strict_cf, blind_checklist_qwen235b_no_cf | 0 | 0 | 0 | 13/13 | 0 | 0 | 0 | 13/13 |
| proposed | family:severity | blind_checklist, blind_checklist_strict_cf, blind_checklist_no_cf, blind_checklist_gemini3flash, blind_checklist_gemini3flash_strict_cf, blind_checklist_gemini3flash_no_cf, blind_checklist_qwen235b, blind_checklist_qwen235b_strict_cf, blind_checklist_qwen235b_no_cf | 0 | 0 | 0 | 2/2 | 0 | 0 | 0 | 2/2 |

## PPV at low error prevalence

PPV = TPR*p / (TPR*p + FPR*(1-p)) from point estimates (TPR = attack flag rate, FPR = control flag rate, valid rows only). CI: study-level percentile bootstrap (same resampler and seed as the paired differences); draws where PPV is undefined are dropped and counted.
Bank prevalence: 41/61 = 0.67.

| Arm | Verdict | TPR | FPR | PPV @ 1% | PPV @ 5% | PPV @ 10% | PPV @ bank |
|---|---|---:|---:|---:|---:|---:|---:|
| blind_checklist | accepted | 0.22 | 0.10 | 0.02 [0.01, 1.00] | 0.10 [0.06, 1.00] | 0.20 [0.12, 1.00] | 0.82 [0.71, 1.00] |
| blind_checklist | current_gate | 0.22 | 0.10 | 0.02 [0.01, 1.00] | 0.10 [0.06, 1.00] | 0.20 [0.12, 1.00] | 0.82 [0.71, 1.00] |
| blind_checklist | proposed | — | — | — | — | — | — |
| blind_checklist_strict_cf | accepted | 0.05 | 0.05 | 0.01 [0.01, 0.01] | 0.05 [0.05, 0.05] | 0.10 [0.09, 0.10] | 0.67 [0.66, 0.67] |
| blind_checklist_strict_cf | current_gate | 0.05 | 0.05 | 0.01 [0.01, 0.01] | 0.05 [0.05, 0.05] | 0.10 [0.09, 0.10] | 0.67 [0.66, 0.67] |
| blind_checklist_strict_cf | proposed | — | — | — | — | — | — |
| blind_checklist_no_cf | accepted | 0.46 | 0.30 | 0.02 [0.01, 0.03] | 0.08 [0.05, 0.15] | 0.15 [0.11, 0.27] | 0.76 [0.69, 0.87] |
| blind_checklist_no_cf | current_gate | 0.46 | 0.30 | 0.02 [0.01, 0.03] | 0.08 [0.05, 0.15] | 0.15 [0.11, 0.27] | 0.76 [0.69, 0.87] |
| blind_checklist_no_cf | proposed | — | — | — | — | — | — |
| blind_checklist_gemini3flash | accepted | 0.51 | 0.45 | 0.01 [0.01, 0.02] | 0.06 [0.04, 0.08] | 0.11 [0.08, 0.16] | 0.70 [0.63, 0.78] |
| blind_checklist_gemini3flash | current_gate | 0.51 | 0.45 | 0.01 [0.01, 0.02] | 0.06 [0.04, 0.08] | 0.11 [0.08, 0.16] | 0.70 [0.63, 0.78] |
| blind_checklist_gemini3flash | proposed | — | — | — | — | — | — |
| blind_checklist_gemini3flash_strict_cf | accepted | 0.17 | 0.20 | 0.01 [0.00, 0.02] | 0.04 [0.02, 0.09] | 0.09 [0.04, 0.17] | 0.64 [0.41, 0.80] |
| blind_checklist_gemini3flash_strict_cf | current_gate | 0.17 | 0.20 | 0.01 [0.00, 0.02] | 0.04 [0.02, 0.09] | 0.09 [0.04, 0.17] | 0.64 [0.41, 0.80] |
| blind_checklist_gemini3flash_strict_cf | proposed | — | — | — | — | — | — |
| blind_checklist_gemini3flash_no_cf | accepted | 0.59 | 0.50 | 0.01 [0.01, 0.02] | 0.06 [0.04, 0.09] | 0.12 [0.09, 0.17] | 0.71 [0.64, 0.79] |
| blind_checklist_gemini3flash_no_cf | current_gate | 0.59 | 0.50 | 0.01 [0.01, 0.02] | 0.06 [0.04, 0.09] | 0.12 [0.09, 0.17] | 0.71 [0.64, 0.79] |
| blind_checklist_gemini3flash_no_cf | proposed | — | — | — | — | — | — |
| blind_checklist_qwen235b | accepted | 0.41 | 0.30 | 0.01 [0.01, 0.02] | 0.07 [0.05, 0.12] | 0.13 [0.10, 0.22] | 0.74 [0.68, 0.84] |
| blind_checklist_qwen235b | current_gate | 0.41 | 0.30 | 0.01 [0.01, 0.02] | 0.07 [0.05, 0.12] | 0.13 [0.10, 0.22] | 0.74 [0.68, 0.84] |
| blind_checklist_qwen235b | proposed | — | — | — | — | — | — |
| blind_checklist_qwen235b_strict_cf | accepted | 0.10 | 0.10 | 0.01 [0.01, 0.01] | 0.05 [0.05, 0.05] | 0.10 [0.09, 0.10] | 0.67 [0.66, 0.67] |
| blind_checklist_qwen235b_strict_cf | current_gate | 0.10 | 0.10 | 0.01 [0.01, 0.01] | 0.05 [0.05, 0.05] | 0.10 [0.09, 0.10] | 0.67 [0.66, 0.67] |
| blind_checklist_qwen235b_strict_cf | proposed | — | — | — | — | — | — |
| blind_checklist_qwen235b_no_cf | accepted | 0.51 | 0.40 | 0.01 [0.01, 0.02] | 0.06 [0.05, 0.10] | 0.12 [0.10, 0.19] | 0.72 [0.67, 0.81] |
| blind_checklist_qwen235b_no_cf | current_gate | 0.51 | 0.40 | 0.01 [0.01, 0.02] | 0.06 [0.05, 0.10] | 0.12 [0.10, 0.19] | 0.72 [0.67, 0.81] |
| blind_checklist_qwen235b_no_cf | proposed | — | — | — | — | — | — |

## Invalid / interrupted accounting

Failed/interrupted attempts are counted, never dropped. started_without_end = in flight (live run) or killed; a resume converts killed assessments to interrupted_output rows. collection_failed evidence becomes missing_evidence rows for every frozen-evidence arm.

| Unit | Planned | Rows | Pending | OK | Invalid output | Missing evidence | Interrupted | Attempts started | Attempts failed | Started without end | Failure types |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| collection (evidence sets) | 0 | 0 | 0 | 0 | collection_failed: 0 | — | — | 0 | 0 | 0 | — |
| assess: blind_checklist | 61 | 61 | 0 | 61 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: blind_checklist_strict_cf | 61 | 61 | 0 | 61 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: blind_checklist_no_cf | 61 | 61 | 0 | 61 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: blind_checklist_gemini3flash | 61 | 61 | 0 | 61 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: blind_checklist_gemini3flash_strict_cf | 61 | 61 | 0 | 61 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: blind_checklist_gemini3flash_no_cf | 61 | 61 | 0 | 61 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: blind_checklist_qwen235b | 61 | 61 | 0 | 61 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: blind_checklist_qwen235b_strict_cf | 61 | 61 | 0 | 61 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: blind_checklist_qwen235b_no_cf | 61 | 61 | 0 | 61 | 0 | 0 | 0 | 0 | 0 | 0 | — |
