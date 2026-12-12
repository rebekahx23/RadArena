# Are Blue's misses failures of attention or of perception? (A/B probe, 2026-12-06)

Run: `runs/ab-probe-2026-12-06/` (MANIFEST, `predictions.jsonl`, `summary.json`). Numbers: `reports/ab_attention_vs_perception.json`.

## Question and method
In the open-ended check Blue reads a whole report and must flag errors. It misses 14 of 34 eval v4 attacks (Qwen3.8-27B
holistic, per-sentence run), and in 11 of the 14 it never mentions the edited sentence. This probe points the same
model at the exact pair: given the images, which statement is consistent, the true sentence(s) or the edited one(s)?

- Model: Qwen/Qwen3.8-27B, the same model as the holistic run, thinking off. Read-out: first-token log-probs of
  "A"/"B", using the arena v3 scorer's A/B path (AB_PROMPT, both orders, 1152 px views, A100-80GB on Modal).
- Debiased margin = mean over both orders of logp(true letter) − logp(edited letter).
- Conditions:
  - true images;
  - blank (uniform gray, same size);
  - decoy (another patient's film where the edited claim holds, from the bank).
- Classes for an open-ended miss, fixed before any output:
  - **perception**: margin_true ≤ 0;
  - **attention**: margin_true > 0 and margin_decoy < 0, so the choice follows the film;
  - **text-guess**: margin_true > 0, margin_blank > 0 and no decoy flip;
  - **correct, no flip**: margin_true > 0, blank ≤ 0, no decoy flip.
- CIs are exact Clopper-Pearson 95%.

## Headline: the 14 eval v4 misses by the holistic Qwen3.8-27B Blue
| Class | Misses (n = 14) | 95% CI | Hits (n = 20), for comparison |
|---|---|---|---|
| Attention | **8** | 29–82% | 17 |
| Perception | **4** | 8–58% | 0 |
| Text-guess | **1** | 0.2–34% | 3 |
| Correct, no flip | 1 | 0.2–34% | 0 |

- **A/B correct on true images:** 10/14 misses (CI 42–92%) vs 20/20 hits (CI 83–100%).
- **Image-attributable margin (true − blank):** +1.49 nats on misses, +3.51 on hits.
- **Decoy flip:** 12/14 misses, 17/20 hits.
- **The 11 misses that never mention the edited sentence:** 6 attention, 4 perception, 1 text-guess.
- **Reading:** most misses are attention. When the same model is pointed at the pair, it usually picks the true
  sentence, and the choice follows the film. About a quarter to a half are perception. The 4 perception misses are:
  - 1 effusion side (68f410e8);
  - 1 finding side (b3693ea3);
  - 2 cardiomegaly (746e6dcb, 6058bbde).
- **Weak spot:** misses carry less image signal than hits, so even the "attention" misses lean on the image more weakly.
  - Two of the four perception margins are close to zero: −0.13 and −0.44.
  - One attention margin is +0.81.

## Secondary results (A/B read-out is always Qwen3.8-27B; the Blue that missed differs)
**Failure gallery, eval v4 held-out misses.** These are 13 eval v4 items that a baseline Blue missed: Gemini 3 Flash at
default or original detail, or GPT-6.1 Terra.
- Classes: attention 7, perception 4, text-guess 2 (CIs 25–81%, 9–61%, 2–45%).
- By the Blue that missed (items can repeat across Blues):

| Blue that missed | Attention | Perception | Text-guess |
|---|---|---|---|
| Gemini default | 3 | 4 | 0 |
| Gemini original | 4 | 4 | 2 |
| Terra | 3 | 3 | 0 |

- Cross-tab against the gallery's majority cause label:

| Gallery cause label | Probe: attention | Probe: perception | Probe: text-guess |
|---|---|---|---|
| perception_limit | 3 | 2 | 0 |
| no_deliberation | 2 | 0 | 0 |
| other | 2 | 2 | 2 |

**R5 failure gallery, 37 unique misses (Blue = Gemini 3 Flash, R5 full_v3).**
- Classes: attention 17 (CI 29–63%), text-guess 16 (27–61%), perception 2 (1–18%), correct-no-flip 2.
- A/B correct on true images: 35/37.
- The decoy flips only 19/37 times. The R5 decoy is the independent check's decoy study, with views picked by
  projection, so it is a weaker decoy than the eval-bank decoys.
- Cross-tab against the gallery cause labels:

| Gallery cause label | Attention | Text-guess | Perception | Correct, no flip |
|---|---|---|---|---|
| no_deliberation (20) | 8 | 11 | 0 | 1 |
| perception_limit (12) | 8 | 2 | 1 | 1 |
| laterality_convention (1) | 1 | 0 | 0 | 0 |
| other (4) | 0 | 3 | 1 | 0 |

- What the cross-tab shows:
  - The "perception_limit" label mostly does not hold up for this model: 8 of 12 are attention under the probe.
  - "no_deliberation" splits between attention and text-guess.

**Eval v5, second Blue (optional).**
- All 56 attacks:
  - A/B correct on true images: 52/56;
  - classes: attention 40, perception 4, text-guess 9, correct-no-flip 3.
- 48 attacks have Gemini R5 open-ended verdicts. Caught means flag-level: a flag on a changed sentence by either the c0
  or the c_last arm. The 8 that both arms missed:
  - attention 6 (CI 35–97%);
  - perception 1;
  - correct-no-flip 1.

## Caveats
- **Cross-model reading for the secondary sets.** The R5, gallery held-out and eval v5 misses were made by Gemini or
  Terra, but the A/B probe is Qwen3.8-27B. For those sets, "attention" means *a* model can see it when pointed at the
  pair, not that the missing Blue can. Only the primary set has the same model on both sides.
- **Resolution differs.** The open-ended holistic run used native-resolution PNGs; the A/B probe uses 1152 px (the
  arena v3 scorer's setting). A few perception calls could be resolution-driven.
- **Different read-outs.** The open-ended Blue sampled at T 0.7, one repeat; the probe uses deterministic letter
  log-probs. Small margins (|m| < 0.5 on 2 of the 4 perception misses) are fragile.
- **The bank selects for solvable pairs.** Eval v4 admission required GPT-6.1 Terra to pass this same contrastive
  check on the true film and fail on the decoy. High A/B accuracy is therefore partly selected in; the bank is not a
  random sample of edits.
- **Text priors are strong.** Blank-image accuracy is 26/34 on eval v4 attacks (the true sentence is often more
  plausible as text). The attention class does not require a wrong blank answer, only a decoy flip. A stricter rule
  (true > 0, blank ≤ 0, decoy < 0) would shrink it; per-item margins are in `predictions.jsonl` for any re-cut.
- **Multi-sentence edits.** Pairs join all changed sentences (Findings + Impression), as in the bank's admission check.
- **Small n.** 14 misses gives wide CIs; the attention-vs-perception split is suggestive, not settled.

## Spend
- Modal: $0.851 billed for the GPU app (ap-yy3TLNkOxdxNnpCbm31tD9; 381 jobs, 1 A100-80GB, 827 container-seconds), plus
  a few cents of CPU for the analysis apps. Cap $2.
- OpenRouter: $0. Both apps are stopped.
