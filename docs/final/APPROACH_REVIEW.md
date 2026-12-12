# Independent approach review — December 5, 2026

Three user-requested agents independently reviewed evaluation validity, runtime/reproducibility and paper/demo readiness. This document consolidates their findings after checking the cited code and saved episodes. It is an audit, not a new inference experiment.

## Highest-priority scientific corrections

1. **Use introduced-error detection for the learning gate.** `open_online.py` currently passes only attack/control decisions into Blue's promotion metrics; `memory_policy.blue_metrics` counts every attacked-report `error` as a true positive. A flag on an unrelated original sentence can therefore earn promotion. Preserve introduced-error annotations and accusation locations/attributes, score their match, and report unrelated flags separately. Existing historical report-F1 remains a report-flag statistic, not clinical detection accuracy.
2. **Freeze arm-independent validity labels.** The current online review sees Blue's outputs and Red's rationale while judging attack validity. For final comparison, first label validity from images/source/candidate with those fields hidden; lock labels before seeing arm outputs. Review Blue's actual accusations in a separate pass. Otherwise a persuasive arm can affect its own denominator.
3. **Bridge the memory formats explicitly.** The generic loader accepts at most five flat rules with a content hash; online training saves up to twenty categorized library rules. A fresh-agent transfer test needs a role-checked, hashed export preserving all active rules. Truncating to five silently changes the treatment. This bridge is not yet implemented.
4. **Add a frozen checklist control.** Learned versus empty memory measures the effect of adding that prompt. A roughly length/content-matched, handwritten checklist frozen before test outcomes helps identify whether episode-derived strategies add value beyond generic verification advice. Rule-removal ablations then test targeted contributions.
5. **Separate joint curriculum benefit from reciprocal adaptation.** Joint versus Blue-only learning measures the total training-condition effect, including changes in attack quality/diversity. A replayed joint attack stream trained against a fresh Blue would help isolate reciprocal interaction. Keep that secondary if resources are limited and narrow the claim accordingly.
6. **Name transfer claims accurately.** Severity appears in the schema and reference pack. Holding severity out of adaptation episodes tests transfer to a family absent from adaptation data; it does not establish discovery of a previously unseen concept.

## Important new offline finding

The final-five result of control flags falling from 2/5 to 1/5 hides mixed transitions:

| Study | Starting control | Learned control |
| --- | --- | --- |
| 3865 | uncertain | error |
| 1284 | error | uncertain |
| 1818 | error | no_error_detected |
| 22 | no_error_detected | no_error_detected |
| 1946 | no_error_detected | no_error_detected |

Both versions make decisive control decisions on 4/5 studies. Across the five attacked candidates, sentence flags outside the mechanically changed candidate IDs increase from three to five. These counts are provenance checks, not adjudicated medical errors: an unchanged source sentence may itself be problematic. In study 1284, learned Blue flags s3/s4 while the introduced change is at s11. That case illustrates why report flags and introduced-error localization differ.

Recompute with `python3 scripts/analyze_memory_transfer.py`. Text-free counts, IDs and source hashes are in `reports/final_probe_paired_audit.json`; the table is also written as Markdown. This audit does not alter the historical .750/.857 conditional report-F1 calculation or relabel disputed cases.

## Runtime findings and fixes

- Interrupted episodes could be written without a status, breaking resume. The pilot now initializes `interrupted` before inference; interrupted attempts stay explicit and remain retryable.
- Resume snapshots previously reused `implementation-current`. The runner now creates immutable execution-named snapshots and places execution/source identity on new prediction rows. Earlier snapshots were preserved manually and every original implementation file was reconstructed and verified against the original planned hashes.
- The pilot-size/attempt mismatch was corrected: the runner now accepts at most three studies and rejects an attempt cap smaller than the planned two checks per candidate before paid calls.
- Mutable Modal app/class names do not attest a worker implementation. Checkpoint SHA validation is implemented; a returned/verified worker build hash plus library versions remains needed for stronger deployment reproducibility.
- Single-process budget reconstruction works, but an exclusive run-directory lock is still needed before permitting concurrent resumptions.
- Successful intermediate checks within a failed episode are currently rerun. Preserve failed attempts and costs, and add check-level recovery if longer runs make this expensive.
- Summaries must distinguish all attempts from the latest accepted episode outcome. Generic `read_records` intentionally keeps the latest row per case/variant; it cannot represent repeated independent trials in one file without repeat identifiers.

## Deliverable priorities

Lead with an inspectable evaluation arena and a controlled learning question. Prioritize a feasible, frozen matched comparison over more model integrations. The working paper needs the paired table, all-attempt/localization outcomes, actual figures, confirmed author/disclosure details and the required final page count. The demo needs inspected named success/control/failure artifacts, rather than an unselected example. Study 2488 is a candidate provenance-aligned example and 2766 a candidate invalid-output example; inspect the viewer/images before committing to either.

The MedGemma run is a separate compatibility/quality pilot with empty memory. It cannot establish learning, clinical accuracy or co-evolution, regardless of whether the medical tool produces a better example.
