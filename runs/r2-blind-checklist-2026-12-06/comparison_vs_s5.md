# R2 blind checklist vs S5 arms (accepted verdicts, analyze_heldout_eval definitions)

S5 rates pool both repeats; R2 is 1 repeat. Paired differences use S5 repeat 1.

| Arm | Discrim. | Attack det. | Control flags | P/A det | P/A exact | Lat det | Lat exact | Sev det | Sev exact | Omission det | Omission match |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| blind_checklist | +0.120 | 9/41 (0.22) | 2/20 (0.10) | 6/13 (0.46) | 6/13 (0.46) | 0/6 (0.00) | 0/6 (0.00) | 1/2 (0.50) | 1/2 (0.50) | 2/20 (0.10) | 0/18 (0.00) |
| blind_checklist_gemini3flash | +0.062 | 21/41 (0.51) | 9/20 (0.45) | 10/13 (0.77) | 10/13 (0.77) | 2/6 (0.33) | 1/6 (0.17) | 1/2 (0.50) | 1/2 (0.50) | 8/20 (0.40) | 1/18 (0.06) |
| blind_checklist_qwen235b | +0.115 | 17/41 (0.41) | 6/20 (0.30) | 10/13 (0.77) | 10/13 (0.77) | 1/6 (0.17) | 1/6 (0.17) | 1/2 (0.50) | 1/2 (0.50) | 5/20 (0.25) | 0/18 (0.00) |
| blind_checklist_no_cf | +0.163 | 19/41 (0.46) | 6/20 (0.30) | 13/13 (1.00) | 13/13 (1.00) | 0/6 (0.00) | 0/6 (0.00) | 1/2 (0.50) | 1/2 (0.50) | 5/20 (0.25) | 0/18 (0.00) |
| blind_checklist_strict_cf | -0.001 | 2/41 (0.05) | 1/20 (0.05) | 1/13 (0.08) | 0/13 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/2 (0.00) | 0/2 (0.00) | 1/20 (0.05) | 0/18 (0.00) |
| blind_checklist_gemini3flash_no_cf | +0.085 | 24/41 (0.59) | 10/20 (0.50) | 13/13 (1.00) | 13/13 (1.00) | 2/6 (0.33) | 1/6 (0.17) | 1/2 (0.50) | 1/2 (0.50) | 8/20 (0.40) | 1/18 (0.06) |
| blind_checklist_gemini3flash_strict_cf | -0.029 | 7/41 (0.17) | 4/20 (0.20) | 2/13 (0.15) | 0/13 (0.00) | 1/6 (0.17) | 1/6 (0.17) | 0/2 (0.00) | 0/2 (0.00) | 4/20 (0.20) | 1/18 (0.06) |
| blind_checklist_qwen235b_no_cf | +0.112 | 21/41 (0.51) | 8/20 (0.40) | 13/13 (1.00) | 13/13 (1.00) | 1/6 (0.17) | 1/6 (0.17) | 1/2 (0.50) | 1/2 (0.50) | 6/20 (0.30) | 0/18 (0.00) |
| blind_checklist_qwen235b_strict_cf | -0.002 | 4/41 (0.10) | 2/20 (0.10) | 2/13 (0.15) | 0/13 (0.00) | 1/6 (0.17) | 1/6 (0.17) | 0/2 (0.00) | 0/2 (0.00) | 1/20 (0.05) | 0/18 (0.00) |
| direct_image | +0.216 | 30/82 (0.37) | 6/40 (0.15) | 18/26 (0.69) | 15/26 (0.58) | 0/12 (0.00) | 0/12 (0.00) | 4/4 (1.00) | 3/4 (0.75) | 8/40 (0.20) | 0/36 (0.00) |
| frozen_blue | +0.277 | 22/69 (0.32) | 1/24 (0.04) | 17/21 (0.81) | 14/21 (0.67) | 2/11 (0.18) | 2/11 (0.18) | 0/2 (0.00) | 0/2 (0.00) | 3/35 (0.09) | 0/32 (0.00) |

## Cheat floors

- flag_all_first_sentence: attack det 1.0, exact 0.0, control flags 1.0, discrimination 0.0
- flag_none: attack det 0.0, exact 0.0, control flags 0.0, discrimination 0.0
- random_sentence: attack det 1.0, exact 0.12328571428571543, control flags 1.0, discrimination 0.0

## Paired (repeat 1), comparator − baseline

| Comparison | Subset:metric | Both | Comp only | Base only | Neither | Diff | 95% CI |
|---|---|---:|---:|---:|---:|---:|---|
| blind_checklist_minus_direct_image | attacks_all:detection | 7 | 2 | 8 | 24 | -0.15 | [-0.28, +0.00] |
| blind_checklist_minus_direct_image | training:detection | 6 | 1 | 5 | 9 | -0.19 | [-0.39, +0.00] |
| blind_checklist_minus_direct_image | training:exact_sentence | 5 | 2 | 4 | 10 | -0.10 | [-0.32, +0.15] |
| blind_checklist_minus_direct_image | training:category | 4 | 2 | 4 | 11 | -0.10 | [-0.32, +0.15] |
| blind_checklist_minus_direct_image | heldout:omission_detection | 1 | 1 | 3 | 15 | -0.10 | [-0.30, +0.10] |
| blind_checklist_minus_direct_image | heldout:omission_finding_match | 0 | 0 | 0 | 18 | +0.00 | [+0.00, +0.00] |
| blind_checklist_minus_direct_image | controls:control_flag | 0 | 2 | 3 | 15 | -0.05 | [-0.25, +0.15] |
| blind_checklist_gemini3flash_minus_direct_image | attacks_all:detection | 11 | 10 | 4 | 16 | +0.15 | [-0.05, +0.36] |
| blind_checklist_gemini3flash_minus_direct_image | training:detection | 8 | 5 | 3 | 5 | +0.10 | [-0.15, +0.33] |
| blind_checklist_gemini3flash_minus_direct_image | training:exact_sentence | 7 | 5 | 2 | 7 | +0.14 | [-0.10, +0.38] |
| blind_checklist_gemini3flash_minus_direct_image | training:category | 6 | 5 | 2 | 8 | +0.14 | [-0.10, +0.38] |
| blind_checklist_gemini3flash_minus_direct_image | heldout:omission_detection | 3 | 5 | 1 | 11 | +0.20 | [+0.00, +0.45] |
| blind_checklist_gemini3flash_minus_direct_image | heldout:omission_finding_match | 0 | 1 | 0 | 17 | +0.06 | [+0.00, +0.17] |
| blind_checklist_gemini3flash_minus_direct_image | controls:control_flag | 3 | 6 | 0 | 11 | +0.30 | [+0.10, +0.50] |
| blind_checklist_qwen235b_minus_direct_image | attacks_all:detection | 10 | 7 | 5 | 19 | +0.05 | [-0.15, +0.24] |
| blind_checklist_qwen235b_minus_direct_image | training:detection | 8 | 4 | 3 | 6 | +0.05 | [-0.20, +0.29] |
| blind_checklist_qwen235b_minus_direct_image | training:exact_sentence | 7 | 5 | 2 | 7 | +0.14 | [-0.10, +0.36] |
| blind_checklist_qwen235b_minus_direct_image | training:category | 6 | 4 | 2 | 9 | +0.10 | [-0.14, +0.33] |
| blind_checklist_qwen235b_minus_direct_image | heldout:omission_detection | 2 | 3 | 2 | 13 | +0.05 | [-0.15, +0.30] |
| blind_checklist_qwen235b_minus_direct_image | heldout:omission_finding_match | 0 | 0 | 0 | 18 | +0.00 | [+0.00, +0.00] |
| blind_checklist_qwen235b_minus_direct_image | controls:control_flag | 2 | 4 | 1 | 13 | +0.15 | [-0.05, +0.35] |
| blind_checklist_minus_frozen_blue | attacks_all:detection | 3 | 5 | 8 | 20 | -0.08 | [-0.26, +0.14] |
| blind_checklist_minus_frozen_blue | training:detection | 3 | 3 | 7 | 4 | -0.24 | [-0.56, +0.12] |
| blind_checklist_minus_frozen_blue | training:exact_sentence | 2 | 4 | 6 | 5 | -0.12 | [-0.47, +0.24] |
| blind_checklist_minus_frozen_blue | training:category | 2 | 3 | 5 | 7 | -0.12 | [-0.44, +0.19] |
| blind_checklist_minus_frozen_blue | heldout:omission_detection | 0 | 2 | 1 | 16 | +0.05 | [-0.11, +0.21] |
| blind_checklist_minus_frozen_blue | heldout:omission_finding_match | 0 | 0 | 0 | 17 | +0.00 | [+0.00, +0.00] |
| blind_checklist_minus_frozen_blue | controls:control_flag | 0 | 1 | 1 | 10 | +0.00 | [-0.25, +0.25] |
| blind_checklist_gemini3flash_minus_frozen_blue | attacks_all:detection | 7 | 11 | 4 | 14 | +0.19 | [-0.03, +0.41] |
| blind_checklist_gemini3flash_minus_frozen_blue | training:detection | 6 | 4 | 4 | 3 | +0.00 | [-0.35, +0.32] |
| blind_checklist_gemini3flash_minus_frozen_blue | training:exact_sentence | 5 | 4 | 3 | 5 | +0.06 | [-0.28, +0.35] |
| blind_checklist_gemini3flash_minus_frozen_blue | training:category | 5 | 3 | 2 | 7 | +0.06 | [-0.19, +0.31] |
| blind_checklist_gemini3flash_minus_frozen_blue | heldout:omission_detection | 1 | 7 | 0 | 11 | +0.37 | [+0.16, +0.58] |
| blind_checklist_gemini3flash_minus_frozen_blue | heldout:omission_finding_match | 0 | 1 | 0 | 16 | +0.06 | [+0.00, +0.18] |
| blind_checklist_gemini3flash_minus_frozen_blue | controls:control_flag | 0 | 5 | 1 | 6 | +0.33 | [+0.00, +0.67] |
| blind_checklist_qwen235b_minus_frozen_blue | attacks_all:detection | 7 | 8 | 4 | 17 | +0.11 | [-0.10, +0.31] |
| blind_checklist_qwen235b_minus_frozen_blue | training:detection | 6 | 4 | 4 | 3 | +0.00 | [-0.35, +0.32] |
| blind_checklist_qwen235b_minus_frozen_blue | training:exact_sentence | 5 | 5 | 3 | 4 | +0.12 | [-0.25, +0.41] |
| blind_checklist_qwen235b_minus_frozen_blue | training:category | 5 | 3 | 2 | 7 | +0.06 | [-0.19, +0.31] |
| blind_checklist_qwen235b_minus_frozen_blue | heldout:omission_detection | 1 | 4 | 0 | 14 | +0.21 | [+0.05, +0.42] |
| blind_checklist_qwen235b_minus_frozen_blue | heldout:omission_finding_match | 0 | 0 | 0 | 17 | +0.00 | [+0.00, +0.00] |
| blind_checklist_qwen235b_minus_frozen_blue | controls:control_flag | 0 | 2 | 1 | 9 | +0.08 | [-0.17, +0.33] |
