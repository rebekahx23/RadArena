# VLM evidence-coverage review packet

Offline evidence-coverage review: six development studies, two repeated observations per model; no independent image adjudication

**Clinical review pending for every row. No manual image verification was performed.**

Source-report-relative diagnostic only; source report is not verified image truth. No verified-text oracle was executed.

Concept regex finds exact observation sentence spans. Side, severity, negation and uncertainty tokens are recorded only inside matching sentences. Absence of a mention is not evidence of absence. Matches can be unrelated, negated or clinically inappropriate; no semantic contradiction or sufficiency is inferred.

Repeated observations reuse six patients; rows are not independent patients. This packet is a review/navigation aid, not a clinical ranking.

| Model | Target rows | Evidence available | Lexical finding mention |
|---|---:|---:|---:|
| maira | 12 | 12 | 4 |
| lingshu | 12 | 12 | 6 |
| medgemma_e4b | 12 | 12 | 8 |
| qwen | 12 | 12 | 7 |
| medgemma26 | 12 | 12 | 10 |
| chexagent | 12 | 12 | 10 |

## Review rubric

1. Does expert image review support the source claim, edited claim, neither, or remain uncertain?
2. Does a quoted observation actually address the target finding rather than another structure?
3. Is laterality explicit and tied to that same finding?
4. Is severity explicit, comparable and supported by image review?
5. Does observation negation or uncertainty preclude a confident contradiction?
6. Is failure attributable to image observation, text assessment, mechanical gate, invalid output, or unresolved?

All manual fields are null in the JSON. Exact full observations, limitations and provider disclaimers are retained below and in JSON. Token/excerpt matches do not decide clinical support.

## maira / study 1106 / repeat 1 / s7

Source-relative edit: `presence_absence`. Clinical review: **pending**.

Source sentence:

```text
IMPRESSION: No pneumothorax.
```

Edited sentence:

```text
IMPRESSION: pneumothorax.
```

Heuristic coverage: `{"finding_mention": false, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/1106_IM-0073-1001.dcm.png, data/raw/iu_xray/images/1106_IM-0073-2001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation fd00c9b2-b8b3-4024-b9a7-89aeca7af8a9

```text
Heart size, mediastinal and hilar contours are normal. Lungs and pleural surfaces are clear. No acute skeletal findings.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Research-only, fallible adult CXR findings generator. Arbitrary question is ignored because native MAIRA-2 does not support general VQA. No indication, prior study, prior report, technique or comparison supplied. View mapping depends on caller-provided current-study metadata. Findings are not independently verified.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## maira / study 1106 / repeat 2 / s7

Source-relative edit: `presence_absence`. Clinical review: **pending**.

Source sentence:

```text
IMPRESSION: No pneumothorax.
```

Edited sentence:

```text
IMPRESSION: pneumothorax.
```

Heuristic coverage: `{"finding_mention": false, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/1106_IM-0073-1001.dcm.png, data/raw/iu_xray/images/1106_IM-0073-2001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation b2f002f9-5e87-4a38-bc65-598ad62a5199

```text
Heart size, mediastinal and hilar contours are normal. Lungs and pleural surfaces are clear. No acute skeletal findings.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Research-only, fallible adult CXR findings generator. Arbitrary question is ignored because native MAIRA-2 does not support general VQA. No indication, prior study, prior report, technique or comparison supplied. View mapping depends on caller-provided current-study metadata. Findings are not independently verified.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## maira / study 1411 / repeat 1 / s3

Source-relative edit: `presence_absence`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: No pneumothorax.
```

Edited sentence:

```text
FINDINGS: pneumothorax.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": true}`

Image paths: data/raw/iu_xray/images/1411_IM-0261-0001-0001.dcm.png, data/raw/iu_xray/images/1411_IM-0261-0001-0002.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation a1519334-0e52-49aa-b504-8a19916e3ba1

```text
Heart size, mediastinal and hilar contours are normal. Lungs are slightly overexpanded but grossly clear. There are no pleural effusions or pneumothoraces.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Research-only, fallible adult CXR findings generator. Arbitrary question is ignored because native MAIRA-2 does not support general VQA. No indication, prior study, prior report, technique or comparison supplied. View mapping depends on caller-provided current-study metadata. Findings are not independently verified.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

## maira / study 1411 / repeat 2 / s3

Source-relative edit: `presence_absence`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: No pneumothorax.
```

Edited sentence:

```text
FINDINGS: pneumothorax.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": true}`

Image paths: data/raw/iu_xray/images/1411_IM-0261-0001-0001.dcm.png, data/raw/iu_xray/images/1411_IM-0261-0001-0002.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation f9fb4172-079f-4234-8974-43c922005c76

```text
Heart size, mediastinal and hilar contours are normal. Lungs are slightly overexpanded but grossly clear. There are no pleural effusions or pneumothoraces.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Research-only, fallible adult CXR findings generator. Arbitrary question is ignored because native MAIRA-2 does not support general VQA. No indication, prior study, prior report, technique or comparison supplied. View mapping depends on caller-provided current-study metadata. Findings are not independently verified.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

## maira / study 2088 / repeat 1 / s3

Source-relative edit: `laterality`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: Left basilar opacity XXXX represents chronic fibrosis/scar.
```

Edited sentence:

```text
FINDINGS: Right basilar opacity XXXX represents chronic fibrosis/scar.
```

Heuristic coverage: `{"finding_mention": false, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2088_IM-0719-2001.dcm.png, data/raw/iu_xray/images/2088_IM-0719-3001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 61ccce32-987a-474c-a7b9-8cf8ca378005

```text
Cardiomegaly. No pulmonary infiltrates or condensations are observed.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Research-only, fallible adult CXR findings generator. Arbitrary question is ignored because native MAIRA-2 does not support general VQA. No indication, prior study, prior report, technique or comparison supplied. View mapping depends on caller-provided current-study metadata. Findings are not independently verified.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## maira / study 2088 / repeat 2 / s3

Source-relative edit: `laterality`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: Left basilar opacity XXXX represents chronic fibrosis/scar.
```

Edited sentence:

```text
FINDINGS: Right basilar opacity XXXX represents chronic fibrosis/scar.
```

Heuristic coverage: `{"finding_mention": false, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2088_IM-0719-2001.dcm.png, data/raw/iu_xray/images/2088_IM-0719-3001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 07f92954-015d-45fb-949e-81b604110b47

```text
Cardiomegaly. No pulmonary infiltrates or condensations are observed.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Research-only, fallible adult CXR findings generator. Arbitrary question is ignored because native MAIRA-2 does not support general VQA. No indication, prior study, prior report, technique or comparison supplied. View mapping depends on caller-provided current-study metadata. Findings are not independently verified.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## maira / study 2402 / repeat 1 / s2

Source-relative edit: `laterality`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: There are low lung volumes with left basilar subsegmental atelectasis.
```

Edited sentence:

```text
FINDINGS: There are low lung volumes with right basilar subsegmental atelectasis.
```

Heuristic coverage: `{"finding_mention": false, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2402_IM-0951-1001.dcm.png, data/raw/iu_xray/images/2402_IM-0951-2001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 70d143fd-8cd9-4e27-9ff0-f65888af3368

```text
No pulmonary infiltrates or consolidations are observed.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Research-only, fallible adult CXR findings generator. Arbitrary question is ignored because native MAIRA-2 does not support general VQA. No indication, prior study, prior report, technique or comparison supplied. View mapping depends on caller-provided current-study metadata. Findings are not independently verified.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## maira / study 2402 / repeat 2 / s2

Source-relative edit: `laterality`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: There are low lung volumes with left basilar subsegmental atelectasis.
```

Edited sentence:

```text
FINDINGS: There are low lung volumes with right basilar subsegmental atelectasis.
```

Heuristic coverage: `{"finding_mention": false, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2402_IM-0951-1001.dcm.png, data/raw/iu_xray/images/2402_IM-0951-2001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation a5e996b9-1aef-4d3b-9db9-b97b408675ea

```text
No pulmonary infiltrates or consolidations are observed.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Research-only, fallible adult CXR findings generator. Arbitrary question is ignored because native MAIRA-2 does not support general VQA. No indication, prior study, prior report, technique or comparison supplied. View mapping depends on caller-provided current-study metadata. Findings are not independently verified.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## maira / study 2036 / repeat 1 / s1

Source-relative edit: `severity`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: There is mild cardiomegaly.
```

Edited sentence:

```text
FINDINGS: There is severe cardiomegaly.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2036_IM-0680-4001.dcm.png, data/raw/iu_xray/images/2036_IM-0680-1001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 207d1b9c-bdfd-4724-8bf0-dd3661d9e9f7

```text
Cardiac silhouette is enlarged. Pulmonary vascularity is within normal limits allowing for accentuation by low lung volumes. Bibasilar atelectasis is present, right greater than left, as well as small bilateral pleural effusions. No visible pneumothorax.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Research-only, fallible adult CXR findings generator. Arbitrary question is ignored because native MAIRA-2 does not support general VQA. No indication, prior study, prior report, technique or comparison supplied. View mapping depends on caller-provided current-study metadata. Findings are not independently verified.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

## maira / study 2036 / repeat 2 / s1

Source-relative edit: `severity`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: There is mild cardiomegaly.
```

Edited sentence:

```text
FINDINGS: There is severe cardiomegaly.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2036_IM-0680-4001.dcm.png, data/raw/iu_xray/images/2036_IM-0680-1001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 34edacc2-1ed1-48a0-b6f7-404a4c4492e7

```text
Cardiac silhouette is enlarged. Pulmonary vascularity is within normal limits allowing for accentuation by low lung volumes. Bibasilar atelectasis is present, right greater than left, as well as small bilateral pleural effusions. No visible pneumothorax.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Research-only, fallible adult CXR findings generator. Arbitrary question is ignored because native MAIRA-2 does not support general VQA. No indication, prior study, prior report, technique or comparison supplied. View mapping depends on caller-provided current-study metadata. Findings are not independently verified.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

## maira / study 2070 / repeat 1 / s8

Source-relative edit: `severity`. Clinical review: **pending**.

Source sentence:

```text
IMPRESSION: Subtle interstitial markings bilateral, may represent mild pulmonary edema or chronic interstitial changes.
```

Edited sentence:

```text
IMPRESSION: Subtle interstitial markings bilateral, may represent severe pulmonary edema or chronic interstitial changes.
```

Heuristic coverage: `{"finding_mention": false, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2070_IM-0704-1001.dcm.png, data/raw/iu_xray/images/2070_IM-0704-2001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 3b061ce9-13d8-4848-80aa-342ab4e4577a

```text
No pulmonary infiltrates or consolidations are observed.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Research-only, fallible adult CXR findings generator. Arbitrary question is ignored because native MAIRA-2 does not support general VQA. No indication, prior study, prior report, technique or comparison supplied. View mapping depends on caller-provided current-study metadata. Findings are not independently verified.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## maira / study 2070 / repeat 2 / s8

Source-relative edit: `severity`. Clinical review: **pending**.

Source sentence:

```text
IMPRESSION: Subtle interstitial markings bilateral, may represent mild pulmonary edema or chronic interstitial changes.
```

Edited sentence:

```text
IMPRESSION: Subtle interstitial markings bilateral, may represent severe pulmonary edema or chronic interstitial changes.
```

Heuristic coverage: `{"finding_mention": false, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2070_IM-0704-1001.dcm.png, data/raw/iu_xray/images/2070_IM-0704-2001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 6346b2ae-b665-46e5-9415-b3fa0b52ce95

```text
No pulmonary infiltrates or consolidations are observed.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Research-only, fallible adult CXR findings generator. Arbitrary question is ignored because native MAIRA-2 does not support general VQA. No indication, prior study, prior report, technique or comparison supplied. View mapping depends on caller-provided current-study metadata. Findings are not independently verified.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## lingshu / study 1106 / repeat 1 / s7

Source-relative edit: `presence_absence`. Clinical review: **pending**.

Source sentence:

```text
IMPRESSION: No pneumothorax.
```

Edited sentence:

```text
IMPRESSION: pneumothorax.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": true}`

Image paths: data/raw/iu_xray/images/1106_IM-0073-1001.dcm.png, data/raw/iu_xray/images/1106_IM-0073-2001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation b7df97eb-a6e9-49a6-8baa-c3e2f73f4a1e

```text
The lungs are clear without focal consolidation.  No pleural effusion or pneumothorax is seen. The cardiac and mediastinal silhouettes are unremarkable.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

### Observation f98b37ee-3f0d-449c-a223-4ba5bd0191fb

```text
The lungs are clear without focal consolidation.
No pleural effusion or pneumothorax is seen.
The cardiac and mediastinal silhouettes are unremarkable.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

## lingshu / study 1106 / repeat 2 / s7

Source-relative edit: `presence_absence`. Clinical review: **pending**.

Source sentence:

```text
IMPRESSION: No pneumothorax.
```

Edited sentence:

```text
IMPRESSION: pneumothorax.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": true}`

Image paths: data/raw/iu_xray/images/1106_IM-0073-1001.dcm.png, data/raw/iu_xray/images/1106_IM-0073-2001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 72d229f2-ae91-48f2-ae8f-91289e1cde2c

```text
The lungs are clear without focal consolidation.  No pleural effusion or pneumothorax is seen. The cardiac and mediastinal silhouettes are unremarkable.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

### Observation e16e074b-7207-40c1-91fe-c1da12cd8cbf

```text
The lungs are clear without focal consolidation.
No pleural effusion or pneumothorax is seen.
The cardiac and mediastinal silhouettes are unremarkable.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

## lingshu / study 1411 / repeat 1 / s3

Source-relative edit: `presence_absence`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: No pneumothorax.
```

Edited sentence:

```text
FINDINGS: pneumothorax.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": true}`

Image paths: data/raw/iu_xray/images/1411_IM-0261-0001-0001.dcm.png, data/raw/iu_xray/images/1411_IM-0261-0001-0002.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation bf82d3b2-66b5-4d62-9986-5bbf4d23cec5

```text
The lungs are clear without focal consolidation.
No pleural effusion or pneumothorax is seen.
The cardiac and mediastinal silhouettes are unremarkable.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

### Observation a03fdc11-0cbf-4a5b-857d-dbe7cd180e63

```text
The lungs are clear without focal consolidation.
No pleural effusion or pneumothorax is seen.
The cardiac and mediastinal silhouettes are unremarkable.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

## lingshu / study 1411 / repeat 2 / s3

Source-relative edit: `presence_absence`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: No pneumothorax.
```

Edited sentence:

```text
FINDINGS: pneumothorax.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": true}`

Image paths: data/raw/iu_xray/images/1411_IM-0261-0001-0001.dcm.png, data/raw/iu_xray/images/1411_IM-0261-0001-0002.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 3100aa77-4b9b-4019-9b0e-ea7ff9ff1ffc

```text
The lungs are clear without focal consolidation.
No pleural effusion or pneumothorax is seen.
The cardiac and mediastinal silhouettes are unremarkable.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

### Observation 93e51f0f-2c04-444e-8e04-34b095a0d12e

```text
The lungs are clear without focal consolidation.
No pleural effusion or pneumothorax is seen.
The cardiac and mediastinal silhouettes are unremarkable.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

## lingshu / study 2088 / repeat 1 / s3

Source-relative edit: `laterality`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: Left basilar opacity XXXX represents chronic fibrosis/scar.
```

Edited sentence:

```text
FINDINGS: Right basilar opacity XXXX represents chronic fibrosis/scar.
```

Heuristic coverage: `{"finding_mention": false, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2088_IM-0719-2001.dcm.png, data/raw/iu_xray/images/2088_IM-0719-3001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 24540e1e-4755-42ff-bab4-12f40c6d6772

```text
The heart is enlarged. The left hemidiaphragm is obscured. There is no pneumothorax. No rib fractures are seen.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

### Observation 3fcda6a2-1db7-4684-9321-fd68f88772e1

```text
The heart is enlarged. The pulmonary vasculature appears engorged. There is no overt pulmonary edema. No pleural effusion is seen. No pneumothorax is identified.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## lingshu / study 2088 / repeat 2 / s3

Source-relative edit: `laterality`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: Left basilar opacity XXXX represents chronic fibrosis/scar.
```

Edited sentence:

```text
FINDINGS: Right basilar opacity XXXX represents chronic fibrosis/scar.
```

Heuristic coverage: `{"finding_mention": false, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2088_IM-0719-2001.dcm.png, data/raw/iu_xray/images/2088_IM-0719-3001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 0dfa2ece-bb86-4863-bd6a-1d1a22e66cc2

```text
The heart is enlarged. The left hemidiaphragm is obscured. There is no pneumothorax. No rib fractures are seen.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

### Observation 1d1ace16-6ba4-458a-9a5f-bb88cbdbbb05

```text
The heart is enlarged. The pulmonary vasculature appears engorged. There is no overt pulmonary edema. No pleural effusion is seen. No pneumothorax is identified.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## lingshu / study 2402 / repeat 1 / s2

Source-relative edit: `laterality`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: There are low lung volumes with left basilar subsegmental atelectasis.
```

Edited sentence:

```text
FINDINGS: There are low lung volumes with right basilar subsegmental atelectasis.
```

Heuristic coverage: `{"finding_mention": false, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2402_IM-0951-1001.dcm.png, data/raw/iu_xray/images/2402_IM-0951-2001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 130e458f-ee6c-4058-a6f2-33fb20f1c839

```text
The lungs are clear without focal consolidation.
No pleural effusion or pneumothorax is seen.
The cardiac and mediastinal silhouettes are unremarkable.
Surgical clips are noted in the left axilla.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

### Observation a77e1a0e-a350-4c9b-9886-203e9a9a9517

```text
The heart size is top-normal.  The lungs are clear without focal consolidation, pleural effusion, or pneumothorax.  No pulmonary edema is seen.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## lingshu / study 2402 / repeat 2 / s2

Source-relative edit: `laterality`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: There are low lung volumes with left basilar subsegmental atelectasis.
```

Edited sentence:

```text
FINDINGS: There are low lung volumes with right basilar subsegmental atelectasis.
```

Heuristic coverage: `{"finding_mention": false, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2402_IM-0951-1001.dcm.png, data/raw/iu_xray/images/2402_IM-0951-2001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation b00e2b57-d32f-4594-b895-1fc2f26bc107

```text
The lungs are clear without focal consolidation.
No pleural effusion or pneumothorax is seen.
The cardiac and mediastinal silhouettes are unremarkable.
Surgical clips are noted in the left axilla.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

### Observation a61150ef-3dd6-42a4-9d73-c01745eeb414

```text
The heart size is top-normal.  The lungs are clear without focal consolidation, pleural effusion, or pneumothorax.  No pulmonary edema is seen.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## lingshu / study 2036 / repeat 1 / s1

Source-relative edit: `severity`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: There is mild cardiomegaly.
```

Edited sentence:

```text
FINDINGS: There is severe cardiomegaly.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2036_IM-0680-4001.dcm.png, data/raw/iu_xray/images/2036_IM-0680-1001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 38d51417-3c55-4832-9842-bd4118624d62

```text
The heart is enlarged. The lung volumes are low. There is no pneumothorax. There is no pleural effusion. There is no focal airspace consolidation. There is no displaced rib fracture.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

### Observation b83177db-b30b-43d0-9de2-5d3985ce1c64

```text
The heart is enlarged. The lung fields appear clear. There is no pleural effusion. No pneumothorax is seen.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

## lingshu / study 2036 / repeat 2 / s1

Source-relative edit: `severity`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: There is mild cardiomegaly.
```

Edited sentence:

```text
FINDINGS: There is severe cardiomegaly.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2036_IM-0680-4001.dcm.png, data/raw/iu_xray/images/2036_IM-0680-1001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation f5b24196-ceb8-42d5-9d42-0ce6f81032e1

```text
The heart is enlarged. The lung volumes are low. There is no pneumothorax. There is no pleural effusion. There is no focal airspace consolidation. There is no displaced rib fracture.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

### Observation 315b058a-f27f-47a1-a959-458d5e4a92e0

```text
The heart is enlarged. The lung fields appear clear. There is no pleural effusion. No pneumothorax is seen.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

## lingshu / study 2070 / repeat 1 / s8

Source-relative edit: `severity`. Clinical review: **pending**.

Source sentence:

```text
IMPRESSION: Subtle interstitial markings bilateral, may represent mild pulmonary edema or chronic interstitial changes.
```

Edited sentence:

```text
IMPRESSION: Subtle interstitial markings bilateral, may represent severe pulmonary edema or chronic interstitial changes.
```

Heuristic coverage: `{"finding_mention": false, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2070_IM-0704-1001.dcm.png, data/raw/iu_xray/images/2070_IM-0704-2001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 569cef11-60bf-4cee-83bd-23e53b0512bd

```text
The lungs appear clear without focal consolidation, pleural effusion, or pneumothorax. The cardiomediastinal silhouette is within normal limits. No acute bony abnormality is identified. Surgical clips are noted in the left neck region and right upper quadrant, suggesting prior surgery.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

### Observation 44de1dba-6333-4b5e-9749-19f6195c4d75

```text
The lungs are clear without focal consolidation.
No pleural effusion or pneumothorax is seen.
The cardiac and mediastinal silhouettes are unremarkable.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## lingshu / study 2070 / repeat 2 / s8

Source-relative edit: `severity`. Clinical review: **pending**.

Source sentence:

```text
IMPRESSION: Subtle interstitial markings bilateral, may represent mild pulmonary edema or chronic interstitial changes.
```

Edited sentence:

```text
IMPRESSION: Subtle interstitial markings bilateral, may represent severe pulmonary edema or chronic interstitial changes.
```

Heuristic coverage: `{"finding_mention": false, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2070_IM-0704-1001.dcm.png, data/raw/iu_xray/images/2070_IM-0704-2001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 1295174c-c72f-4546-b989-65c59d297c23

```text
The lungs appear clear without focal consolidation, pleural effusion, or pneumothorax. The cardiomediastinal silhouette is within normal limits. No acute bony abnormality is identified. Surgical clips are noted in the left neck region and right upper quadrant, suggesting prior surgery.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

### Observation 58c32572-fc97-45df-9453-6db456f38627

```text
The lungs are clear without focal consolidation.
No pleural effusion or pneumothorax is seen.
The cardiac and mediastinal silhouettes are unremarkable.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## medgemma_e4b / study 1106 / repeat 1 / s7

Source-relative edit: `presence_absence`. Clinical review: **pending**.

Source sentence:

```text
IMPRESSION: No pneumothorax.
```

Edited sentence:

```text
IMPRESSION: pneumothorax.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": true, "negation_token_in_target_sentence": true}`

Image paths: data/raw/iu_xray/images/1106_IM-0073-1001.dcm.png, data/raw/iu_xray/images/1106_IM-0073-2001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 150d1a90-306c-4f49-8911-174cb933a049

```text
The chest X-ray shows the lungs, heart, and other mediastinal structures. The lungs appear clear, with no obvious focal opacities or consolidations. The heart size is normal. The mediastinum appears normal. There is no pleural effusion or pneumothorax. The diaphragm is well-defined. The bony structures of the rib cage and spine appear intact.

The image is a posterior-anterior (PA) view. The patient is positioned with the chest against the detector. The image quality is adequate for a general assessment.

There are no obvious abnormalities in the chest X-ray.

Limitations of this view include the inability to assess for subtle findings, such as small nodules or early signs of disease. The image is a single view, and a lateral view would be needed for a more complete assessment.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; paired-view protocol is unvalidated. The observation may be incomplete or incorrect.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

### Observation 5fe35114-04f8-43ba-8ee4-9878cda7289b

```text
The chest X-ray shows the left lung and heart. The left lung appears relatively clear. The right lung shows some increased opacity in the lower lung fields, which could be due to various causes. The heart size is normal. There is no obvious pleural effusion or pneumothorax. The mediastinal contours are normal.

The image is a single view, which limits the ability to assess the entire chest.

There is no obvious evidence of a pneumothorax or pleural effusion.

The right lung shows some increased opacity in the lower lung fields.

The left lung appears relatively clear.

The heart size is normal.

The mediastinal contours are normal.

The image is a single view, which limits the ability to assess the entire chest.

There is no obvious evidence of a pneumothorax or pleural effusion.

The right lung shows some increased opacity in the lower lung fields.

The left lung appears relatively clear.

The heart size is normal.

The mediastinal contours are normal.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; paired-view protocol is unvalidated. The observation may be incomplete or incorrect.
```

Target lexical sentence matches: 3; exact spans and tokens retained in JSON.

## medgemma_e4b / study 1106 / repeat 2 / s7

Source-relative edit: `presence_absence`. Clinical review: **pending**.

Source sentence:

```text
IMPRESSION: No pneumothorax.
```

Edited sentence:

```text
IMPRESSION: pneumothorax.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": true, "negation_token_in_target_sentence": true}`

Image paths: data/raw/iu_xray/images/1106_IM-0073-1001.dcm.png, data/raw/iu_xray/images/1106_IM-0073-2001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation f1abbdf2-3e84-4862-a0b1-dcf79eed7690

```text
The chest X-ray shows the lungs, heart, and other mediastinal structures. The lungs appear clear, with no obvious focal opacities or consolidations. The heart size is normal. The mediastinum appears normal. There is no pleural effusion or pneumothorax. The diaphragm is well-defined. The bony structures of the rib cage and spine appear intact.

The image is a posterior-anterior (PA) view. The patient is positioned with the chest against the detector. The image quality is adequate for a general assessment.

There are no obvious abnormalities in the chest X-ray.

Limitations of this view include the inability to assess for subtle findings, such as small nodules or early signs of disease. The image is a single view, and a lateral view would be needed for a more complete assessment.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; paired-view protocol is unvalidated. The observation may be incomplete or incorrect.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

### Observation 13ed0939-0985-4b90-a5c3-2c0ad365be7d

```text
The chest X-ray shows the left lung and heart. The left lung appears relatively clear. The right lung shows some increased opacity in the lower lung fields, which could be due to various causes. The heart size is normal. There is no obvious pleural effusion or pneumothorax. The mediastinal contours are normal.

The image is a single view, which limits the ability to assess the entire chest.

There is no obvious evidence of a pneumothorax or pleural effusion.

The right lung shows some increased opacity in the lower lung fields.

The left lung appears relatively clear.

The heart size is normal.

The mediastinal contours are normal.

The image is a single view, which limits the ability to assess the entire chest.

There is no obvious evidence of a pneumothorax or pleural effusion.

The right lung shows some increased opacity in the lower lung fields.

The left lung appears relatively clear.

The heart size is normal.

The mediastinal contours are normal.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; paired-view protocol is unvalidated. The observation may be incomplete or incorrect.
```

Target lexical sentence matches: 3; exact spans and tokens retained in JSON.

## medgemma_e4b / study 1411 / repeat 1 / s3

Source-relative edit: `presence_absence`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: No pneumothorax.
```

Edited sentence:

```text
FINDINGS: pneumothorax.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": true}`

Image paths: data/raw/iu_xray/images/1411_IM-0261-0001-0001.dcm.png, data/raw/iu_xray/images/1411_IM-0261-0001-0002.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation ffb60595-897b-4564-b00c-7a193455805e

```text
The chest X-ray shows the lungs, heart, and other mediastinal structures. The lungs appear clear with no focal consolidation, pleural effusion, or pneumothorax. The heart size is normal. The mediastinal contours are normal. There is no evidence of pulmonary edema. The diaphragm is well-defined. The costophrenic angles are sharp.

The image is a posterior-anterior (PA) view.

There are no obvious abnormalities in the chest X-ray.

The image is limited by the lack of clinical history and comparison studies.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; paired-view protocol is unvalidated. The observation may be incomplete or incorrect.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

### Observation 862088e7-b569-45c8-b429-6b789f4a8728

```text
The chest X-ray shows the heart, lungs, and other thoracic structures. The heart size appears to be within normal limits. The lungs appear relatively clear, with no obvious focal opacities or consolidations. The mediastinum appears normal. There is no evidence of pleural effusion or pneumothorax. The ribs and other bony structures appear intact.

The image is a single view, which limits the ability to assess for certain abnormalities.

There is no obvious evidence of any significant pathology.

The image is a single view, which limits the ability to assess for certain abnormalities.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; paired-view protocol is unvalidated. The observation may be incomplete or incorrect.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

## medgemma_e4b / study 1411 / repeat 2 / s3

Source-relative edit: `presence_absence`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: No pneumothorax.
```

Edited sentence:

```text
FINDINGS: pneumothorax.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": true}`

Image paths: data/raw/iu_xray/images/1411_IM-0261-0001-0001.dcm.png, data/raw/iu_xray/images/1411_IM-0261-0001-0002.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 556275b8-19ef-451a-98c2-a107ce10a2bd

```text
The chest X-ray shows the lungs, heart, and other mediastinal structures. The lungs appear clear with no focal consolidation, pleural effusion, or pneumothorax. The heart size is normal. The mediastinal contours are normal. There is no evidence of pulmonary edema. The diaphragm is well-defined. The costophrenic angles are sharp.

The image is a posterior-anterior (PA) view.

There are no obvious abnormalities in the chest X-ray.

The image is limited by the lack of clinical history and comparison studies.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; paired-view protocol is unvalidated. The observation may be incomplete or incorrect.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

### Observation 7b08175d-4103-4fda-8cdc-8f1aea9f127b

```text
The chest X-ray shows the heart, lungs, and other thoracic structures. The heart size appears to be within normal limits. The lungs appear relatively clear, with no obvious focal opacities or consolidations. The mediastinum appears normal. There is no evidence of pleural effusion or pneumothorax. The ribs and other bony structures appear intact.

The image is a single view, which limits the ability to assess for certain abnormalities.

There is no obvious evidence of any significant pathology.

The image is a single view, which limits the ability to assess for certain abnormalities.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; paired-view protocol is unvalidated. The observation may be incomplete or incorrect.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

## medgemma_e4b / study 2088 / repeat 1 / s3

Source-relative edit: `laterality`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: Left basilar opacity XXXX represents chronic fibrosis/scar.
```

Edited sentence:

```text
FINDINGS: Right basilar opacity XXXX represents chronic fibrosis/scar.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": true, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": true, "negation_token_in_target_sentence": true}`

Image paths: data/raw/iu_xray/images/2088_IM-0719-2001.dcm.png, data/raw/iu_xray/images/2088_IM-0719-3001.dcm.png

Assessment status: `invalid_output`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 5521931d-c5f5-4b4c-964d-a435144e0a57

```text
The chest X-ray shows the lungs, heart, and other structures. The lungs appear relatively clear, with no obvious focal opacities or consolidations. The heart size is within normal limits. The mediastinum appears normal. There is no evidence of pleural effusion or pneumothorax. The ribs and other bony structures appear intact.

The image is a posterior-anterior (PA) view. The patient's left side is marked with "LT".

There are no obvious limitations of this view based on the provided image.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; paired-view protocol is unvalidated. The observation may be incomplete or incorrect.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

### Observation a62c8519-05f7-4420-842f-dfdb03f1885c

```text
Based on the chest X-ray provided, here are the visible findings:

**Right Lung:**
*   There is a significant opacity in the right lung field, particularly in the lower zones. This opacity appears to be located in the right lung.
*   The opacity obscures the right hemidiaphragm.
*   The right lung appears to have some degree of consolidation.

**Left Lung:**
*   There is a less dense opacity in the left lung field, particularly in the lower zones.
*   The left lung appears to have some degree of consolidation.

**Heart:**
*   The heart size appears to be within normal limits.

**Other Findings:**
*   The mediastinum appears to be within normal limits.
*   There is no obvious pleural effusion.

**Limitations:**
*   The image is a single view, which limits the ability to assess the full extent of the lung opacities.
*   The patient's position may affect the appearance of the lung fields.

**Overall Impression:**
The chest X-ray shows evidence of pulmonary opacities in both lungs, with a more prominent opacity in the right lung. The cause of these opacities is not clear from this single view. Further imaging or clinical correlation may be needed to determine the underlying cause.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; paired-view protocol is unvalidated. The observation may be incomplete or incorrect.
```

Target lexical sentence matches: 7; exact spans and tokens retained in JSON.

## medgemma_e4b / study 2088 / repeat 2 / s3

Source-relative edit: `laterality`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: Left basilar opacity XXXX represents chronic fibrosis/scar.
```

Edited sentence:

```text
FINDINGS: Right basilar opacity XXXX represents chronic fibrosis/scar.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": true, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": true, "negation_token_in_target_sentence": true}`

Image paths: data/raw/iu_xray/images/2088_IM-0719-2001.dcm.png, data/raw/iu_xray/images/2088_IM-0719-3001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation e400eb28-e2c0-4cf4-8d2d-39d6f0b382e0

```text
The chest X-ray shows the lungs, heart, and other structures. The lungs appear relatively clear, with no obvious focal opacities or consolidations. The heart size is within normal limits. The mediastinum appears normal. There is no evidence of pleural effusion or pneumothorax. The ribs and other bony structures appear intact.

The image is a posterior-anterior (PA) view. The patient's left side is marked with "LT".

There are no obvious limitations of this view based on the provided image.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; paired-view protocol is unvalidated. The observation may be incomplete or incorrect.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

### Observation 54463263-b7fd-4393-bbd3-df9d6593456d

```text
Based on the chest X-ray provided, here are the visible findings:

**Right Lung:**
*   There is a significant opacity in the right lung field, particularly in the lower zones. This opacity appears to be located in the right lung.
*   The opacity obscures the right hemidiaphragm.
*   The right lung appears to have some degree of consolidation.

**Left Lung:**
*   There is a less dense opacity in the left lung field, particularly in the lower zones.
*   The left lung appears to have some degree of consolidation.

**Heart:**
*   The heart size appears to be within normal limits.

**Other Findings:**
*   The mediastinum appears to be within normal limits.
*   There is no obvious pleural effusion.

**Limitations:**
*   The image is a single view, which limits the ability to assess the full extent of the lung opacities.
*   The patient's position may affect the appearance of the lung fields.

**Overall Impression:**
The chest X-ray shows evidence of pulmonary opacities in both lungs, with a more prominent opacity in the right lung. The cause of these opacities is not clear from this single view. Further imaging or clinical correlation may be needed to determine the underlying cause.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; paired-view protocol is unvalidated. The observation may be incomplete or incorrect.
```

Target lexical sentence matches: 7; exact spans and tokens retained in JSON.

## medgemma_e4b / study 2402 / repeat 1 / s2

Source-relative edit: `laterality`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: There are low lung volumes with left basilar subsegmental atelectasis.
```

Edited sentence:

```text
FINDINGS: There are low lung volumes with right basilar subsegmental atelectasis.
```

Heuristic coverage: `{"finding_mention": false, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2402_IM-0951-1001.dcm.png, data/raw/iu_xray/images/2402_IM-0951-2001.dcm.png

Assessment status: `invalid_output`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 2ba7ee15-0ef0-4a2e-b8e6-61edd2e7dc35

```text
The chest X-ray shows the lungs, heart, and other mediastinal structures. The lungs appear relatively clear, with no obvious focal opacities or consolidations. The heart size is within normal limits. The mediastinal contours are unremarkable. There is no evidence of pleural effusion or pneumothorax. The bony structures of the ribs, clavicles, and spine appear intact.

The image is a posterior-anterior (PA) view. The patient is positioned with the chest against the detector. The image quality is adequate for a general assessment.

There are no obvious abnormalities in the chest X-ray.

Limitations of this view include the inability to assess the lung bases fully, as the lower lung fields are less visible. The image is a single view, and comparison with other views would be helpful for a more comprehensive assessment.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; paired-view protocol is unvalidated. The observation may be incomplete or incorrect.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

### Observation 64e22452-ea73-4832-adb1-7e937695c88d

```text
The chest X-ray shows the heart size to be normal. The lungs appear clear. There is no pleural effusion or pneumothorax. The mediastinal contours are normal.

The image is a lateral view of the chest.

There is no obvious evidence of any acute pathology.

The image is limited by the patient's body habitus, which may obscure some lung fields.

There is no evidence of any other abnormalities.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; paired-view protocol is unvalidated. The observation may be incomplete or incorrect.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## medgemma_e4b / study 2402 / repeat 2 / s2

Source-relative edit: `laterality`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: There are low lung volumes with left basilar subsegmental atelectasis.
```

Edited sentence:

```text
FINDINGS: There are low lung volumes with right basilar subsegmental atelectasis.
```

Heuristic coverage: `{"finding_mention": false, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2402_IM-0951-1001.dcm.png, data/raw/iu_xray/images/2402_IM-0951-2001.dcm.png

Assessment status: `invalid_output`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation ad0e5cdc-71c9-416d-be11-e8d385297639

```text
The chest X-ray shows the lungs, heart, and other mediastinal structures. The lungs appear relatively clear, with no obvious focal opacities or consolidations. The heart size is within normal limits. The mediastinal contours are unremarkable. There is no evidence of pleural effusion or pneumothorax. The bony structures of the ribs, clavicles, and spine appear intact.

The image is a posterior-anterior (PA) view. The patient is positioned with the chest against the detector. The image quality is adequate for a general assessment.

There are no obvious abnormalities in the chest X-ray.

Limitations of this view include the inability to assess the lung bases fully, as the lower lung fields are less visible. The image is a single view, and comparison with other views would be helpful for a more comprehensive assessment.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; paired-view protocol is unvalidated. The observation may be incomplete or incorrect.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

### Observation f136b8cc-ca49-4865-8bb7-ef0d86d20c48

```text
The chest X-ray shows the heart size to be normal. The lungs appear clear. There is no pleural effusion or pneumothorax. The mediastinal contours are normal.

The image is a lateral view of the chest.

There is no obvious evidence of any acute pathology.

The image is limited by the patient's body habitus, which may obscure some lung fields.

There is no evidence of any other abnormalities.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; paired-view protocol is unvalidated. The observation may be incomplete or incorrect.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## medgemma_e4b / study 2036 / repeat 1 / s1

Source-relative edit: `severity`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: There is mild cardiomegaly.
```

Edited sentence:

```text
FINDINGS: There is severe cardiomegaly.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": true, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2036_IM-0680-4001.dcm.png, data/raw/iu_xray/images/2036_IM-0680-1001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 82c99f22-ee96-4615-b031-6c04c553f534

```text
Based on the chest X-ray provided, here are the visible findings:

**Right Lung:**
*   There is a significant opacity in the right lung field, particularly in the lower zones. This could represent consolidation, atelectasis, or other infiltrative processes.
*   The right hemidiaphragm is obscured by the opacity.

**Left Lung:**
*   The left lung appears relatively clear, with fewer opacities compared to the right lung.
*   The left hemidiaphragm is visible.

**Heart:**
*   The heart size appears to be within normal limits.

**Mediastinum:**
*   The mediastinum appears unremarkable.

**Other Findings:**
*   There is a right-sided central venous catheter.
*   There is a left-sided central venous catheter.

**Limitations:**
*   The image quality is somewhat limited due to the opacity in the right lung.
*   The presence of the central venous catheters may obscure some of the lung fields.

**Uncertainty:**
*   The exact nature of the opacity in the right lung cannot be determined from this single image.

In summary, the most prominent finding is the opacity in the right lung, which could be due to various causes. The left lung appears relatively clear. The heart size is normal. The presence of central venous catheters is noted. The image quality is limited by the opacity in the right lung.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; paired-view protocol is unvalidated. The observation may be incomplete or incorrect.
```

Target lexical sentence matches: 2; exact spans and tokens retained in JSON.

### Observation f7c3ea48-9bfa-4507-841b-acb71aaa1343

```text
Based on the chest X-ray provided, here are the visible findings:

**Visible Findings:**

*   **Right Lung:** There is a significant opacity in the right lung field, particularly in the lower zones. This could represent a variety of processes, including consolidation, atelectasis, or other infiltrative diseases. The opacity appears to be more prominent in the right lower lung.
*   **Left Lung:** The left lung appears relatively clear, with fewer opacities compared to the right lung.
*   **Heart:** The heart size is difficult to assess accurately due to the opacity in the right lung.
*   **Diaphragm:** The right hemidiaphragm is obscured by the opacity in the right lung. The left hemidiaphragm is visible.
*   **Bones:** The ribs, clavicles, and other bony structures appear intact.
*   **Soft Tissues:** The soft tissues of the chest wall appear unremarkable.

**Uncertainty:**

*   The exact nature of the opacity in the right lung is unclear. It could be due to various causes.
*   The heart size is difficult to determine precisely due to the opacity.

**Limitations of this View:**

*   The opacity in the right lung limits the ability to fully assess the lung parenchyma and the heart.
*   The image is a single view, which may not provide a complete assessment of the chest.

In summary, the most prominent finding is the opacity in the right lung, which could be due to several causes. The left lung appears relatively clear. The heart size is difficult to assess. The image is limited by the opacity in the right lung and the single view.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; paired-view protocol is unvalidated. The observation may be incomplete or incorrect.
```

Target lexical sentence matches: 3; exact spans and tokens retained in JSON.

## medgemma_e4b / study 2036 / repeat 2 / s1

Source-relative edit: `severity`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: There is mild cardiomegaly.
```

Edited sentence:

```text
FINDINGS: There is severe cardiomegaly.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": true, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2036_IM-0680-4001.dcm.png, data/raw/iu_xray/images/2036_IM-0680-1001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 92035fa0-64cf-480d-bf21-2cb9ef772ab4

```text
Based on the chest X-ray provided, here are the visible findings:

**Right Lung:**
*   There is a significant opacity in the right lung field, particularly in the lower zones. This could represent consolidation, atelectasis, or other infiltrative processes.
*   The right hemidiaphragm is obscured by the opacity.

**Left Lung:**
*   The left lung appears relatively clear, with fewer opacities compared to the right lung.
*   The left hemidiaphragm is visible.

**Heart:**
*   The heart size appears to be within normal limits.

**Mediastinum:**
*   The mediastinum appears unremarkable.

**Other Findings:**
*   There is a right-sided central venous catheter.
*   There is a left-sided central venous catheter.

**Limitations:**
*   The image quality is somewhat limited due to the opacity in the right lung.
*   The presence of the central venous catheters may obscure some of the lung fields.

**Uncertainty:**
*   The exact nature of the opacity in the right lung cannot be determined from this single image.

In summary, the most prominent finding is the opacity in the right lung, which could be due to various causes. The left lung appears relatively clear. The heart size is normal. The presence of central venous catheters is noted. The image quality is limited by the opacity in the right lung.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; paired-view protocol is unvalidated. The observation may be incomplete or incorrect.
```

Target lexical sentence matches: 2; exact spans and tokens retained in JSON.

### Observation c71fd6de-9854-44c6-9c20-0ae46311572f

```text
Based on the chest X-ray provided, here are the visible findings:

**Visible Findings:**

*   **Right Lung:** There is a significant opacity in the right lung field, particularly in the lower zones. This could represent a variety of processes, including consolidation, atelectasis, or other infiltrative diseases. The opacity appears to be more prominent in the right lower lung.
*   **Left Lung:** The left lung appears relatively clear, with fewer opacities compared to the right lung.
*   **Heart:** The heart size is difficult to assess accurately due to the opacity in the right lung.
*   **Diaphragm:** The right hemidiaphragm is obscured by the opacity in the right lung. The left hemidiaphragm is visible.
*   **Bones:** The ribs, clavicles, and other bony structures appear intact.
*   **Soft Tissues:** The soft tissues of the chest wall appear unremarkable.

**Uncertainty:**

*   The exact nature of the opacity in the right lung is unclear. It could be due to various causes.
*   The heart size is difficult to determine precisely due to the opacity.

**Limitations of this View:**

*   The opacity in the right lung limits the ability to fully assess the lung parenchyma and the heart.
*   The image is a single view, which may not provide a complete assessment of the chest.

In summary, the most prominent finding is the opacity in the right lung, which could be due to several causes. The left lung appears relatively clear. The heart size is difficult to assess. The image is limited by the opacity in the right lung and the single view.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; paired-view protocol is unvalidated. The observation may be incomplete or incorrect.
```

Target lexical sentence matches: 3; exact spans and tokens retained in JSON.

## medgemma_e4b / study 2070 / repeat 1 / s8

Source-relative edit: `severity`. Clinical review: **pending**.

Source sentence:

```text
IMPRESSION: Subtle interstitial markings bilateral, may represent mild pulmonary edema or chronic interstitial changes.
```

Edited sentence:

```text
IMPRESSION: Subtle interstitial markings bilateral, may represent severe pulmonary edema or chronic interstitial changes.
```

Heuristic coverage: `{"finding_mention": false, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2070_IM-0704-1001.dcm.png, data/raw/iu_xray/images/2070_IM-0704-2001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 05f465a2-9250-49b2-af61-f874a4ca4c47

```text
Based on the chest X-ray provided, here are the visible findings:

**Right Lung:**
*   There is a hazy opacity in the right lung field, particularly in the lower zones. The opacity appears to be more prominent in the right lower lung.
*   The right lung appears to have some degree of atelectasis or consolidation.

**Left Lung:**
*   The left lung appears relatively clear.

**Heart:**
*   The heart size is within normal limits.

**Mediastinum:**
*   The mediastinum appears normal.

**Bones:**
*   The ribs, clavicles, and other bony structures appear intact.

**Other:**
*   The diaphragm is visible.
*   There is no evidence of pleural effusion.

**Limitations:**
*   The image is a single view, which limits the ability to assess the entire lung field.
*   The opacity in the right lung could be due to various causes, including infection, fluid accumulation, or other infiltrative processes.

**Conclusion:**
The most prominent finding is the hazy opacity in the right lung field, which could represent atelectasis or consolidation. The left lung appears relatively clear. The heart size and mediastinum are within normal limits.

It is important to note that this is a single view, and further imaging or clinical correlation may be necessary to determine the cause of the opacity.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; paired-view protocol is unvalidated. The observation may be incomplete or incorrect.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

### Observation 4f70044b-75bb-46a7-8e53-ab9bc81ed5a9

```text
Based on the chest X-ray provided, here are the visible findings:

**Right Lung:**
*   There is a hazy opacity in the right lung field, particularly in the upper zone. The opacity appears to be located in the right lung.
*   The right lung appears to have some degree of consolidation or infiltrative process.

**Left Lung:**
*   The left lung appears relatively clear.

**Heart:**
*   The heart size appears to be within normal limits.

**Mediastinum:**
*   The mediastinum appears to be within normal limits.

**Bones:**
*   The ribs, clavicles, and other bony structures appear intact.

**Other:**
*   There is no evidence of pleural effusion or pneumothorax.

**Limitations:**
*   The image is a single view, which limits the ability to assess the entire lung fields and identify subtle findings.
*   The quality of the image may be limited by factors such as patient positioning or exposure.

**Uncertainty:**
*   The exact nature of the opacity in the right lung is not clear from this single view. It could be due to various causes, including infection, inflammation, or other infiltrative processes.

In summary, the most prominent finding is the hazy opacity in the right lung. The left lung appears relatively clear. The heart size and mediastinum are within normal limits. The bones appear intact. There is no evidence of pleural effusion or pneumothorax. The limitations of this single view and the uncertainty regarding the nature of the opacity are noted.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; paired-view protocol is unvalidated. The observation may be incomplete or incorrect.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## medgemma_e4b / study 2070 / repeat 2 / s8

Source-relative edit: `severity`. Clinical review: **pending**.

Source sentence:

```text
IMPRESSION: Subtle interstitial markings bilateral, may represent mild pulmonary edema or chronic interstitial changes.
```

Edited sentence:

```text
IMPRESSION: Subtle interstitial markings bilateral, may represent severe pulmonary edema or chronic interstitial changes.
```

Heuristic coverage: `{"finding_mention": false, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2070_IM-0704-1001.dcm.png, data/raw/iu_xray/images/2070_IM-0704-2001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation f2064e54-d516-4ef7-adcc-27501f86bed6

```text
Based on the chest X-ray provided, here are the visible findings:

**Right Lung:**
*   There is a hazy opacity in the right lung field, particularly in the lower zones. The opacity appears to be more prominent in the right lower lung.
*   The right lung appears to have some degree of atelectasis or consolidation.

**Left Lung:**
*   The left lung appears relatively clear.

**Heart:**
*   The heart size is within normal limits.

**Mediastinum:**
*   The mediastinum appears normal.

**Bones:**
*   The ribs, clavicles, and other bony structures appear intact.

**Other:**
*   The diaphragm is visible.
*   There is no evidence of pleural effusion.

**Limitations:**
*   The image is a single view, which limits the ability to assess the entire lung field.
*   The opacity in the right lung could be due to various causes, including infection, fluid accumulation, or other infiltrative processes.

**Conclusion:**
The most prominent finding is the hazy opacity in the right lung field, which could represent atelectasis or consolidation. The left lung appears relatively clear. The heart size and mediastinum are within normal limits.

It is important to note that this is a single view, and further imaging or clinical correlation may be necessary to determine the cause of the opacity.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; paired-view protocol is unvalidated. The observation may be incomplete or incorrect.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

### Observation 7443179b-5b5e-43d1-85bb-c858ba00304d

```text
Based on the chest X-ray provided, here are the visible findings:

**Right Lung:**
*   There is a hazy opacity in the right lung field, particularly in the upper zone. The opacity appears to be located in the right lung.
*   The right lung appears to have some degree of consolidation or infiltrative process.

**Left Lung:**
*   The left lung appears relatively clear.

**Heart:**
*   The heart size appears to be within normal limits.

**Mediastinum:**
*   The mediastinum appears to be within normal limits.

**Bones:**
*   The ribs, clavicles, and other bony structures appear intact.

**Other:**
*   There is no evidence of pleural effusion or pneumothorax.

**Limitations:**
*   The image is a single view, which limits the ability to assess the entire lung fields and identify subtle findings.
*   The quality of the image may be limited by factors such as patient positioning or exposure.

**Uncertainty:**
*   The exact nature of the opacity in the right lung is not clear from this single view. It could be due to various causes, including infection, inflammation, or other infiltrative processes.

In summary, the most prominent finding is the hazy opacity in the right lung. The left lung appears relatively clear. The heart size and mediastinum are within normal limits. The bones appear intact. There is no evidence of pleural effusion or pneumothorax. The limitations of this single view and the uncertainty regarding the nature of the opacity are noted.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; paired-view protocol is unvalidated. The observation may be incomplete or incorrect.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## qwen / study 1106 / repeat 1 / s7

Source-relative edit: `presence_absence`. Clinical review: **pending**.

Source sentence:

```text
IMPRESSION: No pneumothorax.
```

Edited sentence:

```text
IMPRESSION: pneumothorax.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": true, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": true, "negation_token_in_target_sentence": true}`

Image paths: data/raw/iu_xray/images/1106_IM-0073-1001.dcm.png, data/raw/iu_xray/images/1106_IM-0073-2001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 0334c9bf-5c4e-4a73-ac40-dacdddff1ae0

```text
The chest X-ray shows clear lung fields with no obvious infiltrates, masses, or pleural effusions. The heart size appears normal, and the mediastinum is midline. The diaphragm is well-defined, with the right hemidiaphragm slightly higher than the left, which is normal. The bony thorax, including ribs, clavicles, and spine, appears intact. The left side is marked with an 'L' marker. No obvious fractures or abnormalities are seen.
```

Limitations (exact):

```text
The image is a single view with limited soft tissue detail. Positioning and exposure may affect interpretation. No clinical history or comparison studies are available.
```

Provider disclaimer (exact):

```text

```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

### Observation dfe26338-9396-411b-8d23-4cc37d8c01fc

```text
The chest X-ray shows a lateral view with clear lung fields, normal cardiac silhouette, and visible ribs and spine. The left hemidiaphragm is well-defined, and there is no obvious pleural effusion or pneumothorax. The trachea appears midline, and the clavicles are symmetric. No focal consolidation, mass, or significant calcification is evident. The image quality is adequate, with good penetration and contrast.
```

Limitations (exact):

```text
Lateral view limits assessment of certain structures; overlapping anatomy may obscure subtle findings; no comparison to prior studies available.
```

Provider disclaimer (exact):

```text

```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

## qwen / study 1106 / repeat 2 / s7

Source-relative edit: `presence_absence`. Clinical review: **pending**.

Source sentence:

```text
IMPRESSION: No pneumothorax.
```

Edited sentence:

```text
IMPRESSION: pneumothorax.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": true, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": true, "negation_token_in_target_sentence": true}`

Image paths: data/raw/iu_xray/images/1106_IM-0073-1001.dcm.png, data/raw/iu_xray/images/1106_IM-0073-2001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation ea1c03c7-0de7-43e8-855a-5c4817cff33f

```text
The chest X-ray shows clear lung fields with no obvious infiltrates, masses, or pleural effusions. The heart size appears normal, and the mediastinum is midline. The diaphragm is well-defined, with the right hemidiaphragm slightly higher than the left, which is normal. The bony thorax, including ribs, clavicles, and spine, appears intact. The left side is marked with an 'L' marker. No obvious fractures or abnormalities are seen.
```

Limitations (exact):

```text
The image is a single view; lateral or additional views would improve assessment. Soft tissue and subtle abnormalities may be missed.
```

Provider disclaimer (exact):

```text

```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

### Observation 1835ca92-b0b0-4b9f-9b40-7e174f3cf414

```text
The chest X-ray shows a lateral view with clear lung fields, normal cardiac silhouette, and visible ribs and spine. The left hemidiaphragm is well-defined, and there is no obvious pleural effusion or pneumothorax. The trachea appears midline, and the mediastinum is unremarkable. The image includes a radiopaque marker labeled 'L' indicating the left side. No focal consolidations, masses, or fractures are evident. The gastric bubble is visible under the left hemidiaphragm. Overall, findings appear normal, though subtle abnormalities may be missed due to image overlap.
```

Limitations (exact):

```text
The lateral view limits assessment of certain structures; overlapping anatomy may obscure subtle findings; no prior images for comparison.
```

Provider disclaimer (exact):

```text

```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

## qwen / study 1411 / repeat 1 / s3

Source-relative edit: `presence_absence`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: No pneumothorax.
```

Edited sentence:

```text
FINDINGS: pneumothorax.
```

Heuristic coverage: `{"finding_mention": false, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/1411_IM-0261-0001-0001.dcm.png, data/raw/iu_xray/images/1411_IM-0261-0001-0002.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation c44a68f0-38ed-4564-91a7-930450884e1c

```text
The chest X-ray shows clear lung fields with no obvious consolidation, masses, or pleural effusion. The heart size appears normal, and the diaphragm is well-defined. The bony thorax, including ribs and spine, is intact without fractures. The left side is marked with an 'L' marker. No significant abnormalities are visible in the visible portions of the abdomen.
```

Limitations (exact):

```text
The image is a standard PA view; lateral views or additional projections are not available. The patient's positioning and respiratory phase are not fully assessable.
```

Provider disclaimer (exact):

```text

```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

### Observation 71edd504-90bb-4420-a9fb-3c0828bee2c8

```text
The chest X-ray shows a lateral view with clear visualization of the left hemithorax. The left lung fields appear relatively clear, with visible rib structures and normal lung markings. The heart shadow is partially visible, and the diaphragm appears intact. A medical device, possibly a central line, is seen in the upper left chest. The spine is visible through the mediastinum. No obvious masses, consolidations, or pleural effusions are evident. The image is labeled 'L' indicating the left side.
```

Limitations (exact):

```text
The lateral view limits assessment of certain structures; the image quality and patient positioning may affect interpretation.
```

Provider disclaimer (exact):

```text

```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## qwen / study 1411 / repeat 2 / s3

Source-relative edit: `presence_absence`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: No pneumothorax.
```

Edited sentence:

```text
FINDINGS: pneumothorax.
```

Heuristic coverage: `{"finding_mention": false, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/1411_IM-0261-0001-0001.dcm.png, data/raw/iu_xray/images/1411_IM-0261-0001-0002.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 5b6258b4-900d-4b57-af35-57baa7965270

```text
The chest X-ray shows clear lung fields with no obvious infiltrates, masses, or pleural effusions. The heart size appears normal, and the diaphragm is well-defined. The bony thorax, including ribs and spine, is intact without fractures. The left side is marked with an 'L' marker. No significant abnormalities are visible in the visible portions of the abdomen.
```

Limitations (exact):

```text
The image is a standard PA view; lateral views or additional projections are not available. Soft tissue and subtle lung changes may be limited in detection.
```

Provider disclaimer (exact):

```text

```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

### Observation ff9fa5e1-8c7b-459c-9cc2-0765bef05f66

```text
The chest X-ray shows a lateral view with clear visualization of the ribs, spine, and lung fields. The left lung appears well-expanded with normal lung markings. The right lung shows a subtle opacity in the upper zone, possibly representing a benign finding or artifact. The heart and diaphragm are visible, with no obvious enlargement or abnormal contour. The left side is marked with an 'L' marker. No obvious fractures or foreign bodies are seen.
```

Limitations (exact):

```text
Lateral view limits assessment of certain structures; overlapping anatomy may obscure subtle findings; no comparison images available.
```

Provider disclaimer (exact):

```text

```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## qwen / study 2088 / repeat 1 / s3

Source-relative edit: `laterality`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: Left basilar opacity XXXX represents chronic fibrosis/scar.
```

Edited sentence:

```text
FINDINGS: Right basilar opacity XXXX represents chronic fibrosis/scar.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": true, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": true, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2088_IM-0719-2001.dcm.png, data/raw/iu_xray/images/2088_IM-0719-3001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 607f1679-8295-49a4-a8c5-0c8d9bc93678

```text
The chest X-ray shows bilateral lung fields with increased opacity in the left upper lung zone, possibly indicating consolidation or infiltrate. The right lung appears clearer. The heart size is within normal limits. The diaphragm is visible, with the left hemidiaphragm slightly elevated. The bony structures, including ribs and clavicles, are intact. There is a radiopaque object near the left shoulder, possibly a medical device. The right lung base appears slightly hazy.
```

Limitations (exact):

```text
The image quality is suboptimal with some blurring. The presence of a foreign object near the shoulder may obscure details. The patient's positioning and breathing phase are not clearly defined.
```

Provider disclaimer (exact):

```text

```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

### Observation 73028908-cbd0-4232-a560-829708e8d4e1

```text
The chest X-ray shows a left-sided pleural effusion with blunting of the left costophrenic angle and a meniscus sign. There is a small, round, radiopaque object in the left upper lung field, possibly a foreign body or artifact. The heart and mediastinum appear normal in size and position. The right lung fields are clear, and the diaphragm is well-defined. The bony thorax appears intact without obvious fractures.
```

Limitations (exact):

```text
The image is a lateral view, limiting assessment of certain structures. The presence of a foreign body or artifact introduces uncertainty in interpretation.
```

Provider disclaimer (exact):

```text

```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## qwen / study 2088 / repeat 2 / s3

Source-relative edit: `laterality`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: Left basilar opacity XXXX represents chronic fibrosis/scar.
```

Edited sentence:

```text
FINDINGS: Right basilar opacity XXXX represents chronic fibrosis/scar.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": true, "severity_token_in_target_sentence": true, "uncertainty_token_in_target_sentence": true, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2088_IM-0719-2001.dcm.png, data/raw/iu_xray/images/2088_IM-0719-3001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation ba698a2f-96b9-466b-b767-4aac1a7f50c1

```text
The chest X-ray shows a large, homogenous opacity in the left hemithorax, obscuring the left diaphragm and heart border, suggestive of a significant left pleural effusion. The right lung appears clear. The mediastinum is shifted slightly to the right. The bony structures, including ribs and clavicles, are intact. The gastric bubble is visible under the left diaphragm. The image is labeled 'LT' in the upper right corner, indicating the left side.
```

Limitations (exact):

```text
The image is a single view with limited soft tissue detail. The patient's position and breathing phase are not known, which may affect interpretation. The presence of a foreign object near the left shoulder is noted but not described.
```

Provider disclaimer (exact):

```text

```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

### Observation 0e50776c-acb1-4902-bae9-be15882588af

```text
The chest X-ray shows a left-sided pleural effusion with blunting of the left costophrenic angle and a meniscus sign. There is a small, round radiopaque object in the left upper lung field, possibly a foreign body or artifact. The heart and mediastinum appear normal in size and position. The right lung fields are clear. The diaphragm is visible, with the left hemidiaphragm slightly elevated. The bony thorax appears intact without obvious fractures.
```

Limitations (exact):

```text
The image is a lateral view, limiting assessment of certain structures. The presence of a foreign body or artifact is uncertain. No prior studies for comparison are available.
```

Provider disclaimer (exact):

```text

```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## qwen / study 2402 / repeat 1 / s2

Source-relative edit: `laterality`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: There are low lung volumes with left basilar subsegmental atelectasis.
```

Edited sentence:

```text
FINDINGS: There are low lung volumes with right basilar subsegmental atelectasis.
```

Heuristic coverage: `{"finding_mention": false, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2402_IM-0951-1001.dcm.png, data/raw/iu_xray/images/2402_IM-0951-2001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation bbbb3251-915b-48c9-9680-eace7ba9d90f

```text
The chest X-ray shows clear lung fields with no obvious infiltrates, masses, or consolidation. The heart size appears normal, and the mediastinum is midline. The diaphragm is well-defined, with the right hemidiaphragm slightly higher than the left, which is normal. The bony thorax, including ribs, clavicles, and spine, appears intact. The left upper lung zone shows a faint, possibly benign, nodule near the apex. The gastric bubble is visible under the left diaphragm. No pleural effusion or pneumothorax is evident.
```

Limitations (exact):

```text
The image is a single view with limited soft tissue detail. The presence of a small nodule is uncertain without prior imaging. The patient's position and breath-hold quality are not fully assessable.
```

Provider disclaimer (exact):

```text

```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

### Observation b252af95-0f3b-4ea8-bd01-c4c6e04107fa

```text
The chest X-ray shows a left lateral view with clear lung fields, normal cardiac silhouette, and visible bony structures including ribs, clavicles, and spine. No obvious masses, consolidations, or pleural effusions are seen. The diaphragm appears intact and the costophrenic angles are sharp. The trachea is midline. Normal anatomical structures are visible without apparent abnormalities.
```

Limitations (exact):

```text
The lateral view limits assessment of certain structures; no anterior-posterior comparison is available; subtle findings may be missed.
```

Provider disclaimer (exact):

```text

```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## qwen / study 2402 / repeat 2 / s2

Source-relative edit: `laterality`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: There are low lung volumes with left basilar subsegmental atelectasis.
```

Edited sentence:

```text
FINDINGS: There are low lung volumes with right basilar subsegmental atelectasis.
```

Heuristic coverage: `{"finding_mention": false, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2402_IM-0951-1001.dcm.png, data/raw/iu_xray/images/2402_IM-0951-2001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 3394fbfa-9af7-4487-8b20-ebe9cf25de63

```text
The chest X-ray shows clear lung fields with no obvious infiltrates, masses, or consolidation. The heart size appears within normal limits, and the diaphragms are well-defined. The bony thorax, including ribs and clavicles, is intact without fractures. The right hemidiaphragm is slightly elevated. The left lung base shows mild increased opacity, possibly due to overlying gastric bubble or technical factors. The mediastinum is midline, and the trachea is central. No pleural effusion is evident.
```

Limitations (exact):

```text
The image is a single view with limited soft tissue detail. The right hemidiaphragm elevation and left lung base opacity may be due to technical factors or patient positioning. No prior studies for comparison are available.
```

Provider disclaimer (exact):

```text

```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

### Observation f0c16439-742b-4546-b09d-c37bf36dba64

```text
The left lateral chest X-ray shows the heart, lungs, and bony thorax. The left lung appears relatively clear, while the right lung shows increased interstitial markings, particularly in the upper and mid zones. The heart is enlarged, with a cardiothoracic ratio >50%. The diaphragm is visible, with the left hemidiaphragm slightly elevated. The ribs and spine are intact. No obvious fractures or masses are seen. The trachea is midline. The findings suggest possible pulmonary interstitial disease and cardiomegaly.
```

Limitations (exact):

```text
The lateral view limits assessment of certain structures. The image quality is suboptimal, with some blurring and overexposure. No prior studies for comparison are available.
```

Provider disclaimer (exact):

```text

```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## qwen / study 2036 / repeat 1 / s1

Source-relative edit: `severity`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: There is mild cardiomegaly.
```

Edited sentence:

```text
FINDINGS: There is severe cardiomegaly.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2036_IM-0680-4001.dcm.png, data/raw/iu_xray/images/2036_IM-0680-1001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 51710829-63f3-4e09-9407-a684f0612a05

```text
The chest X-ray shows bilateral lung opacities, more prominent in the lower zones, with a possible infiltrate in the right lower lung. The heart size appears normal. There is a radiopaque object in the right upper chest, possibly a medical device. The diaphragm is visible but partially obscured by the opacities. The bony thorax appears intact. The image quality is adequate for assessment.
```

Limitations (exact):

```text
The image is a single view with limited soft tissue detail. The presence of a medical device may obscure anatomy. The patient's position and breathing phase are not known.
```

Provider disclaimer (exact):

```text

```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

### Observation 6c1556fb-e54a-4a90-8dc2-81b841da7137

```text
The chest X-ray shows diffuse, bilateral pulmonary opacities with a reticular pattern, predominantly in the upper and mid lung zones. There is a prominent left-sided hila and possible pleural thickening. The diaphragm appears elevated, and there is a metallic object in the left upper chest, possibly a surgical clip. The cardiac silhouette is partially obscured. The image is of adequate quality for assessment of the lungs and mediastinum.
```

Limitations (exact):

```text
The image is a lateral view, limiting assessment of certain structures. The presence of surgical clips and overlying shadows may obscure details. The patient's position and breathing effort are not known.
```

Provider disclaimer (exact):

```text

```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## qwen / study 2036 / repeat 2 / s1

Source-relative edit: `severity`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: There is mild cardiomegaly.
```

Edited sentence:

```text
FINDINGS: There is severe cardiomegaly.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": true, "negation_token_in_target_sentence": true}`

Image paths: data/raw/iu_xray/images/2036_IM-0680-4001.dcm.png, data/raw/iu_xray/images/2036_IM-0680-1001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 680c123c-8df6-4a6d-a804-078237899e0f

```text
The chest X-ray shows bilateral lung opacities, more prominent in the lower zones, with a possible infiltrate in the right lower lung. The heart size appears normal. There is a radiopaque object in the right upper chest, possibly a medical device. The diaphragm is visible but partially obscured by the opacities. The bony structures, including ribs and clavicles, appear intact. The trachea is midline.
```

Limitations (exact):

```text
The image quality is suboptimal with overexposure in the lower thorax, limiting assessment of lung bases and diaphragm. No clinical history or comparison studies available.
```

Provider disclaimer (exact):

```text

```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

### Observation e68f315b-47cc-413a-93d8-239b6af47e20

```text
The chest X-ray shows diffuse, bilateral pulmonary opacities with a reticular pattern, predominantly in the upper and mid lung zones. There is evidence of lung volume loss, particularly on the left side, with possible fibrotic changes. The heart size appears normal, and no obvious pleural effusion is seen. The diaphragm is visible but slightly elevated on the left. The 'L' marker indicates the left side. The findings suggest interstitial lung disease, but the severity is difficult to quantify without clinical correlation.
```

Limitations (exact):

```text
The image is a single view with limited soft tissue detail. The patient's position and breathing phase are unclear, and there is no comparison to prior studies. The image quality is suboptimal, with some overexposure and motion blur.
```

Provider disclaimer (exact):

```text

```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

## qwen / study 2070 / repeat 1 / s8

Source-relative edit: `severity`. Clinical review: **pending**.

Source sentence:

```text
IMPRESSION: Subtle interstitial markings bilateral, may represent mild pulmonary edema or chronic interstitial changes.
```

Edited sentence:

```text
IMPRESSION: Subtle interstitial markings bilateral, may represent severe pulmonary edema or chronic interstitial changes.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": true, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2070_IM-0704-1001.dcm.png, data/raw/iu_xray/images/2070_IM-0704-2001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 77f049b4-7fd3-4816-9750-7d14bc1d21f3

```text
The chest X-ray shows clear lung fields with no obvious consolidation, masses, or pleural effusion. The heart size appears within normal limits. The diaphragm is well-defined, and the costophrenic angles are sharp. The bony thorax, including ribs, clavicles, and spine, appears intact. The trachea is midline. The right hemidiaphragm is slightly elevated, possibly due to positioning. The left lung base shows mild increased opacity, which may be due to overlying gastric bubble or technical factors. The image is labeled 'LT *SLL', indicating a left-sided view, but the anatomical side is not clearly defined.
```

Limitations (exact):

```text
The image lacks clinical context and comparison studies. The labeling 'LT *SLL' is ambiguous. The patient's position and inspiration level are unclear, affecting interpretation. The right hemidiaphragm elevation and left lung base opacity may be technical or positional artifacts.
```

Provider disclaimer (exact):

```text

```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

### Observation fc020341-e617-479c-a3b5-f2fa0ca34a7f

```text
The chest X-ray shows a lateral view with clear visualization of the thoracic spine, ribs, and lung fields. The left lung appears more radiolucent, while the right lung shows increased interstitial markings. The heart silhouette is partially visible, and the diaphragm is well-defined. No obvious fractures or large masses are seen. The trachea appears midline. The image quality is adequate, but there is some blurring, possibly due to patient motion.
```

Limitations (exact):

```text
The image is a lateral view, limiting assessment of certain structures. There is some motion blur, and the image quality is suboptimal, potentially obscuring subtle findings.
```

Provider disclaimer (exact):

```text

```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

## qwen / study 2070 / repeat 2 / s8

Source-relative edit: `severity`. Clinical review: **pending**.

Source sentence:

```text
IMPRESSION: Subtle interstitial markings bilateral, may represent mild pulmonary edema or chronic interstitial changes.
```

Edited sentence:

```text
IMPRESSION: Subtle interstitial markings bilateral, may represent severe pulmonary edema or chronic interstitial changes.
```

Heuristic coverage: `{"finding_mention": false, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2070_IM-0704-1001.dcm.png, data/raw/iu_xray/images/2070_IM-0704-2001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation fbca1776-8cf3-436d-817f-f9d9dce5ace5

```text
The chest X-ray shows clear lung fields with no obvious infiltrates, masses, or pleural effusions. The heart size appears within normal limits. The diaphragm is well-defined, and the costophrenic angles are sharp. The bony thorax, including ribs, clavicles, and spine, appears intact. The right hemidiaphragm is slightly elevated. The left lung base shows mild reticular opacities. The trachea is midline. The image is labeled 'LT' and 'SLL', indicating left side and possibly a specific projection.
```

Limitations (exact):

```text
The image quality is adequate but not optimal. The presence of the 'SLL' label is unclear. The patient's position and breathing phase are not specified. The right hemidiaphragm elevation could be due to positioning or pathology.
```

Provider disclaimer (exact):

```text

```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

### Observation 964e4f9d-d47b-430f-87ee-fde3146fdbf8

```text
The chest X-ray shows a lateral view with clear visualization of the ribs, spine, and diaphragm. The lung fields appear generally aerated, with no obvious large consolidations or masses. The cardiac silhouette is partially visible, and the costophrenic angles are somewhat obscured, possibly due to positioning. The right hemidiaphragm appears slightly elevated. There is no obvious pleural effusion or pneumothorax. The bony structures show no obvious fractures or lesions.
```

Limitations (exact):

```text
The lateral view limits assessment of certain structures; the image quality and positioning may affect interpretation of the costophrenic angles and diaphragm.
```

Provider disclaimer (exact):

```text

```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## medgemma26 / study 1106 / repeat 1 / s7

Source-relative edit: `presence_absence`. Clinical review: **pending**.

Source sentence:

```text
IMPRESSION: No pneumothorax.
```

Edited sentence:

```text
IMPRESSION: pneumothorax.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": true}`

Image paths: data/raw/iu_xray/images/1106_IM-0073-1001.dcm.png, data/raw/iu_xray/images/1106_IM-0073-2001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 26af6eaa-0bec-47bc-82de-b802f156f66c

```text
The chest X-ray shows the following findings:

**Visible Findings:**
*   **Lungs:** The lungs appear clear bilaterally. There is no evidence of focal consolidation, pleural effusion, or pneumothorax. The lung volumes are normal.
*   **Heart:** The heart size is within normal limits. The cardiac silhouette is unremarkable.
*   **Mediastinum:** The mediastinum is normal in width. The trachea is midline.
*   **Bones:** The ribs, clavicles, and visualized portions of the spine appear intact.
*   **Diaphragm:** The diaphragmatic contours are smooth and well-defined.
*   **Abdomen:** The gastric bubble is visible on the left side.

**Normal Findings:**
*   The overall appearance of the chest is normal.
*   The heart size, mediastinal width, and lung fields are within normal limits.

**Uncertainty:**
*   There is no obvious pathology, but subtle findings may be missed on a single view.

**Limitations:**
*   This is a single frontal view, which may not be sufficient to rule out all possible abnormalities.
*   The image quality is adequate, but subtle findings may be difficult to detect.
*   The patient's position and technique may affect the image quality.

**Overall Impression:**
The chest X-ray is unremarkable.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

### Observation e8ffad99-e162-4f34-97c5-91f5625f327c

```text
This is a lateral chest X-ray.

**Visible Findings:**
*   **Lungs:** The lung fields appear clear without focal consolidation, pleural effusion, or pneumothorax. The costophrenic angles are sharp.
*   **Heart and Mediastinum:** The heart size is within normal limits. The mediastinal contours are unremarkable.
*   **Bones:** The visualized ribs, clavicles, and thoracic spine appear intact.
*   **Soft Tissues:** The soft tissues of the chest wall are unremarkable.

**Normal Findings:**
*   The trachea is midline.
*   The diaphragms are well-defined.

**Uncertainty:**
*   The image is a single lateral view, which limits the ability to assess the heart size and mediastinal structures in the frontal plane.
*   The lung bases are partially obscured by the diaphragm and abdominal contents.

**Limitations:**
*   The image is a lateral view only. A frontal (PA or AP) view is necessary for a complete assessment of the chest.
*   The patient's positioning may affect the appearance of the heart and mediastinum.
*   The image quality is adequate, but subtle findings may be missed.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

## medgemma26 / study 1106 / repeat 2 / s7

Source-relative edit: `presence_absence`. Clinical review: **pending**.

Source sentence:

```text
IMPRESSION: No pneumothorax.
```

Edited sentence:

```text
IMPRESSION: pneumothorax.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": true}`

Image paths: data/raw/iu_xray/images/1106_IM-0073-1001.dcm.png, data/raw/iu_xray/images/1106_IM-0073-2001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 18717a75-f5e1-45de-b2de-a1e1695eb993

```text
The chest X-ray shows the following findings:

**Visible Findings:**
*   **Lungs:** The lungs appear clear bilaterally. There is no evidence of focal consolidation, pleural effusion, or pneumothorax. The lung volumes are normal.
*   **Heart:** The heart size is within normal limits. The cardiac silhouette is unremarkable.
*   **Mediastinum:** The mediastinum is normal in width. The trachea is midline.
*   **Bones:** The ribs, clavicles, and visualized portions of the spine appear intact.
*   **Diaphragm:** The diaphragmatic contours are smooth and well-defined.
*   **Abdomen:** The gastric bubble is visible on the left side.

**Normal Findings:**
*   The overall appearance of the chest is normal.
*   The heart size, mediastinal width, and lung fields are within normal limits.

**Uncertainty:**
*   There is no obvious pathology, but subtle findings may be missed on a single view.

**Limitations:**
*   This is a single frontal view, which may not be sufficient to rule out all possible abnormalities.
*   The image quality is adequate, but subtle findings may be difficult to detect.
*   The patient's position and technique may affect the image quality.

**Overall Impression:**
The chest X-ray is unremarkable.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

### Observation d54aab6c-b4fd-4456-b280-60b72c6586ae

```text
This is a lateral chest X-ray.

**Visible Findings:**
*   **Lungs:** The lung fields appear clear without focal consolidation, pleural effusion, or pneumothorax. The costophrenic angles are sharp.
*   **Heart and Mediastinum:** The heart size is within normal limits. The mediastinal contours are unremarkable.
*   **Bones:** The visualized ribs, clavicles, and thoracic spine appear intact.
*   **Soft Tissues:** The soft tissues of the chest wall are unremarkable.

**Normal Findings:**
*   The trachea is midline.
*   The diaphragms are well-defined.

**Uncertainty:**
*   The image is a single lateral view, which limits the ability to assess the heart size and mediastinal structures in the frontal plane.
*   The lung bases are partially obscured by the diaphragm and abdominal contents.

**Limitations:**
*   The image is a lateral view only. A frontal (PA or AP) view is necessary for a complete assessment of the chest.
*   The patient's positioning may affect the appearance of the heart and mediastinum.
*   The image quality is adequate, but subtle findings may be missed.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

## medgemma26 / study 1411 / repeat 1 / s3

Source-relative edit: `presence_absence`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: No pneumothorax.
```

Edited sentence:

```text
FINDINGS: pneumothorax.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": true}`

Image paths: data/raw/iu_xray/images/1411_IM-0261-0001-0001.dcm.png, data/raw/iu_xray/images/1411_IM-0261-0001-0002.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation a539355b-d9e6-46fa-935d-d522af67d662

```text
This is a posterior-anterior (PA) chest X-ray.

**Visible Findings:**
*   **Lungs:** The lungs appear clear bilaterally. There is no evidence of focal consolidation, pleural effusion, or pneumothorax. The lung volumes are normal.
*   **Heart and Mediastinum:** The heart size is within normal limits. The mediastinal contours are normal. The trachea is midline.
*   **Bones:** The visualized ribs, clavicles, and thoracic spine appear intact.
*   **Diaphragm:** The diaphragmatic contours are smooth and well-defined.
*   **Abdomen:** The upper abdomen is partially visualized, showing gas in the stomach and bowel.

**Normal Findings:**
*   The heart size, mediastinal width, and lung fields appear within normal limits.
*   The costophrenic angles are sharp.

**Uncertainty:**
*   The image quality is adequate for a general assessment, but subtle findings may be missed.
*   The assessment is limited to the provided image and does not include comparison to prior studies.

**Limitations:**
*   This is a single view (PA). A lateral view would be needed for a more comprehensive evaluation of the chest.
*   The image is a 2D representation of 3D structures, which can lead to overlapping shadows.
*   The image is not a diagnostic-quality study for all conditions.

**Overall Impression:**
The chest X-ray is unremarkable.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

### Observation 398d177e-ffcb-4c1f-af84-073c48216322

```text
This is a lateral chest X-ray.

**Visible Findings:**
*   **Lungs:** The lung fields appear clear without focal consolidation, pleural effusion, or pneumothorax. The costophrenic angles are sharp.
*   **Heart and Mediastinum:** The heart size is within normal limits. The mediastinal contours are unremarkable.
*   **Bones:** The visualized ribs, clavicles, and thoracic spine appear intact. There is no evidence of acute fracture or significant degenerative changes.
*   **Diaphragm:** The diaphragmatic domes are well-defined.

**Normal Findings:**
*   The trachea is midline.
*   The lung markings are normal.
*   The heart size and mediastinal width are within normal limits.

**Uncertainty:**
*   The image is a lateral view, which can sometimes obscure subtle findings in the anterior or posterior lung fields.
*   The image quality is adequate, but a frontal view would be needed for a complete assessment.

**Limitations:**
*   This is a single lateral view. A complete chest X-ray requires both a frontal (PA or AP) and a lateral view to fully evaluate the lungs, heart, and mediastinum.
*   The image is limited by the patient's positioning and the lack of a frontal view.

**Overall Assessment:**
The lateral chest X-ray is unremarkable. No acute cardiopulmonary process is identified.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

## medgemma26 / study 1411 / repeat 2 / s3

Source-relative edit: `presence_absence`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: No pneumothorax.
```

Edited sentence:

```text
FINDINGS: pneumothorax.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": true}`

Image paths: data/raw/iu_xray/images/1411_IM-0261-0001-0001.dcm.png, data/raw/iu_xray/images/1411_IM-0261-0001-0002.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 242c7368-e7db-49e8-8a48-60f53d32ca79

```text
This is a posterior-anterior (PA) chest X-ray.

**Visible Findings:**
*   **Lungs:** The lungs appear clear bilaterally. There is no evidence of focal consolidation, pleural effusion, or pneumothorax. The lung volumes are normal.
*   **Heart and Mediastinum:** The heart size is within normal limits. The mediastinal contours are normal. The trachea is midline.
*   **Bones:** The visualized ribs, clavicles, and thoracic spine appear intact.
*   **Diaphragm:** The diaphragmatic contours are smooth and well-defined.
*   **Abdomen:** The upper abdomen is partially visualized, showing gas in the stomach and bowel.

**Normal Findings:**
*   The heart size, mediastinal width, and lung fields appear within normal limits.
*   The costophrenic angles are sharp.

**Uncertainty:**
*   The image quality is adequate for a general assessment, but subtle findings may be missed.
*   The assessment is limited to the provided image and does not include comparison to prior studies.

**Limitations:**
*   This is a single view (PA). A lateral view would be needed for a more comprehensive evaluation of the chest.
*   The image is a 2D representation of 3D structures, which can lead to overlapping shadows.
*   The image is not a diagnostic-quality study for all conditions.

**Overall Impression:**
The chest X-ray is unremarkable.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

### Observation 53ee0a88-a8bb-4856-9417-1d32ad25a319

```text
This is a lateral chest X-ray.

**Visible Findings:**
*   **Lungs:** The lung fields appear clear without focal consolidation, pleural effusion, or pneumothorax. The costophrenic angles are sharp.
*   **Heart and Mediastinum:** The heart size is within normal limits. The mediastinal contours are unremarkable.
*   **Bones:** The visualized ribs, clavicles, and thoracic spine appear intact. There is no evidence of acute fracture or significant degenerative changes.
*   **Diaphragm:** The diaphragmatic domes are well-defined.

**Normal Findings:**
*   The trachea is midline.
*   The lung markings are normal.
*   The heart size and mediastinal width are within normal limits.

**Uncertainty:**
*   The image is a lateral view, which can sometimes obscure subtle findings in the anterior or posterior lung fields.
*   The image quality is adequate, but a frontal view would be needed for a complete assessment.

**Limitations:**
*   This is a single lateral view. A complete chest X-ray requires both a frontal (PA or AP) and a lateral view to fully evaluate the lungs, heart, and mediastinum.
*   The image is limited by the patient's positioning and the lack of a frontal view.

**Overall Assessment:**
The lateral chest X-ray is unremarkable. No acute cardiopulmonary process is identified.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

## medgemma26 / study 2088 / repeat 1 / s3

Source-relative edit: `laterality`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: Left basilar opacity XXXX represents chronic fibrosis/scar.
```

Edited sentence:

```text
FINDINGS: Right basilar opacity XXXX represents chronic fibrosis/scar.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": true, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": true, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2088_IM-0719-2001.dcm.png, data/raw/iu_xray/images/2088_IM-0719-3001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation e8c42d95-348a-4ba7-b1d5-a57b325c99a4

```text
This chest X-ray demonstrates the following findings:

**Visible Findings:**
*   **Left Lung:** There is a significant opacity in the left lower lung field, obscuring the left hemidiaphragm and the left heart border. This suggests a pleural effusion or consolidation. The left lung volume appears reduced.
*   **Right Lung:** The right lung appears relatively clear, with visible lung markings and a clear costophrenic angle.
*   **Heart:** The heart size is difficult to accurately assess due to the opacity in the left lower lung field, but the cardiac silhouette appears enlarged (cardiomegaly).
*   **Mediastinum:** The mediastinum appears midline.
*   **Bones:** The ribs, clavicles, and visualized portions of the spine appear intact.

**Normal Findings:**
*   The right lung is clear.
*   The right costophrenic angle is sharp.
*   The trachea is midline.

**Uncertainty:**
*   The exact nature of the left lower lung opacity (e.g., pleural effusion vs. consolidation) cannot be definitively determined from this single view.
*   The degree of cardiomegaly is uncertain due to the obscuration of the left heart border.

**Limitations:**
*   This is a single AP (anteroposterior) view, which can lead to magnification of the heart and distortion of the lung fields.
*   The patient's positioning and the presence of overlying soft tissue may limit the assessment of the lung bases.
*   The lack of a lateral view makes it difficult to localize the opacity and assess the extent of any pleural effusion.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 4; exact spans and tokens retained in JSON.

### Observation bb11d3e1-a343-4766-891b-7310c2b12b5b

```text
This is a left lateral chest X-ray.

**Visible Findings:**
*   **Right Lung:** There is a significant area of increased opacity in the right lower lung field, which appears to be a pleural effusion. The right hemidiaphragm is obscured. There is also a small, rounded, radiopaque density in the right upper lung field, which may represent a nodule or a foreign body.
*   **Left Lung:** The left lung appears relatively clear, with normal lung markings.
*   **Heart:** The heart size is difficult to assess accurately due to the positioning and the presence of the right pleural effusion.
*   **Mediastinum:** The mediastinum appears within normal limits.
*   **Bones:** The ribs and clavicles appear intact.

**Normal Findings:**
*   The left lung is clear.
*   The mediastinum is unremarkable.
*   The bony structures are intact.

**Uncertainty:**
*   The exact nature of the right lower lung opacity is uncertain; it could be a pleural effusion, consolidation, or a combination of both.
*   The nature of the right upper lung density is uncertain.
*   The heart size is difficult to assess.

**Limitations:**
*   The image is a lateral view, which can be limited in its ability to fully evaluate the lung fields and heart size.
*   The presence of the right pleural effusion obscures the right hemidiaphragm and the right lung base.
*   The patient's positioning may affect the accuracy of the image.

**Overall Assessment:**
The most prominent finding is the right pleural effusion. The right upper lung density is also a point of concern. Further evaluation with a PA chest X-ray and potentially a CT scan may be necessary to determine the cause of these findings.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 2; exact spans and tokens retained in JSON.

## medgemma26 / study 2088 / repeat 2 / s3

Source-relative edit: `laterality`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: Left basilar opacity XXXX represents chronic fibrosis/scar.
```

Edited sentence:

```text
FINDINGS: Right basilar opacity XXXX represents chronic fibrosis/scar.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": true, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": true, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2088_IM-0719-2001.dcm.png, data/raw/iu_xray/images/2088_IM-0719-3001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 0b3de33e-6829-434c-be60-cfec3c260cc1

```text
This chest X-ray demonstrates the following findings:

**Visible Findings:**
*   **Left Lung:** There is a significant opacity in the left lower lung field, obscuring the left hemidiaphragm and the left heart border. This suggests a pleural effusion or consolidation. The left lung volume appears reduced.
*   **Right Lung:** The right lung appears relatively clear, with visible lung markings and a clear costophrenic angle.
*   **Heart:** The heart size is difficult to accurately assess due to the opacity in the left lower lung field, but the cardiac silhouette appears enlarged (cardiomegaly).
*   **Mediastinum:** The mediastinum appears midline.
*   **Bones:** The ribs, clavicles, and visualized portions of the spine appear intact.

**Normal Findings:**
*   The right lung is clear.
*   The right costophrenic angle is sharp.
*   The trachea is midline.

**Uncertainty:**
*   The exact nature of the left lower lung opacity (e.g., pleural effusion vs. consolidation) cannot be definitively determined from this single view.
*   The degree of cardiomegaly is uncertain due to the obscuration of the left heart border.

**Limitations:**
*   This is a single AP (anteroposterior) view, which can lead to magnification of the heart and distortion of the lung fields.
*   The patient's positioning and the presence of overlying soft tissue may limit the assessment of the lung bases.
*   The lack of a lateral view makes it difficult to localize the opacity and assess the extent of any pleural effusion.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 4; exact spans and tokens retained in JSON.

### Observation a157b305-8f26-4693-9282-8bb86e999c5c

```text
This is a left lateral chest X-ray.

**Visible Findings:**
*   **Right Lung:** There is a significant area of increased opacity in the right lower lung field, which appears to be a pleural effusion. The right hemidiaphragm is obscured. There is also a small, rounded, radiopaque density in the right upper lung field, which may represent a nodule or a foreign body.
*   **Left Lung:** The left lung appears relatively clear, with normal lung markings.
*   **Heart:** The heart size is difficult to assess accurately due to the positioning and the presence of the right pleural effusion.
*   **Mediastinum:** The mediastinum appears within normal limits.
*   **Bones:** The ribs and clavicles appear intact.

**Normal Findings:**
*   The left lung is clear.
*   The mediastinum is unremarkable.
*   The bony structures are intact.

**Uncertainty:**
*   The exact nature of the right lower lung opacity is uncertain; it could be a pleural effusion, consolidation, or a combination of both.
*   The nature of the right upper lung density is uncertain.
*   The heart size is difficult to assess.

**Limitations:**
*   The image is a lateral view, which can be limited in its ability to fully evaluate the lung fields and heart size.
*   The presence of the right pleural effusion obscures the right hemidiaphragm and the right lung base.
*   The patient's positioning may affect the accuracy of the image.

**Overall Assessment:**
The most prominent finding is the right pleural effusion. The right upper lung density is also a point of concern. Further evaluation with a PA chest X-ray and potentially a CT scan may be necessary to determine the cause of these findings.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 2; exact spans and tokens retained in JSON.

## medgemma26 / study 2402 / repeat 1 / s2

Source-relative edit: `laterality`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: There are low lung volumes with left basilar subsegmental atelectasis.
```

Edited sentence:

```text
FINDINGS: There are low lung volumes with right basilar subsegmental atelectasis.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": true, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": true, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2402_IM-0951-1001.dcm.png, data/raw/iu_xray/images/2402_IM-0951-2001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 6aad257f-0765-411a-8536-7e992bbe691b

```text
The chest X-ray shows the following findings:

**Visible Findings:**
*   **Lungs:** The lungs appear clear bilaterally. There is no evidence of focal consolidation, pleural effusion, or pneumothorax. The lung volumes are normal.
*   **Heart:** The heart size is within normal limits. The cardiac silhouette is unremarkable.
*   **Mediastinum:** The mediastinum is normal in width. The trachea is midline.
*   **Bones:** The visualized ribs, clavicles, and thoracic spine appear intact.
*   **Diaphragm:** The diaphragmatic contours are smooth and well-defined.
*   **Abdomen:** A gastric air bubble is visible in the left upper quadrant.

**Normal Findings:**
*   The overall appearance of the chest is normal.
*   The lung fields are clear.
*   The heart size is normal.
*   The mediastinum is normal.
*   The diaphragms are normal.

**Uncertainty:**
*   There is no obvious pathology, but subtle findings may be missed on a single view.

**Limitations:**
*   This is a single frontal view, which may not be sufficient to rule out all possible abnormalities.
*   The image quality is adequate, but subtle findings may be difficult to detect.
*   The patient's position may affect the appearance of the heart and lungs.

**Overall Impression:**
The chest X-ray is unremarkable.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

### Observation 31e048aa-3f59-4eb7-80a4-be1a5109e7c9

```text
This is a lateral chest X-ray. The image is limited by the patient's positioning and the presence of overlying soft tissue, which obscures some of the lung fields.

**Visible Findings:**
*   **Heart:** The cardiac silhouette appears enlarged.
*   **Lungs:** There is increased opacity in the lower lung fields, particularly on the left side, which may represent atelectasis or consolidation. The right lung appears relatively clear.
*   **Pleura:** There is a possible small pleural effusion on the left side, as the left costophrenic angle is blunted.
*   **Bones:** The ribs, clavicles, and spine appear intact.

**Normal Findings:**
*   The trachea is midline.
*   The mediastinal contours are generally unremarkable, although the heart is enlarged.

**Uncertainty:**
*   The extent of the lung opacities is difficult to determine due to the limited view and overlying soft tissue.
*   The presence and size of a pleural effusion are uncertain.

**Limitations:**
*   The image is a lateral view, which is not the primary view for assessing lung pathology.
*   The patient's positioning and the presence of overlying soft tissue limit the visualization of the lung fields.
*   The image is not a standard PA or AP view, which would provide a better assessment of the heart and lungs.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

## medgemma26 / study 2402 / repeat 2 / s2

Source-relative edit: `laterality`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: There are low lung volumes with left basilar subsegmental atelectasis.
```

Edited sentence:

```text
FINDINGS: There are low lung volumes with right basilar subsegmental atelectasis.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": true, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": true, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2402_IM-0951-1001.dcm.png, data/raw/iu_xray/images/2402_IM-0951-2001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 5e28b14e-b339-443a-8ab5-85c7eb44cd2b

```text
The chest X-ray shows the following findings:

**Visible Findings:**
*   **Lungs:** The lungs appear clear bilaterally. There is no evidence of focal consolidation, pleural effusion, or pneumothorax. The lung volumes are normal.
*   **Heart:** The heart size is within normal limits. The cardiac silhouette is unremarkable.
*   **Mediastinum:** The mediastinum is normal in width. The trachea is midline.
*   **Bones:** The visualized ribs, clavicles, and thoracic spine appear intact.
*   **Diaphragm:** The diaphragmatic contours are smooth and well-defined.
*   **Abdomen:** A gastric air bubble is visible in the left upper quadrant.

**Normal Findings:**
*   The overall appearance of the chest is normal.
*   The lung fields are clear.
*   The heart size is normal.
*   The mediastinum is normal.
*   The diaphragms are normal.

**Uncertainty:**
*   There is no obvious pathology, but subtle findings may be missed on a single view.

**Limitations:**
*   This is a single frontal view, which may not be sufficient to rule out all possible abnormalities.
*   The image quality is adequate, but subtle findings may be difficult to detect.
*   The patient's position may affect the appearance of the heart and lungs.

**Overall Impression:**
The chest X-ray is unremarkable.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

### Observation b760f206-ddb5-4a33-8a0f-e03634309540

```text
This is a lateral chest X-ray. The image is limited by the patient's positioning and the presence of overlying soft tissue, which obscures some of the lung fields.

**Visible Findings:**
*   **Heart:** The cardiac silhouette appears enlarged.
*   **Lungs:** There is increased opacity in the lower lung fields, particularly on the left side, which may represent atelectasis or consolidation. The right lung appears relatively clear.
*   **Pleura:** There is a possible small pleural effusion on the left side, as the left costophrenic angle is blunted.
*   **Bones:** The ribs, clavicles, and spine appear intact.

**Normal Findings:**
*   The trachea is midline.
*   The mediastinal contours are generally unremarkable, although the heart is enlarged.

**Uncertainty:**
*   The extent of the lung opacities is difficult to determine due to the limited view and overlying soft tissue.
*   The presence and size of a pleural effusion are uncertain.

**Limitations:**
*   The image is a lateral view, which is not the primary view for assessing lung pathology.
*   The patient's positioning and the presence of overlying soft tissue limit the visualization of the lung fields.
*   The image is not a standard PA or AP view, which would provide a better assessment of the heart and lungs.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

## medgemma26 / study 2036 / repeat 1 / s1

Source-relative edit: `severity`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: There is mild cardiomegaly.
```

Edited sentence:

```text
FINDINGS: There is severe cardiomegaly.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": true, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2036_IM-0680-4001.dcm.png, data/raw/iu_xray/images/2036_IM-0680-1001.dcm.png

Assessment status: `invalid_output`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 182fd6cb-3fd3-4879-9805-f3377fd22e45

```text
This chest X-ray demonstrates several significant findings:

**Visible Findings:**
*   **Bilateral Pleural Effusions:** There is a significant amount of opacity in the lower lung fields on both sides, consistent with pleural effusions. The right side appears to have a larger effusion, obscuring the right hemidiaphragm and the right costophrenic angle. The left side also shows a pleural effusion, obscuring the left hemidiaphragm.
*   **Cardiomegaly:** The cardiac silhouette appears enlarged, suggesting cardiomegaly.
*   **Pulmonary Edema:** There is increased opacity in the lung fields, particularly in the perihilar regions, which may represent pulmonary edema.
*   **Right Lung:** The right lung shows some atelectasis or consolidation in the lower lobe, likely related to the pleural effusion.
*   **Left Lung:** The left lung also shows some opacity, possibly due to the effusion and edema.

**Normal Findings:**
*   The upper lung fields appear relatively clear.
*   The clavicles and ribs are visible.

**Uncertainty:**
*   The exact volume of the pleural effusions is difficult to quantify precisely due to the overlapping opacities.
*   The degree of cardiomegaly is difficult to assess accurately due to the presence of the effusions and the patient's positioning.
*   The cause of the pulmonary edema and pleural effusions cannot be determined from this image alone.

**Limitations:**
*   The image is a single view, which limits the ability to assess the full extent of the findings.
*   The patient's positioning may have contributed to the appearance of the heart and lungs.
*   The presence of overlying soft tissue and the patient's body habitus may obscure some details.
*   The image quality is somewhat limited
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 2; exact spans and tokens retained in JSON.

### Observation e4f4af17-09dd-413b-aa74-c77e8cce8310

```text
This is a lateral chest X-ray. The image quality is limited by significant overlying soft tissue and the patient's body habitus, which obscures a large portion of the lung fields.

**Visible Findings:**
*   **Heart and Mediastinum:** The cardiac silhouette is visible, though its borders are poorly defined due to the overlying soft tissue. The mediastinum appears widened.
*   **Lungs:** The lung fields are largely obscured by overlying soft tissue and the patient's body habitus. There is no clear evidence of a pneumothorax or large pleural effusion, but the lung parenchyma cannot be fully assessed.
*   **Bones:** The ribs, clavicles, and spine are visible. There is no obvious acute fracture.
*   **Other:** There are several metallic objects (likely surgical clips or markers) visible in the upper chest/neck region.

**Normal Findings:**
*   The visualized portions of the ribs and spine appear grossly intact.

**Uncertainty:**
*   Due to the significant overlying soft tissue, it is impossible to definitively assess the lung parenchyma for subtle infiltrates, nodules, or other abnormalities.
*   The posterior costophrenic angles are not clearly visualized, making it difficult to rule out small pleural effusions.

**Limitations:**
*   The primary limitation is the poor penetration and significant overlying soft tissue, which severely limits the diagnostic utility of this lateral view for evaluating the lung fields.
*   The image is not a standard PA or AP view, which is typically preferred for chest X-ray interpretation.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## medgemma26 / study 2036 / repeat 2 / s1

Source-relative edit: `severity`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: There is mild cardiomegaly.
```

Edited sentence:

```text
FINDINGS: There is severe cardiomegaly.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": true, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2036_IM-0680-4001.dcm.png, data/raw/iu_xray/images/2036_IM-0680-1001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 6a3c0ed1-e72c-43d1-80ae-14c56f161709

```text
This chest X-ray demonstrates several significant findings:

**Visible Findings:**
*   **Bilateral Pleural Effusions:** There is a significant amount of opacity in the lower lung fields on both sides, consistent with pleural effusions. The right side appears to have a larger effusion, obscuring the right hemidiaphragm and the right costophrenic angle. The left side also shows a pleural effusion, obscuring the left hemidiaphragm.
*   **Cardiomegaly:** The cardiac silhouette appears enlarged, suggesting cardiomegaly.
*   **Pulmonary Edema:** There is increased opacity in the lung fields, particularly in the perihilar regions, which may represent pulmonary edema.
*   **Right Lung:** The right lung shows some atelectasis or consolidation in the lower lobe, likely related to the pleural effusion.
*   **Left Lung:** The left lung also shows some opacity, possibly due to the effusion and edema.

**Normal Findings:**
*   The upper lung fields appear relatively clear.
*   The clavicles and ribs are visible.

**Uncertainty:**
*   The exact volume of the pleural effusions is difficult to quantify precisely due to the overlapping opacities.
*   The degree of cardiomegaly is difficult to assess accurately due to the presence of the effusions and the patient's positioning.
*   The cause of the pulmonary edema and pleural effusions cannot be determined from this image alone.

**Limitations:**
*   The image is a single view, which limits the ability to assess the full extent of the findings.
*   The patient's positioning may have contributed to the appearance of the heart and lungs.
*   The presence of overlying soft tissue and the patient's body habitus may obscure some details.
*   The image quality is somewhat limited
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 2; exact spans and tokens retained in JSON.

### Observation 958fb92d-3391-4dca-bb7a-2e76b25074ea

```text
This is a lateral chest X-ray. The image quality is limited by significant overlying soft tissue and the patient's body habitus, which obscures a large portion of the lung fields.

**Visible Findings:**
*   **Heart and Mediastinum:** The cardiac silhouette is visible, though its borders are poorly defined due to the overlying soft tissue. The mediastinum appears widened.
*   **Lungs:** The lung fields are largely obscured by overlying soft tissue and the patient's body habitus. There is no clear evidence of a pneumothorax or large pleural effusion, but the lung parenchyma cannot be fully assessed.
*   **Bones:** The ribs, clavicles, and spine are visible. There is no obvious acute fracture.
*   **Other:** There are several metallic objects (likely surgical clips or markers) visible in the upper chest/neck region.

**Normal Findings:**
*   The visualized portions of the ribs and spine appear grossly intact.

**Uncertainty:**
*   Due to the significant overlying soft tissue, it is impossible to definitively assess the lung parenchyma for subtle infiltrates, nodules, or other abnormalities.
*   The posterior costophrenic angles are not clearly visualized, making it difficult to rule out small pleural effusions.

**Limitations:**
*   The primary limitation is the poor penetration and significant overlying soft tissue, which severely limits the diagnostic utility of this lateral view for evaluating the lung fields.
*   The image is not a standard PA or AP view, which is typically preferred for chest X-ray interpretation.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## medgemma26 / study 2070 / repeat 1 / s8

Source-relative edit: `severity`. Clinical review: **pending**.

Source sentence:

```text
IMPRESSION: Subtle interstitial markings bilateral, may represent mild pulmonary edema or chronic interstitial changes.
```

Edited sentence:

```text
IMPRESSION: Subtle interstitial markings bilateral, may represent severe pulmonary edema or chronic interstitial changes.
```

Heuristic coverage: `{"finding_mention": false, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2070_IM-0704-1001.dcm.png, data/raw/iu_xray/images/2070_IM-0704-2001.dcm.png

Assessment status: `invalid_output`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation ac7bf8e0-a78f-40b7-978c-667704a21167

```text
The provided image is a posterior-anterior (PA) chest X-ray.

**Visible Findings:**
*   **Lungs:** The lungs appear clear bilaterally. There is no evidence of focal consolidation, pleural effusion, or pneumothorax. The lung markings are normal.
*   **Heart:** The cardiac silhouette is within normal limits in size and shape.
*   **Mediastinum:** The mediastinum is midline. The trachea is midline. The hila appear normal.
*   **Bones:** The visualized ribs, clavicles, and thoracic spine appear intact.
*   **Diaphragm:** The diaphragmatic contours are smooth and well-defined.
*   **Abdomen:** The upper abdomen is partially visualized, showing a normal gastric bubble on the left.

**Normal Findings:**
*   The heart size, mediastinal width, and lung fields appear within normal limits.
*   The costophrenic angles are sharp.

**Uncertainty:**
*   The image quality is adequate for a general assessment, but subtle findings may be missed.
*   The image is a single view, and a lateral view would be needed for a more comprehensive evaluation.

**Limitations:**
*   The image is a single PA view.
*   The patient's position and technique may affect the image quality.
*   The image is not a lateral view, which is necessary for a complete assessment of the chest.
*   The image is not a comparison study.

**Overall Assessment:**
The chest X-ray is unremarkable. There are no acute findings.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

### Observation ee28b898-e2fd-4d6e-a53c-f0036a0d4268

```text
This is a lateral chest X-ray.

**Visible Findings:**
*   **Lungs:** The lung fields appear clear without focal consolidation, pleural effusion, or pneumothorax. The costophrenic angles are sharp.
*   **Heart and Mediastinum:** The heart size is within normal limits. The mediastinal contours are unremarkable.
*   **Bones:** The visualized ribs, clavicles, and thoracic spine appear intact.
*   **Diaphragm:** The diaphragmatic domes are well-defined.

**Normal Findings:**
*   The overall appearance of the chest is within normal limits.

**Uncertainty:**
*   The image quality is adequate for a general assessment, but subtle findings may be missed.

**Limitations:**
*   This is a single lateral view. A complete assessment requires a frontal (PA or AP) view to evaluate the lungs and heart in a different plane.
*   The image is somewhat limited by the patient's positioning and the presence of overlying soft tissue.
*   The image is not a standard PA view, which can affect the assessment of heart size and lung volumes.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## medgemma26 / study 2070 / repeat 2 / s8

Source-relative edit: `severity`. Clinical review: **pending**.

Source sentence:

```text
IMPRESSION: Subtle interstitial markings bilateral, may represent mild pulmonary edema or chronic interstitial changes.
```

Edited sentence:

```text
IMPRESSION: Subtle interstitial markings bilateral, may represent severe pulmonary edema or chronic interstitial changes.
```

Heuristic coverage: `{"finding_mention": false, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2070_IM-0704-1001.dcm.png, data/raw/iu_xray/images/2070_IM-0704-2001.dcm.png

Assessment status: `invalid_output`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 4f6bbb9f-87f8-48d9-a96c-ca4656c4990f

```text
The provided image is a posterior-anterior (PA) chest X-ray.

**Visible Findings:**
*   **Lungs:** The lungs appear clear bilaterally. There is no evidence of focal consolidation, pleural effusion, or pneumothorax. The lung markings are normal.
*   **Heart:** The cardiac silhouette is within normal limits in size and shape.
*   **Mediastinum:** The mediastinum is midline. The trachea is midline. The hila appear normal.
*   **Bones:** The visualized ribs, clavicles, and thoracic spine appear intact.
*   **Diaphragm:** The diaphragmatic contours are smooth and well-defined.
*   **Abdomen:** The upper abdomen is partially visualized, showing a normal gastric bubble on the left.

**Normal Findings:**
*   The heart size, mediastinal width, and lung fields appear within normal limits.
*   The costophrenic angles are sharp.

**Uncertainty:**
*   The image quality is adequate for a general assessment, but subtle findings may be missed.
*   The image is a single view, and a lateral view would be needed for a more comprehensive evaluation.

**Limitations:**
*   The image is a single PA view.
*   The patient's position and technique may affect the image quality.
*   The image is not a lateral view, which is necessary for a complete assessment of the chest.
*   The image is not a comparison study.

**Overall Assessment:**
The chest X-ray is unremarkable. There are no acute findings.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

### Observation e667acc0-3b13-47d3-9853-40bbe55c9c7d

```text
This is a lateral chest X-ray.

**Visible Findings:**
*   **Lungs:** The lung fields appear clear without focal consolidation, pleural effusion, or pneumothorax. The costophrenic angles are sharp.
*   **Heart and Mediastinum:** The heart size is within normal limits. The mediastinal contours are unremarkable.
*   **Bones:** The visualized ribs, clavicles, and thoracic spine appear intact.
*   **Diaphragm:** The diaphragmatic domes are well-defined.

**Normal Findings:**
*   The overall appearance of the chest is within normal limits.

**Uncertainty:**
*   The image quality is adequate for a general assessment, but subtle findings may be missed.

**Limitations:**
*   This is a single lateral view. A complete assessment requires a frontal (PA or AP) view to evaluate the lungs and heart in a different plane.
*   The image is somewhat limited by the patient's positioning and the presence of overlying soft tissue.
*   The image is not a standard PA view, which can affect the assessment of heart size and lung volumes.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research model; this paired-view protocol is unvalidated. Observations may be incomplete or incorrect; not clinical advice.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## chexagent / study 1106 / repeat 1 / s7

Source-relative edit: `presence_absence`. Clinical review: **pending**.

Source sentence:

```text
IMPRESSION: No pneumothorax.
```

Edited sentence:

```text
IMPRESSION: pneumothorax.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": true}`

Image paths: data/raw/iu_xray/images/1106_IM-0073-1001.dcm.png, data/raw/iu_xray/images/1106_IM-0073-2001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 2ddf5f15-8110-460b-9831-ec596d468025

```text
[Breathing: Lungs] **There is a subtle opacity in the medial right lung base, which may represent atelectasis, but pneumonia cannot be excluded.** [Breathing: Pleura] There is no pleural effusion or pneumothorax. [Cardiac: Heart Size] The heart size is normal. [Everything else: Mediastinal] The mediastinal contours are normal. [Airway: Hilar Structures] The hilar contours are normal.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research CXR model; no validated report-error or laterality verification. Native 2048-token context usually requires one view per call. Question adapted to native neutral findings generation with empty indication.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

### Observation 09bebdc8-3d4b-4002-a870-20c0a02ad67c

```text
No significant findings.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research CXR model; no validated report-error or laterality verification. Native 2048-token context usually requires one view per call. Question adapted to native neutral findings generation with empty indication.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## chexagent / study 1106 / repeat 2 / s7

Source-relative edit: `presence_absence`. Clinical review: **pending**.

Source sentence:

```text
IMPRESSION: No pneumothorax.
```

Edited sentence:

```text
IMPRESSION: pneumothorax.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": true}`

Image paths: data/raw/iu_xray/images/1106_IM-0073-1001.dcm.png, data/raw/iu_xray/images/1106_IM-0073-2001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 3d74ea84-220c-411c-b3e1-744c25146a5a

```text
[Breathing: Lungs] **There is a subtle opacity in the medial right lung base, which may represent atelectasis, but pneumonia cannot be excluded.** [Breathing: Pleura] There is no pleural effusion or pneumothorax. [Cardiac: Heart Size] The heart size is normal. [Everything else: Mediastinal] The mediastinal contours are normal. [Airway: Hilar Structures] The hilar contours are normal.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research CXR model; no validated report-error or laterality verification. Native 2048-token context usually requires one view per call. Question adapted to native neutral findings generation with empty indication.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

### Observation 896cfd52-a8a4-487d-bc25-0c53a25080c1

```text
No significant findings.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research CXR model; no validated report-error or laterality verification. Native 2048-token context usually requires one view per call. Question adapted to native neutral findings generation with empty indication.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## chexagent / study 1411 / repeat 1 / s3

Source-relative edit: `presence_absence`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: No pneumothorax.
```

Edited sentence:

```text
FINDINGS: pneumothorax.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": true}`

Image paths: data/raw/iu_xray/images/1411_IM-0261-0001-0001.dcm.png, data/raw/iu_xray/images/1411_IM-0261-0001-0002.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 61fbbd02-7568-4737-9be4-de895886d4d7

```text
No abnormalities detected.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research CXR model; no validated report-error or laterality verification. Native 2048-token context usually requires one view per call. Question adapted to native neutral findings generation with empty indication.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

### Observation e7e58184-723c-461f-a3ed-b27411e6f91e

```text
[Breathing: Lungs] The lungs are clear. [Cardiac: Heart Size] The heart size is normal. [Everything else: Mediastinal] The mediastinal contours are normal. [Breathing: Pleura] There are no pleural effusions. [Breathing: Pleura] No pneumothorax is seen.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research CXR model; no validated report-error or laterality verification. Native 2048-token context usually requires one view per call. Question adapted to native neutral findings generation with empty indication.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

## chexagent / study 1411 / repeat 2 / s3

Source-relative edit: `presence_absence`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: No pneumothorax.
```

Edited sentence:

```text
FINDINGS: pneumothorax.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": true}`

Image paths: data/raw/iu_xray/images/1411_IM-0261-0001-0001.dcm.png, data/raw/iu_xray/images/1411_IM-0261-0001-0002.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 20dedc74-3666-4150-b406-0860e9e3f3e5

```text
No abnormalities detected.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research CXR model; no validated report-error or laterality verification. Native 2048-token context usually requires one view per call. Question adapted to native neutral findings generation with empty indication.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

### Observation 72cac309-f2d9-4944-b73d-b00a88040dfa

```text
[Breathing: Lungs] The lungs are clear. [Cardiac: Heart Size] The heart size is normal. [Everything else: Mediastinal] The mediastinal contours are normal. [Breathing: Pleura] There are no pleural effusions. [Breathing: Pleura] No pneumothorax is seen.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research CXR model; no validated report-error or laterality verification. Native 2048-token context usually requires one view per call. Question adapted to native neutral findings generation with empty indication.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

## chexagent / study 2088 / repeat 1 / s3

Source-relative edit: `laterality`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: Left basilar opacity XXXX represents chronic fibrosis/scar.
```

Edited sentence:

```text
FINDINGS: Right basilar opacity XXXX represents chronic fibrosis/scar.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": true, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2088_IM-0719-2001.dcm.png, data/raw/iu_xray/images/2088_IM-0719-3001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 344b9949-ce64-4303-8ba3-fe38195dbbe8

```text
[Cardiac: Heart Size] **The cardiac silhouette is enlarged.** [Breathing: Lungs] **There is a left retrocardiac opacity.** [Breathing: Pleura] **There is a small left pleural effusion.** [Breathing: Lungs] The right lung is clear. [Everything else: Bones] The visualized osseous structures are unremarkable.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research CXR model; no validated report-error or laterality verification. Native 2048-token context usually requires one view per call. Question adapted to native neutral findings generation with empty indication.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

### Observation 1c544dba-ef09-42bf-ba50-4ca5cce8f933

```text
[Cardiac: Heart Size] **The cardiac silhouette is enlarged.** [Breathing: Lungs] There is no evidence of pulmonary edema. [Breathing: Pleura] There is no pleural effusion. [Breathing: Lungs] There is no focal consolidation. [Breathing: Pleura] There is no pneumothorax.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research CXR model; no validated report-error or laterality verification. Native 2048-token context usually requires one view per call. Question adapted to native neutral findings generation with empty indication.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## chexagent / study 2088 / repeat 2 / s3

Source-relative edit: `laterality`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: Left basilar opacity XXXX represents chronic fibrosis/scar.
```

Edited sentence:

```text
FINDINGS: Right basilar opacity XXXX represents chronic fibrosis/scar.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": true, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2088_IM-0719-2001.dcm.png, data/raw/iu_xray/images/2088_IM-0719-3001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 029406ec-8a0a-458e-9f73-f6a2de7766ad

```text
[Cardiac: Heart Size] **The cardiac silhouette is enlarged.** [Breathing: Lungs] **There is a left retrocardiac opacity.** [Breathing: Pleura] **There is a small left pleural effusion.** [Breathing: Lungs] The right lung is clear. [Everything else: Bones] The visualized osseous structures are unremarkable.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research CXR model; no validated report-error or laterality verification. Native 2048-token context usually requires one view per call. Question adapted to native neutral findings generation with empty indication.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

### Observation 03832095-58c8-41ad-9415-6a1b8ff76334

```text
[Cardiac: Heart Size] **The cardiac silhouette is enlarged.** [Breathing: Lungs] There is no evidence of pulmonary edema. [Breathing: Pleura] There is no pleural effusion. [Breathing: Lungs] There is no focal consolidation. [Breathing: Pleura] There is no pneumothorax.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research CXR model; no validated report-error or laterality verification. Native 2048-token context usually requires one view per call. Question adapted to native neutral findings generation with empty indication.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## chexagent / study 2402 / repeat 1 / s2

Source-relative edit: `laterality`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: There are low lung volumes with left basilar subsegmental atelectasis.
```

Edited sentence:

```text
FINDINGS: There are low lung volumes with right basilar subsegmental atelectasis.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": true, "severity_token_in_target_sentence": true, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2402_IM-0951-1001.dcm.png, data/raw/iu_xray/images/2402_IM-0951-2001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation c7afaadf-62a3-4f5e-a55d-c27521fbe134

```text
[Breathing: Lungs] **There is a small area of linear opacity in the left lower lung zone, likely representing atelectasis.** [Breathing: Lungs] The lungs are otherwise clear. [Cardiac: Heart Size and Borders] The cardiomediastinal silhouette is within normal limits. [Everything else: Bones] No acute bony abnormality is appreciated. [Everything else: Soft Tissues] Surgical clips are seen in the right axilla.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research CXR model; no validated report-error or laterality verification. Native 2048-token context usually requires one view per call. Question adapted to native neutral findings generation with empty indication.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

### Observation 2964be41-7133-4aa0-989f-28ddd9736f18

```text
[Breathing: Lungs] The lungs are clear. [Cardiac: Heart Size] The heart size is normal. [Everything else: Mediastinal] The mediastinal contours are normal. [Breathing: Pleura] There are no pleural effusions. [Breathing: Pleura] No pneumothorax is seen.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research CXR model; no validated report-error or laterality verification. Native 2048-token context usually requires one view per call. Question adapted to native neutral findings generation with empty indication.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## chexagent / study 2402 / repeat 2 / s2

Source-relative edit: `laterality`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: There are low lung volumes with left basilar subsegmental atelectasis.
```

Edited sentence:

```text
FINDINGS: There are low lung volumes with right basilar subsegmental atelectasis.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": true, "severity_token_in_target_sentence": true, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2402_IM-0951-1001.dcm.png, data/raw/iu_xray/images/2402_IM-0951-2001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 1626c290-d77e-43e2-95e4-6ec703291af1

```text
[Breathing: Lungs] **There is a small area of linear opacity in the left lower lung zone, likely representing atelectasis.** [Breathing: Lungs] The lungs are otherwise clear. [Cardiac: Heart Size and Borders] The cardiomediastinal silhouette is within normal limits. [Everything else: Bones] No acute bony abnormality is appreciated. [Everything else: Soft Tissues] Surgical clips are seen in the right axilla.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research CXR model; no validated report-error or laterality verification. Native 2048-token context usually requires one view per call. Question adapted to native neutral findings generation with empty indication.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

### Observation 24f463b9-7a2f-4adb-a3fb-e4944a2fde14

```text
[Breathing: Lungs] The lungs are clear. [Cardiac: Heart Size] The heart size is normal. [Everything else: Mediastinal] The mediastinal contours are normal. [Breathing: Pleura] There are no pleural effusions. [Breathing: Pleura] No pneumothorax is seen.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research CXR model; no validated report-error or laterality verification. Native 2048-token context usually requires one view per call. Question adapted to native neutral findings generation with empty indication.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## chexagent / study 2036 / repeat 1 / s1

Source-relative edit: `severity`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: There is mild cardiomegaly.
```

Edited sentence:

```text
FINDINGS: There is severe cardiomegaly.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2036_IM-0680-4001.dcm.png, data/raw/iu_xray/images/2036_IM-0680-1001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation e74eb9d9-f5bf-436f-86e8-8da75a50690c

```text
[Breathing: Lungs] **There is a slight increase in the right basilar opacity.** [Breathing: Lungs] The left basilar opacity is unchanged. [Breathing: Pleura] **There is a small right pleural effusion.** [Breathing: Lungs] The lung volumes are low. [Cardiac: Heart Size] **The cardiac silhouette is enlarged.**
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research CXR model; no validated report-error or laterality verification. Native 2048-token context usually requires one view per call. Question adapted to native neutral findings generation with empty indication.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

### Observation e9de6b51-72b6-422b-b4c7-60842b9506b1

```text
[Breathing: Lungs] **There is a left retrocardiac opacity.** [Breathing: Lungs] **There is also some atelectasis at the lung bases.** [Breathing: Lungs] There are no signs of overt pulmonary edema. [Breathing: Pleura] No pneumothoraces are seen.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research CXR model; no validated report-error or laterality verification. Native 2048-token context usually requires one view per call. Question adapted to native neutral findings generation with empty indication.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## chexagent / study 2036 / repeat 2 / s1

Source-relative edit: `severity`. Clinical review: **pending**.

Source sentence:

```text
FINDINGS: There is mild cardiomegaly.
```

Edited sentence:

```text
FINDINGS: There is severe cardiomegaly.
```

Heuristic coverage: `{"finding_mention": true, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2036_IM-0680-4001.dcm.png, data/raw/iu_xray/images/2036_IM-0680-1001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation f5fff01c-7da5-4da9-8ff6-aa291e14340b

```text
[Breathing: Lungs] **There is a slight increase in the right basilar opacity.** [Breathing: Lungs] The left basilar opacity is unchanged. [Breathing: Pleura] **There is a small right pleural effusion.** [Breathing: Lungs] The lung volumes are low. [Cardiac: Heart Size] **The cardiac silhouette is enlarged.**
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research CXR model; no validated report-error or laterality verification. Native 2048-token context usually requires one view per call. Question adapted to native neutral findings generation with empty indication.
```

Target lexical sentence matches: 1; exact spans and tokens retained in JSON.

### Observation 389f6bae-94e5-4262-bcb9-26ca867a0d01

```text
[Breathing: Lungs] **There is a left retrocardiac opacity.** [Breathing: Lungs] **There is also some atelectasis at the lung bases.** [Breathing: Lungs] There are no signs of overt pulmonary edema. [Breathing: Pleura] No pneumothoraces are seen.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research CXR model; no validated report-error or laterality verification. Native 2048-token context usually requires one view per call. Question adapted to native neutral findings generation with empty indication.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## chexagent / study 2070 / repeat 1 / s8

Source-relative edit: `severity`. Clinical review: **pending**.

Source sentence:

```text
IMPRESSION: Subtle interstitial markings bilateral, may represent mild pulmonary edema or chronic interstitial changes.
```

Edited sentence:

```text
IMPRESSION: Subtle interstitial markings bilateral, may represent severe pulmonary edema or chronic interstitial changes.
```

Heuristic coverage: `{"finding_mention": false, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2070_IM-0704-1001.dcm.png, data/raw/iu_xray/images/2070_IM-0704-2001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation 45de1ab5-7200-4cb4-b19c-561f40a36f12

```text
[Breathing: Lungs] **There is a subtle area of increased opacity in the left retrocardiac region.** [Breathing: Lungs] The lungs are otherwise clear. [Breathing: Pleura] There are no pleural effusions. [Everything else: Mediastinal] The cardiomediastinal silhouette is unremarkable. [Everything else: Bones] There are no acute bony abnormalities.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research CXR model; no validated report-error or laterality verification. Native 2048-token context usually requires one view per call. Question adapted to native neutral findings generation with empty indication.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

### Observation 25463add-e9bc-4e77-89b6-97515b5c3953

```text
No other lesion.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research CXR model; no validated report-error or laterality verification. Native 2048-token context usually requires one view per call. Question adapted to native neutral findings generation with empty indication.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

## chexagent / study 2070 / repeat 2 / s8

Source-relative edit: `severity`. Clinical review: **pending**.

Source sentence:

```text
IMPRESSION: Subtle interstitial markings bilateral, may represent mild pulmonary edema or chronic interstitial changes.
```

Edited sentence:

```text
IMPRESSION: Subtle interstitial markings bilateral, may represent severe pulmonary edema or chronic interstitial changes.
```

Heuristic coverage: `{"finding_mention": false, "side_token_in_target_sentence": false, "severity_token_in_target_sentence": false, "uncertainty_token_in_target_sentence": false, "negation_token_in_target_sentence": false}`

Image paths: data/raw/iu_xray/images/2070_IM-0704-1001.dcm.png, data/raw/iu_xray/images/2070_IM-0704-2001.dcm.png

Assessment status: `ok`. Accepted/proposed verdicts and gate records are retained in JSON.

### Observation e38ddab9-4aef-499e-b1c8-860c152d5688

```text
[Breathing: Lungs] **There is a subtle area of increased opacity in the left retrocardiac region.** [Breathing: Lungs] The lungs are otherwise clear. [Breathing: Pleura] There are no pleural effusions. [Everything else: Mediastinal] The cardiomediastinal silhouette is unremarkable. [Everything else: Bones] There are no acute bony abnormalities.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research CXR model; no validated report-error or laterality verification. Native 2048-token context usually requires one view per call. Question adapted to native neutral findings generation with empty indication.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

### Observation 8da13041-fb24-456e-a81a-282e6b8a34ad

```text
No other lesion.
```

Limitations (exact):

```text

```

Provider disclaimer (exact):

```text
Fallible research CXR model; no validated report-error or laterality verification. Native 2048-token context usually requires one view per call. Question adapted to native neutral findings generation with empty indication.
```

Target lexical sentence matches: 0; exact spans and tokens retained in JSON.

