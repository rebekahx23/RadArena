# Eval power + eval v5 (December 6, 12:52–14:20 PT, eval-power subagent)

**Question.** Could our evaluation detect a real Blue improvement? If eval v4 is underpowered, build a larger frozen
held-out bank (eval v5) with the eval v4 admission protocol, then score the existing checkpoints on it.

Write-ups:
- `reports/eval_power.{md,json}`
- `docs/final/EVAL_V5.md`
- ledger row "EVAL-POWER / eval v5" in `docs/final/EXPERIMENT_LEDGER.md`

## Frozen eval v5 (frozen before any Blue scored it)

| file | sha256 |
|---|---|
| `data/processed/eval_v5_bank.jsonl` (56 attacks + 56 controls, 103 studies) | `28188897e69e1e3535d6311a574a1e9369ceae26ac3d1f2e5789b87ca4c4eba1` |
| `configs/eval_v5.json` | `7ad5fcefdf0c63e8ec95a0ced7c2a89ac12c7e402e5534dcab67454db9d5bad9` |
| `data/processed/eval_v5_split.json` | `5303a290c387f35d6beeb124868429db8402553a697f1b2fc06384babdc084f7` |
| `data/processed/eval_v5_exclusions.json` | `0f9e551c74e7317e80200bc959573e0b3b164f59afb7d51938af60af09563d43` |

Compact item file: `eval_v5_items.jsonl`. It has IDs, family, edited sentences and decoy study, but no images.

## Commands (in order)

```
# power analysis (light stats over existing jsonl, no calls)
python3 runs/eval-v5-score-2026-12-06/power.py  power_out.json
python3 runs/eval-v5-score-2026-12-06/graded.py graded_out.json
# eval v5 build (OpenRouter, one audited ledger, cap $1.25)
uv run --frozen python scripts/build_eval_v5.py split
uv run --frozen python scripts/build_eval_v5.py edits  --execute --cap 1.25
uv run --frozen python scripts/build_eval_v5.py admit  --execute --cap 1.25
uv run --frozen python scripts/build_eval_v5.py freeze
# R5 start/final on eval v5 attacks (OpenRouter, per-unit audited ledgers, arm cap 0.48, global 0.96)
uv run --frozen python scripts/run_eval_v5.py run --output runs/eval-v5-r5-2026-12-06 \
  --checkpoint r5_c0=runs/r5-coevolution-2026-12-06/full_v3/arena_only/checkpoints/arena_only/r5_blue/c0.json \
  --checkpoint r5_arena_gym_clast=runs/r5-coevolution-2026-12-06/full_v3/arena_gym/checkpoints/arena_gym/r5_blue/c_last.json \
  --conditions true --repeats 1,0,0 --case-ids $(cat attack_case_ids.txt) --arm-cap 0.48 --global-cap 0.96 --execute
# W3 LoRA base and m2 (graded A/B margins), Modal H100 (A100-80GB queued >25 min with 0 tasks; stopped, $0)
uv run --frozen python scripts/eval_v5_lora_items.py
modal volume put radarena-w3-lora-data runs/eval-v5-score-2026-12-06/lora/img/ /img/   (+ eval_v5_items.jsonl)
modal run scripts/lora_modal.py::job --spec runs/eval-v5-score-2026-12-06/lora/spec.json
# arena v3 c0 (Qwen3.8-27B q_img_margin_sum), Modal H100
uv run --frozen python scripts/eval_v5_arena_c0.py jobs
modal volume put radarena-arena-v3-images <148 eval v5 source PNGs> /
ARENA_V3_GPU=H100 modal run scripts/arena_v3_modal_scorer.py::main --model qwen38-27b --jobs arena_c0/jobs.json --out arena_c0/raw.jsonl
uv run --frozen python scripts/eval_v5_arena_c0.py score
python3 runs/eval-v5-score-2026-12-06/analyze_v5.py v5_results.json
```

## Models, GPUs, volumes

- **Build.**
  - Editor and text-only screen: `google/gemini-3-flash-preview` (R1 protocol).
  - Admission checker: `openai/gpt-6.1-terra`.
  - No secondary checker.
- **R5.** Gemini 3 Flash checkpoints:
  - c0: `.../arena_only/r5_blue/c0.json`, which is the eval v4 `gemini_original_k4`;
  - final: `.../arena_gym/r5_blue/c_last.json`.
- **W3 LoRA.**
  - Base: Qwen3-VL-8B-Instruct @0c351dd0 (volume `radarena-w3-qwen3vl8b-weights`).
  - m2 adapter: volume `radarena-w3-lora-out:/m2/lr3e-4/epoch1`, read only.
  - Outputs: `radarena-w3-lora-out:/eval_v5_score/`. App `radarena-w3-lora`, H100.
- **Arena c0.**
  - Qwen3.8-27B @37561816 (volume `radarena-bakeoff-qwen38-27b-weights`).
  - Images: volume `radarena-arena-v3-images` (148 v5 PNGs added).
  - App `radarena-arena-v3-scorer`, H100.
- c1 was not scored on v5: it needs MedGemma raws and RAD-DINO/XRV study tools that do not exist for v5 studies.
- All my Modal apps were stopped. Verified with `modal app list`.

## Local outputs (evidence)

- `predictions_r5_r5_c0.jsonl`, `predictions_r5_r5_arena_gym_clast.jsonl`: compact R5 rows.
- `lora/eval_base_eval_v5.jsonl`, `lora/eval_m2_eval_v5.jsonl`: per row, logp for original, edited and neither.
- `arena_c0/scores.jsonl`: c0 margins (true, decoy, blank).
- `summary.json`, `v5_results.json`, `power_out.json`, `graded_out.json`.

## Spend

- **OpenRouter:** build $1.021 + R5 scoring $0.870 = **$1.891** (cap $2.00, audited).
- **Modal:** about $1.1 at most (LoRA H100 about 270 s; arena H100 about 500 s wall, `usd_est` 0.39 container). The
  two A100 attempts never got a container ($0). Cap $10 (AUTONOMY_POLICY "eval power / larger held-out set $10").

## Cleanup candidates (not deleted, per RUN_HYGIENE)

- Local image copies:
  - `runs/eval-v5-build-2026-12-06/img_cache` (16 MB, admission JPEGs);
  - `runs/eval-v5-score-2026-12-06/lora/img` (41 MB, also on the LoRA data volume).
- Raw outputs:
  - `arena_c0/raw.jsonl` (308 KB raw vLLM rows);
  - `arena_c0/jobs.json`;
  - `runs/eval-v5-r5-2026-12-06/audit` (per-unit ledgers).
- `runs/eval-v5-build-2026-12-06/used_scan.json` (exclusion scan cache).
