# MANIFEST: A/B attention-vs-perception probe, 2026-12-06

- **Question:** are Blue's open-ended misses failures of attention (it can pick the true sentence over the edited one
  when pointed at the pair, but did not check) or of perception (it cannot pick it even when pointed)? Requested by the
  coordinator for the user; run by a Claude Code subagent, 14:35–(see end) PT. Read-only probe: no training or tuning.
- **Report:** `reports/ab_attention_vs_perception.{md,json}`; ledger row `AB-probe` in `docs/final/EXPERIMENT_LEDGER.md`.
- **Model / compute:** Qwen/Qwen3.8-27B rev 37561816e66b5b9153b1b64c10968c18c1e6f4a0 (same model as the holistic
  per-sentence run), vLLM 0.34.0, bf16, thinking off, 1x A100-80GB, one container (`max_containers=1`, 60 s
  scale-down). Weights: Modal volume `radarena-bakeoff-qwen38-27b-weights` (read-only). Images: Modal volume
  `radarena-r5v2-images` (read-only, `/images/<file>`); none read on the laptop. Resize to 1152 px longest edge and the
  blank (uniform gray 128, same size) are made inside the GPU container (`prepare_image`, copied unchanged).
  GPU app `radarena-ab-probe-2026-12-06` (ap-yy3TLNkOxdxNnpCbm31tD9). Analysis on Modal CPU, app
  `radarena-ab-probe-analyze-2026-12-06`.
- **Method:** A/B path of the arena v3 scorer (`src/radarena/arena_v3/scorer.py` AB_PROMPT/AB_PREFIX, PROMPT_ID v3s2;
  `scripts/arena_v3_modal_scorer.py` worker). Each (item, condition) job runs the pair in both orders and reads the
  first-token log-probs of "A"/"B" (top-20; a missing letter takes the top-20 floor). Debiased margin = mean over the
  two orders of logp(true-sentence letter) - logp(edited-sentence letter). Pair text = the changed sentences joined in
  report order (source vs edited), as in `scripts/build_eval_v4.py:version_text`. Conditions: true images, blank,
  decoy (the bank's decoy film where the edited claim holds; R5 gallery: the independent check's decoy study).
  The worker also returns teacher-forced sentence log-probs (`sent_logp_diff`), unused for classification.
- **Classes (pre-registered in `analyze.py` before output):** perception = margin_true <= 0; attention = margin_true > 0
  and margin_decoy < 0; text_guess = margin_true > 0, margin_blank > 0, margin_decoy >= 0; correct_no_flip =
  margin_true > 0, margin_blank <= 0, margin_decoy >= 0. Exact Clopper-Pearson 95% CIs.
- **Items:** eval v4 attacks (34; open-ended = `runs/per-sentence-2026-12-06/holistic/predictions.jsonl`, true images,
  14 missed); R5 failure-gallery unique misses (37 unique study/edit pairs from `runs/failure-gallery/failures.jsonl`,
  Blue = Gemini 3 Flash); eval v4 items in `failures_heldout_eval_v4.jsonl` (Blue = Gemini 3 Flash / GPT-6.1 Terra);
  eval v5 attacks (56; open-ended = `runs/eval-v5-r5-2026-12-06/predictions.jsonl`, Gemini R5 c0 and c_last,
  flag-level caught).
- **Frozen inputs:** see `prompt_freeze.txt` (sha256 of eval v4 bank a03f1914..., eval v5 bank 28188897...,
  failures.jsonl fa12ddaa..., jobs.json, items.json, scripts), written 2026-12-06T22:38:12Z before any output.
- **Commands:**
  - `python3 runs/ab-probe-2026-12-06/build_jobs.py` -> `items.json`, `jobs.json` (381 jobs)
  - `uv run --with modal==1.7.0 modal run runs/ab-probe-2026-12-06/ab_modal.py --model qwen38-27b --jobs runs/ab-probe-2026-12-06/jobs.json --out runs/ab-probe-2026-12-06/raw.jsonl --chunk 64 --max-seconds 900`
  - `uv run --with modal==1.7.0 modal run runs/ab-probe-2026-12-06/analyze_modal.py` (runs `analyze.py` on Modal CPU)
    -> `predictions.jsonl`, `summary.json`, `reports/ab_attention_vs_perception.json`
- **Evidence kept:** scripts, `items.json`, `jobs.json`, `prompt_freeze.txt`, `predictions.jsonl` (item x condition,
  margins), `summary.json`, `log_main.txt`. `raw.jsonl` holds per-token sentence log-probs (cleanup candidate).
- **Run window:** GPU app 14:38–14:52 PT (model load ~3.5 min; 6 chunks, 0 errors, 381/381 jobs, source sha256 all
  match). First CPU-analysis attempt crash-looped on a path bug (no output, CPU only); fixed and re-run 14:54 PT.
- **Spend:** Modal $0.851 billed for ap-yy3TLNkOxdxNnpCbm31tD9 (`modal billing report --for today`), plus a few cents
  of CPU for the analysis apps; cap $2. OpenRouter $0. All apps stopped (verified with `modal app list`).
- **Headline:** of the 14 eval v4 holistic misses: attention 8 (CI 29–82%), perception 4 (8–58%), text-guess 1,
  correct-no-flip 1. See the report for the secondary sets and caveats.
