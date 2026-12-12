# Eval v5 confirmation, written before any v5 call (2026-12-07 ~21:15 PT)

Chosen on eval v4 during the quick sweep: flag a sentence only if BOTH GPT-6.1 Terra (single call, base prompt) AND
Gemini 3 Flash (5 samples at temperature 1, flagged by >= 3 of 5) flag it. On eval v4 that gave hit 26/34, FA 1/34,
discrimination +0.74, vs Gemini single call +0.38/+0.41 and Terra single call +0.71.

Hypothesis on eval v5 (112 cases, 56 attacks, 56 controls, IU test split, true films only):
1. AND-rule discrimination > Gemini single-call discrimination (primary).
2. AND-rule FA < Terra-alone FA (secondary).
Arms: base (Gemini), vote (Gemini), base+terra. No prompt or threshold changes after seeing v5.
Caveat: Terra helped admit eval v4 and v5 items, so Terra-containing arms may be inflated.

## Result (2026-12-07, after the run; nothing changed after seeing v5)

| Arm (v5 true films) | Hit | FA | Discrimination |
|---|---|---|---|
| Gemini single call | 43/56 | 16/56 | +0.48 [0.32, 0.64] |
| Gemini 5-vote (>=3) | 40/56 | 13/56 | +0.48 [0.32, 0.62] |
| Terra single call | 47/56 | 5/56 | +0.75 [0.62, 0.86] |
| AND(Terra, Gemini-vote) | 37/56 | 4/56 | +0.59 [0.45, 0.73] |

H1 NOT confirmed: AND - Gemini single = +0.11 [-0.05, +0.27] (paired study bootstrap). H2 not supported: FA 4/56 vs 5/56.
The eval v4 win (+0.74) was selection on a small bank. Terra alone is the best arm on v5 (inflation caveat above).
