# Redesign v2: what each side needs in order to learn (December 6)

The user asked: "from first principle thinking, if there's any ways to like fundamentally change how
we do things, so blue can actually learn and red can also improve as well."

This is a design note: no spending, no code changes, no model calls. It builds on
`ROOT_CAUSE_AND_REDESIGN.md`, LEARNINGS checkpoints 3h–3u, `reports/r5_coevolution.md`, `RED_V2.md`
and `BLUE_GYM.md`.

## 1. The four things a learner needs

1. **A signal**: exact (known by construction), dense (graded rather than pass/fail), and not
   dependent on a noisy judge.
2. **A parameter that can change**, and that can actually affect the failure. Prompt memory, weights,
   tools and retrieval each reach different failures.
3. **Enough samples** for the change to beat repeat noise.
4. **A fixed measuring stick** that stays the same while both sides move.

R5 had (1) only partly, a weak (2), too few of (3), and no (4) inside the arena.

## 2. Blue: what limits learning today

- **The parameter can't reach perception.** Blue learns up to 12 text rules and 8 exemplars
  (`BLUE_GYM.md` §2). Its misses are mostly perceptual: small pneumothorax is weak for every
  general VLM (3u), and side and heart size are where the image work happens. MedGemma 27B showed
  that laterality and claim-following are interface problems that more scale and domain training
  don't fix (3n). Rules cannot add evidence the model does not see (the recall ceiling,
  `ROOT_CAUSE_AND_REDESIGN.md` §4).
- **The signal is binary and sparse.** Each R5 lineage got 45–48 admitted attacks from 100 episodes,
  7–18 per block, and 12–21 catches (`r5_coevolution.md`). At temperature 0, 1–3 of 23 repeated
  answers still flipped (hidden effect #9). Deliberating arms flipped 4–11 of 20 outcomes (3o).
  Per-block changes are within that noise.
- **The samples are not independent.** One study (3043) filled all 13 effusion-side slots (3m).
- **The model doesn't reliably deliberate.** Gemini thought on 21% of verdicts (3m, effect #19). Any
  "learned" change is mixed up with whether the model chose to think on that call.
- **No fixed stick inside the arena.** In-arena catch rates move whenever Red moves. Eval v4 scoring
  is still pending.

## 3. Red: what limits learning today

- **The parameter is a prompt plus a short exploit list.** Red sees six recent evasions and four
  failures (`RED_V2.md` §4). Its outputs follow the family prompt's example list: almost every
  insertion was the first or second example, and frozen gym_only Red narrowed the same way (3m).
  So memory is not what drives Red's behaviour.
- **The archive gives a wrong gradient.** `subtlety_of` marks every urgent insertion "overt"
  (`red_v2.py:434`), so the "subtle" cells can't be filled. Cells ignore side and lobe (3m).
- **The reward is sparse and depends on a moving opponent.** Reward is novelty × (0.25 + 0.75 ×
  evaded) and is zero for anything not admitted (`RED_V2.md` §3). Only 45–48% of attempts are
  admitted, and "evaded" is one noisy Blue verdict.
- **Red is blind.** It edits text without seeing the film, so it can't aim at what is hard to see.
  The eligibility check is lexical, which is why effusion-side studies run out (3m).

## 4. Designs that change the fundamentals

One observation sits under most of what follows. The label of an injected edit is free and exact.
What costs money is producing admitted items through API calls to Red, text-only Blue and the
contrastive check. And on open models, the answer-token **probability** gives a graded score:
MedGemma's option probabilities reached AUC 0.89–0.95 where greedy answers failed (3r, effect #20).
The margin log P(true sentence | image) − log P(edited sentence | image) is exact, graded and needs
no judge. It can serve as Blue's training signal, Red's fitness, and the measuring stick.

Cost key: Modal spare is about $25. OpenRouter is kept for final validated runs.

### Blue

| # | Design | Parameter, signal | Info per $ | Risk | In the paper |
|---|---|---|---|---|---|
| B1 | **Procedural item generator**: rule edits (side, size, insertion, removal) over the ~3,400 IU train studies, using MeSH/lexicon labels, with admission by an independent checker (lint, text-only check, RAD-DINO/CTR agreement) | unlimited exact items, ~$0 | very high: removes the sample limit for everything below | templated text is easier than LLM edits; keep an LLM-edited subset | "unlimited verifiable items" section |
| B2 | **Margin-scored open Blue + learned aggregator**: a small logistic/MLP head over VLM option log-probs, RAD-DINO heads, CTR and hemithorax crops, trained on B1 items | weights (tiny), dense exact signal | high: ~$1–3 to extract features, CPU training | aggregator could ignore the VLM; report ablations | Blue that learns which evidence to trust (fixes the P9 deference problem, effect #12) |
| B3 | **GRPO on LoRA** with the contrastive A/B reward | LoRA weights, exact reward | low on our budget: 27B GRPO with images likely needs all $25. With a one-token answer it is close to SFT anyway | high (memory, time, a failed run tells us little) | only if W3 shows SFT moves held-out decoy-gap accuracy |
| B4 | **Tool and crop policy**: Blue learns when to call crops or tools from B1 outcomes | retrieval/tool choice | medium | small action space; partly the same as B2 | — |
| B5 | Self-play, one model in both roles | shared weights | low | Red is a text task, Blue an image task; invites collusion | skip |

**Already covered.** W3 (LoRA SFT on the contrastive task) is the weights-on-the-image-task test.
Don't repeat it with GRPO until W3 reports. W2 (R5 v2, Qwen Blue) still learns through prompt memory,
so it tests the old parameter with a better model. B1 and B2 are not covered by either.

### Red

| # | Design | Parameter, signal | Info per $ | Risk | In the paper |
|---|---|---|---|---|---|
| R1 | **Red as search (MAP-Elites over an edit grammar)**: finding × side × lobe × size × wording; fitness = −margin of the current Blue, subject to admission; an LLM only rewrites the chosen edit fluently | search distribution, dense fitness | very high: scoring is one forward pass per item; thousands of evaluations for a few dollars | grammar limits creativity; an LLM rewrite step adds it back | "Red improves" = the archive's minimum margin falls against a *fixed* Blue |
| R2 | **Best-of-N against current Blue**: the LLM Red proposes N edits, and the lowest-margin admitted one is kept | selection, dense | high, cheap | none beyond R1 | simple baseline for R1 |
| R3 | **Image-aware Red**: choose films where Blue's tools and log-probs are uncertain | targeting | medium | **it can exploit label noise**: films ambiguous to Blue are often ambiguous in truth, and the report-derived label may be wrong. Requires the contrastive true-pass from a checker other than Blue | an analysis of where Blue is weak |
| R4 | **League / PSRO with Nash averaging**: keep every Red and Blue checkpoint; payoff = mean margin on each Red's items; solve the meta-game | population | high: Blue scoring calls only | small populations give a degenerate Nash | fixed measuring stick that handles non-stationarity; fixes R5's "lineages indistinguishable" |
| R5 | Learned Red (LoRA, RL on evasion) | weights | low: sparse and noisy reward, over budget | reward hacking | skip |

**Already covered.** W2 covers the fixes that keep Red as it is: wider finding sampling, cells keyed
on side and lobe, deduplication. R1, R2 and R4 change what Red *is* (a searcher scored by a graded
fitness). They are not covered.

## 5. What would show up in the paper

- **Blue learns:** on a held-out generated pool plus eval v4, the margin AUC goes up and the decoy
  gap (true-image margin minus decoy margin) stays or grows, across B2 checkpoints and W3 LoRA.
  Higher AUC with no decoy gap means Blue learned text, not the image.
- **Red improves:** against a frozen Blue c0, later Red archives reach lower admitted margins and
  cover more cells.
- **Co-evolution:** a cross-play payoff matrix with Nash-averaged ratings. This is the result R5 did
  not produce.

## 6. Recommended next design (Modal only, about $10–15)

1. Build B1: a grammar-based generator over IU train studies, with checker admission (RAD-DINO/CTR,
   lint, text-only check). Never use eval v4 or test studies.
2. Blue = open VLM option-probability margin (MedGemma 27B or Qwen3.8-27B, thinking off) plus a
   B2 aggregator over RAD-DINO, CTR and crop scores. Plug in W3's LoRA as another Blue checkpoint.
3. Red = MAP-Elites over the grammar (R1), with best-of-N LLM rewrites (R2) for a fluent subset.
4. Alternate 4–6 rounds: Red finds low-margin cells → those items join Blue's training → refit.
5. Measure on a frozen pool, eval v4 (true/decoy/blank) and an all-checkpoints payoff matrix
   with Nash averaging (R4).
6. Gate: run GRPO (B3) only if W3 shows SFT raises the held-out decoy gap. Skip self-play and
   learned Red.
