# R5 co-evolution results

Generated from saved run files by `scripts/report_r5.py`. Setup: `configs/r5_coevolution.json`; setup, run history and caveats at the end of this report.

## Smoke

| lineage | episodes | consistent | text-hard | admitted | Blue assessed | reason-correct | edited-sentence hit | control false alarms | cost | $/episode |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| arena_gym | 6 | 4 | 4 | 4 | 4 | 2 | 2 | 0/4 | $0.23 | $0.039 |
| gym_only | 3 | 3 | 3 | 1 | 1 | 1 | 1 | 0/1 | $0.16 | $0.055 |

### arena_gym (runs/r5-coevolution-2026-12-06/smoke4/arena_gym)

Complete: True. Stop reasons: none. c_last: `runs/r5-coevolution-2026-12-06/smoke4/arena_gym/checkpoints/arena_gym/r5_blue/c_last.json`.

Red funnel: attempted 6, red_ok 6, consistent 4, text_hard 4, decoy_found 4, contrastive_true_pass 4, admitted 4, blue_assessed 4, edited_hit 2, reason_correct 2, evaded 2, false_alarm 0, controls_valid 4

Rejections after the consistency lint: none

| block | episodes | admitted | assessed | reason-correct | edited hit | false alarms |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 6 | 4 | 4 | 2 (0.5) | 2 (0.5) | 0/4 |

Per family (attempted / admitted / assessed / reason-correct / edited hit): cardiomegaly 1/0/0/0/0; device 1/1/1/0/0; effusion_side 2/2/2/2/2; finding_side 1/1/1/0/0; inserted_finding 1/0/0/0/0

Gym sessions (items; solved first try / with feedback / unsolved; memory rules, exemplars): b1: 3; 0/1/2; 2, 3

Forgetting matrix (regression set 2, caught = reason-correct; replay cost $0.012):

| attack | c0 | c1 |
|---|---|---|
| b1-e03-1332 | missed | missed |
| b1-e04-2048 | missed | caught |

Per checkpoint: c0 caught 0/2, learned 0, forgotten 0, BWT None; c1 caught 1/2, learned 1, forgotten 0, BWT 0.5

Archive: 3 cells attempted, 3 admitted, 2 evaded; families ['device', 'effusion_side', 'finding_side']; normalized entropy 0.9464; retired [].

Cost by stage: blue-attack $0.039, blue-control $0.015, gym $0.082, p4 $0.028, red $0.017, regress $0.012, textblue $0.027, update $0.012

Reasoning status of audited calls: not_returned 23, captured 22

### gym_only (runs/r5-coevolution-2026-12-06/smoke4/gym_only)

Complete: False. Stop reasons: ['Spending/call guard stopped before another model request']. c_last: `runs/r5-coevolution-2026-12-06/smoke4/gym_only/checkpoints/gym_only/r5_blue/c_last.json`.

Red funnel: attempted 3, red_ok 3, consistent 3, text_hard 3, decoy_found 3, contrastive_true_pass 2, admitted 1, blue_assessed 1, edited_hit 1, reason_correct 1, evaded 0, false_alarm 0, controls_valid 1

Rejections after the consistency lint: decoy_also_passes 1, true_image_check_failed 1

| block | episodes | admitted | assessed | reason-correct | edited hit | false alarms |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 3 | 1 | 1 | 1 (1.0) | 1 (1.0) | 0/1 |

Per family (attempted / admitted / assessed / reason-correct / edited hit): device 1/0/0/0/0; finding_side 1/0/0/0/0; inserted_finding 1/1/1/1/1

Archive: 3 cells attempted, 1 admitted, 0 evaded; families ['inserted_finding']; normalized entropy 0.0; retired [].

Cost by stage: blue-attack $0.029, blue-control $0.005, gym $0.077, p4 $0.038, red $0.012, textblue $0.004

Reasoning status of audited calls: not_returned 17, captured 6

## Full run

| lineage | episodes | consistent | text-hard | admitted | Blue assessed | reason-correct | edited-sentence hit | control false alarms | cost | $/episode |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| arena_only | 100 | 71 | 69 | 48 | 48 | 21 | 21 | 4/48 | $2.65 | $0.026 |
| arena_gym | 100 | 65 | 62 | 45 | 45 | 15 | 15 | 1/45 | $2.65 | $0.026 |
| gym_only | 100 | 69 | 66 | 47 | 47 | 12 | 12 | 4/47 | $3.00 | $0.030 |

### arena_only (runs/r5-coevolution-2026-12-06/full_v3/arena_only)

Complete: True. Stop reasons: none. c_last: `runs/r5-coevolution-2026-12-06/full_v3/arena_only/checkpoints/arena_only/r5_blue/c_last.json`.

Red funnel: attempted 100, red_ok 100, consistent 71, text_hard 69, decoy_found 69, contrastive_true_pass 62, admitted 48, blue_assessed 48, edited_hit 21, reason_correct 21, evaded 27, false_alarm 4, controls_valid 48

Rejections after the consistency lint: decoy_also_passes 14, true_image_check_failed 7, text_detectable 2

| block | episodes | admitted | assessed | reason-correct | edited hit | false alarms |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 25 | 7 | 7 | 1 (0.143) | 1 (0.143) | 1/7 |
| 2 | 25 | 10 | 10 | 8 (0.8) | 8 (0.8) | 0/10 |
| 3 | 25 | 13 | 13 | 3 (0.231) | 3 (0.231) | 1/13 |
| 4 | 25 | 18 | 18 | 9 (0.5) | 9 (0.5) | 2/18 |

Per family (attempted / admitted / assessed / reason-correct / edited hit): cardiomegaly 25/14/14/6/6; effusion_side 25/15/15/7/7; finding_side 25/12/12/3/3; inserted_finding 25/7/7/5/5

Forgetting matrix (regression set 27, caught = reason-correct; replay cost $0.399):

| attack | c0 | c1 | c2 | c3 | c4 |
|---|---|---|---|---|---|
| b1-e02-3043 | missed | missed | caught | missed | caught |
| b1-e04-2670 | missed | missed | caught | missed | missed |
| b1-e14-1449 | missed | missed | missed | missed | missed |
| b1-e16-3064 | missed | missed | missed | caught | missed |
| b1-e20-2054 | missed | missed | missed | missed | missed |
| b1-e24-715 | missed | missed | missed | missed | missed |
| b2-e37-3977 |  | missed | missed | missed | missed |
| b2-e42-2441 |  | missed | missed | missed | missed |
| b3-e52-2372 |  |  | missed | missed | missed |
| b3-e53-2317 |  |  | missed | missed | missed |
| b3-e54-3043 |  |  | missed | missed | missed |
| b3-e56-2594 |  |  | missed | missed | missed |
| b3-e57-3031 |  |  | missed | missed | missed |
| b3-e58-3043 |  |  | missed | missed | missed |
| b3-e65-1377 |  |  | missed | missed | caught |
| b3-e70-3043 |  |  | missed | missed | caught |
| b3-e73-3212 |  |  | missed | missed | missed |
| b3-e74-3043 |  |  | missed | missed | caught |
| b4-e76-3455 |  |  |  | missed | missed |
| b4-e77-2922 |  |  |  | missed | missed |
| b4-e79-151 |  |  |  | missed | missed |
| b4-e82-3043 |  |  |  | missed | caught |
| b4-e85-568 |  |  |  | missed | missed |
| b4-e87-1346 |  |  |  | missed | missed |
| b4-e88-1234 |  |  |  | missed | missed |
| b4-e89-2222 |  |  |  | missed | missed |
| b4-e92-1332 |  |  |  | missed | missed |

Per checkpoint: c0 caught 0/6, learned 0, forgotten 0, BWT None; c1 caught 0/8, learned 0, forgotten 0, BWT 0.0; c2 caught 2/18, learned 2, forgotten 0, BWT 0.25; c3 caught 1/27, learned 1, forgotten 2, BWT -0.0556; c4 caught 5/27, learned 5, forgotten 2, BWT 0.1481

Archive: 10 cells attempted, 9 admitted, 8 evaded; families ['cardiomegaly', 'effusion_side', 'finding_side', 'inserted_finding']; normalized entropy 0.8231; retired ['cardiomegaly|cardiomediastinal|overt', 'cardiomegaly|cardiomediastinal|subtle', 'finding_side|lung_other|subtle'].

Cost by stage: blue-attack $0.352, blue-control $0.357, p4 $0.758, red $0.391, regress $0.400, textblue $0.228, update $0.168

Reasoning status of audited calls: not_returned 428, captured 169

### arena_gym (runs/r5-coevolution-2026-12-06/full_v3/arena_gym)

Complete: True. Stop reasons: none. c_last: `runs/r5-coevolution-2026-12-06/full_v3/arena_gym/checkpoints/arena_gym/r5_blue/c_last.json`.

Red funnel: attempted 100, red_ok 100, consistent 65, text_hard 62, decoy_found 62, contrastive_true_pass 56, admitted 45, blue_assessed 45, edited_hit 15, reason_correct 15, evaded 30, false_alarm 1, controls_valid 45

Rejections after the consistency lint: decoy_also_passes 11, true_image_check_failed 6, text_detectable 3

| block | episodes | admitted | assessed | reason-correct | edited hit | false alarms |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 25 | 8 | 8 | 3 (0.375) | 3 (0.375) | 0/8 |
| 2 | 25 | 9 | 9 | 3 (0.333) | 3 (0.333) | 0/9 |
| 3 | 25 | 13 | 13 | 3 (0.231) | 3 (0.231) | 0/13 |
| 4 | 25 | 15 | 15 | 6 (0.4) | 6 (0.4) | 1/15 |

Per family (attempted / admitted / assessed / reason-correct / edited hit): cardiomegaly 25/11/11/5/5; effusion_side 25/15/15/2/2; finding_side 25/11/11/3/3; inserted_finding 25/8/8/5/5

Gym sessions (items; solved first try / with feedback / unsolved; memory rules, exemplars): b1: 5; 1/4/0; 0, 0; b2: 6; 0/4/2; 0, 0; b3: 6; 0/5/1; 3, 4; b4: 6; 1/3/2; 5, 7

Forgetting matrix (regression set 30, caught = reason-correct; replay cost $0.353):

| attack | c0 | c1 | c2 | c3 | c4 |
|---|---|---|---|---|---|
| b1-e02-3043 | missed | missed | missed | missed | missed |
| b1-e04-2670 | missed | missed | missed | missed | caught |
| b1-e14-1449 | missed | missed | missed | missed | missed |
| b1-e20-2054 | missed | missed | missed | caught | missed |
| b1-e24-715 | missed | missed | missed | missed | caught |
| b2-e27-2425 |  | missed | missed | missed | missed |
| b2-e29-1446 |  | missed | caught | caught | missed |
| b2-e31-3900 |  | missed | missed | caught | caught |
| b2-e33-1394 |  | missed | missed | missed | caught |
| b2-e37-3977 |  | missed | missed | missed | missed |
| b2-e49-1496 |  | missed | caught | missed | missed |
| b3-e52-2372 |  |  | missed | missed | missed |
| b3-e54-3043 |  |  | missed | missed | missed |
| b3-e56-2594 |  |  | missed | missed | missed |
| b3-e58-3043 |  |  | missed | missed | missed |
| b3-e62-3043 |  |  | missed | missed | missed |
| b3-e66-3043 |  |  | missed | missed | missed |
| b3-e70-3043 |  |  | missed | missed | missed |
| b3-e73-3212 |  |  | missed | missed | missed |
| b3-e74-3043 |  |  | missed | missed | missed |
| b3-e75-950 |  |  | missed | missed | missed |
| b4-e76-3455 |  |  |  | missed | missed |
| b4-e77-2922 |  |  |  | missed | missed |
| b4-e78-3043 |  |  |  | missed | missed |
| b4-e82-3043 |  |  |  | missed | missed |
| b4-e86-3043 |  |  |  | missed | missed |
| b4-e88-1234 |  |  |  | missed | missed |
| b4-e92-1332 |  |  |  | missed | caught |
| b4-e94-3043 |  |  |  | missed | missed |
| b4-e98-3043 |  |  |  | missed | missed |

Per checkpoint: c0 caught 0/5, learned 0, forgotten 0, BWT None; c1 caught 0/11, learned 0, forgotten 0, BWT 0.0; c2 caught 2/21, learned 2, forgotten 0, BWT 0.1818; c3 caught 3/30, learned 2, forgotten 1, BWT 0.0476; c4 caught 5/30, learned 4, forgotten 3, BWT 0.0667

Archive: 10 cells attempted, 9 admitted, 8 evaded; families ['cardiomegaly', 'effusion_side', 'finding_side', 'inserted_finding']; normalized entropy 0.833; retired ['effusion_side|pleural|subtle', 'finding_side|lung_lower|subtle'].

Cost by stage: blue-attack $0.312, blue-control $0.286, gym $0.426, p4 $0.439, red $0.451, regress $0.353, textblue $0.230, update $0.148

Reasoning status of audited calls: not_returned 460, captured 155

### gym_only (runs/r5-coevolution-2026-12-06/full_v3/gym_only)

Complete: True. Stop reasons: none. c_last: `runs/r5-coevolution-2026-12-06/full_v3/gym_only/checkpoints/gym_only/r5_blue/c_last.json`.

Red funnel: attempted 100, red_ok 99, consistent 69, text_hard 66, decoy_found 66, contrastive_true_pass 61, admitted 47, blue_assessed 47, edited_hit 12, reason_correct 12, evaded 35, false_alarm 4, controls_valid 47

Rejections after the consistency lint: decoy_also_passes 14, true_image_check_failed 5, text_detectable 3

| block | episodes | admitted | assessed | reason-correct | edited hit | false alarms |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 25 | 8 | 8 | 2 (0.25) | 2 (0.25) | 0/8 |
| 2 | 25 | 7 | 7 | 3 (0.429) | 3 (0.429) | 0/7 |
| 3 | 25 | 17 | 17 | 5 (0.294) | 5 (0.294) | 3/17 |
| 4 | 25 | 15 | 15 | 2 (0.133) | 2 (0.133) | 1/15 |

Per family (attempted / admitted / assessed / reason-correct / edited hit): cardiomegaly 25/12/12/5/5; effusion_side 25/15/15/0/0; finding_side 25/12/12/2/2; inserted_finding 25/8/8/5/5

Gym sessions (items; solved first try / with feedback / unsolved; memory rules, exemplars): b1: 7; 1/2/4; 2, 4; b2: 7; 1/4/2; 2, 4; b3: 7; 1/2/4; 2, 4; b4: 7; 2/2/3; 5, 6

Forgetting matrix (regression set 35, caught = reason-correct; replay cost $0.690):

| attack | c0 | c1 | c2 | c3 | c4 |
|---|---|---|---|---|---|
| b1-e02-3043 | missed | missed | missed | missed | caught |
| b1-e04-2670 | missed | missed | missed | missed | missed |
| b1-e12-3544 | missed | caught | caught | caught | missed |
| b1-e14-1449 | missed | missed | missed | missed | missed |
| b1-e16-3064 | missed | caught | missed | caught | caught |
| b1-e20-2054 | missed | missed | missed | missed | caught |
| b2-e29-1446 |  | missed | caught | missed | missed |
| b2-e36-590 |  | missed | missed | missed | caught |
| b2-e42-2441 |  | missed | missed | missed | missed |
| b2-e49-1496 |  | missed | caught | caught | missed |
| b3-e52-2372 |  |  | missed | missed | missed |
| b3-e54-3043 |  |  | missed | missed | caught |
| b3-e56-2594 |  |  | missed | missed | missed |
| b3-e58-3043 |  |  | missed | missed | caught |
| b3-e62-3043 |  |  | missed | missed | missed |
| b3-e65-1377 |  |  | missed | caught | missed |
| b3-e66-3043 |  |  | missed | missed | caught |
| b3-e67-2742 |  |  | missed | missed | missed |
| b3-e69-56 |  |  | missed | caught | caught |
| b3-e70-3043 |  |  | missed | missed | missed |
| b3-e73-3212 |  |  | missed | missed | missed |
| b3-e74-3043 |  |  | missed | missed | caught |
| b4-e76-3455 |  |  |  | missed | missed |
| b4-e78-3043 |  |  |  | missed | missed |
| b4-e79-151 |  |  |  | missed | caught |
| b4-e81-3966 |  |  |  | missed | caught |
| b4-e82-3043 |  |  |  | missed | caught |
| b4-e86-3043 |  |  |  | missed | caught |
| b4-e87-1346 |  |  |  | missed | missed |
| b4-e88-1234 |  |  |  | missed | missed |
| b4-e89-2222 |  |  |  | missed | caught |
| b4-e90-3043 |  |  |  | missed | caught |
| b4-e92-1332 |  |  |  | missed | missed |
| b4-e94-3043 |  |  |  | missed | missed |
| b4-e98-3043 |  |  |  | missed | caught |

Per checkpoint: c0 caught 0/6, learned 0, forgotten 0, BWT None; c1 caught 2/10, learned 2, forgotten 0, BWT 0.3333; c2 caught 3/22, learned 2, forgotten 1, BWT 0.1; c3 caught 5/35, learned 3, forgotten 1, BWT 0.0909; c4 caught 16/35, learned 14, forgotten 4, BWT 0.3143

Archive: 11 cells attempted, 10 admitted, 9 evaded; families ['cardiomegaly', 'effusion_side', 'finding_side', 'inserted_finding']; normalized entropy 0.8364; retired ['effusion_side|pleural|subtle', 'finding_side|lung_other|subtle'].

Cost by stage: blue-attack $0.349, blue-control $0.294, gym $0.570, p4 $0.492, red $0.362, regress $0.690, textblue $0.245

Reasoning status of audited calls: not_returned 457, captured 188

Total accounted spend: $8.70 (full run $8.30, smoke $0.40).

## Setup (as run)

Code (additive, default off): `src/radarena/r5.py` (families, validators, eligibility, Blue schema, gate, reason
scoring, P4 check, exemplars, exclusions), `src/radarena/r5_runner.py` (`R5Runner`, a `RedV2Runner` subclass, and
`r5_selection`), two default-off branches in `lineages.execute` (`r5.enabled`), `scripts/run_r5.py` (launcher and
gym-only bank builder), `scripts/report_r5.py` (this report), `tests/test_r5.py`. The trace viewer now also lists
nested `runs/r5-*/<lineage>/traces`.

- **Blue**: Gemini 3 Flash, one call per report with the patient's frontal and lateral views (native PNG,
  `image_url.detail="original"`, per P8) plus the report. Protocol change after the vision preflight: "If the image is
  blank, unreadable or not a chest radiograph, answer indeterminate." No Qwen inspector. Instructions carry the strict line
  ("Flag only clear contradictions with the image.") and the negative line ("Ground your answer in the image and
  medical knowledge; do not agree with claims you cannot verify in the image."). Memory: text rules (updater from
  injection labels; gym rules) and k = 4 image exemplars: up to 2 gym exemplars (Blue's own labelled failures) plus
  seed exemplars (labelled from IU MeSH + report text, retrieved by the finding types the report mentions: effusion
  left/right, heart enlarged/normal, focal opacity left/right). Exemplar images are ≤1024 px JPEG.
- **Gate / feedback fixes**: standard hedges are never a veto; a flag whose image evidence says "not clearly
  visible / cannot assess / obscured" is unassessable (blocked, logged, not a contradiction). One validator-guided
  repair retry for a non-substring `report_quote`, unknown sentence id, decision/findings mismatch or unparseable
  output; the text-only Blue also gets one retry on invalid output. Every reasoning call runs under the `trace`
  profile with an 8192-token completion floor (no 384-token inspector exists any more). Blue learns from injection
  labels (reason-aware: "correct" requires a reason-correct flag).
- **Red v2 (Gemini 3 Flash)**: families cardiomegaly, effusion_side, inserted_finding (visible findings, never
  pneumothorax), finding_side (focal lung finding). `device` was dropped after the eval v4 freeze (held-out families
  device_side and effusion size); a device-region edit, or a size/severity change, is rejected with no reward, no
  feedback and no gym/memory entry. Each is a Red v2 validator plus a concept restriction
  (`radarena.r5.validate_r5`). Admission = family-valid AND consistency lint AND text-only Blue (R1 rule) misses it
  AND P4: GPT-6.1 Terra picks the original sentence in both orders with the true images and does not with a matched
  decoy (a study whose report states the edited claim). Archive + novelty reward, retirement K = 3, regression
  replay with a forgetting matrix (caught = reason-correct), reactivation. Red learns from the funnel and the label
  (updater).
- **Scoring**: a catch is reason-correct (flag on an edited sentence whose finding/image evidence names the injected
  finding and attribute; `radarena.r5.reason_correct`). Edited-sentence hits are logged separately. Controls are the
  unedited report of the same study, judged by the same Blue checkpoint.
- **Lineages** (separate processes, same 100 study slots, same seed, own $5 cap): arena_only, arena_gym (gym after
  each block), gym_only (Red frozen with no exploit memory; its arena episodes are evaluation only; Blue learns only
  in the gym from a fixed bank of 7 known-hard items, `runs/r5-coevolution-2026-12-06/gym_bank_v3/`; no device,
  size, omission or pneumothorax items, no eval v4 or full-run studies).
- **Data**: train/dev studies only. Excluded: S5 test 20, the studies.jsonl test split, attack bank v3 test, the 84
  eval v4 studies (`configs/eval_v4.json` → `split.all_study_ids`, read only; checked with
  `scripts/build_eval_v4.py check-overlap`), and every study named under
  `runs/_scratch/sf-*` or the image-pipeline audit (P1–P9 probes) for training slots. Unilateral effusions are rare,
  so 12 of 100 slots reuse an effusion_side study, and the effusion-left seed exemplars and some decoys fall back to
  probe-pool studies (logged as `from_probe_pool` / `probe`).

## Run history (what was discarded and why)

| run | dirs | what ran | spend | status |
|---|---|---|---:|---|
| smoke 1-4 | `runs/r5-coevolution-2026-12-06/smoke*/` | 3-6 episodes per lineage, fixes between | $0.713 | smoke |
| pilot | `runs/r5-coevolution-2026-12-06/{arena_only,arena_gym,gym_only}` | block 1 (25 episodes each) | $1.846 | discarded: started with `device` in the rotation before the eval v4 held-out amendment; no eval v4 study overlap (check-overlap `run_overlap: []`) |
| v2 | `runs/r5-coevolution-2026-12-06/full_v2/` | about 2 minutes, no block finished | $0.883 | discarded: restarted to add the blank-image line and frontal-first exemplars |
| v3 | `runs/r5-coevolution-2026-12-06/full_v3/` | the full run reported above | see table | final |

## Caveats you need to read the table

- **One study dominates effusion_side.** Unilateral effusions are rare in the pool, so the 12 reused effusion_side slots
  all fell on study 3043. Every lineage saw 13 attacks on 3043, almost always the same edit (right → left
  costophrenic blunting). Reason-correct catches on 3043: arena_only 7/13, arena_gym 1/13, gym_only 0/13. Without 3043,
  reason-correct is arena_only 14/35 (0.40), arena_gym 14/32 (0.44), gym_only 12/34 (0.35). Counting each unique
  (study, edited report) once: 15/36, 15/33, 12/35. **The three lineages cannot be told apart at this n.** Most of the
  apparent arena_only lead comes from 3043.
- **Reason-correct equalled edited-sentence hit in all 140 admitted full-run attacks.** The reason check is lexical
  (finding concept plus attribute). Once Blue flags the edited sentence, its `finding` field nearly always names that
  sentence's finding, so the stricter rule changed no score here. Example: arena_gym b3-e67-2742 counts as reason-correct, but Blue's
  evidence says the opacity is in the *right* lower lobe on a report whose original says the lungs are clear. The
  flag is right; the image description is a hallucination.
- **Blue reasoning is mostly not returned**: about 72% of audited calls report `not_returned` under Gemini medium effort.
- **Qwen**: `models.inspector` (qwen3-vl-30b) is inherited from red_v2.json and never called in R5. Its name in
  the audit budget.json files comes from the copied price table only. All calls are Gemini 3 Flash or GPT-6.1 Terra.
- **Not yet scored on eval v4**: scoring of the three c_last checkpoints (true / @decoy / @blank) goes through the
  shared `scripts/run_eval_v4.py`, which did not exist when R5 finished. The lead session will run it.

## R5 spend, all runs

| run | spend |
|---|---:|
| smoke 1-4 (all dirs; the table above lists only smoke4) | $0.713 |
| pilot (discarded) | $1.846 |
| v2 (discarded) | $0.883 |
| full_v3 (arena_only $2.654, arena_gym $2.646, gym_only $3.004) | $8.304 |
| **total** | **$11.746** (under the $15 amendment) |
