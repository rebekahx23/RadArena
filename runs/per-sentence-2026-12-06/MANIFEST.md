# MANIFEST: per-sentence verification (hypothesis B), 2026-12-06

- **Question:** does forcing Blue to give a supported / contradicted / cannot_tell verdict for every report sentence,
  judged from the X-ray, recover misses that the holistic prompt (and R5 adversarial training) leave? Primary bank:
  eval v4 (held out). Requested by the coordinator for the user. Run by a Claude Code subagent, 12:50–14:40 PT.
- **Report:** `reports/per_sentence_verification.{md,json}`; ledger row in `docs/final/EXPERIMENT_LEDGER.md`.
- **Model / compute:** Qwen/Qwen3.8-27B rev 37561816e66b5b9153b1b64c10968c18c1e6f4a0, vLLM 0.34.0, bf16, 1x A100-80GB,
  one container, no TP. Weights: Modal volume `radarena-bakeoff-qwen38-27b-weights` (read-only),
  `/weights/hub/models--Qwen--Qwen3.8-27B/snapshots/37561816...`. Modal app name `radarena-per-sentence-hypb`
  (apps ap-oRtPePfqXs2s1mb4an8kYF smoke, ap-elrOIsXI9DiqrtQjs9EUES main, ap-qJnbidwxWv5EIRK1gzlcA8 resume (no work),
  ap-z9QZvuqXYXQ4Il9Ha8XxW9 resume 2); all stopped. No new volumes.
- **Settings:** thinking off (`enable_thinking` False), T 0.7, top_p 0.95, top_k 20, max_tokens 12000, seed =
  sha256(key)[:8]. eval v4 images: native case-file PNGs (frontal, lateral via `scripts/run_eval_v4.ordered_views`);
  R5 exploratory: P13 1152 px PNGs.
- **Frozen inputs:** eval v4 bank `data/processed/eval_v4_bank.jsonl` sha256
  a03f191485b5b75b5393c9c7b2b05371a00e382614d7cc92c374f87af53ad7b1. Prompts `prompts.py` + `p13_prompts_copy.py`
  (identical copy of P13 prompts), frozen 2026-12-06T20:53:20Z before any eval v4 output (`prompt_freeze.txt`).
- **Commands:**
  - `uv run --frozen python runs/per-sentence-2026-12-06/build_jobs.py` -> `jobs.json` (812), `jobs_smoke.json`
  - `RADARENA_HF_SECRET=huggingface-secret uv run --with modal==1.7.0 modal run hypb_modal.py --jobs jobs_smoke.json --out rows_smoke.jsonl --chunk 10`
  - `... modal run hypb_modal.py --jobs jobs.json --out rows.jsonl --chunk 48 --max-seconds 2400` (then resume with
    `--max-seconds 1000`, and `--jobs jobs_resume2.json --max-seconds 600`; jobs_resume2 = remaining eval v4 + the 37
    gallery R5 misses)
  - `uv run --frozen python runs/per-sentence-2026-12-06/analyze.py rows.jsonl` -> `summary.json`,
    `per_case_eval_v4.json`, `holistic/predictions.jsonl`, `per_sentence/predictions.jsonl`
- **Evidence kept:** prompts, scripts, `summary.json`, compact per-arm `predictions.jsonl` (eval v4, per case x
  condition x repeat, with per-sentence verdicts), `budget_log.md`.
- **Cleanup candidates (not deleted; await user OK after 18:00):** `rows.jsonl` (full model answers, no reasoning
  traces since thinking was off), `rows_smoke.jsonl`, `log_*.txt` (raw vLLM logs), `jobs*.json` (prompts inlined;
  rebuildable), `items_eval_v4.json`.
- **Spend:** Modal $2.896 (cap $3; `modal billing report`), OpenRouter $0.
