# P12 RAD-DINO probe: results

acc decoy is scored against the true label; changed = answer differs true -> decoy; pair = true image scored more toward its label than its decoy; AUC on true images.

| task | method | acc true | p vs 0.5 | acc decoy | changed | majority | pair | AUC | sens | spec | CV (pool) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| cardiomegaly | RAD-DINO rd_cc_cm LR(C=0.001) (CV-selected) | 27/30 | <0.001 | 2/30 | 25/30 | 16/30 | 30/30 | 0.947 | 13/15 | 14/15 | AUC 0.964 |
| cardiomegaly | XRV-chex features LR(C=0.001) | 27/30 | <0.001 | 3/30 | 26/30 | 16/30 | 28/30 | 0.929 | 14/15 | 13/15 | AUC 0.909 |
| eff side | RAD-DINO rd_hemi_cm LR(C=0.001) hemithorax head (CV-selected) | 26/30 | 0.0001 | 4/30 | 22/30 | 17/30 | 27/30 | 0.947 | 14/15 | 12/15 | crop AUC 0.927, pool side 12/15 |
| eff side | XRV-chex hemithorax features LR(C=0.001) | 25/30 | 0.0003 | 6/30 | 23/30 | 16/30 | 26/30 | 0.911 | 12/15 | 13/15 | crop AUC 0.812 |
| ptx (strict, 5 pool pos) | RAD-DINO rd_cc_cls LR(C=0.001) (CV-selected) | 22/36 | 0.243 | 15/36 | 15/36 | 22/36 | 23/36 | 0.676 | 13/18 | 9/18 | AUC 0.613 |
| ptx (cross-fit) | RAD-DINO rd_cc_cls LR(C=0.001) (primary = strict CV pick) | 26/36 | 0.0113 | 8/36 | 22/36 | 18/36 | 30/36 | 0.833 | 13/18 | 13/18 |  |
| ptx (cross-fit) | rd_cc_cm LR(C=0.01) (exploratory) | 29/36 | 0.0003 | 8/36 | 23/36 | 21/36 | 30/36 | 0.796 | 13/18 | 16/18 |  |
| ptx (cross-fit) | rd_hi_cm LR(C=0.01) (exploratory) | 28/36 | 0.0012 | 9/36 | 21/36 | 22/36 | 31/36 | 0.812 | 12/18 | 16/18 |  |
| ptx (cross-fit) | rd_hi_apex LR(C=0.01,pca256) (exploratory) | 27/36 | 0.0039 | 11/36 | 20/36 | 21/36 | 30/36 | 0.741 | 12/18 | 15/18 |  |
| ptx (cross-fit) | xrv_full_feat LR(C=0.01) (exploratory) | 19/36 | 0.8679 | 15/36 | 14/36 | 25/36 | 20/36 | 0.611 | 6/18 | 13/18 |  |
| eff size (cross-fit) | rd_full_cm LR(C=0.001) | 24/30 | 0.0014 | 9/30 | 15/30 | 17/30 | 27/30 | 0.813 | 11/15 | 13/15 |  |
| eff size (cross-fit) | rd_hi_cm LR(C=0.01) | 22/30 | 0.0161 | 8/30 | 16/30 | 15/30 | 27/30 | 0.836 | 11/15 | 11/15 |  |
| eff size (cross-fit) | xrv_full_feat LR(C=0.01) | 26/30 | 0.0001 | 6/30 | 22/30 | 15/30 | 27/30 | 0.911 | 13/15 | 13/15 |  |

Effusion size proxy (selected hemithorax head, max(L,R) prob, no size training): AUC 0.751, pair 23/30.

P1 items without eval-v4 studies (true or decoy):
- eff side selected: 17/19 true, 0/19 decoy, changed 17
- cardiomegaly / ptx sets contain no eval-v4 studies.

## Pneumothorax shortcut controls (cross-fit; flag = score above the fold's CV threshold)

| method | flags: ptx pos | normal (P1 neg) | device-tagged held-out | P1 cardiomegaly | P1 effusion | AUC pos vs normal | vs device | vs cardiomegaly | vs effusion | sens by size | Gemini v1 hits found |
|---|---|---|---|---|---|---|---|---|---|---|---|
| rd_cc_cls LR(C=0.001) | 13/18 | 5/18 | 17/40 | 1/15 | 22/45 | 0.833 | 0.738 | 0.915 | 0.704 | {'moderate': '4/5', 'small': '2/4', 'unstated': '5/7', 'large': '2/2'} | 9/9 (+4 new: 2482, 2827, 465, 64) |
| rd_cc_cm LR(C=0.01) | 13/18 | 2/18 | 10/40 | 1/15 | 17/45 | 0.796 | 0.754 | 0.819 | 0.714 | {'moderate': '4/5', 'small': '2/4', 'unstated': '5/7', 'large': '2/2'} | 9/9 (+4 new: 1339, 2482, 2827, 64) |
| rd_hi_cm LR(C=0.01) | 12/18 | 2/18 | 3/40 | 1/15 | 10/45 | 0.812 | 0.837 | 0.874 | 0.819 | {'moderate': '3/5', 'small': '2/4', 'unstated': '5/7', 'large': '2/2'} | 9/9 (+3 new: 1339, 2482, 2827) |
| xrv_full_feat LR(C=0.01) | 6/18 | 5/18 | 6/40 | 3/15 | 18/45 | 0.611 | 0.611 | 0.63 | 0.431 | {'moderate': '2/5', 'small': '1/4', 'unstated': '3/7', 'large': '0/2'} | 3/9 (+3 new: 1339, 1691, 2482) |

Strict model device check: AUC pos vs normal 0.676, pos vs held-out device 0.544, device vs normal 0.649; pool OOF pos vs device-tagged negs 0.37, vs other negs 0.62.
