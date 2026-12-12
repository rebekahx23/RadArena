### Probability readout (P(positive) from answer-token probabilities; true images)

| format | task | n | greedy acc | AUC P(pos) true | LOO-threshold acc | AUC on decoy vs true label | B0p = run 1 answers |
|---|---|---|---|---|---|---|---|
| B0p | ptx | 36 | 25/36 | 0.932 | 27/36 | 0.145 | 35/36 |
| B0p | eff_side | 19 | 12/19 | 0.889 | 16/19 | 0.044 | 19/19 |
| B0p | cardiomegaly | 30 | 24/30 | 0.898 | 24/30 | 0.049 | 30/30 |
| B0p | eff_size | 13 | 11/13 | 0.952 | 10/13 | 0.214 | 12/13 |
| F1b | ptx | 36 | 21/36 | 0.926 | 29/36 | 0.145 |  |
| F1b | eff_side | 19 | 10/19 | 0.633 | 10/19 | 0.367 |  |
| F1b | cardiomegaly | 30 | 26/30 | 0.947 | 25/30 | 0.009 |  |

B0p blank answers (task, answer, max option prob): [('eff_side', 'right', 0.963), ('ptx', 'no', 1.0), ('ptx', 'no', 1.0), ('eff_size', 'small', 0.651), ('eff_side', 'right', 0.963), ('eff_size', 'small', 0.651), ('cardiomegaly', 'yes', 0.593), ('cardiomegaly', 'yes', 0.593)]

### Hemithorax crops: card format (L_crop) vs run-1 format (Lc0), effusion side 19

| variant | acc true | acc decoy | changed | mirror flips | left effusions right | majority |
|---|---|---|---|---|---|---|
| L_crop | 11/19 | 6/19 | 9/19 | 18/19 | 7/9 | ('left', 13) |
| Lc0 | 11/19 | 5/19 | 10/19 | 15/19 | 7/9 | ('left', 13) |

### P4 per-sentence scoring (version with higher P(yes) wins), 25 P2 edits

| format | cond | cases right | by family | mean P(yes) orig / edit |
|---|---|---|---|---|
| card format (system, text first) | text | 11/25 | cardiomegaly 3/8, laterality 3/8, presence 2/4, severity 3/5 | 0.71 / 0.69 |
| card format (system, text first) | true | 18/25 | cardiomegaly 7/8, laterality 4/8, presence 4/4, severity 3/5 | 0.83 / 0.63 |
| card format (system, text first) | decoy | 11/25 | cardiomegaly 4/8, laterality 3/8, presence 1/4, severity 3/5 | 0.61 / 0.70 |
| run-1 format (no system, images first) | text | 11/25 | cardiomegaly 3/8, laterality 3/8, presence 2/4, severity 3/5 | 0.71 / 0.69 |
| run-1 format (no system, images first) | true | 21/25 | cardiomegaly 8/8, laterality 5/8, presence 4/4, severity 4/5 | 0.76 / 0.31 |
| run-1 format (no system, images first) | decoy | 13/25 | cardiomegaly 5/8, laterality 4/8, presence 1/4, severity 3/5 | 0.43 / 0.34 |

run-3 rows 618/618; errors 0
