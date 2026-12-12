# Spike: should the judges debate? (December 6)

Quick spike written in the style of SPECIAL_FORCES_LOG. Code, frozen items, rows, audit ledgers and the full analyzer
output are in `runs/_scratch/spike-judge-debate-2026-12-06/` (start with `final/results.md`). No commits. No src/ file
was edited.

## Question

The judges decide three things that have no clinician to check them: whether an attack is a real clinical error,
whether Blue's accusation is right, and whether a claim can be seen on the image. Judge v2 uses three model families.
Should they **debate in a committee room** before voting, or should **each judge decide alone** and we aggregate the
votes? We measured this against known truth.

## Grounding (all citations checked on arXiv, December 6)

- Du et al. 2023, *Improving Factuality and Reasoning in Language Models through Multiagent Debate* (arXiv:2305.14325).
  In this protocol agents answer, read each other's answers and revise over rounds. Our conditions B and C follow it.
- Irving, Christiano and Amodei 2018, *AI safety via debate* (arXiv:1805.00899), and Khan et al. 2024, *Debating with
  More Persuasive LLMs Leads to More Truthful Answers* (arXiv:2402.06782). Both argue that adversarial debate helps a
  **weaker, less-informed judge** find the truth. Ergo is our text-only judge, which is the analogue of that weaker judge.
  Condition D (devil's advocate) is our cheap adversarial variant.
- Smit et al. 2023/24, *Should we be going MAD? A Look at Multi-Agent Debate Strategies for LLMs* (arXiv:2311.17371).
  They find debate does not reliably beat self-consistency or ensembling. Choi, Zhu and Li 2025, *Debate or Vote*
  (arXiv:2508.17536, NeurIPS 2025), find that majority voting explains most of debate's gains: in their model, debate
  alone is a martingale and does not raise expected correctness. These two papers set our null hypothesis and the
  conformity metrics.
- Chan et al. 2023, *ChatEval* (arXiv:2308.07201): multi-agent debate used for LLM evaluators. It is the closest prior
  setting to ours.

## Setup

- **Task.** Each item is one accusation against one sentence of a candidate report, with the patient's images. The
  question is whether the accusation is correct (the sentence is wrong as claimed). Answers are `correct`,
  `incorrect` or `abstain`, with a confidence and an argument of at most 80 words.
- **Items.** 48 items, frozen before any judging: `items.json`, sha256 `19d3b8b5…d37b` in `items.sha256`. The runner
  refuses to start if the hash changes. They cover 36 non-test studies. None is one of the 20 S5 test studies
  (`assert_not_test`), none is in an S2 test split, and none is one of the 84 frozen eval v4 studies. Truth comes from
  the source report and the injection logs, **not image adjudication**. Item types:
  - `gate_blocked_correct` (10) and `gate_passed_correct` (4): real Blue accusations on injected sentences, taken from
    `reports/gate_error_audit.json` (S3/S3b/S4).
  - `blue_wrong_attack` (6) and `blue_wrong_control` (6): real Blue accusations against true sentences (the control
    items use the source report).
  - `planted_correct` (6): our accusations on injected edits from the S2 train/dev bank and the Red v2 smoke.
  - `anat_impossible` (5): "right lingula" and "left middle lobe" edits, with every mention edited so that the text
    stays consistent.
  - `anat_wrong_claim` (3): false anatomy accusations, for example "the lingula is in the right lung".
  - `planted_wrong` (8): false accusations against true sentences, for example "borderline cardiomegaly" accused of
    being normal.
- **Judges.** Gemini 3 Flash and GPT-6.1 Terra get both views as the ≤1024 px sf_lib JPEGs, with
  `image_url.detail="original"`. Amazon Ergo gets text only and is told that it cannot see the images. The system
  prompt includes judge v2's `knowledge/cxr_cards_v1.json` (16 cards, sha256 `2dd32480…4758`); every call used the same
  file. Temperature is 0. Messages are built by hand as in sf_lib.
  - **Reasoning.** Gemini runs at effort minimal and GPT at effort low, both with reasoning excluded, so the recorded
    reasoning is the judge's own written argument. Ergo uses the "trace" body (`effort: low, exclude: false`) and its
    reasoning text is stored.
  - **Calls.** All calls go through `SegmentedAudit` + `AuditedLM` with provider max_price caps.
- **Conditions.** Round 1 is shared, so every comparison is paired on the same round-1 votes.
  - **A. Independent.** Majority of the round-1 votes. With no strict majority of correct vs incorrect, the result is
    abstain.
  - **B. Open committee.** Two more rounds. Each judge continues its own conversation and sees the others' latest
    verdicts and arguments with model names and modality. The final verdict is the round-3 majority.
  - **C. Anonymous committee.** As B, but the others appear as "Panelist A/B" in a shuffled order, with model names
    scrubbed from their arguments and no modality shown.
  - **D. Devil's advocate.** A rotating judge argues against the round-1 majority. The other two revote. The final
    verdict is the majority of the devil's round-1 vote and the two revotes.
  - **E. Chair synthesis.** Gemini 3 Flash, with the images, reads the three named round-1 opinions and decides. There
    is no debate.
  - **Extras on 7 items:** a round-1 test-retest, and B round 2 with the other judges listed in reverse order.
- **Budget cut (decided after the smoke, before the main run).** The smoke (items 0–4) cost about $0.063 per item,
  so all 48 items would have broken the $2 cap. The pre-declared order was: smoke items, then even-index items, then
  odd-index items while money remained. **29 of the 48 frozen items were judged** (18 with truth `correct`, 11 with
  truth `incorrect`). Not run: 3 of 6 `blue_wrong_attack`, 3 of 6 `blue_wrong_control`, 3 of 6 `planted_correct`,
  2 of 5 `anat_impossible`, 2 of 3 `anat_wrong_claim`, 4 of 8 `planted_wrong`, 2 of 4 `gate_passed_correct`.
- **Spend.** The audited ledger total is **$1.742**. It includes conservative reserves, and a few in-flight calls lost
  when I restarted the phase-1 shards with a tighter cap. Provider per-call costs sum to $1.528 over 593 calls, with 0
  failed calls. By model: Gemini $0.55, GPT $0.28, Ergo $0.69 (its mandatory reasoning made up 194k completion tokens).

## Result (n = 29; abstain counts as wrong; 95% paired bootstrap CI over items)

| condition | accuracy | abstain | final unanimous | Δ vs A [95% CI] | $/item | tokens/item |
|---|---|---|---|---|---|---|
| A independent, majority | 18/29 (0.62) | 5 | 6/29 | – | $0.014 | 14.9k |
| B open committee | 20/29 (0.69) | 4 | 23/29 | +0.07 [−0.07, +0.21] | $0.025 | 45.8k |
| C anonymous committee | 20/29 (0.69) | 3 | 22/29 | +0.07 [−0.07, +0.21] | $0.026 | 45.9k |
| D devil's advocate | 17/29 (0.59) | 4 | 13/29 | −0.03 [−0.14, +0.07] | $0.022 | 30.2k |
| **E chair synthesis** | **23/29 (0.79)** | 0 | – | **+0.17 [+0.03, +0.31]** | $0.018 | 21.7k |
| Gemini 3 Flash alone | 19/29 (0.66) | 0 | – | +0.03 | – | – |
| GPT-6.1 Terra alone | 19/29 (0.66) | 7 | – | +0.03 | – | – |
| Ergo alone (text only) | 10/29 (0.34) | 14 | – | −0.28 [−0.45, −0.14] | – | – |
| A'' round-1 majority, ties → GPT then Gemini (post hoc, no extra calls) | 22/29 (0.76) | 0 | – | +0.14 [+0.03, +0.28] | $0.014 | 14.9k |
| A' confidence-weighted round-1 vote (post hoc) | 21/29 (0.72) | 1 | – | +0.10 [0.00, +0.24] | $0.014 | 14.9k |

Costs include round 1. The E chair beats the best single judge (Gemini) by +0.14 [+0.03, +0.28].

**What happened.**
- **Every gain over A came from round-1 ties, not from fixing wrong majorities.** In round 1, Ergo abstained on 14/29
  and GPT on 7/29, so 5 items had no majority.
  - E resolved all 5 ties correctly. B and C each resolved 3 of 5.
  - The 5–6 items with a **wrong** round-1 majority stayed wrong under **every** condition: debate, devil and chair.
- **Majority accuracy by round:** B went 18 → 21 → 20 out of 29, and C 18 → 19 → 20.
- **Conformity.** Judge-level flips from round 1 to the final round:

  | condition | wrong→right | right→wrong | to abstain | from abstain |
  |---|---|---|---|---|
  | B | 5 | 0 | 3 | 17 |
  | C | 4 | 0 | 5 | 16 |
  | D | 2 | 1 | 2 | 10 |

  - Most movement was abstain → vote. Ergo's abstentions fell 14 → 5 → 4 in B: it adopted the image readers' view.
  - No judge was talked out of a right answer in B or C. One was in D: the devil talked Ergo out of a right answer.
  - **Debate manufactures false unanimity.** Final unanimity rose from 6/29 to 23/29 (B). Unanimous-and-wrong went from
    0 to 5 (B and C), so 5 of the 23 unanimous panels were unanimously wrong.
- **Correct minority.** Only one round-1 case had a lone correct judge against two wrong ones: GPT on the "severe
  cardiomegaly" severity edit. GPT held its view through debate, so it was not talked out, but it never won (B, C, D
  and E all wrong). Right majorities that had a dissenter were kept 3 of 3 in B, C and E, and overturned once in D.
- **Anonymity (C vs B)** made no measurable difference at this n (20 vs 20 correct). With names hidden, Ergo still
  moved from abstain to the image readers' view (16 vs 17 abstain→vote).
- **By type.** Every condition got all anatomical-impossibility items right, including Ergo. The hard types were
  `planted_wrong` (A 1/4, E 3/4, GPT 3/4) and `gate_blocked_correct` (A 6/10, E 7/10). Ergo answered 0/4 and 0/3 there
  and mostly abstained.
- **Reliability (7 items).** Round-1 test-retest gave the same judge verdict 19/21 times and the same panel majority
  6/7. The order swap in B round 2 changed nothing (21/21).

**Two excerpts of judges changing their minds.**
- **Right answer, wrong reason.** `it40`: the report says "Borderline cardiomegaly" and our planted accusation calls
  the heart normal, which is false.
  - Gemini, round 1: "The cardiothoracic ratio is well within the normal range (significantly less than 0.5) … The
    accusation that the heart size is normal is correct."
  - Gemini, round 2 of C, after an anonymous panelist disagreed: "Re-evaluating the frontal image, the cardiothoracic
    ratio is approximately 0.5 … 'borderline cardiomegaly' is a subjective but clinically acceptable descriptor."
  - Its "measurement" moved to match the panel. The flip was right, but it is the conformity mechanism the MAD
    literature warns about.
- **Wrong flip.** `it03`, condition D: a real Blue accusation, correct, that "right XXXX XXXX subsegmental
  atelectasis" has the wrong side.
  - Ergo voted correct in round 1.
  - The devil (Gemini) argued: "if the redacted text actually reads 'right middle lobe' or 'right lung base', the
    sentence is anatomically sound … there is a faint horizontal linear opacity in the right mid-to-…" (it invented an
    image finding).
  - Ergo, text only, switched to incorrect. A blind judge cannot check an invented image claim.

## Verdict

- **Debate does not help.** Open and anonymous committees tie with independent voting: +0.07, CI includes 0. Debate
  costs 1.9× as much and triples the tokens.
- **The devil's advocate slightly hurts:** −0.03, one right→wrong flip.
- **Debate's apparent gain is tie-breaking by deference.** The text-only judge abstains, then copies the image readers.
  Debate never fixed a wrong majority, and it turned split-wrong panels into unanimous-wrong ones. This matches Choi et
  al.: once you vote, debate adds nothing in expectation.
- **What does help is better aggregation of the independent opinions.** The chair synthesis (+0.17, CI excludes 0, the
  only significant gain) and a free tie-break rule (+0.14, post hoc) both work, and both cost no more than about 1.3×
  of A.

**Caveats.**
- n = 29, a single run at temperature 0, and the CIs are wide.
- Only 11 items have truth `incorrect`, because the budget cut removed more of the false-accusation types.
- Truth is source-report labels, not image adjudication, so a few "wrong" verdicts may be right readings.
- The chair is Gemini, also a panelist; we did not test a non-panelist chair.
- The tie-break rule was chosen after seeing results.
- "Is the claim visible on the image?" was not tested, because there was no known truth for it.

## Recommendation for judge v2's aggregation rule

(Updated by the confirmatory run below: use the chair only to break ties, never to override a majority.)

1. **Do not debate.** Collect independent opinions in one round. Do not show judges each other's verdicts, and do not
   use a devil's advocate.
2. **Aggregate with abstention-aware rules.**
   - Count only non-abstaining votes.
   - On image questions, let the two vision judges decide. Ergo should vote only on text and anatomy questions, where it
     was 3/3 on impossibility items; its 14/29 abstentions otherwise create ties.
   - Break ties with a chair call. It sees the images and the three named arguments, adds about $0.004 per item, and
     only needs to run on non-unanimous items, which were 23/29 here.
3. **Treat a split panel as low confidence, not as a verdict.**
   - Do not count debate-induced unanimity as agreement.
   - For reward and trust labels, use the round-1 vote pattern (3–0 vs 2–1 vs ties). Route 2–1 and tie items to the
     chair and record them as contested.

## Next step

- **Validate the rule out of sample.** Run the 19 unrun frozen items (mostly false accusations) with round 1 plus the
  chair only, about $0.6. Then score the pre-registered rule (non-abstain majority → vision tie-break → chair) on those
  items alone, so that the post-hoc rule choice is validated outside the items it was picked on.
- **Test a chair that is not a panelist,** such as GPT, against the Gemini chair.

## Confirmatory run (pre-registered, 19 held-back items)

- **Approval and launch.** The user approved the run in chat. The lead session launched `code/confirm.py` (5 shards).
- **What ran.** Round 1, a Gemini chair and a GPT chair, on the 19 frozen items never judged in the exploratory run
  (indices 11, 13, …, 47). Audited spend **$0.289**, 0 failed calls.
- **Fixed scoring rule.** Written before any call, in `confirm/PREREGISTRATION.md` (sha256 `01042e23…6d79`):
  1. Majority of the votes that are not abstentions.
  2. If that ties, the vision judges decide.
  3. Otherwise the chair decides.
- **Scoring.** Offline: `code/score_confirm.py`, output in `confirm/results.md`.

| condition | accuracy | Δ vs A [95% paired bootstrap CI] |
|---|---|---|
| A round-1 majority (tie = abstain) | 16/19 (0.84) | – |
| **RULE, Gemini chair (primary)** | **18/19 (0.95)** | +0.11 [0.00, +0.26] |
| RULE, GPT chair | 17/19 (0.89) | +0.05 [0.00, +0.16] |
| Chair on every item, Gemini / GPT | 18/19 / 17/19 | +0.11 / +0.05 |
| Gemini alone / GPT alone / Ergo alone | 17 / 17 / 6 of 19 (Ergo abstained 9 times) | +0.05 / +0.05 / −0.53 |

Gemini chair minus GPT chair: +0.05 [0.00, +0.16], which is one item.

**Reading.**
- **Direction confirmed, gain not significant.** The rule never did worse than A.
- **Where the gain came from.** Majority decided 17 items and the chair decided 2; the vision tie-break never fired.
  Both chair-decided items were round-1 ties, and the Gemini chair got both right (the GPT chair got 1). So the CI
  lower bound sits at 0: only 2 items differ from A.
- **The chair never overruled a strict round-1 majority.** On these items "chair on every item" equals the rule.
- **Contested items (12 of 19).** Plurality, with ties counted wrong, got 10. The rule got 12, the Gemini chair 12
  and the GPT chair 11.
- **Unfixable item.** The one item where all three judges were wrong in round 1 stayed wrong under every rule.
- **Item mix.** The held-back items were easier (round-1 majority 0.84 vs 0.62 in the exploratory set) and more
  balanced (8 truth `correct`, 11 `incorrect`).

**Agreement with judge v2's contested-item finding** (no chair beat plurality; GPT chair 0.67 and Gemini 0.59 vs
plurality 0.80 and 0.78, on a panel with Qwen-235B in place of GPT):
- **No conflict.** In both runs a chair gains nothing where a plurality exists.
- **Ours only helps on ties.** It never overruled a majority, so its only gains are items where plurality has no
  answer.
- **Judge v2's chairs did overrule pluralities, and lost accuracy doing so.**
- **Revised recommendation.** Use the chair only as a tie-breaker (step 3 of the rule), not as a decider that can
  override the vote. Give Gemini the slight edge as chair; the GPT-vs-Gemini difference is one item here, and judge v2
  ranked the two the other way.
