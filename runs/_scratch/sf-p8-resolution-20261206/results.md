| model | variant | task | n | acc true | p vs 0.5 | acc decoy (vs true label) | changed true->decoy | majority-answer rate | prompt tok/call | cost/case (true+decoy) | spend |
|---|---|---|---|---|---|---|---|---|---|---|---|
| gemini-3-flash-preview | v0_p1_jpeg1024 | ptx | 36 | 23/36 | 0.132 | 15/36 | 8/36 | 31/36 | 1158 | $0.0012 | $0.163 |
| gemini-3-flash-preview | v0_p1_jpeg1024 | eff_side | 30 | 23/30 | 0.005 | 6/30 | 17/30 | 16/30 | 1172 | $0.0013 | $0.163 |
| gemini-3-flash-preview | v1_native_orig | ptx | 36 | 26/36 | 0.011 | 11/36 | 15/36 | 28/36 | 2286 | $0.0024 | $0.157 |
| gemini-3-flash-preview | v1_native_orig | eff_side | 30 | 22/30 | 0.016 | 6/30 | 16/30 | 15/30 | 2301 | $0.0024 | $0.157 |
| gemini-3-flash-preview | v1r_repeat | ptx | 36 | 26/36 | 0.011 | 11/36 | 15/36 | 28/36 | 2286 | $0.0024 | $0.085 |
| gemini-3-flash-preview | v2_crops | ptx | 36 | 24/36 | 0.065 | 13/36 | 11/36 | 30/36 | 3399 | $0.0031 | $0.209 |
| gemini-3-flash-preview | v2_crops | eff_side | 30 | 25/30 | 0.000 | 4/30 | 21/30 | 18/30 | 3428 | $0.0032 | $0.209 |
| gemini-3-flash-preview | v3_crops_clahe | ptx | 36 | 22/36 | 0.243 | 16/36 | 6/36 | 32/36 | 3413 | $0.0031 | $0.210 |
| gemini-3-flash-preview | v3_crops_clahe | eff_side | 30 | 23/30 | 0.005 | 6/30 | 17/30 | 18/30 | 3442 | $0.0033 | $0.210 |
| gemini-3-flash-preview | v4_tiles | ptx | 36 | 22/36 | 0.243 | 15/36 | 7/36 | 32/36 | 5619 | $0.0047 | $0.307 |
| gemini-3-flash-preview | v4_tiles | eff_side | 30 | 25/30 | 0.000 | 4/30 | 21/30 | 18/30 | 5626 | $0.0045 | $0.307 |
| gemini-3.5-flash | v0_p1_jpeg1024 | ptx | 14 | 9/14 | 0.424 | 4/14 | 5/14 | 12/14 | 1158 | $0.0062 | $0.362 |
| gemini-3.5-flash | v0_p1_jpeg1024 | eff_side | 14 | 12/14 | 0.013 | 3/14 | 9/14 | 7/14 | 1171 | $0.0077 | $0.362 |
| gemini-3.5-flash | v1_native_orig | ptx | 36 | 22/36 | 0.243 | 13/36 | 15/36 | 26/36 | 2286 | $0.0102 | $0.367 |
