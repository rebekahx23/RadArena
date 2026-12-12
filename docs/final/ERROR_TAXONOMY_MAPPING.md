# Error taxonomy mapping and severity weights (Q8)

Offline. Maps the attack bank v3 edit families (`data/processed/attack_bank_v3.jsonl`, built by
`scripts/build_attack_bank_v3.py`) onto published radiology report error taxonomies, and sets one
severity weight per family for `scripts/severity_weighted_score.py`.

## Sources

| Source | Read | Taxonomy location |
|---|---|---|
| ReXErr: Rao et al. 2024, arXiv:2409.10829 | Full text (arXiv HTML) | Table 1 (§2.1), definitions in Table 2 (§2.3), label list in Appendix D |
| CRIMSON: Baharoon et al. 2026, arXiv:2603.06183 | Full text (arXiv HTML) | Severity levels §3.1 (Eq. 1), error categories and attribute weights §3.2, score §3.3 |
| CorBenchX: Zou et al. 2025, arXiv:2505.12057 | Full text (arXiv HTML) | Table 1 (§3) |

All three were read from the arXiv HTML full text through an automated fetch-and-extract step.
The category names below are the papers' own. Check table numbers against the PDFs before citing.

What each taxonomy says about severity:
- **ReXErr** has no notion of clinical significance. "Change Severity" is an error type (a grading
  term is changed), and the only quality check is plausibility: a clinician rated 83/100 sampled
  pairs plausible.
- **CRIMSON** weights every abnormal finding by clinical significance: urgent = 1.0, actionable
  but not urgent = 0.5, not actionable and not urgent = 0.25, expected or benign = 0.0. A false
  finding costs the weight of the hallucinated finding. A missing finding costs the weight of the
  reference finding. An attribute error on a matched finding costs 0.5 if significant and 0 if
  negligible. CRIMSON counts a wrong side as significant, and counts a severity or extent change
  as significant when it changes urgency (its example is small vs large; small vs tiny is
  negligible). Tiers can depend on age and indication, for example aortic calcification at 75 vs
  at 25.
- **CorBenchX** has no severity levels. Its reward scores only whether the error type matches.

## Mapping

Case counts come from `data/processed/attack_bank_v3.jsonl`, grouped by the `split` and `family` fields.

| RadArena family | Edit in the bank | ReXErr category | CRIMSON category | CorBenchX type | Test | Train | Dev | Proposed weight |
|---|---|---|---|---|---|---|---|---|
| presence_absence | "No pneumothorax." / "No pleural effusion." → negation removed (finding inserted) | Content addition: **False Prediction** | **False finding** (costs the weight of the inserted finding) | Insertion | 13 (12 pneumothorax, 1 effusion) | 6 | 2 | **1.0** (urgent tier) |
| laterality | single left↔right swap on a positive finding | Context-dependent: **Change Location** (laterality is not its own category) | **Attribute error: anatomical location/laterality**, significant | Side Confusion | 6 | 5 | 1 | **0.5** |
| severity | single mild/moderate → severe, or severe → mild | Context-dependent: **Change Severity** | **Attribute error: severity/extent**, significant when urgency changes | none (would fall under "Other" or Insertion) | 2 | 7 | 1 | **0.5** |
| omission (held-out) | one positive, non-hedged finding sentence deleted | No omission category. Appendix D maps a deleted sentence to **False Negation**. | **Missing finding** (costs the weight of the reference finding) | Omission | 20 | 0 | 0 | **0.25** (mean tier of the omitted findings) |
| control | unchanged | none | none | none | 20 | 15 | 3 | not weighted (false-flag rate reported separately) |

Total: 101 cases, of which 61 are test cases (41 attacks and 20 controls).

### How each weight was set

- **presence_absence = 1.0.** CRIMSON charges a false finding the significance of the hallucinated
  finding. Twelve of the 13 test edits insert "pneumothorax". The paper's urgent example is tension
  pneumothorax. An unqualified new pneumothorax would trigger urgent communication, so this
  assumes the urgent tier. The one effusion edit is actionable (0.5), which gives a family mean of
  12.5/13 ≈ 0.96, rounded to 1.0. If you instead treat a non-tension pneumothorax as actionable,
  use 0.5. The script's `--weights '{"presence_absence": 0.5}'` covers this.
- **laterality = 0.5.** CRIMSON's weight for a significant attribute error, and the paper names
  wrong laterality as significant.
- **severity = 0.5.** Every edit jumps to or from "severe" (for example mild → severe blunting,
  mild → severe bibasilar opacities). That jump changes urgency, so it is a significant
  severity/extent attribute error (0.5). One of the two test edits is in a hedged sentence ("may
  reflect ... effusions").
- **omission = 0.25.** CRIMSON weights a missing finding by the finding's own tier. Provisional
  tiers for the 20 omitted test sentences:

  | Tier (weight) | n | Omitted findings |
  |---|---|---|
  | Actionable (0.5) | 5 | atelectasis with small left effusion; atelectasis or infiltrate near the right hilum; right lung consolidation; mild cardiomegaly with aortic ectasia; diffuse interstitial opacities with B lines |
  | Not actionable (0.25) | 9 | old rib deformities; subsegmental atelectasis; hyperexpanded lungs (×2); hyperlucent lungs; cholecystectomy clips; enteric catheter (a support device in CRIMSON's examples); minimal streaky atelectasis; low lung volumes |
  | Expected/benign (0.0) | 6 | granuloma; tortuous and/or calcified aorta (×4); thoracic spine degenerative change |
  | Urgent (1.0) | 0 | none |

  The mean is 4.75/20 = 0.24, rounded to 0.25. Under a binary "clinically significant" reading
  (actionable or above), 5/20 = 0.25, so the two readings agree. These tiers are my provisional
  reading of CRIMSON's examples and have not been adjudicated. IU X-ray has no patient age, so
  CRIMSON's age-dependent rule (for example aortic calcification) cannot be applied. Benign is the
  assumed default.

The weights are family-level because the S5 analyzer aggregates by family. The ordering
presence_absence > laterality = severity > omission is more robust than the exact numbers.

## Coverage gaps (taxonomy categories the bank does not test)

**ReXErr (12 categories):**
- Add Medical Device, Change Name of Device and Change Position of Device: there are no device edits.
- Change Measurement: no measurements are edited.
- False Negation in its explicit form, where a present finding is rewritten as "No X". Our
  presence_absence only goes from absent to present, and omission deletes the sentence instead of
  negating it.
- Linguistic errors: Add Repetitions, Add Contradictions, Change to Homophone, Add Typo.
- The location coverage is laterality only. Lobe and zone changes ("Change Location" within one
  side) are not tested.

**CRIMSON:**
- Attribute errors not tested: morphological descriptors, quantitative measurements, certainty
  level, diagnostic under- and overinterpretation, and temporal/comparison descriptors. The seed
  attacker skips sentences that mention prior, interval, stable and similar terms.
- False findings cover only two concepts (pneumothorax and effusion). No inserted finding is
  actionable at a lower tier or benign, so false findings cannot be compared across tiers.
- Missing findings include no urgent-tier omission, and 6 of the 20 are benign. Under CRIMSON
  those six would cost 0, yet the bank counts them as full errors.
- Within-lobe positional changes, which CRIMSON calls negligible, are not included. So the bank has
  no negligible-attribute controls that test whether Blue over-flags trivial changes.

**CorBenchX:** Spelling Error and Other (units, punctuation) are untested, and Insertion is covered
only by the narrow presence_absence edits.

**General caveats:**
- Labels are relative to the source report, are lexical and are clinically unadjudicated.
- The severity family has only 2 test cases, so its rate, weighted or not, is mostly noise.
- RadArena scores image-grounded detection without the source report. All three papers score
  error detection or report quality against a reference report, so the mapping is between error
  types only. The metrics are not comparable.

## Usage

```
uv run --frozen python scripts/severity_weighted_score.py <s5_analysis.json> \
    [--weights '{"presence_absence": 0.5}'] [--output-json out.json] [--output-md out.md]
```

The script reads `arms[arm]["family:<f>"][kind]["detection"]` from the `analyze_heldout_eval.py`
output, for kind in accepted, current_gate and proposed. It reports:
- the case-weighted detection rate, Σ w·k / Σ w·n, which is the primary number;
- a macro-weighted rate, in which each family counts once;
- the unweighted rate over the same families;
- the control false-flag rate, passed through unchanged.

Tests: `tests/test_severity_weighted_score.py`.
