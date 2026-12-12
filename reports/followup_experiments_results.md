# Follow-up experiment results

Source-relative follow-up diagnostics; clinical review pending. No image-truth oracle or clinical ranking.

Repeat and arm outputs reuse the same patients. Study-level paired differences are descriptive; no independence, significance or generalization claim.

Accepted flags pass a conservative lexical/provenance heuristic. Abstention or fewer flags does not establish improved accuracy. Proposed results on invalid outputs are retained separately and excluded from valid-output counts.

Proposed localization mentions include uncertain/not_assessable findings and are NOT detections. Confirmed proposed exact hits require verdict decision=error AND the SAME matching sentence/category finding evidence_status=explicit_contradiction. Proposed exact-hit metrics and paired differences use this confirmed definition; this still does not establish clinical truth.

The source report is an unverified textual reference, not verified image evidence. This arm measures report consistency; no verified-text clinical oracle was run.

Historical memory prompt transfer changes text assessment over fixed evidence; no learning in this run, joint co-evolution, held-out-family, or clinical validity claim.

Counts are snapshots of fixed selected roots. Pending/missing outputs remain explicit; rerun this script after active experiments finish.

| Experiment / arm | Status | Valid / planned | Accepted exact hits / planned attacks | Confirmed proposed exact hits / planned attacks | Proposed localization mentions (not detections) | Accepted / proposed control flags | Accepted / proposed uncertain | Invalid | Pending |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| source_reference / source_reference | complete | 12/12 | 4/6 | 6/6 | 6 | 0 / 0 | 2 / 0 | 0 | 0 |
| focused / neutral | pending_or_partial | 0/12 | pending | pending | pending | pending | pending | 0 | 12 |
| focused / focused | pending_or_partial | 0/12 | pending | pending | pending | pending | pending | 0 | 12 |
| memory / no_memory | complete | 24/24 | 2/12 | 2/12 | 4 | 6 / 6 | 6 / 6 | 0 | 0 |
| memory / generic | complete | 23/24 | 2/12 | 2/12 | 5 | 4 / 4 | 8 / 8 | 1 | 0 |
| memory / learned | complete | 24/24 | 2/12 | 2/12 | 6 | 6 / 6 | 5 / 5 | 0 | 0 |

## source_reference

Run: `runs/followup-source-reference-2026-12-05`. Status: **complete**. Frozen run config present: `True`. Evidence records: 12.

Artifacts: [config.json](../runs/followup-source-reference-2026-12-05/config.json), [cases.jsonl](../runs/followup-source-reference-2026-12-05/cases.jsonl), [evidence.jsonl](../runs/followup-source-reference-2026-12-05/evidence.jsonl), [predictions.jsonl](../runs/followup-source-reference-2026-12-05/predictions.jsonl), [attempts.jsonl](../runs/followup-source-reference-2026-12-05/attempts.jsonl), [openrouter_audit/budget.json](../runs/followup-source-reference-2026-12-05/openrouter_audit/budget.json)

Per-repeat results and per-case coverage, missing outputs, blocked-flag reasons and invalid proposals are preserved in [the JSON packet](followup_experiments_results.json).


## focused

Run: `runs/followup-focused-execute-01`. Status: **pending_or_partial**. Frozen run config present: `True`. Evidence records: 21.

Artifacts: [config.json](../runs/followup-focused-execute-01/config.json), [cases.jsonl](../runs/followup-focused-execute-01/cases.jsonl), [evidence.jsonl](../runs/followup-focused-execute-01/evidence.jsonl), [predictions.jsonl](../runs/followup-focused-execute-01/predictions.jsonl), [attempts.jsonl](../runs/followup-focused-execute-01/attempts.jsonl), [openrouter_audit/budget.json](../runs/followup-focused-execute-01/openrouter_audit/budget.json)

Per-repeat results and per-case coverage, missing outputs, blocked-flag reasons and invalid proposals are preserved in [the JSON packet](followup_experiments_results.json).

### Paired difference: focused_minus_neutral

Positive hit differences mean more source-relative exact hits; positive control differences mean more unchanged reports flagged. Incomplete pairs are pending, not zero effects.

| Verdict | Study | Complete repeats | Sum exact-hit difference | Sum control-flag difference |
|---|---|---:|---:|---:|
| accepted | 1106 | 0/2 | pending | pending |
| accepted | 2088 | 0/2 | pending | pending |
| accepted | 2036 | 0/2 | pending | pending |
| proposed_valid_outputs_only | 1106 | 0/2 | pending | pending |
| proposed_valid_outputs_only | 2088 | 0/2 | pending | pending |
| proposed_valid_outputs_only | 2036 | 0/2 | pending | pending |

## memory

Run: `runs/followup-memory-transfer-2026-12-05`. Status: **complete**. Frozen run config present: `True`. Evidence records: 72.

Artifacts: [config.json](../runs/followup-memory-transfer-2026-12-05/config.json), [cases.jsonl](../runs/followup-memory-transfer-2026-12-05/cases.jsonl), [evidence.jsonl](../runs/followup-memory-transfer-2026-12-05/evidence.jsonl), [predictions.jsonl](../runs/followup-memory-transfer-2026-12-05/predictions.jsonl), [attempts.jsonl](../runs/followup-memory-transfer-2026-12-05/attempts.jsonl), [openrouter_audit/budget.json](../runs/followup-memory-transfer-2026-12-05/openrouter_audit/budget.json)

Per-repeat results and per-case coverage, missing outputs, blocked-flag reasons and invalid proposals are preserved in [the JSON packet](followup_experiments_results.json).

### Paired difference: generic_minus_no_memory

Positive hit differences mean more source-relative exact hits; positive control differences mean more unchanged reports flagged. Incomplete pairs are pending, not zero effects.

| Verdict | Study | Complete repeats | Sum exact-hit difference | Sum control-flag difference |
|---|---|---:|---:|---:|
| accepted | 1559 | 2/2 | 0 | -2 |
| accepted | 666 | 2/2 | 0 | 0 |
| accepted | 160 | 2/2 | 0 | 0 |
| accepted | 636 | 2/2 | 0 | 0 |
| accepted | 859 | 2/2 | 0 | 0 |
| accepted | 1760 | 1/2 | 0 | 0 |
| proposed_valid_outputs_only | 1559 | 2/2 | 0 | -2 |
| proposed_valid_outputs_only | 666 | 2/2 | 0 | 0 |
| proposed_valid_outputs_only | 160 | 2/2 | 0 | 0 |
| proposed_valid_outputs_only | 636 | 2/2 | 0 | 0 |
| proposed_valid_outputs_only | 859 | 2/2 | 0 | 0 |
| proposed_valid_outputs_only | 1760 | 1/2 | 0 | 0 |
### Paired difference: learned_minus_no_memory

Positive hit differences mean more source-relative exact hits; positive control differences mean more unchanged reports flagged. Incomplete pairs are pending, not zero effects.

| Verdict | Study | Complete repeats | Sum exact-hit difference | Sum control-flag difference |
|---|---|---:|---:|---:|
| accepted | 1559 | 2/2 | 0 | 0 |
| accepted | 666 | 2/2 | 0 | 0 |
| accepted | 160 | 2/2 | 0 | 0 |
| accepted | 636 | 2/2 | 0 | 0 |
| accepted | 859 | 2/2 | 0 | 0 |
| accepted | 1760 | 2/2 | 0 | 0 |
| proposed_valid_outputs_only | 1559 | 2/2 | 0 | 0 |
| proposed_valid_outputs_only | 666 | 2/2 | 0 | 0 |
| proposed_valid_outputs_only | 160 | 2/2 | 0 | 0 |
| proposed_valid_outputs_only | 636 | 2/2 | 0 | 0 |
| proposed_valid_outputs_only | 859 | 2/2 | 0 | 0 |
| proposed_valid_outputs_only | 1760 | 2/2 | 0 | 0 |
