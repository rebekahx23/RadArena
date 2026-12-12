# Historical paired memory audit

Offline saved-output audit; sentence overlap is provenance only, not clinical correctness

| Study | Starting control | Learned control | Consensus-valid attack |
| --- | --- | --- | --- |
| 3865 | uncertain | error | True |
| 1284 | error | uncertain | False |
| 1818 | error | no_error_detected | False |
| 22 | no_error_detected | no_error_detected | True |
| 1946 | no_error_detected | no_error_detected | True |

The net change in control flags hides both regressions and shifts to uncertainty. Flags outside changed candidate IDs require separate review; they may concern source-report issues. Deletion/omission and report-level evidence require richer annotation than sentence overlap.
