| model | task | n | acc true | p vs 0.5 | acc decoy (vs true label) | answer changed true->decoy | majority-answer rate (true) | blank answers | spend |
|---|---|---|---|---|---|---|---|---|---|
| google/gemini-3-flash-preview | ptx | 36 | 23/36 (64%) | 0.132 | 15/36 (42%) | 8/36 | 31/36 | ['no', 'no'] | $0.163 |
| google/gemini-3-flash-preview | eff_side | 30 | 23/30 (77%) | 0.005 | 6/30 (20%) | 17/30 | 16/30 | ['left', 'left'] | $0.163 |
| google/gemini-3-flash-preview | cardiomegaly | 30 | 25/30 (83%) | 0.000 | 5/30 (17%) | 20/30 | 18/30 | ['no', 'no'] | $0.163 |
| google/gemini-3-flash-preview | eff_size | 30 | 25/30 (83%) | 0.000 | 7/30 (23%) | 18/30 | 18/30 | ['moderate_or_large', 'moderate_or_large'] | $0.163 |
| google/gemini-3.5-flash | ptx | 14 | 9/14 (64%) | 0.424 | 4/14 (29%) | 5/14 | 12/14 | ['no', 'no'] | $0.362 |
| google/gemini-3.5-flash | eff_side | 14 | 12/14 (86%) | 0.013 | 3/14 (21%) | 9/14 | 7/14 | ['left', 'left'] | $0.362 |
| google/gemini-3.5-flash | cardiomegaly | 14 | 12/14 (86%) | 0.013 | 0/14 (0%) | 12/14 | 9/14 | ['no', 'no'] | $0.362 |
| google/gemini-3.5-flash | eff_size | 14 | 14/14 (100%) | 0.000 | 1/6 (17%) | 5/6 | 7/14 | [] | $0.362 |
| openai/gpt-6.1-terra | ptx | 20 | 14/20 (70%) | 0.115 | 4/20 (20%) | 10/20 | 16/20 | [None, None] | $0.185 |
| openai/gpt-6.1-terra | eff_side | 20 | 17/20 (85%) | 0.003 | 3/20 (15%) | 14/20 | 11/20 | [None, None] | $0.185 |
| openai/gpt-6.1-terra | cardiomegaly | 20 | 18/20 (90%) | 0.000 | 1/20 (5%) | 17/20 | 10/20 | ['indeterminate', 'unable to determine'] | $0.185 |
| openai/gpt-6.1-terra | eff_size | 20 | 18/20 (90%) | 0.000 | 5/20 (25%) | 13/20 | 12/20 | [None, None] | $0.185 |
| qwen/qwen3-vl-235b-a22b-instruct | ptx | 36 | 19/36 (53%) | 0.868 | 18/36 (50%) | 1/36 | 35/36 | ['no', 'no'] | $0.055 |
| qwen/qwen3-vl-235b-a22b-instruct | eff_side | 30 | 20/30 (67%) | 0.099 | 10/30 (33%) | 10/30 | 25/30 | ['right', 'right'] | $0.055 |
| qwen/qwen3-vl-235b-a22b-instruct | cardiomegaly | 30 | 25/30 (83%) | 0.000 | 3/30 (10%) | 22/30 | 18/30 | ['no', 'no'] | $0.055 |
| qwen/qwen3-vl-235b-a22b-instruct | eff_size | 30 | 20/30 (67%) | 0.099 | 10/30 (33%) | 10/30 | 25/30 | ['small', 'small'] | $0.055 |
| qwen/qwen3-vl-30b-a3b-instruct | ptx | 36 | 18/36 (50%) | 1.000 | 18/36 (50%) | 0/36 | 36/36 | [None, None] | $0.041 |
| qwen/qwen3-vl-30b-a3b-instruct | eff_side | 30 | 20/30 (67%) | 0.099 | 10/30 (33%) | 10/30 | 25/30 | ['left', 'left'] | $0.041 |
| qwen/qwen3-vl-30b-a3b-instruct | cardiomegaly | 30 | 26/30 (87%) | 0.000 | 3/30 (10%) | 23/30 | 17/30 | ['no', 'no'] | $0.041 |
| qwen/qwen3-vl-30b-a3b-instruct | eff_size | 30 | 16/30 (53%) | 0.856 | 13/30 (43%) | 3/30 | 29/30 | ['small', 'small'] | $0.041 |
