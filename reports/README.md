# Public result summaries

These files summarize experiments. Source data and complete saved records are available
separately in `data/` and `runs/`.

| File | Scope |
| --- | --- |
| `online_experiment_results.json` | Text-free decisions, reviewer validity labels, costs, and source hashes for the main online experiment |
| `benchmark_inventory.json` | Dataset/benchmark counts, CSV hashes, and provenance status |
| `baseline_smoke_results.json` | Earlier small development baseline comparison |
| `radgraph_ablation_2026-11-04.json` | Separate report-graph ablation metrics and completion status |
| `stronger_model_cost_estimates_2026-11-04.json` | Dated measured usage and planning estimates, not current pricing guarantees |

Run `python3 scripts/reproduce_results.py` from the repository root to recalculate the main table. The other
summaries describe separate experiments; keep them separate from the online probe.
Embedded status and test counts reflect when each summary was generated. They are not a
current repository inventory.

`radgraph_smoke.json` and `memory_policy_audit_2026-11-04.json` contain report excerpts or case-derived
observations and are included as supporting evidence. These and the complete run records
retain dataset-specific attribution and terms; see `data/LICENSE.md` and
`runs/README.md`.

`final_probe_paired_audit.json` and its Markdown table are recomputed by `python3 scripts/analyze_memory_transfer.py`. They expose paired control transitions and sentence-provenance overlap; they are not new clinical annotations or a correction metric.

`vlm_retry_results.md` / `.json` combine the explicitly selected December 5 VLM retry arms. Recompute with `python3 scripts/summarize_vlm_retry.py`. Runtime failures, invalid outputs, raw proposals, accepted verdicts, and per-repeat metrics remain in the linked run directories. These are six-study development probes, not clinical validation or learning results. See `docs/final/VLM_DEBUGGING.md` for trace details.

`followup_experiments_results.md` / `.json` track the subsequent source-reference,
matched image-question, and historical-memory-transfer comparisons. Recompute
with `python3 scripts/summarize_followup_experiments.py`; missing outcomes stay
explicit. `vlm_coverage_review.json` is a clinical-review packet with pending
review fields. `vlm_gate_sensitivity.md` reports an offline heuristic ablation,
not a validated replacement policy. See `docs/final/FOLLOWUP_EXPERIMENTS.md`.
