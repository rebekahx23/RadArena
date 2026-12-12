# MANIFEST: arena v3 league integration run (T4)

**Question:** Does a Red/Blue loop improve Blue on frozen dev data and Red against a frozen Blue? What does a payoff matrix with max-entropy Nash averaging say about the players?
**Report:** `reports/arena_v3_spike.md`
**Date:** 2026-12-06, 13:01–14:30 PT. Status: complete, 3 rounds (`state.json`).

## Commands (repo root)

1. `uv run pytest tests/test_arena_v3_league.py tests/test_arena_v3_loop.py -q` runs the tests offline. 29 passed.
2. `caffeinate -i uv run python scripts/run_arena_v3.py --config configs/arena_v3.json --rounds 1 --cap 0.5` is the smoke run, round 1. Log: `../smoke_r1.log`.
3. `uv run python scripts/run_arena_v3.py --config configs/arena_v3.json --rounds 1 --no-session` redid round 1's fit, snapshot and league from cached scores at $0 after the SD-threshold change. Logs: `../r1_league.log`, `../r1_redo.log`.
4. `caffeinate -i uv run python scripts/run_arena_v3.py --config configs/arena_v3.json --rounds 3 --cap 2.0` ran rounds 2–3. Logs: `../rounds23.log`, `../rounds23b.log`. The first attempt hung on iCloud-evicted files; its apps were stopped and it resumed from `state.json`.
5. `uv run python scripts/run_arena_v3.py --out runs/arena-v3/league/integration --evidence --report-md <tables.md>` writes `predictions/*.jsonl`, `summary.json` and the report tables.

## Config, code, prompts

- **Config:** `configs/arena_v3.json`, with a frozen copy in `config_used.json`.
  - Settings: image fitness, Red budget 150 items per round, `train_visibility=["visible"]`, `train_margin_max_sd=0.5`, standardized margins, `n_boot=500`, seed 329, cap $2.0.
- **Code:**
  - `src/radarena/arena_v3/league.py` and `src/radarena/arena_v3/loop.py`, both T4.
  - `scripts/run_arena_v3.py`.
  - It calls T2's scorer and aggregator and T3's Red (`scripts/arena_v3_red_cpu_modal.py`).
- **Prompt:** T2 scorer prompt id `v3s2`. No prompt was changed by this run.

## Models and players

- **Scorer:** Qwen3.8-27B (`qwen38-27b`), T2 scorer, GPU A100-80GB (the T2 default).
- **Blue c0:** frozen T2 checkpoint `runs/arena-v3/blue/c0.json`, head `q_img_margin_sum`.
- **Blue refits:** `v3loop-base` and `v3loop-c1..c3`. Each is the T2 aggregator with `ABLATIONS[C1_ABLATION]` restricted to Qwen features plus tools. Checkpoints are in `league/blue/`.
- **Red archives:** `red-r1..r3`, T3 MAP-Elites, in `league/red/`. Elites live in `runs/arena-v3/red/loop/arena-v3-int-red-r<k>/`.

## Modal

| purpose | app name | app id | billed |
|---|---|---|---:|
| smoke, scorer | radarena-arena-v3-scorer | ap-PSenXKfFoIM9p3hXZtmgkz | $0.3770 |
| smoke, Red CPU | radarena-arena-v3-red-cpu | ap-Sk9MNc40PxsFQ6IoeGYJ4m | $0.0210 |
| aborted, Red CPU | radarena-arena-v3-red-cpu | ap-c2COoXxGoX7E83MEP6SKXW | $0.0555 |
| aborted, scorer | radarena-arena-v3-scorer | ap-byNlDHEMsdfec4Zsf2RHyv | $0 |
| rounds 2–3, scorer | radarena-arena-v3-scorer | ap-jbqnbtVO4Sv1VcHNfOmZ0b | $0.6541 |
| rounds 2–3, Red CPU | radarena-arena-v3-red-cpu | ap-h57pk69RhkGgmfddk5C6Q4 | $0.0934 |

- **Total billed: $1.2010.** Source: `modal billing report --for today --resolution h`, queried at 14:30 PT.
- The ledger's per-stage estimates totalled $3.85, because T2's session row counts GPU queue time. `ledger.jsonl` has a `reconcile_modal_billing` entry that brings it to the billed total.
- **Volumes (heavy data stays here):**
  - `radarena-bakeoff-qwen38-27b-weights` holds the weights.
  - `radarena-arena-v3-images` holds the images.
  - `radarena-arena-v3-red-data` holds the Red worker data.
- No app of this run is still running (`modal app list` checked at the end).

## Frozen inputs (sha256)

| file | sha256 |
|---|---|
| configs/arena_v3_splits.json | 8ea19cf2396e28164c88b132aef79e10d3578a92bc4def3aac9e190ace709664 |
| runs/arena-v3/pools/train.visibility.jsonl | 3c1a25439e80b01a01322927a00841b45117d8e57dfaf0064344b9dd176f6f5e |
| runs/arena-v3/pools/dev_frozen.visibility.jsonl | 2406534f208d5bc0f2050e4553cbd63b4763a1cbf43ababa12387188be6f8097 |
| runs/arena-v3/blue/c0.json | 7dc464cd50c6e33cdbe020fc98574f59145eaae23b07937e5b5c93c77b836609 |
| runs/arena-v3/blue/eval.json (train_items_scored) | 5d313e3f874574a2a09a33ef24a43693f4fa0ac9d5ad396b35df577e97c3d7c5 |

## Files in this directory

- `state.json` holds the resume state.
- `ledger.jsonl` records spend per stage.
- `config_used.json` is the frozen config.
- `failures.jsonl` holds the failure cases, with `later_caught_round`.
- `summary.json` holds the headline and secondary metrics.
- `predictions/<blue>.jsonl` holds one compact predictions file per Blue (arm).
- `league/` holds:
  - the Blue and Red snapshots, pools and per-round train admissions (`rounds/`);
  - the local score cache (`scores.jsonl`);
  - `league_r1..r3.json` and `league_latest.json`.
- `league/scores.jsonl` is a convenience cache of margins. The raw model outputs stay in T2's cache and on the Modal volumes.
- Nothing has been deleted. Cleanup happens after 18:00 with the user's OK.
