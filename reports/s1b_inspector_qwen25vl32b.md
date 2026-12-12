# S1b: does a larger image inspector separate edited from unchanged reports better?

Short answer for these 3 studies: no. Qwen2.5-VL-32B is quieter than MedGemma-2 E4B. It flags
no unchanged reports, but it also catches fewer attacks. It finds only the one edit E4B already
found (study 1106, an added "pneumothorax"). Neither inspector caught the laterality edit
(2088) or the severity edit (2036).

This is descriptive only: 3 development studies, 2 repeats of the same studies (not
independent), and labels that come from the edit (attacked vs source report), not from
reading the images.

## What was run

- **Inspector:** `Qwen/Qwen2.5-VL-32B-Instruct`, revision `7cfb30d71a1f4f49a57592323337a4a4727301da`,
  bf16 on one Modal A100-80GB (`deploy/qwen25vl32b_modal.py`, app `radarena-qwen25vl32b`).
  `google/medgemma-27b-it` was the first choice, but the HF token in the Modal secret gets
  `GatedRepoError` 403 (`reports/medgemma27b_access_2026-12-06.json`). Access would have to be
  requested on Hugging Face before it can be tried.
- **Protocol:** the same as `runs/followup-focused-resume-02` (MedGemma-2 E4B). Neutral and
  focused questions, 3 studies × 2 candidates (attack + unchanged control) × 2 repeats × 2 arms,
  a fresh call per view (48 GPU calls), greedy decoding, 384 output tokens, and the Gemini 3.1 Pro
  assessor (`FrozenEvidenceVerifier`). The question text, arm rotation and freeze checks are
  imported from `scripts/run_followup_experiments.py`. The only thing that changed is the worker.
- **Gates:** the frozen claim-specific gate is primary and the current gate is secondary. Both
  were replayed offline on the saved proposals by `scripts/audit_claim_specific_gate.py`, which
  was used unchanged (sha256 `af240d6d…055eb`, checked by `scripts/analyze_s1b_inspector.py`).
  No replay mismatches.
- **Worker settings that differ from E4B:** the image is capped at about 2048 visual tokens per
  view (`max_pixels = 2048·28·28`; the processor default would give ~6.5k tokens for these
  ~2048×2500 films). Qwen's default repetition penalty (1.05) applies under greedy decoding.
  The instruction wrapper is the same as the E4B worker's.

## Results (attacks /6, controls /6 unless invalid outputs reduce the count)

| Inspector | Arm | Gate | Exact hits | Any flag on attacks | Controls flagged | Uncertain | Invalid |
|---|---|---|---:|---:|---:|---:|---:|
| Qwen2.5-VL-32B | neutral | claim-specific | 1/6 | 1/6 | 0/6 | 10 | 0 |
| Qwen2.5-VL-32B | neutral | current | 0/6 | 0/6 | 0/6 | 11 | 0 |
| Qwen2.5-VL-32B | focused | claim-specific | 2/6 | 2/6 | 0/6 | 5 | 0 |
| Qwen2.5-VL-32B | focused | current | 0/6 | 0/6 | 0/6 | 7 | 0 |
| MedGemma-2 E4B | neutral | claim-specific | 2/6 | 6/6 | 4/6 | 0 | 0 |
| MedGemma-2 E4B | neutral | current | 0/6 | 0/6 | 0/6 | 10 | 0 |
| MedGemma-2 E4B | focused | claim-specific | 2/6 | 4/6 | 0/5 | 5 | 1 |
| MedGemma-2 E4B | focused | current | 0/6 | 2/6 | 0/5 | 7 | 1 |
| Source report as evidence | source_reference | claim-specific | 6/6 | 6/6 | 0/6 | 0 | 0 |
| Source report as evidence | source_reference | current | 4/6 | 4/6 | 0/6 | 2 | 0 |

Discrimination is the attack flag rate minus the control flag rate (claim-specific gate, any flag):

| | Neutral | Focused |
|---|---:|---:|
| Qwen2.5-VL-32B | 17% − 0% = **+17 pts** | 33% − 0% = **+33 pts** |
| MedGemma-2 E4B | 100% − 67% = **+33 pts** | 67% − 0% = **+67 pts** |
| Source report (text oracle) | 100% − 0% = +100 pts | |

Under the current gate both inspectors flag nothing in the neutral arm. In the focused arm,
Qwen flags no attacks while E4B flags 2/6.

## What happened, in plain terms

- **All exact hits are the same edit.** Every exact hit for Qwen is study 1106 s7
  ("IMPRESSION: pneumothorax." added). The quote "There is no evidence of a pneumothorax." was
  accepted by the claim-specific gate and blocked by the current gate. Qwen never proposed the
  right category on the 2088 laterality edit or the 2036 severity edit. Every proposed finding
  was labelled presence/absence.
- **Before the gate, Qwen's neutral arm still flags controls.** The assessor proposed `error` on
  6/6 neutral attacks and 4/6 neutral controls (1106 and 2036, both repeats). The gates block all
  four control proposals because uncertainty words sit near the quoted claim. The 0/6 control
  rate therefore comes from the gate, not from cleaner image descriptions.
- **The focused arm makes Qwen hedge.** When asked about each report claim, Qwen often answered
  "unassessable" or uncertain, so most proposals came back `uncertain`. For 2036 it called the
  severity-edited report consistent in both repeats.
- **The output cap truncated every answer.** Qwen hit the 384-token cap on 48/48 views (E4B:
  24/48). It writes long markdown and covers bones and devices before the lungs, so later
  content is sometimes cut off. This was the frozen cap and was not changed. A larger cap or a
  "be concise" instruction is a protocol change and would need its own arm.

## Reading

A 32B general-purpose VLM did not give better discrimination than the 4B medical model on
these 3 studies. It traded attack flags for control flags. The source report as evidence still
reaches 6/6 with no control flags. The assessor can do the task, and the image descriptions
remain the weak link. On this evidence S5 should not switch to Qwen2.5-VL-32B. If a larger
inspector is tried again, the open options are a medical 27B model (once HF access is granted)
or the same model with a concise-output instruction. Either would be a new, separately reported
arm.

## Cost and shutdown

- **OpenRouter:** $0.336988 accounted over 24 assessor calls (cap $0.60;
  `runs/s1b-inspector-qwen25vl32b-2026-12-06/openrouter_audit/budget.json`).
- **Modal GPU:** A100-80GB from the first call at 07:15:49 UTC to the app stop at 07:34:49 UTC,
  2026-12-06. That is at most ~19 GPU-minutes, about **$0.79** at $2.50/h list price. The weights
  were downloaded beforehand by a CPU-only function (app `ap-FJoDZAzNkNUNROzmF5OTDN`, 23:09–23:15
  PST), so no GPU time was spent downloading; its cost is a few cents. Model load from the cached
  volume took 30 s.
- **Shutdown:** the app was stopped by the driver after collection (`cleanup.jsonl`, returncode
  0). `modal app list` shows `radarena-qwen25vl32b` stopped with 0 tasks (deployed app
  `ap-uT14CLVOH9cpcAwQJu81By`). Timestamps for billing reconciliation are in `modal_timeline.jsonl`.

## Amendments

1. A concurrent, unrelated edit to `src/radarena/tracing.py` (a new Gemini Flash price bound)
   changed the code after the dry-run snapshot. The dry-run snapshot was kept as
   `implementation_dryrun_pre_tracing_edit/`, and the code was re-frozen before the smoke call.
2. The first assess launch refused to start because of another unrelated concurrent edit
   (`src/radarena/lineages.py`, which the assessment path does not import). No API call was
   made. For the assess phase, the driver now checks config, cases and benchmark byte-for-byte
   and snapshots its code to `implementation_assess/`.

## Reproduce (offline)

`uv run python scripts/analyze_s1b_inspector.py --run s1b-inspector-qwen25vl32b-2026-12-06 --label "Qwen2.5-VL-32B" --output-json reports/s1b_inspector_qwen25vl32b.json`

Paid phases (not to be rerun into the same directory): `scripts/run_s1b_inspector.py --phase smoke|collect|assess --execute`
with `configs/s1b_inspector_qwen25vl32b.json`.
