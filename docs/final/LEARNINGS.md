# Running learnings

One entry per checkpoint. Each says what we learned, what changes because of it, and what
we stop doing. Newest first.

## December 6 evening: final learnings (from the verified reports)

Written 18:45 PT from the final reports. Each bullet cites its source. Earlier checkpoints below are kept as written.

**Data selection for Blue LoRA (`reports/data_selection.md`, FINAL, 24 runs)**
- Visible-filtered training beats random on eval v5 image dependence: +1.15 nats (seed × study CI [0.42, 1.88]; 5 vs 5 seeds). This holds up.
- **The composition claim is withdrawn.** The 18-run version said the (family, condition) mix explained most of the visible−random gap. Two extra matched seeds (4.00, 2.00) made matched the most variable arm (4.27 ± 1.37). visible − matched is now +1.03 [−0.03, 2.41] and matched − random +0.12 [−1.14, 1.11]: inconclusive.
- **Teacher and adversary selection both collapse:** image dependence 0.27 ± 0.24 and 0.02 ± 0.05. Both are below no LoRA (base 3.45) and far below visible (−5.0 nats). Teacher never says "neither" on blank films (0.00).
- **Abstain items help:** blank "neither" is 1.00 on every seed, and image dependence is 6.51 ± 0.94 (abstain − visible +1.21 [0.21, 2.38]). Cost: eval v4 catch 0.67 vs 0.75.
- Every fine-tuned arm loses side swaps (finding_side image dependence about 0; base 0.99).

**R5 v2 co-evolution on Modal (`reports/r5v2.md`)**
- Only one update block (c0 → c1, arena_only) was scored, because of budget and time trims. Held-out detection +0.05 [−0.06, 0.16] and control flags +0.08 [0.00, 0.17]. Discrimination is flat or lower, so c1 flags more often without seeing edits better.
- Verdicts depend on the image: decoys drop detection 0.74 → 0.24 and raise control flags to 0.76. Blue abstains on blank films.
- Image-aware vs text-only Red: evasion 0.42 vs 0.31 with overlapping CIs, the same admitted rate and cost. Inconclusive. The RAD-DINO audit found no admitted attack where the image agrees with the edit.

**ReXGradient v1/v2 (`reports/rexgradient_baselines.md`)**
- The admission protocol transfers to a second, multi-site dataset with self-hosted models. Qwen3.8-27B image dependence is +0.63 (v1) and +0.56 (v2) paired hit, true − decoy. Blank films give 0 flags. The text-only floor catches 0 attacks.
- Laterality is still nearly absent: 1 effusion-side and 1 device-side attack in v2, and finding side shows little image dependence. The banks share 34 studies; do not pool them.
- A greedy A/B checker can be almost entirely position-biased (93% "A"). Report order bias and use order-debiased margins.

**LoRA laterality (`reports/lora_laterality.md`)**
- Partial. Mirror-flip training moves the mirror test (arm b 0.71 dev, 0.74 eval v5), but that test is now in-distribution. On real decoys side margins rise a little on eval v4 (+0.32 to +0.38 nats vs m2); eval v5 is not significant.
- Side both-orders accuracy does not move (all McNemar p ≥ 0.34). Vision LoRA (arm b vs a) adds little. One seed per arm.

**Sentence scan (`reports/sentence_scan.md`, including the laterality addendum)**
- A plain image-attributable sentence score (true vs gray image) is at chance.
- A rule-based contrastive score (sentence vs its automatic negation or side flip) with W3 m2 finds the edited sentence first in 27/34 eval v4 reports (base 16/34) and gets report AUC 0.72–0.75.
- Most of that is a text prior. The gray-image contrast already finds 20/34, and only about 11 of 27 catches are lost on the decoy film. Base catches are entirely text-driven.
- Addendum: neither laterality adapter beats m2 at finding the edited sentence (arm a −1/−2, arm b −4/0 top-1).

**MedGemma 2 + LoRA (`reports/medgemma2_lora.md`)**
- Untrained, MedGemma 2 26B-A4B beats Qwen W3 m2 on every image-dependence measure: eval v5 6.8 vs 4.5 nats, and eval v4 both orders 29/34 vs 23/34. Its text-only preference is exactly 0.50.
- The same LoRA recipe raises binary accuracy a little. It lowers graded image dependence (6.8 → 5.5), adds a text prior (0.50 → about 0.70) and breaks blank abstention (1.00 → 0.67). The LoRA teaches format and commitment, not image reading.
- Every MedGemma number may be contaminated (the IU/OpenI data is public, and the training mix is not fully listed).

**Abstention (`reports/abstention.md`)**
- Confidence does not track reader-rated visibility (AUC about 0.50–0.55). It does respond to "can't see": LoRA m2 separates true from blank films with AUC 0.79–0.86 (base 0.64–0.68).
- LoRA ranks its own errors well (eval v5 AURC 0.050 vs base 0.209), but says "neither" on only about 0.4 of blank films. It is unsure there and does not say so.
- Under the pre-registered score, abstaining does not pay for any Blue (break-even P(correct) < 0.375).

**Attention vs perception (`reports/ab_attention_vs_perception.md`)**
- Of the 14 eval v4 holistic Qwen3.8-27B misses, 8 are attention: when pointed at the exact pair, the model picks the true sentence and its choice follows the film. 4 are perception and 1 is a text-guess.
- Misses carry less image signal than hits (+1.49 vs +3.51 nats). Per-claim checking is the fix for most misses.

**Process lessons (this session)**
- **Disk and iCloud.** At 95–96% disk full, iCloud evicted project files (images, ledgers, .venv), which caused slow restarts and missing reads. Read images from Modal volumes, not local copies (LEARNINGS 3x; `docs/archive/planning/CLEANUP_CANDIDATES.md`).
- **Modal GPU concurrency is capped at 10.** Plan parallel arms around it, one container per arm. (This is the account limit the orchestrator observed; neither report states it.)
- **The ledger must reconcile with Modal billing, not with estimates from queue or wall time.** R5 v2 and data selection quote billed or container-second spend (`reports/r5v2.md` Spend; `reports/data_selection.md` Spend).
- **One-seed results flipped twice:**
  - the composition story was withdrawn after extra matched seeds (`reports/data_selection.md`);
  - an abstain-vs-visible difference went from not significant at 1 seed to positive at 3.

  Require ≥ 3 seeds (5 for close comparisons) before any claim. Cite seed × study bootstrap CIs.
- **Every cut to a plan must be recorded.** R5 v2's "Trims and deviations" list (4 → 2 blocks, gym_only never reached c1, eval v5 skipped) is the model. An agent that trims a plan writes down each cut and its reason (`reports/r5v2.md`).

## Checkpoint 3x — December 6, R5 on eval v4 (`reports/eval_v4_baselines.md`)

Verified against the report and predictions (272 R5 rows, 68 per arm; runner tests 11/11).
- **No R5 lineage beats c0.** c0 (k = 4 exemplars) 24/34 reason-correct, FA 6/34; every c_last 25/34 (+0.03, CIs about −0.12 to +0.18; discordant pairs 3 vs 2 or 4 vs 3). FA vs c0: 0, +0.06, 0. Repeat noise (13% of decisions change on a second call) is larger than any R5 effect. Co-evolution in R5's form (prompt memory, Gemini Blue) produced no held-out gain.
- **The k = 4 seed exemplars cut false alarms** (c0 vs gemini_original −0.15 [−0.29, 0.00]); that gain predates R5 training.
- **Baselines:** text_only 0/102 catches; image arms 0.69–0.79 reason-correct; Terra lowest FA (5/34; circularity caveat). On decoys reason-correct falls to 0.06–0.21 and FA rises to 0.65–0.82. R5 arms got no decoy/blank rows (budget), so their image dependence is untested.
- **Reason-correct is lexical** and equals edited-sentence hit almost everywhere; it does not check the evidence.
- **Infrastructure:** the overnight stall was a budget rounding bug that left ~1e-7 "in flight" near a cap (fixed, test added). Slow restarts come from iCloud evicting ~18k project files (ledgers, images, .venv), costing ~10 min per run start. The preflight registry test now fails because new send sites in R5 v2, LoRA, arena v3 and gallery files are unregistered; owners must register them.
- Spend: baselines $6.31 of $7.50; R5 arms $2.45 of $4.00. gemini_original repeat 2 is unfinished on 22 cases (its $1.95 arm cap; raising it to $2.20 was blocked by the permission classifier and awaits the user).

## Checkpoint 3w — December 6, visibility decisions (user)

The user chose the middle path on faint findings: keep them, tag every admitted attack with a visibility score from an independent reader, use visible attacks only for the main co-evolution results, and report faint ones separately as "where model vision runs out". Visibility becomes part of Red's cell, with K = 3 retirement and a cap on faint cells, so Red can't farm faint findings. Readers to fill RAD-DINO's gaps: TorchXRayVision 512 px and CheXagent-2 (contamination caveat) for pneumothorax, a SIIM segmenter only if the user accepts the Kaggle terms; a lung/heart segmenter for size; per-half classifiers for side beyond effusion; MedGemma 27B report-blind probabilities, CheXOne, zero-shot CLIP-style models after validation; nodules stay "unknown". No IU-trained readers. Spec: `ARENA_V3_SPEC.md` § Visibility.

## Checkpoint 3v — December 6, what the failure gallery teaches (`docs/final/FAILURE_GALLERY.md`)

Verified: 105 R5/probe records + 62 eval v4 records kept in a separate do-not-train file (0 eval v4 studies in the main file). 44 unique R5 failures: perception 12, no deliberation 20, laterality 3, other 9; 0 primary label noise (RAD-DINO agreed with the source on every cardiomegaly evasion). 88/101 R5 records had 0 reasoning tokens.

Lessons and the change each implies:
1. **Blue often never looked at the edited sentence** (20/44 unique). Its "limitations" discuss unassessable comparison sentences while the edit passes unexamined. Fix: score every claim (per-sentence contrastive check / arena v3 margin), not one free-text verdict.
2. **Faint findings are the easiest to move** (study 3043: RAD-DINO near zero on both sides). Prompts can't fix this. Admission should require that an independent reader can see the finding; otherwise Red wins on unreadable films and the "attack" is unfair. Report the rest as a capability limit.
3. **Thinking is not enough for borderline calls** (1496: 4.1k tokens, accepted "heart size is normal"; RAD-DINO p = 0.79). Calls with a measurable answer (heart size, side) need a measurement tool, with its accuracy stated (effect #12).
4. **Side disagreements are ambiguous** (2372): either a laterality flip or a wrong report. Keep both readings; side tools (RAD-DINO hemithorax head, crops) are the arbiter.
5. **"Caught later" is mostly the same study again** (3043 accounts for 33 records): R5's forgetting matrix measured memorisation, not generalisation.
6. **Blue was never run on decoy/blank films in R5**, so R5 catches can't be shown to use the image. Arena v3 and R5 v2 score both.
7. **Data errors look like Blue failures** (3966 knee report on chest films; 1346 non-standard film filed as lateral). Add report–image and view checks to the preflight.
8. **Eval v4 false alarms are the largest unexplained group** (28 of 62 eval v4 records "other"). Analyse once the run finishes.

## Checkpoint 3u — December 6, reflection: what works, what doesn't

**Status.** Modal probes P10–P14 are done (~$25 of $100; no apps running). The eval v4 baselines run
(OpenRouter, approved before the hold) is at 720/816 units, $6.16 of its $7 cap, and may stop at the cap
before finishing; not scored yet. R5 scoring on eval v4 is still on hold. Nothing committed.

**Working (keep):**
- The admission protocol (text-only miss + true-vs-decoy contrastive pass). It is the main paper contribution and every probe since has used its controls.
- Decoy, blank and mirror controls plus the vision preflight. They caught most of the hidden-config effects (#1–20).
- The contrastive A/B check of one sentence against the image. Image-dependent on every model tested (Qwen decoy 49 → 12; Gemini thinking 65 → 22).
- Thinking on Qwen3.8-27B (+16 catches, no FA cost). Qwen3.8-27B is the one open model with no preflight FAIL; candidate second Blue.
- Probability readouts for open VLMs (MedGemma side 12 → 16/19; readability gate rejects blanks).
- RAD-DINO heads for cardiomegaly (27/30) and side (26/30) as candidate tools.

**Not working (stop or fix):**
- Co-evolution as a headline: R5 in-arena lineages are indistinguishable; eval v4 scoring still pending.
- Red diversity: one inserted-finding template dominates; `subtlety_of` labels every insertion "overt"; cells ignore side and lobe.
- Report-blind reads on the models we have: Qwen's says "normal" 42/47, so the read-first workflow rests on the A/B step.
- Clinical history: no gain from IU's ~5-word indications; a false history does real harm. Do not feed history into image reads.
- Small pneumothorax: weak for every general VLM (Qwen 3/18); only CheXagent-2 (training data unknown) and the cross-fit RAD-DINO head do well, the latter with many false flags.
- Gemini "effort medium" does not mean thinking happened; prompt structure raises catches and FA together.
- The R5 dry-run test fails (live glob probe exclusions); freeze the list before any new R5 run.

**Decision points for the user:** score R5 on eval v4 (~$1–2 OpenRouter); add an open-model Blue arm on eval v4 via Modal (Qwen3.8-27B thinking; MedGemma calibrated report-blind); Red diversity fixes before an R5 v2 on Modal.

## Checkpoint 3t — December 6, clinical history (P14, `reports/clinical_history.md`)

Verified against the report. Spend: $4.84 Modal. Setup: Qwen3.8-27B, thinking off; 54 deduplicated attacks with paired controls, plus the P1 panels. Only the indication and comparison fields were given; MeSH and Problems were never shown.
- **The true IU history doesn't help measurably.**
  - Read level: H1 vs H0 is p ≥ 0.125 everywhere.
  - Verification with the A/B step: H0 47/0, H1 49/0, H2 47/0 (catches/false alarms).
  - IU indications are short and generic (one plausible real help: "left rib fractures").
- **A false history hurts a lot.**
  - Cardiomegaly answers moved to the false history 10/21 times (48%), with made-up "CTR > 0.5" sentences.
  - Verification with A/B: −14 catches (p = 0.0001) and +11 false alarms (p = 0.001).
- **The blind read is weak on this model.** It says "normal" on 42/47 studies and misses real side findings (5/10 in the hand-read), so read + compare flags nearly every abnormal report (30/54 controls). The A/B step does the work.
  - On a decoy, A/B catches fall 49 → 12 and false alarms rise 0 → 19, so it depends on the image.
  - Its absolute rate is inflated because R5 admitted edits by the same kind of contrastive check.
- **What changes**
  - Don't feed history into the image read or into side and heart-size decisions; if used, label it "may be inaccurate".
  - Richer notes would need MIMIC (credentialed).
  - The read-first workflow needs a better blind reader before it adds value; the calibrated MedGemma 27B or the RAD-DINO tools are candidates. Keep the A/B second look.
- **Modal total today:** about $24.9 of $100 (MedGemma 5.95, bake-off 5.00, RAD-DINO 0.82, P13 8.26, P14 4.84). No apps running.

## Checkpoint 3s — December 6, thinking on/off × prompt on Qwen3.8-27B (P13, `reports/modal_thinking_prompts.md`)

Verified against the report. Spend: $8.26 Modal (~$1.3 wasted when the laptop slept; resumed under caffeinate).
- **Setup.** Clean causal test on one open model with a thinking switch. Items: 102 deduplicated R5 admitted attacks (study 3043 kept once) and 100 controls. Temperature 0.7.

| prompt | thinking off | thinking on |
|---|---|---|
| base (R5-style) | 49 caught, FA 7 | **65, FA 6** (+16, p = 0.005) |
| structured | 61, FA 14 | 55, FA 7 |
| describe-then-judge | **70**, FA 14 | 68, FA 19 |
| vote ×3 | 51, FA 10 | 60, FA 5 |

- **Thinking is causal on this model, and it makes catches more image-dependent.** The decoy here supports the edited claim, so a flag on it is a mistake. On the decoy, thinking-on flags fall from 65 to 22 (p = 2e-10); thinking-off flags fall only from 49 to 27, so 55% survive the swap and come from text priors.
- **Contrast with Gemini (checkpoint 3o).** There, forcing thinking added false alarms (0 → 13/30). Here thinking adds catches with no false-alarm cost. The models differ, and Gemini's sample was dominated by study 3043.
- **Scaffolds and thinking don't stack.** Thinking off, describe-then-judge reaches 70 catches but doubles false alarms. Thinking on, scaffolds add nothing. Voting isn't worth 3× the cost.
- **The open model catches more of these attacks than R5's Gemini Blue did:** 65/102 vs 40/102 (different pipeline, same items).
- **Weak spot.** Real contradictions (unedited reports shown with contradicting decoy images) are flagged only 15/47 in both modes.
- **What changes.** Best open Blue setting is Qwen3.8-27B, base prompt, thinking on: about $0.006 per item. The cheap fallback is describe-then-judge without thinking plus a false-alarm guard. Next: combine it with the report-blind read and the A/B second look, then test it on eval v4 as an open Blue arm.

## Checkpoint 3r — December 6, MedGemma 27B fixes (P10b, `reports/medgemma27b.md`)

The user pushed back ("is it configuration issue don't give up so easily"), and was right. Verified against the report and the `medgemma-27b-cal` preflight row. Spend: ~$5.33 Modal (2,368 calls, 0 errors).
- **Most failures were readout problems.** Option probabilities already ranked well (AUC 0.89–0.95) and flipped under the decoy. Greedy text decoding put the decision line in the wrong place.
- **Fix that worked: read the answer-token probability, with a threshold set per finding** (leave-one-out on the P1 panel itself, so somewhat optimistic; 13–36 items per finding). Results:
  - effusion side 12 → 16/19 (Gemini 13/19), decoy 1/19;
  - pneumothorax 27/36 (Gemini original 26/36);
  - cardiomegaly and size unchanged.
- **Blank images.** A separate "is this a readable chest radiograph?" question with a probability threshold (0.995) rejected 4/4 blanks and 0/120 real films. The margin is narrow. Probabilities on the answer itself don't separate blanks.
- **Didn't work:**
  - the model-card prompt format, which made it less image-driven (pneumothorax 26 → 21/36);
  - pan-and-scan resolution (no change);
  - prompt wording against anchoring: it still follows a claim in the prompt 18–19/19, and "the claim may be false" inverts it;
  - the A/B check, which answers "A" 99/100 times.
- **What fixed anchoring is the interface.**
  - Report-blind reads compared in code (zero anchoring by construction).
  - Per-sentence P(yes) scoring for edited sentences: 21/25 true, 11 text, 13 decoy. Gemini gets 22/25.
- **Lessons**
  - (1) For open models, read probabilities, not greedy text.
  - (2) Thresholds are specific to each prompt; a different prompt gave all-"left".
  - (3) The mirror test is ambiguous for models that read anatomy (heart side).
  - (4) Never put the claim in an open model's prompt.
- **Eval v4.** MedGemma 27B is a candidate report-blind arm (new Modal arm kind; thresholds fitted on non-eval data). Not run.

## Checkpoint 3q — December 6, RAD-DINO probe heads (`reports/raddino_probe.md`, SPECIAL_FORCES_LOG P12)

Verified against the report. Spend: $0.82 Modal; apps stopped.
- **Setup.** `microsoft/rad-dino` (MIT, no IU in its training) plus a linear head, trained on 3,445 IU training studies.
- **Cardiomegaly 27/30.** Decoy 2/30 (answers change 25/30), AUC 0.95. This beats Gemini 25/30 and the CTR tool, and ties XRV-chex features.
- **Effusion side 26/30 with a hemithorax head.** Decoy 4/30, AUC 0.95. This beats Gemini 23/30 and the XRV crop tool 25/30.
- **Pneumothorax is not cleanly solved.**
  - Strict hold-out has only 5 positives in the training pool and scores 22/36 (chance).
  - A cross-fit on P1 folds scores 26/36 (p = 0.011) and is image-dependent (22/36 answers change). It finds all 9 of Gemini's hits plus 3–4 more.
  - But it flags 22/45 effusion films and 17/40 device films without pneumothorax, so part of the signal is "abnormal film".
  - A real pneumothorax probe needs outside positives (SIIM-ACR, which needs the user to accept the Kaggle terms).
- **Eval v4 disclosure.** The P1 effusion sets (built before the eval v4 freeze) contain 9 eval v4 studies. They were embedded and scored as test items only, never trained on or used for selection. Without them, effusion side is 17/19 true and 0/19 decoy. Record this; do not reuse these scores for any eval v4 claim.
- **What changes**
  - A small, specialised image encoder with a trained head beats the frontier VLM on the two findings it has labels for, and its scores are deterministic.
  - Candidate Blue tools: RAD-DINO hemithorax effusion-side score, and the cardiomegaly score (or CTR, which is easier to explain).
  - P9 showed Blue copies tool answers, so tool accuracy must be stated in the prompt, and tools must be tested inside Blue before adoption.

## Checkpoint 3p — December 6, open-VLM bake-off on Modal (`reports/open_vlm_bakeoff.md`, SPECIAL_FORCES_LOG P11)

Verified against the report and the preflight rows. Spend: $5.00 Modal (cap $30). All bake-off apps stopped.
- **Best open model per finding:**
  - pneumothorax: CheXagent-2, 33/36, 15/18 positives, no false positives, no device shortcut;
  - effusion side: CheXOne 23/25, then Qwen3.8-27B and CheXagent-2 at 22/25;
  - effusion size: CheXagent-2 21/22;
  - cardiomegaly: no open model beats Gemini (25/30).
- **Contamination**
  - Lingshu trained on IU-Xray (its paper says so), so its 31/36 on pneumothorax doesn't count.
  - CheXagent v1 held OpenI out, but v2's training data is undocumented.
  - CheXOne says IU was out-of-distribution (unverified).
  - Qwen's training data is unknown.
  - The memorization probe found no copying of report text, but it can't rule out a memorized image→label link. Treat every number as "possibly contaminated". A non-IU held-out set would settle it.
- **Qwen3.8-27B is the first open model that passes the preflight checks we care about.** It doesn't follow a false side claim (shift 0.0, against Gemini 0.33–0.50), says indeterminate on blank images, and does the whole judge task with valid JSON. It beats Gemini on side and size and flips correctly under the mirror. It is weak on pneumothorax (3/18). It costs about $0.0015 per call, against $0.0047 for Gemini.
- **What changes**
  - Qwen3.8-27B becomes the candidate second Blue: reproducible and self-hosted, for development on Modal. Before freezing it, check its false-flag rate on whole reports (the P2 61-case set).
  - CheXagent-2 is a candidate pneumothorax tool and CheXOne a side/size tool. Both ignore output formats.
  - The clinical-history experiment (P14) was told to prefer Qwen3.8-27B.
- **Actual Modal spend so far** is much lower than committed: MedGemma $0.62 + bake-off $5.00, with the others pending.

## Checkpoint 3o — December 6, forced thinking and prompt arms on R5 Blue (`reports/forced_thinking.md`)

Verified against `reports/forced_thinking.md` and `results.json`. Audited spend: $2.56 OpenRouter (approved exception).
- **Setup.** 60 R5 verdicts where Blue had not thought (30 admitted attacks, 30 controls), rebuilt byte for byte from R5's own code and checkpoints.
- **Forcing knob.** Effort "high" forces thinking (60/60, median ~3.6k tokens). `reasoning.max_tokens` alone does not.

| arm | catches /30 | false alarms /30 | cost/item |
|---|---|---|---|
| original (medium, no thinking) | 8 | 0 | ~$0.006 |
| forced thinking (high) | 23 | 13 | $0.019 |
| P1 structured fields (medium) | 23 (the same items) | 14 | $0.007 |
| P2 blind read, then judge (medium) | 18 | 4 | $0.014 |

- **The gain comes from deliberating, not from hidden thinking.** P1 catches the identical 23 attacks with zero reasoning tokens, at a third of the cost.
- **Forced thinking and P1 mostly make Blue reject claims.** They deny real subtle findings, such as mild costophrenic blunting on whichever side the report names (3043, 2441, 2670). On 3043 their "catches" are not side discrimination.
- **P2 has the best false-alarm profile** (4 vs 13, p = 0.035). Its blind read sometimes misses or invents findings (a "large right effusion" on 715).
- **Study 3043 dominates the sample.** Counted once per unique report (18 per phase), all three arms give about +5 catches and +4 false alarms; the catch gain is p = 0.06. All five new catches outside 3043 are inserted cardiomegaly.
- **Repeat noise is large for deliberating arms.** On 20 repeated items, forced flipped 10 outcomes, P1 11, P2 4, and medium 3.
- **What changes**
  - Report "reasoning helps" as a shift in the operating point (more flags), not better discrimination, at this n.
  - The paper's ROC framing should use catches and false alarms together.
  - For the next Blue version, prefer P2 (blind read first). It also fixes the report-anchoring problem.
  - Next test: unique studies, more controls, 3 repeats.

## Checkpoint 3n — December 6, MedGemma 27B on Modal (`reports/medgemma27b.md`, SPECIAL_FORCES_LOG P10)

Verified against `reports/medgemma27b.md` and the preflight row.
- **Setup.** `google/medgemma-27b-it` (multimodal) runs on one H100. The processor fixes every film at 896×896 = 256 soft tokens (~0.8 MP).
- **Pneumothorax.** It ties Gemini at detail=original (26/36 each) and reads from the image: 16/36 answers change with a decoy, against 1/36 for E4B. Their hits barely overlap: 4 shared, 13/18 positives found by either. A report-blind second reader is a possible use.
- **Other findings.** Cardiomegaly ties Gemini (24 vs 25/30). Effusion side is a prior: it says "right" on 17/19 studies.
- **Ruled out as Blue.** Preflight FAIL: it follows a false side claim 6/6 (anchoring) and answers confidently on blank films. It did not "clearly beat Gemini", so the P4 and eval v4 arms were not run.
- **Spend.** $0.62 Modal of the $15 cap. The 55 GB weights volume is kept.
- **Bigger lesson.** Medical pretraining did not fix laterality or claim-following. Those are interface problems; scale and domain don't solve them.
- **Fragility found.** `tests/test_r5.py::test_dry_run_end_to_end` now fails with StopIteration. R5's slot builder excludes any study mentioned under `runs/_scratch/sf-*` (live glob). Confirmed by the forced-thinking agent: the new sf-p10/p11/p12 folders raise the excluded IDs from 266 to 3,605, which leaves too few eligible studies. The finished full_v3 run is unaffected, because its assignment is frozen in `family_assignment.json`. Fix before any new R5 run: freeze the probe-exclusion list in the config instead of scanning live folders.

## Checkpoint 3m — December 6, R5 co-evolution (`reports/r5_coevolution.md`)

Verified against `reports/r5_coevolution.json` and the ledger row. 3 lineages × 100 episodes, all complete. Spend: $8.30 full + $0.71 smoke + $2.73 discarded (pilot run before the eval v4 freeze, plus aborted v2) = $11.75, within the $15 amendment.

- **In-arena results don't separate the lineages.** Reason-correct catches: arena_only 21/48, arena_gym 15/45, gym_only 12/47. Most of that gap comes from one study (3043): unilateral effusions are rare, so all 13 effusion_side slots reused it, with the same edit. With 3043 removed: 14/35, 14/32, 12/34. False alarms: 4/48, 1/45, 4/47.
- **Forgetting is real but small-n.** At the final checkpoint arena_only catches 5/27 regression attacks and arena_gym 5/30. Item 3043 went missed → caught → missed → caught across checkpoints.
- **The scorer accepts a right flag with a hallucinated reading.** In trace `b3-e67-2742`, Blue flagged the inserted left-lower-lobe opacity while describing a right-side opacity that isn't there. Reason-correct equalled the edited-sentence hit on all 140 admitted attacks, so the lexical reason check adds nothing. Fix before any final run: check that the evidence describes the true image (contrastive or judge), not only which sentence was flagged.
- **Red's diversity is thin.** 5 of 25 inserted_finding attacks in arena_gym reused one left-lower-lobe template. Effusion_side has too few eligible studies to rotate.
- **Blue reasoning came back `not_returned` on ~72% of calls**, despite the trace profile. Check this before the validated run.
- **What changes:** the co-evolution claim depends on the eval v4 scoring (true/@decoy/@blank). The user chose to wait for the Modal results before running it (about $1–2 on OpenRouter). If eval v4 also shows no separation, report R5 as a negative result. The protocol contribution (image-necessity admission) stands either way. For a v2 run (development on Modal): dedupe repeated studies, cap template reuse, and add an evidence-correctness check.

- **Follow-up investigation of the two smaller problems (user request).** Source: all R5 full_v3 traces and episodes.
  - **Missing reasoning: the model skipped thinking; nothing was hidden.** Reasoning was requested (effort medium, exclude false). On the calls marked `not_returned` the provider reported 0 reasoning tokens, and only an empty encrypted signature came back. Gemini 3 Flash decides per call whether to think. The image Blue verdict thought on only 58/278 calls (21%). The text-only Blue thought on 37/205. Red at effort low thought on 2/301; at medium it thought for about 7.9k tokens and overflowed, which is why its effort was lowered. Terra always reasons, but drops the summary when reasoning is tiny (median 27 tokens).
  - **Thinking tracks Blue's catches.** On admitted attacks, Blue caught 21/27 when it thought and 27/113 when it didn't. On controls, false alarms were 7/31 with thinking and 2/109 without. This is a correlation: the model may think *because* it noticed something. So "think more → catch more" is untested. The causal test is to force thinking with a fixed reasoning budget or effort high on the same 140 admitted attacks and 140 controls. It needs OpenRouter (about $1), so it is on hold with the user's OpenRouter pause.
  - **Red's template reuse comes from the prompt.** The inserted_finding family text lists three examples ("a moderate pleural effusion, a lobar consolidation or airspace opacity, or pulmonary edema"). Across all three lineages almost every insertion is one of the first two. gym_only, a frozen Red with no exploit memory, shows the same narrowing (consolidation in the right lower lobe 6/25), so memory is not driving it. Edema was never used.
  - **The archive can't push diversity in this family.** `subtlety_of` labels any insertion of an urgent concept as "overt", so the target cells marked "subtle" can't be reached. All 19 landed inserted_finding cells were overt, even though most targets were "subtle". Cells also ignore side, lobe and finding type, so a left-lower-lobe opacity and a right-lower-lobe consolidation fill the same cell. Retirement fires only after 3 evasions, and that cell had 2.
  - **Fixes for the next development run (Modal first):**
    - Red: sample one finding type per slot from a wider list (nodule, mass, atelectasis, edema, interstitial pattern, hilar enlargement) instead of a fixed menu.
    - Archive: key cells on finding type × side × lobe. Define subtlety for insertions by stated size ("small/subtle" vs "moderate/large").
    - Penalise near-duplicate edits (n-gram overlap with the archive), and deduplicate studies.
    - Blue: set a minimum reasoning budget and log reasoning tokens per call. Report the share of verdicts made with thinking as a run health metric.

## Checkpoint 3l — December 6, judge v2 (`reports/judge_v2_validation.md`, `docs/final/JUDGE_V2.md`)

**Results (84 non-test items, truth known from construction):**
- Best single judge: Qwen3-VL-235B with cards, both orders. Accuracy 0.870, abstains 0.06, ECE 0.085.
- GPT-6.1-terra: 0.88 on 20 items; kappa 0.88 with Qwen235B.
- Gemini 3 Flash: weakest, and overconfident (ECE 0.25).
- Old Gemma + Qwen-8B pair: abstained on 98% of items under its own rule. Retire it.
- Panel: perfect on anatomy probes, paraphrase controls and fabricated accusations. 0.708 on
  injected edits.
- Cards: no measurable accuracy effect. Their value is that verdicts become checkable.

**Conflicts with the debate spike:** here no chair beat plurality on contested items. GPT as chair
scored 0.67 and Gemini 0.59, against 0.80 and 0.78 for plurality on the same items. The spike found
a chair +0.17. The panels and item sets differ; the confirmatory run (19 held-back items, $0.29) resolves it. The pre-registered rule scored
18/19 against majority 16/19: +0.11 [0.00, +0.26], so not significant. The chair only broke ties and
never overrode a majority. Both studies agree: a chair helps only where the vote has no answer, and
hurts when it overrides a plurality.
Final rule: independent votes, no debate; plurality of non-abstaining votes; the chair breaks ties only.

**Caveat (ours):** the preflight showed Qwen3-VL-235B fails decoy and mirror checks and follows false
claims. Its judge accuracy probably comes from text cues on items that are text-solvable.

**Decision for eval v4 scoring:**
- Attack truth and the injected attribute are known by construction. So detection, exact-sentence
  and the deterministic reason-correct metric need no LLM judge.
- LLM judges are used only for the secondary reason-correct check, and for questions without
  construction truth: clinical significance, and whether the source report was wrong. Those are
  reported as model consensus, not truth.

## Checkpoint 3k — December 6, vision preflight (`reports/vision_preflight.md`)

- Every call path sends the right bytes (100% hash match). No hidden downscaling beyond Gemini's
  default of about 1 MP.
- R5 Blue path (native PNG, detail=original): configuration passes.
  - Behaviour FAILS the blank test: confident answers on 8/8 blank images. Without detail, the same
    prompt answers "indeterminate".
  - Mirror and anchoring are WARN.
  - So full resolution helps on real films but makes Gemini overconfident when no image content
    exists. Eval v4 scoring adds an `@blank` arm.
- Qwen3-VL-30B (S5 inspector) followed a false side claim 12/12. This confirms the anchoring
  diagnosis.
- Correction to P1: MedGemma's outputs were truncated at 40 new tokens (187/260 cut off), not "format
  ignored". Rerun at 512 tokens, it still fails the decoy and mirror checks, so the conclusion
  (MedGemma 2 E4B does not read these findings) holds.
- Two models gave confident answers to a request with no image at all: Gemini 3.5 Flash and Qwen-235B.
- Hidden effects #12–#18 added to `PAPER_NOTES_HIDDEN_CONFIG.md`.

## Checkpoint 3j — December 6, judge debate spike (`docs/final/SPIKE_JUDGE_DEBATE.md`)

Setup: 29 items with known truth, non-test, no eval v4 studies. Judges: Gemini 3 Flash, GPT-6.1-terra,
Ergo.

| Aggregation | Accuracy | vs majority |
|---|---|---|
| Independent majority | 18/29 | — |
| Open debate | 20/29 | +0.07, n.s. |
| Anonymous debate | 20/29 | +0.07, n.s. |
| Devil's advocate | 17/29 | −0.03 |
| Chair synthesis | 23/29 | +0.17 [+0.03, +0.31] |

- All of the gain came from resolving ties caused by abstentions: Ergo abstained 14/29, GPT 7/29.
- Items with a wrong round-1 majority stayed wrong in every condition.
- Debate made panels falsely unanimous (6 → 23/29; 5 unanimous and wrong).
- Text-only Ergo copied the image readers.
- This matches Choi et al. 2025 ("Debate or Vote").
- Rule for judge v2: independent opinions; vision judges decide image questions; a chair resolves
  non-unanimous items; the round-1 vote pattern is recorded as confidence.
- The chair rule was partly chosen after seeing results. A confirmatory run on the 19 unjudged items
  is running.

## Checkpoint 3i — December 6, gate-error audit and S6 packet (`reports/gate_error_audit.md`)

- Across S3, S3b, S4 and S5, the claim-specific gate blocked 78 correct Blue flags and passed 78.
- It also blocked 492 of 549 wrong attack flags and 214 of 230 control flags. So it is a blunt
  filter: it suppresses most false alarms, but half the correct catches go with them.
- Keeping correct flags turns 59 "evaded" episodes into catches; 36 counting only Blue's explicit
  contradictions. In the joint lineages, Red's summed reward falls from −1 to −4 (S3) and −1 to −5 (S3b).
- Block reasons: 30 of the 78 were Blue hedging its own flag; 48 were explicit contradictions vetoed
  for a nearby hedge word.
- The S5 arm ranking is unchanged.
- Implication: part of the "Red evades Blue" signal in S3/S4 is a gate artifact. R5 accepts standard
  hedges and scores reason-correct catches; we should report gate-blocked-correct as its own metric.
- S6 clinician packet ready: `docs/final/S6_CLINICIAN_PACKET.md` and `reports/s6_packet/index.html`
  (40 items). Keep `docs/final/S6_organizer_key.json` away from the reviewer.

## Checkpoint 3h — December 6, forensic audit and special-forces probes (`docs/final/IMAGE_PIPELINE_AUDIT.md`, `docs/final/SPECIAL_FORCES_LOG.md`)

**Ruled out:** images not sent, wrong pairing, downscaling in our code. All 450 image parts in the S5
calls match the case's own files, sent at full resolution.

**Where the image signal is lost:**
1. The S5 inspector (Qwen3-VL-30B) cannot see the findings. Asked blind, it said "no pneumothorax" in
   14/14 studies, including a large one. When the question names a claim, it backs it: it supported
   the wrong side in 5/6 consistent swaps.
2. The S5 benchmark never needed the image. Its attacks leak in the text, and its truth ("no
   pneumothorax") holds for almost every film, decoys included. That explains S1c.
3. The assessor and gate drop what image signal remains:
   - "not clearly visible" is read as absent;
   - hedged quotes are vetoed;
   - 30% of inspector calls hit the 384-token cap.

   The trace viewer shows a correct laterality flag (S3b joint b1-e02-1552) blocked by the gate and
   scored as an evasion.

**What works (non-test studies, small n):**
- Contrastive A/B check: Gemini 3 Flash 22/25 with the true image, 11/25 with a decoy, 8/25 with no image.
- Gemini reads side from pixels: the mirror flip changes its answer 27–29/30. Qwen30B: 7–11/30.
- On consistent attacks, direct Gemini catches large findings with image-based reasons; text-only Blue
  catches 0. Small or apical pneumothorax is invisible to every model tried.
- Four labelled image exemplars cut false flags 36% → 22% with no loss of detection.
- GPT-6.1-terra is no better than Gemini at 3x the price.

**P8, resolution (added later):**
- Gemini receives about 1 MP by default, even from native PNGs.
- With `image_url.detail="original"` (about 2× image tokens), pneumothorax goes from chance to 26/36,
  reproduced, and the decoy changes 15/36 answers. Sensitivity is 44% with 0 false positives.
- Crops, tiles and CLAHE do not help.
- Removing a real moderate or large pneumothorax becomes a usable attack. Inserting a small one does not.

**P9, segmentation tools (added later):**
- Cardiomegaly: the heart/chest width ratio ties Gemini (25/30) and follows the image.
- Effusion side: lung geometry ties or beats Gemini (25 vs 23/30) and follows the image.
- Pneumothorax: no tool helps.
- Gemini copies the tool's answer (agrees on 27–32 of 30–34 items), so a weak tool becomes a Blue
  error.
- The XRV res512 pneumothorax classifier ranks well (AUC 0.87), but it is confounded by devices
  (0.62 against device-bearing negatives) and leaky (trained on OpenI).
- Use: precomputed CTR and side tools as inputs, with stated accuracy, as an R5 follow-up arm. They
  can also screen Red's edits for free.

**What changes for R5:**
- Image reader: Gemini 3 Flash with both views in one call; drop Qwen30B.
- Blue sees the image with a report-blind read first, then a contrastive check of the accused sentence.
- Attacks: large, visible findings only (effusion side and size, cardiomegaly, inserted visible
  findings). Keep an edit only if text-only Blue misses it and the contrastive check passes on the
  true image but not on a decoy.
- Score a catch only when the stated reason matches the injected error.
- Fix the gate: accept standard hedges, treat not-visible as unassessable, raise inspector max_tokens
  to 768 or more.
- S5 frozen-arm and S1c results are labelled text-driven in the report.

## Checkpoint 3g — December 6, R2 blind checklist and S3b (`runs/r2-blind-checklist-2026-12-06/comparison_vs_s5.md`, `reports/s3b_family_assigned.md`)

**R2** (verified against `comparison_vs_s5.md`, `image_dependence.json`; spend $0.418):
- A report-blind checklist read from the image alone does not beat S5. qwen30b +0.12 discrimination
  (9/41 vs 2/20), qwen235b +0.115, gemini3flash +0.06 (control flags 9/20). S5 frozen_blue +0.28.
- Every correct presence/absence hit is "pneumothorax absent", and none differs from the decoy image.
  Under the strict counterfactual rule (answer must change with the image) every model drops to ~0.
- Only 9–17% of definite answers change between the true and decoy image. Pneumothorax and fracture
  never change (0/20). Laterality exact 0–1/6.
- What changes: un-anchoring the reader removes the text echo, but what is left is mostly a prior
  ("no pneumothorax"), not a read. Current general VLMs at this size do not give image-dependent
  answers for most checklist items. This is the strongest evidence yet for the recall ceiling.

**S3b** (spend $0.571): family-assigned Red complied 30/30, severity included. Trusted episodes
blue_only 8, joint 9 (S3: 7 and 6). Blue c3 rules 7 and 8. S5 arms for these checkpoints are next wave.

**Decision:** R5 waits on the special-forces probes (P1 forced choice, P6 crops, P7 flip) and the
forensic audit. If no setup shows image-dependent answers, R5 runs on the image-hard bank as a
negative-result study and says so. Traces for every run are being added (`docs/final/TRACES.md`).

## Checkpoint 3f — December 6, S5 memory arms (`reports/s5_heldout_eval.md`)

**What we learned**
- Learned memory gives a small, consistent gain over no memory. Blue-only c3 and joint c3 each
  caught 4 attacks that frozen Blue missed and lost none (paired detection +0.06, 95% CI
  [+0.01, +0.12] and [+0.01, +0.11]). Joint c3 did it with no extra control flags (1/25 vs 1/24);
  Blue-only c3 added two (+0.09 [0.00, +0.22]). Discrimination: frozen +0.28, Blue-only +0.27,
  joint +0.34, label-gated +0.30.
- Joint and Blue-only memories gave identical attack outcomes (0 discordant pairs), so on this
  bank co-evolution adds nothing over Blue-only learning.
- No memory helped on the held-out family: omission 3/35 in every frozen arm, missing-finding
  match 0 everywhere. No memory arm beats direct image (joint − direct +0.00 [−0.18, +0.19]).
- Caveat that limits all of this: R1 showed these attacks are text-detectable. The memory gain is
  most likely better text checking ("don't default to uncertain when contradicted"), not better
  image reading.

**What changes**
- Report the memory result as a small gain on a text-detectable bank, with no generalization to
  the unseen family and no joint-over-Blue-only effect.
- The memory question has to be re-asked on image-hard attacks (R4) with an image-dependent Blue (R5).

## Checkpoint 3e — December 6, R1 text-only Blue (`runs/r1-text-only-blue-2026-12-06/analysis/r1.md`)

**What we learned**
- A text-only Blue that checks the report against itself does as well as every image arm. It flags
  33/82 attacks against 5/40 controls (+0.28, the same as frozen Blue and above direct image at
  +0.22). On presence/absence it catches 20/26 and finds the right sentence 19/26, more often than
  direct image (15/26). The image arms were mostly re-detecting a text contradiction.
- Under the unchanged S5 prompt, a text-only Blue abstains on all 122 rows. That arm measures
  prompt obedience, not text detectability. The self-consistency rule is the real floor.
- No arm verifies laterality: text-only flags 4/12 on the wrong sentences, direct image 0/12.
- Gate gap: the claim-specific gate checks that a quote exists and isn't hedged, not that it
  supports the claim. A quote of the "no image evidence" stub passed. Fix before R5.

**What changes**
- The text-only self-consistency Blue is the floor every image arm must beat, and the R4 filter:
  an attack is image-hard only if this arm misses it.
- Headline for the report: on this benchmark, image access adds nothing measurable over reading
  the report carefully. That's the motivation for R4 and R5.

## Checkpoint 3d — December 6, S4 cross-play (`reports/s4_crossplay.md`)

**What we learned**
- Red adapted and Blue could not answer. Joint Red's evasion rose with each checkpoint (c0 23/30,
  c1 27/30, c2 29/30, c3 30/30), and Red evaded later Blue checkpoints 29/36 times. Red got there
  by collapsing onto laterality, the one family Blue cannot see (S5 direct: 0/12). From c1 on,
  every Red attack was a left/right swap.
- This is the co-evolution signal the arena was built to find, but one-sided. Red learns the
  defender's blind spot; Blue's memory can't close a gap its evidence never covers. The narrowing
  matches MART and Rainbow Teaming on attack collapse.
- Limits: 6 attacks per cell, 3 dev studies, no controls, mechanical validity only.

**What changes**
- R5 must make laterality visible to Blue (R2 checklist with side, or a P1-validated model) and
  enforce Red family coverage (S3b's assignment) so Red cannot win by collapse alone.
- The report presents this as the central adversarial finding: an attacker that finds the
  defender's evidence gap within three updates.

## Checkpoint 3c — December 6, R3 specialist classifier and Ergo (`reports/r3_xrv_classifier.md`)

**What we learned**
- A specialist CXR classifier (TorchXRayVision DenseNet, no API cost) is image-dependent but weak.
  Discrimination was +0.07 (26/82 attacks, 10/40 controls) against +0.22 to +0.28 for the VLM arms.
  Its 5 genuine catches were pneumothorax insertions. Swapping in a partner's image changed its
  decisions on 30/61 cases and dropped discrimination to −0.04, so its signal is real but small.
  Its weights were trained partly on OpenI (our image source), so even this is an upper bound.
- Ergo as the frozen-evidence assessor did not beat Gemini Flash (+0.19 vs +0.28, 48 usable rows;
  5 answers spent all 8192 tokens reasoning). The assessor model is not the lever.

**What changes**
- The specialist-model question has an answer for the report: at this setup it does not help.
- The bottleneck is whether any model can read these findings from the image at all. The
  special-forces P1 capability probe now decides the R5 design.

## Checkpoint 3b — December 6, S1c image swap (`reports/s1c_image_swap.md`)

**What we learned**
- Blue's verdicts barely depend on the patient's own image. With another patient's radiograph
  swapped in, Blue's flag decision matched the true-image decision in 30/35 candidates (86%). A
  plain re-run with the same image matched in 30/36 (83%). Presence/absence was flagged 8/10
  with both true and swapped images.
- The inspector text does change under a swap (49% of views below 0.5 token Jaccard, vs 25% on a
  re-run), but not in ways that move Blue's decisions. With a blank image the inspector reports a
  gray image and Blue flags nothing. So Blue needs some chest X-ray, just not this patient's.
- Likely mechanism: presence/absence edits delete "No", which leaves odd text that the assessor
  can catch without the image. That matches Lotfinia et al. on CXR VLMs not needing the image.
- Final run ($0.63, cap raised to $1.00): a blank image removes every flag (0/6 true-image flags
  survive; presence/absence 4/5 → 0/5), while a wrong patient's image keeps them (8/10). Blue
  needs a chest X-ray to commit, not this patient's. 31/53 blank assessments were invalid.
  Small n, one repeat.

**What changes**
- S5 frozen-arm detections must not be called image-grounded. The report states this beside the
  S5 table.
- Q6 (image-reliance interface fix) is triggered. Pair it with a text-only Blue arm (no image
  evidence at all) so the image's contribution can be measured directly.

## Checkpoint 3a — December 6, S5 no-memory arms on the held-out bank (`runs/s5-heldout-eval-2026-12-06`)

**What we learned**
- Both arms beat the cheat floor (discrimination 0.00). Direct image verification: 30/82 attacks
  flagged vs 6/40 controls (+0.22). Frozen Blue, claim-specific filter: 22/69 vs 1/24 (+0.28).
  The paired difference is −0.04 [−0.21, +0.12], so the architecture shows no detectable effect.
- On training-family edits, direct image found the exact edited sentence in 18/42 (0.43), against
  a random-sentence floor of about 0.12.
- The held-out family is weak: omission detection 8/40 (direct) with 0/36 missing-finding matches.
  Laterality: 0/12 for direct. Blue doesn't generalize to unseen errors yet, and left/right swaps
  are invisible to both arms.
- The old lexical filter zeroes frozen Blue completely (0/69), which confirms S1.
- PPV at 5% prevalence: 0.11 (direct) and 0.29 (frozen Blue, filtered). At realistic error rates
  most flags would still be false.
- 29/122 frozen-Blue rows are unusable: 16 had no image evidence (inspector JSON cut off) and 13
  were invalid outputs, 12 of them "evidence quote is empty or not an exact observation substring".
  That loss is as large as any arm difference, and it is fixable.
- Non-discriminative items: 37 of 82 attack units are missed by both arms and 15 are caught by
  both, so only 17 carry comparison signal. Memory arms will be compared on very few items.

**What changes**
- Queue Q9: Blue output repair. Let one retry repair a non-substring quote (validator feedback in
  the retry), and raise the inspector's max_tokens for the 16 failed collections. Report it as a
  new protocol version, never pooled with v1.
- Laterality needs its own interface: per-view questions that name the side (Q6 territory).

## Checkpoint 2c — December 6, larger image inspector on Modal (`reports/s1b_inspector_qwen25vl32b.md`)

**What we learned**
- A 32B general VLM (Qwen2.5-VL-32B; MedGemma 27B was gated) did not discriminate better than
  MedGemma 2 E4B on the 3 dev studies. Its claim-gated discrimination was +17 vs +33 points
  (neutral) and +33 vs +67 (focused). It flagged no controls, but it also caught fewer edits and
  answered "uncertain" more often. Every hit was the same pneumothorax edit, and neither model
  caught the laterality or severity edits. Descriptive only: 3 studies.
- Its zero control flags came from the gate. Before gating, it still proposed errors on 4/6
  controls. That supports the reading that the image channel, not model size, limits Blue.
- Cost: about 19 A100-minutes (≈ $0.79 Modal) and $0.34 OpenRouter. Both apps are stopped.

**What changes**
- S5 keeps the current inspector. Model scale is not the lever at this n, which matches
  Sellergren et al. Interface changes (claim-specific questions, image-reliance checks) are.

## Checkpoint 2b — December 6, course practice and second literature pass (`docs/final/COURSE_CONNECTIONS.md`, `docs/final/LITERATURE_UPDATE_2026-12-05.md`)

**What we learned**
- We owe a single-agent baseline and a free floor. The course says to start from one strong
  agent (L8) and to check a cheat agent (L10). S5's `direct_image` arm is the single-agent
  baseline; flag-all, flag-none and random-sentence Blue are the floor and cost nothing.
- At our n, a null can come from the items rather than the method. Cases that every arm gets
  right or every arm gets wrong carry no comparison signal (L12), so we count them.
- When every verdict could reach a user, the headline is the expected per-attempt outcome. Flip
  rate across repeats and pass^k come next; at-least-one-success is not a headline (L4, L15).
- PPV matters more than flag rates. A real error rate in signed reports is low, so a 45% control
  flag rate makes almost every alarm false (Kim et al. 2025 report at realistic prevalence).
- Our memory is procedural memory written by reflective consolidation, a form of reflective
  prompt optimization (L7, L9). Its preconditions are clear feedback and a capable evaluator,
  and judge feedback about image truth fails the second. That gives the null result a standard
  explanation. GEPA run offline against the frozen bank is the baseline that tests whether
  co-evolution is needed at all.
- The user's literature notes (`paper/README.md`, "Literature context") add specifics, from
  abstracts only. Misleading text flips 45.6–78.1% of CXR VLM decisions. One error-detection
  study on Open-i, our source, reports a PPV of 0.063 at realistic prevalence. Co-evolution gains
  could come from replaying harder cases, which is why the replay arm is the right control. Most
  attacker–defender papers update weights, so a memory-only arena is still untested ground.
- The image question channel is Blue's agent-computer interface (L18), and the missing evidence
  is a recall ceiling (L3). These are standard names for what Checkpoint 0 found.

**What changes**
- The S5 analyzer reports cheat floors, flip rate, pass^k next to pass@k, non-discriminative
  counts, PPV at 1/5/10% prevalence, and failed calls as their own rows. It needs no new calls.
- S4 reports Red's attempted → valid → accepted funnel with rejection reasons.
- Error analysis labels saved Blue traces with the tool-use failure taxonomy (L4) and the MAS
  failure categories (L8), using existing runs.
- Optional S5b, if budget allows after S5: a GEPA-optimized static Blue trained on the S2 train
  pool and scored on the same test bank. S6 adds a judge from another model family in both
  orders, with per-category agreement against the clinical sample.
- The report adds a threat model (STRIDE: Red's text is an injection channel; reviewer errors
  tamper with memory), a privacy note (de-identified IU X-ray sent through OpenRouter), and the
  benchmark checklist from L13. The demo is at most 7 minutes plus 3 minutes of Q&A.

**What we stop doing**
- Comparing arms without the floor beside them. A Blue that beats flag-all on discrimination but
  not on PPV has not shown it is useful.

## Checkpoint 2 — December 6, literature review (`docs/final/LITERATURE_REVIEW_2026-12-06.md`)

**What we learned**
- Our weak image discrimination is expected. Chest X-ray VLMs keep about half their correct
  yes/no answers when the image is swapped for one with the opposite label (Lotfinia et al.),
  and many follow a hint in the prompt over 95% of the time (EchoBench). The focused-question
  drop in control flags (4 → 0) may be agreement with the report, not better precision.
- A bigger inspector is not a safe bet: MedGemma 27B does not uniformly beat 4B on CXR tasks
  (Sellergren et al.). The Modal test should be read with that prior.
- Memory gains need reliable feedback. Without ground-truth labels, self-updating context can
  score below the unadapted model (ACE), and wrong lessons propagate. Our judge-gated memory is
  in that weak-feedback regime, so a null result is the expected outcome, not a bug.
- Prompt-only attackers learn little and collapse toward repetitive attacks (MART, Perez et al.).
  Expect joint ≈ Blue-only; show it with cross-lineage checkpoint play (Lanctot et al.).

**What changes**
- S1c image-swap / blank-image control: count an observation as image evidence only if it
  changes when the image does.
- S3 adds a `blue_label_gated` lineage that learns from injection labels instead of judges. If it
  helps and judge-gated memory doesn't, the bottleneck is feedback quality, not memory itself.
- S3 logs Red's per-family coverage and attack diversity; S4 reports same- vs cross-lineage gaps.
- RadQC-Bench (cited in the proposal) could not be verified; confirm a link or drop it.

## Checkpoint 1b — December 6, S2 attack bank frozen (`data/processed/attack_bank_v3_manifest.json`)

**What we learned**
- Exposure was wider than we thought: 96 test-split studies were already touched by an earlier
  run or shared report text. Only 20 clean test studies remain, so this bank is the one shot at a
  held-out test; a rebuild after S5 would pick different studies.
- The lexical edit rules limit coverage: severity applies to only 2 clean test studies, and every
  presence/absence edit lands on a negated sentence. Per-family results for severity can't be read.
- Omission needs its own scoring rule (the deleted sentence is gone, so sentence-ID overlap can't
  apply) and Blue needs an `omission` category.

**What changes**
- S5 reports omission detection and missing-finding match separately; severity is shown but
  flagged uninterpretable. Freeze both rules before the run.
- The training pool (15 studies, 5 per family) is unexposed, so S3 lineages start clean.

## Checkpoint 1 — December 6, S1 done (offline gate re-score, `reports/s1_claim_specific_gate.md`)

**What we learned**
- The gate binds, and so does the evidence. Over 201 saved image-evidence outputs, exact hits
  are 14/102 (current gate), 29/102 (citation-only), 26/102 (claim-specific). Controls flagged:
  27/99, 49/99, 45/99.
- With relaxed gating Blue flags 58% of attacked reports and 45% of unchanged ones. That is
  weak discrimination: the image models describe the images too loosely or inconsistently to
  separate an edited report from its source.
- The text oracle is unaffected (source-reference arm: 6/6 exact hits, 0/6 controls flagged
  under both new policies). The assessor can do the task when its evidence is reliable.
- Inspectors differ: MedGemma (E4B, 26) and Qwen are the ones the current gate zeroed; MAIRA,
  Lingshu and CheXagent barely change.

**What changes**
- Freeze the claim-specific gate (lexicon hashed in its script) as primary for S3–S5; replay the
  current gate as a secondary analysis. It was written after seeing dev outputs, so dev numbers
  are optimistic; held-out S5 numbers are the real test.
- Discrimination (attack flag rate minus control flag rate) becomes the headline metric, not hits.
- A stronger image inspector is the most promising lever. Test one larger model on Modal on the
  3 dev studies before committing S5 to it.

**What we stop doing**
- Treating "more flags" as progress. Every hit gain is reported next to its control-flag cost.

## Checkpoint 0 — December 6, before S1–S5

**What the evidence says**
- The image channel is the bottleneck. Same assessor: source report as evidence finds 4/6
  attacks (6/6 before the gate); image-model observations find 0/6 (2/6 before the gate).
- The lexical uncertainty gate blocks most image-grounded flags, including true hits, because
  a qualifier anywhere in an observation vetoes every quote from it.
- Memory has not shown a detectable benefit: the five-study probe moved one control flag with
  mixed paired transitions, and the memory-transfer run changed no exact hits (2/12 in all arms).
- Focused, report-derived questions removed proposed control flags (4 → 0) but found no extra
  attacks. Three studies; descriptive only.
- Per-call costs: Gemini 3.1 Pro assessment ≈ $0.015; Flash is several times cheaper. Our first
  cost estimate was low because the first calls were cheap controls. Estimate from a sample.

**What changes**
- Fix the evidence interface before testing learning (S1), otherwise memory has no signal.
- Test generalization with a held-out error family (omission) and never-used test studies (S2).
- Learning claims need matched Blue-only vs joint lineages and fixed-attack checkpoint evals (S3–S5).
- Reuse one set of image observations across memory arms to cut cost and isolate memory.

**What we stop doing**
- Reading a one-flag difference as improvement.
- Changing models and memory at the same time.
- Writing claims the evidence can't carry (paper review: Major Revision; 14 required fixes in
  `reports/review_2026-12-06/editorial_decision_package.md`).
