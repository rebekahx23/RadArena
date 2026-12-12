# R5 v2 on Modal (W2), 2026-12-06

**Question.** Does R5 co-evolution with the v2 fixes produce a Blue that improves on a frozen, held-out dev bank of
admitted attacks, compared across the arena_only, arena_gym and gym_only lineages over 3 seeds? A second question
(ablation): does an image-aware Red produce admitted attacks that are harder for a frozen Blue c0 than a text-only Red?
Run by subagent W2 for the coordinator. Write-up: `reports/r5v2.md` and `reports/r5v2.json`.

## Where things are
- Full run trees: the Modal volume `radarena-r5v2-runs`, mounted at `runs/r5v2-2026-12-06/` inside the
  orchestrator container. It holds stages, audits with full reasoning traces, checkpoints, episodes and the
  per-run `failure_cases.jsonl`. Nothing heavy is copied locally (docs/final/RUN_HYGIENE.md).
- Images: the Modal volume `radarena-r5v2-images` at `/images` (all 7,470 IU PNGs).
- Weights:
  - `radarena-bakeoff-qwen38-27b-weights` (Qwen/Qwen3.8-27B @37561816);
  - `radarena-bakeoff-chexone-weights` (StanfordAIMI/CheXOne @0c350e68);
  - `radarena-r5v2-qwen3-4b-weights` (Qwen/Qwen3-4B-Instruct-2507 @cdbee75f).
- Local compact evidence (this folder, `export/`):
  - one `predictions.jsonl` per arm (arena episodes, dev-bank checkpoints, eval v4 arms);
  - `summary.json` per run;
  - `failures.jsonl`: ARENA_V3_SPEC failure-case records, with Blue reasoning truncated to 500 characters.

## Code (no edits to frozen v1 paths; new files and flags only)
- Servers: `scripts/r5v2_modal.py` (app `radarena-r5v2`).
  - Blue / Red / updater run on 1x A100-80GB vLLM 0.34, bf16, prefix caching, reasoning parser qwen3.
  - Before 12:29 PT the servers ran on H100. They were stopped for cost and relaunched on A100.
  - Admission models (CheXOne + Qwen3-4B) run on 1x L4.
- Orchestrator: `scripts/r5v2_orchestrate_modal.py` (app `radarena-r5v2-orch`, CPU container). Every run, eval and
  analysis process ran there, not on the laptop.
- Runner: `src/radarena/r5v2.py`. Launcher: `scripts/run_r5v2.py`. Config: `configs/r5v2.json`.
- Measurement:
  - `scripts/r5v2_eval.py` (dev bank, cross-play);
  - `scripts/r5v2_eval_v4.py` (eval v4 through the arena's own Blue; reuses the loaders of the frozen
    `scripts/run_eval_v4.py`, which is not edited);
  - `scripts/r5v2_raddino.py` (RAD-DINO independent check);
  - `scripts/r5v2_report.py` (analysis and export);
  - `scripts/r5v2_check_images.py` (preflight).
- Frozen probe-exclusion list: `data/processed/r5_probe_exclusions_v1.json`.

## Models
- Blue: Qwen3.8-27B, thinking on, T=0.7, top_p 0.95, top_k 20, max 12k tokens, base prompt, no indication.
- Red: the same weights (served as qwen38-red), thinking on, max 16k tokens.
- Updater: the same weights (qwen38-upd), thinking off, 4,096 tokens.
- Text-only Blue (admission check a): Qwen3-4B-Instruct-2507, T=0.
- Contrastive true/decoy check: CheXOne, T=0. Both admission models differ from Blue.
- Red shares weights with Blue (the same model in a different role).

## Frozen artifacts
- Dev bank: `dev_bank/dev_bank.json`, sha256 `cc4186ac8b46fd2ab3a3c504a9d74581c500c7c0c9d298f07deccafd337e3fe2`.
  - 43 items: cardiomegaly 15, finding_side 15, inserted_finding 13.
  - Built from `dev_bank/build2_s9001`: 96 of 100 no-Blue episodes, frozen text-only Red c0. Rotation without
    effusion_side, which has only 13 eligible studies and was left to training.
  - All 100 selected studies are excluded from training. Overlap with eval v4 is 0 and with eval v5 is 0.
- The eval v4 bank is verified by `run_eval_v4.load_cases` (bank, split, config and image hashes).

## Commands (all through the orchestrator: `uv run --with modal==1.7.0 modal run scripts/r5v2_orchestrate_modal.py --jobs <file>`)
Job files are in `jobs/`:
- `devbank.json` (dev-bank build 2), then `freeze.json`;
- `main.json` (15 runs: main 4×25 and ablation 2×25, seeds 329/330/331);
- `main_resume.json` (the 9 main runs resumed into `*_r1` after the ablations were stopped at 14:25);
- `gym_only_resume.json` (gym_only into `*_r2`; stopped at 15:25 before c1);
- `eval_c0.json`, then `eval_A.json` → `eval_B.json` → `eval_C.json` → `eval_D.json`: each a narrower relaunch of
  eval v4 and the dev bank, reusing cached calls; `eval_D.json` is the final plan;
- `final_report.json` (eval v4 merge + frozen analyzer, then `r5v2_report.py --export`), run on Modal CPU at 16:20.

## Local compact outputs (`export/`)
- `eval_v4_combined/`: `summary.json`, `analysis.md` (frozen analyzer), `paired_detect_fa_vs_c0.json`, `config.json`.
- `eval_v4/<arm>/predictions.jsonl`: c0 (true, decoy, blank) and arena_only c1 for s329 (true, decoy), s330 and s331
  (true).
- `devbank/<tag>.predictions.jsonl`: c0 (seed 329, attacks and controls) and arena_only c1 for 3 seeds (attacks only).
- `main/<seed>/<run>/{predictions.jsonl,summary.json,failures.jsonl}` for 15 runs.

## Final checkpoints (on the volume `radarena-r5v2-runs`)
- `main/s{329,330,331}/arena_only_r1/checkpoints/arena_only/r5_blue/c1.json` (scored); `c2.json` exists, not scored.
- `main/s{329,330,331}/arena_gym_r1/checkpoints/arena_gym/r5_blue/c1.json` (not scored).
- `main/s{329,330,331}/gym_only_r2/`: c0 only.

## Timeline and deviations
See `logs/spend_events.txt`.
- Dev-bank build 1 failed: tunnel error, and the prompt asked for a size word in side swaps.
- The H100 servers were stopped at 12:29.
- An attempt at a 3×20 plan was aborted after 4 minutes. Its partial dirs `s329/`, `s330/`, `s331/` on the volume
  are not used.
- Main runs were cut to 2 blocks for budget. Ablations were stopped at 14:25.

## Spend
Modal billing (`modal billing report --start 2026-12-06`, apps `radarena-r5v2*`): $51.06 as of 16:29 PT (servers $47.52,
orchestrator $3.53); the last ~15 min of A100 time had not posted, expected final ~$52-52.5 (cap $55). OpenRouter $0.
All r5v2 GPU apps stopped by 16:15:40 PT.
