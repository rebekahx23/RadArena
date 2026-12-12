# Tracing the VLM pilot

Each model run stores immutable configuration, source snapshots, execution IDs,
image hashes and image dimensions, view positions, generation settings, and
worker source attestations. `evidence.jsonl` contains the report-blind image
observations; the same study/repeat evidence is reused for source and edited
reports. `predictions.jsonl` retains accepted and proposed verdicts, exact
citations, gate decisions, and invalid outputs.

`attempts.jsonl` records start/end events, timing, input hashes, failure stage,
sanitized exceptions and tracebacks, and available raw results. OpenRouter
request/response traces and conservative budget accounting are in
`openrouter_audit/`. Modal model logs additionally record loading, generation,
GPU memory, and (for CheXagent) precision at the vision and decoder boundaries.
Credentials are redacted; these research logs still contain report text.

Generate a read-only diagnostic summary with:

```sh
python scripts/analyze_vlm_failures.py RUN_DIRECTORY --output reports/vlm_diagnostics.json
```

## December 5 technical amendments

- Dynamic quote dictionaries became typed quote records because structured
  generation returned empty dictionary fields. Exact substring and source-ID
  validation remain enforced. Duplicate/missing citations remain invalid outputs.
- Qwen's image observation output cap increased from 384 to 1024 tokens with a
  concise-response instruction after truncated JSON. This is a declared technical
  amendment, not an identical generation configuration.
- CheXagent now explicitly casts the entire model to BF16 after loading, matching
  its reference API. An outer autocast alone fixed vision but failed in decoder
  attention, which disables autocast internally. A separate eight-token smoke
  test verified runtime execution before the cohort; it is not a quality result.
- Cleanup timeouts are caught and retried so a cleanup error cannot crash the
  other model jobs. Confirm worker state independently with Modal's app list.
- API guards stop before a request whose conservative reserve would exceed its
  cap. A resumed run imports committed evidence/predictions and prior API
  accounting; it does not erase invalid outputs or repeat completed assessments.

These are development probes over six studies and two repeats. Report-source
edit labels are not clinical image adjudication. Repeats are not independent
patients, heuristic abstention is not an accuracy gain, and these tests contain
no memory learning or evidence of co-evolution.
