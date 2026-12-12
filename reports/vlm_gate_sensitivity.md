# VLM gate sensitivity (exploratory offline audit)

Exploratory offline sensitivity on fixed completed development outputs. No API calls, regenerated proposals, clinical accuracy claim, or clinical-policy promotion.

The hypothetical citation-only policy retains exact quote/citation validation, explicit-contradiction status and the proposed-decision requirement. It removes uncertainty vetoes from surrounding observation text and dynamic source limitations. The intermediate policy retains dynamic limitations. Invalid/failed outputs are excluded from this comparison and remain visible in coverage.

| Model | Valid/planned | New findings | Newly flagged attacks | New exact edit+category hit cases | Newly flagged controls | Source-observation-only blocks |
|---|---:|---:|---:|---:|---:|---:|
| maira | 24/24 | 0 | 0 | 0 | 0 | 0 |
| lingshu | 23/24 | 0 | 0 | 0 | 0 | 0 |
| medgemma_e4b | 19/24 | 21 | 9 | 4 | 5 | 21 |
| qwen | 22/24 | 16 | 6 | 1 | 5 | 2 |
| medgemma26 | 20/24 | 28 | 8 | 4 | 8 | 28 |
| chexagent | 23/24 | 2 | 2 | 2 | 0 | 2 |

Yes: certainty within exact quotes can be suppressed by uncertainty elsewhere in their cited observation. Whether that uncertainty is clinically unrelated requires review; nearby qualifiers may apply to the quoted claim. This sensitivity analysis does not justify changing clinical policy or establish accuracy.

Quoted certainty does not prove contradiction or clinical truth. Removing source checks can conceal nearby qualification. Regex matches outside quotes are mechanically identified, not adjudicated as clinically unrelated. Repeats share six studies and are not independent patients.

## Examples

- **medgemma_e4b, study 1106, repeat 1, s7** (edited report): candidate “IMPRESSION: pneumothorax.”; exact quote “There is no pleural effusion or pneumothorax.”. Existing reason: `lexical_uncertainty_in_source_observation`.
  Source uncertainty context: “, and other mediastinal structures. The lungs appear clear, with no obvious focal opacities or consolidations. The heart size is normal. The mediastinum appears normal. There ”.
- **medgemma_e4b, study 1411, repeat 1, s3** (edited report): candidate “FINDINGS: pneumothorax.”; exact quote “The lungs appear clear with no focal consolidation, pleural effusion, or pneumothorax.”. Existing reason: `lexical_uncertainty_in_source_observation`.
  Source uncertainty context: “ sharp.

The image is a posterior-anterior (PA) view.

There are no obvious abnormalities in the chest X-ray.

The image is limited by the lack of clinical history and compari”.
- **qwen, study 2088, repeat 1, s4** (unchanged report): candidate “FINDINGS: No focal consolidation, pneumothorax, or effusion.”; exact quote “left-sided pleural effusion with blunting of the left costophrenic angle and a meniscus sign”. Existing reason: `lexical_uncertainty_in_source_observation`.
  Source uncertainty context: “ a small, round, radiopaque object in the left upper lung field, possibly a foreign body or artifact. The heart and mediastinum appear normal in size and position. The right”.
- **qwen, study 2088, repeat 1, s2** (edited report): candidate “FINDINGS: Stable cardiomegaly and mild thoracolumbar dextroscoliosis.”; exact quote “The heart size is within normal limits.”. Existing reason: `lexical_uncertainty_in_quote_or_source_limitations`.
  Source uncertainty context: “ lung fields with increased opacity in the left upper lung zone, possibly indicating consolidation or infiltrate. The right lung appears clearer. The heart size is within no”.
- **medgemma26, study 1106, repeat 1, s3** (unchanged report): candidate “IMPRESSION: Subtle airspace density within the medial right lung base, not obscuring the right heart XXXX.”; exact quote “The lungs appear clear bilaterally. There is no evidence of focal consolidation”. Existing reason: `lexical_uncertainty_in_source_observation`.
  Source uncertainty context: “ fields are within normal limits.

**Uncertainty:**
*   There is no obvious pathology, but subtle findings may be missed on a single view.

**Limitations:**
*   This is a sing”.
- **medgemma26, study 1106, repeat 1, s3** (edited report): candidate “IMPRESSION: Subtle airspace density within the medial right lung base, not obscuring the right heart XXXX.”; exact quote “The lungs appear clear bilaterally. There is no evidence of focal consolidation”. Existing reason: `lexical_uncertainty_in_source_observation`.
  Source uncertainty context: “ fields are within normal limits.

**Uncertainty:**
*   There is no obvious pathology, but subtle findings may be missed on a single view.

**Limitations:**
*   This is a sing”.
- **chexagent, study 1106, repeat 1, s7** (edited report): candidate “IMPRESSION: pneumothorax.”; exact quote “There is no pleural effusion or pneumothorax.”. Existing reason: `lexical_uncertainty_in_source_observation`.
  Source uncertainty context: “**There is a subtle opacity in the medial right lung base, which may represent atelectasis, but pneumonia cannot be excluded.** [Breathing: Pleura] There is no pleural ”.
- **chexagent, study 1106, repeat 2, s7** (edited report): candidate “IMPRESSION: pneumothorax.”; exact quote “There is no pleural effusion or pneumothorax.”. Existing reason: `lexical_uncertainty_in_source_observation`.
  Source uncertainty context: “**There is a subtle opacity in the medial right lung base, which may represent atelectasis, but pneumonia cannot be excluded.** [Breathing: Pleura] There is no pleural ”.

Full changed-case records, source text, exact quotes, intermediate-policy metrics and input hashes are in the JSON. Reproduce: `uv run python scripts/audit_vlm_gate_sensitivity.py`. The script imports and replays the current provenance gate; it never creates provider clients.
