# Arena v3 spike: shared contract (December 6)

Design source: `REDESIGN_V2_FIRST_PRINCIPLES.md` §4–6. One graded signal, the image-conditioned margin
log P(true sentence | image) − log P(edited sentence | image), serves as Blue's training signal, Red's
fitness and the measuring stick.

## Ownership (each agent writes only its own files)
| Agent | Owns | Writes |
|---|---|---|
| T1 generator | `src/radarena/arena_v3/generator.py`, `splits.py` | `configs/arena_v3_splits.json`, `runs/arena-v3/pools/` |
| T2 Blue scorer + aggregator | `src/radarena/arena_v3/scorer.py`, `aggregator.py`, Modal script `scripts/arena_v3_modal_scorer.py` | `runs/arena-v3/scores/`, `runs/arena-v3/blue/` |
| T3 Red search | `src/radarena/arena_v3/red_search.py` | `runs/arena-v3/red/` |
| T4 league + loop | `src/radarena/arena_v3/league.py`, `loop.py`, `scripts/run_arena_v3.py` | `runs/arena-v3/league/` |
Shared: `src/radarena/arena_v3/schema.py` (T1 creates it first; others propose changes to the manager
rather than editing it). Tests go in `tests/test_arena_v3_<module>.py`.

## Splits
`configs/arena_v3_splits.json`: `train`, `dev_frozen` (≥ 150 studies, fixed before any training or
search), and `excluded` (the 84 eval v4 studies in `configs/eval_v4.json` `split.all_study_ids`, the
20 S5 test studies, and any W3 LoRA held-out split if it exists). Eval v4 is scored once per final
checkpoint, never used for tuning or selection.

## Item (JSONL, one per line)
`item_id, study_id, split, views [paths + sha256], report_source, report_edited, sentence_source,
sentence_edited, family, finding, side, lobe, size, template_id, generator ("grammar" | "llm_rewrite" |
"r5_admitted"), admission {lint, text_only_margin, independent_check, admitted}, provenance`.
The true sentence is always `sentence_source`.

## Score row (JSONL; cache key = item_id, blue_ckpt, image_mode, image sha)
`item_id, blue_ckpt, image_mode ("true" | "decoy" | "blank"), logp_source, logp_edited, margin,
features {vlm_margin, raddino_side, raddino_cardiomegaly, ctr, ...}, model, processor_budget, cost_usd`.
Decoy = another training study's film that carries the claimed finding (as in eval v4).

## Blue checkpoint (JSON)
`blue_ckpt, base_model, prompt_id, thinking (off for margin scoring), head {type, weights, features},
trained_on [pool ids], parent`.

## Metrics
- Blue: margin AUC on `dev_frozen`, accuracy (margin > 0), decoy gap = mean margin(true) − mean
  margin(decoy); higher AUC with no decoy gap means text was learned, not the image.
- Red: min and mean admitted margin against frozen Blue c0, cell coverage, template entropy.
- League: payoff[Blue i, Red j] = mean margin of Blue i on Red j's admitted items; Nash-averaged ratings.

## Budget and rules
Spike total $15 Modal (T1 $2, T2 $7, T3 $4, T4 $2 for an integration run). Smoke ≤ $1 first. Modal:
`uv run --with modal==1.7.0 modal ...`, `RADARENA_HF_SECRET=huggingface-secret`, chunked jobs,
`caffeinate -i`, stop apps after every run and check `modal app list`. Never print secrets. No commits.
No OpenRouter. MeSH/Problems may be used to label and generate edits on training studies, never as
clinical context shown to Blue.

## Failure-case record (added Dec 6, user request: record Red's successful attacks for the demo, presentation and report)
Every evasion (an admitted attack Blue missed, or margin ≤ 0) and every control false alarm is appended to
`runs/<run>/failures.jsonl`: `case_id, run, round, blue_ckpt, red_archive, item_id, study_id, views,
sentence_source, sentence_edited, family, cell, blue_output (verdict, margin, rationale/reasoning text if any),
decoy_margin, blank_margin, independent_check, label_noise_suspect (bool), first_seen_round, later_caught_round`.
`later_caught_round` is filled when a later Blue checkpoint catches it (feeds the forgetting matrix and the
"learned" examples in the gallery).

## Visibility (decided Dec 6 by the user)
- Every admitted item carries `visibility {score, reader, reader_validated, status: visible | faint | unknown}` from
  an independent reader (never Blue's model, never the admission checker). Readers: `src/radarena/arena_v3/visibility.py`.
- Main co-evolution results ("Blue learned", "Red improved", league ratings) use **visible** items only. Faint
  items are reported separately ("where model vision runs out"); unknown items are reported as unknown.
- Red cells include visibility. Retirement: a cell is retired after K = 3 wins (evasions) against the current Blue;
  faint cells are additionally capped (at most 10% of a generation's proposals) so Red cannot farm faint findings.
- Readers must not be trained on IU/OpenI (Lingshu excluded) and must be validated on the non-eval panel before use.
  The paper states which finding types have a validated reader and which are "unknown" (nodules: unknown).
- Implemented Dec 6 (`reports/arena_v3_visibility.md`): tags in `runs/arena-v3/pools/{train,dev_frozen}.visibility.jsonl`
  (dev_frozen.jsonl unchanged; tags sha256 2406534f…). `schema.Item` now has `visibility`; `blue_view()` never includes it.
- Headline rule (manager decision, following the user's "not Blue, and not the model that admits attacks"): an item
  counts as visible for headline results only if its **admission-independent** reading is visible
  (for effusion and cardiomegaly that is the TorchXRayVision 512 px reading, not T1's RAD-DINO heads):
  train 465, dev_frozen 133. Items with `label_noise_suspect` are excluded from headline results and reported separately.
