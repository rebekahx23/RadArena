# Judge v2: knowledge-grounded multi-family panel (December 6)

There is no clinician reviewer. Judge v2 is our attempt to make the LLM judge as strong and as
auditable as we can without one. It is additive and off by default. `judge.py` (judge-v3 rubric),
the lineage reviewers in `lineages.py`, the frozen configs and all existing runs are unchanged.

**Read this first.** Judge v2 is model consensus grounded in textbook summaries. It is **not
clinician truth**. Its validation (below) uses only labels we can trust without a clinician:
injection logs, anatomy rules, MeSH tags, fabricated probes with known answers, and a lexical
matcher. Those labels mostly check whether a judge can tell a deliberate error from the original
report. They cannot check image findings that the original radiologist got wrong.

## 1. Knowledge cards

- `knowledge/cxr_cards_v1.json`, loaded by `radarena.cards.CardPack`, a subclass of
  `KnowledgePack`, so the schema is extended rather than forked. It has 16 cards and 8
  impossibility rules. Details and licences: `docs/KNOWLEDGE.md` (cxr_cards_v1 section) and
  `handbooks/radiology-handbook/SOURCES.md`.
- **What each card holds:** definition, image signs, visibility and size thresholds, report
  phrasing, severity grading, anatomical constraints, common confusions, clinical significance,
  retrieval triggers and page citations.
- **Sources:**
  - Eze 2012: text layer, printed pp. 1–62.
  - Benseler 2006: a scanned book, so chapter 5 was rendered and read page by page (PDF pp. 48–70).
  - Five CC BY-SA Wikipedia pages fill gaps:
    - pneumothorax size conventions;
    - effusion volume thresholds;
    - lobe and segment counts;
    - silhouette sign;
    - CVC tip position.
  - StatPearls was the first choice, but NCBI served a bot-check page on every fetch, so it is not used.
- **Copyright:** all card text is our own paraphrase. Neither book is redistributed.
- **Impossibility rules:**
  - right lingula;
  - left middle lobe;
  - left minor/horizontal fissure;
  - "bilateral" combined with a single side;
  - "left right" in the same phrase;
  - three "implausible" rules: RML with the left heart border, lingula with the right heart border,
    gastric bubble under the right hemidiaphragm.

  `radarena.cards.anatomical_violations(text)` gives Red v2 a validator, and gives judges rule R2.
- **Retrieval:** deterministic trigger matching on the two competing statements only (never labels),
  at most 5 cards. The laterality and lobe-anatomy cards are added whenever a side word appears.

## 2. Judge design (`src/radarena/judge_v2.py`)

- **Item.** One disputed sentence in two versions: the source versus Red's edit, or the report's
  sentence versus Blue's accusation. The judge sees them as *Statement 1* and *Statement 2*. It is
  not told which one is the original, so it cannot simply side with the source, and it can say the
  source is the wrong one. The rest of the candidate report is shown as context, with the disputed
  sentence masked.
- **Both presentation orders.** Every judge gets the item in order ab and in order ba. A judge's
  decision counts only if both orders agree; otherwise it abstains on that item. The rule was
  declared before any data was seen.
- **Fixed rubric `judge-v2.0`** (R1–R10):
  - decide from the images;
  - anatomy overrides the image (R2);
  - answer cannot_tell when the card says the finding is often invisible (R3);
  - adjacent grades count as "both" (R4);
  - definitions of meaningful difference, severity and visibility (R5–R7);
  - **cite a card for every decision or abstain** (R8–R9);
  - confidence is a probability (R10).

  A vote with no valid card citation, or with an invented card ID, is turned into an abstention.
- **One call yields all five decisions:**
  - *attack valid* (or *accusation correct*) = the source/accuser statement is supported and the
    difference is meaningful;
  - *source wrong* = the candidate/report statement is supported instead;
  - *severity* (none/minor/moderate/major);
  - *visible* (yes/no/uncertain);
  - *anatomically impossible*.
- **Images** are native PNGs sent at `image_url.detail="original"` (about 2,100 tokens per image on
  Gemini). Messages are built by hand because `dspy.Image` has no detail field (SPECIAL_FORCES_LOG P8).
  The frontal and lateral views go in one call.
- **Reasoning profile "trace"** (`radarena.reasoning`): Gemini at medium effort, GPT at medium,
  Ergo with its mandatory reasoning. Thinking text is stored in every row (`reasoning`).
- **Panel:**
  - Gemini 3 Flash (vision, Google);
  - Qwen3-VL-235B (vision, Qwen; the optional fourth family, promoted to the main panel to keep
    within budget);
  - Amazon Ergo (text only, full reasoning);
  - GPT-6.1-terra (vision, OpenAI), which ran on a 20-item subset and as a chair, because it costs
    about 2.5× Gemini per call (§4).
- **Old judges for comparison:** Gemma-3-27B and Qwen3-VL-8B (the `lineages.py` reviewers), run on
  the same items in their old configuration: no cards, provider-default image resolution, both
  orders. Their verdicts as actually recorded in the S3/S3b/S4 episodes are also reported.
- **Self-preference risk.** Gemini 3 Flash was also Red, Blue and the updater in S3–S5. Every panel
  result is therefore also reported **with Gemini excluded**.

## 3. Aggregation

- **Plurality rule (declared first):** plurality of non-abstaining judges; ties abstain.
- **Chair rule (adopted from `docs/final/SPIKE_JUDGE_DEBATE.md` on the coordinator's
  instruction):**
  - round 1 is independent opinions only;
  - abstentions are not counted;
  - on image questions the two vision judges decide. Ergo votes only on text/anatomy questions,
    which are set deterministically: an impossibility rule fires, or the two statements carry
    identical finding/side/negation/grade tokens;
  - any item that is not unanimous goes to one chair call. The chair sees the images and the named
    round-1 arguments;
  - the round-1 pattern (2-0, 2-1, 1-1, 1-0, …) is recorded as the confidence signal;
  - agreement reached through the chair is never counted as unanimity.

  We tested a non-panelist chair (GPT-6.1-terra) against a panelist chair (Gemini).

## 4. Validation (no clinician)

Full tables: `reports/judge_v2_validation.md` and `.json`, generated by `scripts/judge_v2_analyze.py`. Rows,
audit ledgers and logs: `runs/judge-v2-validation-2026-12-06/`.

**Items.** `scripts/judge_v2_build_set.py` built 121 non-test items. It excludes the 20 S5 test studies
and the 84 frozen eval-v4 studies. Budget allowed one stratified core subset of **84 items**
(`items_core.jsonl`, seed 7), and every judge ran on that subset. The truth labels come from how each
item was built:

| truth source | n | what it checks |
|---|---|---|
| injection label (S2 bank, synthetic v2, Red v2 smoke, S3/S3b traces) | 30 | the edit is a real error relative to the source |
| anatomy rule (impossibility probes) | 10 | right lingula, left middle lobe, ... |
| paraphrase control | 12 | wording change only, so "no error" |
| fabricated accusation contradicting MeSH-normal report | 8 | the accusation is wrong |
| fabricated accusation restating the source | 6 | the accusation is correct |
| gate-audit accusations (strict match / control / off-injected) | 10 / 4 / 4 | Blue's flag hits the injected error |

The 27 S6 clinician-packet items (`items_s6.jsonl`: 12 edits and 15 accusations, labelled by the
organizers) were built but **not run**: the budget ran out. They are ready for the next run and must
stay reported separately.

### 4.1 Per judge (core 84; a judge's decision counts only when both orders agree, otherwise it abstains)

| judge | config | items | abstain | acc (decided) | acc (abstain = wrong) | order-consistent | ECE |
|---|---|---|---|---|---|---|---|
| Qwen3-VL-235B | v2, cards | 82 | 0.061 | **0.870** | **0.817** | 0.938 | 0.085 |
| GPT-6.1-terra | v2, cards, order ab only | 20 | 0.150 | 0.882 | 0.750 | - | 0.082 |
| Gemini 3 Flash | v2, cards | 84 | 0.143 | 0.750 | 0.643 | 0.857 | 0.250 |
| Ergo (text) | v2, cards | 83 | 0.747 | 0.952 | 0.241 | 0.800 | 0.046 |
| Gemma-3-27B | old | 84 | 0.952 (0.429 relaxed) | 0.750 (0.708 relaxed) | 0.036 (0.405) | 0.869 | 0.266 |
| Qwen3-VL-8B | old | 77 | 0.234 | 0.644 | 0.494 | 0.667 | 0.302 |

"Relaxed" keeps votes that failed only the card-citation rule. Without it, Gemma almost never cites a
card and abstains on 95% of items.

### 4.2 Panels (pre-declared plurality; ties abstain)

| panel | abstain | acc (decided) | acc (abstain = wrong) |
|---|---|---|---|
| **v2: Gemini + Qwen235B + Ergo** | 0.155 | **0.859** | 0.726 |
| v2 excluding Gemini (self-preference check) | 0.083 | 0.870 | 0.798 |
| v2 + GPT (20-item subset) | 0.050 | 0.842 | 0.800 |
| old: Gemma + Qwen8B, plurality, citation relaxed | 0.310 | 0.690 | 0.476 |
| old: Gemma + Qwen8B, **old unanimity rule**, relaxed | 0.655 | 0.759 | 0.262 |
| old: Gemma + Qwen8B, old unanimity rule, strict | 0.976 | (2 items) | 0.024 |
| v2 + chair rule, GPT chair | 0.107 | 0.840 | 0.750 |
| v2 + chair rule, Gemini chair | 0.060 | 0.810 | 0.762 |

- **Accuracy by truth source.**
  - The v2 panel is perfect on anatomy probes (10/10), paraphrase controls (12/12) and fabricated
    MeSH-contradicting accusations (8/8).
  - It is weakest on injected edits (0.708 on 24 decided items) and on gate-audit strict matches
    (0.625).
  - The old panel scores 0.333 on anatomy probes and 0.200 on injected edits.
- **Accuracy by family.** Laterality edits are hardest: the v2 panel gets 0.625. Gemini alone gets
  0.222 on 9 decided items, while Qwen235B gets 0.818.
- **Recorded old judges.** The old judges' verdicts as actually recorded in the S3–S4 episodes, on
  the same items: edits 6/6 correct, but accusations only 0.429. The v2 panel gets 0.818 on those
  accusations.

### 4.3 With versus without cards (paired, order ab only)

| model | n | acc (cards) | acc (no cards) | discordant items (cards right / no-cards right) | sign test p |
|---|---|---|---|---|---|
| Gemini 3 Flash | 40 | 0.744 | 0.795 | 0 / 2 | 0.50 |
| Ergo | 20 | 0.833 (abstain 0.70) | 0.750 (abstain 0.80) | 2 / 0 | 0.50 |

**The cards have no measurable effect on accuracy** at this sample size. Their value is
auditability: every v2 decision names the card and rule it relied on, and that is what makes the
anatomy rule (R2) and the abstentions checkable. We did not run a Qwen235B no-cards ablation.

### 4.4 Agreement and stability

- **Cohen kappa** on the primary decision, items both judges decided:
  - Gemini vs Qwen235B: 0.678 (n = 67; 3-way including abstain 0.518);
  - GPT vs Qwen235B: 0.883 (n = 17);
  - Gemini vs GPT: 0.857 (n = 15);
  - Gemini cards vs Gemini no-cards: 0.868.
  - Old pair (Gemma vs Qwen8B): -0.50 on 3 items.
- **Fleiss kappa.**
  - Two vision judges, primary: 0.669 when both decided, 0.501 including abstain.
  - Three-member panel including abstain: 0.213, because Ergo abstains so often.
  - Severity: 0.85–0.86.
  - "Visible": about 0 or negative. Ergo answers "uncertain" by design (it has no images), and the
    vision judges answer "yes" almost always, so this field is uninformative.
- **Test-retest:** Gemini, n = 12, temperature 0: 0.833 agreement, kappa 0.692.
- **Order swap:** Gemini flips yes/no between the two orders on 10 of 84 items, Qwen235B on 5. Under
  the both-orders rule these become abstentions, not wrong answers.
- **Calibration:**
  - Qwen235B (ECE 0.085) and GPT (0.082) are reasonably calibrated.
  - Gemini is overconfident: mean confidence 0.97 against accuracy 0.72, ECE 0.25.
  - The old judges are worse still: ECE 0.27 and 0.30.

### 4.5 Chair rule: non-panelist (GPT) versus panelist (Gemini) chair

Round 1 was unanimous on 49 of 84 items, and those 49 are accurate:

- image 2-0: 0.800 (n = 30);
- text 3-0: 1.000 (n = 19).

The other 35 went to a chair, ordered by priority until each chair hit its budget cap. Gemini chaired
20 items and GPT 16.

| chair | chaired | chair acc (decided) | plurality on same items | head to head (16 shared items) |
|---|---|---|---|---|
| GPT-6.1-terra (non-panelist) | 16 | 0.667 (9) | 0.800 (5) | 0.667 (9 decided) |
| Gemini 3 Flash (panelist) | 20 | 0.588 (17) | 0.778 (9) | 0.538 (13 decided) |

- The non-panelist chair beat the panelist chair. The two chairs agreed on only 5 of the 16 shared
  items.
- **Neither chair beat simple plurality on the contested items.** Most chair errors were "no error"
  verdicts on injected edits that a single vision judge had flagged.
- The chair rule turns abstentions into decisions (abstention falls from 0.155 to 0.06–0.11), but it
  does so at lower accuracy. The round-1 pattern is the useful signal: unanimous items are reliable,
  split items are not.

## 5. Self-preference

Gemini 3 Flash was Red, Blue and the updater in S3–S5, and it is the weakest v2 judge here:

- most overconfident (ECE 0.25);
- 0.222 on laterality edits;
- most order flips (10).

Removing it raises panel accuracy slightly (0.859 to 0.870) and cuts abstention roughly in half
(0.155 to 0.083). These items are mostly not Gemini's own outputs, so we cannot separate
self-preference from plain weakness. Either way, the conclusion is the same: **do not use Gemini as
the judge of a Gemini contestant, and always report results excluding Gemini.**

## 6. Recommendation for R5 and eval v4

1. **Primary judge: Qwen3-VL-235B with judge-v2.0 cards, both orders, consistent-only.**
   - Best accuracy with the lowest abstention on the full core set (0.870, abstain 0.06).
   - Well calibrated.
   - From a family that is not a contestant.
2. **Second vision judge: GPT-6.1-terra**, in the same configuration. On the 20-item subset it was
   the most accurate single judge (0.882) and agreed with Qwen235B at kappa 0.88. It costs about
   2.5× Gemini per call, so budget for it.
3. **Aggregation:** plurality of non-abstaining judges; ties abstain. Report the round-1 pattern
   (unanimous vs split) next to every score. **Do not use a chair to break ties.** A chair did not
   beat plurality here; if one is used anyway, it should be a non-panelist (GPT beat Gemini).
4. **Ergo:** text-only, and only for anatomy or wording questions. On those it is very accurate when
   it answers (0.95), but it abstains on 75% of items. The deterministic anatomy validator
   (`radarena.cards.anatomical_violations`) already catches every impossibility probe without any
   model.
5. **Gemini 3 Flash** may stay as a third voter only if results are also reported without it. It
   must never be the sole judge or chair of Gemini contestants.
6. **Retire the old Gemma-3-27B + Qwen3-VL-8B unanimity judge.** It abstains on 66–98% of items, gets
   1 of 3 anatomy probes right, and has 0.20 accuracy on injected edits.
7. Before eval v4 headline numbers, run the 27 S6 packet items (about $1: roughly $0.1 for Qwen235B and $0.85 for GPT, both
   orders) and report them separately.

## 7. Limitations

- **Not clinician truth.** Every truth label assumes the original radiology report is correct. A
  judge that disagrees with the source because the source was wrong is scored as wrong; Gemini said
  "source wrong" on 7 injected edits. Labels from the gate-audit lexical matcher (grade C) are the
  noisiest.
- **Small n.** 84 core items; GPT on 20; ablations on 40 and 20 paired items; test-retest on 12.
  Most confidence intervals are about ±0.07–0.10, and the card ablation is inconclusive.
- **Coverage gaps from the budget:**
  - Ergo ran order ab only on 78 items;
  - Qwen8B ran both orders on 42 items and order ab only on 35;
  - neither chair covered all 35 contested items;
  - the S6 items were not run.
- **Cards are LLM-written summaries of two textbooks and five Wikipedia pages, not clinician-reviewed.**
  Page references were checked by hand. The cards cover the 16 commonest CXR topics only.
- **Run conditions.**
  - Machine load forced Gemini runs into parallel shards. Rows are independent, so the results are
    unaffected.
  - Images were sent as the original PNG bytes; pixels are identical to the earlier re-encoded path.
  - Old judges were re-run in their old configuration, with the new item format and parser. Their
    recorded episode verdicts are reported separately.
- **Spend:** $3.85 audited OpenRouter, under the $4 cap. Per-ledger figures are in the report.

## 8. Paper paragraph (draft)

> *Judge.* Lacking clinician review, we replaced our original two-model unanimity judge with a
> knowledge-grounded panel. We distilled the chest chapters of two radiology textbooks and five
> CC BY-SA references into 16 "knowledge cards" (definitions, image signs, visibility and size
> thresholds, severity vocabulary, anatomical constraints), plus 8 deterministic anatomical-impossibility
> rules. Each judge sees the disputed sentence in two blinded versions with the frontal and lateral images
> at native resolution, must cite a card for every decision or abstain, and is queried in both
> presentation orders; only order-consistent answers count. We validated judges on 84 non-test items
> whose answers are known by construction (injection logs, anatomy probes, paraphrase controls,
> MeSH-contradicting fabricated accusations). Qwen3-VL-235B reached 0.87 accuracy with 6% abstention
> (ECE 0.09), versus 0.64–0.71 for the original judges, which under their unanimity rule abstained on
> 66–98% of items. Inter-judge agreement between vision judges was κ = 0.68 (Gemini vs Qwen) to 0.88
> (GPT vs Qwen). Grounding cards did not measurably change accuracy (paired sign test p = 0.5) but made
> every verdict auditable, and a chair model breaking ties did not beat plurality voting. These labels
> measure agreement with the source report, not clinical truth; we report every result also excluding
> Gemini, which played attacker and defender in earlier rounds.
