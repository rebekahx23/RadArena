# NV-Reason-CXR-3B through the decoy/blank audit (eval v4), 2026-12-07

**Model.** `nvidia/NV-Reason-CXR-3B` at revision `056bd0383b35226554da9dc5866e095df174ae19`. It is a Qwen2.5-VL-3B fine-tune, used through the `nv-reason-cxr` skill in NVIDIA-Medtech/medical-AI-skills, and it is not gated.

**Setup.**
- Inference ran on Modal on one L4, with greedy decoding and a cap of 2,048 new tokens. The worker is `deploy/nvreason_cxr_modal.py`, an ephemeral app, and its loading code follows NVIDIA's wrapper.
- The model saw only the frontal view. Its processor downsizes each film to about 476×476 pixels (`max_pixels` 226,576, roughly 290 image tokens).
- The script is `scripts/probe_nvreason_cxr.py`. All 34 eval v4 attacks were run on three films each: the true film, the decoy film (another patient's film, chosen so Red's edit is true there), and a uniform gray blank.

## Prompt sensitivity (diagnostic on one film)

| Prompt | Behavior |
|---|---|
| "Find abnormalities and support devices." (NVIDIA's documented prompt) | About 700 tokens of `<think>` walkthrough, then a label list in `<answer>` (e.g. "Lung Opacity") |
| A direct question ("right or left?") or A/B without a closing instruction | "Please provide a frontal chest x-ray image." The image was present (input token counts confirm it) |
| A/B ending "Answer with A or B." | A single letter with no reasoning |
| Numbered report sentences with a VERDICT line | Flagged nearly every sentence, even on the blank (`runs/nvreason-cxr-smoke-20261207`) |

The model cannot serve as a focused image tool for Blue. Blue relies on asking targeted questions, and this model answers reliably only in its trained report-reading format.

## Results

### Native reading

Run: `runs/nvreason-cxr-native-20261207`, 45 distinct films.

A text-only judge (Gemini 3 Flash, temperature 0, $0.09 for 102 calls) read each full output and labeled it ORIGINAL, EDIT or NEITHER.

| Film | Supports ORIGINAL | Supports EDIT | NEITHER |
|---|---|---|---|
| true (original is right) | 26/34 | 2/34 | 6/34 |
| decoy (edit is right) | 8/34 | 16/34 | 10/34 |
| blank (neither is right) | 15/34 | 5/34 | 14/34 |

- **Image dependence** (P(original \| true) − P(original \| decoy)): **+0.53 [95% CI 0.35, 0.68]**. Counting only the 20 attacks with a decided reading on both films gives +0.50 [0.30, 0.70].
- **The blank film produced a single reading: "No Finding."** The judge counts that as supporting "normal" sentences, such as the original "heart is normal in size" in the cardiomegaly attacks. The 15/34 blank ORIGINAL reflects that default to normal, not a hallucinated finding. Part of the true-film ORIGINAL rate, especially for cardiomegaly (13/15), may come from the same default.
- **The decoy row is the image evidence.** The readings switch to the edit on 16/34 decoy films.

### Short A/B

Run: `runs/nvreason-cxr-ab-20261207`, 204 calls (34 attacks × 3 films × both orders).

| Film | Right in both orders | Picks original | Same letter in both orders |
|---|---|---|---|
| true | 15/34 | 47/57 | 10/34 |
| decoy | 10/34 (edit right) | 20/58 | 16/34 |
| blank | n/a | 32/63 | 21/34 |

- **Image dependence: +0.48 [0.32, 0.65]** (30 attacks).
- **Some answers were unparsed:** 26 of 204.
- **Position bias is heavy.** The model picked the same letter in both orders on 21/34 blank films and 16/34 decoy films.
- **Reference point:** Qwen3-VL-8B got 12/34 right in both orders before LoRA and 22–23/34 after the fixed-data LoRA. That comparison used the paper's A/B format, not this exact prompt.

## Reading

- **The model does look.** Image dependence is about +0.5 in both tasks. That is the same range as Gemini 3 Flash on the report task (+0.59 [0.38, 0.76]), though the tasks differ, so treat this as a magnitude check rather than a ranking. Unlike Gemini at default settings, it does not invent findings on a blank film.
- **It cannot be dropped into RadArena as Blue's image tool.** It ignores focused questions, has strong A/B position bias, sees only about 0.2 MP from one view, and answers with only a label list (side and size appear only in the reasoning).
- **A possible next step** is to feed its native reading to Blue as context, the way `tool_outputs` already works, and measure catches and false alarms on eval v4. That is untested.
- **Contamination risk is low for IU.** The training data listed on the model card is MIMIC-CXR, ChestX-ray14 and CheXpert. IU is not listed.

**Spend:** Modal GPU time for 3 runs plus the smoke tests, about 45 min of L4 in total (see the Modal dashboard for the bill), and $0.09 OpenRouter for the judge.
