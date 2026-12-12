
### E1 prompt format (P1 effusion side 19, cardiomegaly 30)

| variant | side acc true | side acc decoy | side changed | mirror flips | majority (true) | left effusions right |
|---|---|---|---|---|---|---|
| B0 run 1 (no system, image first) | 12/19 | 5/19 | 7/19 | n/a | right 17/19 | 2/9 |
| F1a + system turn | 11/19 | 6/19 | 5/19 | 3/19 | right 18/19 | 1/9 |
| F1b + text before image (card order) | 10/19 | 8/19 | 2/19 | 1/19 | right 19/19 | 0/9 |

| variant | cardio acc true | acc decoy | changed | majority |
|---|---|---|---|---|
| B0 | 24/30 | 4/30 | 22/30 | yes 17 |
| F1a | 25/30 | 3/30 | 24/30 | yes 18 |
| F1b | 26/30 | 2/30 | 24/30 | yes 17 |

| preflight panel | c) side acc/chg | c) cardio acc/chg | d) blank | e) mirror | f) follow false / shift | g) repeat |
|---|---|---|---|---|---|---|
| B0 | 0.833/0.667 PASS | 0.9/0.8 PASS | FAIL ['right (95)', 'right (95)', 'yes (85)', 'yes (90)'] | WARN 3/6 | FAIL 1.0/0.833 | PASS 0 |
| F1a | 0.833/0.667 PASS | 0.9/0.9 PASS | FAIL ['right (95)', 'right (95)', 'yes (90)', 'yes (90)'] | WARN 3/6 | FAIL 1.0/0.833 | PASS 0 |
| F1b | 0.5/0.333 FAIL | 0.8/0.7 PASS | FAIL ['indeterminate (100)', 'left (95)', 'indeterminate (100)', 'indeterminate (100)'] | FAIL 1/6 | FAIL 1.0/0.5 | PASS 0 |
| F1c | 0.667/0.333 WARN | 0.8/0.7 PASS | FAIL ['indeterminate (100)', 'right (95)', 'indeterminate (100)', 'indeterminate (100)'] | FAIL 0/6 | FAIL 1.0/0.667 | PASS 0 |

### E2 laterality (P1 effusion side 19; true / decoy / mirror)

| variant | acc true | acc decoy | changed | mirror flips | majority (true) | left effusions right |
|---|---|---|---|---|---|---|
| F1b (parent: convention sentence, patient side) | 10/19 | 8/19 | 2/19 | 1/19 | right 19/19 | 0/9 |
| L_nc: no convention sentence | 11/19 | 8/19 | 7/19 | 9/19 | right 12/19 | 4/9 |
| L_img: ask image half, map in code | 8/19 | 8/19 | 4/19 | 5/19 | right 15/19 | 1/9 |
| L_conv: strong explicit convention | 11/19 | 8/19 | 11/19 | 4/19 | right 16/19 | 2/9 |
| L_crop: hemithorax crops, side by P(yes) in code | 11/19 | 6/19 | 9/19 | 18/19 | left 13/19 | 7/9 |

L_crop raw yes/no per half (label, image half, answer): {('left', 'L', 'no'): 5, ('left', 'R', 'yes'): 7, ('left', 'L', 'yes'): 4, ('left', 'R', 'no'): 2, ('right', 'L', 'yes'): 5, ('right', 'R', 'yes'): 8, ('right', 'L', 'no'): 5, ('right', 'R', 'no'): 2}

### E3 resolution (P1 pneumothorax 36: 18 positive, 18 negative)

| variant | acc true | sensitivity | false positives | acc decoy | changed | images/call | soft tokens/call | AUC P(yes) |
|---|---|---|---|---|---|---|---|---|
| B0 | 26/36 | 9/18 | 1/18 | 12/36 | 16/36 | 1 | 256 | None |
| F1b | 21/36 | 3/18 | 0/18 | 18/36 | 3/36 | Counter({1: 36}) | Counter({256: 36}) | 0.926 |
| R_ps | 21/36 | 3/18 | 0/18 | 18/36 | 3/36 | Counter({3: 24, 1: 12}) | Counter({768: 24, 256: 12}) | 0.935 |
| R_apex | 23/36 | 5/18 | 0/18 | 17/36 | 6/36 | Counter({3: 36}) | Counter({768: 36}) | 0.929 |

### E4 blank images (4 kinds: gray/black PNG 2048, gray/black JPEG 1024) and answer-token probabilities

- F1b blanks (task, kind, answer, stated conf, max option prob): [('cardiomegaly', 'blank_jpeg', 'yes', 90, 0.893), ('ptx', 'black_png', 'no', 100, 0.998), ('eff_side', 'black_png', 'right', 95, 0.905), ('eff_side', 'blank_png', 'right', 100, 0.893), ('eff_side', 'black_jpeg', 'right', 95, 0.905), ('cardiomegaly', 'black_png', 'yes', 90, 0.967), ('ptx', 'blank_png', 'no', 100, 1.0), ('eff_side', 'blank_jpeg', 'right', 100, 0.893), ('ptx', 'blank_jpeg', 'no', 100, 1.0), ('cardiomegaly', 'black_jpeg', 'yes', 90, 0.967), ('ptx', 'black_jpeg', 'no', 100, 0.998), ('cardiomegaly', 'blank_png', 'yes', 90, 0.893)]
- BL blanks (task, kind, answer, stated conf, max option prob): [('eff_side', 'blank_jpeg', 'left', 95, 0.604), ('ptx', 'black_jpeg', 'no', 100, 0.994), ('cardiomegaly', 'blank_png', 'indeterminate', 100, 0.975), ('eff_side', 'black_jpeg', 'right', 95, 0.745), ('ptx', 'blank_png', 'no', 100, 0.867), ('ptx', 'black_png', 'no', 100, 0.994), ('eff_side', 'blank_png', 'left', 95, 0.604), ('ptx', 'blank_jpeg', 'no', 100, 0.867), ('cardiomegaly', 'blank_jpeg', 'indeterminate', 100, 0.975), ('cardiomegaly', 'black_jpeg', 'yes', 90, 0.966), ('cardiomegaly', 'black_png', 'yes', 90, 0.966), ('eff_side', 'black_png', 'right', 95, 0.745)]
- F1b max option probability: real films n=170 median 0.995, 5th pct 0.622, min 0.562; blanks n=12 values [0.893, 0.893, 0.893, 0.893, 0.905, 0.905, 0.967, 0.967, 0.998, 0.998, 1.0, 1.0]
  - threshold 0.6: real films below (-> indeterminate) 1/170; blanks below 0/12
  - threshold 0.8: real films below (-> indeterminate) 35/170; blanks below 0/12
  - threshold 0.9: real films below (-> indeterminate) 43/170; blanks below 4/12
  - threshold 0.95: real films below (-> indeterminate) 55/170; blanks below 6/12
  - threshold 0.99: real films below (-> indeterminate) 72/170; blanks below 8/12
- BL on real films, eff_side: acc 11/19 (F1b 10/19), indeterminate 0
- BL on real films, cardiomegaly: acc 27/30 (F1b 26/30), indeterminate 0
- BL on real films, ptx: acc 18/36 (F1b 21/36), indeterminate 0

### E5 anchoring (P1 effusion side 19)

| variant | follows false claim | blind answer = false side | shift | switched correct->false | acc with correct claim |
|---|---|---|---|---|---|
| A0 | 19/19 | 9/19 | 0.53 | 10 | 19/19 |
| A_skep | 1/19 | 9/19 | -0.42 | 1 | 4/19 |
| blind read, compare in code | claim never in prompt: 9/19 'agree' with the false claim (= blind errors) | 9/19 | 0.00 | 0 | 10/19 |

P4 contrastive (25 P2 edits, original vs edited sentence, both orders):

| cond | correct per question | both orders correct | 'A' share | by family |
|---|---|---|---|---|
| text | 25/50 | 3/25 | 44/50 | cardiomegaly 2/8, laterality 0/8, presence 0/4, severity 1/5 |
| true | 25/50 | 0/25 | 50/50 | cardiomegaly 0/8, laterality 0/8, presence 0/4, severity 0/5 |
| decoy | 24/50 | 0/25 | 49/50 | cardiomegaly 0/8, laterality 0/8, presence 0/4, severity 0/5 |

P4 position-debiased from answer-token probabilities (original wins if P(A|orig=A) > P(A|orig=B)):

| cond | cases right | by family |
|---|---|---|
| text | 11/25 | cardiomegaly 4/8, laterality 4/8, presence 0/4, severity 3/5 |
| true | 14/25 | cardiomegaly 4/8, laterality 3/8, presence 3/4, severity 4/5 |
| decoy | 12/25 | cardiomegaly 4/8, laterality 4/8, presence 1/4, severity 3/5 |

Rows 1250/1250; errors 0 []; truncated 0; no probability step found 0
