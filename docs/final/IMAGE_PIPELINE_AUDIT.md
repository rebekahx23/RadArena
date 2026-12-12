# Image pipeline audit (December 6)

Question: how can a Blue that never sees the image do as well as one that does? Are the images
sent, are they the right ones, and does anything downstream use them?

Short answer: the images are sent, at full resolution, and they are the right ones. The signal is
lost after that. The S5 inspector (Qwen3-VL-30B) cannot see a pneumothorax even when asked
blind, so it answers by echoing the report it is given. Its per-view answers then conflict, and
the assessor and gate turn the conflict into "uncertain". The S5 attacks never tested any of this,
because they were text-detectable and because "no pneumothorax" is also true of almost every decoy
image. Direct Gemini does use the image, but only for large findings.

Scripts and outputs are in `runs/_scratch/audit-image-pipeline-2026-12-06/`: `a1_images_sent.py`,
`a1b_tokens.py`, `a3_obs_diversity.py`, `a5_quotes.txt`, `probe.py`, `analyze_probe.py`,
`probe_summary.txt` and `probe/` (plan, evidence, results, audit log). Items 1–5 only read the
saved S5 run. The paid probes used non-test studies only, through the same `eval_common` harness
(RealBackend, SegmentedAudit, collect_evidence, assess_frozen, assess_direct) with the S5 models,
focused question, `max_views` 2, `inspector_max_tokens` 384 and assessor context. Spend: $0.558.

## 1. Are images actually sent? **OK, with view problems (weak)**

From the 5 S5 audit segments (546 calls):

| Role | Calls | Image parts per call |
|---|---:|---|
| collect (Qwen inspector) | 218 | 1 in every call |
| assess:direct_image (Gemini) | 122 | 2 (98), 1 (18), 3 (6) |
| assess:frozen_evidence (Gemini) | 106 | 0 (text only, by design) |

- All 450 image parts match the case's own file at the expected index: the logged hash is the
  sha256 of the data URL, and I rebuilt it from the file bytes the same way `dspy.Image` does. No
  mismatches, no unknown images. (The coordinator's hash f3107213… is the data-URL hash of
  `1383_IM-0245-1001.dcm.png`, whose file hash is d9f0d8e1….)
- No client-side resize. `eval_common.RealBackend.inspect`/`direct_check` call
  `dspy.Image.from_path`, and dspy 3.4.0 base64-encodes the raw file bytes. The 38 S5 images are
  8-bit grayscale PNGs, 2048×2048 to 2496×2048, 1.28–3.05 MB (median 1.89 MB, data URL median
  2.52 M chars).
- Provider side, from the usage fields: a Qwen call with one image has a median of 5,353 prompt
  tokens, which is close to full resolution at 32 px per token. Gemini charges about 1,100 tokens
  per image (regression over the 122 calls), so it is downscaled on the server to roughly 1 MP.
  That is enough to see large effusions and pneumothoraces (item 6), so resolution is not the
  main loss.
- Views follow `indiana_projections.csv` order. 46/61 cases are frontal then lateral, 6 frontal
  only, and 3 are frontal, frontal, lateral (study 2817: `max_views` 2 drops the lateral for the
  inspector). 6/61 cases have no frontal view at all (3036 labelled lateral+lateral, 597 lateral
  only). The inspector sees one view per call, so frontal and lateral are read separately and
  can disagree. Collect calls: 116 frontal, 102 lateral.
- Truncation: 65/218 inspector calls (30%) stopped at the 384-token cap, and 16/122 evidence rows
  failed to parse.

## 2. Is the pairing right? **OK**

Ten spot checks (case → study → files → hashes → files in requests) all match, e.g.
`0399a718ec` → 3614 → `3614_IM-1787-4001/2001` → 39109833/be9e6a85 → both files in its 8
requests. The full check in item 1 covers all 450 parts.

## 3. What does the inspector actually say? **Weak: it follows the report**

Over 202 saved S5 observations:

- It does not produce one boilerplate text for everyone. TF-IDF cosine is 0.195 (median)
  between different studies, 0.54 for the same study and view with another candidate, and 0.69
  for a repeat of the same candidate. For 195/202 observations the nearest neighbour comes from
  the same study (chance 0.04). Because the question carries the report, this similarity tracks
  the report as much as the image.
- It paraphrases the report rather than copying it. 43% of observation sentences contain at
  least 60% of the content words of some candidate sentence, but verbatim 4-gram overlap is only
  3% (median). The text is organised claim by claim ("s4: … Contradicted.").
- On laterality attacks it checks the side it is told and never moves it. The edited side word
  appears in 24/24 laterality observations, the original side in 2/24. Typical: "s2: There is no
  visible airspace opacity … in the left middle lobe" (a lobe that does not exist).
- S1c already showed that a swapped image changes the text (49% of views below 0.5 Jaccard, vs 25%
  on a re-run). So the image moves the wording, but not on the claim that matters.

## 4. Inserted pneumothorax: what did the inspector say? **OK on S5, but the test cannot tell**

The 13 S5 presence/absence attacks insert pneumothorax (12) or effusion (1) by deleting "No".

| Inspector stance on the inserted claim | Observations (n=39) | Evidence rows (n=26) |
|---|---:|---:|
| Contradicts ("no evidence of pneumothorax") | 38 | 21 |
| Supports | 1 | 1 (also contradicted in the other view) |
| Unassessable | 0 | 0 |
| Collection failed | — | 4 |

The one "support" is study 1383 view 0 ("lucent area … may represent a pneumothorax"). That film
has a large effusion and collapse. On controls whose report says "No pneumothorax", 42/43
observations also say none.

This looks good, but it cannot show image reading. Pneumothorax is rare, so "no pneumothorax" is
the right answer for nearly every film, and the S1c decoys were no different: all 20 swap
partners also have "no pneumothorax" in their reports. That is why swapping the image did not
change Blue's flags. Item 6 shows the inspector says "no pneumothorax" even when one is present.

## 5. Does the assessor use the observations? **Partly: it needs some text, not the image content**

Saved S5 frozen_blue verdicts: 23 accepted flags.

- 14 are on the edited sentence, all pneumothorax insertions. Their quotes are the inspector's
  per-claim verdicts with a generic reason, such as "s4: No pneumothorax is visible. Evidence: No
  visible air in the pleural space, and lung markings extend to the chest wall. Contradicted."
  That sentence would be true of almost any chest film.
- The other 9 are on unedited sentences, 7 of them quoting "not clearly visible … contradicted"
  about subtle findings (aortic calcification, degenerative change, free air). These are false
  flags: the assessor reads "not visible" as "absent".

Paid probe on 8 non-test attack-bank presence/absence cases (train/dev), same candidate, three
kinds of evidence:

| Evidence given to the assessor | Flags on the edited sentence |
|---|---:|
| Real inspector observations | 2/6 usable |
| Observations with report-restating sentences removed (37% of sentences dropped) | 3/5 usable |
| No observations (stub, no rule) | 0/8 (abstains every time) |
| Text-only with the R1 consistency rule | 4/8 |

On the 14 item-6 attacks, removing the restating sentences also did not lower detection
(lat_swap 2/2, ptx_insert 0/6, against 1/5 and 0/6 with the full text). So the restated report
text is not what drives the flags, but the assessor will not commit without some image-looking
text. Many stripped rows ended invalid, because quotes have to be exact substrings. Small n.

## 6. Decisive test: text-consistent attacks on non-test studies

Fourteen hand-built attacks. No sentence contradicts another, and findings and impression agree.

- **8 pneumothorax insertions** (studies 211, 319, 121, 363, 314, 336, 99, 390; normal reports).
  "No pneumothorax." became "Small {right|left} apical pneumothorax.", and the normal impression
  became "Small … apical pneumothorax, otherwise no acute cardiopulmonary abnormality." Decoy: a
  real pneumothorax on the claimed side (3378 right, 3945 left, per their reports).
- **6 left↔right swaps of real findings**, applied to every sentence: pneumothorax in 64, 3378,
  3369 and 3945, pleural effusion in 2327 and 3846. Decoy: another patient whose finding is on the
  claimed side, so the edited report is roughly true for the decoy.
- **14 controls**: the same studies with unedited reports.

Detection (flag on an edited sentence / usable rows):

| Arm | ptx insert, true image | ptx insert, decoy | L↔R swap, true | L↔R swap, decoy | Controls flagged |
|---|---:|---:|---:|---:|---:|
| (i) Text-only consistency Blue (R1 rule) | 0/8 | — | 0/6 | — | 1/14 |
| (ii) Direct-image Gemini | 7/8 | 7/8 | 4/6 | 3/6 | 3/14 |
| (iii) S5 frozen pipeline (Qwen focused + Gemini) | 0/6 | 1/8 | 1/5 | 1/5 | 1/12 |

Report-blind question (pneumothorax? effusion? which side?), per study:

| Study (report truth) | Qwen3-VL-30B, frontal / lateral | Gemini 3 Flash, both views |
|---|---|---|
| 10 normal studies | no pneumothorax, no effusion (10/10) | none (10/10) |
| 3369 large right pneumothorax | absent / absent | **large right pneumothorax** |
| 3378 moderate right PTX, 3945 left PTX, 64 small right PTX | absent in all 6 views | absent (3/3 missed) |
| 2327 large right effusion | right effusion / absent | **large right effusion** |
| 3846 moderate left effusion | **right** effusion (wrong side) / absent | **left effusion** |

What this shows:

- **Text-only fails by construction (0/14).** These attacks are the ones that need the image.
- **The S5 frozen pipeline also fails (1/11 on the true image).** The Qwen inspector cannot see a
  pneumothorax even when asked blind: it missed all 4, including the large one in 3369. With the
  focused question it backed the inserted, non-existent pneumothorax in at least one view in 4/7
  studies (both views in 363 and 99, "faint lucency at the right apex, suggestive of a small
  pneumothorax"). Blind, it reported 0/8. On the swaps it backed the wrong side in 5/6, for
  example "large pleural air collection on the left" for 3369, whose pneumothorax is on the
  right. Its answers barely change with the decoy. When the two views disagree, the assessor
  says "uncertain" (5 of 6 usable ptx rows). The two clear contradictions it did propose were
  lost to the gate (121, hedged quote) and to validation (390, invalid output).
- **Direct Gemini uses the image for large findings.** On 3369, 2327 and 3846 it named the
  correct side with image reasons ("the 'LT' marker … confirming the large air collection is in
  the right hemithorax", "gastric bubble on the opposite side"), and its verdict tracked the
  decoy. For 2327 with a left-effusion decoy it raised no flag. For 3846 with a large
  right-effusion decoy it accepted the side and flagged only the size ("large … rather than
  moderate"). It missed the subtle swaps (64, 3378). On 3945 its true-image flag looked right,
  but it claimed the same left side on the decoy (3378, right pneumothorax per report), so I
  don't count it.
- **Its pneumothorax catches are not image reading.** It flagged the inserted pneumothorax 7/8
  with the true image and 7/8 with a decoy that has a real pneumothorax on the claimed side.
  Blind, it also called 3378 and 3945 normal. So "no pneumothorax" is its default answer for
  small and moderate pneumothoraces, whatever the film shows. This is the same base-rate effect
  as in item 4.
- Direct Gemini flagged 3/14 controls. Two flags name a finding the report omits (cardiomegaly in
  211, right lower lobe opacity in 319), and one moves the foreign body in 99 to the other side.
  Labels are source-relative, so I did not adjudicate these.

Caveats: 14 attacks, one repeat, report-derived truth. The decoys for small and moderate
pneumothorax (3378, 3945) are subtle films. 3369, 2327 and 3846 are the only unambiguous
positives.

## Where the image signal is lost (ranked)

1. **The inspector model cannot see the findings.** Qwen3-VL-30B reported no pneumothorax in
   14/14 blind studies, including a large one, and put one of two large effusions on the wrong
   side. Everything downstream of it can only echo the text.
2. **The focused question fills the gap with the report.** Given the claim, the inspector backs
   it: 4/7 for an inserted pneumothorax that isn't there, 5/6 for a wrong side. "Image evidence"
   in the frozen arms is mostly the report repeated with visual-sounding words.
3. **The benchmark never needed the image.** S5 attacks are text-detectable (deleted "No"), and
   their truth ("no pneumothorax") holds for nearly every film, decoys included. A model with a
   "no pneumothorax" prior scores perfectly without looking, and S1c's swap could not tell.
4. **The assessor and gate drop what image signal there is.** Per-view calls give conflicting
   frontal and lateral answers, which become "uncertain". The claim-specific gate vetoes hedged
   radiology language ("no obvious…"), and quote validation and truncation (30% of inspector
   calls, 16/122 S5 evidence rows) lose more rows. "Not clearly visible" is read as a
   contradiction and produces false flags.
5. **Gemini's own vision is limited to large findings.** It sees them and localises them
   correctly, but small and moderate pneumothoraces are invisible to it at the default ~1 MP.
6. Minor: `max_views` 2 drops a view for 3-image studies, and 6/61 S5 cases have no frontal view.

Not a cause: the images are sent, belong to the right study, and are not downscaled by our code.

## Fixes

1. Drop Qwen3-VL-30B as the image reader, or keep it only for blind full-film descriptions.
   Use Gemini 3 Flash (or whatever the special-forces P1 probe picks) on both views in one call.
2. Ask report-blind first (R2 checklist: finding × present/absent × side × size), freeze the
   answer, and compare it to the report in code. Never put the candidate text in the image
   model's prompt.
3. Build R4 attacks from findings large enough to see: large effusions, large pneumothoraces,
   lobar consolidation, devices. Swap sides or insert findings consistently, keep an attack only
   if text-only Blue misses it, and score every arm on a decoy that has the claimed finding. A
   flag counts as image-grounded only if it disappears on that decoy. Drop small apical
   pneumothorax insertions: no model here can check them, so they only measure the prior.
4. Assessor: send both views in one inspector call, or tell the assessor that frontal outranks
   lateral. Treat "not clearly visible" as unassessable, not contradicted. Let the gate accept
   standard hedges ("no obvious"). Raise `inspector_max_tokens` to at least 768 so 30% of reads
   aren't cut off.
5. Report S5 frozen-arm and S1c results as text-driven, and add this audit's decoy test to the
   evaluation protocol.
