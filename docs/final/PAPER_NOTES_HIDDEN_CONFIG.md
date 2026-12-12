# Hidden configuration effects (paper material, December 6)

The user asked us to record these. Each one is a setting or default that changed results without
being visible in the protocol. Together they show that "the model was given the image" is not the
same as "the model looked at the image", and that evaluating multimodal agents means checking the
whole call path.

| # | What we found | Effect | How found | Fix |
|---|---|---|---|---|
| 1 | OpenRouter/Gemini downsizes images to about 1 MP by default, even native 2496×2048 PNGs (1,088 tokens, the same as a 1024 px JPEG). Only `image_url.detail="original"` sends full resolution (about 2,190 tokens) | Pneumothorax at chance (23/36) → 26/36, reproduced; the decoy changes 15/36 answers, up from 8/36 | P8: billed-token measurement | Use detail=original; dspy.Image has no detail field, so build messages by hand |
| 2 | Reasoning was excluded from responses (`exclude: true`), and Gemini 3 Flash at effort "minimal" or "low" produces 0 reasoning tokens | Ergo used about 3.4k reasoning tokens per call, billed but never returned; the traces had no thinking | Trace builder + reasoning smoke | "trace" profile: exclude false, effort raised per vendor; legacy profile kept for frozen runs |
| 3 | Mandatory reasoning shares max_tokens with the answer | Ergo returned empty answers at 2048 tokens | Ergo smoke | 8192 for reasoning models |
| 4 | Inspector max_tokens 384 | 30% of inspector calls truncated; 16/122 S5 evidence sets failed | Audit, S5 accounting | ≥ 768 / trace profile |
| 5 | Blue planned 3 questions, but the code ran only 2 (`open_online.py` `[:2]`) | The question that would have caught study 3848 was dropped | Demo preparation | Q3 queue item |
| 6 | Each inspector call saw one view, so frontal and lateral were read separately and could disagree; `max_views` = 2 dropped a third image; 6/61 cases had no frontal view; one "frontal" image was really a decubitus film | Disagreeing views became "uncertain" | Audit, P8 contact sheet | Both views in one call; check view labels |
| 7 | The candidate report went into the image model's question | The inspector echoed the claim (backed the wrong side in 5/6 consistent swaps) | Root-cause review, audit | Report-blind read; contrastive A/B |
| 8 | The audit log redacts images as sha256 placeholders | Early check wrongly suggested no images were sent | Audit item 1 | Hash-check every image part against the case files |
| 9 | Temperature 0 is not deterministic | 1–3 of 23 repeated images changed answer; repeat "before" scores shifted in the gym | P8, gym | Repeats and noise floors in every comparison |
| 10 | The gate vetoed hedged quotes ("may suggest") | Correct flags scored as evasions; Red rewarded for it | Trace viewer | Accept standard hedges; gate-error audit |
| 11 | The benchmark's truth ("no pneumothorax") holds for almost every film | Decoy swaps could not change decisions; S1c looked like image use was fine | Audit item 4 | Decoys must carry the claimed finding |
| 12 | A VLM given a tool output defers to it (Gemini agreed with the shown tool on 27–32 of 30–34 items, wrong ones included) | Tool errors become Blue errors; a weak crop tool lowered effusion-side accuracy 23 → 21/30 | P9 | State each tool's accuracy in the prompt; keep the image in the call |

**Paper framing.** A short section, "Is the model looking?", gives a checklist for multimodal agent
evaluation:
- the resolution actually billed;
- views per call;
- whether the claim appears in the image prompt;
- reasoning and token budgets;
- truncation rates;
- image hashes;
- decoy, blank and mirror controls;
- repeat noise.

The vision preflight (`scripts/vision_preflight.py`) automates this before every run; results in `reports/vision_preflight.md`.

## Added by the vision preflight (December 6)

Found by `scripts/vision_preflight.py`; numbers in `reports/vision_preflight.{md,json}`, rows and audits in
`runs/_scratch/vision-preflight-2026-12-06/`. Non-test panel, eval v4 studies excluded; n is small.

| # | What we found | Effect | How found | Fix |
|---|---|---|---|---|
| 12 | The P1 MedGemma batch ran with `max_new_tokens` 40 (the `sf_medgemma_modal.py` default) | 187/260 saved P1 outputs end mid-sentence; what P1 called "ignored the JSON format" was mostly truncation. At 512 tokens 96/96 preflight answers carried parseable JSON and none hit the cap | Static scan (max_new_tokens 40) + re-reading `medgemma_rows.jsonl` | Use ≥ 512 for free-text Modal readers; preflight check (h) |
| 13 | With `image_url.detail="original"`, Gemini 3 Flash stops treating a blank frame as unreadable | Blank gray/black images got confident answers 8/8 ("left" 100, "no" 95–100; R5 Blue path and a diagnostic). The same prompt without `detail` said "indeterminate" on 9/10 blanks | Preflight check (d) + 10-call diagnostic (`diag-blank/`) | Blank and decoy controls must be run at the resolution the experiment uses; do not take "it refuses blanks" from default-resolution probes |
| 14 | Removing the image altogether is not caught on the hand-built path | Text-only requests (no image) got confident findings from Gemini 3.5 Flash ("left" 95, "no" 95) and Qwen3-VL-235B ("right" 95, "yes" 85). The dspy paths (Gemini 3 Flash, Terra, Qwen-30B) said indeterminate | Preflight text-only baseline calls | Assert image-part count per call (preflight b); never rely on the model to notice a missing image |
| 15 | OpenRouter provider routing is not pinned (`provider.max_price` only) | One Qwen3-VL-235B run was served by three providers (Parasail 47, Venice 15, DeepInfra 6 calls); image tokens matched here, but repeat noise and image handling can come from provider changes | Preflight provider capture (`response.provider`) | Log the provider per call; pin `provider.order`/`allow_fallbacks: false` when comparing arms |
| 16 | MedGemma 2 E4B's processor caps every image at 1,120 soft tokens | A native 2048×2496 film becomes 10,080 16-px patches (~2.6 MP, half the native pixels) and 1,080 soft tokens; the worker records only "processor default" | Preflight Modal worker (`processor.json`) | Report the processor budget with every Modal result |
| 17 | Trace profile cost and headroom on the R5 Blue path | Gemini 3 Flash at effort medium averaged ~$0.0047/call with two detail=original views (about 2x P8's estimate); one call used 7,860 of the 8,192-token floor | Preflight check (h) and audit costs | Budget R5 Blue at ~2x; watch the truncation rate (0/93 here) |
| 18 | Image-reader anchoring is measurable and large for Qwen | With a false side claim in the prompt, Qwen3-VL-30B gave the claimed side 12/12 (blind answer was that side 3/12); Qwen-235B 12/12 (blind 5/12); GPT-6.1 Terra 2/12 (= its blind rate); Gemini 3 Flash 4–5/12 (blind 1–2/12) | Preflight check (f) (full 12-study panel; same direction on the eval-v4-free 6) | Report-blind reads for any image reader (confirms effect 7 with a direct test) |
| 19 | Asking for reasoning at effort "medium" does not make Gemini 3 Flash think: it chooses per call, and returned 0 reasoning tokens on 79% of R5 image verdicts (and 99% of Red calls at "low") | When Blue thought it caught 21/27 admitted attacks; without thinking 27/113 (correlational). Logs showing "reasoning on" overstate how much reasoning happened | R5 trace aggregation (reasoning tokens per call) | Log reasoning tokens per call; set a minimum reasoning budget; report the share of decisions made with thinking |
| 20 | Greedy text decoding hides what an open VLM knows: MedGemma 27B's option probabilities ranked findings well (AUC 0.89–0.95), but the greedy answer said "right" on 17/19 effusions and missed half of pneumothoraces | Side 12/19 → 16/19 and pneumothorax 26 → 27/36 with a threshold on P(option); a separate readability question rejected blank films the model otherwise answered confidently | P10b | Read answer-token probabilities with per-prompt thresholds fitted on non-eval data; ask readability as its own question |
