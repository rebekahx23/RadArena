# Why the arena doesn't force image use, and the redesign (December 6)

Worked through as questions, checked against the code and the saved S5/S1c runs.

## 1. What does the image model actually receive?

In S5 the inspector gets the **candidate report** inside its question (`collection.question = focused`,
`scripts/run_followup_experiments.py:focused_question`: "Check each supplied report claim against
ONLY this image..."). A VLM shown a claim tends to agree with it; EchoBench reports that most medical
VLMs follow a hint in the prompt over 95% of the time. So the "image check" is mostly a check of the
report against itself. **Root cause 1: the inspector is anchored on the text it is supposed to verify.**

## 2. What does Blue's judge see?

The frozen-evidence assessor (`neutral_blue.AssessFrozenEvidence`) sees the report and the inspector's
text, never the image. If the inspector text echoes the report, Blue is comparing text with text.

## 3. Can the attacks be caught without the image?

Yes. A real S5 presence/absence attack reads `FINDINGS: pneumothorax.` (the edit deleted "No"), while
the impression still describes improvement with no pneumothorax. That is broken, self-contradictory
text. **Root cause 2: the attacks are text-detectable, so nothing in the game rewards looking at the
image.** S1c agrees: swapping in another patient's X-ray left Blue's flags unchanged (8/10), and a
blank image removed them all, because Blue needs to see an X-ray before it commits, not the right one.

## 4. Why didn't learning or co-evolution show up?

- Memory cannot add evidence the interface never delivers (the "recall ceiling"). The rules Blue
  learned ("check laterality carefully") are right in spirit but cannot act on observations that
  don't depend on the image.
- Feedback was thin and noisy: of 45 S3 episodes, 11 were lost to invalid Blue quotes and 9 to judge
  disagreement. Label-fed Blue got 10 usable episodes, the judge-gated lineages 6–7.
- Red's reward is "evade Blue". With a text-reading Blue, Red learns text tricks. Joint Red did
  learn one: "add the finding to both findings and impression", which makes edits text-consistent.
  That is the co-evolution signal, aimed at the wrong channel.

## 5. So what must be true for the vision to work?

1. **Blue's evidence must depend on the image.** Ask the image model *before* it sees the report.
2. **Attacks must be refutable only by the image.** An edit is valid only if it is internally
   consistent and a text-only Blue cannot catch it.
3. **Feedback must be reliable.** Learn from injection labels (which are known exactly), not only
   from judges, and repair invalid quotes instead of discarding the episode.
4. **Progress must be measured against fixed opponents** (S4 cross-play) on image-hard attacks.

## Redesign experiments (wave 2)

| ID | What | Tests | Cost |
|---|---|---|---|
| R1 | **Text-only Blue** on the S5 v1 cases: no image evidence at all | How much of current detection is text-only. This becomes the floor every image arm must beat | ≈ $0.3 |
| R2 | **Report-blind structured read**: a fixed CXR checklist (pneumothorax, effusion L/R, consolidation/opacity L/R, cardiomegaly, edema, atelectasis L/R...) answered from the image alone, then compared with the candidate in code. Plus a **counterfactual check**: an answer counts only if it differs between the true image and a decoy image | Whether an un-anchored image read can verify claims, laterality especially | ≈ $1–2 |
| R3 | **Specialist classifier tool**: TorchXRayVision (DenseNet trained on CheXpert/MIMIC/NIH, 18 pathology probabilities, runs on CPU) as a pathology-presence tool | The TA's question: does a specialist image model help? Presence only, no side | $0 |
| R4 | **Image-hard attack bank (v4)**: Red edits made text-consistent (propagated to the impression), kept only if R1's text-only Blue misses them. New edits on the same 20 held-out test studies (memory never trained on them) | The real image-verification test | ≈ $1 |
| R5 | **S3c co-evolution rerun** with the R2 interface (plus R3 if it helps), label feedback plus validator-guided quote repair, family-assigned Red with the image-hard constraint | Red improves *and* Blue improves on the image channel; S4 cross-play on R4 | ≈ $3 |

R1, R2, R3 run in parallel now. R4 needs R1's text-only Blue. R5 needs R2/R3 to show a working image
channel first; if no image channel beats text-only Blue, that is the honest headline.

## Added: image-bearing memory and rapid probes (user idea, December 6)

Memory today is text rules. Since each report is paired with its image, memory can store **visual
exemplars**: the image, the report, what was wrong and the correct finding. Blue then retrieves
similar cases and compares the new image against images it has learned from. Blue's judge must see
the images for this to matter; Gemini 3 Flash accepts them.

Before building it into the arena, a rapid-probe agent tests the chain cheaply on non-test studies
(log: `docs/final/SPECIAL_FORCES_LOG.md`):
P1, can any available VLM see the finding at all (forced choice, decoy-checked)?
P2, does a report-blind first pass help the judge?
P3, do image exemplars in memory help (k = 0/2/4)?
P4, can the model pick which of two sentences matches the image?
P5, rerun the best setup on the best model.
Budget ≤ $6 OpenRouter + ≤ $5 Modal. Its result picks the model, interface and memory form for R5.

## Added: pushing both sides harder (December 6)

Red has only tried the two easiest moves (delete a "No", swap a side), then stopped exploring once
one worked. Blue has only faced attacks text could catch.

- **Red v2** (`docs/final/RED_V2.md`, being built):
  - It only gets credit for edits that read consistently and that text-only Blue misses.
  - Richer edit families: plausible inserted findings, consistent omissions, size and extent,
    within-side location, devices, multi-attribute edits.
  - A Rainbow-style archive that rewards filling unexplored attack cells, plus memory of which
    attacks evaded which Blue.
- **Blue side probes** (special forces):
  - P6 hemithorax crops, so side comes from the crop, not the model's left/right reasoning.
  - P7 mirror-flip test: a model that reads side from pixels flips its answer when the image is
    flipped.
- **Scale:** an episode costs about $0.02, so R5 can run 100+ episodes per lineage instead of 15.

## Added: exploit retirement and a forgetting check (user idea, December 6)

- **Retire a move once it works K times** (default 3, per family × region × subtlety cell). Red
  must find new moves. Blue gets the K evasions as feedback.
- **Regression suite:** every attack that ever evaded Blue is frozen and replayed against each
  new Blue checkpoint (Blue calls only). The output is a forgetting matrix (rows: checkpoints,
  columns: past exploits). It shows what Blue learned (missed → caught) and what it forgot
  (caught → missed), as in continual-learning evaluation.
- **Reactivation:** a forgotten exploit goes back into Red's playbook, so Blue has to keep its fixes.

## Added: Blue gym (user idea, December 6)

Between arena rounds, Blue trains only on its failure bank (misses and false alarms, with exact
label feedback). It writes text rules and labeled image exemplars, plus an optional GEPA pass.
Back in the arena it is scored on three non-test sets:
- new instances of the same failure types on different patients (the main measure, so it can't
  memorize);
- the regression suite (retention and forgetting);
- ordinary cases (no collateral damage, especially false alarms).

R5 compares arena only, arena + gym, and gym only (a replay curriculum with no live Red). If
arena + gym wins, the adversary's value is shown: Red finds the weaknesses, and the gym fixes them.
Spec: `docs/final/BLUE_GYM.md`.
