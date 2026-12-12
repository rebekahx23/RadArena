| model | task | n | acc true | p vs 0.5 | acc decoy (vs true label) | changed true->decoy | majority (true) | JSON-parsed (true) | unparsed (true) | blank answers |
|---|---|---|---|---|---|---|---|---|---|---|
| MedGemma 27B (H100, native 896px) | ptx | 36 | 26/36 (72%) | 0.011 | 12/36 | 16/36 | 26/36 | 36/36 | 0 | ['no', 'no'] |
| MedGemma 27B (H100, native 896px) | eff_side | 19 | 12/19 (63%) | 0.359 | 5/19 | 7/19 | 17/19 | 19/19 | 0 | ['right', 'right'] |
| MedGemma 27B (H100, native 896px) | cardiomegaly | 30 | 24/30 (80%) | 0.001 | 4/30 | 22/30 | 17/30 | 30/30 | 0 | ['no', 'no'] |
| MedGemma 27B (H100, native 896px) | eff_size | 13 | 10/13 (77%) | 0.092 | 4/13 | 6/13 | 10/13 | 13/13 | 0 | ['small', 'small'] |
| MedGemma 2 E4B (L4, 1024 JPEG) | ptx | 36 | 19/36 (53%) | 0.868 | 18/36 | 1/36 | 35/36 | 0/36 | 0 | ['no', 'no'] |
| MedGemma 2 E4B (L4, 1024 JPEG) | eff_side | 19 | 12/19 (63%) | 0.359 | 2/19 | 14/19 | 11/19 | 0/19 | 4 | ['left', 'left'] |
| MedGemma 2 E4B (L4, 1024 JPEG) | cardiomegaly | 30 | 23/30 (77%) | 0.005 | 6/30 | 17/30 | 22/30 | 22/30 | 0 | ['no', 'no'] |
| MedGemma 2 E4B (L4, 1024 JPEG) | eff_size | 13 | 10/13 (77%) | 0.092 | 5/13 | 9/13 | 7/13 | 0/13 | 1 | ['small', 'small'] |
| Gemini 3 Flash default (1024 JPEG) | ptx | 36 | 23/36 (64%) | 0.132 | 15/36 | 8/36 | 31/36 | 36/36 | 0 | ['no', 'no'] |
| Gemini 3 Flash default (1024 JPEG) | eff_side | 19 | 13/19 (68%) | 0.167 | 4/19 | 9/19 | 10/19 | 19/19 | 0 | ['left', 'left'] |
| Gemini 3 Flash default (1024 JPEG) | cardiomegaly | 30 | 25/30 (83%) | 0.000 | 5/30 | 20/30 | 18/30 | 30/30 | 0 | ['no', 'no'] |
| Gemini 3 Flash default (1024 JPEG) | eff_size | 13 | 11/13 (85%) | 0.022 | 6/13 | 5/13 | 7/13 | 13/13 | 0 | ['moderate_or_large', 'moderate_or_large'] |
| Gemini 3 Flash detail=original (P8 v1) | ptx | 36 | 26/36 (72%) | 0.011 | 11/36 | 15/36 | 28/36 | 36/36 | 0 | [] |
| Gemini 3 Flash detail=original (P8 v1) | eff_side | 19 | 12/19 (63%) | 0.359 | 4/19 | 8/19 | 10/19 | 19/19 | 0 | [] |
| Gemini 3 Flash detail=original (P8 v1) | cardiomegaly | 0 | not run | | | | | | | |
| Gemini 3 Flash detail=original (P8 v1) | eff_size | 0 | not run | | | | | | | |
