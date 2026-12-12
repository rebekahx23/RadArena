# December 5 follow-up experiments

The frozen registry is `configs/followup_experiment_registry.json`. The combined
readout is `reports/followup_experiments_results.md`; regenerate it without
model calls using `python3 scripts/summarize_followup_experiments.py`.

| Experiment | Fixed scope | Outputs |
|---|---|---|
| Offline evidence coverage | 6 models × 6 studies × 2 repeats; clinical review pending | `reports/vlm_coverage_review.json` |
| Source-report reference | 3 development studies, source/edit pairs, 2 repeats, 12 assessments | `runs/followup-source-reference-2026-12-05` |
| Neutral versus focused image questions | Same 3 studies, pairs, 2 repeats; E4B; 48 fresh per-view image calls and 24 assessments | `runs/followup-focused-execute-01` |
| Historical memory transfer | 6 locally unexposed test studies, pairs, 2 repeats; empty/generic/learned prompts; 72 assessments | `runs/followup-memory-transfer-2026-12-05` |

Source-reference results test report consistency, not verified image truth.
The focused condition receives every sentence from its candidate report, never
the private edit label or original report. Both image conditions use fresh calls
for every candidate, identical views, deterministic decoding and 384 output
tokens. Arm order rotates deterministically by case ID and repeat. No crops or
extra repair attempts are allowed. Candidate-dependent observations may exhibit
anchoring; measure that with unchanged controls rather than assuming a benefit.

Memory uses one frozen MAIRA observation per study/repeat, reused across both
candidate reports and all three arms. The learned prompt is the historical
five-rule checkpoint from three earlier synthetic training studies, originally
using Gemma. This is cross-model prompt transfer, not newly trained adaptation.
The generic and learned prompts have five rules but different text lengths
(53 and 67 words); request token usage is logged. No test feedback updates memory.
The audit establishes no detected prior local exposure and exact duplicate
separation; patient identifiers and clinical validity remain unavailable. The
remaining test pool must not be tuned using these newly exposed studies.

The paid batch has separate API caps ($0.45 reference, $0.45 focused, $0.90
memory), hard time limits, and worker cleanup. Costs must still be reconciled
against provider billing. Raw requests/responses, attempted outputs, image hashes,
worker attestations, prompts, code snapshots and failures remain in run-local
artifacts. An invalid output is retained rather than regenerated.

Matched Blue-only versus joint learning is not launched: the required paired
training lineages do not exist. That experiment requires a separately frozen
training schedule, fixed checkpoint attacks, validity labels, matched resources,
and a remaining-budget check. No co-evolution claim follows from these probes.
