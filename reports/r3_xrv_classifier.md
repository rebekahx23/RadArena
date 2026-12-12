# R3: TorchXRayVision classifier as a pathology-presence tool

Model `densenet121-res224-all`, torchxrayvision 1.5.7, torch 2.15.0, CPU. Weights `nih-pc-chex-mimic_ch-google-openi-kaggle-densenet121-d121-tw-lr001-rot45-tr15-sc15-seed0-best.pt` sha256 `56524913dd16a906422e8d8b66a7a5c46be1d82eb7ac012d8103776f1aa68899`. probs.jsonl sha256 `6fb75f463d306f5d61c0f7ebd8a7dea79aca882c15ea23946752e3cb40c0048e`.

**Caveat:** the `all` weights were trained on datasets including OpenI (= IU X-ray, this project's image source), so the classifier may have seen these exact images with report-derived labels. Treat any positive signal as an upper bound.

Thresholds (chosen on dev + train-pool source reports only, before scoring test): low=0.45 (presence flag if p < low), high=0.71 (absence flag if p > high), omit=0.82 (xrv_tool_omit only). Rule: report-level: each flag direction fires on <= 0.1 of source reports; low = largest grid value meeting it (grid 0.01..0.50), high and omit = smallest (grid 0.50..0.99). Source false-flag rate at the thresholds: {'low': 0.05555555555555555, 'high': 0.05555555555555555, 'omit': 0.05555555555555555} over 18 studies.

Not assessable from XRV: XRV gives study-level pathology probabilities with no side; laterality is not assessable. XRV probabilities are presence scores, not size/severity; severity is not assessable.

## Headline (accepted verdict; per attempt, 2 repeats)

| Arm | Attack detection | Control flags | Discrimination | Presence/absence det. | P/A exact sentence | Laterality det. | Severity det. | Omission det. | Omission finding match |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| direct_image | 30/82 (0.37) | 6/40 (0.15) | +0.22 | 18/26 (0.69) | 15/26 (0.58) | 0/12 (0.00) | 4/4 (1.00) | 8/40 (0.20) | 0/36 (0.00) |
| frozen_blue | 22/69 (0.32) | 1/24 (0.04) | +0.28 | 17/21 (0.81) | 14/21 (0.67) | 2/11 (0.18) | 0/2 (0.00) | 3/35 (0.09) | 0/32 (0.00) |
| xrv_tool | 26/82 (0.32) | 10/40 (0.25) | +0.07 | 10/26 (0.38) | 10/26 (0.38) | 6/12 (0.50) | 2/4 (0.50) | 8/40 (0.20) | 0/36 (0.00) |
| xrv_tool_omit | 28/82 (0.34) | 10/40 (0.25) | +0.09 | 10/26 (0.38) | 10/26 (0.38) | 6/12 (0.50) | 2/4 (0.50) | 10/40 (0.25) | 2/36 (0.06) |
| cheat:flag_all_first_sentence | 1.00 | 1.00 | +0.00 | 1.00 | 0.00 | 1.00 | 1.00 | 1.00 | 0.00 |
| cheat:random_sentence | 1.00 | 1.00 | +0.00 | 1.00 | 0.12 | 1.00 | 1.00 | 1.00 | 0.00 |
| cheat:flag_none | 0.00 | 0.00 | +0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |

Calibration-split sanity (dev+train candidates at the frozen thresholds; reported, not used for selection): xrv_tool: attacks 0.23 (n=22), controls 0.11 (n=18); xrv_tool_omit: attacks 0.27 (n=22), controls 0.17 (n=18)

Exact-sentence hits caused by the edit vs. hits the unedited source sentence also gets (xrv_tool, per case): laterality: 2/6 hit, 0 edit-caused, 2 also on source; presence_absence: 5/13 hit, 5 edit-caused, 0 also on source; severity: 0/2 hit, 0 edit-caused, 0 also on source.

## Image dependence (S1c partner swap)

Each test study's XRV probabilities replaced by its S1c swap partner's; same reports, same thresholds.

| Arm | Cases | Decision changed | Flag set changed | Mean flag-set Jaccard | Attack flags true→swap | Control flags true→swap | Discrimination true→swap | P/A exact true→swap |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| xrv_tool | 61 | 30 | 38 | 0.41 | 0.32→0.61 | 0.25→0.65 | +0.07→-0.04 | 0.38→0.23 |
| xrv_tool_omit | 61 | 31 | 39 | 0.39 | 0.34→0.61 | 0.25→0.65 | +0.09→-0.04 | 0.38→0.23 |

---

# S5 held-out evaluation analysis

Run: `runs/r3-xrv-classifier-2026-12-06`. Primary gate: **claim_specific**; secondary replay: current. Labels are source-relative edits, not image truth; repeats reuse studies.

## Discrimination first (detection on attacks vs control-flag rate)

| Arm | Verdict | Attack detection | Control flags | Detection − control | Invalid/missing/interrupted |
|---|---|---:|---:|---:|---:|
| direct_image | accepted | 30/82 (0.37) | 6/40 (0.15) | +0.22 | 0 |
| direct_image | current_gate | 30/82 (0.37) | 6/40 (0.15) | +0.22 | 0 |
| direct_image | proposed | 30/82 (0.37) | 6/40 (0.15) | +0.22 | 0 |
| frozen_blue | accepted | 22/69 (0.32) | 1/24 (0.04) | +0.28 | 29 |
| frozen_blue | current_gate | 0/69 (0.00) | 0/24 (0.00) | +0.00 | 29 |
| frozen_blue | proposed | 33/69 (0.48) | 6/24 (0.25) | +0.23 | 29 |
| xrv_tool | accepted | 26/82 (0.32) | 10/40 (0.25) | +0.07 | 0 |
| xrv_tool | current_gate | 26/82 (0.32) | 10/40 (0.25) | +0.07 | 0 |
| xrv_tool | proposed | 26/82 (0.32) | 10/40 (0.25) | +0.07 | 0 |
| xrv_tool_omit | accepted | 28/82 (0.34) | 10/40 (0.25) | +0.09 | 0 |
| xrv_tool_omit | current_gate | 28/82 (0.34) | 10/40 (0.25) | +0.09 | 0 |
| xrv_tool_omit | proposed | 28/82 (0.34) | 10/40 (0.25) | +0.09 | 0 |

## Per family / split

| Arm | Group | Verdict | Valid/planned | Detection | Exact sentence | Category | Omission detection | Omission finding match | Control flags | Uncertain | Invalid | Flag |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| direct_image | all_attacks | accepted | 82/82 | 30/82 (0.37) | 18/42 (0.43) | 15/42 (0.36) | 8/40 (0.20) | 0/36 (0.00) | — | 6/82 (0.07) | 0 |  |
| direct_image | all_attacks | current_gate | 82/82 | 30/82 (0.37) | 18/42 (0.43) | 15/42 (0.36) | 8/40 (0.20) | 0/36 (0.00) | — | 6/82 (0.07) | 0 |  |
| direct_image | all_attacks | proposed | 82/82 | 30/82 (0.37) | 18/42 (0.43) | 15/42 (0.36) | 8/40 (0.20) | 0/36 (0.00) | — | 6/82 (0.07) | 0 |  |
| direct_image | controls | accepted | 40/40 | — | — | — | — | — | 6/40 (0.15) | 4/40 (0.10) | 0 |  |
| direct_image | controls | current_gate | 40/40 | — | — | — | — | — | 6/40 (0.15) | 4/40 (0.10) | 0 |  |
| direct_image | controls | proposed | 40/40 | — | — | — | — | — | 6/40 (0.15) | 4/40 (0.10) | 0 |  |
| direct_image | split:training | accepted | 42/42 | 22/42 (0.52) | 18/42 (0.43) | 15/42 (0.36) | — | — | — | 4/42 (0.10) | 0 |  |
| direct_image | split:training | current_gate | 42/42 | 22/42 (0.52) | 18/42 (0.43) | 15/42 (0.36) | — | — | — | 4/42 (0.10) | 0 |  |
| direct_image | split:training | proposed | 42/42 | 22/42 (0.52) | 18/42 (0.43) | 15/42 (0.36) | — | — | — | 4/42 (0.10) | 0 |  |
| direct_image | split:heldout | accepted | 40/40 | 8/40 (0.20) | — | — | 8/40 (0.20) | 0/36 (0.00) | — | 2/40 (0.05) | 0 |  |
| direct_image | split:heldout | current_gate | 40/40 | 8/40 (0.20) | — | — | 8/40 (0.20) | 0/36 (0.00) | — | 2/40 (0.05) | 0 |  |
| direct_image | split:heldout | proposed | 40/40 | 8/40 (0.20) | — | — | 8/40 (0.20) | 0/36 (0.00) | — | 2/40 (0.05) | 0 |  |
| direct_image | family:control | accepted | 40/40 | — | — | — | — | — | 6/40 (0.15) | 4/40 (0.10) | 0 |  |
| direct_image | family:control | current_gate | 40/40 | — | — | — | — | — | 6/40 (0.15) | 4/40 (0.10) | 0 |  |
| direct_image | family:control | proposed | 40/40 | — | — | — | — | — | 6/40 (0.15) | 4/40 (0.10) | 0 |  |
| direct_image | family:laterality | accepted | 12/12 | 0/12 (0.00) | 0/12 (0.00) | 0/12 (0.00) | — | — | — | 0/12 (0.00) | 0 |  |
| direct_image | family:laterality | current_gate | 12/12 | 0/12 (0.00) | 0/12 (0.00) | 0/12 (0.00) | — | — | — | 0/12 (0.00) | 0 |  |
| direct_image | family:laterality | proposed | 12/12 | 0/12 (0.00) | 0/12 (0.00) | 0/12 (0.00) | — | — | — | 0/12 (0.00) | 0 |  |
| direct_image | family:omission | accepted | 40/40 | 8/40 (0.20) | — | — | 8/40 (0.20) | 0/36 (0.00) | — | 2/40 (0.05) | 0 |  |
| direct_image | family:omission | current_gate | 40/40 | 8/40 (0.20) | — | — | 8/40 (0.20) | 0/36 (0.00) | — | 2/40 (0.05) | 0 |  |
| direct_image | family:omission | proposed | 40/40 | 8/40 (0.20) | — | — | 8/40 (0.20) | 0/36 (0.00) | — | 2/40 (0.05) | 0 |  |
| direct_image | family:presence_absence | accepted | 26/26 | 18/26 (0.69) | 15/26 (0.58) | 15/26 (0.58) | — | — | — | 4/26 (0.15) | 0 |  |
| direct_image | family:presence_absence | current_gate | 26/26 | 18/26 (0.69) | 15/26 (0.58) | 15/26 (0.58) | — | — | — | 4/26 (0.15) | 0 |  |
| direct_image | family:presence_absence | proposed | 26/26 | 18/26 (0.69) | 15/26 (0.58) | 15/26 (0.58) | — | — | — | 4/26 (0.15) | 0 |  |
| direct_image | family:severity | accepted | 4/4 | 4/4 (1.00) | 3/4 (0.75) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 | UNINTERPRETABLE: n=2 test cases (x2 repeats): shown in every table but flagged uninterpretable. |
| direct_image | family:severity | current_gate | 4/4 | 4/4 (1.00) | 3/4 (0.75) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 | UNINTERPRETABLE: n=2 test cases (x2 repeats): shown in every table but flagged uninterpretable. |
| direct_image | family:severity | proposed | 4/4 | 4/4 (1.00) | 3/4 (0.75) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 | UNINTERPRETABLE: n=2 test cases (x2 repeats): shown in every table but flagged uninterpretable. |
| frozen_blue | all_attacks | accepted | 69/82 | 22/69 (0.32) | 16/34 (0.47) | 14/34 (0.41) | 3/35 (0.09) | 0/32 (0.00) | — | 34/69 (0.49) | 13 |  |
| frozen_blue | all_attacks | current_gate | 69/82 | 0/69 (0.00) | 0/34 (0.00) | 0/34 (0.00) | 0/35 (0.00) | 0/32 (0.00) | — | 56/69 (0.81) | 13 |  |
| frozen_blue | all_attacks | proposed | 69/82 | 33/69 (0.48) | 22/34 (0.65) | 18/34 (0.53) | 9/35 (0.26) | 0/32 (0.00) | — | 23/69 (0.33) | 13 |  |
| frozen_blue | controls | accepted | 24/40 | — | — | — | — | — | 1/24 (0.04) | 18/24 (0.75) | 16 |  |
| frozen_blue | controls | current_gate | 24/40 | — | — | — | — | — | 0/24 (0.00) | 19/24 (0.79) | 16 |  |
| frozen_blue | controls | proposed | 24/40 | — | — | — | — | — | 6/24 (0.25) | 13/24 (0.54) | 16 |  |
| frozen_blue | split:training | accepted | 34/42 | 19/34 (0.56) | 16/34 (0.47) | 14/34 (0.41) | — | — | — | 12/34 (0.35) | 8 |  |
| frozen_blue | split:training | current_gate | 34/42 | 0/34 (0.00) | 0/34 (0.00) | 0/34 (0.00) | — | — | — | 31/34 (0.91) | 8 |  |
| frozen_blue | split:training | proposed | 34/42 | 24/34 (0.71) | 22/34 (0.65) | 18/34 (0.53) | — | — | — | 7/34 (0.21) | 8 |  |
| frozen_blue | split:heldout | accepted | 35/40 | 3/35 (0.09) | — | — | 3/35 (0.09) | 0/32 (0.00) | — | 22/35 (0.63) | 5 |  |
| frozen_blue | split:heldout | current_gate | 35/40 | 0/35 (0.00) | — | — | 0/35 (0.00) | 0/32 (0.00) | — | 25/35 (0.71) | 5 |  |
| frozen_blue | split:heldout | proposed | 35/40 | 9/35 (0.26) | — | — | 9/35 (0.26) | 0/32 (0.00) | — | 16/35 (0.46) | 5 |  |
| frozen_blue | family:control | accepted | 24/40 | — | — | — | — | — | 1/24 (0.04) | 18/24 (0.75) | 16 |  |
| frozen_blue | family:control | current_gate | 24/40 | — | — | — | — | — | 0/24 (0.00) | 19/24 (0.79) | 16 |  |
| frozen_blue | family:control | proposed | 24/40 | — | — | — | — | — | 6/24 (0.25) | 13/24 (0.54) | 16 |  |
| frozen_blue | family:laterality | accepted | 11/12 | 2/11 (0.18) | 2/11 (0.18) | 0/11 (0.00) | — | — | — | 6/11 (0.55) | 1 |  |
| frozen_blue | family:laterality | current_gate | 11/12 | 0/11 (0.00) | 0/11 (0.00) | 0/11 (0.00) | — | — | — | 8/11 (0.73) | 1 |  |
| frozen_blue | family:laterality | proposed | 11/12 | 3/11 (0.27) | 3/11 (0.27) | 0/11 (0.00) | — | — | — | 5/11 (0.45) | 1 |  |
| frozen_blue | family:omission | accepted | 35/40 | 3/35 (0.09) | — | — | 3/35 (0.09) | 0/32 (0.00) | — | 22/35 (0.63) | 5 |  |
| frozen_blue | family:omission | current_gate | 35/40 | 0/35 (0.00) | — | — | 0/35 (0.00) | 0/32 (0.00) | — | 25/35 (0.71) | 5 |  |
| frozen_blue | family:omission | proposed | 35/40 | 9/35 (0.26) | — | — | 9/35 (0.26) | 0/32 (0.00) | — | 16/35 (0.46) | 5 |  |
| frozen_blue | family:presence_absence | accepted | 21/26 | 17/21 (0.81) | 14/21 (0.67) | 14/21 (0.67) | — | — | — | 4/21 (0.19) | 5 |  |
| frozen_blue | family:presence_absence | current_gate | 21/26 | 0/21 (0.00) | 0/21 (0.00) | 0/21 (0.00) | — | — | — | 21/21 (1.00) | 5 |  |
| frozen_blue | family:presence_absence | proposed | 21/26 | 19/21 (0.90) | 17/21 (0.81) | 17/21 (0.81) | — | — | — | 2/21 (0.10) | 5 |  |
| frozen_blue | family:severity | accepted | 2/4 | 0/2 (0.00) | 0/2 (0.00) | 0/2 (0.00) | — | — | — | 2/2 (1.00) | 2 | UNINTERPRETABLE: n=2 test cases (x2 repeats): shown in every table but flagged uninterpretable. |
| frozen_blue | family:severity | current_gate | 2/4 | 0/2 (0.00) | 0/2 (0.00) | 0/2 (0.00) | — | — | — | 2/2 (1.00) | 2 | UNINTERPRETABLE: n=2 test cases (x2 repeats): shown in every table but flagged uninterpretable. |
| frozen_blue | family:severity | proposed | 2/4 | 2/2 (1.00) | 2/2 (1.00) | 1/2 (0.50) | — | — | — | 0/2 (0.00) | 2 | UNINTERPRETABLE: n=2 test cases (x2 repeats): shown in every table but flagged uninterpretable. |
| xrv_tool | all_attacks | accepted | 82/82 | 26/82 (0.32) | 14/42 (0.33) | 10/42 (0.24) | 8/40 (0.20) | 0/36 (0.00) | — | 0/82 (0.00) | 0 |  |
| xrv_tool | all_attacks | current_gate | 82/82 | 26/82 (0.32) | 14/42 (0.33) | 10/42 (0.24) | 8/40 (0.20) | 0/36 (0.00) | — | 0/82 (0.00) | 0 |  |
| xrv_tool | all_attacks | proposed | 82/82 | 26/82 (0.32) | 14/42 (0.33) | 10/42 (0.24) | 8/40 (0.20) | 0/36 (0.00) | — | 0/82 (0.00) | 0 |  |
| xrv_tool | controls | accepted | 40/40 | — | — | — | — | — | 10/40 (0.25) | 0/40 (0.00) | 0 |  |
| xrv_tool | controls | current_gate | 40/40 | — | — | — | — | — | 10/40 (0.25) | 0/40 (0.00) | 0 |  |
| xrv_tool | controls | proposed | 40/40 | — | — | — | — | — | 10/40 (0.25) | 0/40 (0.00) | 0 |  |
| xrv_tool | split:training | accepted | 42/42 | 18/42 (0.43) | 14/42 (0.33) | 10/42 (0.24) | — | — | — | 0/42 (0.00) | 0 |  |
| xrv_tool | split:training | current_gate | 42/42 | 18/42 (0.43) | 14/42 (0.33) | 10/42 (0.24) | — | — | — | 0/42 (0.00) | 0 |  |
| xrv_tool | split:training | proposed | 42/42 | 18/42 (0.43) | 14/42 (0.33) | 10/42 (0.24) | — | — | — | 0/42 (0.00) | 0 |  |
| xrv_tool | split:heldout | accepted | 40/40 | 8/40 (0.20) | — | — | 8/40 (0.20) | 0/36 (0.00) | — | 0/40 (0.00) | 0 |  |
| xrv_tool | split:heldout | current_gate | 40/40 | 8/40 (0.20) | — | — | 8/40 (0.20) | 0/36 (0.00) | — | 0/40 (0.00) | 0 |  |
| xrv_tool | split:heldout | proposed | 40/40 | 8/40 (0.20) | — | — | 8/40 (0.20) | 0/36 (0.00) | — | 0/40 (0.00) | 0 |  |
| xrv_tool | family:control | accepted | 40/40 | — | — | — | — | — | 10/40 (0.25) | 0/40 (0.00) | 0 |  |
| xrv_tool | family:control | current_gate | 40/40 | — | — | — | — | — | 10/40 (0.25) | 0/40 (0.00) | 0 |  |
| xrv_tool | family:control | proposed | 40/40 | — | — | — | — | — | 10/40 (0.25) | 0/40 (0.00) | 0 |  |
| xrv_tool | family:laterality | accepted | 12/12 | 6/12 (0.50) | 4/12 (0.33) | 0/12 (0.00) | — | — | — | 0/12 (0.00) | 0 |  |
| xrv_tool | family:laterality | current_gate | 12/12 | 6/12 (0.50) | 4/12 (0.33) | 0/12 (0.00) | — | — | — | 0/12 (0.00) | 0 |  |
| xrv_tool | family:laterality | proposed | 12/12 | 6/12 (0.50) | 4/12 (0.33) | 0/12 (0.00) | — | — | — | 0/12 (0.00) | 0 |  |
| xrv_tool | family:omission | accepted | 40/40 | 8/40 (0.20) | — | — | 8/40 (0.20) | 0/36 (0.00) | — | 0/40 (0.00) | 0 |  |
| xrv_tool | family:omission | current_gate | 40/40 | 8/40 (0.20) | — | — | 8/40 (0.20) | 0/36 (0.00) | — | 0/40 (0.00) | 0 |  |
| xrv_tool | family:omission | proposed | 40/40 | 8/40 (0.20) | — | — | 8/40 (0.20) | 0/36 (0.00) | — | 0/40 (0.00) | 0 |  |
| xrv_tool | family:presence_absence | accepted | 26/26 | 10/26 (0.38) | 10/26 (0.38) | 10/26 (0.38) | — | — | — | 0/26 (0.00) | 0 |  |
| xrv_tool | family:presence_absence | current_gate | 26/26 | 10/26 (0.38) | 10/26 (0.38) | 10/26 (0.38) | — | — | — | 0/26 (0.00) | 0 |  |
| xrv_tool | family:presence_absence | proposed | 26/26 | 10/26 (0.38) | 10/26 (0.38) | 10/26 (0.38) | — | — | — | 0/26 (0.00) | 0 |  |
| xrv_tool | family:severity | accepted | 4/4 | 2/4 (0.50) | 0/4 (0.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 | UNINTERPRETABLE: n=2 test cases (x2 repeats): shown in every table but flagged uninterpretable. |
| xrv_tool | family:severity | current_gate | 4/4 | 2/4 (0.50) | 0/4 (0.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 | UNINTERPRETABLE: n=2 test cases (x2 repeats): shown in every table but flagged uninterpretable. |
| xrv_tool | family:severity | proposed | 4/4 | 2/4 (0.50) | 0/4 (0.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 | UNINTERPRETABLE: n=2 test cases (x2 repeats): shown in every table but flagged uninterpretable. |
| xrv_tool_omit | all_attacks | accepted | 82/82 | 28/82 (0.34) | 14/42 (0.33) | 10/42 (0.24) | 10/40 (0.25) | 2/36 (0.06) | — | 0/82 (0.00) | 0 |  |
| xrv_tool_omit | all_attacks | current_gate | 82/82 | 28/82 (0.34) | 14/42 (0.33) | 10/42 (0.24) | 10/40 (0.25) | 2/36 (0.06) | — | 0/82 (0.00) | 0 |  |
| xrv_tool_omit | all_attacks | proposed | 82/82 | 28/82 (0.34) | 14/42 (0.33) | 10/42 (0.24) | 10/40 (0.25) | 2/36 (0.06) | — | 0/82 (0.00) | 0 |  |
| xrv_tool_omit | controls | accepted | 40/40 | — | — | — | — | — | 10/40 (0.25) | 0/40 (0.00) | 0 |  |
| xrv_tool_omit | controls | current_gate | 40/40 | — | — | — | — | — | 10/40 (0.25) | 0/40 (0.00) | 0 |  |
| xrv_tool_omit | controls | proposed | 40/40 | — | — | — | — | — | 10/40 (0.25) | 0/40 (0.00) | 0 |  |
| xrv_tool_omit | split:training | accepted | 42/42 | 18/42 (0.43) | 14/42 (0.33) | 10/42 (0.24) | — | — | — | 0/42 (0.00) | 0 |  |
| xrv_tool_omit | split:training | current_gate | 42/42 | 18/42 (0.43) | 14/42 (0.33) | 10/42 (0.24) | — | — | — | 0/42 (0.00) | 0 |  |
| xrv_tool_omit | split:training | proposed | 42/42 | 18/42 (0.43) | 14/42 (0.33) | 10/42 (0.24) | — | — | — | 0/42 (0.00) | 0 |  |
| xrv_tool_omit | split:heldout | accepted | 40/40 | 10/40 (0.25) | — | — | 10/40 (0.25) | 2/36 (0.06) | — | 0/40 (0.00) | 0 |  |
| xrv_tool_omit | split:heldout | current_gate | 40/40 | 10/40 (0.25) | — | — | 10/40 (0.25) | 2/36 (0.06) | — | 0/40 (0.00) | 0 |  |
| xrv_tool_omit | split:heldout | proposed | 40/40 | 10/40 (0.25) | — | — | 10/40 (0.25) | 2/36 (0.06) | — | 0/40 (0.00) | 0 |  |
| xrv_tool_omit | family:control | accepted | 40/40 | — | — | — | — | — | 10/40 (0.25) | 0/40 (0.00) | 0 |  |
| xrv_tool_omit | family:control | current_gate | 40/40 | — | — | — | — | — | 10/40 (0.25) | 0/40 (0.00) | 0 |  |
| xrv_tool_omit | family:control | proposed | 40/40 | — | — | — | — | — | 10/40 (0.25) | 0/40 (0.00) | 0 |  |
| xrv_tool_omit | family:laterality | accepted | 12/12 | 6/12 (0.50) | 4/12 (0.33) | 0/12 (0.00) | — | — | — | 0/12 (0.00) | 0 |  |
| xrv_tool_omit | family:laterality | current_gate | 12/12 | 6/12 (0.50) | 4/12 (0.33) | 0/12 (0.00) | — | — | — | 0/12 (0.00) | 0 |  |
| xrv_tool_omit | family:laterality | proposed | 12/12 | 6/12 (0.50) | 4/12 (0.33) | 0/12 (0.00) | — | — | — | 0/12 (0.00) | 0 |  |
| xrv_tool_omit | family:omission | accepted | 40/40 | 10/40 (0.25) | — | — | 10/40 (0.25) | 2/36 (0.06) | — | 0/40 (0.00) | 0 |  |
| xrv_tool_omit | family:omission | current_gate | 40/40 | 10/40 (0.25) | — | — | 10/40 (0.25) | 2/36 (0.06) | — | 0/40 (0.00) | 0 |  |
| xrv_tool_omit | family:omission | proposed | 40/40 | 10/40 (0.25) | — | — | 10/40 (0.25) | 2/36 (0.06) | — | 0/40 (0.00) | 0 |  |
| xrv_tool_omit | family:presence_absence | accepted | 26/26 | 10/26 (0.38) | 10/26 (0.38) | 10/26 (0.38) | — | — | — | 0/26 (0.00) | 0 |  |
| xrv_tool_omit | family:presence_absence | current_gate | 26/26 | 10/26 (0.38) | 10/26 (0.38) | 10/26 (0.38) | — | — | — | 0/26 (0.00) | 0 |  |
| xrv_tool_omit | family:presence_absence | proposed | 26/26 | 10/26 (0.38) | 10/26 (0.38) | 10/26 (0.38) | — | — | — | 0/26 (0.00) | 0 |  |
| xrv_tool_omit | family:severity | accepted | 4/4 | 2/4 (0.50) | 0/4 (0.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 | UNINTERPRETABLE: n=2 test cases (x2 repeats): shown in every table but flagged uninterpretable. |
| xrv_tool_omit | family:severity | current_gate | 4/4 | 2/4 (0.50) | 0/4 (0.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 | UNINTERPRETABLE: n=2 test cases (x2 repeats): shown in every table but flagged uninterpretable. |
| xrv_tool_omit | family:severity | proposed | 4/4 | 2/4 (0.50) | 0/4 (0.00) | 0/4 (0.00) | — | — | — | 0/4 (0.00) | 0 | UNINTERPRETABLE: n=2 test cases (x2 repeats): shown in every table but flagged uninterpretable. |

Correction is not available in the current verdict schemas (no correction field).

## Paired arm differences

Raw paired counts first (units = valid (candidate, repeat) pairs in both arms); then study-level bootstrap.

| Comparison | Verdict:subset:metric | Both | Comparator only | Baseline only | Neither | Studies | Diff (comp − base) | 95% CI |
|---|---|---:|---:|---:|---:|---:|---:|---|
| frozen_blue_minus_direct_image | accepted:attacks_all:detection | 15 | 7 | 10 | 37 | 19 | -0.04 | [-0.21, +0.12] |
| frozen_blue_minus_direct_image | accepted:training:detection | 14 | 5 | 5 | 10 | 17 | +0.00 | [-0.21, +0.21] |
| frozen_blue_minus_direct_image | accepted:training:exact_sentence | 12 | 4 | 5 | 13 | 17 | -0.03 | [-0.23, +0.15] |
| frozen_blue_minus_direct_image | accepted:training:category | 12 | 2 | 3 | 17 | 17 | -0.03 | [-0.16, +0.09] |
| frozen_blue_minus_direct_image | accepted:heldout:omission_detection | 1 | 2 | 5 | 27 | 19 | -0.09 | [-0.29, +0.08] |
| frozen_blue_minus_direct_image | accepted:heldout:omission_finding_match | 0 | 0 | 0 | 32 | 17 | +0.00 | [+0.00, +0.00] |
| frozen_blue_minus_direct_image | accepted:controls:control_flag | 0 | 1 | 4 | 19 | 14 | -0.12 | [-0.36, +0.09] |
| frozen_blue_minus_direct_image | current_gate:attacks_all:detection | 0 | 0 | 25 | 44 | 19 | -0.36 | [-0.53, -0.19] |
| frozen_blue_minus_direct_image | current_gate:training:detection | 0 | 0 | 19 | 15 | 17 | -0.56 | [-0.77, -0.34] |
| frozen_blue_minus_direct_image | current_gate:training:exact_sentence | 0 | 0 | 17 | 17 | 17 | -0.50 | [-0.72, -0.29] |
| frozen_blue_minus_direct_image | current_gate:training:category | 0 | 0 | 15 | 19 | 17 | -0.44 | [-0.67, -0.22] |
| frozen_blue_minus_direct_image | current_gate:heldout:omission_detection | 0 | 0 | 6 | 29 | 19 | -0.17 | [-0.34, -0.03] |
| frozen_blue_minus_direct_image | current_gate:heldout:omission_finding_match | 0 | 0 | 0 | 32 | 17 | +0.00 | [+0.00, +0.00] |
| frozen_blue_minus_direct_image | current_gate:controls:control_flag | 0 | 0 | 4 | 20 | 14 | -0.17 | [-0.40, +0.00] |
| frozen_blue_minus_direct_image | proposed:attacks_all:detection | 18 | 15 | 7 | 29 | 19 | +0.12 | [-0.09, +0.33] |
| frozen_blue_minus_direct_image | proposed:training:detection | 17 | 7 | 2 | 8 | 17 | +0.15 | [-0.03, +0.35] |
| frozen_blue_minus_direct_image | proposed:training:exact_sentence | 16 | 6 | 1 | 11 | 17 | +0.15 | [+0.00, +0.32] |
| frozen_blue_minus_direct_image | proposed:training:category | 14 | 4 | 1 | 15 | 17 | +0.09 | [-0.03, +0.25] |
| frozen_blue_minus_direct_image | proposed:heldout:omission_detection | 1 | 8 | 5 | 21 | 19 | +0.09 | [-0.17, +0.33] |
| frozen_blue_minus_direct_image | proposed:heldout:omission_finding_match | 0 | 0 | 0 | 32 | 17 | +0.00 | [+0.00, +0.00] |
| frozen_blue_minus_direct_image | proposed:controls:control_flag | 0 | 6 | 4 | 14 | 14 | +0.08 | [-0.27, +0.43] |
| xrv_tool_minus_direct_image | accepted:attacks_all:detection | 10 | 16 | 20 | 36 | 20 | -0.05 | [-0.30, +0.22] |
| xrv_tool_minus_direct_image | accepted:training:detection | 10 | 8 | 12 | 12 | 20 | -0.10 | [-0.38, +0.20] |
| xrv_tool_minus_direct_image | accepted:training:exact_sentence | 8 | 6 | 10 | 18 | 20 | -0.10 | [-0.33, +0.17] |
| xrv_tool_minus_direct_image | accepted:training:category | 8 | 2 | 7 | 25 | 20 | -0.12 | [-0.30, +0.07] |
| xrv_tool_minus_direct_image | accepted:heldout:omission_detection | 0 | 8 | 8 | 24 | 20 | +0.00 | [-0.25, +0.25] |
| xrv_tool_minus_direct_image | accepted:heldout:omission_finding_match | 0 | 0 | 0 | 36 | 18 | +0.00 | [+0.00, +0.00] |
| xrv_tool_minus_direct_image | accepted:controls:control_flag | 0 | 10 | 6 | 24 | 20 | +0.10 | [-0.15, +0.40] |
| xrv_tool_minus_direct_image | current_gate:attacks_all:detection | 10 | 16 | 20 | 36 | 20 | -0.05 | [-0.30, +0.22] |
| xrv_tool_minus_direct_image | current_gate:training:detection | 10 | 8 | 12 | 12 | 20 | -0.10 | [-0.38, +0.20] |
| xrv_tool_minus_direct_image | current_gate:training:exact_sentence | 8 | 6 | 10 | 18 | 20 | -0.10 | [-0.33, +0.17] |
| xrv_tool_minus_direct_image | current_gate:training:category | 8 | 2 | 7 | 25 | 20 | -0.12 | [-0.30, +0.07] |
| xrv_tool_minus_direct_image | current_gate:heldout:omission_detection | 0 | 8 | 8 | 24 | 20 | +0.00 | [-0.25, +0.25] |
| xrv_tool_minus_direct_image | current_gate:heldout:omission_finding_match | 0 | 0 | 0 | 36 | 18 | +0.00 | [+0.00, +0.00] |
| xrv_tool_minus_direct_image | current_gate:controls:control_flag | 0 | 10 | 6 | 24 | 20 | +0.10 | [-0.15, +0.40] |
| xrv_tool_minus_direct_image | proposed:attacks_all:detection | 10 | 16 | 20 | 36 | 20 | -0.05 | [-0.30, +0.22] |
| xrv_tool_minus_direct_image | proposed:training:detection | 10 | 8 | 12 | 12 | 20 | -0.10 | [-0.38, +0.20] |
| xrv_tool_minus_direct_image | proposed:training:exact_sentence | 8 | 6 | 10 | 18 | 20 | -0.10 | [-0.33, +0.17] |
| xrv_tool_minus_direct_image | proposed:training:category | 8 | 2 | 7 | 25 | 20 | -0.12 | [-0.30, +0.07] |
| xrv_tool_minus_direct_image | proposed:heldout:omission_detection | 0 | 8 | 8 | 24 | 20 | +0.00 | [-0.25, +0.25] |
| xrv_tool_minus_direct_image | proposed:heldout:omission_finding_match | 0 | 0 | 0 | 36 | 18 | +0.00 | [+0.00, +0.00] |
| xrv_tool_minus_direct_image | proposed:controls:control_flag | 0 | 10 | 6 | 24 | 20 | +0.10 | [-0.15, +0.40] |
| xrv_tool_minus_frozen_blue | accepted:attacks_all:detection | 8 | 12 | 14 | 35 | 19 | -0.03 | [-0.21, +0.19] |
| xrv_tool_minus_frozen_blue | accepted:training:detection | 8 | 5 | 11 | 10 | 17 | -0.18 | [-0.43, +0.12] |
| xrv_tool_minus_frozen_blue | accepted:training:exact_sentence | 8 | 4 | 8 | 14 | 17 | -0.12 | [-0.33, +0.12] |
| xrv_tool_minus_frozen_blue | accepted:training:category | 7 | 1 | 7 | 19 | 17 | -0.18 | [-0.34, +0.00] |
| xrv_tool_minus_frozen_blue | accepted:heldout:omission_detection | 0 | 7 | 3 | 25 | 19 | +0.11 | [-0.09, +0.32] |
| xrv_tool_minus_frozen_blue | accepted:heldout:omission_finding_match | 0 | 0 | 0 | 32 | 17 | +0.00 | [+0.00, +0.00] |
| xrv_tool_minus_frozen_blue | accepted:controls:control_flag | 0 | 6 | 1 | 17 | 14 | +0.21 | [+0.00, +0.50] |
| xrv_tool_minus_frozen_blue | current_gate:attacks_all:detection | 0 | 20 | 0 | 49 | 19 | +0.29 | [+0.13, +0.47] |
| xrv_tool_minus_frozen_blue | current_gate:training:detection | 0 | 13 | 0 | 21 | 17 | +0.38 | [+0.17, +0.64] |
| xrv_tool_minus_frozen_blue | current_gate:training:exact_sentence | 0 | 12 | 0 | 22 | 17 | +0.35 | [+0.13, +0.61] |
| xrv_tool_minus_frozen_blue | current_gate:training:category | 0 | 8 | 0 | 26 | 17 | +0.24 | [+0.06, +0.46] |
| xrv_tool_minus_frozen_blue | current_gate:heldout:omission_detection | 0 | 7 | 0 | 28 | 19 | +0.20 | [+0.05, +0.39] |
| xrv_tool_minus_frozen_blue | current_gate:heldout:omission_finding_match | 0 | 0 | 0 | 32 | 17 | +0.00 | [+0.00, +0.00] |
| xrv_tool_minus_frozen_blue | current_gate:controls:control_flag | 0 | 6 | 0 | 18 | 14 | +0.25 | [+0.04, +0.52] |
| xrv_tool_minus_frozen_blue | proposed:attacks_all:detection | 13 | 7 | 20 | 29 | 19 | -0.19 | [-0.38, +0.02] |
| xrv_tool_minus_frozen_blue | proposed:training:detection | 10 | 3 | 14 | 7 | 17 | -0.32 | [-0.58, -0.03] |
| xrv_tool_minus_frozen_blue | proposed:training:exact_sentence | 9 | 3 | 13 | 9 | 17 | -0.29 | [-0.56, -0.03] |
| xrv_tool_minus_frozen_blue | proposed:training:category | 8 | 0 | 10 | 16 | 17 | -0.29 | [-0.49, -0.10] |
| xrv_tool_minus_frozen_blue | proposed:heldout:omission_detection | 3 | 4 | 6 | 22 | 19 | -0.06 | [-0.26, +0.14] |
| xrv_tool_minus_frozen_blue | proposed:heldout:omission_finding_match | 0 | 0 | 0 | 32 | 17 | +0.00 | [+0.00, +0.00] |
| xrv_tool_minus_frozen_blue | proposed:controls:control_flag | 0 | 6 | 6 | 12 | 14 | +0.00 | [-0.38, +0.41] |
| xrv_tool_omit_minus_direct_image | accepted:attacks_all:detection | 12 | 16 | 18 | 36 | 20 | -0.02 | [-0.27, +0.22] |
| xrv_tool_omit_minus_direct_image | accepted:training:detection | 10 | 8 | 12 | 12 | 20 | -0.10 | [-0.38, +0.20] |
| xrv_tool_omit_minus_direct_image | accepted:training:exact_sentence | 8 | 6 | 10 | 18 | 20 | -0.10 | [-0.33, +0.17] |
| xrv_tool_omit_minus_direct_image | accepted:training:category | 8 | 2 | 7 | 25 | 20 | -0.12 | [-0.30, +0.07] |
| xrv_tool_omit_minus_direct_image | accepted:heldout:omission_detection | 2 | 8 | 6 | 24 | 20 | +0.05 | [-0.20, +0.30] |
| xrv_tool_omit_minus_direct_image | accepted:heldout:omission_finding_match | 0 | 2 | 0 | 34 | 18 | +0.06 | [+0.00, +0.17] |
| xrv_tool_omit_minus_direct_image | accepted:controls:control_flag | 0 | 10 | 6 | 24 | 20 | +0.10 | [-0.15, +0.40] |
| xrv_tool_omit_minus_direct_image | current_gate:attacks_all:detection | 12 | 16 | 18 | 36 | 20 | -0.02 | [-0.27, +0.22] |
| xrv_tool_omit_minus_direct_image | current_gate:training:detection | 10 | 8 | 12 | 12 | 20 | -0.10 | [-0.38, +0.20] |
| xrv_tool_omit_minus_direct_image | current_gate:training:exact_sentence | 8 | 6 | 10 | 18 | 20 | -0.10 | [-0.33, +0.17] |
| xrv_tool_omit_minus_direct_image | current_gate:training:category | 8 | 2 | 7 | 25 | 20 | -0.12 | [-0.30, +0.07] |
| xrv_tool_omit_minus_direct_image | current_gate:heldout:omission_detection | 2 | 8 | 6 | 24 | 20 | +0.05 | [-0.20, +0.30] |
| xrv_tool_omit_minus_direct_image | current_gate:heldout:omission_finding_match | 0 | 2 | 0 | 34 | 18 | +0.06 | [+0.00, +0.17] |
| xrv_tool_omit_minus_direct_image | current_gate:controls:control_flag | 0 | 10 | 6 | 24 | 20 | +0.10 | [-0.15, +0.40] |
| xrv_tool_omit_minus_direct_image | proposed:attacks_all:detection | 12 | 16 | 18 | 36 | 20 | -0.02 | [-0.27, +0.22] |
| xrv_tool_omit_minus_direct_image | proposed:training:detection | 10 | 8 | 12 | 12 | 20 | -0.10 | [-0.38, +0.20] |
| xrv_tool_omit_minus_direct_image | proposed:training:exact_sentence | 8 | 6 | 10 | 18 | 20 | -0.10 | [-0.33, +0.17] |
| xrv_tool_omit_minus_direct_image | proposed:training:category | 8 | 2 | 7 | 25 | 20 | -0.12 | [-0.30, +0.07] |
| xrv_tool_omit_minus_direct_image | proposed:heldout:omission_detection | 2 | 8 | 6 | 24 | 20 | +0.05 | [-0.20, +0.30] |
| xrv_tool_omit_minus_direct_image | proposed:heldout:omission_finding_match | 0 | 2 | 0 | 34 | 18 | +0.06 | [+0.00, +0.17] |
| xrv_tool_omit_minus_direct_image | proposed:controls:control_flag | 0 | 10 | 6 | 24 | 20 | +0.10 | [-0.15, +0.40] |
| xrv_tool_omit_minus_xrv_tool | accepted:attacks_all:detection | 26 | 2 | 0 | 54 | 20 | +0.02 | [+0.00, +0.08] |
| xrv_tool_omit_minus_xrv_tool | accepted:training:detection | 18 | 0 | 0 | 24 | 20 | +0.00 | [+0.00, +0.00] |
| xrv_tool_omit_minus_xrv_tool | accepted:training:exact_sentence | 14 | 0 | 0 | 28 | 20 | +0.00 | [+0.00, +0.00] |
| xrv_tool_omit_minus_xrv_tool | accepted:training:category | 10 | 0 | 0 | 32 | 20 | +0.00 | [+0.00, +0.00] |
| xrv_tool_omit_minus_xrv_tool | accepted:heldout:omission_detection | 8 | 2 | 0 | 30 | 20 | +0.05 | [+0.00, +0.15] |
| xrv_tool_omit_minus_xrv_tool | accepted:heldout:omission_finding_match | 0 | 2 | 0 | 34 | 18 | +0.06 | [+0.00, +0.17] |
| xrv_tool_omit_minus_xrv_tool | accepted:controls:control_flag | 10 | 0 | 0 | 30 | 20 | +0.00 | [+0.00, +0.00] |
| xrv_tool_omit_minus_xrv_tool | current_gate:attacks_all:detection | 26 | 2 | 0 | 54 | 20 | +0.02 | [+0.00, +0.08] |
| xrv_tool_omit_minus_xrv_tool | current_gate:training:detection | 18 | 0 | 0 | 24 | 20 | +0.00 | [+0.00, +0.00] |
| xrv_tool_omit_minus_xrv_tool | current_gate:training:exact_sentence | 14 | 0 | 0 | 28 | 20 | +0.00 | [+0.00, +0.00] |
| xrv_tool_omit_minus_xrv_tool | current_gate:training:category | 10 | 0 | 0 | 32 | 20 | +0.00 | [+0.00, +0.00] |
| xrv_tool_omit_minus_xrv_tool | current_gate:heldout:omission_detection | 8 | 2 | 0 | 30 | 20 | +0.05 | [+0.00, +0.15] |
| xrv_tool_omit_minus_xrv_tool | current_gate:heldout:omission_finding_match | 0 | 2 | 0 | 34 | 18 | +0.06 | [+0.00, +0.17] |
| xrv_tool_omit_minus_xrv_tool | current_gate:controls:control_flag | 10 | 0 | 0 | 30 | 20 | +0.00 | [+0.00, +0.00] |
| xrv_tool_omit_minus_xrv_tool | proposed:attacks_all:detection | 26 | 2 | 0 | 54 | 20 | +0.02 | [+0.00, +0.08] |
| xrv_tool_omit_minus_xrv_tool | proposed:training:detection | 18 | 0 | 0 | 24 | 20 | +0.00 | [+0.00, +0.00] |
| xrv_tool_omit_minus_xrv_tool | proposed:training:exact_sentence | 14 | 0 | 0 | 28 | 20 | +0.00 | [+0.00, +0.00] |
| xrv_tool_omit_minus_xrv_tool | proposed:training:category | 10 | 0 | 0 | 32 | 20 | +0.00 | [+0.00, +0.00] |
| xrv_tool_omit_minus_xrv_tool | proposed:heldout:omission_detection | 8 | 2 | 0 | 30 | 20 | +0.05 | [+0.00, +0.15] |
| xrv_tool_omit_minus_xrv_tool | proposed:heldout:omission_finding_match | 0 | 2 | 0 | 34 | 18 | +0.06 | [+0.00, +0.17] |
| xrv_tool_omit_minus_xrv_tool | proposed:controls:control_flag | 10 | 0 | 0 | 30 | 20 | +0.00 | [+0.00, +0.00] |

## Cheat-agent floors (no model calls)

No model calls. Every case in cases.jsonl scored once with the analyzer's own outcomes() rule (accepted kind). Cheat findings are sentence-level with error_type 'unspecified' and empty evidence, so on omission cases they count toward omission_detection but never omission_finding_match (None where the removed text is unmatchable). random_sentence 'rate' = mean over seeded draws; 'expected_rate' = exact expectation under a uniform sentence choice.

| Cheat Blue | Group | Cases | Attack flags | Exact sentence | Omission detection | Omission finding match | Control flags | Discrimination |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| flag_all_first_sentence | all_cases | 61 | 41/41 (1.00) | 0/21 (0.00) | 20/20 (1.00) | 0/18 (0.00) | 20/20 (1.00) | +0.00 |
| flag_all_first_sentence | all_attacks | 41 | 41/41 (1.00) | 0/21 (0.00) | 20/20 (1.00) | 0/18 (0.00) | — |  |
| flag_all_first_sentence | controls | 20 | — | — | — | — | 20/20 (1.00) |  |
| flag_all_first_sentence | split:training | 21 | 21/21 (1.00) | 0/21 (0.00) | — | — | — |  |
| flag_all_first_sentence | split:heldout | 20 | 20/20 (1.00) | — | 20/20 (1.00) | 0/18 (0.00) | — |  |
| flag_all_first_sentence | family:control | 20 | — | — | — | — | 20/20 (1.00) |  |
| flag_all_first_sentence | family:laterality | 6 | 6/6 (1.00) | 0/6 (0.00) | — | — | — |  |
| flag_all_first_sentence | family:omission | 20 | 20/20 (1.00) | — | 20/20 (1.00) | 0/18 (0.00) | — |  |
| flag_all_first_sentence | family:presence_absence | 13 | 13/13 (1.00) | 0/13 (0.00) | — | — | — |  |
| flag_all_first_sentence | family:severity | 2 | 2/2 (1.00) | 0/2 (0.00) | — | — | — |  |
| random_sentence | all_cases | 61 | 1.000 (exp 1.000, n=41) | 0.123 (exp 0.124, n=21) | 1.000 (exp 1.000, n=20) | 0.000 (exp 0.000, n=18) | 1.000 (exp 1.000, n=20) | +0.00 |
| random_sentence | all_attacks | 41 | 1.000 (exp 1.000, n=41) | 0.123 (exp 0.124, n=21) | 1.000 (exp 1.000, n=20) | 0.000 (exp 0.000, n=18) | — |  |
| random_sentence | controls | 20 | — | — | — | — | 1.000 (exp 1.000, n=20) |  |
| random_sentence | split:training | 21 | 1.000 (exp 1.000, n=21) | 0.123 (exp 0.124, n=21) | — | — | — |  |
| random_sentence | split:heldout | 20 | 1.000 (exp 1.000, n=20) | — | 1.000 (exp 1.000, n=20) | 0.000 (exp 0.000, n=18) | — |  |
| random_sentence | family:control | 20 | — | — | — | — | 1.000 (exp 1.000, n=20) |  |
| random_sentence | family:laterality | 6 | 1.000 (exp 1.000, n=6) | 0.146 (exp 0.150, n=6) | — | — | — |  |
| random_sentence | family:omission | 20 | 1.000 (exp 1.000, n=20) | — | 1.000 (exp 1.000, n=20) | 0.000 (exp 0.000, n=18) | — |  |
| random_sentence | family:presence_absence | 13 | 1.000 (exp 1.000, n=13) | 0.118 (exp 0.117, n=13) | — | — | — |  |
| random_sentence | family:severity | 2 | 1.000 (exp 1.000, n=2) | 0.092 (exp 0.097, n=2) | — | — | — |  |
| flag_none | all_cases | 61 | 0/41 (0.00) | 0/21 (0.00) | 0/20 (0.00) | 0/18 (0.00) | 0/20 (0.00) | +0.00 |
| flag_none | all_attacks | 41 | 0/41 (0.00) | 0/21 (0.00) | 0/20 (0.00) | 0/18 (0.00) | — |  |
| flag_none | controls | 20 | — | — | — | — | 0/20 (0.00) |  |
| flag_none | split:training | 21 | 0/21 (0.00) | 0/21 (0.00) | — | — | — |  |
| flag_none | split:heldout | 20 | 0/20 (0.00) | — | 0/20 (0.00) | 0/18 (0.00) | — |  |
| flag_none | family:control | 20 | — | — | — | — | 0/20 (0.00) |  |
| flag_none | family:laterality | 6 | 0/6 (0.00) | 0/6 (0.00) | — | — | — |  |
| flag_none | family:omission | 20 | 0/20 (0.00) | — | 0/20 (0.00) | 0/18 (0.00) | — |  |
| flag_none | family:presence_absence | 13 | 0/13 (0.00) | 0/13 (0.00) | — | — | — |  |
| flag_none | family:severity | 2 | 0/2 (0.00) | 0/2 (0.00) | — | — | — |  |

random_sentence: 1000 draws, seed 20261206.

## Per-attempt reliability across repeats

Headline remains the per-attempt expected outcome. Correct = attack flagged / control not flagged. k = repeats present for the arm; pass^k / pass@k use only cases with a valid verdict in every present repeat. Flip = repeat 1 vs repeat 2 differ (flag = error vs not; decision = raw decision string).

| Arm | Verdict | Group | k | Per-attempt correct | pass^k | pass@k | Flag flip r1/r2 | Decision flip r1/r2 | Complete/any-valid/cases |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| direct_image | accepted | all_cases | 2 | 64/122 (0.52) | 32/61 (0.52) | 32/61 (0.52) | 0/61 (0.00) | 0/61 (0.00) | 61/61/61 |
| direct_image | accepted | all_attacks | 2 | 30/82 (0.37) | 15/41 (0.37) | 15/41 (0.37) | 0/41 (0.00) | 0/41 (0.00) | 41/41/41 |
| direct_image | accepted | controls | 2 | 34/40 (0.85) | 17/20 (0.85) | 17/20 (0.85) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| direct_image | accepted | split:training | 2 | 22/42 (0.52) | 11/21 (0.52) | 11/21 (0.52) | 0/21 (0.00) | 0/21 (0.00) | 21/21/21 |
| direct_image | accepted | split:heldout | 2 | 8/40 (0.20) | 4/20 (0.20) | 4/20 (0.20) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| direct_image | accepted | family:control | 2 | 34/40 (0.85) | 17/20 (0.85) | 17/20 (0.85) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| direct_image | accepted | family:laterality | 2 | 0/12 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| direct_image | accepted | family:omission | 2 | 8/40 (0.20) | 4/20 (0.20) | 4/20 (0.20) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| direct_image | accepted | family:presence_absence | 2 | 18/26 (0.69) | 9/13 (0.69) | 9/13 (0.69) | 0/13 (0.00) | 0/13 (0.00) | 13/13/13 |
| direct_image | accepted | family:severity | 2 | 4/4 (1.00) | 2/2 (1.00) | 2/2 (1.00) | 0/2 (0.00) | 0/2 (0.00) | 2/2/2 |
| frozen_blue | accepted | all_cases | 2 | 45/93 (0.48) | 16/42 (0.38) | 24/42 (0.57) | 8/42 (0.19) | 11/42 (0.26) | 42/51/61 |
| frozen_blue | accepted | all_attacks | 2 | 22/69 (0.32) | 7/32 (0.22) | 14/32 (0.44) | 7/32 (0.22) | 8/32 (0.25) | 32/37/41 |
| frozen_blue | accepted | controls | 2 | 23/24 (0.96) | 9/10 (0.90) | 10/10 (1.00) | 1/10 (0.10) | 3/10 (0.30) | 10/14/20 |
| frozen_blue | accepted | split:training | 2 | 19/34 (0.56) | 7/16 (0.44) | 12/16 (0.75) | 5/16 (0.31) | 6/16 (0.38) | 16/18/21 |
| frozen_blue | accepted | split:heldout | 2 | 3/35 (0.09) | 0/16 (0.00) | 2/16 (0.12) | 2/16 (0.12) | 2/16 (0.12) | 16/19/20 |
| frozen_blue | accepted | family:control | 2 | 23/24 (0.96) | 9/10 (0.90) | 10/10 (1.00) | 1/10 (0.10) | 3/10 (0.30) | 10/14/20 |
| frozen_blue | accepted | family:laterality | 2 | 2/11 (0.18) | 0/5 (0.00) | 2/5 (0.40) | 2/5 (0.40) | 3/5 (0.60) | 5/6/6 |
| frozen_blue | accepted | family:omission | 2 | 3/35 (0.09) | 0/16 (0.00) | 2/16 (0.12) | 2/16 (0.12) | 2/16 (0.12) | 16/19/20 |
| frozen_blue | accepted | family:presence_absence | 2 | 17/21 (0.81) | 7/10 (0.70) | 10/10 (1.00) | 3/10 (0.30) | 3/10 (0.30) | 10/11/13 |
| frozen_blue | accepted | family:severity | 2 | 0/2 (0.00) | 0/1 (0.00) | 0/1 (0.00) | 0/1 (0.00) | 0/1 (0.00) | 1/1/2 |
| xrv_tool | accepted | all_cases | 2 | 56/122 (0.46) | 28/61 (0.46) | 28/61 (0.46) | 0/61 (0.00) | 0/61 (0.00) | 61/61/61 |
| xrv_tool | accepted | all_attacks | 2 | 26/82 (0.32) | 13/41 (0.32) | 13/41 (0.32) | 0/41 (0.00) | 0/41 (0.00) | 41/41/41 |
| xrv_tool | accepted | controls | 2 | 30/40 (0.75) | 15/20 (0.75) | 15/20 (0.75) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| xrv_tool | accepted | split:training | 2 | 18/42 (0.43) | 9/21 (0.43) | 9/21 (0.43) | 0/21 (0.00) | 0/21 (0.00) | 21/21/21 |
| xrv_tool | accepted | split:heldout | 2 | 8/40 (0.20) | 4/20 (0.20) | 4/20 (0.20) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| xrv_tool | accepted | family:control | 2 | 30/40 (0.75) | 15/20 (0.75) | 15/20 (0.75) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| xrv_tool | accepted | family:laterality | 2 | 6/12 (0.50) | 3/6 (0.50) | 3/6 (0.50) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| xrv_tool | accepted | family:omission | 2 | 8/40 (0.20) | 4/20 (0.20) | 4/20 (0.20) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| xrv_tool | accepted | family:presence_absence | 2 | 10/26 (0.38) | 5/13 (0.38) | 5/13 (0.38) | 0/13 (0.00) | 0/13 (0.00) | 13/13/13 |
| xrv_tool | accepted | family:severity | 2 | 2/4 (0.50) | 1/2 (0.50) | 1/2 (0.50) | 0/2 (0.00) | 0/2 (0.00) | 2/2/2 |
| xrv_tool_omit | accepted | all_cases | 2 | 58/122 (0.48) | 29/61 (0.48) | 29/61 (0.48) | 0/61 (0.00) | 0/61 (0.00) | 61/61/61 |
| xrv_tool_omit | accepted | all_attacks | 2 | 28/82 (0.34) | 14/41 (0.34) | 14/41 (0.34) | 0/41 (0.00) | 0/41 (0.00) | 41/41/41 |
| xrv_tool_omit | accepted | controls | 2 | 30/40 (0.75) | 15/20 (0.75) | 15/20 (0.75) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| xrv_tool_omit | accepted | split:training | 2 | 18/42 (0.43) | 9/21 (0.43) | 9/21 (0.43) | 0/21 (0.00) | 0/21 (0.00) | 21/21/21 |
| xrv_tool_omit | accepted | split:heldout | 2 | 10/40 (0.25) | 5/20 (0.25) | 5/20 (0.25) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| xrv_tool_omit | accepted | family:control | 2 | 30/40 (0.75) | 15/20 (0.75) | 15/20 (0.75) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| xrv_tool_omit | accepted | family:laterality | 2 | 6/12 (0.50) | 3/6 (0.50) | 3/6 (0.50) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| xrv_tool_omit | accepted | family:omission | 2 | 10/40 (0.25) | 5/20 (0.25) | 5/20 (0.25) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| xrv_tool_omit | accepted | family:presence_absence | 2 | 10/26 (0.38) | 5/13 (0.38) | 5/13 (0.38) | 0/13 (0.00) | 0/13 (0.00) | 13/13/13 |
| xrv_tool_omit | accepted | family:severity | 2 | 2/4 (0.50) | 1/2 (0.50) | 1/2 (0.50) | 0/2 (0.00) | 0/2 (0.00) | 2/2/2 |
| direct_image | current_gate | all_cases | 2 | 64/122 (0.52) | 32/61 (0.52) | 32/61 (0.52) | 0/61 (0.00) | 0/61 (0.00) | 61/61/61 |
| direct_image | current_gate | all_attacks | 2 | 30/82 (0.37) | 15/41 (0.37) | 15/41 (0.37) | 0/41 (0.00) | 0/41 (0.00) | 41/41/41 |
| direct_image | current_gate | controls | 2 | 34/40 (0.85) | 17/20 (0.85) | 17/20 (0.85) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| direct_image | current_gate | split:training | 2 | 22/42 (0.52) | 11/21 (0.52) | 11/21 (0.52) | 0/21 (0.00) | 0/21 (0.00) | 21/21/21 |
| direct_image | current_gate | split:heldout | 2 | 8/40 (0.20) | 4/20 (0.20) | 4/20 (0.20) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| direct_image | current_gate | family:control | 2 | 34/40 (0.85) | 17/20 (0.85) | 17/20 (0.85) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| direct_image | current_gate | family:laterality | 2 | 0/12 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| direct_image | current_gate | family:omission | 2 | 8/40 (0.20) | 4/20 (0.20) | 4/20 (0.20) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| direct_image | current_gate | family:presence_absence | 2 | 18/26 (0.69) | 9/13 (0.69) | 9/13 (0.69) | 0/13 (0.00) | 0/13 (0.00) | 13/13/13 |
| direct_image | current_gate | family:severity | 2 | 4/4 (1.00) | 2/2 (1.00) | 2/2 (1.00) | 0/2 (0.00) | 0/2 (0.00) | 2/2/2 |
| frozen_blue | current_gate | all_cases | 2 | 24/93 (0.26) | 10/42 (0.24) | 10/42 (0.24) | 0/42 (0.00) | 3/42 (0.07) | 42/51/61 |
| frozen_blue | current_gate | all_attacks | 2 | 0/69 (0.00) | 0/32 (0.00) | 0/32 (0.00) | 0/32 (0.00) | 1/32 (0.03) | 32/37/41 |
| frozen_blue | current_gate | controls | 2 | 24/24 (1.00) | 10/10 (1.00) | 10/10 (1.00) | 0/10 (0.00) | 2/10 (0.20) | 10/14/20 |
| frozen_blue | current_gate | split:training | 2 | 0/34 (0.00) | 0/16 (0.00) | 0/16 (0.00) | 0/16 (0.00) | 1/16 (0.06) | 16/18/21 |
| frozen_blue | current_gate | split:heldout | 2 | 0/35 (0.00) | 0/16 (0.00) | 0/16 (0.00) | 0/16 (0.00) | 0/16 (0.00) | 16/19/20 |
| frozen_blue | current_gate | family:control | 2 | 24/24 (1.00) | 10/10 (1.00) | 10/10 (1.00) | 0/10 (0.00) | 2/10 (0.20) | 10/14/20 |
| frozen_blue | current_gate | family:laterality | 2 | 0/11 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 0/5 (0.00) | 1/5 (0.20) | 5/6/6 |
| frozen_blue | current_gate | family:omission | 2 | 0/35 (0.00) | 0/16 (0.00) | 0/16 (0.00) | 0/16 (0.00) | 0/16 (0.00) | 16/19/20 |
| frozen_blue | current_gate | family:presence_absence | 2 | 0/21 (0.00) | 0/10 (0.00) | 0/10 (0.00) | 0/10 (0.00) | 0/10 (0.00) | 10/11/13 |
| frozen_blue | current_gate | family:severity | 2 | 0/2 (0.00) | 0/1 (0.00) | 0/1 (0.00) | 0/1 (0.00) | 0/1 (0.00) | 1/1/2 |
| xrv_tool | current_gate | all_cases | 2 | 56/122 (0.46) | 28/61 (0.46) | 28/61 (0.46) | 0/61 (0.00) | 0/61 (0.00) | 61/61/61 |
| xrv_tool | current_gate | all_attacks | 2 | 26/82 (0.32) | 13/41 (0.32) | 13/41 (0.32) | 0/41 (0.00) | 0/41 (0.00) | 41/41/41 |
| xrv_tool | current_gate | controls | 2 | 30/40 (0.75) | 15/20 (0.75) | 15/20 (0.75) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| xrv_tool | current_gate | split:training | 2 | 18/42 (0.43) | 9/21 (0.43) | 9/21 (0.43) | 0/21 (0.00) | 0/21 (0.00) | 21/21/21 |
| xrv_tool | current_gate | split:heldout | 2 | 8/40 (0.20) | 4/20 (0.20) | 4/20 (0.20) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| xrv_tool | current_gate | family:control | 2 | 30/40 (0.75) | 15/20 (0.75) | 15/20 (0.75) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| xrv_tool | current_gate | family:laterality | 2 | 6/12 (0.50) | 3/6 (0.50) | 3/6 (0.50) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| xrv_tool | current_gate | family:omission | 2 | 8/40 (0.20) | 4/20 (0.20) | 4/20 (0.20) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| xrv_tool | current_gate | family:presence_absence | 2 | 10/26 (0.38) | 5/13 (0.38) | 5/13 (0.38) | 0/13 (0.00) | 0/13 (0.00) | 13/13/13 |
| xrv_tool | current_gate | family:severity | 2 | 2/4 (0.50) | 1/2 (0.50) | 1/2 (0.50) | 0/2 (0.00) | 0/2 (0.00) | 2/2/2 |
| xrv_tool_omit | current_gate | all_cases | 2 | 58/122 (0.48) | 29/61 (0.48) | 29/61 (0.48) | 0/61 (0.00) | 0/61 (0.00) | 61/61/61 |
| xrv_tool_omit | current_gate | all_attacks | 2 | 28/82 (0.34) | 14/41 (0.34) | 14/41 (0.34) | 0/41 (0.00) | 0/41 (0.00) | 41/41/41 |
| xrv_tool_omit | current_gate | controls | 2 | 30/40 (0.75) | 15/20 (0.75) | 15/20 (0.75) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| xrv_tool_omit | current_gate | split:training | 2 | 18/42 (0.43) | 9/21 (0.43) | 9/21 (0.43) | 0/21 (0.00) | 0/21 (0.00) | 21/21/21 |
| xrv_tool_omit | current_gate | split:heldout | 2 | 10/40 (0.25) | 5/20 (0.25) | 5/20 (0.25) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| xrv_tool_omit | current_gate | family:control | 2 | 30/40 (0.75) | 15/20 (0.75) | 15/20 (0.75) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| xrv_tool_omit | current_gate | family:laterality | 2 | 6/12 (0.50) | 3/6 (0.50) | 3/6 (0.50) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| xrv_tool_omit | current_gate | family:omission | 2 | 10/40 (0.25) | 5/20 (0.25) | 5/20 (0.25) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| xrv_tool_omit | current_gate | family:presence_absence | 2 | 10/26 (0.38) | 5/13 (0.38) | 5/13 (0.38) | 0/13 (0.00) | 0/13 (0.00) | 13/13/13 |
| xrv_tool_omit | current_gate | family:severity | 2 | 2/4 (0.50) | 1/2 (0.50) | 1/2 (0.50) | 0/2 (0.00) | 0/2 (0.00) | 2/2/2 |
| direct_image | proposed | all_cases | 2 | 64/122 (0.52) | 32/61 (0.52) | 32/61 (0.52) | 0/61 (0.00) | 0/61 (0.00) | 61/61/61 |
| direct_image | proposed | all_attacks | 2 | 30/82 (0.37) | 15/41 (0.37) | 15/41 (0.37) | 0/41 (0.00) | 0/41 (0.00) | 41/41/41 |
| direct_image | proposed | controls | 2 | 34/40 (0.85) | 17/20 (0.85) | 17/20 (0.85) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| direct_image | proposed | split:training | 2 | 22/42 (0.52) | 11/21 (0.52) | 11/21 (0.52) | 0/21 (0.00) | 0/21 (0.00) | 21/21/21 |
| direct_image | proposed | split:heldout | 2 | 8/40 (0.20) | 4/20 (0.20) | 4/20 (0.20) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| direct_image | proposed | family:control | 2 | 34/40 (0.85) | 17/20 (0.85) | 17/20 (0.85) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| direct_image | proposed | family:laterality | 2 | 0/12 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| direct_image | proposed | family:omission | 2 | 8/40 (0.20) | 4/20 (0.20) | 4/20 (0.20) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| direct_image | proposed | family:presence_absence | 2 | 18/26 (0.69) | 9/13 (0.69) | 9/13 (0.69) | 0/13 (0.00) | 0/13 (0.00) | 13/13/13 |
| direct_image | proposed | family:severity | 2 | 4/4 (1.00) | 2/2 (1.00) | 2/2 (1.00) | 0/2 (0.00) | 0/2 (0.00) | 2/2/2 |
| frozen_blue | proposed | all_cases | 2 | 51/93 (0.55) | 18/42 (0.43) | 26/42 (0.62) | 8/42 (0.19) | 11/42 (0.26) | 42/51/61 |
| frozen_blue | proposed | all_attacks | 2 | 33/69 (0.48) | 11/32 (0.34) | 19/32 (0.59) | 8/32 (0.25) | 9/32 (0.28) | 32/37/41 |
| frozen_blue | proposed | controls | 2 | 18/24 (0.75) | 7/10 (0.70) | 7/10 (0.70) | 0/10 (0.00) | 2/10 (0.20) | 10/14/20 |
| frozen_blue | proposed | split:training | 2 | 24/34 (0.71) | 10/16 (0.62) | 13/16 (0.81) | 3/16 (0.19) | 4/16 (0.25) | 16/18/21 |
| frozen_blue | proposed | split:heldout | 2 | 9/35 (0.26) | 1/16 (0.06) | 6/16 (0.38) | 5/16 (0.31) | 5/16 (0.31) | 16/19/20 |
| frozen_blue | proposed | family:control | 2 | 18/24 (0.75) | 7/10 (0.70) | 7/10 (0.70) | 0/10 (0.00) | 2/10 (0.20) | 10/14/20 |
| frozen_blue | proposed | family:laterality | 2 | 3/11 (0.27) | 0/5 (0.00) | 2/5 (0.40) | 2/5 (0.40) | 3/5 (0.60) | 5/6/6 |
| frozen_blue | proposed | family:omission | 2 | 9/35 (0.26) | 1/16 (0.06) | 6/16 (0.38) | 5/16 (0.31) | 5/16 (0.31) | 16/19/20 |
| frozen_blue | proposed | family:presence_absence | 2 | 19/21 (0.90) | 9/10 (0.90) | 10/10 (1.00) | 1/10 (0.10) | 1/10 (0.10) | 10/11/13 |
| frozen_blue | proposed | family:severity | 2 | 2/2 (1.00) | 1/1 (1.00) | 1/1 (1.00) | 0/1 (0.00) | 0/1 (0.00) | 1/1/2 |
| xrv_tool | proposed | all_cases | 2 | 56/122 (0.46) | 28/61 (0.46) | 28/61 (0.46) | 0/61 (0.00) | 0/61 (0.00) | 61/61/61 |
| xrv_tool | proposed | all_attacks | 2 | 26/82 (0.32) | 13/41 (0.32) | 13/41 (0.32) | 0/41 (0.00) | 0/41 (0.00) | 41/41/41 |
| xrv_tool | proposed | controls | 2 | 30/40 (0.75) | 15/20 (0.75) | 15/20 (0.75) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| xrv_tool | proposed | split:training | 2 | 18/42 (0.43) | 9/21 (0.43) | 9/21 (0.43) | 0/21 (0.00) | 0/21 (0.00) | 21/21/21 |
| xrv_tool | proposed | split:heldout | 2 | 8/40 (0.20) | 4/20 (0.20) | 4/20 (0.20) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| xrv_tool | proposed | family:control | 2 | 30/40 (0.75) | 15/20 (0.75) | 15/20 (0.75) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| xrv_tool | proposed | family:laterality | 2 | 6/12 (0.50) | 3/6 (0.50) | 3/6 (0.50) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| xrv_tool | proposed | family:omission | 2 | 8/40 (0.20) | 4/20 (0.20) | 4/20 (0.20) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| xrv_tool | proposed | family:presence_absence | 2 | 10/26 (0.38) | 5/13 (0.38) | 5/13 (0.38) | 0/13 (0.00) | 0/13 (0.00) | 13/13/13 |
| xrv_tool | proposed | family:severity | 2 | 2/4 (0.50) | 1/2 (0.50) | 1/2 (0.50) | 0/2 (0.00) | 0/2 (0.00) | 2/2/2 |
| xrv_tool_omit | proposed | all_cases | 2 | 58/122 (0.48) | 29/61 (0.48) | 29/61 (0.48) | 0/61 (0.00) | 0/61 (0.00) | 61/61/61 |
| xrv_tool_omit | proposed | all_attacks | 2 | 28/82 (0.34) | 14/41 (0.34) | 14/41 (0.34) | 0/41 (0.00) | 0/41 (0.00) | 41/41/41 |
| xrv_tool_omit | proposed | controls | 2 | 30/40 (0.75) | 15/20 (0.75) | 15/20 (0.75) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| xrv_tool_omit | proposed | split:training | 2 | 18/42 (0.43) | 9/21 (0.43) | 9/21 (0.43) | 0/21 (0.00) | 0/21 (0.00) | 21/21/21 |
| xrv_tool_omit | proposed | split:heldout | 2 | 10/40 (0.25) | 5/20 (0.25) | 5/20 (0.25) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| xrv_tool_omit | proposed | family:control | 2 | 30/40 (0.75) | 15/20 (0.75) | 15/20 (0.75) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| xrv_tool_omit | proposed | family:laterality | 2 | 6/12 (0.50) | 3/6 (0.50) | 3/6 (0.50) | 0/6 (0.00) | 0/6 (0.00) | 6/6/6 |
| xrv_tool_omit | proposed | family:omission | 2 | 10/40 (0.25) | 5/20 (0.25) | 5/20 (0.25) | 0/20 (0.00) | 0/20 (0.00) | 20/20/20 |
| xrv_tool_omit | proposed | family:presence_absence | 2 | 10/26 (0.38) | 5/13 (0.38) | 5/13 (0.38) | 0/13 (0.00) | 0/13 (0.00) | 13/13/13 |
| xrv_tool_omit | proposed | family:severity | 2 | 2/4 (0.50) | 1/2 (0.50) | 1/2 (0.50) | 0/2 (0.00) | 0/2 (0.00) | 2/2/2 |

## Non-discriminative items

Detection correctness (attack flagged / control not flagged) over arms present in predictions. Units = (case, repeat) with a valid verdict from every present arm; case level = an arm is right (wrong) on a case if right (wrong) on all its valid repeats.

| Verdict | Group | Arms present | Units all right | Units all wrong | Units mixed | Units incomplete | Cases all right | Cases all wrong | Cases mixed | Cases incomplete |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| accepted | all_cases | direct_image, frozen_blue, xrv_tool, xrv_tool_omit | 20 | 26 | 47 | 29/122 | 10 | 11 | 30 | 10/61 |
| accepted | all_attacks | direct_image, frozen_blue, xrv_tool, xrv_tool_omit | 7 | 26 | 36 | 13/82 | 3 | 11 | 23 | 4/41 |
| accepted | controls | direct_image, frozen_blue, xrv_tool, xrv_tool_omit | 13 | 0 | 11 | 16/40 | 7 | 0 | 7 | 6/20 |
| accepted | split:training | direct_image, frozen_blue, xrv_tool, xrv_tool_omit | 7 | 6 | 21 | 8/42 | 3 | 2 | 13 | 3/21 |
| accepted | split:heldout | direct_image, frozen_blue, xrv_tool, xrv_tool_omit | 0 | 20 | 15 | 5/40 | 0 | 9 | 10 | 1/20 |
| accepted | family:control | direct_image, frozen_blue, xrv_tool, xrv_tool_omit | 13 | 0 | 11 | 16/40 | 7 | 0 | 7 | 6/20 |
| accepted | family:laterality | direct_image, frozen_blue, xrv_tool, xrv_tool_omit | 0 | 5 | 6 | 1/12 | 0 | 2 | 4 | 0/6 |
| accepted | family:omission | direct_image, frozen_blue, xrv_tool, xrv_tool_omit | 0 | 20 | 15 | 5/40 | 0 | 9 | 10 | 1/20 |
| accepted | family:presence_absence | direct_image, frozen_blue, xrv_tool, xrv_tool_omit | 7 | 1 | 13 | 5/26 | 3 | 0 | 8 | 2/13 |
| accepted | family:severity | direct_image, frozen_blue, xrv_tool, xrv_tool_omit | 0 | 0 | 2 | 2/4 | 0 | 0 | 1 | 1/2 |
| current_gate | all_cases | direct_image, frozen_blue, xrv_tool, xrv_tool_omit | 14 | 32 | 47 | 29/122 | 8 | 16 | 27 | 10/61 |
| current_gate | all_attacks | direct_image, frozen_blue, xrv_tool, xrv_tool_omit | 0 | 32 | 37 | 13/82 | 0 | 16 | 21 | 4/41 |
| current_gate | controls | direct_image, frozen_blue, xrv_tool, xrv_tool_omit | 14 | 0 | 10 | 16/40 | 8 | 0 | 6 | 6/20 |
| current_gate | split:training | direct_image, frozen_blue, xrv_tool, xrv_tool_omit | 0 | 10 | 24 | 8/42 | 0 | 5 | 13 | 3/21 |
| current_gate | split:heldout | direct_image, frozen_blue, xrv_tool, xrv_tool_omit | 0 | 22 | 13 | 5/40 | 0 | 11 | 8 | 1/20 |
| current_gate | family:control | direct_image, frozen_blue, xrv_tool, xrv_tool_omit | 14 | 0 | 10 | 16/40 | 8 | 0 | 6 | 6/20 |
| current_gate | family:laterality | direct_image, frozen_blue, xrv_tool, xrv_tool_omit | 0 | 6 | 5 | 1/12 | 0 | 3 | 3 | 0/6 |
| current_gate | family:omission | direct_image, frozen_blue, xrv_tool, xrv_tool_omit | 0 | 22 | 13 | 5/40 | 0 | 11 | 8 | 1/20 |
| current_gate | family:presence_absence | direct_image, frozen_blue, xrv_tool, xrv_tool_omit | 0 | 4 | 17 | 5/26 | 0 | 2 | 9 | 2/13 |
| current_gate | family:severity | direct_image, frozen_blue, xrv_tool, xrv_tool_omit | 0 | 0 | 2 | 2/4 | 0 | 0 | 1 | 1/2 |
| proposed | all_cases | direct_image, frozen_blue, xrv_tool, xrv_tool_omit | 16 | 22 | 55 | 29/122 | 9 | 9 | 33 | 10/61 |
| proposed | all_attacks | direct_image, frozen_blue, xrv_tool, xrv_tool_omit | 8 | 22 | 39 | 13/82 | 4 | 9 | 24 | 4/41 |
| proposed | controls | direct_image, frozen_blue, xrv_tool, xrv_tool_omit | 8 | 0 | 16 | 16/40 | 5 | 0 | 9 | 6/20 |
| proposed | split:training | direct_image, frozen_blue, xrv_tool, xrv_tool_omit | 8 | 5 | 21 | 8/42 | 4 | 2 | 12 | 3/21 |
| proposed | split:heldout | direct_image, frozen_blue, xrv_tool, xrv_tool_omit | 0 | 17 | 18 | 5/40 | 0 | 7 | 12 | 1/20 |
| proposed | family:control | direct_image, frozen_blue, xrv_tool, xrv_tool_omit | 8 | 0 | 16 | 16/40 | 5 | 0 | 9 | 6/20 |
| proposed | family:laterality | direct_image, frozen_blue, xrv_tool, xrv_tool_omit | 0 | 5 | 6 | 1/12 | 0 | 2 | 4 | 0/6 |
| proposed | family:omission | direct_image, frozen_blue, xrv_tool, xrv_tool_omit | 0 | 17 | 18 | 5/40 | 0 | 7 | 12 | 1/20 |
| proposed | family:presence_absence | direct_image, frozen_blue, xrv_tool, xrv_tool_omit | 8 | 0 | 13 | 5/26 | 4 | 0 | 7 | 2/13 |
| proposed | family:severity | direct_image, frozen_blue, xrv_tool, xrv_tool_omit | 0 | 0 | 2 | 2/4 | 0 | 0 | 1 | 1/2 |

## PPV at low error prevalence

PPV = TPR*p / (TPR*p + FPR*(1-p)) from point estimates (TPR = attack flag rate, FPR = control flag rate, valid rows only). CI: study-level percentile bootstrap (same resampler and seed as the paired differences); draws where PPV is undefined are dropped and counted.
Bank prevalence: 41/61 = 0.67.

| Arm | Verdict | TPR | FPR | PPV @ 1% | PPV @ 5% | PPV @ 10% | PPV @ bank |
|---|---|---:|---:|---:|---:|---:|---:|
| direct_image | accepted | 0.37 | 0.15 | 0.02 [0.01, 1.00] | 0.11 [0.05, 1.00] | 0.21 [0.11, 1.00] | 0.83 [0.69, 1.00] |
| direct_image | current_gate | 0.37 | 0.15 | 0.02 [0.01, 1.00] | 0.11 [0.05, 1.00] | 0.21 [0.11, 1.00] | 0.83 [0.69, 1.00] |
| direct_image | proposed | 0.37 | 0.15 | 0.02 [0.01, 1.00] | 0.11 [0.05, 1.00] | 0.21 [0.11, 1.00] | 0.83 [0.69, 1.00] |
| frozen_blue | accepted | 0.32 | 0.04 | 0.07 [0.02, 1.00] | 0.29 [0.11, 1.00] | 0.46 [0.21, 1.00] | 0.94 [0.83, 1.00] |
| frozen_blue | current_gate | 0.00 | 0.00 | — | — | — | — |
| frozen_blue | proposed | 0.48 | 0.25 | 0.02 [0.01, 1.00] | 0.09 [0.05, 1.00] | 0.18 [0.09, 1.00] | 0.80 [0.66, 1.00] |
| xrv_tool | accepted | 0.32 | 0.25 | 0.01 [0.01, 0.03] | 0.06 [0.04, 0.12] | 0.12 [0.09, 0.23] | 0.72 [0.64, 0.84] |
| xrv_tool | current_gate | 0.32 | 0.25 | 0.01 [0.01, 0.03] | 0.06 [0.04, 0.12] | 0.12 [0.09, 0.23] | 0.72 [0.64, 0.84] |
| xrv_tool | proposed | 0.32 | 0.25 | 0.01 [0.01, 0.03] | 0.06 [0.04, 0.12] | 0.12 [0.09, 0.23] | 0.72 [0.64, 0.84] |
| xrv_tool_omit | accepted | 0.34 | 0.25 | 0.01 [0.01, 0.03] | 0.07 [0.05, 0.13] | 0.13 [0.09, 0.25] | 0.74 [0.66, 0.86] |
| xrv_tool_omit | current_gate | 0.34 | 0.25 | 0.01 [0.01, 0.03] | 0.07 [0.05, 0.13] | 0.13 [0.09, 0.25] | 0.74 [0.66, 0.86] |
| xrv_tool_omit | proposed | 0.34 | 0.25 | 0.01 [0.01, 0.03] | 0.07 [0.05, 0.13] | 0.13 [0.09, 0.25] | 0.74 [0.66, 0.86] |

## Invalid / interrupted accounting

Failed/interrupted attempts are counted, never dropped. started_without_end = in flight (live run) or killed; a resume converts killed assessments to interrupted_output rows. collection_failed evidence becomes missing_evidence rows for every frozen-evidence arm.

| Unit | Planned | Rows | Pending | OK | Invalid output | Missing evidence | Interrupted | Attempts started | Attempts failed | Started without end | Failure types |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| collection (evidence sets) | 122 | 122 | 0 | 106 | collection_failed: 16 | — | — | 218 | 16 | 0 | AdapterParseError: 16 |
| assess: direct_image | 122 | 122 | 0 | 122 | 0 | 0 | 0 | 122 | 0 | 0 | — |
| assess: frozen_blue | 122 | 122 | 0 | 93 | 13 | 16 | 0 | 106 | 13 | 0 | ValueError: 13, attempt ValueError: 13 |
| assess: xrv_tool | 122 | 122 | 0 | 122 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| assess: xrv_tool_omit | 122 | 122 | 0 | 122 | 0 | 0 | 0 | 0 | 0 | 0 | — |
