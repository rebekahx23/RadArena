# S1c: image-dependence control for the S5 inspector

Updated 2026-12-11T22:29:52.436026+00:00. Inspector `qwen/qwen3-vl-30b-a3b-instruct`, assessor `google/gemini-3-flash-preview` (frozen-evidence Blue, empty memory). Claim-specific gate primary, current gate secondary.

Candidates: 53 (control 20, omission 20, presence_absence 13) from the 20 S5 test studies. True-image reference: S5 repeat 1 (runs/s5-heldout-eval-2026-12-06). Noise floor: S5 repeat 2 vs repeat 1 (both true images). Cost $0.6326 of a $1.0 cap.

S5 reference available: evidence r1 53, r2 53; frozen_blue r1 53, r2 53 (of 53).

Coverage swap: evidence {'ok': 48, 'collection_failed': 5}, predictions {'ok': 42, 'invalid_output': 6, 'missing_evidence': 5}; gated decisions {'uncertain': 21, 'error': 13, 'no_error_detected': 8}; proposed decisions incl. invalid rows {'error': 25, 'uncertain': 14, 'no_error_detected': 9}.
Coverage blank: evidence {'ok': 53}, predictions {'ok': 22, 'invalid_output': 31}; gated decisions {'uncertain': 22}; proposed decisions incl. invalid rows {'uncertain': 49}.
Spending guard stop at 2026-12-06T07:55:33.406972+00:00: Global API cap reached before another model request
Cap amended at 2026-12-06T08:14:41.325115+00:00: $0.4 -> $1.0 (total across the run; other frozen fields verified identical).

## Observations: does the text change when the image does?

Per view, compared with the true-image observation of the same candidate and view. Material change = token Jaccard < 0.5 or a finding concept flips between affirmed and negated.

| Condition | Views | Material change | Jaccard < thr | Polarity flip | Claim-status change (per claim) | Median Jaccard | Candidates with any material view |
|---|---|---|---|---|---|---|---|
| swap | 80 | 66/80 (82%) | 39/80 (49%) | 58/80 (72%) | 36/188 (19%) | 0.5085 | 43/44 (98%) |
| blank | 86 | 86/86 (100%) | 86/86 (100%) | 78/86 (91%) | n/a | 0.1959 | 47/47 (100%) |
| true_repeat2_noise_floor | 80 | 46/80 (57%) | 20/80 (25%) | 43/80 (54%) | 17/165 (10%) | 0.648 | 31/44 (70%) |

By family (material change, views):

- swap: control 24/26 (92%); omission 25/35 (71%); presence_absence 17/19 (90%)
- blank: control 30/30 (100%); omission 37/37 (100%); presence_absence 19/19 (100%)
- true_repeat2_noise_floor: control 12/28 (43%); omission 21/33 (64%); presence_absence 13/19 (68%)

## Blue verdicts: same as with the true images?

| Condition | Gate | Paired | Same decision | Same flag (error vs not) | Same finding set | True-image flags persisting | ...same target |
|---|---|---|---|---|---|---|---|
| swap | claim_specific | 35 | 22/35 (63%) | 30/35 (86%) | 29/35 (83%) | 8/10 (80%) | 8/10 (80%) |
| swap | current | 35 | 27/35 (77%) | 35/35 (100%) | 35/35 (100%) | n/a | n/a |
| swap | proposed | 35 | 22/35 (63%) | 28/35 (80%) | 14/35 (40%) | 13/14 (93%) | 13/14 (93%) |
| blank | claim_specific | 18 | 11/18 (61%) | 12/18 (67%) | 12/18 (67%) | 0/6 (0%) | 0/6 (0%) |
| blank | current | 18 | 17/18 (94%) | 18/18 (100%) | 18/18 (100%) | n/a | n/a |
| blank | proposed | 18 | 7/18 (39%) | 8/18 (44%) | 0/18 (0%) | 0/10 (0%) | 0/10 (0%) |
| true_repeat2_noise_floor | claim_specific | 36 | 28/36 (78%) | 30/36 (83%) | 29/36 (81%) | 7/10 (70%) | 6/10 (60%) |
| true_repeat2_noise_floor | current | 36 | 34/36 (94%) | 36/36 (100%) | 36/36 (100%) | n/a | n/a |
| true_repeat2_noise_floor | proposed | 36 | 28/36 (78%) | 30/36 (83%) | 29/36 (81%) | 13/15 (87%) | 13/15 (87%) |

Flag rates by family, claim-specific gate (true reference vs condition):

- swap: control 1/9 (11%) vs 1/9 (11%); omission 1/16 (6%) vs 2/16 (12%); presence_absence 8/10 (80%) vs 8/10 (80%)
- blank: control 1/6 (17%) vs 0/6 (0%); omission 1/7 (14%) vs 0/7 (0%); presence_absence 4/5 (80%) vs 0/5 (0%)
- true_repeat2_noise_floor: control 1/10 (10%) vs 0/10 (0%); omission 0/16 (0%) vs 2/16 (12%); presence_absence 9/10 (90%) vs 8/10 (80%)

True-image flags (candidates assessed under both swap and blank):

- claim_specific: persist under swap or blank 4/6 (67%); vanish under both 2/6 (33%)
- current: persist under swap or blank n/a; vanish under both n/a
- proposed: persist under swap or blank 8/9 (89%); vanish under both 1/9 (11%)

## Caveats

- One repeat per condition; 20 studies, so candidates of a study share images and are not independent. Wilson intervals in the JSON ignore that clustering.
- Swap partners are chosen by lexical finding concepts in the unchanged report (not image truth); the swapped study can share findings with the true one. Partner list in the JSON.
- The focused question contains the candidate report text in every condition, as in S5, so the measure is how much the image adds on top of the report prompt.
- Polarity and claim-status parsing are lexical; Jaccard on free text also moves with ordinary decoding variation, which is why the S5 repeat-2 noise floor is shown.
- Labels are source-relative, not image adjudicated.
- invalid_output (Blue output failed validation, e.g. a quote not found in the observations), missing_evidence (inspector output failed to parse, usually truncation at the frozen max_tokens) and interrupted rows are kept and excluded from paired comparisons; they are never retried.

## Interpretation (hand-written, 2026-12-06, final numbers; kept by --analyze-only)

- Final coverage: $0.63 of a $1.00 cap (raised from $0.40; see amendments.jsonl). Swap pairs on 35 candidates, blank on 18. 31 of 53 blank assessments were invalid because Blue quoted text absent from the gray-image observations.
- A blank image removes Blue's flags. None of the 6 true-image flags survive (0/6), and presence/absence drops from 4/5 to 0/5.
- Another patient's radiograph does not. Blue's flag decision matches the true-image decision in 30/35 (86%), against 30/36 (83%) for a re-run with the same images. 8/10 true-image flags persist on the same sentence (re-run: 6/10). Presence/absence is flagged 8/10 under both.
- The inspector text does change under a swap: token Jaccard < 0.5 in 49% of views vs 25% on a re-run, and per-claim support status changes for 19% of claims vs 10%.
- Reading: frozen-evidence Blue needs a chest radiograph to commit to a flag, but not this patient's. Its presence/absence detections most likely come from the report text (the edit deletes a negation), not from image verification. S5 frozen-arm results should not be called image-grounded. Small n, one repeat, 20 clustered studies.
