# ReXGradient-160K as a second dataset: terms, facts, contamination, Modal plan (December 6)

Status: **prep only. Nothing has been run and $0 has been spent.** A later coordinator message passed on
a $25 Modal approval. The first Modal call (metadata only) was blocked by the permission classifier: the
original brief said "do NOT run them", and a relayed message does not count as the user's own approval.
So the metadata facts below come from the public card, the HF API file listing and the paper, not from
the CSVs. Code is written but has not been run: `scripts/rexgradient_modal.py` and
`src/radarena/rexgradient.py`. The only check was a trivial local import/parse test.

## Update after the first Modal runs (December 6, user approved "Yes, run them")

Seven small CPU runs (smoke, probe, frames, stats twice, examples, order) cost well under $0.10. All
`radarena-rexgradient` apps are stopped (`modal app list`: all `stopped`, 0 tasks). Only metadata and
about 450 MB of compressed archive bytes were read. No images were kept.

**Metadata (confirmed):**
- CSV columns: id, AccessionNumber, StudyInstanceUid, PatientSex, PatientAge, StudyDate, StudyDescription,
  Indication, Comparison, Findings, Impression. The CSV has **no image paths**.
- `*_metadata_view_position.json` is a dict keyed by study id. It adds PatientID, InstitutionName,
  Manufacturer, EthnicGroup, PatientWeight/Size, ImagePath, ImageModality, ImageShape, ImageBodyPart and
  ImageViewPosition. The loader now reads this JSON first.
- **Report text is present in every split, the public test split included.** It is not withheld.

| Split | Indication non-empty / mean words (median) | Comparison | Findings | Impression | frontal+lateral |
|---|---|---|---|---|---:|
| valid | 1.000 / 5.2 (4) | 0.931 / 2.8 (2) | 1.000 / 32.3 (28) | 1.000 / 11.2 (7) | 37.9% |
| test | 0.999 / 5.1 (4) | 0.929 / 2.9 (2) | 1.000 / 32.5 (29) | 1.000 / 11.5 (7) | 37.7% |

- Indications are as short as IU's (~5 words). They are a symptom or reason, such as a cough or chest pain,
  not a history.
- Comparison is mostly "None." The loader now treats that as empty.
- About 3,770 public-test studies have a frontal and a lateral view, so "~4,000" means all eligible test
  studies, or about 3,000 with one study per patient.

**Archive format (the blocker):**
- `deid_png.part*` is **not a plain tar.** It is a **single zstd frame** (magic `28 b5 2f fd` at byte 0;
  none found in 64 MB windows at 46 GB and 108 GB) holding a tar.
- There is no random access, so the planned header index and range extraction **cannot work.**
- HTTP range reads themselves work through the CDN.

**Member order (from decompressing only the first 256 MB):**
- The prefix held 454 PNGs: 289 test, 163 valid, 2 not matched (train metadata not loaded). Within the
  prefix the members are sorted by patient ID.
- Test and valid together are only 12.5% of all images, so this prefix strongly suggests the archive stores
  the **test + valid images first** (~34k images, ~20 GB, ~13% of the archive) and train after them.

**Proposed fix (awaiting the user's decision):**
- Stream-decompress from byte 0, keep only the selected test-study PNGs (plus valid, if wanted for reader
  validation), and **stop as soon as every selected member has been seen.**
- If the order holds, that reads about 20 GB of compressed data (~13% of the repo, nearly all test/valid
  images). It costs about $0.3 and 15–30 min of CPU.
- A hard cap (for example, abort after 30 GB) guarantees it never turns into a full-repository read.

## 1. Terms: verdict

Source: "ReXGradient-160K Non-Commercial Data Access and Use Agreement v.1, April 7, 2025" (the HF gate text,
read via the public HF API `cardData.extra_gated_prompt`), plus the card and arXiv 2505.00228. The paper text
itself is CC BY 4.0, which covers the paper, not the data.

| Question | What the agreement says | Verdict for us |
|---|---|---|
| Research use | Data is "available for non-commercial research and non-clinical purposes only". Also "No commercial use of the Data is permitted", and no use "in connection with the diagnosis or treatment". | **Allowed.** A course and workshop paper is non-commercial research. |
| Redistribution | We may not "disclose, distribute, release, sublicense, sell ... or otherwise grant access to the Data to any third party, except other users expressly authorized by Harvard". Sharing is limited to project members "whose obligations of use are consistent". | **Forbidden.** No images or report text may go in the repo, the submission zip or the demo. Teammates need their own HF access. |
| Third-party model APIs (OpenRouter → Google/OpenAI) | **Silent.** APIs are not named. But clause A.7(i) bars disclosing or granting access to the Data to any third party. A.6 says "YOU will retain control over the Data". Sending images and reports to OpenRouter, Google or OpenAI hands the Data to third parties that the agreement does not cover. | **Unclear; treat as not allowed.** Self-hosted models on Modal only. Modal is our own compute (the data stays in our volume, under our control, like cloud storage; the HF page even offers "Copy to bucket"). That reading is ours, not the licensor's. To use Gemini or GPT later, email the maintainers first (contact below). |
| Showing example images in a paper or demo | **Silent on single images.** A.7(ii) bars publishing "any compilation or directory of the Data". A.7(i) "disclose ... release" arguably covers publishing an image. Clause 2 requires attribution in "written, visual, or oral public disclosures", which assumes some public reporting of results. | **Unclear; do not show ReXGradient images or verbatim report text until the maintainers confirm.** Use IU/OpenI images for figures and the demo (as now). Report ReXGradient as aggregate numbers only, with paraphrased or synthetic example sentences. |
| Derivative datasets (our edited reports and the bank) | Not addressed by name. The bank contains report text (edited sentences are Data with changes). Releasing it would "distribute" Data. A list of bank study IDs alone could be read as a "directory of the Data". | **Do not release the bank.** Release code plus a deterministic rebuild recipe (seed and pinned revision), so anyone with access can rebuild it. Ask the maintainers before publishing even the study-ID list. |
| Download scope | "YOU will only use and download that portion of the Data that is necessary" and "downloading of the entire ReXGradient-160K Data Repository ... is strictly prohibited". | **Binding on design.** Images ship as one 155 GB tar split into 10 parts, so a normal "cat + tar -x" downloads everything. We therefore index the tar with HTTP range reads of headers and fetch only the selected PNGs (§4). |
| Other duties | Credit the repository and Gradient Health in every public disclosure. No re-identification or linkage. Use the updated version (A.9) and destroy outdated data. Report accidental PHI to MAIDA_Support@hms.harvard.edu (subject "ReXGradient-160K"). Harvard may terminate access, and we must then destroy the data. Do not use the Harvard or Gradient Health names in publicity. | Add the attribution to the paper. Pin the HF revision and re-check A.9 before submission. |

Questions for the maintainers (xiaoman_zhang@hms.harvard.edu, subject "ReXGradient-160K") before the paper:
(1) May images and reports be sent to commercial model APIs that do not retain data? (2) May 1–2 example images
appear in a paper figure? (3) May we release study IDs plus code to rebuild the bank?

## 2. Dataset facts (card, HF API listing, paper; the CSVs were not read)

- **Studies, images and patients:** 160,000 studies, 273,004 images, 109,487 patients, 3 US health systems, 79 sites.
  - Train: 140,000 studies, 238,968 images, 95,716 patients.
  - Validation: 10,000 studies, 17,007 images, 6,964 patients.
  - Public test: 10,000 studies, 17,029 images, 6,807 patients.
  - A further private 10,000-study test set is held by the ReXrank leaderboard and is not in the repo.
- About 1.7 images per study, so many studies have no lateral view.
- **Pinned revision:** `b9277dd929190931f5a8b6ae19f3e3c8aae2f1f7` (2025-12-08).
- **Files:**
  - `deid_png.part00–09` (part00–08 are 15,496,275,782 B each; 156 GB total), an uncompressed tar.
  - `metadata/{train,valid,test}_metadata.csv`: 81.9, 5.8 and 5.8 MB.
  - `metadata/*_metadata.json`: 248, 17.6 and 17.7 MB.
  - `metadata/*_metadata_view_position.json`: 249, 19.6 and 19.7 MB.
  - `metadata/interstitial_pattern_bbox.json`: 193 KB, about 400 radiologist boxes for interstitial patterns,
    Label Studio format, made for RadGame (arXiv 2509.13270).
  - `example/` holds 4 PNGs, 0.2–0.37 MB each.
- **Image path layout:** `<PatientID>/<AccessionNumber>/studies/<StudyUID>/series/<SeriesUID>/instances/<SOPUID>.png`.
- **Images:** PNG converted from DICOM, MONOCHROME1 inverted, 16-bit range, downsampled to 25% of the original
  size (cubic, anti-aliased). Mean about 0.57 MB per image.
- **Reports:** in the metadata, not in separate files. The **Indication, Comparison, Findings and Impression**
  sections were extracted by GPT-4o, and "cases with missing sections were removed" (paper). So every released
  study should have all four sections, possibly some as "None". There is no separate History field; history is
  the Indication.
  - The paper gives the mean length of the training split: Indication 5.11 tokens, Findings 32.27 tokens.
  - **Indications are about as short as IU's (~5 words)**, so P14 (no gain from IU history) probably carries
    over. The specificity of the indications cannot be checked until the CSV is read.
  - `section_report` in the Modal script computes the non-empty share and word counts per section and split.
- **Whether the test reports are withheld:** the public test split appears in the HF `metadata` config as a
  normal split with its CSV. The paper withholds only the *private* ReXrank set. We expect the public test
  reports to be present, but the CSV has not been read to confirm it.
- **Metadata fields (paper):** PatientID, AccessionNumber, PatientSex, EthnicGroup, PatientAge, PatientWeight,
  StudyDate (shifted), InstitutionName, Manufacturer. View position is in `*_view_position.json`.
- **Labels:** no CheXpert-style labels. The only labels are the interstitial-pattern boxes.
- **De-identification:** HIPAA de-identification of text and pixels; dates shifted by up to 365 days per patient.

## 3. Contamination (model cards and papers)

| Model | ReXGradient in training? | Source | Consequence |
|---|---|---|---|
| **CheXOne** (StanfordAIMI, Apr 2026) | **Yes.** CheXinstruct-v2 lists "RexGradient-160K" and ReXVQA (built on ReXGradient) among its 30 training sources. It is evaluated on the ReXGradient test partition, and the authors say they kept to the official splits. | arXiv 2604.00493 §4.1, Table 1 | Use only the official **test** split, and treat CheXOne as having seen this distribution. It can serve as a secondary admission checker only, reported separately, never as a Blue. |
| **CheXagent-2-3b** | Not listed. The CheXagent v1 paper (CheXinstruct, 32 sources) has no ReXGradient but **does include OpenI**, so it is already contaminated on IU. The model card names no data. | arXiv 2401.12208; HF card | Unknown for ReXGradient. Not used here. |
| **MedGemma 27B** (`google/medgemma-27b-it`, v1.0.0, July 2025) | Not listed. Its CXR training data is MIMIC-CXR (+ ChestImaGenome). ReXGradient (released May 2025) is absent from the card and the tech report list. | HF card; arXiv 2507.05201 | Treated as clean, with "not listed ≠ not used" stated. |
| **Qwen3.8-27B** (Aug 2026) | Unknown. The card lists no training data. The images are gated, so web-scrape exposure is unlikely; report text may have leaked through derived public sets. | HF card | Unknown; stated. |
| Gemini 3 Flash / GPT-6.1 Terra | Unknown and not checkable. | | Not used (terms, §1). |
| RAD-DINO (visibility reader) | Not listed (MIMIC, CheXpert, NIH, PadChest, BRAX; Jan 2024). The heads were trained on IU. | | Fine as an independent reader; validate on ReXGradient first. |

## 4. Plan (Modal only; nothing heavy on the laptop)

All steps are entry points in `scripts/rexgradient_modal.py` (app `radarena-rexgradient`, volume
`radarena-rexgradient-data`, secret `RADARENA_HF_SECRET=huggingface-secret`). Before each run, wrap it in
`caffeinate -i`, then run `modal app stop radarena-rexgradient` and check `modal app list` afterwards.
Prices assumed: CPU about $0.05/core-h, L4 about $0.80/h, A100-80GB about $2.50–2.70/h, H100 about $3.95/h.
Per-call costs are calibrated on P11/P13/P14 (Qwen3.8 thinking-on about $0.006/item; single-image calls
about $0.0015).

| Step | What | Compute | Cost | Wall-clock |
|---|---|---|---:|---:|
| 0 | `smoke`: test and valid metadata (~85 MB) + summaries + section stats + one index chunk (1/640 of the tar) to prove that range reads work through the HF/xet CDN | CPU, 2 cores | < $0.10 | 5–10 min |
| 1 | `metadata`: + train CSV and view JSON (train is used only for the decoy pool and label statistics; no train images) | CPU | < $0.05 | 5 min |
| 2 | `index --n-chunks 64`: walk the tar headers with 512-B range reads, each chunk resyncing on a checksum-valid ustar header. About 273k members ≈ 300–600k requests; no image bytes | 64 × 1-CPU containers | $0.20–0.50 | 15–40 min |
| 3 | `select --n 4000 --split test`: studies with Findings, ≥1 frontal + ≥1 lateral, ≥2 verifiable sentences, one per patient (hash-ordered, seed 0) | CPU | < $0.02 | 2 min |
| 4 | `extract`: range-read only the 8,000 selected PNGs (≈ 4.5 GB) into the volume, PNG magic checked | CPU, 16 threads | $0.10–0.30 | 10–25 min |
| 5 | Bank build (below) | L4 + H100 | $5–7 | 3–4 h |
| 6 | Baselines (below) | H100 | $8–12 | 3–5 h |
| | **Total** | | **≈ $14–20 of $25** (80% ping at $20) | **≈ 1 working day** |

If step 0 shows that the CDN refuses range reads, the fallback is to stream each part through a container
and keep only the selected members. That moves 156 GB through Modal (≈ $1, 1–2 h) but is arguably "downloading
the entire repository", so ask the maintainers first.

### Loader and case format (`src/radarena/rexgradient.py`, user requirements)
- `RexCase` keeps the four sections as separate fields: `indication`, `comparison`, `findings`, `impression`.
  They are never merged.
- `verifiable_sentences()` returns **Findings + Impression only** (ids `F1..`, `I1..`). Red edits these two and
  must keep them consistent (`red_v2.consistency_lint` runs over both). Blue verifies only these.
- `blue_payload()` leaves out comparison, metadata and indication. Indication is added only with
  `include_indication=True`, for explicit history arms (P14: a false history harms).
- `to_study_dict()` maps to `radarena.data.Study` fields with `FINDINGS:`/`IMPRESSION:` prefixes, as for IU, so
  the existing Blue and Red code runs unchanged. The sections ride along in `sections`.
- Official splits are kept (`rexgradient-test` and so on). Column names are resolved through alias lists. On a
  mismatch, the loader raises with the real column list, and the metadata run will show which aliases to fix.
- `report_labels()`: coarse report-text labels (effusion side, cardiomegaly / normal heart, device side, focal
  opacity side). They are used only to choose family sources and matching decoys. There is no MeSH here, so
  truth is report-derived, as on IU.

### Bank build: eval v4 recipe on ReXGradient test (`rexgradient-v1`, a held-out test set, never tuned on)
1. **Split freeze:** write the candidate, decoy and control study list from the 4,000-study pool and its
   sha256 before any model call.
2. **Families:** effusion_side, finding_side and device_side (deterministic swaps, reusing
   `build_eval_v4.side_swap_edit`), and effusion_size (`size_edit`). Also cardiomegaly add/remove and
   inserted_finding, rewritten by a **self-hosted** text model (Granite, from the arena v3 red-rewrite volume;
   it is neither a Blue nor the checker), text only. Target about 500 candidates, so that roughly 120–150
   attacks are admitted (eval v4 admitted 50%). Every edit must change every mention across Findings and
   Impression, and pass `consistency_lint` + `validate_family`.
3. **(a) Text-hard:** Qwen3.8-27B in text-only mode, thinking on, with the R1 rule (miss = no explicit
   contradiction) must miss the edit. Qwen3-4B-Instruct also runs, for reporting only. The text-only Blue
   shares weights with Blue 1. This makes the bank harder for Blue 1's own text prior, and the caveat is
   recorded. Cost ≈ 500 × $0.006 ≈ $3.
4. **(b)/(c) Contrastive check, checker ≠ Blue:**
   - The **primary admission checker is Qwen2.5-VL-32B-Instruct** (cached weights, A100). It is not a Blue,
     and nothing indicates ReXGradient exposure.
   - **CheXOne** (the P11 best P4 verifier, L4) runs the same checks as a secondary checker. It is reported
     but never used for admission, because it was trained on ReXGradient.
   - Each candidate gets four calls: true image and decoy, each in both A/B orders. The decoy is another
     test-pool study whose report labels match the edit.
   - Report admission per checker and their agreement.
   - Cost: Qwen2.5-VL ≈ 1,600–2,000 calls × $0.0015 ≈ $2.5–3; CheXOne ≈ $0.3.
5. **Controls:** as many as there are attacks, half report-normal and half abnormal, each with a contradicting
   decoy.
6. **Visibility:** the RAD-DINO heads (IU-trained, so independent) tag each attack visible, faint or unknown,
   after validation on 100 non-bank ReXGradient valid-split studies.
7. Freeze `configs/rexgradient_v1.json` and the bank on the volume. Locally keep only hashes, aggregate counts
   and IDs, never report text or images (§1).

### Baselines (self-hosted only)
- **Qwen3.8-27B, thinking on**, R5-v2 Blue prompt, Findings + Impression only. Conditions: true images, 2
  repeats; decoy and blank images, 1 repeat each. That is ≈ 300 cases × 4 = 1,200 calls × $0.006 ≈ $7.
- **MedGemma 27B probability readout, report-blind:** P10b calibrated per-finding yes/no logprobs for each
  family's question on the true, decoy and blank images. Each attack is then scored by whether the readout
  favours the source over the edited claim. ≈ 300 × 3 conditions × 2–3 questions ≈ 2,500 short calls ≈ $2.
- **Floors:** the text-only floor (step 3, which gives 0 attack catches by construction), and the
  flag-all / flag-every-finding-sentence cheats (no calls).
- **Metrics (eval v4 analyzer):** detection, exact sentence, reason-correct, control flag rate,
  discrimination, image dependence (true − decoy), blank behaviour, and study-level bootstrap CIs (studies
  resampled, one per patient). Results also split by visibility.
- **Outputs:** `reports/rexgradient_baselines.{md,json}` and a row in `EXPERIMENT_LEDGER.md`.

### Paper wording
"A second, multi-site dataset (ReXGradient-160K, official public test split; images and reports processed
only on our own cloud compute)." Credit the ReXGradient-160K repository and Gradient Health. State the
CheXOne contamination. Show no ReXGradient images.

## 5. Open items before running
- The user's own approval to run (the classifier blocked the relayed one).
- Step 0 must confirm: the CSV column names (fix aliases if needed), that test-split reports are present
  (non-empty share), the indication length and specificity against IU, and that range reads work.
- Optional: email the maintainers the three questions in §1.

## Update: bounded prefix stream result (December 6, 12:40 PT)

- Selection: 3,771 of 10,000 public-test studies have both a frontal and a lateral view. Keeping one study per
  patient leaves 3,316 studies (6,632 images).
- The stream ran from byte 0 and **hit the hard 30 GB abort** after 30,000,179,014 compressed bytes, 52,454
  members and 275 s.
- It kept 1,402 of 6,632 selected images: **701 complete test studies** (frontal + lateral), 0.85 GB of PNGs on
  the volume. Nothing else was kept.
- Selected images arrived at a steady ~45/GB after a dense first GB. So the archive is ordered by patient ID
  across all splits, not test-first. The 256 MB prefix probe was misleading: the first patients happened to be
  test/valid.
- Getting all 3,316 studies would mean reading essentially the whole archive (~155 GB), which the terms forbid.
  Stopped as instructed.
- The 701 complete studies are enough for a smaller bank (estimate: 50–90 admitted attacks plus equal controls).
  `scripts/rexgradient_bank_modal.py` (candidates → text-only Blue → Qwen2.5-VL-32B check + CheXOne secondary →
  freeze → Qwen3.8 thinking Blue + MedGemma readout → analysis) is written and ready, and works on whatever
  complete studies are on the volume.
- Modal spend so far ≈ $0.15 (CPU only).

## Update: 50% read for bank v2 (December 6, 14:49–15:00 PT)

- The user directly approved a larger read: "Then just do like 50% read. That should be fine." They were told
  that the "only download what's necessary" clause makes this doubtful and that the risk is theirs
  (`docs/final/AUTONOMY_POLICY.md`).
- The stream ran again from byte 0. Its hard stop was 50% of the archive: 77,481,378,911 of 154,962,757,822
  bytes. It read 77,485,573,214 bytes, 4.2 MB (one download chunk) past the cap, and scanned 135,553 files.
- Only selected public-test frontal + lateral PNGs were written (one study per patient; images already on
  the volume were skipped). Everything else was discarded as it streamed.
- Result: 1,964 new images, 3,366 selected images in total, **1,683 complete test studies** (701 before).
  Nothing left Modal. The run summary is on the volume as `stream_extract_test_cap77481378911.json`.
- Recommended afterwards: the user emails the maintainers describing exactly what was read and kept.
