# P12: RAD-DINO linear probes as checkable image tools (December 6)

**Question.** We froze a medical image encoder and trained a small head on it. Does it read findings that general VLMs miss, especially pneumothorax and effusion side? If so, it could be a deterministic tool for Blue, like the P9 tools.

**Short answer.**
- **Effusion side and cardiomegaly: yes.** The probes match or slightly beat every earlier method and are clearly image-dependent:
  - cardiomegaly 27/30, decoy 2/30;
  - effusion side 26/30, decoy 4/30.

  The margins over the P9 tools are 1–2 cases, which is within noise.
- **Pneumothorax: not cleanly.** With P1 held out strictly, the IU training pool has only 5 positives, and the probe is at chance (22/36). A pair-closed cross-fit lets the head train on the other P1 positives. With that, it beats chance and is image-dependent: 26/36 (p = 0.011), answer changed under decoy in 22/36. It finds every pneumothorax Gemini `detail="original"` found, plus 3–4 more. But it also flags 22 of 45 effusion films that have no pneumothorax. The exploratory `rd_hi_cm` head flags 10 of 45. So part of the signal is "abnormal film", not pneumothorax.

Code and raw outputs are in `runs/_scratch/sf-p12-raddino-20261206/`: `prep.py`, `embed_modal.py`, `labels.py`, `probe.py`, `ptx_controls.py`, `summarize.py`, `results.md`, `probe_results.json`, `ptx_controls.json`, and the logs. Embeddings are cached in `emb/` (3,587 films) and `emb_eval/` (9 films, test-only).

## Setup

- **Encoder.** `microsoft/rad-dino`, pinned at revision `110cbc18`.
  - Licence: MIT. The weights are public and not gated.
  - It is a self-supervised DINOv2 ViT-B/14 trained on 883k images from MIMIC-CXR, CheXpert, NIH, PadChest and BRAX. `training_images.csv` lists no OpenI images, so there is no IU leakage and no label supervision at all.
  - Second encoder for comparison: TorchXRayVision `densenet121-res224-chex` (CheXpert only), 1024-d pooled features.
- **Images.** Every IU frontal film except the S5 test studies and the eval v4 studies, which were never embedded: 3,587 films.
  - The P1 effusion sets include 9 eval v4 studies. Those were embedded separately, only so they could be scored as test items; they are in no training pool and no CV. Results without them are reported below.
  - Films were downsampled to a 1036 px longest side (JPEG q95) and encoded on Modal L4 (app `radarena-sf-p12-raddino`).
- **Image variants:**
  - `rd_cc`: the official processor (518 px short side, 518×518 centre crop, which cuts off the apices);
  - `rd_full`: the whole film at a 518 px short side, no crop;
  - `rd_hi`: the whole film at the pack size, about 1.6–2× the training resolution;
  - `rd_hemi`: the content bounding box split at its centre into patient-right and patient-left halves, with the left half mirrored, at 518 px width.

  For each variant we kept the CLS token, the patch mean (`_cm` = both concatenated) and a 6×6 grid of pooled patch tokens.
- **Labels.** IU MeSH tags plus report text, the same rules as P1 and P9b.
  - Pneumothorax: any Pneumothorax, Hydropneumothorax or Hemopneumothorax tag. Untagged studies whose text affirms a pneumothorax are dropped.
  - Cardiomegaly: unqualified, moderate or severe vs no tag. Mild and borderline are dropped.
  - Effusion side: per-hemithorax labels from the left, right and bilateral tags. Studies with no effusion give negatives for both sides.
  - Effusion size: small/mild vs moderate/large/severe.
- **Training pool.** 3,445 studies: the embedded films minus every P1 study (true and decoy, all four tasks) minus 40 held-out device-tagged studies with no pneumothorax, kept for the shortcut test. Pool counts:

  | label | pool n |
  |---|---|
  | cardiomegaly | 121 positive / 3,176 negative |
  | pneumothorax | **5 positive** |
  | effusion, left only | 10 |
  | effusion, right only | 5 |
  | effusion, bilateral | 37 |
  | effusion, moderate/large | **0** |

  The IU set has 26 non-test pneumothorax studies: 19 are in P1, 1 is in eval v4, and 5 are in the pool.
- **Heads.**
  - Logistic regression (class-balanced, C ∈ {0.001, 0.01, 0.1}; PCA to 256 dimensions for grid features).
  - One-hidden-layer MLP (256 units, dropout, positive-weighted BCE).
  - Model selection uses only 5-fold CV on the pool: AUC, with group folds by study for the hemithorax head. The threshold maximises balanced accuracy on the pool's out-of-fold scores. The CV-selected head is the primary result; other rows are exploratory.
- **Test.** The P1 sets, scored against P1's fixed decoy pairing:
  - accuracy on the true image;
  - accuracy under the decoy, scored against the true label;
  - "changed": the answer differs between true and decoy;
  - "pair": the true image scores further toward its own label than its decoy does;
  - AUC on the true images.

  Effusion side is called as left if p(left hemithorax) > p(right hemithorax).
- **Cross-fit (pneumothorax and effusion size only).** The pool cannot support these, so this analysis is secondary:
  - The P1 items are split into 6 stratified folds.
  - Each fold's model trains on the pool plus P1 items that are outside both the fold and the fold's decoys.
  - Each fold sets its threshold by inner CV.
  - The model then scores that fold's true and decoy images.

  The configuration list was fixed before any cross-fit result was seen. The primary configuration is the one picked by strict pool CV.

## Results

p is a two-sided binomial test against 0.5. P1, P8 and P9 rows are copied from `SPECIAL_FORCES_LOG.md`.

| finding | method | acc true | acc decoy | changed | pair | AUC |
|---|---|---|---|---|---|---|
| cardiomegaly | Gemini 3 Flash, plain (P1) | 25/30 | 5/30 | 20/30 | – | – |
| cardiomegaly | seg CTR > 0.5 (P9) | 25/30 | 4/30 | 23/30 | – | 0.88 |
| cardiomegaly | XRV chex classifier output (P9) | 25/30 | 4/30 | 23/30 | – | 0.92 |
| cardiomegaly | **RAD-DINO `rd_cc_cm` + LR (CV-selected)** | **27/30** (p < 0.001) | **2/30** | **25/30** | 30/30 | 0.95 |
| cardiomegaly | XRV-chex features + LR (same protocol) | 27/30 | 3/30 | 26/30 | 28/30 | 0.93 |
| eff side | Gemini 3 Flash, plain (P1) | 23/30 | 6/30 | 17/30 | – | – |
| eff side | Gemini, native crops (P8 v2) | 25/30 | 4/30 | 21/30 | – | – |
| eff side | XRV chex, whole-hemithorax crops (P9) | 25/30 | 3/30 | 24/30 | – | 0.86 |
| eff side | seg geometry (P9) | 25/30 | 6/30 | 19/30 | – | 0.94 |
| eff side | Gemini + hemithorax tool (P9, post hoc) | 26/30 | 4/30 | 22/30 | – | – |
| eff side | **RAD-DINO hemithorax head `rd_hemi_cm` + LR (CV-selected)** | **26/30** (p < 0.001) | **4/30** | 22/30 | 27/30 | **0.95** |
| eff side | XRV-chex hemithorax features + LR | 25/30 | 6/30 | 23/30 | 26/30 | 0.91 |
| ptx | Gemini 3 Flash, 1024 px (P1/P8 v0) | 23/36 | 15/36 | 8/36 | – | – |
| ptx | Gemini 3 Flash, `detail="original"` (P8 v1) | 26/36 (p = 0.011) | 11/36 | 15/36 | – | – |
| ptx | XRV `resnet50-res512-all` > 0.5 (P9b; OpenI-leaky) | 18/36 | 18/36 | 0/36 | 31/36 | 0.91 |
| ptx | RAD-DINO, strict hold-out (5 positives), `rd_cc_cls` LR (CV-selected) | 22/36 (p = 0.24) | 15/36 | 15/36 | 23/36 | 0.68 |
| ptx | **RAD-DINO cross-fit, same config (primary)** | **26/36** (p = 0.011) | **8/36** | **22/36** | 30/36 | 0.83 |
| ptx | RAD-DINO cross-fit `rd_cc_cm` LR C=0.01 (exploratory) | 29/36 | 8/36 | 23/36 | 30/36 | 0.80 |
| ptx | RAD-DINO cross-fit `rd_hi_cm` LR C=0.01 (exploratory) | 28/36 | 9/36 | 21/36 | 31/36 | 0.81 |
| ptx | XRV-chex features, cross-fit (exploratory) | 19/36 | 15/36 | 14/36 | 20/36 | 0.61 |
| eff size | Gemini 3 Flash, plain (P1) | 25/30 | 7/30 | – | – | – |
| eff size | RAD-DINO cross-fit `rd_full_cm` LR | 24/30 | 9/30 | 15/30 | 27/30 | 0.81 |
| eff size | XRV-chex features, cross-fit | 26/30 | 6/30 | 22/30 | 27/30 | 0.91 |

Notes on the table:
- **Cardiomegaly.** Every RAD-DINO configuration scored 21–27/30. The CV-selected one was also the best on test, which was luck.
- **Effusion side.** Without the eval-v4-linked items, the selected head scores 17/19 true and 0/19 decoy. Out-of-fold side accuracy on the pool's 15 unilateral effusions is 12/15. A whole-image 6×6 grid split into halves is worse (18–23/30), so a real hemithorax crop matters, as P9 found.
- **Effusion size.** RAD-DINO adds nothing over Gemini here. The hemithorax effusion probability used as a size score, with no size training, gives AUC 0.75.

### Pneumothorax shortcut controls (cross-fit models)

All negatives here are held out from every training set. A flag means the score is above that fold's threshold. Gemini v1 found 9 of the 18 positives.

| head | ptx positives flagged | normal flagged (P1 neg) | device, no ptx (40) | P1 cardiomegaly (15) | P1 effusion (45) | AUC pos vs device | AUC pos vs effusion | Gemini v1 hits also found |
|---|---|---|---|---|---|---|---|---|
| `rd_cc_cls` LR (primary) | 13/18 | 5/18 | 17/40 | 1/15 | 22/45 | 0.74 | 0.70 | 9/9, + 2482, 2827, 465, 64 |
| `rd_cc_cm` LR | 13/18 | 2/18 | 10/40 | 1/15 | 17/45 | 0.75 | 0.71 | 9/9, + 4 |
| `rd_hi_cm` LR | 12/18 | 2/18 | **3/40** | 1/15 | 10/45 | **0.84** | **0.82** | 9/9, + 3 |
| XRV-chex features LR | 6/18 | 5/18 | 6/40 | 3/15 | 18/45 | 0.61 | 0.43 | 3/9 |

Sensitivity by tagged size for the primary head: large 2/2, moderate 4/5, small 2/4, unstated 5/7.

Other checks:
- **Strict-pool model.** Positives vs held-out device negatives give AUC 0.54. Out-of-fold on the pool, positives score below device-tagged negatives (AUC 0.37). With 5 positives, that model is mostly noise.
- **Aspect ratio.** Film aspect ratio does not separate positives from normals (AUC 0.49) or from device films (0.57).
- **Comparison with XRV res512.** P9b's leaky `resnet50-res512-all` fell to AUC 0.62 for positives vs device films. RAD-DINO's cross-fit heads hold 0.74–0.84 there.

## Verdict

1. **Is it above chance on pneumothorax and image-dependent?**
   - **Strict hold-out, as specified: no.** With 5 pool positives, the probe scores 22/36 (p = 0.24).
   - **Cross-fit, which trains on the other P1 positives: yes.** It scores 26/36 (p = 0.011), changes its answer under decoy in 22/36 cases (Gemini v1: 15/36), and ranks the true image above its decoy in 30/36 pairs.
   - **How it compares with Gemini v1.** Its hits are a strict superset of Gemini v1's (12–13 of 18 positives, against 8–9), and it beats the device shortcut better than any earlier tool.
   - **Weaknesses.** It flags 5 of 18 normal films (Gemini flags 0) and about half of the effusion films. The less pre-specified `rd_hi_cm` head is cleaner (2/18 normals, 3/40 device films, 10/45 effusion films), but it was not CV-selected.
   - **How solid this is.** The evidence rests on 18 positives, one fold split and source-report labels. With n = 18 per class, the 95% interval on AUC 0.83 is roughly ±0.14.
2. **Should it be a Blue tool?**
   - **Effusion side: yes.** Use the hemithorax probe as a precomputed input, `side_effusion_score(image) -> {p_right, p_left}`. It is as good as or better than the P9 XRV hemithorax tool, and it has no OpenI exposure.
   - **Cardiomegaly: optional.** The probe gives the best numbers so far (27/30, decoy 2/30), but the P9 CTR is nearly as good and a human can read it.

   One frozen encoder (MIT, about 350 MB) plus a few kB of logistic weights can serve both tools. The scores are deterministic, can be recomputed on CPU and can be tied to image and weight hashes, so a grader can check them.
   - **Pneumothorax: not as a verdict tool.** At most, use it as logged supporting evidence for "remove or contradict a real pneumothorax" edits, alongside Gemini `detail="original"`. Its hits include Gemini's and it adds 3–4. Never let it decide alone: it flags abnormal films without a pneumothorax. Retraining on the full IU set (24 usable positives) would remove the held-out test entirely. A real pneumothorax probe needs external positives (SIIM-ACR, whose Kaggle terms the user must accept) and a fresh IU test.
3. **What it does not fix.** Effusion size: RAD-DINO is no better than Gemini on it. Small apical pneumothorax: 2 of 4 small cases found.

## Spend and housekeeping

- **Modal:** $0.82 for `radarena-sf-p12-raddino` (billing report, 03:00–04:00 PST). This covers 4 short ephemeral runs:
  - a 6-image smoke test;
  - a first full run that hit L4 preemptions and was stopped with 11/36 chunks saved;
  - a resumed run of 4 L4s for about 5 minutes;
  - the 9 test-only films.

  Encoding costs about 0.35 s per film on L4 for all 5 variants plus XRV.
- All four apps are `stopped` (checked with `modal app list --json`). The other agent's apps (bakeoff, medgemma27b, p13, p14) were not touched.
- No OpenRouter calls and no commits. The probes ran locally on CPU and cost nothing.
