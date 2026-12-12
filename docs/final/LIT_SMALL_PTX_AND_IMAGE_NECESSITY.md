# Literature check: small pneumothorax on CXR, and image-necessity controls (December 6)

Scope: two questions raised by checkpoints 3g/3h and the special-forces log. Every claim below was read from
the abstract or results page of the cited work (Europe PMC, arXiv, Crossref, publisher or GitHub pages). Where
only an abstract was available, the note says so. BibTeX keys refer to `paper/references.bib`; new keys were
appended under "Lit check: small pneumothorax and image necessity".

---

## Q1. How is small pneumothorax detected on CXR, and what works?

### 1.1 Small pneumothorax is hard for everyone, radiologists included

- **Supine CXR misses about half of pneumothoraces even when read by clinicians.** Pooled CXR sensitivity 50.2%
  (95% CI 43.5–57.0) vs ultrasound 90.9%, with CT or chest-tube air release as reference.
  Alrajhi et al., *Chest* 2012 (pre-2019, but the standard meta-analysis). `alrajhi2012ultrasound`
  https://doi.org/10.1378/chest.11-0131
- **Readers stay near 50% on CT-confirmed supine films; AI helps residents more than experts.** AI 61.0% overall,
  97.4% for large (>35 mm), 37.5% in the lower zone. Residents 46.8% → 57.3% with AI; experts gained specificity,
  not sensitivity. Nakamura et al., *Emergency Radiology* 2026. `nakamura2026supine`
  https://doi.org/10.1007/s10140-026-02448-4
- Takeaway for us: an "is there a small apical pneumothorax?" edit has no reliable image truth on a downscaled IU
  PA film, even for a human. Source-report labels are the only ground truth we have.

### 1.2 Dedicated CNN / segmentation models

- **Size is the main driver of CNN performance.** A model trained on moderate and large pneumothorax: sensitivity 0.84
  with small cases excluded, 0.55 once small cases count as positive (AUC 0.94 → 0.82); 0.28–0.49 on NIH ChestX-ray14.
  Taylor, Mielke, Mongan, *PLOS Medicine* 2018. `taylor2018pneumothorax`
  https://doi.org/10.1371/journal.pmed.1002697
- **Externally validated classifier: small vs large AUC 0.88 vs 0.96.** Six external sites, AUC 0.91–0.98; no
  chest-tube effect in this cohort. Thian et al., *Radiology: AI* 2021. `thian2021pneumothorax`
  https://doi.org/10.1148/ryai.2021200190
- **Public-data models on supine films: AUROC 0.67–0.72 for PTX < 1 cm.** Thoracic tubes are strong confounders:
  discrimination disappears for PTX without tubes vs controls with tubes. Rueckel et al., *Invest Radiol* 2020.
  `rueckel2020tubes` https://doi.org/10.1097/RLI.0000000000000707
- **Training with pixel annotations of the visceral pleura reduces the tube shortcut** (AUROC 0.778 → 0.877 for
  unilateral PTX). Rueckel et al., *Eur Radiol* 2021. `rueckel2021annotations`
  https://doi.org/10.1007/s00330-021-07833-w
- **SIIM-ACR 2019 challenge** (1,475 teams; ~12k NIH images re-annotated with masks, 1024×1024). Data paper:
  Filice et al., *J Digit Imaging* 2020, `filice2020siim`, https://doi.org/10.1007/s10278-019-00299-9 .
  The 1st-place solution (sneddy, MIT licence) used U-Nets (ResNet34/50, SE-ResNeXt50), trained at 512 and then
  uptrained at 1024, with a min-contour-area rule. Private LB about 0.868. No released weights.
  https://github.com/sneddy/pneumothorax-segmentation . The 8th-place solution (i-pan) has Kaggle-hosted
  checkpoints, some of them corrupted. https://github.com/i-pan/kaggle-siim-ptx
  - Caveat: the leaderboard metric is image-averaged Dice. Most images are negative, and an empty prediction on an
    empty image scores 1 (Kaggle evaluation rule; the page would not render for us). So LB Dice says little
    about small-lesion sensitivity. **We found no published size-stratified evaluation of the winners.**

### 1.3 Chest-drain shortcut and hidden stratification

- **Pneumothorax AUC 0.94 with a chest drain vs 0.77 without (overall 0.87).** About 80% of ChestX-ray14 test
  positives had a drain. CheXNet-style DenseNet-121. Oakden-Rayner, Dunnmon, Carneiro, Ré, *ACM CHIL* 2020.
  `oakdenrayner2020hidden` https://doi.org/10.1145/3368555.3384468
- **Foundation-model encoders also lean on the tube.** All eight encoders segment pneumothorax poorly without
  substantial fine-tuning. Subgroup analysis points to tube shortcuts for classification. Li et al., arXiv 2025
  (abstract only). `li2025featurequality` https://arxiv.org/abs/2511.09742
- Takeaway: a positive answer from any classifier on a film with a drain is weak evidence of seeing air. IU
  reports with "Catheters, Indwelling" can serve as drain-present negative controls.

### 1.4 FDA-cleared products

- **Annalise Enterprise CXR (K213941).** Sensitivity 93.9%, specificity 92.2%, AUC 0.979. 949 cases, 413 positive.
  The independent JAMA Netw Open study gives 94.3% and 92.0%. Neither abstract reports size strata.
  Hillis et al. 2022, `hillis2022annalise`, https://doi.org/10.1001/jamanetworkopen.2022.47172 ;
  FDA 510(k) summary via Innolitics https://fda.innolitics.com/device/K213941
- **Lunit INSIGHT CXR Triage (K211733).** FDA summary: pneumothorax sensitivity 88.9%, specificity 90.5%,
  AUC 0.963 (1,708 images). qXR-PTX-PE (K230899) cites Lunit as predicate; we did not find its numbers.
  https://fda.innolitics.com/device/K211733 , https://www.accessdata.fda.gov/cdrh_docs/pdf23/K230899.pdf
- **Independent head-to-head of four commercial tools** (2,040 consecutive Danish CXRs): pneumothorax sensitivity
  63–90%, AUC 0.89–0.97. **Sensitivity for small pneumothorax or effusion ranged 9–94%, vs 81–100% for larger
  findings.** Plesner et al., *Radiology* 2023. `plesner2023commercial` https://doi.org/10.1148/radiol.231236
- None of these products is available to us. Their headline numbers come from enriched or triage test sets.

### 1.5 Resolution

- **CNN pneumothorax: resolution matters most for external generalisation.** SIIM-ACR at 64–1024 px: internal AUROC
  above 0.85 at all sizes, but the internal-to-external drop is over 20% at low resolution vs 4–11% at
  512–1024. Kulkarni, Zech, Yi, *Sci Rep* 2026. `kulkarni2026sharpness` https://doi.org/10.1038/s41598-026-49129-3
- **Gains are not uniform across findings; multi-scale ensembles beat any single resolution** (MIMIC-CXR at 256 to
  2048). Haque et al., *J Med Imaging* 2023. `haque2023resolution` https://doi.org/10.1117/1.JMI.10.4.044503
- **NIH-14 optimum at 256–448 px for most labels.** Sabottke & Spieler, *Radiology: AI* 2020.
  `sabottke2020resolution` https://doi.org/10.1148/ryai.2019190015
- **The same library at two resolutions:** TorchXRayVision pneumothorax AUC on SIIM is 0.79 for the
  224-px DenseNet vs 0.91 for the 512-px ResNet50 (architecture differs too). https://github.com/mlmed/torchxrayvision/blob/master/BENCHMARKS.md
- **For VLMs, resolution alone does not fix it.** Pneumothorax failure persists at native resolution (Kale & Bajwa,
  below). GPT-4o, Gemini 2 and Claude 4 were tested at 1024 px. Our own pipeline sends ≤1024-px JPEGs of
  ~2048×2500 IU PNGs, so a 1–2 mm pleural line is a few pixels at best.

### 1.6 General and medical VLMs on pneumothorax

- **Frontier VLMs on SIIM-ACR (10,675 images, 1024 px): sensitivity 0.17–0.23, specificity above 0.90.** Small-lesion
  sensitivity 0.17–0.20; large 0.19–0.36. Güzel et al., *Diagn Interv Radiol* 2026. `guzel2026mllm`
  https://doi.org/10.4274/dir.2026.263696
- **GPT-5 on pediatric PTX: small-PTX sensitivity 0.18–0.22 (ACCP) vs 0.75–0.79 for large.** Wang et al.,
  *Diagnostics* 2026. `wang2026chatgpt5` https://doi.org/10.3390/diagnostics16020232
- **Open medical VLMs: pneumothorax recall 0% (HuatuoGPT-Vision, Qwen2.5-VL), 4% (Qwen2.5-VL-72B), 38% (MedGemma-4B),
  67% (Lingshu-7B)** on 432 positive ChestX-ray14 films. Replicated on SIIM-ACR, including 0/144 of the largest
  lesions. Robust to prompt format and native resolution. A linear probe recovers pneumothorax from hidden states,
  so the signal is encoded but suppressed at output. Kale & Bajwa, NeurIPS 2026 Med-Reasoner workshop.
  `kale2026aggregate` https://arxiv.org/abs/2611.14975
  - This is the closest published match to our finding: chance-level "always no".
- **MedGemma 4B on SIIM-ACR: out-of-box accuracy 85.9 / F1 59.7; fine-tuned 87.8 / 71.5; specialist SOTA 88.9 / 72.5.**
  The encoder runs at 896 px. No 27B pneumothorax numbers in the main text. `sellergren2025medgemma` (existing)
  https://arxiv.org/abs/2507.05201
- **CheXagent, RAD-DINO, BiomedCLIP as frozen features:** CheXagent best for classification, RAD-DINO best for
  segmentation. Pneumothorax segmentation is the hardest task and needs a custom global+local head. Li et al.,
  arXiv 2025 (abstract only). `li2025vlmradiology` https://arxiv.org/abs/2504.16047
- **Image swap on CXR VQA:** four of eight open VLMs keep about half their correct answers with an opposite-label
  image. Lotfinia et al. 2026, `lotfinia2026noimage` (existing), https://arxiv.org/abs/2606.17710 . Same pattern as
  our R2 result (pneumothorax answers 0/20 changed under decoy).
- We found no peer-reviewed size-stratified pneumothorax numbers for MAIRA-2, RadFM or Lingshu beyond the above.

### 1.7 VLM plus tools or segmentation

- **MedRAX (ICML 2025):** a ReAct agent over CXR tools, Apache-2.0. Tools: TorchXRayVision DenseNet-121 classifier (18
  labels), PSPNet anatomy segmentation, MAIRA-2 grounding, CheXagent VQA. The default LLM is GPT-4o; local LLMs are
  supported. No pneumothorax-specific result in the abstract. `fallahpour2025medrax`
  https://arxiv.org/abs/2502.02673 , https://github.com/bowang-lab/MedRAX
- **VILA-M3 (CVPR 2025):** feeds TorchXRayVision ensemble outputs to the VLM as "expert" context. CXR classification
  F1 rises (e.g. ChestX-ray14 48.4 → 51.3 at 3B, CheXpert 55.8 → 61.5 at 13B; one 8B drop). `nath2025vilam3`
  https://arxiv.org/abs/2411.12915
- Takeaway: the working recipe in the literature is to let a dedicated classifier or segmenter see the pixels and
  the LLM reason over its output. Nobody shows a general VLM reading small pneumothorax directly.

### 1.8 IU/OpenI testability

- Our count in `data/raw/iu_xray/indiana_reports.csv`: **26 reports carry a Pneumothorax or Hydropneumothorax MeSH
  tag** out of 3,851. They are mostly "apex/right/small" or "moderate", several with indwelling catheters. P1 used 18.
- Images are PNGs of about 2048×2500. With n ≈ 20 positives, the 95% CI on sensitivity is roughly ±20 points. IU is
  a sanity check, not an evaluation set. SIIM-ACR (about 2.4k positives with masks, Kaggle terms) or a CT-confirmed
  set would be needed for real numbers.

### Ranked options for small pneumothorax

| rank | option | evidence | effort | public weights, CPU/Modal | testable on IU? |
|---|---|---|---|---|---|
| 1 | **Keep pneumothorax out of the image-hard bank; report it as a capability limit** | Strong: radiologists ~50% on supine films; frontier VLMs 0.17–0.23 sensitivity; open VLMs 0–67% recall; commercial CNNs 9–94% on small PTX | none | n/a | n/a (already shown by P1/R2) |
| 2 | **TorchXRayVision `resnet50-res512-all` as a Blue tool** (score plus saliency or crop passed to the LLM, as in VILA-M3/MedRAX) | Moderate: SIIM AUC 0.91, NIH 0.84 at 512 px; tube shortcut likely; no small-PTX strata | low (pip, CPU seconds per image) | Yes. `pip install torchxrayvision`, mlmed (Cohen et al., MIDL 2022), GitHub licence field "Other" | Partly: 26 MeSH positives plus drain-present negatives give a shortcut check, not a sensitivity estimate |
| 3 | **SIIM-trained segmenter at 1024 px** (retrain sneddy U-Net, or a RAD-DINO linear probe/fine-tune), mask area as the claim check | Moderate-strong: localisation supervision cuts the tube bias (Rueckel 2021); 1024 px helps external transfer (Kulkarni 2026) | medium (a few GPU-hours on Modal; Kaggle data download needs the user to accept terms) | Code yes (sneddy MIT); weights no. RAD-DINO weights public on HF (Microsoft, not gated). i-pan checkpoints partly corrupted | Same as 2; masks also allow a size check against the "small/moderate" tags |
| 4 | High-res apical or hemithorax crops to Gemini 3 Flash (P6-style) | Weak: Kale & Bajwa find native resolution does not help; Güzel at 1024 px still 0.17–0.23 | low (≈$0.2) | n/a (API) | Yes, cheap, but expect a null |
| 5 | Fine-tune MedGemma 4B on SIIM | Moderate (F1 59.7 → 71.5) but overall, not small-PTX | high (gated HF weights, GPU training) | Gated (HAI-DEF terms) | Same n limits |
| 6 | Commercial FDA tools (Annalise, Lunit, qXR) | Strong overall (89–94%), weak on small PTX (Plesner) | not feasible | No | No |

Recommendation: do 1 now. Run 2 as a one-afternoon probe, with drain-present negatives as the shortcut control. If
it separates the 26 positives from matched negatives and the decoy test passes, use it as an optional Blue tool
and say so. Option 3 is the only route with literature support for small lesions, and it is a separate project.

---

## Q2. Novelty check: image-necessity controls for multimodal report verification

### What is already known

**Text-only floors and vision-indispensability filtering (general domain)**
- **MMStar** hand-filters 1,500 items for visual dependence and minimal leakage. It defines "multi-modal gain" and
  "multi-modal leakage". Chen et al., NeurIPS 2024. `chen2024mmstar` https://arxiv.org/abs/2403.20330
- **MMMU-Pro** drops questions that text-only LLMs answer, as step 1 of its pipeline. Yue et al., ACL 2025.
  `yue2025mmmupro` https://arxiv.org/abs/2409.02813
- **Cambrian-1** compares vision-enabled vs vision-disabled scores across benchmarks; many "multimodal" benchmarks are
  largely solvable without vision. Tong et al., NeurIPS 2024. `tong2024cambrian` https://arxiv.org/abs/2406.16860
- **Medical stress tests:** frontier models "guess the right answer even with key inputs removed" on medical
  benchmarks. Gu et al., arXiv 2025. `gu2025illusion` https://arxiv.org/abs/2509.18234

**Blind or counterfactual-image tests in medical VLMs**
- **Lotfinia et al. 2026, closest on the image side.** CXR VQA (MIMIC-CXR, 2,548 questions, 8 open VLMs) with
  same-label and opposite-label image swaps, region occlusion, no image, noise, and a text-only medical model.
  Findings: the text-only model beats two VLMs, four VLMs keep about half their correct answers under an
  opposite-label image, and the margin over text-only is +10.4 points where the image is necessary.
  `lotfinia2026noimage` (existing) https://arxiv.org/abs/2606.17710
- **Hard-negative image swaps:** blank, pixel-shuffled, no-image and CLIP-retrieved hard negatives define a Visual
  Reliance Score. Image substitution costs ≤6.5 points on medical VQA vs 48–61 on general tasks. Zafar et al.
  2026, `zafar2026coral`, https://arxiv.org/abs/2607.03647 . Same group: text-only RLVR keeps 81% of VQA-RAD
  accuracy with blank images. `zafar2026beyond` https://arxiv.org/abs/2603.03437
- **Matched lesion-erasure counterfactuals:** VLMs still report the finding on 41–62% of images with the lesion
  inpainted away. The evidence-sensitivity gap is defined against a matched control edit. Gurram et al. 2026.
  `gurram2026erased` https://arxiv.org/abs/2611.13006
- **ProbMed:** adversarial negation pairs put GPT-4o and Gemini near random on findings and position. Yan et al.,
  Findings ACL 2025. `yan2025probmed` https://arxiv.org/abs/2405.20421
- **HEAL-MedVQA:** textual and visual perturbation tests for shortcut use on CXR (67k QA, masks). Nguyen et al.,
  IJCAI 2025. `nguyen2025heal` https://arxiv.org/abs/2505.00744
- **MediConfusion:** image pairs built so that language priors cannot beat chance. Sepehri et al., ICLR 2025.
  `sepehri2025mediconfusion` https://arxiv.org/abs/2409.15477
- **Sycophancy and context:** EchoBench (`yuan2025echobench`) and MC-CXR (`lee2026mccxr`), both existing. Misleading
  text moves answers; this matches our "names a claim, backs it" result (5/6).

**Radiology report error detection and evaluation**
- **ReXErr** (`rao2024rexerr`, existing) injects errors into report text. GREEN, RaTEScore, FineRadScore
  (`huang2024fineradscore`), CRIMSON, VERT and RadEval are reference-report-vs-candidate text metrics. **No image
  is involved, so image necessity is not defined for them.** ReXrank (`zhang2024rexrank`) ranks generators with
  such metrics.
- **CorBenchX** (`zou2025corbenchx`, existing) injects errors with DeepSeek-R1 and benchmarks VLMs with the image.
  **Phrase-grounded fact-checking** (`mahmood2025phrasefc`, existing) perturbs finding and location pairs with
  images. **RADAR** (3D CT report review; `sun2026radar`, https://arxiv.org/abs/2603.06681) argues some
  discrepancies need image understanding. **None of the three reports a text-only floor or a decoy-image control in
  its abstract.**
- **Cheng et al. 2026, closest on the report side.** They build counterfactual "quads" from OpenI: two real reports ×
  two classifier score vectors from other patients, so either input alone is at 50% by construction. The "image"
  is a classifier score vector, not pixels. No errors are injected and no empirical decoy control is run.
  `cheng2026multimodalerr` https://arxiv.org/abs/2611.26492

### What would be new in our protocol

1. **Image-necessity as an admission gate for adversarially generated edits.** An attack enters the bank only if (a)
   a text-only verifier with a consistency rule misses it, and (b) a contrastive original-vs-edited check picks the
   original on the true image but not on a decoy. Prior work filters *static questions* by text-only solvability
   (MMStar, MMMU-Pro) or *measures* swap sensitivity (Lotfinia, Zafar, Gurram). We found no work that applies both
   as a per-item gate on a Red generator's output.
2. **A demonstrated failure of a multimodal report-verification arena that is passable without pixels.** The
   evidence: text-only Blue matches every image arm (R1), decisions don't change under decoys (S1c/R2), and the
   attacks leak in the text. Lotfinia show the VQA analogue. We found no report-verification or error-detection
   paper that reports this.
3. **A per-finding capability screen before building attacks** (P1: forced choice plus opposite-label decoy). This
   mirrors Kale & Bajwa's per-finding recall argument. It is a practice, not a contribution.

### Verdict

The individual controls are **not new**: text-only floors, image swaps and decoys, and vision-indispensability
filtering are all established, including on CXR (Lotfinia 2026). **What appears new** is (i) using them as a two-sided
admission criterion for adversarial report edits in a red/blue verification loop, and (ii) showing that a published-style
multimodal report-verification setup was passable without the image. Frame it as "we adopt image-necessity controls
from VQA evaluation (MMStar, MMMU-Pro, Lotfinia et al.) and apply them as a gate on generated attacks". Do not claim
the controls themselves.

Closest prior work: **Lotfinia et al. 2026** (image-swap and text-only controls on CXR VQA), then **MMMU-Pro/MMStar**
(text-only filtering of items), then **Cheng et al. 2026** (report-verification quads where neither input alone suffices).

Limits of this check: for CorBenchX, RADAR, phrase-FC and Cheng 2026 we read abstracts, not full experimental
sections. A text-only ablation buried in a results table would weaken point 2. Check those four papers' result
tables before submission.
