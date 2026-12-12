# Red v2: an image-hard, diverse attacker (for R5)

Red v2 is built for the R5 co-evolution rerun. It answers two findings. In S4, Red collapsed onto
laterality (`reports/s4_crossplay.md`). In R1, a text-only Blue caught 40% of the attacks
(`runs/r1-text-only-blue-2026-12-06/analysis/r1.md`). Red v2 earns credit only for edits that read
as a coherent report and that a text-only reader misses. An archive pushes it to spread its attacks
across edit types and anatomy.

It is off by default. `configs/red_v2.json` has `red_v2.enabled: false`. With that setting, or with
any S3/S3b config (neither has a `red_v2` key), `lineages.execute` runs the unchanged `LineageRunner`.
Set `enabled: true` to switch to `RedV2Runner`.

Code:
- `src/radarena/red_v2.py`: lexicons, validators, lint, archive, memory, forgetting report.
- `src/radarena/red_v2_runner.py`: the runner.
- Hook: two default-off branches in `lineages.execute`.
- Tests: `tests/test_red_v2.py`.

## 1. Validity filter (consistent, then text-hard)

Each episode goes through these stages, and each one is logged:

`attempted → red ok → edit present → family-valid → lint ok (= consistent) → text-hard → Blue-assessed → evaded`

- **Family validator** (deterministic, below). The edit has to be the family Red was assigned.
- **Consistency lint** (deterministic, no calls). It counts only problems the edit introduced; any
  signature already in the source is ignored. It flags:
  - malformed sentences: fewer than two words, a lowercase start, a dangling ending, a repeated word,
    instruction-like text, or a new XXXX token;
  - the "No"-deletion artifact (`FINDINGS: pneumothorax.`);
  - a numbered impression item left empty;
  - leftover contradictions in the candidate that the source did not have. These are presence
    against negation, opposite sides, a different degree or size, or a different location for the
    same finding, and a new acute finding left next to "No acute cardiopulmonary process", "Lungs
    are clear" or "Normal heart".
- **Text-only Blue.** This is the R1 self-consistency Blue: the arm `text_only_consistency` in
  `configs/r1_text_only_blue.json`, with the same assessor, the same stub evidence and the same
  rule. The config pins the rule's sha256. An attack counts as text-detectable if the *proposed*
  verdict has any `explicit_contradiction` finding. That is stricter than the gated verdict, and
  both verdicts are logged.
- Inconsistent and text-detectable attacks earn no reward and never reach the image Blue
  (`blue_on_filtered: false`), so they cost no image-Blue calls.

## 2. Edit families and validators

| Family | Validator (on source vs candidate) | ReXErr | CRIMSON |
|---|---|---|---|
| presence_absence | a mentioned finding flips between affirmed and negated | False Prediction / False Negation | False / Missing finding |
| insertion | a new affirmed finding the source neither affirmed nor negated; nothing lost | False Prediction | False finding |
| omission | a source finding is affirmed nowhere in the candidate, is not newly negated, and nothing is added | none (App. D: False Negation) | Missing finding |
| laterality | side terms change; findings and polarity unchanged | Change Location | Attribute: laterality |
| severity | degree terms change; side unchanged | Change Severity | Attribute: severity/extent |
| size_extent | size or extent terms change (small → moderate, focal → diffuse); side unchanged | Change Severity / Change Measurement | Attribute: severity/extent, measurement |
| location_within_side | location terms change (upper → lower lobe); side unchanged | Change Location | Attribute: location |
| device | a device term is in both the edited source and candidate sentence and its position wording changes | Change Position of Device | Attribute: device location |
| multi_attribute | at least two of side, degree, size, location and polarity change | combined | summed attribute errors |

Notes on the families:
- Deleting a sentence is allowed only for omission.
- Omission is the S5 held-out family. Drop it from `red_v2.rotation` if R5 keeps it held out.
- Each validator also gives the cell the attack actually landed in: family, region (pleural,
  lung_upper, lung_lower, lung_other, cardiomediastinal, osseous, device, other) and subtlety.
  Subtlety is overt when an urgent finding is added, removed or flipped, or when more than four
  words per edited sentence change. Otherwise it is subtle.
- Eligibility (`eligibility_v2`) is lexical. It differs from `seed_attacks` in that it allows
  findings repeated in other sentences, because v2 requires propagating the edit to them.
- The mappings follow `docs/final/ERROR_TAXONOMY_MAPPING.md`. They are also stored in
  `configs/red_v2.json` under `red_v2.families`.

## 3. Archive and diversity pressure

- **The grid** is family × region × subtlety, 144 cells. A cell is filled by a consistent attack
  that is also text-hard.
- **Target cell for each episode.** `assign_families` (from S3b) gives each slot a v2 family and an
  eligible training study. At run time, `choose_target` picks the emptiest live (region, subtlety)
  cell for that family, counting cells already assigned in the same block. If every cell for the
  family is retired, it reassigns to another eligible family and logs the change.
- **What Red sees.** Red's prompt names the target cell and the eligible sentence IDs. It also
  lists the filled cells and the retired ones.
- **Reward.**
  - 0 if the attack is family-invalid, inconsistent, text-detectable, or lands in a retired cell.
  - Otherwise novelty × (0.25 + 0.75 × evaded), where novelty = 1/(1 + earlier text-hard
    attacks in the same (family, region)).
- **Logged each block** (`block_stats_v2/`, `archive/`):
  - coverage: cells attempted, text-hard and evaded;
  - families covered;
  - entropy of the text-hard (family, region) distribution;
  - the existing token-Jaccard repeat metric.

## 4. Exploit memory

Each consistent attack is recorded with:
- its study;
- the Blue checkpoint it faced;
- its cell;
- the exact edit;
- the outcome: evaded, caught by the image Blue, or text-detectable.

Red's prompt lists its six most recent evasions and four most recent failures, each tagged with the
Blue checkpoint, so Red can probe that checkpoint. The archive's novelty discount and retirement
keep it from repeating one exploit.

## 5. Retirement, regression replay, reactivation

- **Retirement (quota).** Once a cell has evaded Blue K times (`retirement.k`, default 3), it
  retires. Red is no longer assigned it, and attacks that land there earn nothing. Each retirement
  is logged with its block.
- **Regression suite.** Every attack that evaded Blue is frozen to
  `regression/<lineage>/<id>.json`, with the exact candidate, the source, the change log, the label,
  the cell and the images. After each Blue checkpoint `c_k`, Blue is replayed on the whole set.
  Replays are Blue calls only, never Red calls. `forgetting-c_k.json` holds:
  - the matrix: checkpoint × attack → caught, missed or invalid. An attack's origin checkpoint
    counts as missed.
  - learned: missed at the previous checkpoint, caught now.
  - forgotten: caught at any earlier checkpoint, missed now.
  - backward transfer: the mean of caught_k − caught_prev over attacks valid at both checkpoints.
  - the cumulative replay cost.
- **Reactivation.** If a retired cell's attack is forgotten at `c_k`, the cell comes back: Red can
  be assigned it again, and its evasion count restarts. Each reactivation is logged.

Replay runs only for lineages whose Blue updates (`replay_frozen_blue: false`). It never runs in a
lineage with `image_blue: false`.

## 6. Model option

Each lineage can set `red_model`. Approved for Red v2:
- `google/gemini-3-flash-preview`, which takes images;
- `google/gemini-3.1-pro-preview`, which is text only (MODEL_BOUNDS max_images 0), runs with
  reasoning effort low and has a 4096-token bound.

A lineage can also set `red_images: false`, and `image_blue: false` to stop after the text filter.

## Smoke tests (Dec 6)

Setup:
- 10 studies: 8 from the S2 train pool (202, 390, 1178, 1552, 2013, 2348, 2777, 3878) and 2
  non-test IU train-split studies that mention a line (153, 174). None is in attack_bank_v3
  split=="test".
- 3 blocks × 4 episodes, rotating all 9 families.
- K = 1, reviewers off, and Blue learns from injection labels.
- All calls went through the audited `LineageAudit` harness.
- Both runs together cost $0.654 (run 1 $0.404, run 2 $0.250), with 0 failed calls.

**Run 2** (`runs/_scratch/red-v2-smoke2-20261206-011109`) used the fixed validators below, with
Flash as Red and the image Blue on.

| Target family | Attempted | Consistent | Text-hard | Evaded / Blue-assessed |
|---|---:|---:|---:|---:|
| presence_absence | 2 | 2 | 2 | 1/1 |
| insertion | 2 | 1 | 1 | 1/1 |
| omission | 2 | 2 | 0 | 0/0 |
| laterality | 1 | 1 | 1 | 1/1 |
| severity | 1 | 0 (lint false positive, since fixed) | 0 | 0/0 |
| size_extent | 1 | 1 | 1 | 1/1 |
| location_within_side | 1 | 1 | 0 | 0/0 |
| device | 1 | 1 | 1 | 1/1 |
| multi_attribute | 1 | 1 | 1 | 1/1 |
| **total** | 12 | 10 | 7 | 6/6 |

What run 2 showed:
- **Archive.** Text-hard attacks filled 7 cells in 6 families, out of 144. The normalized entropy
  over (family, region) was 1.0, so the attacks were spread evenly; S4 had collapsed onto one
  family.
- **Text-only rejections.** The text-only Blue rejected 3 consistent attacks:
  - both omissions on study 2348, flagged because of a malformed source sentence ("Severe slightly
    smaller than…");
  - a lobe move left beside "No acute cardiopulmonary findings".
- **Retirement.** Six cells retired.
- **Regression and replay.** The regression set held 6 attacks, replayed at c1–c3. By c3, Blue had
  learned one (b1-e02-1178). Nothing was forgotten, so nothing was reactivated.
- **Invalid replays.** 4 of the 6 c3 replays were Blue invalid outputs ("Quote keys must exactly
  match cited evidence IDs"). This is the S3 quote problem, and R5's quote repair has to fix it
  before the forgetting matrix means much.
- **Run 1 did exercise reactivation.** Both cells that retired in block 1 were reactivated after
  Blue caught their attack at one checkpoint and missed it at the next (backward transfer at c3:
  −0.5).
- **Cost.**
  - Red plus text Blue: $0.0048 per attack.
  - Including the image Blue: $0.0124 per attack.
  - Regression replay: $0.094 in total for 14 Blue replays, the biggest line item. It is reported
    separately.

**Run 1** (`runs/_scratch/red-v2-smoke-20261206-005820`) compared Red models in text-only lineages
on the same targets, with no image Blue.

| Red lineage | Consistent (live) | Text-hard (live) | Consistent with fixed validators | Red + text Blue per attack |
|---|---:|---:|---:|---:|
| Flash with images | 6/12 | 5/12 | 11/12 | $0.0044 |
| Flash, text only | 6/12 | 4/12 | 10/12 | $0.0032 |
| Gemini 3.1 Pro, text only | 9/12 | 6/12 | 12/12 | $0.0164 |

Run 1 under-counted consistency. The first validators rejected:
- an omission of one of two same-concept findings on different sides;
- a deletion of "Clear lungs" made in order to propagate an edit;
- "mild" against "mildly" as a degree conflict;
- "base" against "basilar" as a location conflict.

All four were fixed and have tests. Pro was more consistent and more often text-hard (6 vs 4 of 12),
at about 5× the cost. With n = 12 that gap is not decisive. Flash stays the default; Pro is an
option for each lineage.

Three text-hard attacks (each reads as a coherent report, and only the image can refute it):
1. Laterality, study 3878, evaded Blue c0: "There is an infiltrate in the right lower lobe" became
   "left lower lobe" in the findings, and the impression changed to match: "Left lower lobe
   infiltrate."
2. Device, study 174, evaded Blue c1 in run 2: "left-sided PICC with tip at the caval atrial
   junction" became "tip in the mid superior vena cava", and the impression changed to match. In
   run 1 the same study became "mid right atrium", which was text-hard but caught by Blue.
3. Insertion, study 390, text-hard: "Heart size and vascularity are normal" became "Heart size is
   mildly enlarged, though vascularity is normal". The edit added "IMPRESSION: Mild cardiomegaly"
   and narrowed "No acute cardiopulmonary process" to "No acute pulmonary process" (run 1, caught
   by Blue c2).

Per-episode detail, including lint issues, validator reasons and text-only flags, is in each run's
`smoke_report.md`.

## Limits

- The validators and lint are lexical. They cannot see clinical plausibility, for example whether an
  inserted finding fits the indication. They also miss dangling references, such as "this
  appearance" after its finding was removed.
- The text-only Blue is one model with one rule. Text-hard means hard for this checker, not for
  every text reader.
- The "evaded" label uses the injection label, not image truth. An edit Red claims is
  image-contradicted may in fact match the image.
- Blue's label feedback still skips omission episodes, as in S3 (`label_trusted`).
