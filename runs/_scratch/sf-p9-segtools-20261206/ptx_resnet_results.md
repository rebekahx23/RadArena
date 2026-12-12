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
