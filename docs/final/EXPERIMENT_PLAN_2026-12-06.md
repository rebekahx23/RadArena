# Experiment plan: co-evolution under fixed evaluation (December 6)

Frozen registry: `configs/experiment_plan_2026-12-06.json`. Ledger of completed work:
`docs/final/EXPERIMENT_LEDGER.md`. This plan answers the proposal's hypothesis (co-evolving
agents learn verification strategies that generalize to unseen error types) and the midway
feedback (held-out comparison with fixed models/tools, joint vs Blue-only learning, fixed
attack set for checkpoints, clinical sample, repeats and uncertainty, detection separate
from localization and correction).

## Where we start (evidence as of December 6)

- With the source report as evidence, the frozen assessor finds 4/6 attacks (accepted) and
  6/6 (proposed). With image-model observations it finds 0/6 accepted, 0–2/6 proposed.
  The image-evidence channel and the lexical uncertainty gate are the bottleneck.
- Historical memory transfer changed no exact hits. Focused questions changed no hits but
  removed 4 proposed control flags (3 studies; descriptive only).
- No matched Blue-only vs joint lineages exist.

## Infrastructure policy

- **Development on Modal, final on OpenRouter.** Iterate prompts, gates and interfaces with
  self-hosted open models on Modal (image inspectors already deployed: MedGemma 2 E4B, MAIRA,
  CheXagent). Once the protocol is frozen, rerun every reported condition end-to-end on
  OpenRouter-hosted models so a reader can reproduce with one API key. Development results
  are never pooled with final results.
- Every run gets its own folder under `runs/`, a frozen config, an audited spending cap, and
  a ledger row. Retries resume into a new folder with `resume_provenance.json`; nothing is
  overwritten. Smoke tests go in `runs/_scratch/` (gitignored) so final folders stay clean.

## Steps

| Step | Question | Design | Where | Cap |
|---|---|---|---|---|
| S1 | Is the gate or the image evidence the weak link? | Offline: re-score all saved image-evidence outputs with a claim-specific uncertainty gate (uncertainty must mention the accused sentence's finding/side); report accepted/proposed/control flags beside the current gate. Then a text-oracle ladder on the 3 dev studies: source text (done), hand-checked image description (needs a human), raw VLM (done). | Local, no calls | $0 |
| S2 | Frozen attack bank with a held-out error family | ReXErr-style categories. Training families: presence/absence, laterality, severity. Held-out family: omission of a finding (or size/measurement). 20 test studies × (3 training-family attacks + 1 held-out attack + 1 unchanged control). Lexical edits where possible; LLM Red for families that need it; validity screened by two judges from different model families; a 30-item sample reserved for clinical review. | Red generation on OpenRouter Flash | $1.00 |
| S3 | Matched lineages: Blue-only vs joint | Same 15 training studies, 3 blocks of 5, same models, same update budget. Blue-only: Red frozen at checkpoint 0. Joint: both update. Save memory checkpoints after each block (c0–c3) for both lineages. | Dev on Modal, final on OpenRouter Flash | $3.00 |
| S4 | Is there real adversarial competition? | Cross-play: each Red checkpoint attacks the dev studies; each Blue checkpoint defends. Report valid-and-evaded rate by (Red ck, Blue ck), Red no-op/invalid rate, and whether Blue gains persist against later Red. | OpenRouter Flash | $3.00 |
| S5 | Does learned memory beat no learning and direct verification on held-out studies and unseen errors? | Arms: direct image verification, frozen Blue (empty memory), Blue-only c3, joint c3. Fixed S2 attack bank, 20 studies, 2 repeats. Image observations collected once per candidate and reused across memory arms. Report detection, exact sentence, category, correction, control-flag rate, abstention, invalid; per-family incl. held-out; study-level paired bootstrap CIs. | OpenRouter Flash (+ inspector) | $4.00 |
| S6 | Do model judges agree with a clinician? | 30-item sample (attacks, controls, Blue accusations) reviewed by a qualified clinical reviewer at UCSF; separate introduced errors from source-report issues; report agreement and disputed cases. Swap one judge to a non-Gemini family to remove contestant/judge overlap. | Human + OpenRouter | $0.30 |

### Additions from the course and second literature pass (Checkpoint 2b)

| Item | Where | Cost |
|---|---|---|
| Cheat floors: flag-all, flag-none and random-sentence Blue, scored like every arm | S5 analyzer | $0 |
| Flip rate, pass^k next to pass@k, expected per-attempt outcome as the headline | S5 analyzer | $0 |
| Non-discriminative items (all arms right / all wrong), overall and per family | S5 analyzer | $0 |
| PPV at 1%, 5% and 10% error prevalence | S5 analyzer | $0 |
| Failed and interrupted calls reported as rows (e.g. truncated inspector JSON) | S5 analyzer | $0 |
| Red funnel: attempted → valid → accepted, with rejection reasons; attack diversity | S3/S4 | $0 |
| Tool-use and MAS failure taxonomy over saved Blue traces | Error analysis | $0 |
| S1c image-swap / blank-image control (observation counts as evidence only if it changes with the image) | S1c | $0.40 |
| S5b (optional): GEPA-optimized static Blue on the S2 train pool, scored on the test bank | After S5 | ≤ $1.50 |
| S6: judge from another model family, both orders, per-category agreement with the clinical sample | S6 | in S6 cap |

Total OpenRouter caps: **$11.30**, plus S1c ($0.40) and optional S5b ($1.50). Modal development spend is tracked separately from the
Modal billing page; workers are stopped after every run.

## Rules

- Freeze S2's bank and S3's checkpoints before S5; no test-set feedback reaches memory.
- Report disputed attacks, invalid outputs and interrupted calls as their own rows.
- Patient identity is unverified: claims are study-level, not patient-disjoint.
- A null result (no memory benefit) is reported as-is.

### Amazon Ergo (added December 6 at the user's request)

`amazon/ergo-1.0` on OpenRouter is text-only ($1/M input, $3/M output), so it cannot inspect
images. It is used in two places. (1) A secondary S5 arm, `frozen_blue_ergo`: frozen Blue with
the assessor swapped to Ergo, reusing the frozen image evidence ($1.00 cap). (2) A candidate S6
judge from a model family that is not a contestant. Self-hosting on Modal is not worth it: the
smallest checkpoint is about 626 GB.
