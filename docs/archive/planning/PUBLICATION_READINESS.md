> Archived historical planning document. Its dates, job states, proposed work and
> machine-specific instructions describe an earlier project state; use the root
> README for current setup, navigation and experiment reproduction.

# Is RadArena rigorous enough for a workshop paper or abstract? (December 6)

## Contribution most likely to be useful
**An adversarial arena gives misleading results unless every attack provably needs the image.**
Our evidence:
- the S5 bank was passable from text (R1);
- decisions did not change when another patient's X-ray was swapped in (S1c);
- the inspector echoed the report (audit);
- a blind checklist depended on the image for only 9–17% of answers (R2).

Fix: an admission protocol for attacks. An attack is kept only if it is text-consistent, a text-only
Blue misses it, and a contrastive check picks the original with the true image but not with a decoy.
Score with reason-correctness and image dependence. The arena (Red v2 plus admission) then becomes a
generator of image-hard verification tests.

Co-evolution is a second contribution if R5 shows gains on eval v4. Otherwise it is reported as a
negative result.

The novelty check against ReXErr, RadEval, MMStar-style vision-indispensability filtering and
EchoBench is in progress: `docs/final/LIT_SMALL_PTX_AND_IMAGE_NECESSITY.md`.

## What holds up already
- Frozen configs and hashes; held-out test studies kept out of training.
- Cheat floors; study-level paired bootstrap; audited spend.
- Decoy and blank-image controls; text-only floor.
- Traces for every episode.
- Negative results reported as they are.

## Gaps a reviewer would hit, and the fixes

| Gap | Fix | Status |
|---|---|---|
| Test bank passable from text | eval v4: image-hard admission, about 60 new studies | building |
| Small n (20 studies) | eval v4, 3 repeats | building |
| Hits counted with the wrong reason | reason-correct metric | in eval v4 |
| Gate drops correct flags | gate fix + quote repair | in R5 |
| One Blue model | at least 2 Blue models (Gemini 3 Flash + one open model with crops) | todo |
| One dataset (IU/OpenI), labels from reports | No clinician available (user, Dec 6). Judge v2 instead: textbook-distilled knowledge cards, a panel from 3 model families, validated against injection labels, MeSH tags, anatomical-impossibility checks and known-answer probes; kappa and calibration reported. State plainly that this is not clinician truth. Second dataset if access allows | building |
| Admission checker could favour the model that built it | admission model ≠ Blue model; report results per checker | in eval v4 |
| Co-evolution claim | R5: arena vs arena+gym vs gym-only on eval v4, forgetting matrix | launching |

## Venue fit (deadlines to be checked)
Health-ML workshop or abstract tracks, e.g. ML4H findings or abstract, MICCAI or NeurIPS/ICLR
workshops on medical foundation models or trustworthy evaluation. A full main-conference paper
would need a second dataset and the clinician study.

## Novelty check (literature review, `docs/final/LIT_SMALL_PTX_AND_IMAGE_NECESSITY.md`)
- Not new: text-only floors, image swaps and vision-indispensability filtering (MMStar, MMMU-Pro,
  Cambrian-1, Lotfinia et al. 2026 on chest X-ray VQA).
- Likely new:
  - (1) a report-verification arena shown to be passable without the image;
  - (2) using text-only failure plus a true-vs-decoy contrastive check to decide which adversarially
    generated edits are admitted.
- Closest prior work: Lotfinia et al. 2026; Cheng et al. 2026 (report side). Check the results
  tables of CorBenchX, RADAR and Cheng 2026 before submission; only their abstracts were read.
- Small pneumothorax: frontier VLMs reach 0.17–0.23 sensitivity on SIIM (Kale & Bajwa 2026). Report
  it as a capability limit, test the XRV res512 classifier as a tool (P9), and treat a 1024-px SIIM
  segmenter as an optional extension.
