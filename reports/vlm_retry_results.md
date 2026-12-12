# VLM retry results

Six development studies, two repeats, no learning; clinical adjudication pending

The selected roots follow runtime repairs and budget-guard resumes, not quality-based selection. Invalid outputs remain in the denominator. Repeats reuse six patients and are not twelve independent patients.

| Image model | Valid / planned | Exact edited sentence + category hits / 12 attacks | Unchanged reports flagged / 12 | Uncertain | Invalid |
|---|---:|---:|---:|---:|---:|
| maira | 24/24 | 4 | 2 | 3 | 0 |
| lingshu | 23/24 | 4 | 8 | 0 | 1 |
| medgemma_e4b | 19/24 | 0 | 0 | 15 | 5 |
| qwen | 22/24 | 0 | 0 | 19 | 2 |
| medgemma26 | 20/24 | 0 | 0 | 17 | 4 |
| chexagent | 23/24 | 4 | 3 | 4 | 1 |

Counts show the accepted heuristic-gated verdicts. Ungated proposals and per-repeat results are preserved in the JSON and each model's summary. A low flag count due to abstention is not evidence of improved accuracy. Unchanged-report flags require clinical review; source reports may contain errors.

This probe changes the architecture to report-blind image observations and a shared frozen-evidence assessor. It does not establish memory transfer or co-evolution. No clinical model ranking is justified by this sample.

See docs/final/VLM_DEBUGGING.md for technical amendments and trace locations.
