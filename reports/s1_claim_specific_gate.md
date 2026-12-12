# S1: claim-specific uncertainty gate (offline audit)

Exploratory OFFLINE re-scoring of saved development outputs (step S1). No model/API calls, no regenerated proposals, no clinical accuracy claim, no policy promotion.

## Policies

- **current**: Replay of gate_frozen_verdict: uncertainty in quote, cited limitations or anywhere in a cited observation blocks.
- **citation_only**: Uncertainty checked only inside exact cited quotes (as in audit_vlm_gate_sensitivity.py).
- **claim_specific**: Veto if uncertainty is in the sentence containing the quote, or within +/-8 tokens (same sentence) of a finding-concept or side term shared with the accused sentence, in the observation or cited limitations; whole-source veto if the accused sentence has no recognised finding/side term. Provenance, explicit_contradiction and decision=error still required.

Labels are source-relative (`private_label`: edit vs source report), not image truth. Repeats reuse the same studies and are not independent patients. No significance tests.

## Headline (selected roots; superseded partial roots excluded from pooling)

| Group | Policy | Valid | Attack exact sent+cat | Attack any-flag | Control flags | Uncertain | Blocks removed |
|---|---|---:|---:|---:|---:|---:|---:|
| image_evidence | current | 201 (102A/99C) | 14/102 | 33/102 | 27/99 | 91 | 0 |
| image_evidence | citation_only | 201 (102A/99C) | 29/102 | 66/102 | 49/99 | 36 | 86 |
| image_evidence | claim_specific | 201 (102A/99C) | 26/102 | 59/102 | 45/99 | 47 | 59 |
| source_reference_text | current | 12 (6A/6C) | 4/6 | 4/6 | 0/6 | 2 | 0 |
| source_reference_text | citation_only | 12 (6A/6C) | 6/6 | 6/6 | 0/6 | 0 | 2 |
| source_reference_text | claim_specific | 12 (6A/6C) | 6/6 | 6/6 | 0/6 | 0 | 2 |

## Changed findings (selected roots, finding-level)

- image_evidence:attack_non_exact_flag: 20
- image_evidence:attack_non_exact_flag:global_qualifier_waived: 2
- image_evidence:newly_admitted_control_flag: 27
- image_evidence:newly_admitted_control_flag:global_qualifier_waived: 10
- image_evidence:rescued_exact_hit: 12
- image_evidence:rescued_exact_hit:global_qualifier_waived: 12
- source_reference_text:rescued_exact_hit: 2
- source_reference_text:rescued_exact_hit:global_qualifier_waived: 0

`global_qualifier_waived` = a finding-free qualifier (e.g. 'no obvious abnormalities', 'subtle findings may be missed') remained in the cited source and was waived by the claim-specific rule.

## Per run and arm

| Run | Arm | Valid/saved/planned | Policy | Exact | Any-flag | Control flags | Uncertain | Blocks removed |
|---|---|---|---|---:|---:|---:|---:|---:|
| vlm-parallel-2026-12-05/medgemma_e4b (superseded) | medgemma_e4b | 1/1/24 | current | 0/0 | 0/0 | 0/1 | 0 | 0 |
| vlm-parallel-2026-12-05/medgemma_e4b (superseded) | medgemma_e4b | 1/1/24 | citation_only | 0/0 | 0/0 | 0/1 | 0 | 0 |
| vlm-parallel-2026-12-05/medgemma_e4b (superseded) | medgemma_e4b | 1/1/24 | claim_specific | 0/0 | 0/0 | 0/1 | 0 | 0 |
| vlm-parallel-2026-12-05-retry-01/lingshu (superseded) | lingshu | 18/19/24 | current | 4/9 | 7/9 | 6/9 | 0 | 0 |
| vlm-parallel-2026-12-05-retry-01/lingshu (superseded) | lingshu | 18/19/24 | citation_only | 4/9 | 7/9 | 6/9 | 0 | 0 |
| vlm-parallel-2026-12-05-retry-01/lingshu (superseded) | lingshu | 18/19/24 | claim_specific | 4/9 | 7/9 | 6/9 | 0 | 0 |
| vlm-parallel-2026-12-05-retry-01/maira (superseded) | maira | 24/24/24 | current | 4/12 | 4/12 | 2/12 | 3 | 0 |
| vlm-parallel-2026-12-05-retry-01/maira (superseded) | maira | 24/24/24 | citation_only | 4/12 | 4/12 | 2/12 | 3 | 0 |
| vlm-parallel-2026-12-05-retry-01/maira (superseded) | maira | 24/24/24 | claim_specific | 4/12 | 4/12 | 2/12 | 3 | 0 |
| vlm-parallel-2026-12-05-retry-01/medgemma26 (superseded) | medgemma26 | 15/18/24 | current | 0/7 | 0/7 | 0/8 | 13 | 0 |
| vlm-parallel-2026-12-05-retry-01/medgemma26 (superseded) | medgemma26 | 15/18/24 | citation_only | 4/7 | 7/7 | 6/8 | 0 | 21 |
| vlm-parallel-2026-12-05-retry-01/medgemma26 (superseded) | medgemma26 | 15/18/24 | claim_specific | 4/7 | 5/7 | 4/8 | 4 | 13 |
| vlm-parallel-2026-12-05-retry-01/medgemma_e4b (superseded) | medgemma_e4b | 15/19/24 | current | 0/7 | 0/7 | 0/8 | 11 | 0 |
| vlm-parallel-2026-12-05-retry-01/medgemma_e4b (superseded) | medgemma_e4b | 15/19/24 | citation_only | 4/7 | 7/7 | 3/8 | 1 | 15 |
| vlm-parallel-2026-12-05-retry-01/medgemma_e4b (superseded) | medgemma_e4b | 15/19/24 | claim_specific | 4/7 | 7/7 | 3/8 | 1 | 11 |
| vlm-parallel-2026-12-05-retry-01/qwen (superseded) | qwen | 16/18/24 | current | 0/9 | 0/9 | 0/7 | 14 | 0 |
| vlm-parallel-2026-12-05-retry-01/qwen (superseded) | qwen | 16/18/24 | citation_only | 0/9 | 3/9 | 3/7 | 8 | 9 |
| vlm-parallel-2026-12-05-retry-01/qwen (superseded) | qwen | 16/18/24 | claim_specific | 0/9 | 2/9 | 2/7 | 10 | 7 |
| vlm-assess-resume-02/lingshu | lingshu | 23/24/24 | current | 4/12 | 10/12 | 8/11 | 0 | 0 |
| vlm-assess-resume-02/lingshu | lingshu | 23/24/24 | citation_only | 4/12 | 10/12 | 8/11 | 0 | 0 |
| vlm-assess-resume-02/lingshu | lingshu | 23/24/24 | claim_specific | 4/12 | 10/12 | 8/11 | 0 | 0 |
| vlm-assess-resume-02/medgemma_e4b | medgemma_e4b | 19/24/24 | current | 0/9 | 0/9 | 0/10 | 15 | 0 |
| vlm-assess-resume-02/medgemma_e4b | medgemma_e4b | 19/24/24 | citation_only | 4/9 | 9/9 | 5/10 | 1 | 21 |
| vlm-assess-resume-02/medgemma_e4b | medgemma_e4b | 19/24/24 | claim_specific | 4/9 | 9/9 | 5/10 | 1 | 17 |
| vlm-assess-resume-02/qwen | qwen | 22/24/24 | current | 0/12 | 0/12 | 0/10 | 19 | 0 |
| vlm-assess-resume-02/qwen | qwen | 22/24/24 | citation_only | 1/12 | 6/12 | 5/10 | 8 | 16 |
| vlm-assess-resume-02/qwen | qwen | 22/24/24 | claim_specific | 0/12 | 3/12 | 3/10 | 13 | 9 |
| vlm-medgemma26-assess-resume-02/medgemma26 | medgemma26 | 20/24/24 | current | 0/9 | 0/9 | 0/11 | 17 | 0 |
| vlm-medgemma26-assess-resume-02/medgemma26 | medgemma26 | 20/24/24 | citation_only | 4/9 | 8/9 | 8/11 | 1 | 28 |
| vlm-medgemma26-assess-resume-02/medgemma26 | medgemma26 | 20/24/24 | claim_specific | 4/9 | 6/9 | 6/11 | 5 | 19 |
| vlm-chexagent-retry-02/chexagent | chexagent | 23/24/24 | current | 4/12 | 8/12 | 3/11 | 4 | 0 |
| vlm-chexagent-retry-02/chexagent | chexagent | 23/24/24 | citation_only | 6/12 | 10/12 | 3/11 | 2 | 2 |
| vlm-chexagent-retry-02/chexagent | chexagent | 23/24/24 | claim_specific | 4/12 | 8/12 | 3/11 | 4 | 0 |
| followup-focused-resume-02 | neutral | 12/12/12/arm | current | 0/6 | 0/6 | 0/6 | 10 | 0 |
| followup-focused-resume-02 | neutral | 12/12/12/arm | citation_only | 2/6 | 6/6 | 4/6 | 0 | 17 |
| followup-focused-resume-02 | neutral | 12/12/12/arm | claim_specific | 2/6 | 6/6 | 4/6 | 0 | 12 |
| followup-focused-resume-02 | focused | 11/12/12/arm | current | 0/6 | 2/6 | 0/5 | 7 | 0 |
| followup-focused-resume-02 | focused | 11/12/12/arm | citation_only | 2/6 | 4/6 | 0/5 | 5 | 2 |
| followup-focused-resume-02 | focused | 11/12/12/arm | claim_specific | 2/6 | 4/6 | 0/5 | 5 | 2 |
| followup-source-reference-2026-12-05 | source_reference | 12/12/12 | current | 4/6 | 4/6 | 0/6 | 2 | 0 |
| followup-source-reference-2026-12-05 | source_reference | 12/12/12 | citation_only | 6/6 | 6/6 | 0/6 | 0 | 2 |
| followup-source-reference-2026-12-05 | source_reference | 12/12/12 | claim_specific | 6/6 | 6/6 | 0/6 | 0 | 2 |
| followup-memory-transfer-2026-12-05 | generic | 23/24/24/arm | current | 2/12 | 5/12 | 4/11 | 8 | 0 |
| followup-memory-transfer-2026-12-05 | generic | 23/24/24/arm | citation_only | 2/12 | 5/12 | 4/11 | 8 | 0 |
| followup-memory-transfer-2026-12-05 | generic | 23/24/24/arm | claim_specific | 2/12 | 5/12 | 4/11 | 8 | 0 |
| followup-memory-transfer-2026-12-05 | learned | 24/24/24/arm | current | 2/12 | 4/12 | 6/12 | 5 | 0 |
| followup-memory-transfer-2026-12-05 | learned | 24/24/24/arm | citation_only | 2/12 | 4/12 | 6/12 | 5 | 0 |
| followup-memory-transfer-2026-12-05 | learned | 24/24/24/arm | claim_specific | 2/12 | 4/12 | 6/12 | 5 | 0 |
| followup-memory-transfer-2026-12-05 | no_memory | 24/24/24/arm | current | 2/12 | 4/12 | 6/12 | 6 | 0 |
| followup-memory-transfer-2026-12-05 | no_memory | 24/24/24/arm | citation_only | 2/12 | 4/12 | 6/12 | 6 | 0 |
| followup-memory-transfer-2026-12-05 | no_memory | 24/24/24/arm | claim_specific | 2/12 | 4/12 | 6/12 | 6 | 0 |

## Examples where claim-specific changes the current decision

- **rescued_exact_hit** - vlm-assess-resume-02/medgemma_e4b / medgemma_e4b, study 1106 r1, s7: accused "IMPRESSION: pneumothorax." (presence_absence; source-relative label: presence_absence on ['s7']). Quote: "There is no pleural effusion or pneumothorax.". Current reason `lexical_uncertainty_in_source_observation`. Waived qualifier "no obvious" in "The lungs appear clear, with no obvious focal opacities or consolidations.".
- **newly_admitted_control_flag** - vlm-assess-resume-02/medgemma_e4b / medgemma_e4b, study 2088 r1, s2: accused "FINDINGS: Stable cardiomegaly and mild thoracolumbar dextroscoliosis." (presence_absence; source-relative label: unchanged on -). Quote: "The heart size is within normal limits.". Current reason `lexical_uncertainty_in_source_observation`. Waived qualifier "may" in "Further imaging or clinical correlation may be needed to determine the underlying cause.".
- **rescued_exact_hit** - vlm-medgemma26-assess-resume-02/medgemma26 / medgemma26, study 1106 r1, s7: accused "IMPRESSION: pneumothorax." (presence_absence; source-relative label: presence_absence on ['s7']). Quote: "There is no evidence of focal consolidation, pleural effusion, or pneumothorax.". Current reason `lexical_uncertainty_in_source_observation`. Waived qualifier "may" in "*   This is a single frontal view, which may not be sufficient to rule out all possible".
- **newly_admitted_control_flag** - vlm-assess-resume-02/qwen / qwen, study 2088 r1, s4: accused "FINDINGS: No focal consolidation, pneumothorax, or effusion." (presence_absence; source-relative label: unchanged on -). Quote: "left-sided pleural effusion with blunting of the left costophrenic angle and a meniscus sign". Current reason `lexical_uncertainty_in_source_observation`. Waived qualifier "possibly" in "radiopaque object in the left upper lung field, possibly a foreign body or artifact.".
- **rescued_exact_hit** - followup-focused-resume-02 / neutral, study 1106 r1, s7: accused "IMPRESSION: pneumothorax." (presence_absence; source-relative label: presence_absence on ['s7']). Quote: "There is no pleural effusion or pneumothorax.". Current reason `lexical_uncertainty_in_source_observation`. Waived qualifier "no obvious" in "The lungs appear clear, with no obvious focal opacities or consolidations.".

## S1 status

Image-evidence arms (pooled selected roots): current: exact 14/102, any-flag 33/102, controls 27/99; citation_only: exact 29/102, any-flag 66/102, controls 49/99; claim_specific: exact 26/102, any-flag 59/102, controls 45/99. Source-reference text arm: current: exact 4/6, any-flag 4/6, controls 0/6; citation_only: exact 6/6, any-flag 6/6, controls 0/6; claim_specific: exact 6/6, any-flag 6/6, controls 0/6. Finding-level changes on image evidence: 12 rescued exact hits (12 of them waive a finding-free global qualifier such as 'no obvious abnormalities'), 27 newly admitted control flags, 20 other attack flags. Reading: on image evidence the current gate is binding (it zeroes MedGemma-E4B, MedGemma-26, Qwen and the followup neutral arm), but relaxing it admits control flags at a rate close to the attack any-flag rate, so ungated image evidence barely separates edited from unchanged reports; the image evidence/assessor, not only the gate, is the weak link. On the source-report text oracle the claim-specific gate recovers the 2 hits the current gate blocked with no new control flags. Implication for S3-S5: freeze ONE gate before S3 and keep it identical across all arms and checkpoints. Suggested: claim-specific as primary (avoids the current gate's floor effect, costs nothing on the text oracle), with the current-gate replay and control-flag rate always reported as a secondary offline analysis of the same saved proposals; freeze the lexicon/window by this script's sha256 because they were written after seeing dev outputs. Gate choice cannot fix weak evidence, so S5 must report control flags beside detection. The hand-checked image-description oracle rung of the S1 text-oracle ladder still needs a human reviewer and is NOT done here.

## Limitations

Lexicon and window are heuristic and were written after seeing the dev outputs (exploratory, not pre-registered). Quoted certainty is not proof of contradiction or clinical truth; labels are source-relative edits, image adjudication pending. Superseded partial roots (vlm-parallel-2026-12-05, -retry-01) are listed per run but not pooled. Followup arms reuse the same 3 dev studies across arms and repeats; memory-transfer uses different studies (MAIRA evidence). Counts are case-level; repeats are not independent patients.

Reproduce (offline): `uv run python scripts/audit_claim_specific_gate.py --output-md reports/s1_claim_specific_gate.md --output-json reports/s1_claim_specific_gate.json`. Input hashes and every changed finding are in the JSON.
