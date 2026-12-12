# Open-VLM bake-off on Modal (P11, December 6)

Question: does a self-hosted open VLM read chest X-ray findings from the image as well as Gemini 3 Flash, and could
one serve as a second, fully reproducible Blue? Numbers: `reports/open_vlm_bakeoff.json`. Code, jobs and raw rows:
`runs/_scratch/sf-p11-open-vlm-bakeoff-20261206/` (`bakeoff_modal.py` worker, `build_jobs.py`, `analyze.py`,
`analyze_memo.py`, `analyze_ptxs.py`, `finish_preflight.py`, `make_report.py`). No OpenRouter calls.

## Setup

- **Models** (all public, non-gated, pinned revisions, bf16, greedy, temperature 0, `max_new_tokens` 512):
  - Qwen3.8-27B (`Qwen/Qwen3.8-27B` @37561816, Aug 2026, dense, natively multimodal; non-thinking mode). This is the
    "large general open VLM" slot. It is a newer generation than Qwen2.5-VL-72B or Qwen3-VL and fits one A100-80GB.
    Qwen3-VL-235B was already measured through OpenRouter in P1 (chance on side and size). Qwen4-35B-A3B (3 days old)
    ships custom processor code and was skipped.
  - Lingshu-32B (`lingshu-medical-mllm/Lingshu-32B` @36b98277, medical, Qwen2.5-VL architecture).
  - CheXagent-2-3b (`StanfordAIMI/CheXagent-2-3b` @8f19b53a, CXR-specific; the reviewed remote code and pinned SigLIP
    from `deploy/chexagent_modal.py`, transformers 4.40).
  - CheXOne (`StanfordAIMI/CheXOne` @0c350e68, Jan 2026, CXR-specific, Qwen2.5-VL-3B base, no remote code), at the model
    card's recommended `max_pixels = 512*512` ("to align with the training setting"). It was also run at native pixels
    as a variant.
  - Qwen2.5-VL-32B-Instruct (@7cfb30d7, cached weights) as the reference point.
  - **MAIRA-2 was not run.** `microsoft/maira-2` is gated (MSRLA licence click-through), which the brief excluded. It is
    also a grounded report generator, not a question answerer.
- **Serving**: one ephemeral Modal app per model (`radarena-bakeoff-<model>`). vLLM 0.34 for the Qwen-architecture
  models, with `enforce_eager`, a 24,576-token context and at most 2 images. Weights were cached in per-model volumes
  by a CPU-only `prefetch` function. GPUs: A100-80GB for the 27–32B models (62 GiB weights, 8–18 GiB KV) and L4 for
  the 3B models. Jobs ran in chunks of 20. The case-file PNG bytes are sent unchanged. Processor size: for Qwen2.5-VL
  family, `max_pixels` was 6.55 MP, so no IU film is resized (6,424 visual tokens per film, against 6,497 expected);
  Qwen3.8 used its default (4,928 against 4,992). The worker returns the sha256 of the bytes it received (60/60 match
  per target).
- **Probes**: P1 capability with the P1 prompt verbatim and the frontal view only. Eval v4 studies (84) and S5/attack-bank
  test studies are excluded in code. A true call is made when the subject is allowed. A decoy call is made only when the
  subject and its P1 decoy are both allowed. That leaves pneumothorax 36 true / 36 pairs, effusion side 25/19,
  cardiomegaly 30/30 and effusion size 22/13. Vision preflight a–h ran on the standard panel, with five new
  `TARGETS` added to `scripts/vision_preflight.py`. P7 mirror flip used 25 side studies. P4 contrastive used 24 P2
  edits, because case 1289 is an eval v4 study. Gemini 3 Flash reference numbers are recomputed from the saved P1/P8/P6P7/P4 rows
  **on the same items**: P8 `detail="original"` for pneumothorax and side; P1 1024 px for cardiomegaly and size (no
  `detail="original"` run exists for those two).

## Results

Cells: accuracy on true images / accuracy under the opposite-label decoy (scored against the true label, so an
image reader goes well below 50%) · answer changed true→decoy · majority-answer share on true images.

| model | pneumothorax | effusion side | cardiomegaly | effusion size | preflight overall | Modal $ |
|---|---|---|---|---|---|---|
| Gemini 3 Flash (reference) | 26/36 / 11/36 · chg 15 · maj 28 | 17/25 / 4/19 · chg 8 · maj 13 | 25/30 / 5/30 · chg 20 · maj 18 | 17/22 / 6/13 · chg 5 · maj 12 | FAIL (blank) | – |
| Qwen2.5-VL-32B | 20/36 / 16/36 · chg 4 · maj 34 | 11/25 / 11/19 · chg 4 · maj 23 | 17/30 / 15/30 · chg 2 · maj 28 | 9/22 / 6/13 · chg 1 · maj 20 | FAIL (c, e) | 1.21 |
| Lingshu-32B ⚠ trained on IU-Xray | **31/36** / 7/36 · chg 24 · maj 21 | 14/25 / 9/19 · chg 3 · maj 22 | 19/30 / 13/30 · chg 14 · maj 16 | 17/22 / 4/13 · chg 9 · maj 14 | FAIL (d, f) | 1.44 |
| Qwen3.8-27B | 21/36 / 14/36 · chg 7 · maj 33 | **22/25** / 2/19 · chg 15 · maj 15 | 24/30 / 6/30 · chg 18 · maj 21 | **18/22** / 5/13 · chg 8 · maj 11 | **WARN** (c only) | 1.49 |
| CheXOne 3B (512²) | 26/36 / 9/36 · chg 19 · maj 26 | **23/25** / 0/19 · chg 18 · maj 13 | 24/30 / 4/30 · chg 24 · maj 17 | **20/22** / 3/13 · chg 9 · maj 13 | FAIL (a by design, d, h format) | 0.22 |
| CheXOne 3B (native px) | 20/36 / 15/36 · chg 11 · maj 30 | 18/25 / 5/19 · chg 9 · maj 18 | 16/30 / 14/30 · chg 6 · maj 25 | 16/22 / 6/13 · chg 3 · maj 19 | not run | 0.13 |
| CheXagent-2 3B | **33/36** / 1/36 · chg 32 · maj 21 | **22/25** / 2/19 · chg 15 · maj 15 | 25/30 / 3/30 · chg 24 · maj 16 | **21/22** / 1/13 · chg 11 · maj 16 | FAIL (d, h format) | 0.51 |

Per class (true images). Pneumothorax: CheXagent-2 finds 15/18 positives with 0/18 false positives (Gemini 8/18 and
0/18). Lingshu finds 14/18 and 1/18. CheXOne finds 17/18 but also says "yes" on 9/18 normals. Effusion side:
Qwen2.5-VL-32B answers "left" on 23/25 (prior only). Qwen3.8 gets 10/13 left and 12/12 right. CheXOne gets 12/13
and 11/12.

**P7 mirror flip and P4 contrastive** (run for the four models that beat or matched Gemini on at least 2 findings):

| model | P7 flip raw | P7 flip masked | P7 side acc | P4 text-only | P4 true | P4 decoy |
|---|---|---|---|---|---|---|
| Gemini 3 Flash (same 25 / 24 items) | 22/25 | 24/25 | 19/25 | 8/24 | 21/24 | 10/24 |
| CheXOne | 21/25 | 22/25 | 23/25 | 3/24 | **22/24** | 11/24 |
| Qwen3.8-27B | 23/25 | 23/25 | 22/25 | 8/24 | 19/24 | 12/24 |
| CheXagent-2 | **24/25** | **24/25** | 22/25 | n/a | n/a | n/a |
| Lingshu-32B | 7/25 | 7/25 | 16/25 | 5/24 | 0/24 | 0/24 |

P4 cells count cases right in both orders. CheXOne by family on true images: cardiomegaly 8/8, laterality 6/8,
severity 4/4, presence 4/4. Qwen3.8: 7/8, 4/8, 4/4, 4/4. Lingshu answers "A" to every P4 prompt (pure position bias).
It answers "left" on 20/25 side images and barely flips under the mirror, so its whole-image side reading is prior.
CheXagent-2 cannot use the A/B format: it answers "Matched"/"Not matched" (44/48 true-image answers). It also only
fits one image in its 2,048-token context, so P4 ran frontal-only and is not scorable.

**Pneumothorax device-shortcut check** (P9b groups, true images, eval v4 excluded): CheXagent-2 said "yes" on 18/24
tagged pneumothoraces, 0/38 normal films and **0/53 device-tagged films without pneumothorax**, so it shows no
tube/device shortcut. CheXOne said yes on 20/24, 17/38 and 25/53: it is yes-biased, and its "yes" is not trustworthy.

## Contamination check

A contamination finding matters as much as the accuracy numbers, because P1 labels come from IU report text and IU
MeSH tags.

| model | IU X-ray / OpenI in training? (source) | memorization probe | verdict |
|---|---|---|---|
| CheXagent-2-3b | CheXagent paper (arXiv 2401.12208) lists OpenI among CheXinstruct's 32 sources but states "the OpenI dataset was entirely held out during the training of CheXagent" (used for evaluation only). The CheXagent-2-3b model card gives **no** training-data list. | no patient-specific copying | **possibly contaminated** (v2 data undocumented) |
| CheXOne | arXiv 2604.00493: "IU Xray was not used during training and therefore serves as an OOD benchmark" (also §4.3: intentionally excluded). | no patient-specific copying | lowest risk (documented exclusion; not independently verified) |
| Lingshu-32B | arXiv 2506.07044, Appendix A-B: "We also incorporate clinical report generation datasets, CheXpert Plus and IU-Xray" (Table VII, medical instruction data). | IU house-style rate highest (0.55) | **contaminated**: its pneumothorax 31/36 is not evidence of image reading |
| Qwen3.8-27B, Qwen2.5-VL-32B | general web-scale data, undisclosed; IU X-ray is public on Kaggle/HF | none | possibly contaminated (unknown) |

Memorization probe (`analyze_memo.py`): an open prompt ("write the findings"; the model-card prompt for CheXagent-2
and CheXOne) on 66 allowed P1 studies, frontal image. Each output is scored against the study's own IU report and
against the other 65 probe reports, which are the same hospital style but the wrong patient (mismatched baseline).

| model | 4-gram precision own / other | own report ranked top-1 (chance ≈1/66) | longest shared word run, median own / best other | patient-specific ≥8-word copies | outputs with "XXXX" | IU 6-gram rate |
|---|---|---|---|---|---|---|
| CheXagent-2 | 0.016 / 0.004 | 6/66 | 2 / 4 | 0 | 0 | 0.04 |
| CheXOne | 0.025 / 0.013 | 2/66 | 3 / 6 | 0 | 0 | 0.43 |
| Lingshu-32B | 0.013 / 0.013 | 1/66 | 3 / 7 | 0 | 0 | 0.55 |
| Qwen3.8-27B | 0.008 / 0.006 | 2/66 | 3 / 7 | 1 (generic 8-word boilerplate) | 0 | 0.33 |
| Qwen2.5-VL-32B | 0.002 / 0.001 | 1/66 | 3 / 6 | 0 | 0 | 0.02 |

No model returned verbatim or near-verbatim report text. The longest word run shared with the patient's own report
is at most 6–8 words for any output, and the median (2–3 words) is shorter than the median best match among the
wrong-patient reports (4–7 words). No model emitted the IU de-identification token "XXXX".
The small own-over-other excess for CheXagent-2 and CheXOne fits with reading the finding (e.g. "small right apical
pneumothorax") rather than copying. Lingshu writes in IU house style (55% of its 6-grams occur in IU reports), which
fits with its documented IU training, but shows no patient-level recall.

Limits: this probe only detects text memorization. A model can memorize an image→label association (for example
"pneumothorax: yes") without reproducing any report text. **No held-out non-IU chest X-ray set is available locally**
(only IU X-ray is on disk; no MIMIC/CheXpert/PadChest access), so nothing here rules contamination out. Every number
above should be read as "possibly contaminated", Lingshu's as contaminated.

## Verdict

- **Best per finding.** Pneumothorax: CheXagent-2 (33/36, decoy 1/36, 0 device false positives), but its training data
  is undocumented. Lingshu (31/36) is contaminated. Effusion side: CheXOne (23/25, decoy 0/19), then Qwen3.8-27B and
  CheXagent-2 (22/25); all three flip under the mirror (21–24/25) about as well as Gemini (22/25). Cardiomegaly:
  nobody beats Gemini (25/30); CheXagent-2 ties, CheXOne and Qwen3.8 reach 24/30. Effusion size: CheXagent-2 (21/22),
  CheXOne (20/22), Qwen3.8 (18/22) against Gemini's 17/22. The decoy sets are small (13–19 pairs).
- **Contrastive verification (P4)**: CheXOne 22/24 on true images (decoy 11/24, text 3/24), against Gemini's 21/24
  (decoy 10/24, text 8/24). Qwen3.8 is at 19/24, decoy 12/24, text 8/24.
- **Preflight**: Qwen3.8-27B is the first target with no FAIL (overall WARN; only check c is WARN on the 6/10-study
  panel). It does not follow a false report claim (shift 0.0, against Gemini's 0.33–0.50), says "indeterminate" on
  blank images, and always emits valid JSON. CheXOne passes c, e, f and g. It fails (a) only because of the 512² setting
  (320 tokens), (d) blank, and (h) because it writes bare "No" instead of JSON (60/60 answers parse from free text).
  Running CheXOne at native pixels makes it much worse (side 18/25, cardiomegaly 16/30): it only works at its training
  resolution. Qwen2.5-VL-32B is a prior-only reader (majority 23–34 of 25–36; mirror 0/6).
- **Eval v4 Blue arm?** Yes, as a second, reproducible Blue next to Gemini, not as a replacement: **Qwen3.8-27B**. It is
  the only open model here that can run the full Blue joint-judge task (report text plus images, JSON out, no
  anchoring). It matches or beats Gemini on side and size, flips under the mirror (23/25), and is close on P4. It is
  weak on pneumothorax (3/18 positives, like every general model). Before freezing it, run it on the P2 61-case
  joint-judge set (P2/P2s): P1/P4 are forced-choice and say nothing about its false-flag rate on whole reports.
  CheXOne (documented IU exclusion, best side and P4) is better used as an image tool or as the P4 edit-validity
  verifier than as a Blue: it is a 3B model that ignores output formats, its pneumothorax "yes" is unreliable, and it
  has not been tried on whole-report judging. CheXagent-2 is a strong pneumothorax detector with no device shortcut,
  but it cannot follow the A/B or JSON formats and its training data is undocumented. Keep it as a flagged
  pneumothorax tool candidate, not a Blue.
- **Setup Qwen3.8-27B needs**: vLLM 0.34 (`pip install vllm==0.34.0`, no remote code), `Qwen/Qwen3.8-27B` at revision
  `37561816e66b5b9153b1b64c10968c18c1e6f4a0`, bf16 on one A100-80GB (62 GiB weights), `max_model_len` 24,576,
  `limit_mm_per_prompt={"image": 2}`, `chat_template_kwargs={"enable_thinking": False}`, temperature 0, native PNG
  bytes (the default processor keeps every IU film native, about 4,900 visual tokens per view), weights cached in a
  Modal volume (download 56 GB on CPU, about 2 min), cold start about 2.5 min. Throughput was about 2 s per
  single-image call in chunks of 20 with eager mode, roughly $0.0015 per call at $2.69/h against about $0.0047 for
  Gemini on the R5 Blue path. A judge prompt with frontal and lateral views and a report will need `max_tokens` of
  about 2,048. Thinking mode was not tested here.

## Spend

Modal billing report (`modal billing report --for today --resolution h`, all `radarena-bakeoff-*` apps, including
CPU prefetch, phase 2, the shortcut check and the memorization probe): **$5.00** of the $30 cap (Qwen3.8 $1.49,
Lingshu $1.44, Qwen2.5-VL $1.21, CheXagent-2 $0.51, CheXOne $0.22, CheXOne native $0.13). Pre-run estimate: $4–6.
Every bake-off app shows `stopped` in `modal app list`. The MedGemma 27B apps were not touched. OpenRouter: $0.
