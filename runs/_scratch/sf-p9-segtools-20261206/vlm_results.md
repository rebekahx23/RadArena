| task | arm | n | acc true | acc decoy (vs true label) | changed true->decoy | majority-answer rate | = shown tool answer (true / decoy) |
|---|---|---|---|---|---|---|---|
| cardiomegaly | plain image (P1) | 30 | 25/30 | 5/30 | 20/30 | 18/30 | 24/30 / 23/30 |
| cardiomegaly | image + seg tools | 30 | 25/30 | 3/30 | 24/30 | 16/30 | 28/30 / 27/30 |
| eff_side | plain image (P1) | 30 | 23/30 | 6/30 | 17/30 | 16/30 | 25/30 / 28/30 |
| eff_side | image + seg tools | 30 | 21/30 | 4/30 | 19/30 | 16/30 | 27/30 / 26/30 |
| eff_side_lung | image + seg tools (whole-hemithorax crops) | 30 | 26/30 | 4/30 | 22/30 | 17/30 | 27/30 / 29/30 |
| ptx | plain image (P1) | 34 | 21/34 | 15/34 | 6/34 | 30/34 | 29/34 / 32/34 |
| ptx | image + seg tools | 34 | 18/34 | 17/34 | 1/34 | 33/34 | 32/34 / 34/34 |

Tool-augmented arm spend: $0.459 (audited, SegmentedAudit ledger in audit-google__gemini-3-flash-preview/). Shown tool = {'cardiomegaly': 'seg CTR>0.5 (lung-union width)', 'eff_side': "XRV 'chex' lower-zone crops L vs R", 'ptx': "XRV full 'chex' >0.5", 'eff_side_lung': "XRV 'chex' whole-lung crops L vs R"}.
