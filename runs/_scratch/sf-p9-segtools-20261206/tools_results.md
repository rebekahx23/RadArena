| task | method | n | acc true | acc decoy (vs true label) | changed true->decoy | majority-answer rate | AUC (true images) |
|---|---|---|---|---|---|---|---|
| cardiomegaly | seg CTR>0.5 (lung-union width) | 30 | 25/30 | 4/30 | 23/30 | 16/30 | 0.88 |
| cardiomegaly | seg CTR_sym>0.5 (midline width) | 30 | 23/30 | 9/30 | 18/30 | 18/30 | 0.87 |
| cardiomegaly | XRV full 'all' (OpenI-leaky) | 30 | 28/30 | 0/30 | 28/30 | 17/30 | 0.99 |
| cardiomegaly | XRV full 'chex' (no OpenI) | 30 | 25/30 | 4/30 | 23/30 | 16/30 | 0.92 |
| eff_side | XRV 'all' lower-zone crops L vs R | 30 | 21/30 | 13/30 | 14/30 | 18/30 | 0.80 |
| eff_side | XRV 'chex' lower-zone crops L vs R | 30 | 18/30 | 8/30 | 12/30 | 17/30 | 0.71 |
| eff_side | XRV 'all' whole-lung crops L vs R | 30 | 25/30 | 2/30 | 23/30 | 18/30 | 0.88 |
| eff_side | XRV 'chex' whole-lung crops L vs R | 30 | 25/30 | 3/30 | 24/30 | 16/30 | 0.86 |
| eff_side | seg geometry: shorter lung = effusion side | 30 | 25/30 | 6/30 | 19/30 | 18/30 | 0.94 |
| ptx | XRV full 'all' >0.5 | 34 | 21/34 | 16/34 | 9/34 | 28/34 | 0.71 |
| ptx | XRV full 'chex' >0.5 | 34 | 18/34 | 17/34 | 1/34 | 33/34 | 0.65 |
| ptx | XRV 'all' apical crops max(L,R) >0.5 | 34 | 15/34 | 22/34 | 17/34 | 20/34 | 0.43 |
| ptx | XRV 'chex' apical crops max(L,R) >0.5 | 34 | 18/34 | 15/34 | 3/34 | 33/34 | 0.47 |
| ptx | XRV 'all' whole-lung crops max(L,R) >0.5 | 34 | 21/34 | 18/34 | 9/34 | 28/34 | 0.71 |

Images: 93; segmentation failed (missing heart/lung) on 1: ['1339_IM-0218-1001.dcm.png']. CPU time per image (seg + 2 classifiers x 7 inputs): median 2.8s.
