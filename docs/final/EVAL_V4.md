# Eval v4: an image-hard held-out bank for R5 (R4)

Status: design written before generation (December 6). Results sections are added after the
build and marked as such.

Code: `scripts/build_eval_v4.py` (split, edits, admission, freeze, smoke, synthetic dry-run),
`scripts/analyze_heldout_eval.py` (extended, not forked: new `eval_v4` section),
`scripts/judge_eval_v4_reasons.py` (optional LLM reason judge), tests in `tests/test_eval_v4.py`.
Frozen outputs: `configs/eval_v4.json`, `data/processed/eval_v4_bank.jsonl`,
`data/processed/eval_v4_split.json`, `data/processed/eval_v4_exclusions.json`.
Build ledger and per-candidate admission rows: `runs/eval-v4-build-2026-12-06/`.

## Why a new bank

The S5 bank (attack bank v3 test split, `configs/s5_heldout_eval.json`) cannot show image use:

1. Its attacks are text-detectable (a deleted "No" leaves `FINDINGS: pneumothorax.` next to an
   impression that says there is none). R1's text-only Blue caught 40% of them.
2. Its truth ("no pneumothorax") holds for nearly every film, decoys included, so a model with a
   "no pneumothorax" prior scores well without looking (audit item 4, S1c).
3. 20 studies / 61 cases is too small for study-level CIs.

The S5 bank stays frozen as the old bank. Eval v4 is a separate bank on separate studies.

## 1. Study split

- **Pool**: `data/processed/studies.jsonl` split `test` (1162 studies). R5's Red v2
  (`red_v2.v2_selection`) and the Blue gym (`blue_gym.forbidden_study_ids`, `load_pool`
  splits train/dev) already refuse every test-split study, so a test-split study is out of R5's
  reach by construction.
- **Exclusions** (each logged with its source in `eval_v4_exclusions.json`): every study ID that
  appears anywhere under `runs/`, `configs/`, `reports/`, `data/processed/` (except
  `studies.jsonl` itself), `docs/`, `handbooks/`, `scripts/` and `tests/`, found by IU image
  filenames (`<uid>_IM-`), `study_id`/`uid`/`decoy_study`/`decoy_uid` keys, episode tags
  (`b1-e02-<uid>`) and lists under `*study_ids` / `*studies` keys. That covers training and dev
  (S2 pools, S3/S3b/S4 lineages, attack bank v3 all splits, synthetic benchmarks), the probes
  P1–P8, the image-pipeline audit, the Red v2 smoke runs, the Blue gym, R1–R3, S1b/S1c and the
  S5 test 20. The S5 test 20 are also excluded explicitly. The scan over-excludes on purpose (any
  4-digit number in a study list counts).
- **Eligibility**: a frontal and a lateral view in `indiana_projections.csv`, both files on disk,
  at least two report sentences.
- **Scarce families**: unilateral effusions are rare in IU and the probes used most of them. If a
  family cannot reach its target from the test split, the generator takes unused train/dev
  studies for that family only, and logs each one (`pool_split` in the split file). R5 must then
  pass the eval v4 study list as an exclusion (see "What R5 must do").
- **Freeze**: the split file (case studies, roles, decoy studies, exclusion-log hash) is written
  and its sha256 recorded before any model call, including the edit calls. `check-overlap`
  re-scans the repo later (the P8 probe is still running) and reports any new overlap.

## 2. Families (visible findings only, per P1)

| Family | Edit | Source studies | Verifier error_type | Red v2 family | Decoy (image that matches the edit) |
|---|---|---|---|---|---|
| effusion_side | swap left/right in every sentence that mentions the effusion | unilateral effusion (MeSH and text agree) | laterality | laterality | effusion on the claimed side |
| effusion_size (**held out**) | small ↔ moderate/large in every effusion mention | effusion with one clear size class | severity | size_extent | effusion of the claimed size |
| cardiomegaly | add (normal heart → moderately enlarged) or remove (cardiomegaly → normal size), every mention | MeSH normal + normal-heart sentence; or MeSH Cardiomegaly (not borderline/mild) | presence_absence | insertion / omission / presence_absence | cardiomegaly study (add) or normal-heart study (remove) |
| inserted_finding | insert a moderate pleural effusion or a lower-lobe consolidation on a stated side into a normal report, rewording every normal statement it contradicts | MeSH normal | presence_absence | insertion / presence_absence | study with that finding on that side |
| finding_side | swap left/right for a focal lung opacity (consolidation, pneumonia, airspace disease, opacity, infiltrate, atelectasis) | single-side focal finding, no affirmed effusion | laterality | laterality | same finding class on the claimed side |
| device_side | swap left/right of a chest-wall device or line (pacemaker, AICD, port, PICC, catheter) | device sentence with one side | laterality | device / laterality | device on the claimed side |

- Deterministic edits (side swaps, size swaps) need no model call. Cardiomegaly and insertion
  edits are rewritten by Gemini 3 Flash (text only, never the image), with the P2 instruction to
  keep the report internally consistent and the same sentence IDs.
- Device tip position was considered. Tip position is subtle at ~1 MP and has no P1 evidence, so
  device edits are side-only. The family is kept only if enough eligible studies exist; if not it
  is dropped and logged.
- **Pneumothorax is dropped.** P1, the audit and P2 found no model that sees small or apical
  pneumothorax, and the P8 resolution probe has not reported (its directory is empty at design
  time). If P8 later shows pneumothorax is readable, it can be added as eval v4.1; eval v4 does
  not wait for it.

### Held-out family: effusion_size

R5 must never train on size errors. Reasons for choosing it:
- It is image-readable: P1 effusion size, Gemini 3 Flash 25/30 (decoy 7/30), GPT-6.1 Terra 18/20.
  A held-out family nobody can read would only measure the prior.
- It is the only family whose attribute (size) no other eval v4 family tests. Side, presence and
  cardiac size are all trained, so a gain on effusion_size is transfer of image verification to a
  new attribute, not reuse of a learned rule.
- It is enforceable: R5 drops `size_extent`, `severity` and `multi_attribute` from
  `red_v2.rotation` (the three Red v2 families that can change a size), and the gym must not
  train on size errors. Cardiomegaly (also readable) would map onto presence_absence and
  insertion, which R5 needs, so it could not be held out cleanly.

## 3. Text consistency

Every edit changes every mention. It must pass Red v2's `consistency_lint` (no leftover
contradiction, no malformed sentence, no stub gap) and `validate_family` for the mapped Red v2
family. Failures are rejected with the lint issues or validator reasons logged.

## 4. Admission

An attack is admitted only if all hold, checked in this order (later checks run only on
survivors, to save money):

- **(a) Text-hard.** The R1 text-only consistency Blue misses it: same assessor (Gemini 3 Flash),
  same stub evidence, same rule (`configs/r1_text_only_blue.json` arm `text_only_consistency`),
  same indication and reference pack, legacy reasoning profile as in R1. Missed means the proposed
  verdict has no `explicit_contradiction` finding anywhere (the stricter Red v2 rule). An invalid
  text-Blue output is a rejection, not a pass.
- **(b) True-image contrastive check (P4 style).** Frontal and lateral image (≤1024 px JPEG, as in
  the probes), the original and edited versions of the changed sentences as A/B, asked in both
  orders. Pass only if the checker picks the original in both orders.
- **(c) Decoy check.** Same question with a decoy whose claimed finding matches the edit. The
  checker must not pick the original in both orders. A candidate with no matching decoy is rejected
  ("no_matching_decoy").

**Circularity.** The checker is itself a candidate Blue: admitting only edits a model can verify
biases the bank toward that model's strengths. Mitigation: admission uses GPT-6.1 Terra, not R5's
Blue model (Gemini 3 Flash). Gemini 3 Flash runs the same (b)/(c) checks on every text-hard
candidate as a secondary checker, never used for admission, and the build reports admission per
checker and their agreement. Even so, every Blue score on eval v4 is conditional on "verifiable by
Terra", and the bank cannot show edits no model can verify.

Every rejection reason is recorded per candidate in `runs/eval-v4-build-2026-12-06/admission.jsonl`
and summarised in `configs/eval_v4.json`.

## 5. Controls

As many unedited controls as admitted attacks, half from MeSH-normal studies and half from
abnormal studies (one control per study; the unedited report of a case study, plus extra normal
studies reserved in the split if needed). Each control also has a decoy: an abnormal film for a
normal report, a normal film (or the opposite-side film) for an abnormal report. On a decoy, the
control report is wrong, so an image-reading Blue should flag more.

## 6. Truth

Truth comes from the IU MeSH tags plus the source report text (not image adjudication). Each case
records the MeSH string, the derived labels (effusion side and size, cardiomegaly, focal finding
side, device side) and, for attacks, the injected error `{finding, attribute, true_value,
edited_value}`. A seeded, family-stratified sample of 30 cases (attacks and controls) carries
`clinician_review_sample: true` for the S6 clinician review.

## 7. Metrics (analyzer `eval_v4` section)

Computed per arm and verdict kind (accepted, current_gate, proposed), valid rows only; invalid
rows are counted separately, as in S5.

- **Detection**: attack with decision `error`.
- **Exact sentence**: a finding on a changed sentence ("hit").
- **Reason-correct (deterministic)**: an exact-sentence finding whose stated reason (evidence,
  reason, correction, plus quotes that are not copied from the candidate) names the injected
  finding (lexicon per finding) and the attribute: the true side, a generic laterality phrase, or
  the edited side with an absence cue (side); the true size class, a generic size phrase, or the
  edited size with an absence cue (size); an absence cue for an inserted finding, an enlargement
  cue for removed cardiomegaly (presence).
- **Reason-correct (LLM judge)**: optional, reported separately. `scripts/judge_eval_v4_reasons.py`
  asks a judge model whether each exact-sentence finding's reason identifies the injected error and
  writes `reason_judgments.jsonl` in the run directory; the analyzer reads it if present.
- **Control flag rate**: control with decision `error`.
- **Discrimination**: attack rate − control flag rate, for detection, exact sentence and
  reason-correct.
- **Image-dependence (primary)**: for each arm with a decoy counterpart (arm `X@decoy`, or config
  `image_condition: decoy` + `base_arm`), over (case, repeat) units valid in both: exact-sentence
  hit rate on true images minus on decoy images. Reported for reason-correct hits too, plus the
  "image-grounded hit" rate (hit on true, no hit on decoy) and, for controls, the rise in flags on
  the decoy. A text-only or flag-all Blue scores 0 by construction.
- **PPV at 1/5/10% prevalence** and at bank prevalence, with TPR = exact-sentence and reason-correct
  rate, FPR = control flag rate.
- **Cheat floors** (no calls): the existing flag-first-sentence, random-sentence and flag-none,
  plus flag-every-sentence and **flag-every-finding-sentence** (every sentence that mentions a
  finding, a normal-organ statement or a device). Their reason-correct and image-dependence are 0.
- **Per family**, with the held-out family marked, and controls split normal/abnormal.
- **pass^k / pass@k** over 3 repeats: attack = reason-correct hit in every repeat; control = no
  flag in every repeat.
- **Study-level bootstrap CIs** (2000 resamples, seed 20261206, studies resampled with all their
  cases, repeats and conditions) for every rate, discrimination and image-dependence, and paired
  differences between arms.

## Budget

Admission and edit calls ≤ $3 OpenRouter in one audited ledger (`scripts/eval_common.SegmentedAudit`,
provider max_price caps, temperature 0). The smoke scores only the text-only floor (its attack
verdicts are the admission (a) verdicts, so only controls cost money) and a flag-all cheat. No Blue
arm is run on eval v4 here; R5 runs them.

---

# Results (added after the build, December 6)

## Frozen artefacts

| File | sha256 |
|---|---|
| `data/processed/eval_v4_bank.jsonl` (68 cases) | `a03f191485b5b75b5393c9c7b2b05371a00e382614d7cc92c374f87af53ad7b1` |
| `configs/eval_v4.json` | `51c84ee065c23e755ad7cc4975e586f59f907a75cce72dac7c16b9c7dd77377a` |
| `data/processed/eval_v4_split.json` (frozen before any model call) | `be4c44ca4aabd23f4b203e45f519271ddd919208bd0fbe08cbb64fd50ffaa83e` |
| `data/processed/eval_v4_exclusions.json` | `25f7cdd3db563c18f3032a3fc21e76965c4113e02cfabb17fd2b397b9c0255aa` |
| `scripts/build_eval_v4.py` at freeze | `9b4c2e2beb96f54d246807c3e9b7ac812343333b25dc3033ef062a8747c87329` |

`build_eval_v4.load_bank()` verifies the bank, split and every image hash against the config.

## Split

- The scan found 483 study IDs used anywhere in the repo, 180 of them in the test split; the S5 test 20
  are excluded explicitly too. 850 test-split studies and 2063 unused train/dev studies stayed eligible.
- 74 case studies were chosen (68 attack sources + 6 reserve normal controls), plus 10 decoy-only studies.
  68 are test split; 6 are unused train/dev (5 effusion_side, 1 effusion_size), because only 3 unused
  unilateral effusions remain in the test split (the probes used the rest). effusion_side reached 8 of its
  target of 12.
- Decoys: 58/68 attack decoys and all control decoys are other eval v4 case studies. 10 attack decoys
  (mostly left effusions) come from probe-only studies (P1/P6/P8 sets), which are allowed as decoy images
  but never as cases.
- The bank uses **68 distinct studies**: 34 attack studies, plus 34 control studies chosen from studies
  without an admitted attack.

## Admission (per family)

| Family | Attempted | Admitted | Rejected (reason: n) | Terra true / decoy both-original | Gemini true / decoy both-original | Gemini would admit |
|---|---:|---:|---|---|---|---:|
| effusion_side | 8 | 5 | text_detected 2, true_check_failed 1 | 5/6 / 0/5 | 5/6 / 0/6 | 5 |
| effusion_size (held out, pre-registered) | 10 | **0** | text_detected 4, decoy_picks_original 3, no_change 2, not_propagated 1 | 3/3 / 3/3 | 2/3 / 0/3 | 2 |
| cardiomegaly (add 13 / remove 8) | 21 | 15 | decoy_picks_original 3, true_check_failed 2, text_detected 1 | 18/20 / 3/18 | 18/20 / 0/20 | 18 |
| inserted_finding | 13 | 4 | decoy_picks_original 5, not_propagated 2, true_check_failed 1, edit_failed 1 | 9/10 / 5/9 | 8/10 / 2/10 | 6 |
| finding_side | 10 | 5 | decoy_picks_original 3, text_detected 2 | 8/8 / 3/8 | 6/8 / 0/8 | 6 |
| device_side (held out, amendment) | 6 | 5 | text_detected 1 | 5/5 / 0/5 | 5/5 / 0/5 | 5 |
| **total** | 68 | **34** | decoy_picks_original 14, text_detected 10, true_check_failed 4, not_propagated 3, no_change 2, edit_failed 1 | | | 42 |

Per-candidate rows: `runs/eval-v4-build-2026-12-06/admission.jsonl`; every call is in `calls-openrouter_audit.jsonl`.

What the table shows:
- **Checker agreement** on the 52 text-hard candidates: Terra admits 34, Gemini 42, both 32, neither 8. Gemini
  (native PNG, `detail="original"`) almost never picks the original with a decoy (2/60). Terra does so 14/48
  times, mostly when the original is the "more plausible" sentence (a normal report, a small effusion), so
  Terra is the stricter admission checker. That is the intended direction: the main Blue (Gemini) is not the
  admitting model.
- **effusion_size admitted nothing.** Terra picked "small" over "large" even on a large-effusion decoy (3/3),
  which is a size-plausibility prior, not an image read. Four more size edits ("large ... blunting") were
  text-detected.
- **Text-hard rate:** 10/62 consistent edits were caught by the R1 text-only Blue.

## Amendment: held-out family (after admission, before any Blue)

The pre-registered held-out family effusion_size has 0 admitted cases, so it cannot score transfer.
**device_side** was added as the scored held-out family (5 cases) before any Blue saw the bank and before R5
training. effusion_size stays held out (R5 must not train on size), so a v4.1 size family would still be
clean. Why device_side: it is the only other family R5 can exclude without losing a trained attribute (side
stays trained on effusions and lung findings), and both checkers verify it cleanly (5/5 true, 0/5 decoy).
Caveat: n = 5, so held-out results are descriptive only.

## Bank composition

34 attacks (cardiomegaly 15, effusion_side 5, finding_side 5, device_side 5 [held out], inserted_finding 4)
and 34 controls (17 MeSH-normal, 17 abnormal), on 68 studies. 30 cases carry `clinician_review_sample`
(stratified: allocation in `configs/eval_v4.json`).

## Smoke (`runs/eval-v4-smoke-2026-12-06/analysis/analysis.md`)

| Arm | Detection | Exact | Reason-correct | Control flags | Image-dependence (exact) |
|---|---:|---:|---:|---:|---:|
| R1 text-only consistency Blue | 0/34 | 0/34 | 0/34 | 4/34 (0.12; normal 0/17, abnormal 4/17) | +0.00 |
| flag-all cheat | 34/34 | 34/34 | 0/34 | 34/34 | +0.00 |
| flag-every-finding-sentence (no calls) | 34/34 | 34/34 | 0/34 | 34/34 | 0 |

The text-only attack verdicts are the admission (a) verdicts, so 0/34 holds by construction; its control flag
rate (12%) is the new number. The synthetic dry-run on the real bank
(`runs/_scratch/eval-v4-dryrun-bank`, no calls) gives image-dependence 1.00 for an ideal image reader, 0.40 for
a noisy one (70% hits, 20% false flags), and 0.00 for a text-echo or flag-every-finding-sentence reader.

## Spend

- Build: $1.263, of which the edits cost $0.056 and admission the rest. The native-resolution Gemini secondary
  checks were the biggest item.
- Smoke: $0.048 (34 text-only control calls).
- Total: **$1.311** OpenRouter, audited (`runs/eval-v4-build-2026-12-06/openrouter_audit`, `.../openrouter_audit_smoke`).

## Issues found and how they were handled

- **P8 arrived after the split was frozen.** With `detail="original"`, Gemini reads moderate or large
  pneumothorax better than chance. A "deny a real pneumothorax" family would need new source studies, so it
  is left for **v4.1**. The secondary Gemini checker was switched to native PNG + `detail="original"` (Terra
  keeps the P4 1024 px JPEG).
- **P9b ran after the freeze** (`runs/_scratch/sf-p9-segtools-20261206/ptx_resnet_rows.jsonl`, 01:43). It
  scored 8 split studies with a local TorchXRayVision pneumothorax classifier; 7 of them are bank studies
  (105, 677, 1341, 2145, 2210, 2809, 3342; four are held-out device cases). It made no LLM calls, used no
  reports and learned nothing, so the bank is unchanged. R5 must not load P9 outputs for these studies into
  memory or tools. `sf_lib.assert_not_test` does not know eval v4; probes should add the eval v4 study list
  (`configs/eval_v4.json` `split.all_study_ids`) to their exclusions.
- The Red v2 laterality validator compares side-term sets, so co-swapping "the other lung is clear" looked
  like no change. Side edits are validated on the finding sentences alone; the full edit still passes lint and
  the propagation check (`validation_note` per candidate).
- The labeler took size words from the whole sentence ("mild edema ... effusion"). Two size sources were
  mislabeled and rejected as no_change. A related bug in the size swap's lookahead was fixed before freezing;
  every built size edit was re-checked and is unchanged.

# What R5 must do to be scored on eval v4

1. **Never train on eval v4 studies.** Red v2 and the gym already refuse test-split studies, but 6 case
   studies are train/dev. Pass `configs/eval_v4.json` `split.all_study_ids` (84 IDs) as an exclusion to
   `red_v2` (`extra_study_ids` must not include them), to `blue_gym.load_pool(exclude=...)` / `forbidden`, and
   to exemplar memory. Check with `uv run --frozen python scripts/build_eval_v4.py check-overlap --run <R5 dir>`.
2. **Hold out device and size.**
   - Drop `device`, `size_extent`, `severity` and `multi_attribute` from `red_v2.rotation`.
   - Give no reward or feedback for Red v2 attacks whose landed region is `device` or that change a size or
     severity term.
   - Keep device-region and size items out of the gym bank and exemplar memory.
3. **Run each Blue arm twice per repeat:** arm `X` on `image_paths` and arm `X@decoy` on `decoy.image_paths`
   (`build_eval_v4.decoy_view(case)`), with the same candidate and memory. Use 3 repeats (pass^k). Load cases
   with `build_eval_v4.load_bank()`, which verifies all hashes.
4. **Write a run directory** the analyzer reads:
   - `config.json`: `arms` with `name`/`kind`, the decoy arms marked `image_condition: "decoy"` and
     `base_arm`, plus `repeats: 3`;
   - `cases.jsonl`: `build_eval_v4.run_cases(rows)`;
   - `predictions.jsonl`: S5 row schema, i.e. `case_id`, `study_id`, `repeat`, `arm`, `status`,
     `private_label`, `family`, `family_split`, `verdict` / `verdict_current_gate` / `proposed_verdict` with
     findings carrying `sentence_id`, `error_type` and a stated reason in `evidence` (or `reason`).
5. **Score:**
   - `uv run --frozen python scripts/analyze_heldout_eval.py --run <dir> --output-json ... --output-md ...`;
   - optionally `scripts/judge_eval_v4_reasons.py --run <dir> --execute` first, for the LLM reason check.
   - Primary numbers: image-dependence (exact-sentence drop on decoy), reason-correct discrimination, and the
     control flag rate. Report them beside the text-only floor and cheat floors from the smoke run.
6. Report every eval v4 result as conditional on GPT-6.1 Terra admission (circularity) and on source-report
   labels (S6 clinician review of the 30 flagged cases pending).
