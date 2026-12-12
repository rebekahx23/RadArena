# P9 segmentation tools: results

## Standalone tools (CPU)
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

## Gemini 3 Flash plain vs tool-augmented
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

## P9b pneumothorax: resnet50-res512-all
Sets (non-test, frontal): pos = 25 IU studies tagged Pneumothorax/Hydropneumothorax (0 whose report text negates it; 25 clean: 9 small, 8 moderate/large, rest unstated); neg_norm = 40 normal 'no pneumothorax'; neg_dev = 60 device-tagged studies without pneumothorax (1 with chest tube/drain in the text).

| comparison | n pos / n neg | AUC resnet50-res512-all | AUC densenet-all | AUC densenet-chex |
|---|---|---|---|---|
| all pos vs normal neg | 25 / 40 | 0.87 | 0.79 | 0.77 |
| clean pos vs normal neg | 25 / 40 | 0.87 | 0.79 | 0.77 |
| small pos vs normal neg | 9 / 40 | 0.91 | 0.82 | 0.68 |
| moderate/large pos vs normal neg | 8 / 40 | 0.76 | 0.83 | 0.82 |
| clean pos vs device neg (shortcut check) | 25 / 60 | 0.62 | 0.60 | 0.53 |
| device neg vs normal neg (should be 0.5 if no device shortcut) | 60 / 40 | 0.81 | 0.73 | 0.78 |
| chest-tube neg vs normal neg | 1 / 40 | 1.00 | 1.00 | 1.00 |

Mean predicted P(pneumothorax) by group:

| group | n | resnet50-res512-all | densenet-all | densenet-chex |
|---|---|---|---|---|
| pos clean | 25 | 0.049 | 0.321 | 0.138 |
| pos with device tag | 7 | 0.047 | 0.394 | 0.144 |
| pos without device tag | 18 | 0.050 | 0.293 | 0.136 |
| neg normal | 40 | 0.003 | 0.122 | 0.043 |
| neg device | 60 | 0.029 | 0.263 | 0.082 |
| neg chest tube | 1 | 0.156 | 0.585 | 0.532 |

P1 pneumothorax set (true vs opposite-label decoy, threshold 0.5 = XRV calibrated operating point):

| model | n | acc true | acc decoy (vs true label) | changed | majority-answer rate | AUC true |
|---|---|---|---|---|---|---|
| resnet50-res512-all | 36 | 18/36 | 18/36 | 0/36 | 36/36 | 0.91 |
| densenet-all | 36 | 24/36 | 17/36 | 15/36 | 26/36 | 0.76 |
| densenet-chex | 36 | 19/36 | 18/36 | 1/36 | 35/36 | 0.72 |

Caveats: n is small (AUC on ~20 positives has a 95% CI of roughly +/-0.1 or wider); resnet50-res512-all and densenet 'all' were trained on data including OpenI (= IU X-ray, these images), so their numbers are leakage-inflated upper bounds; 'chex' has no OpenI. Labels are report-derived.
Text-negated tagged positives (excluded from 'clean'): []

Threshold-free decoy test on P1 set: share of items where the true image's score is on the label side of its decoy's (positive item: true > decoy; negative item: true < decoy). 0.5 = no image signal.

- resnet50-res512-all: 31/36
- densenet-all: 23/36
- densenet-chex: 23/36
