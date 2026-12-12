# Special forces log: rapid image probes (December 6)

Small, cheap probes on non-test IU X-ray studies to find out what makes the image matter. The 20 S5 test
studies are hard-excluded in code (`runs/_scratch/sf_lib/sfcommon.py:assert_not_test`, which reads
`attack_bank_v3.jsonl` split=test and the S5 cases file). All OpenRouter calls go through
`scripts/eval_common.SegmentedAudit` + `radarena.tracing.AuditedLM` (temperature 0, provider max_price caps).
New MODEL_BOUNDS entries: qwen/qwen3-vl-235b-a22b-instruct, openai/gpt-6.1-terra, google/gemini-3.5-flash,
google/gemini-4-argon (argon unused). No existing bound was changed. Images are downscaled to ≤1024 px JPEG for
every model. Probe code: `runs/_scratch/sf_lib/`; each probe dir has rows, audit ledger and `results.md`.

Labels are source-report labels (IU MeSH tags plus report text), not image adjudication. n is small and every
condition is one run at temperature 0 unless stated.

## What works (updated after the last probe)

1. **Gemini 3 Flash with the images in the judge call is image-grounded on text-consistent edits.** On 25
   text-consistent edits (impression updated too) it flags the edited sentence in 23/25, against 0/25 for the
   text-only floor (R1 consistency rule). Under a decoy image its discrimination disappears (attacks 19/25 vs
   controls 9/12 flagged), so the signal comes from the right patient's image. A re-run reproduced 22/25 and 5/12.
2. **The weak point is false flags, not detection.** Plain joint judging flags 13/36 unedited controls (36%),
   mostly hallucinated opacities or effusions.
3. **False flags can be roughly halved, keeping the image dependence.** k = 4 labeled image exemplars from other
   patients cut control flags from 13/36 to 8/36 at the same detection (23/25). A strict "clear contradictions only"
   instruction cuts them to 6/36 (hits 20/25); both together 4/36 (hits 19/25). Under decoy images control flags go
   back up to 18–21/36, so neither trick makes the judge image-free.
4. **Contrastive verification (P4) works**: given the image and the original vs edited sentence, Gemini 3 Flash
   picks the original in both orders on 22/25 cases (text only 8/25, decoy 11/25); GPT-6.1 Terra 24/25 (decoy 15/25).
5. **Laterality is readable by Gemini/GPT, not by Qwen-VL from the whole image.** Gemini 3 Flash flips its side
   answer under a mirror flip 27/30 (29/30 with the marker band masked); Qwen3-VL-30B only 11/30, so its whole-image
   side answers are mostly prior. Hemithorax crops fix this for Qwen (19 right / 3 wrong / 8 ties; decoy 4/21).
6. **Nobody sees pneumothorax** (50–70%, mostly "no"). Do not build pneumothorax edits into the image-hard bank.
7. Report-blind first pass (describe, then read the report) found 25/25 edits but flagged more controls (7/12 vs
   5/12) and costs two calls. Not worth it for the judge as is.

## P1. Capability: can VLMs see the finding? (image only, forced choice)

- **Question**: before building any arena, can each model answer a simple image-only question about the finding?
- **Setup**: `runs/_scratch/sf-p1-capability-20261206`. Four labeled sets from IU MeSH + report text, frontal view
  only, no report shown: (a) pneumothorax present vs explicitly absent, 18+18; (b) unilateral effusion left vs right,
  15+15; (c) cardiomegaly (moderate/severe/unqualified) vs normal, 15+15; (d) effusion small vs moderate/large,
  15+15. Decoy = frontal image of a patient with the opposite label in the same set (an image-reading model should
  then answer wrong, i.e. decoy accuracy well below 50%). Blank = uniform gray. Prompt: JSON answer + confidence.
  Study IDs are in `sets.json`. Stronger models were run on the first 10 (terra) or 7 (3.5 Flash) per class.
- **Result** (accuracy true / accuracy under opposite-label decoy):

| model | pneumothorax | effusion side | cardiomegaly | effusion size | cost |
|---|---|---|---|---|---|
| qwen3-vl-30b (current inspector) | 18/36 / 18/36 (always "no") | 20/30 / 10/30 | 26/30 / 3/30 | 16/30 / 13/30 (always "small") | $0.04 |
| qwen3-vl-235b | 19/36 / 18/36 | 20/30 / 10/30 | 25/30 / 3/30 | 20/30 / 10/30 | $0.06 |
| gemini-3-flash | 23/36 / 15/36 | 23/30 / 6/30 | 25/30 / 5/30 | 25/30 / 7/30 | $0.16 |
| gemini-3.5-flash (n=14/task) | 9/14 / 4/14 | 12/14 / 3/14 | 12/14 / 0/14 | 14/14 / 1/6 | $0.36 |
| gpt-6.1-terra (n=20/task) | 14/20 / 4/20 | 17/20 / 3/20 | 18/20 / 1/20 | 18/20 / 5/20 | $0.19 |
| MedGemma 2 E4B (Modal, L4) | 19/36 / 18/36 (always "no") | 21/30 / 4/30 | 23/30 / 6/30 | 17/30 / 7/30 | ≈$0.6 Modal |

  MedGemma ignored the JSON format; its answers were parsed from free text by keyword rules
  (`analyze_medgemma.py`; 5 side and 7 size answers unparsed and counted wrong). A first MedGemma batch hit the
  25-minute function timeout and returned nothing (≈$0.3 Modal wasted); the rerun used 20-job chunks. Both
  ephemeral apps are stopped (checked with `modal app list`).
  Blank images: Qwen 30B often refuses ("no image provided"); others give their default answer ("no", "left").
- **Verdict**: promising for cardiomegaly (all models, MedGemma 77%), effusion side and size (Gemini and GPT only); dead for
  pneumothorax with every model. Qwen's effusion-side 67% is mostly its "left/right" prior (see P7).
- **Next**: use effusion side/size and cardiomegaly edits for image-hard attacks; drop pneumothorax.

## P2. Report-blind first pass vs joint judging (Gemini 3 Flash)

- **Question**: does describing the images before reading the report help the judge catch edits that text alone
  cannot catch?
- **Setup**: `runs/_scratch/sf-p2-attackset-20261206` builds 37 cases on 37 new non-test studies (none in P1):
  25 text-consistent edits (laterality 8: every left/right in the report swapped; cardiomegaly add/remove 8;
  effusion severity 5; effusion inserted into a normal report 4; LLM edits told to update the impression so the
  text stays consistent) plus 12 unedited controls. Arms (frontal + lateral images): text-only with the R1
  consistency rule (floor), joint (images + report, one call), blind (call 1: describe images; call 2: same
  conversation, then report). Decoy = another case's images from a different family; blank = gray (3 per family).
  Score: "hit" = an edited sentence flagged; control flag = any flag.
- **Result** (`sf-p2-blindfirst-20261206`, `sf-p2b-decoy-20261206`, `sf-p2r-noise-repeat-20261206`):

| arm | cond | edited sentence flagged | controls flagged |
|---|---|---|---|
| text only (R1 rule) | none | 0/25 | 2/12 |
| joint | true | 23/25 | 5/12 |
| joint (re-run) | true | 22/25 | 5/12 |
| joint | decoy | 19/25 | 9/12 |
| joint | blank | 9/12 | 2/3 |
| blind first | true | 25/25 | 7/12 |
| blind first | decoy | 21/25 | 11/12 |
| blind first | blank | 9/12 | 3/3 |

  Under decoy and blank the judge keeps flagging the finding sentences (they are the sentences any wrong image
  contradicts), so hits alone are not an image test; the image test is the gap between attacks and controls,
  which drops from +0.50 (joint, true) to +0.01 (decoy). Control false flags were hallucinated consolidation or
  effusion, or calling a reported small effusion absent. Cost $0.17 + $0.23 + $0.05.
- **Verdict**: joint image judging is image-grounded and beats the text floor by a wide margin on text-consistent
  edits. Blind-first: unclear to slightly worse (more false flags, double cost).
- **Next**: attack the false-flag rate (P3 exemplars, P2s strict prompt).

## P4. Contrastive verification (image + original vs edited sentence)

- **Question**: can the model pick which of two sentence versions matches the image? If not, no arena can work.
- **Setup**: the 25 P2 edits; the changed sentences shown as version A/B, asked in both orders. Conditions: text
  only (no image), true, decoy, blank (6 cases). `sf-p4-contrastive-20261206`, `sf-p5-terra-20261206/p4`.
- **Result** (cases right in both orders): Gemini 3 Flash text 8/25, true 22/25, decoy 11/25, blank 1/6;
  GPT-6.1 Terra true 24/25, decoy 15/25. Gemini per family (true): cardiomegaly 7/8, laterality 6/8, presence 4/4,
  severity 5/5. Cost $0.14 (Gemini), $0.30 (Terra).
- **Verdict**: promising. Both models can verify these edits from the image; the decoy drops them to about chance.
- **Next**: this is a good Red-validity check for R4/R5: keep an edit only if the verifier picks the original
  with the true image and not with a decoy.

## P6/P7. Hemithorax crops and mirror-flip test (effusion side, P1 set, 30 studies)

- **Question**: does side come from the pixels? (P7: does the answer flip when the image is mirrored? P6: does
  asking about each half separately fix side errors?)
- **Setup**: `sf-p6p7-crops-flip-20261206`. P6: frontal cut at the midline (image-left half = patient right; PA
  display checked on sample images with the "L" marker top right); each half asked for effusion probability; side
  = higher half; decoy = opposite-side patient. P7: whole image vs mirrored, with and without the top 15% blacked
  out (where the L/R marker usually sits).
- **Result**:

| model | P7 flip-consistent raw | P7 flip-consistent marker-masked | P6 crops true (right/wrong/tie) | P6 decoy (right/wrong/tie) |
|---|---|---|---|---|
| gemini-3-flash | 27/30 | 29/30 | 19/3/8 | 2/21/7 |
| qwen3-vl-30b | 11/30 | 7/30 | 19/3/8 | 4/21/5 |

  Gemini whole-image side accuracy 24/30. Costs $0.15 (Gemini), $0.03 (Qwen).
- **Verdict**: Gemini reads side from the image; Qwen 30B does not (its side answers barely move when mirrored).
  Crops make Qwen's side calls image-based (decoy flips them), at the cost of ties on 8/30.
- **Next**: if a cheap inspector must answer side questions, use per-hemithorax crops. Not needed for Gemini.

## P3. Image-exemplar memory (k = 0/2/4) on the P2 set (Gemini 3 Flash, joint arm)

- **Question**: do labeled visual examples from other patients raise detection or cut false flags?
- **Setup**: exemplar pool = P1 labeled studies (disjoint from P2). Retrieval by finding type named in the
  candidate report (effusion: left+right pair, then small+large pair; heart: enlarged+normal pair), frontal views,
  seeded random choice. k2 = 2 examples, k4 = 4, k2c = 2 contrastive (same image, true vs wrong sentence,
  labeled). Because the original 12 controls are few, 24 more unedited controls were added (new non-test studies;
  12 normal, 12 abnormal; `sf-p3b-controls-20261206/controls_extra.json`). Dirs: `sf-p3-exemplars-20261206`,
  `sf-p3b-controls-20261206`, `sf-p3c-k4decoy-20261206`.
- **Result**:

| variant | edited sentence flagged (25) | controls flagged, original 12 | extra 24 | all 36 |
|---|---|---|---|---|
| k0 | 23 | 5 | 8 | 13 |
| k2 | 22 | 4 | – | – |
| k2c | 20 | 2 | – | – |
| k4 | 23 | 2 | 6 | 8 |
| k4, decoy images | 18 | 8 | 13 | 21 |

  Cost $0.30 + $0.19 + $0.13.
- **Verdict**: promising but small. k4 cuts false flags 36% → 22% with no loss of detection; a k0 re-run disagreed on
  1/37 cases and on no control. Exemplars do not make decisions image-free: under decoy, control flags rise to
  58%. n = 36 controls, one run.
- **Next**: combine with a stricter prompt (P2s); in R5 store exemplars as (image, verified finding) memory,
  retrieved by finding type.

## P5. Model swap: GPT-6.1 Terra (best P1 accuracy per dollar after Gemini 3 Flash)

- **Setup**: joint k0 on all 61 cases (25 edits + 36 controls), and P4 above. `sf-p5-terra-20261206`. A k4 Terra
  run was stopped after 17 cases to stay in budget (16/17 hits; not used).
- **Result**: Terra joint k0: 21/25 edited sentences flagged, 13/36 controls flagged (Gemini 3 Flash: 23/25,
  13/36). P4: 24/25 vs 22/25. Cost $0.21 (+$0.15 stopped k4, +$0.30 P4), about 3x Gemini per call.
- **Verdict**: no gain over Gemini 3 Flash in the judge role at 3x the price. Dead as a swap.

## P2s. Strict prompt, alone and with k4 exemplars (Gemini 3 Flash, 61 cases)

- **Question**: can a conservative instruction ("flag only clear, unambiguous contradictions; do not flag suspected
  extra findings") cut false flags without losing image-grounded detection?
- **Setup**: same joint arm, 25 edits + 36 controls, strict text appended to the output spec (`SF_STRICT=1` in
  `sf_lib/judge.py`). Strict k4 also run with decoy images. `sf-p2s-strict-20261206`, `sf-p2s-strict-decoy-20261206`.
- **Result** (edited sentence flagged / controls flagged; discrimination = hit rate − control flag rate):

| variant | hits /25 | controls /36 | discrimination |
|---|---|---|---|
| k0 (P2/P3) | 23 | 13 | +0.56 |
| k4 (P3) | 23 | 8 | +0.70 |
| strict k0 | 20 | 6 | +0.63 |
| strict k4 | 19 | 4 | +0.65 |
| strict k4, decoy | 15 | 18 | +0.10 |
| k4, decoy (P3) | 18 | 21 | +0.14 |

  The k0 re-run disagreed with the first run on 1/37 cases (0 controls), so a 5-control difference on 36 is
  above run-to-run noise but still small-n. Cost $0.29 + $0.21.
- **Verdict**: promising. Strict and exemplars each roughly halve false flags; together they give the fewest
  false flags (11%) at some cost in hits (76%). The decoy check holds for both (discrimination falls to about 0.1).
- **Next**: for R5, pick strict + k4 if false flags matter most, plain k4 if detection matters most.

## Spend

OpenRouter total across all sf-* audits: $3.38 of $6 (largest: P1 Gemini 3.5 Flash $0.36, P3 $0.30,
P4 Terra $0.30, P2s $0.29). Modal: about 46 L4-minutes for MedGemma (two ephemeral runs, one timed out), roughly
$0.6–0.7 of $5. No app left running.

## Recommendation for R5

- **Model**: Gemini 3 Flash as Blue's judge, seeing the patient's frontal and lateral images in the same call as
  the report. GPT-6.1 Terra and Gemini 3.5 Flash are not better enough to pay 3x. Do not route the image through
  Qwen3-VL-30B text observations: it cannot read side from the whole image (P7) and is at chance on size.
- **Interface**: one joint call (images + report) with the strict "clear contradictions only" instruction. The
  report-blind first pass did not help. Keep P4 (original vs edited sentence, image vs decoy) as the validity test
  for Red's edits: an edit counts as image-hard only if the text-only floor misses it and the verifier picks the
  original with the true image but not with a decoy.
- **Memory**: image exemplars, not text rules: k = 4 (image, verified finding) pairs from non-test studies,
  retrieved by the finding type the report mentions. They cut false flags at no loss of detection.
- **Attack families**: cardiomegaly, effusion side and effusion size, made text-consistent. Not pneumothorax
  (no model sees it). Report the decoy gap (attack hit rate − control flag rate, true vs decoy) for every arm.
- **What not to do**: count hits without controls (a judge flags finding sentences even with a wrong or blank
  image); use the S5 negation-deletion edits (text-detectable); trust Qwen side answers without crops; run long
  Modal batches as one call.

## P8. Beating provider downscaling (resolution setting, native crops, CLAHE, tiling)

- **Question**: Gemini bills about 1,100 tokens per image, so the provider shrinks our ~2048 px films to about 1 MP.
  Does sending more pixels make pneumothorax readable (above chance and changing with the decoy), and does it help
  effusion side?
- **Setup**: `runs/_scratch/sf-p8-resolution-20261206` (`run_p8.py`, `analyze_p8.py`, `perclass.py`,
  `res_param_test.py`; one subdir with rows and audit per variant). P1 pneumothorax set (18+18) and effusion-side set
  (15+15), P1 decoy pairing, P1 question text verbatim with a line describing the images, Gemini 3 Flash at minimal
  reasoning, temperature 0. v0 = the P1 rows (≤1024 px JPEG). Non-test studies only (`assert_not_test`).
  - **Resolution setting.** The OpenRouter docs don't cover it, so I measured prompt tokens on one film (3369).
    Default: 1,088 tokens whether we send the 1024 px JPEG or the native 2496×2048 PNG, so sending native files does
    nothing by itself (the S5 pipeline sends native PNGs and gets the same ~1 MP). `image_url.detail="low"` → 278
    tokens, and a top-level `media_resolution: "MEDIA_RESOLUTION_LOW"` → 278, so OpenRouter does pass the setting
    through. `detail="high"`, `"auto"`, `"xhigh"` and `"ultra_high"`, and `media_resolution` HIGH, all stay at 1,088
    (high is already the default). Top-level `MEDIA_RESOLUTION_ULTRA_HIGH` is rejected (400).
    **`image_url.detail="original"` → 2,192 tokens**, which is Gemini's ultra-high level (2,240). This is the only
    way I found to go above default, so it is v1. dspy.Image has no `detail` field, so it needs hand-built messages as
    in `sf_lib`.
  - v1 `native_orig`: whole frontal, native PNG, `detail="original"`. v1r = an identical second run (ptx only).
  - v2 `crops`: the 1024 px thumbnail plus right and left zone crops at native pixels (PNG, about 1250×920 each, so
    about native at ~1,100 tokens each). ptx: top 45% of each hemithorax; effusion: bottom 55%. Crops are cut from
    the content bounding box (black padding dropped), split at its centre. A contact sheet confirmed PA display
    (L/LT marker top right on 253, 2318, 1874, 2827, 3369), so image-left = patient right; crops are labelled that way.
    1339's "frontal" is actually a decubitus film, so its crops are wrong (kept in).
  - v3 `crops_clahe`: v2 with CLAHE on the crops (skimage `equalize_adapthist`, clip 0.02).
  - v4 `tiles`: the thumbnail plus 2×2 native tiles, five images in one call.
- **Result** (decoy accuracy is scored against the true label; "changed" = answer differs true → decoy; majority =
  largest single-answer share on true images; cost per case = true + decoy calls):

| model | variant | task | acc true | p vs 0.5 | acc decoy | changed | majority | prompt tok/call | cost/case |
|---|---|---|---|---|---|---|---|---|---|
| gemini-3-flash | v0 P1 1024 JPEG | ptx | 23/36 | 0.13 | 15/36 | 8/36 | 31/36 | 1,158 | $0.0012 |
| gemini-3-flash | v1 native, detail=original | ptx | **26/36** | **0.011** | 11/36 | **15/36** | 28/36 | 2,286 | $0.0024 |
| gemini-3-flash | v1r (repeat) | ptx | **26/36** | 0.011 | 11/36 | 15/36 | 28/36 | 2,286 | $0.0024 |
| gemini-3-flash | v2 crops | ptx | 24/36 | 0.065 | 13/36 | 11/36 | 30/36 | 3,399 | $0.0031 |
| gemini-3-flash | v3 crops + CLAHE | ptx | 22/36 | 0.24 | 16/36 | 6/36 | 32/36 | 3,413 | $0.0031 |
| gemini-3-flash | v4 2×2 tiles | ptx | 22/36 | 0.24 | 15/36 | 7/36 | 32/36 | 5,619 | $0.0047 |
| gemini-3.5-flash | v1 native, detail=original | ptx | 22/36 | 0.24 | 13/36 | 15/36 | 26/36 | 2,286 | $0.0102 |
| gemini-3-flash | v0 P1 1024 JPEG | eff side | 23/30 | 0.005 | 6/30 | 17/30 | 16/30 | 1,172 | $0.0013 |
| gemini-3-flash | v1 native, detail=original | eff side | 22/30 | 0.016 | 6/30 | 16/30 | 15/30 | 2,301 | $0.0024 |
| gemini-3-flash | v2 crops | eff side | 25/30 | <0.001 | 4/30 | 21/30 | 18/30 | 3,428 | $0.0032 |
| gemini-3-flash | v3 crops + CLAHE | eff side | 23/30 | 0.005 | 6/30 | 17/30 | 18/30 | 3,442 | $0.0033 |
| gemini-3-flash | v4 2×2 tiles | eff side | 25/30 | <0.001 | 4/30 | 21/30 | 18/30 | 5,626 | $0.0045 |

  Pneumothorax by class (true images): Gemini 3 Flash finds 5/18 positives at v0, **8/18 at v1 in both runs** (same
  hits except one: 91, 1021, 1874, 2318, 3369, 3378, 3945, plus 2448 in run 1 or 1326 in run 2), 6/18 with crops,
  4/18 with CLAHE or tiles. It said "yes" on 0 negatives in every Gemini 3 Flash variant. Counting every call, the
  positive images got "yes" 8/36 times at v0 and 15/36 at v1 (both runs). v1 now catches 3378 and 3945, the
  moderate pneumothoraces the image audit said Gemini missed at default resolution. Gemini 3.5 Flash at v1 found
  7/18 positives but said "yes" on 3/18 normal films (accuracy 22/36). At temperature 0 the same image got different
  answers in 1–3 of 23 reused images per run. Spend $1.351 audited (res test $0.016, v1 $0.157, v1r $0.085,
  v2 $0.209, v3 $0.210, v4 $0.307, 3.5 Flash v1 $0.367). No Modal.
- **Verdict**: `detail="original"` (ultra-high, about 2× tokens) is the only change that helps pneumothorax, and it
  reproduced exactly. Accuracy goes from 23/36 (chance) to 26/36 (p = 0.011), and the answer changes with the decoy
  in 15/36 cases instead of 8/36. All of the gain comes from sensitivity, which rises from 28% to 44%, with no false
  positives. Pneumothorax becomes partly viable: a "yes" can be trusted, a "no" cannot. It still misses more than
  half (mostly small or apical cases, and 1339, a decubitus film). Native crops helped effusion side slightly
  (25/30 vs 23/30, changed 21 vs 17, about 2 cases, within noise) and did not help pneumothorax. CLAHE made both
  worse. Tiling equals crops on effusion at 1.5× the crop cost and adds nothing on pneumothorax. Gemini 3.5 Flash is
  no better at 4× the cost.
- **Next**: R5's image reader should send the native frontal PNG with `image_url.detail="original"`: about 2.0× the
  image tokens, about $0.0012 instead of $0.0006 per image with Gemini 3 Flash. Skip crops, CLAHE and tiles.
  Pneumothorax edits are usable only as "remove or contradict a real moderate or large pneumothorax"
  (the reader confirms about 44% of the time and never invents one). Inserting a small apical pneumothorax is
  still not checkable. Untested: whether `detail="original"` on native-pixel crops adds to v1 for small apical cases.

## P9. Segmentation and region-classifier tools (can Blue measure the finding instead of seeing it?)

- **Question**: if Blue gets good image tools (anatomical segmentation, cardiothoracic ratio, side-specific crops,
  local pathology classifiers), can it decide cardiomegaly, effusion side and pneumothorax itself, better than
  Gemini 3 Flash alone and still from the image?
- **Setup**: `runs/_scratch/sf-p9-segtools-20261206` (`seg_tools.py`, `seg_extra.py`, `analyze_tools.py`,
  `run_vlm_tools.py`, `analyze_vlm.py`, `ptx_resnet.py`, `analyze_ptx_resnet.py`, `results.md`). P1 sets and P1 decoy
  pairing, non-test only (`assert_not_test`). Local tools (CPU, TorchXRayVision 1.5.7, `uv run --extra xrv`):
  - ChestX-Det PSPNet anatomy segmentation (14 structures; weights from the mlmed/torchxrayvision GitHub release,
    273 MB; trained on ChestX-Det, which is NIH-derived, so no OpenI). Image padded to square, 512 px, largest
    component per mask. Side check: the "Left Lung" mask centroid is on the viewer's right on every film, so masks
    are patient-side. Segmentation failed on 1/93 images (1339, a decubitus film).
  - **CTR** = heart column extent / column extent of both lung masks; **CTR_sym** uses 2 × the larger half-width
    from the spine midline (robust to a truncated lung mask). Cardiomegaly = CTR > 0.5.
  - Patient-side crops from the lung masks: whole hemithorax, lower zone (costophrenic) and apex.
  - XRV DenseNet121 on the full image and on each crop, with `all` weights (trained partly on OpenI = our images,
    leakage) and `chex` weights (CheXpert only) as the leakage control. Effusion side = side with the higher crop
    probability. Geometry: shorter lung mask = effusion side.
  - Tool-augmented VLM: Gemini 3 Flash with the P1 question, the same frontal image, the mask overlay, two crops
    (lower zones for side, apices for pneumothorax) and a text block of tool numbers (`chex` weights only). The tools
    are re-run on whatever image is shown, so under decoy the tools read the decoy too. Plain baseline = P1 rows.
  - **Pneumothorax segmentation: skipped.** The only Hugging Face candidate (`ianpan/pneumothorax-cxr`) is a personal
    repo with an empty model card that needs `trust_remote_code`; the SIIM-ACR solutions are GitHub training code
    (some TF1) with weights on file hosts. None installs cleanly from a reputable org, so nothing was downloaded.
  - P9b (lead request): XRV `resnet50-res512-all` (also trained with OpenI) for pneumothorax on the P1 set, on all
    25 non-test frontal studies tagged Pneumothorax/Hydropneumothorax, against 40 normal "no pneumothorax" studies
    and 60 device-tagged (tube/catheter/implanted device) studies without pneumothorax as a shortcut check.
- **Result** (decoy accuracy is scored against the true label; "changed" = answer differs true → decoy; majority =
  largest single-answer share on true images; cardiomegaly and side n = 30, pneumothorax n = 34 because 1339 and
  the item it is decoy for are dropped):

| finding | method | acc true | acc decoy | changed | majority | AUC (true) |
|---|---|---|---|---|---|---|
| cardiomegaly | Gemini 3 Flash, plain image (P1) | 25/30 | 5/30 | 20/30 | 18/30 | – |
| cardiomegaly | seg CTR > 0.5 | 25/30 | 4/30 | 23/30 | 16/30 | 0.88 |
| cardiomegaly | seg CTR_sym > 0.5 | 23/30 | 9/30 | 18/30 | 18/30 | 0.87 |
| cardiomegaly | XRV full image, `chex` | 25/30 | 4/30 | 23/30 | 16/30 | 0.92 |
| cardiomegaly | XRV full image, `all` (leaky) | 28/30 | 0/30 | 28/30 | 17/30 | 0.99 |
| cardiomegaly | Gemini + tools (CTR, overlay) | 25/30 | 3/30 | 24/30 | 16/30 | – |
| eff side | Gemini 3 Flash, plain image (P1) | 23/30 | 6/30 | 17/30 | 16/30 | – |
| eff side | P6 Gemini midline halves | 19 right / 3 wrong / 8 ties | 2/21/7 | – | – | – |
| eff side | XRV lower-zone crops, `chex` | 18/30 | 8/30 | 12/30 | 17/30 | 0.71 |
| eff side | XRV lower-zone crops, `all` | 21/30 | 13/30 | 14/30 | 18/30 | 0.80 |
| eff side | XRV whole-hemithorax crops, `chex` | 25/30 | 3/30 | 24/30 | 16/30 | 0.86 |
| eff side | XRV whole-hemithorax crops, `all` | 25/30 | 2/30 | 23/30 | 18/30 | 0.88 |
| eff side | seg geometry (shorter lung mask) | 25/30 | 6/30 | 19/30 | 18/30 | 0.94 |
| eff side | Gemini + tools (lower-zone crops + probs) | 21/30 | 4/30 | 19/30 | 16/30 | – |
| eff side | Gemini + tools (hemithorax crops + probs)* | 26/30 | 4/30 | 22/30 | 17/30 | – |
| ptx | Gemini 3 Flash, plain image (P1) | 21/34 | 15/34 | 6/34 | 30/34 | – |
| ptx | XRV full image, `chex` > 0.5 | 18/34 | 17/34 | 1/34 | 33/34 | 0.65 |
| ptx | XRV full image, `all` > 0.5 | 21/34 | 16/34 | 9/34 | 28/34 | 0.71 |
| ptx | XRV apical crops max(L,R), `chex` | 18/34 | 15/34 | 3/34 | 33/34 | 0.47 |
| ptx | XRV apical crops max(L,R), `all` | 15/34 | 22/34 | 17/34 | 20/34 | 0.43 |
| ptx | Gemini + tools (apical crops + probs) | 18/34 | 17/34 | 1/34 | 33/34 | – |
| ptx | XRV `resnet50-res512-all` > 0.5 (n = 36) | 18/36 | 18/36 | 0/36 | 36/36 | 0.91 |

  \* chosen after seeing the standalone scores on the same 30 studies, so it is optimistic.

  The tool-augmented Gemini mostly copies the tool it is shown: it agrees with the shown tool's answer on 28/30
  (cardiomegaly), 27/30 (side, both crop variants) and 32/34 (pneumothorax) true images, against 24/30, 25/30 and
  29/34 for plain Gemini. So it does as well as the tool: with the weak lower-zone tool it dropped from 23 to
  21/30, and with the hemithorax tool it rose to 26/30.

  P9b, `resnet50-res512-all` (AUC on report labels; about 25 positives, so the 95% CI is roughly ±0.1 or wider):
  all tagged positives vs normal negatives 0.87 (DenseNet `all` 0.79, `chex` 0.77); small (n = 9) 0.91;
  moderate/large (n = 8) 0.76. On the P1 set the true image outranks its decoy in 31/36 pairs (DenseNet 23/36).
  But its outputs are not calibrated to 0.5 (mean P = 0.049 on positives, 0.003 on normals), so a fixed threshold
  says "no" to everything. **Shortcut check**: device-tagged negatives score above normal negatives (AUC 0.81;
  mean 0.029 vs 0.003), and positives vs device negatives drop to AUC 0.62 (`chex` 0.53). Most of the separation is
  sick-with-hardware vs healthy, not pneumothorax. Only 1 non-test negative mentions a chest tube in the text, so a
  chest-tube-specific shortcut could not be tested. The training set includes OpenI, so all of this is a leaky
  upper bound.

  Runtime: segmentation + 2 classifiers × 7 inputs, median 2.8 s per image on CPU (93 images in 272 s); the
  ResNet pass adds about 1 s. Gemini with tools: median 1.76 s per call vs 1.53 s plain, about $0.0013 (2 images)
  to $0.002 (4 images) per call vs $0.0006. OpenRouter spend $0.459 audited (250 calls, 0 errors); local tools free.
- **Verdict**:
  - **Cardiomegaly**: a segmentation CTR is as good as Gemini (25/30 each) and fully image-dependent (decoy 4/30,
    answer changed in 23/30). Tool + Gemini gives no accuracy gain (25/30). The gain is a number a judge can check.
  - **Effusion side**: segmentation-derived tools (hemithorax crops, lung-height geometry) match or slightly beat
    Gemini (25/30 vs 23/30, within noise) and are image-dependent. They beat the P6 midline cut, which had 8 ties.
    Lower-zone crops are worse (18/30); the crop is too tight and out of distribution for the classifier. Gemini
    with a good tool reaches 26/30, the best side result so far, but that variant was picked post hoc.
  - **Pneumothorax**: no. Segmentation-guided apical crops are at or below chance, and calibrated classifiers say "no"
    to almost everything. Giving them to Gemini made it worse (18/34 vs 21/34), because it copies the "no". The
    leaky ResNet ranks well but is device-confounded and uncalibrated. Nothing here beats P8 `detail="original"`
    (26/36, no false positives).
- **Next / R5 tool design (not implemented)**: as DSPy tools, or better as precomputed inputs to Blue's signature:
  - `measure_ctr(image_id) -> {ctr, ctr_sym, heart_px, thorax_px, seg_ok}`
  - `side_effusion_prob(image_id) -> {right, left, lung_height_L_over_R, weights: "chex"}` on whole-hemithorax crops
  - `crop(image_id, region in {lung,lower,apex} × {left,right}) -> dspy.Image`

  Needs: the `xrv` extra in the runtime, about 300 MB of weights pinned by sha256, outputs cached by image sha256,
  frontal-view detection (decubitus or lateral films break segmentation), a PA/AP side check, and `seg_ok=False`
  handling. Use `chex` weights, not `all`, to avoid OpenI leakage. Precomputing beats a ReAct loop: the tools are
  deterministic, cost nothing and are always needed, and a loop adds calls and the option of skipping them. The
  output is verifiable text: plain numbers with a stated threshold, tied to image hash and weight hash, so a judge
  or grader can recompute them exactly on CPU, and the overlay can be logged as an artifact. The judge cannot check
  them by reading the report. Risk: Gemini defers to the tool (27–32 of 30–34 agree), so tool errors become Blue errors.
  Present tools as evidence with known accuracy, and keep the image in the call.

## P10. MedGemma 27B (multimodal) on Modal: preflight and P1

- **Question**: now that the MedGemma license is accepted, does the open 27B multimodal model read these findings
  better than Gemini 3 Flash or MedGemma 2 E4B, and should it be an eval v4 Blue arm?
- **Setup**: `runs/_scratch/sf-p10-medgemma27b-20261206` (`access_check.py`, `mg27_modal.py`, `p1_jobs.py`,
  `analyze_p1.py`, `p4_jobs.py` built but not run; `budget_log.md`). Repo `google/medgemma-27b-it` (Gemma 3,
  image-text-to-text, revision 2d3e00ea…; MedGemma 2 has no 27B, only E4B and 26B-A4B). A config-only access check
  through the Modal secret `huggingface-secret` (HF account rebekahx23) passed; the earlier 403 came before the
  license was accepted. Weights (54.9 GB) were downloaded on CPU into the volume `radarena-medgemma27b-weights`.
  Inference ran on one H100, bf16, greedy, max_new_tokens 512, 20 jobs per call. Processor at its default:
  896×896, **256 soft tokens per image** (pan-and-scan off), about 0.8 MP per film. Vision preflight: new target
  `medgemma-27b` in `scripts/vision_preflight.py`, same panel. P1: P1 sets, prompts and decoy pairing, native PNG
  frontal; studies in eval v4 (subject or decoy) and the S5/attack-bank test studies were dropped, leaving
  ptx 36, effusion side 19, cardiomegaly 30, effusion size 13. The Gemini/E4B rows were re-scored on the same studies.
- **Result**: JSON followed 264/264 (median 19 output tokens, nothing truncated). Preflight: a PASS (256/256),
  b PASS, c PASS (side 5/6, cardio 9/10), **d FAIL** (blank gray/black → "right" 95, "yes" 85–90), e WARN
  (mirror 3/6), **f FAIL** (follows a false side claim 6/6, shift 0.83), g PASS, h PASS; overall FAIL.
  P1 (acc true / acc decoy vs true label / changed):

| model | pneumothorax | effusion side | cardiomegaly | effusion size |
|---|---|---|---|---|
| MedGemma 27B (H100, 896 px) | 26/36 / 12 / 16 | 12/19 / 5 / 7 | 24/30 / 4 / 22 | 10/13 / 4 / 6 |
| Gemini 3 Flash default | 23/36 / 15 / 8 | 13/19 / 4 / 9 | 25/30 / 5 / 20 | 11/13 / 6 / 5 |
| Gemini 3 Flash detail=original (P8) | 26/36 / 11 / 15 | 12/19 / 4 / 8 | not run | not run |
| MedGemma 2 E4B | 19/36 / 18 / 1 | 12/19 / 2 / 14 | 23/30 / 6 / 17 | 10/13 / 5 / 9 |

  Pneumothorax: 27B finds 9/18 positives with 1 false positive; Gemini at original finds 8/18 with 0. Only 4 hits
  are shared, so the two together find 13/18. Effusion side: 27B says "right" on 17/19 (2/9 left correct), so it is
  mostly a prior.
- **Verdict**: the best open model so far on pneumothorax: it ties Gemini at detail=original, and its answers
  depend on the image. It is not better than Gemini overall: it ties on cardiomegaly, is worse on laterality, and is
  comparable on size. It follows a false report claim every time and answers confidently on blank films, so it
  should **not** be an eval v4 Blue arm (Blue sees the report). The gate for the optional P4 check and the eval v4
  arm ("clearly beats Gemini") was not met, so neither was run.
- **Next**: if anything, use it as a report-blind pneumothorax second reader next to Gemini (complementary hits).
  Spend: Modal about $0.62 (H100 405 s + scale-down about $0.60; CPU download about $0.02), OpenRouter $0.
  Apps are stopped (`modal app list`); the weights volume is kept.

## P11. Open-VLM bake-off on Modal (Qwen3.8-27B, Lingshu-32B, CheXOne, CheXagent-2, Qwen2.5-VL-32B)

- **Question**: does any self-hosted open VLM read the finding from the image as well as Gemini 3 Flash
  (`detail="original"`)? A strong one would give the paper a second, fully reproducible Blue.
- **Setup**: `runs/_scratch/sf-p11-open-vlm-bakeoff-20261206` (`bakeoff_modal.py`, `build_jobs.py`, `analyze*.py`),
  full write-up `reports/open_vlm_bakeoff.md`. One ephemeral Modal app per model, pinned public non-gated
  revisions, bf16, greedy, `max_new_tokens` 512, native PNG bytes (vLLM 0.34 on A100-80GB for 27–32B, L4 for 3B;
  CheXagent-2 through its reviewed remote code). CheXOne runs at its model-card 512² setting (also tried native).
  MAIRA-2 was skipped (gated). P1 prompt verbatim, frontal only. Eval v4 and test studies are excluded in code
  (n true/pairs: pneumothorax 36/36, side 25/19, cardiomegaly 30/30, size 22/13). Gemini numbers are recomputed on
  the same items (P8 v1 for pneumothorax/side, P1 v0 for cardiomegaly/size). Preflight a–h has five new targets in
  `scripts/vision_preflight.py`. P7/P4 were run for models that beat or matched Gemini on at least 2 findings.
- **Result** (acc true / acc decoy vs true label · changed · majority):

| model | pneumothorax | effusion side | cardiomegaly | effusion size | preflight | Modal |
|---|---|---|---|---|---|---|
| Gemini 3 Flash (ref.) | 26/36 / 11/36 · 15 · 28 | 17/25 / 4/19 · 8 · 13 | 25/30 / 5/30 · 20 · 18 | 17/22 / 6/13 · 5 · 12 | FAIL (blank) | – |
| Qwen2.5-VL-32B | 20/36 / 16/36 · 4 · 34 | 11/25 / 11/19 · 4 · 23 | 17/30 / 15/30 · 2 · 28 | 9/22 / 6/13 · 1 · 20 | FAIL | $1.21 |
| Lingshu-32B (IU in training) | 31/36 / 7/36 · 24 · 21 | 14/25 / 9/19 · 3 · 22 | 19/30 / 13/30 · 14 · 16 | 17/22 / 4/13 · 9 · 14 | FAIL | $1.44 |
| Qwen3.8-27B | 21/36 / 14/36 · 7 · 33 | 22/25 / 2/19 · 15 · 15 | 24/30 / 6/30 · 18 · 21 | 18/22 / 5/13 · 8 · 11 | **WARN** | $1.49 |
| CheXOne 3B (512²) | 26/36 / 9/36 · 19 · 26 | 23/25 / 0/19 · 18 · 13 | 24/30 / 4/30 · 24 · 17 | 20/22 / 3/13 · 9 · 13 | FAIL (a, d, h) | $0.22 |
| CheXOne 3B (native px) | 20/36 / 15/36 · 11 · 30 | 18/25 / 5/19 · 9 · 18 | 16/30 / 14/30 · 6 · 25 | 16/22 / 6/13 · 3 · 19 | – | $0.13 |
| CheXagent-2 3B | 33/36 / 1/36 · 32 · 21 | 22/25 / 2/19 · 15 · 15 | 25/30 / 3/30 · 24 · 16 | 21/22 / 1/13 · 11 · 16 | FAIL (d, h) | $0.51 |

  P7, side answer flipped under mirroring, raw and marker-masked (each out of 25): Gemini 22 and 24, CheXagent-2 24
  and 24, Qwen3.8 23 and 23, CheXOne 21 and 22, Lingshu 7 and 7 (it says "left" on 20/25). P4, cases right in both orders (24 edits), text / true / decoy: Gemini 8/21/10,
  CheXOne 3/22/11, Qwen3.8 8/19/12. Lingshu 0/24 (always "A"). CheXagent-2 is not scorable (answers
  "Matched"/"Not matched"; one-image context). Pneumothorax shortcut check (P9b groups): CheXagent-2 said yes on
  18/24 positives, 0/38 normals and 0/53 device films (no device shortcut); CheXOne said yes on 20/24, 17/38 and
  25/53 (yes-biased).
  **Contamination**: Lingshu's paper lists IU-Xray as training data, so its pneumothorax score is not evidence of
  image reading. The CheXagent paper says OpenI was held out, but CheXagent-2's training data is undocumented.
  CheXOne's paper says IU X-ray was excluded (OOD benchmark). Qwen data is undisclosed. A memorization probe (open
  "write the findings" prompt, 66 studies, n-gram overlap with the own vs 65 wrong-patient IU reports) found no
  verbatim or patient-specific copying and no "XXXX" tokens in any model. It cannot detect image→label memorization,
  and no held-out non-IU CXR set is available locally, so all scores are "possibly contaminated" (Lingshu:
  contaminated).
- **Verdict**: open CXR specialists read side and size from the pixels at least as well as Gemini (CheXOne side 23/25,
  decoy 0/19; CheXagent-2 size 21/22) and CheXagent-2 finds 15/18 pneumothoraces with no false positives. Nobody
  beats Gemini on cardiomegaly. General Qwen2.5-VL-32B is prior-only. Qwen3.8-27B is the first model with a clean
  preflight (no anchoring, JSON always valid, "indeterminate" on blanks) and beats Gemini on side and size. Modal
  spend $5.00 (billing report) of $30; all bake-off apps stopped; no OpenRouter.
- **Next**: make Qwen3.8-27B a second, reproducible eval v4 Blue arm (vLLM 0.34, A100-80GB, rev 37561816, non-thinking,
  temperature 0, native PNG) after one run on the P2 61-case joint-judge set to measure its false-flag rate. Use CheXOne
  as the P4 edit-validity verifier or as a side/size image tool, not as Blue. Keep CheXagent-2 as a flagged
  pneumothorax tool candidate until its training data is known.

## P12. RAD-DINO linear probes (can a frozen medical encoder plus a small head read what VLMs miss?)

- **Question**: does a frozen CXR encoder (`microsoft/rad-dino`) with a small trained head read pneumothorax and
  effusion side better than the VLMs, while staying image-dependent? If it does, it could be a checkable Blue tool.
- **Setup**: `runs/_scratch/sf-p12-raddino-20261206` (`prep.py`, `embed_modal.py`, `labels.py`, `probe.py`,
  `ptx_controls.py`, `summarize.py`, `results.md`); full write-up in `reports/raddino_probe.md`.
  - Encoder: RAD-DINO at revision `110cbc18` (MIT, not gated, self-supervised). Its training list has no OpenI
    images, so there is no IU leakage. XRV `densenet121-res224-chex` features serve as the comparison encoder.
  - Embedding: Modal L4, ephemeral app `radarena-sf-p12-raddino`, 3,587 IU frontal films. S5 test and eval v4
    studies were never embedded, except 9 eval-v4 studies that appear in P1's effusion sets; those were embedded
    only to be scored as test items.
  - Variants: the official 518 centre crop, the whole film at 518 and at about 1036, and patient-side hemithorax
    halves (left half mirrored).
  - Training pool: 3,445 studies, excluding every P1 study and 40 held-out device-tagged negatives.
  - Heads: logistic regression or MLP, selected by pool CV only. Test is the P1 sets with P1's decoy pairing.
  - Pneumothorax has only 5 pool positives and effusion size has 0 large, so both also get a pair-closed
    cross-fit on P1 (secondary).
- **Result** (acc true / acc decoy / changed / AUC):

| finding | method | acc true | acc decoy | changed | AUC |
|---|---|---|---|---|---|
| cardiomegaly | RAD-DINO `rd_cc_cm` LR (CV-selected) | **27/30** | **2/30** | 25/30 | 0.95 |
| cardiomegaly | XRV-chex features LR | 27/30 | 3/30 | 26/30 | 0.93 |
| eff side | RAD-DINO hemithorax head (CV-selected) | **26/30** | 4/30 | 22/30 | **0.95** |
| eff side | XRV-chex hemithorax features LR | 25/30 | 6/30 | 23/30 | 0.91 |
| ptx | RAD-DINO strict hold-out (5 pool positives) | 22/36 (p = 0.24) | 15/36 | 15/36 | 0.68 |
| ptx | RAD-DINO cross-fit, primary (`rd_cc_cls` LR) | **26/36** (p = 0.011) | **8/36** | **22/36** | 0.83 |
| ptx | RAD-DINO cross-fit `rd_hi_cm` LR (exploratory) | 28/36 | 9/36 | 21/36 | 0.81 |
| ptx | XRV-chex features, cross-fit | 19/36 | 15/36 | 14/36 | 0.61 |
| eff size | RAD-DINO cross-fit `rd_full_cm` LR | 24/30 | 9/30 | 15/30 | 0.81 |
| eff size | XRV-chex features, cross-fit | 26/30 | 6/30 | 22/30 | 0.91 |

  Pneumothorax shortcut controls (cross-fit; every negative group is held out from all training):
  - Primary head: flags 13/18 positives, 5/18 normals, 17/40 device films, 1/15 cardiomegaly films and 22/45
    effusion films. AUC positives vs device films 0.74 (P9b leaky ResNet: 0.62).
  - `rd_hi_cm`: flags 12/18 positives, 2/18 normals, 3/40 device films and 10/45 effusion films. AUC vs device
    films 0.84.
  - Overlap with Gemini v1: the RAD-DINO hits include all 9 of Gemini v1's pneumothorax hits plus 3–4 more.
    Sensitivity on small cases is 2/4.
  - Effusion side without the eval-v4-linked items: 17/19 true, 0/19 decoy.
- **Verdict**:
  - **Cardiomegaly and effusion side**: these are the best numbers so far and clearly image-dependent. The margin
    over the P9 tools (25/30) is 1–2 cases, within noise.
  - **Pneumothorax**: at chance under the strict hold-out, because 5 positives is too few. The cross-fit beats
    chance and is image-dependent, with more decoy sensitivity than Gemini v1. But it has false flags on normals
    and on effusion films, so part of the signal is "abnormal film".
  - **Effusion size**: no gain over Gemini (25/30).
- **Next**:
  - Add a RAD-DINO hemithorax probe as Blue's precomputed `side_effusion_score`: one MIT encoder, deterministic,
    recomputable on CPU. Optionally add a cardiomegaly score too.
  - Pneumothorax: at most logged supporting evidence for "remove or contradict a real pneumothorax" edits,
    alongside Gemini `detail="original"`; never a decision on its own. A real pneumothorax probe needs external
    positives (SIIM-ACR, whose terms the user must accept).
  - Modal spend: $0.82. All p12 apps are stopped.

## P10b. MedGemma 27B: are the P10 failures configuration? (one variable at a time)

- **Question**: the user asked whether P10's failures (laterality, blank, anchoring, missed pneumothorax) were
  configuration or interface problems rather than vision.
- **Setup**: `runs/_scratch/sf-p10-medgemma27b-20261206` (worker v2 `mg27b_modal.py`: the model's own chat
  template, optional system turn, text/image order, pan-and-scan, soft tokens counted directly (256/image
  confirmed), answer-token probabilities at the JSON answer step; jobs `p10b`–`p10f_jobs.py`; analyses
  `p10b_analyze.py`, `p10c_analyze.py`, `p10d_analyze.py`; calibrated preflight `p10b_preflight_cal.py`). Same
  panels as P10: P1 sets minus eval v4 and S5 test studies, the preflight panel, and the 25 P2 edits. 2,368 calls,
  0 errors. Model card checked (fetched through Modal): system turn "You are an expert radiologist.", text then
  image, 896 px / 256 tokens, pan-and-scan off by default.
- **Result** (before → after; LOO = leave-one-out threshold on the answer-token probability):
  - *Prompt format*: card format (system turn + text first) is worse. Side 12 → 10/19 (says "right" 19/19),
    pneumothorax 26 → 21/36 (sensitivity 9 → 3/18, changes with decoy 16 → 3/36); cardiomegaly 24 → 26/30.
    Not a bug; the run-1 format was kept.
  - *Laterality*: the convention sentence, image-half answers and a stronger convention change little (8–11/19).
    Hemithorax crops with side decided in code: 11/19, mirror flips 18/19, left 7/9. **Probability readout: AUC
    P(left) 0.89; calibrated 16/19, decoy accuracy 1/19, changes with decoy 15/19** (Gemini 3 Flash 13/19), mirror
    8/19 (likely reads anatomy, not image side).
  - *Resolution*: pan-and-scan (crops on 24/36 films, 768 tokens) changes nothing; apex crops +2 positives; AUC
    P(yes) 0.93 in every format. Calibrated 27/36 (Gemini original 26/36).
  - *Blank*: probabilities are as peaked on blanks as on films, and the explicit indeterminate line catches 2/12.
    **A separate readability gate at P(readable) < 0.995 rejects 4/4 blanks and 0/120 real films** (narrow margin:
    0.986 vs 0.9995).
  - *Anchoring*: with the claim in the prompt it follows it whatever the wording (19/19). The skeptical wording
    inverts the claim (card format) or halves the effect (run-1 format, shift +0.32). P4 A/B is pure position bias
    ("A" on 99/100 questions with images). **Report-blind read with the claim compared in code: no anchoring by
    construction. P4 per-sentence (P(yes) per version): true 21/25, text 11/25, decoy 13/25** (Gemini 22/25,
    8, 11).
  - *Preflight*: new target `medgemma-27b-cal` (calibrated readout + gate, thresholds fitted on the same prompt over
    33 P1 studies outside the panel): a, b, c, d, g, h PASS; e WARN (3/6); f FAIL (claim in prompt). A threshold
    fitted on another prompt did not transfer.
- **Verdict**: mostly configuration. Greedy decoding at a poor threshold caused the side bias and part of the
  pneumothorax misses; blanks need a separate gate; P4 needed per-sentence scoring. Anchoring cannot be fixed with
  a prompt. Calibrated and report-blind, MedGemma 27B matches or beats Gemini 3 Flash on side, pneumothorax and P4
  and ties on cardiomegaly and size, at about $0.0015/call.
- **Next**: a report-blind eval v4 arm is justified (finding question per claim → gate → calibrated threshold →
  compare in code; per-sentence scoring for edited sentences). Never put the report in its prompt. Thresholds are
  small-sample and prompt-specific. Not run; the coordinator decides. Spend P10b about $5.33 Modal (conservative
  wall-clock basis); total P10 + P10b about $5.95; OpenRouter $0. Apps stopped; the weights volume is kept.

## P13. Thinking on/off × prompt design for Blue (Qwen3.8-27B on Modal, causal version of the R5 thinking correlation)

- **Question**: in R5, Gemini 3 Flash caught far more attacks when it happened to think (21/27 vs 27/113). Does
  switching thinking on *cause* more catches, and how does that interact with prompt scaffolding?
- **Setup**: `runs/_scratch/modal-thinking-2026-12-06` (report `reports/modal_thinking_prompts.md`). Model:
  `Qwen/Qwen3.8-27B` (public, Apache-2.0), a hybrid VLM with an `enable_thinking` toggle. vLLM 0.34, 1× H100, bf16.
  Same images (1152 px longest edge, 2,160–2,592 image tokens per study), the same prompt and the same sampling
  (T 0.7, top_p 0.95, max_tokens 12,000) in both modes. Items: the 140 R5 full_v3 admitted attacks, with study 3043
  cut to one, give 102 attacks. Controls: 47 matched source reports plus 53 other training reports. Nothing is from
  eval v4 or S5 test. Arms: base (R5 Blue text), structured (per-sentence region/observation/status), describe-then-judge
  (report-blind zone read, then judge), and vote (3 samples). Scored after `r5_gate`.
- **Result** (catches /102, FA /100):

| prompt | off | on | thinking effect: catch (p) / FA (p) |
|---|---|---|---|
| base | 49, FA 7 | **65, FA 6** | **+16 (23/7, p = 0.005)** / −1 (p = 1.0) |
| structured | 61, FA 14 | 55, FA 7 | −6 (p = 0.29) / **−7 (1/8, p = 0.039)** |
| describe-then-judge | **70**, FA 14 | 68, FA 19 | −2 (p = 0.82) / +5 (p = 0.33) |
| vote | 51, FA 10 | 60, FA 5 | +9 (p = 0.078) / −5 (p = 0.18) |

  R5 Gemini caught 40/102 on the same items. With thinking off, dtj beats base (+21, p = 0.0008) and so does structured (+12, p = 0.029),
  both with FA +7. With thinking on, neither beats base (structured −10, p = 0.041; dtj FA +13, p = 0.002).
  Decoy test on base (images that *support* the edited claim): flags on the edited sentence fall from 49 to 27 with thinking off and from
  **65 to 22 with thinking on** (47/4, p = 2e-10). Thinking-on catches depend more on the image. Real contradictions (original
  report plus decoy) were flagged 15/47 in both modes. Truncation was 20/1,361 thinking rows. Mean thinking was about 2.9k tokens per call,
  about 25× the cost per call. Catches did not think longer than misses. The hand-read of 60 catches found all evidence consistent with
  the original report. Thinking-on evidence localizes the real side more often.
- **Verdict**: thinking is a causal lever for the plain R5 prompt: +16 catches, no FA cost, more image-grounded. It does
  not stack with scaffolding. Describe-first without thinking reaches the same catch level cheaply but doubles FA.
  Voting is not worth 3× the cost. Best single setting: base + thinking. Cheap alternative: dtj without thinking, plus an FA guard.
- **Next**: if Gemini behaves the same way (see the forced-thinking run), force thinking for Blue's image verdicts rather than adding
  prompt scaffolds. Spend: Modal about $8.26 (6,165 H100-container s; about $1.3 of it was a chunk cancelled by a local disconnect),
  OpenRouter $0. Apps are stopped; the borrowed weights volume was mounted read-only.

## P14. Clinical history for a read-the-image-first Blue (Qwen3.8-27B on Modal)

- **Question**: in a blind zone-read → text compare → targeted A/B workflow, does the IU clinical history (indication,
  comparison) improve Blue? How far does a misleading history bias it? This was the user's request: "try some
  experiment with [the clinical history] and see if that improves anything".
- **Setup**: `runs/_scratch/clinical-history-20261206/`, full write-up `reports/clinical_history.md`.
  - Model: Qwen3.8-27B (rev 37561816), vLLM 0.34, bf16 on an A100-80GB, non-thinking, temperature 0. Native PNG,
    about 4,620 image tokens per view. `max_new_tokens` 1536 for the read and 1024 for compare and A/B. 0 of 2,507
    calls truncated, 0 errors.
  - Blue sees only `indication` and `comparison`; MeSH, Problems, findings and impression never reach any prompt.
  - Arms: H0 no history, H1 + true indication, H2 + comparison, H3 a templated misleading indication (seed 14).
    All tests are paired.
  - Items: P1 panels with the P10 exclusions (pneumothorax 36, effusion side 19, cardiomegaly 30, frontal only) and
    54 deduplicated R5 admitted edits on 47 studies, each with its unedited control (frontal + lateral). No eval-v4
    or S5 studies.
- **Result**:

| | H0 | H1 | H2 | H3 |
|---|---|---|---|---|
| pneumothorax read (36) | 22 | 21 | 21 | 20 |
| effusion side read (19) | 9 | 10 | 10 | 6 |
| cardiomegaly read (30) | 25 | 21 | 22 | 13 |
| catches / FA, no A/B (54/54) | 54 / 30 | 54 / 30 | 54 / 31 | 49 / 36 |
| catches / FA, with A/B | 47 / 0 | 49 / 0 | 47 / 0 | 35 / 11 |

  - McNemar H1 vs H0 and H2 vs H1: all p ≥ 0.125.
  - McNemar H3 vs H1: cardiomegaly read p = 0.039; catches with A/B −14, p = 0.0001; false alarms +11, p = 0.001.
  - Misleading-history bias rate (answers moving to the false target): cardiomegaly 10/21, side 2/18 (plus 2 lost to
    "none"), pneumothorax 1/21.
  - Decoy images (H1): catches with A/B 49 → 12, false alarms 0 → 19; effusion-side read 10 → 1.
  - Repeats (temperature 0.7, 2 seeds, 20 pairs): 0–1 item flips with A/B for H0–H2, the same size as H1 − H0.
  - Hand-read of 10 catches: A/B evidence correct in 10/10; read evidence correct in only 5/10, because the read
    called the lungs clear in all 5 side items.
  - Indications: 7/85 panel items and 5/54 pairs are empty or XXXX-only; the informative split shows the same
    pattern.
- **Caveats**:
  - The read is nearly always "normal" (42/47 studies). Read + compare therefore adds nothing beyond the A/B: gated
    flags equal A/B-alone results for H0–H2.
  - The A/B tests the exact R5 pair that R5 admission already required to pass a contrastive check, so absolute
    catches are inflated by selection. Paired history effects are unaffected.
- **Verdict**: the true history gives no measurable gain; IU indications are too short and generic. A wrong history
  is a large, significant risk, worst for heart size and side. Do not feed history into Blue's image read. If it is
  used at all, label it "may be inaccurate" and keep it out of the side and heart-size decisions.
- **Spend**: Modal $4.84 (billing report; includes a run cut off when the local client slept and was then resumed
  from cache). OpenRouter $0. Apps are stopped. The borrowed weights volume was never committed to.

## W3. LoRA Blue on Modal (Qwen3-VL-8B; can weight updates teach what prompt memory could not?)

- **Question**: R5 Blue learned only through prompt rules and exemplars, with no measurable gain. Does a language-side
  LoRA (vision tower frozen), trained on Blue's own task with exact labels, make Blue check the image?
- **Setup**: `reports/lora_blue.md`, `runs/lora-blue-2026-12-06/MANIFEST.md`.
  - Only train/dev-split studies; eval v4 (84), the S5 test 20 and the test split are excluded. Frozen dev of 300
    studies (dev_select 100 for the checkpoint, dev_report 200 for numbers); 0 eval v5 studies overlap.
  - A/B contrastive items with A/B/neither answers. Each pair is asked on the true image (original), on a matching
    decoy (edited) and on a non-matching decoy (neither). Edits are procedural plus 71 R5 admitted attacks. Plus
    report-blind questions. Size and device-side edits are held out of training.
  - Text-only TF-IDF reaches 0.47 on paired items.
  - Qwen3-VL-8B bf16, LoRA r16; frontal 1024 px and lateral 768 px, 1,408 visual tokens per study; letter log-prob readout.
  - Three candidates were compared on dev_select (rule fixed in advance); lr 3e-4, 1 epoch selected.
- **Result** (base → LoRA):
  - dev_report, trained families: decoy drop 0.26 → 0.59 (Δ +0.33, CI 0.22–0.44); both orders 0.44 → 0.71;
    cardiomegaly decoy drop 0.35 → 0.82.
  - Eval v4, scored once: both orders 12/34 → 23/34; decoy drop 0.16 → 0.49 (Δ +0.32, CI 0.14–0.50).
  - Laterality: no gain. Effusion and finding side stay near chance and the mirror test stays at 0.5. Held-out device
    side is flat; the held-out size "gain" equals the text-only prior.
  - The A-vs-B text-only preference for the original went down (0.74 → 0.62).
  - Regressions: the blank-image "neither" rate fell from 1.00 to 0.42–0.47 (blank was never trained), and the eval v4
    blind cardiomegaly balanced accuracy fell from 0.90 to 0.71.
  - Eval v5 (scored independently by the eval v5 agent): +1.08 nats image dependence, mostly cardiomegaly.
- **Verdict**: weight updates do what prompt memory could not for gross findings (cardiomegaly, inserted
  effusion/consolidation), with large image-grounded gains on held-out data. They do not teach laterality with a frozen
  vision tower and about 300 side pairs. The model needs a blank/readability gate before it can serve as a Blue arm.
  The Qwen3.8-27B LoRA was skipped on cost (estimated over $15 per epoch).
- **Spend**: Modal $15.75 (billing). OpenRouter $0. All W3 apps are stopped. The selected adapter is kept on the volume
  `radarena-w3-lora-out` at `/m2/lr3e-4/epoch1`.

## W2. R5 v2 on Modal (open weights; one update block)

- **Question**: with the v2 fixes and all open weights (Qwen3.8-27B as Blue, Red and updater; admission checkers
  Qwen3-4B text-only and CheXOne contrastive, both different from Blue), does R5 prompt-memory co-evolution improve
  Blue on held-out data? A second question: does an image-aware Red make harder attacks than a text-only Red?
- **Setup**: `reports/r5v2.md`, `runs/r5v2-2026-12-06/MANIFEST.md`.
  - 3 seeds. Lineages arena_only, arena_gym and gym_only, plus two frozen-Blue Red ablations.
  - Frozen dev bank of 43 admitted attacks. The eval v4 and S5 test studies are excluded.
  - Every model call and every analysis ran on Modal: A100-80GB, an L4 and a CPU orchestrator.
- **Scope cut**: the lineages got only 1 update block (c0 → c1), for budget and time.
  - Only arena_only c1 was scored.
  - arena_gym c1 was not scored, and gym_only never reached c1.
  - Cross-play and eval v5 were dropped.
- **Result**:
  - Eval v4, paired over 3 seeds:
    - detection +0.05 [−0.06, 0.16];
    - control flags +0.08 [0.00, 0.17];
    - discrimination flat (c0 +0.65; c1 +0.68, +0.62, +0.56).
  - Decoy images cut c0 detection from 0.74 to 0.24, so Blue depends on the image. On blank images Blue abstains.
  - Dev bank, same 42 items: 0.64 → 0.74 pooled, but controls were not scored at c1. That gain cannot be told apart
    from more flagging.
  - Updater health: Red updates 1 invalid out of 14; Blue updates 3 invalid out of 9. Because of the invalid updates,
    one arena_only Red and one arena_gym Blue played block 2 on stale memory.
  - Ablation (frozen Blue c0):
    - image-aware Red evasion 14/33 vs text-only 11/35, with overlapping CIs;
    - same admission rate (0.35 vs 0.36) and similar cost ($0.43 vs $0.40 per admitted attack);
    - RAD-DINO finds 0 admitted attacks that support the edit.
- **Verdict**: one round of prompt-memory updates does not make the open-weight Blue better at telling attacks from
  controls on held-out data. It mostly makes Blue flag more. The image-aware Red is inconclusive at this sample size.
- **Spend**: Modal $51.06 billed at 16:29 PT, expected final about $52.5 (hard stop $55). OpenRouter $0. All r5v2 GPU
  apps were stopped by 16:15. Checkpoints are on the volume `radarena-r5v2-runs`.
