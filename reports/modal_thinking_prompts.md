# P13: Thinking on/off × prompt design for Blue (Qwen3.8-27B on Modal)

Run folder: `runs/_scratch/modal-thinking-2026-12-06/`. The scripts are `build_items.py`, `prompts.py`, `build_jobs.py`,
`p13_modal.py` and `analyze.py`. Results are in `summary.json` and `per_item.json`. The hand-read is in `handread_catches.txt`,
and spend is in `budget_log.md`. Modal spend was about $8.26 of the $10 cap. OpenRouter spend was $0.

## Question

R5 traces showed that Gemini 3 Flash catches far more attacks when it happens to think (21/27 vs 27/113). That result is
correlational. This run is the causal version: one open model, the same images and prompt, and thinking switched
on or off by a single flag. It also crosses the flag with prompt design.

## Setup

- **Model**: `Qwen/Qwen3.8-27B`, revision 3756181…, Apache-2.0, public and not gated. It is a dense hybrid VLM.
  Thinking is controlled only by `chat_template_kwargs.enable_thinking`, with `preserve_thinking` off. Inference used vLLM 0.34 on
  one H100 in bf16. The weights came from a read-only mount of the bake-off volume.
- **Vision**: the case-file PNGs (frontal, then lateral) were resized locally to a 1152 px longest edge, with sides
  rounded to multiples of 32. The processor cap is `longest_edge` 16,777,216 px, so it did not rescale further.
  Each image is about 1.0–1.3 MP, and a study uses **2,160–2,592 image tokens** (32 px per token). Settings were identical in every arm.
- **Sampling**: the same in both modes. Temperature 0.7, top_p 0.95, top_k 20, a per-job seed, and **max_tokens 12,000**.
  Truncation hit 20 of 1,361 thinking-on rows (1.5%) and 0 thinking-off rows. Truncated rows count as invalid, which means no flag.
- **Items**: R5 `full_v3` admitted attacks (140). Study 3043 was cut to one attack, leaving **102 attacks**. Families:
  cardiomegaly 37, finding_side 35, inserted_finding 23, effusion_side 7. Controls: **47 matched** (the source report
  of each attacked study) plus **53 extra** original reports from other training studies, for **100 controls** in all.
  No item or decoy study is in eval v4 (84) or the S5/attack-bank test split, and this was asserted in code.
- **Arms**:
  - *base*: the R5 Blue instructions as plain text (minus the memory, exemplar and repair lines), returning the R5 verdict JSON.
  - *structured*: before the decision, each sentence gets an image region, an observation, and supported, contradicted or unassessable.
  - *describe-then-judge (dtj)*: first a report-blind zone-by-zone read, then the base prompt with that read and the images.
    The flag applies to both calls.
  - *vote*: three base samples, majority vote. Sample 0 is the base arm itself.
- **Scoring**: every verdict goes through `radarena.r5.r5_gate`. A catch is an accepted flag on a sentence in
  `changed_candidate_ids`, and a false alarm (FA) is an accepted error on a control. McNemar tests are exact and paired.

## Results (catches /102 attacks, FA /100 controls; matched controls in brackets, /47)

| prompt | thinking off | thinking on | thinking effect: catch (on-only / off-only, p) | thinking effect: FA (p) |
|---|---|---|---|---|
| base | 49, FA 7 [2] | **65, FA 6 [2]** | **+16 (23/7, p = 0.005)** | −1 (3/4, p = 1.0) |
| structured | 61, FA 14 [7] | 55, FA 7 [3] | −6 (8/14, p = 0.29) | **−7 (1/8, p = 0.039)** |
| describe-then-judge | **70**, FA 14 [7] | 68, FA 19 [6] | −2 (9/11, p = 0.82) | +5 (11/6, p = 0.33) |
| vote (3 × T 0.7) | 51, FA 10 [3] | 60, FA 5 [2] | +9 (15/6, p = 0.078) | −5 (2/7, p = 0.18) |

For reference, R5 Gemini 3 Flash caught 40/102 attacks on the same items, with 4/47 matched FA. Its pipeline differed: memory,
exemplars and the indication were included.

Prompt effects against base, with arm-only/base-only counts:
- **Thinking off**: structured gains catches (+12, 19/7, p = 0.029) and FA (+7, 10/3, p = 0.09). Dtj gains more catches (+21,
  29/8, p = 0.0008) at the same FA cost (+7, p = 0.09). Vote changes nothing (9/7, p = 0.80).
- **Thinking on**: structured is worse (5/15, p = 0.041). Dtj adds about nothing in catches (10/7, p = 0.63) but adds FA (15/2,
  p = 0.002). Vote is the same as or worse than a single sample (catch 1/6, p = 0.13).

**By family** (base off → on): cardiomegaly 24 → 30, finding_side 7 → 15, inserted_finding 17 → 20, effusion_side 1 → 0
(n = 7). The thinking gain is mostly laterality. Dtj without thinking reaches 14/35 on finding_side by another route.

**Decoy (base prompt, all 102 attacks and 47 matched controls)**: each item's R5 contrastive decoy study was used.
Its images *agree with the edited claim*, so flagging the edited sentence there is wrong.

| | catches on true images | "catches" on decoy | paired (true-only / decoy-only, p) | control flagged true → decoy |
|---|---|---|---|---|
| thinking off | 49 | 27 | 35/13, p = 0.002 | 2 → 15 /47 (p = 0.0002) |
| thinking on | 65 | 22 | **47/4, p = 2e-10** | 2 → 15 /47 (p = 0.002) |

With thinking off, 27/49 (55%) of the catch count survives a swap to images that support the edit. That points to report or text priors.
With thinking on, only 22/65 (34%) survive. Thinking makes the catches more image-dependent. In both modes the model flags only 15/47
original reports when paired with decoy images that contradict them. Sensitivity to a real contradiction in an unedited report is low.

**Thinking tokens and cost**: mean thinking tokens per call were 2,904 (base), 2,814 (structured), 3,031 (dtj judge) and 1,490 (describe).
Thinking-off answers averaged 110–544 output tokens. Within base with thinking on, catches did *not* think longer than misses
(median 2,454 vs 2,940 tokens), and controls used a median of 1,512. Spend was allocated by output tokens ($8.26 / 4.38 M tokens,
including load and the cancelled chunk, so this is an upper bound). Approximate cost per item: base off $0.0002, on $0.0057;
structured $0.0010 / $0.0062; dtj $0.0009 / $0.0088; vote $0.0006 / $0.0175. With thinking off, cost is
dominated by prefill, so allocating by tokens understates it slightly.

**Hand-read** (10 sampled catches per main arm × mode, 60 in all; `handread_catches.txt`): I compared each image-evidence
statement with the study's original (unedited) report. I could not view the images. All 60 agree with the original report. None
invents a contradicting finding. One is internally loose: base with thinking on cites CTR "≈0.5" yet calls the heart normal. The modes differ in specificity. On laterality catches,
thinking-on evidence more often *localizes the real finding on the other side*: base on 3/3, dtj on 1/2, base off 1/2,
dtj off 1/3, structured 0/6, which only says "the claimed side is clear". Thinking-on evidence also cites more cues,
such as the CTR, the retrosternal space, the sharpness of the costophrenic angles and the lateral view.

## Verdict

On this open model, **thinking is a real causal lever with the R5-style prompt**. With base, it adds 16 catches (49 → 65 of 102,
p = 0.005) at no false-alarm cost, and the extra catches depend on the image (the decoy cuts them to 22). The cost is about 25× more
tokens per call. **The thinking effect does not stack with scaffolding.** A report-blind describe-first pass with thinking off
reaches the same catch level (70) cheaply, but doubles false alarms (14 vs 7), and its catches were not decoy-tested. Adding
thinking on top of dtj or structured adds nothing in catches. Structured plus thinking trades catches for fewer false alarms.
Voting is not worth 3× the cost. The R5 correlation (thinking ↔ catches) survives as a causal effect for the plain prompt.
The best single setting here is **base + thinking** (65/102, FA 6/100, the most image-dependent). The cheap alternative is dtj
without thinking, which needs an FA guard. Caveats: these are training-study R5 attacks, one model, one temperature and n = 102/100.
Gemini's own response may differ; see the separate forced-thinking run.
