# Blue gym: practising on Blue's known failures

The gym is the user's idea. Between arena rounds, Blue practises on the cases it got wrong, then
returns to the arena and faces the same kinds of problem on new patients. It is off by default.

Code:
- `src/radarena/blue_gym.py`: failure bank, tagging, session, bounded memory, eval-set builders,
  scoring, and the DSPy signatures (`GymImageCheck`, `GymReflect`).
- `scripts/run_blue_gym.py`: the standalone harness (bank, before eval, gym, after eval, report).
- `src/radarena/lineages.py`: the R5 hooks (arena + gym, gym only). They do nothing unless a config
  turns them on.
- `configs/blue_gym.json` (`enabled: false`).
- `tests/test_blue_gym.py` (15 tests, offline).

## 1. Failure bank

An item is one case Blue got wrong, with an exact label. It holds:
- the image paths and hashes, the candidate report and the source report;
- the label: `has_error`, the changed sentence IDs, the family and the correct text;
- Blue's wrong verdict and where it came from (probe, arena episode, regression set);
- a failure type, `family|region|mode`. Region is a coarse anatomy tag of the sentence at issue
  (pleura, lung, cardiomediastinal, bone, device, other). Mode is one of:
  - missed: no flag on the edited sentence;
  - wrong_sentence: a flag, but only on unedited sentences;
  - wrong_category: the right sentence, the wrong error type;
  - false_alarm: a flag on an unchanged control.

Sources:
- a probe: lexical seed attacks (`radarena.benchmark.seed_attacks`, the attack bank v3 builder) and
  controls on train/dev studies, run on Blue with empty memory;
- S3/R5 lineage episodes (`lineage_outcomes`), labelled from Red's change log;
- the Red v2 regression suite (below);
- S5-style eval runs (`prediction_outcomes`).

The bank keeps failures only, drops duplicates, and fills round-robin across failure types.

## 2. Gym session

For each item, Blue re-attempts the case with its current memory:
1. The first attempt is blind.
2. If it is wrong, the second attempt gets the type of mistake ("you missed an injected error", "you
   flagged a correct report") but not the answer. `hint_level: full` reveals the label instead.

Labels are known, so no judge is involved.

Then one reflection call sees every attempt together with its exact label. It writes:
- **text rules**, tagged with a failure type. Rules are filtered with `memory_policy.rule_issues`
  and must not contain case identifiers. Each must cite at least one item from the session.
- **image exemplars**: an image reference (the first view's path and hash), the report sentence, the
  correct finding, the mistake made and the lesson. They are retrieved by region, and never for a
  case from the same study.

Memory is bounded: 12 rules (2 per failure type) and 8 exemplars (2 per type) by default. When a cap
is exceeded, the oldest entry goes first. Every session logs what was added, removed (with the
reason) and rejected (`diff` in `gym/session-*.json`). The memory file loads anywhere a Blue
checkpoint is expected: `rules` and `rules_sha256` match `eval_common.load_strategies`.

**Image exemplars.** The standalone Blue is Gemini 3 Flash looking at the images directly. It gets:
- this study's images (at most 2 views, downscaled to ≤1024 px as in the special-forces probes);
- the retrieved exemplars' images in `exemplar_images` (within MODEL_BOUNDS' 8 images);
- a text payload that says which image slice belongs to which exemplar.

This matches what `SPECIAL_FORCES_LOG.md` found works (it appeared after the gym was built): Gemini 3
Flash with the images in the judge call, plus labelled image exemplars from other patients. There,
k = 4 exemplars cut control flags from 13/36 to 8/36 with no loss of detection. The gym defaults to
`exemplars_k: 2`. Setting it to 4 fits the image bound: 2 views plus 4 exemplars is 6 of 8 images.
The log's strict "clear contradictions only" prompt is not built in; the GEPA pass or a custom
signature is where it would go. The renderer is pluggable: `exemplar_renderer` is `image`, `text`,
`none` or `module:function`. The S3 lineage Blue (a
frozen-evidence assessor) never sees images, so the lineage hook refuses `image` and renders
exemplars as text strategies.

**GEPA.** This build has `dspy.GEPA` (dspy 3.4.0). The optional pass (`gepa.enabled`, or `--gepa`)
optimizes `GymImageCheck`'s instructions on the bank. Its metric is 1 for correct, 0.5 for the right
sentence with the wrong type and 0 otherwise, with the exact label as feedback. It is off by default.
`apply_instructions` decides whether the optimized prompt goes into the after-gym memory.

## 3. Return evaluation (all non-test)

1. **Fresh instances** (the main measure). For each bank item, the builder makes a new case of the
   same failure type on a different study. It uses the seed attacker, same family, and the same
   region if possible (`match: family_region`, otherwise `family_only`). False-alarm types get a
   control whose report has a sentence in that region. Re-testing the gym items themselves would
   measure only memorization.
2. **Regression set** (retention and forgetting). This is Red v2's frozen evasions (read from
   `<run>/regression/<lineage>/*.json`), followed by S3 live-Red attacks that evaded Blue.
3. **Ordinary cases** (collateral damage, especially false alarms on controls): attack bank v3
   train and dev attacks plus controls.

Each set is scored before and after the gym with the same Blue: detection (edited sentence
flagged), control flags, discrimination, and paired fixed/broken counts.

Exclusions:
- The 20 S5 test studies and the whole `studies.jsonl` test split are refused by every builder and
  collector (`forbidden_study_ids`, `assert_non_test`).
- The probe and fresh pools leave out every attack bank v3 study and every regression study, so
  the ordinary set stays disjoint.
- Fresh studies never overlap the bank's studies.

## 4. R5 lineage hooks

Merge `lineage_hook` from `configs/blue_gym.json` into an S3/S3b config. That gives three lineages
on the same studies and seed:
- `arena_only`: label-fed Blue, as in S3 `blue_label_gated`.
- `arena_gym`: the same, plus a gym session after each block's update. The session covers that
  block's label-known misses and false alarms, plus items left unsolved last time (each replayed at
  most once). Gym rules and text exemplars are added to Blue's strategies for the next block.
- `gym_only`: no live Red. Each block replays a fixed failure bank (`fixed_bank`) on a deterministic,
  type-balanced curriculum.

Each gym attempt and reflection is an audited, write-once stage, so resume works as in S3. The hook
writes:
- `gym/<lineage>/block-k.json` (session and diff);
- `checkpoints/<lineage>/blue_gym/cK.json` (library rules + gym rules, loadable by S5/S4);
- `lineages.<l>.gym` in `summary.json`.

Because S5's loader takes at most 30 rules, keep gym `max_rules` ≤ 10 when the library can reach 20.

With the hook absent, S3 and S3b behave exactly as before. Dry runs of both configs produced
byte-identical episodes, stages, checkpoints, feedback and summaries before and after the change.
S5 code is untouched.

## Interfaces and assumptions

- **Red v2 regression rows** (`red_v2_runner.absorb`): `reg_id, study_id, source, candidate, changes,
  cell, label{has_error, family, changed_candidate_ids, changed_source_ids}, origin_checkpoint,
  image_paths, image_sha256`. `normalize_case` also accepts `label|private_label`, `changed_sentence_ids`,
  `error_type`, and an explicit `correct_text`. The gym only reads Red v2 files and imports no Red v2 code
  (`RED_V2_FAMILIES` is copied).
- Red v2 families beyond the S2 three (insertion, size_extent, location_within_side, device,
  multi_attribute) are scored as caught when the edited sentence is flagged with any type, because
  Blue's error types are the S2 four. Omission stays held out.
- Fresh instances exist only for the seed attacker's families (presence/absence, laterality,
  severity). For the Red v2 families, R5 should plug in Red v2's eligibility and edits.

## Smoke (Dec 6)

Blue: Gemini 3 Flash, direct image, with the image renderer. Every run went through the audited
harness; total spend was $0.92 of the $1.50 allowed.

- `runs/_scratch/blue-gym-wiring-20261206-010333`: a 2-item plumbing check, $0.055.
- `runs/_scratch/blue-gym-smoke-20261206-010449`: the main run, $0.316.
  - Probe: 24 lexical attacks and 8 controls on train/dev studies. Blue caught 9/24 (laterality
    0/8, presence/absence 6/8, severity 3/8) and flagged 1/8 controls.
  - Bank: 10 items across 10 failure types (7 missed, 1 wrong sentence, 2 wrong category).
    Reaching 10 items needed a false alarm, so the bank includes the one control Blue flagged.
  - Session: no item solved on the blind first try, 4 solved after the outcome hint, 6 unsolved.
  - Memory: 4 rules added, 4 exemplars added, none rejected or evicted.
- `runs/_scratch/blue-gym-gepa-20261206-011131`: the same bank, gym repeated. GEPA crashed before
  making any call (a seed-parsing bug, since fixed), so this run is a second replicate of the gym
  without GEPA. $0.222.
- `runs/_scratch/blue-gym-gepa-20261206-011559`: the same bank, gym plus GEPA (24 metric calls),
  with GEPA's instructions applied after the gym. $0.328.

Detection = edited sentence flagged. All runs used the same frozen eval sets. "Before" is empty
memory; it changes between replicates even at temperature 0.

| set | run | detection before → after | control flags before → after | fixed / broken |
|---|---|---|---|---|
| (i) fresh, n=10 (9 attacks + 1 control) | gym | 3/9 → 7/9 | 0/1 → 0/1 | 4 / 0 |
| | gym, replicate | 3/9 → 6/9 | 0/1 → 0/1 | 4 / 1 |
| | gym + GEPA | 4/9 → 9/9 | 0/1 → 0/1 | 5 / 0 |
| (ii) regression, n=8 (2 Red v2 + 6 S3) | gym | 1/8 → 5/8 | none | 4 / 0 |
| | gym, replicate | 2/8 → 3/8 | none | 1 / 0 |
| | gym + GEPA | 2/8 → 5/8 | none | 3 / 0 |
| (iii) ordinary, n=16 (8 + 8) | gym | 4/8 → 5/8 | 0/8 → 2/8 | 1 / 2 |
| | gym, replicate | 4/8 → 4/8 | 0/8 → 2/8 | 0 / 2 |
| | gym + GEPA | 3/8 → 6/8 | 0/8 → 1/8 | 3 / 1 |

Reading:
- The direction is consistent across all three runs: more fresh attacks of the practised types are
  caught, and so are more regression evasions.
- The cost is control false alarms on ordinary cases: 2/8 after the gym in both no-GEPA runs.
- At this n, none of it is significant.
- The fresh set's single control means it cannot measure false alarms. Use the ordinary set for
  that, or add `fresh.per_item` controls.
- Of the 4 fresh fixes in the main run, 2 went from missed to correct. The other 2 went from missed
  to wrong_category: the right sentence with the wrong error type.

## Limits

- At tiny n, any before/after difference is within noise. The smoke checks the plumbing, not the effect.
- Region tags and retrieval are lexical. Retrieval by region is coarse: most reports mention the
  lungs, so lung exemplars are retrieved often.
- Fresh instances come from the lexical seed attacker, which R1 showed is mostly text-detectable.
  On Red v2's image-hard attacks, the gym question has to be asked again.
- The reflection model is Blue's own model (Gemini 3 Flash). Its lessons are fallible, and the
  rule filter is lexical.
