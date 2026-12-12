# What the VLM traces explain

These are six-study development probes with source-relative edit labels, not
clinical adjudication. Findings below concern the fixed evidence interface and
shared Gemini assessor, not the image models in isolation.

## 1106: an attack hit can coexist with source-report disagreement

The edit changes sentence s7 from no pneumothorax to pneumothorax. MAIRA's clear
lungs/pleural-surfaces observation supports an assessor flag on edited s7, but
the assessor also rejects the unchanged source's s3 subtle right basilar density.
Lingshu similarly rejects unchanged s3/s4. E4B's frontal and lateral observations
disagree about right lower opacity, and its proposed pneumothorax flag becomes
uncertain under the gate. An attack flag alone does not measure clean discrimination.

## 2088: omitted laterality leaves the edit untested

The edit changes s3 from left to right basilar opacity/scar. MAIRA and Lingshu's
observations omit the scar's side. Both source and edited reports receive
`no_error_detected` in both repeats. These are evidence-coverage failures rather
than transport failures or gate-suppressed laterality proposals. Acceptance does
not establish image agreement.

## 2036: other disagreements displace the severity edit

The edit changes s1 from mild to severe cardiomegaly. MAIRA describes an enlarged
heart without severity, and both reports pass. Lingshu instead flags the same
unchanged lung sentences s4/s7/s9 on both reports. E4B and Qwen lead the assessor
to propose presence/absence contradictions based on normal-heart observations;
the gate blocks those qualified observations. Neither a different error category
nor heuristic abstention demonstrates recognition of the severity edit.

## Implications for the next experiment

Measure whether the image observations cover the particular finding, side, and
severity before attributing failure to the assessor or memory. Keep neutral
whole-image observations as a baseline; test an explicitly bounded, claim-focused
second pass as a separate condition. Preserve contradictory views and uncertainty.
Evaluate introduced-edit localization and category separately from any-report
flagging. Clinical review must distinguish introduced errors, possible original
report issues, and disputed cases. Increasing suspicion or abstention alone does
not establish improvement.

The underlying records are MAIRA in `runs/vlm-parallel-2026-12-05-retry-01`
and Lingshu/E4B/Qwen in `runs/vlm-assess-resume-02`. Exact quotes, view IDs,
proposed verdicts, accepted verdicts, and validation errors remain in those files.
