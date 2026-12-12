# adv-lora-2026-12-06: adversarial co-evolution with weight updates (LoRA Blue vs adapting Red)

**Question.** Does Blue learn more when it updates its weights against an adapting Red (Red picks, each round, the
admissible edits the current Blue gets wrong) than with the same number of LoRA steps on a fixed bank of edits drawn
once at round 0? Earlier co-evolution runs updated Blue only through prompt notes (R5, R5 v2) or a small feature head
(arena v3). W3's LoRA trained on a fixed dataset.

Run by a Claude Code subagent for the orchestrator, 2026-12-06, 12:52–~16:00 PT. No commits.

## Code (no git; script paths)
- `scripts/advlora_build_data.py`: builds A/B items (pool, dev, eval v4) in W3's item format, plus resized images.
- `scripts/advlora_modal.py`: Modal app `radarena-advlora`. Model loading, A/B prompt, letter-probability scoring and
  the LoRA step are copied from W3's `scripts/lora_modal.py`, which was not modified. Also holds the loop (Red
  MAP-Elites selection, replay, training, dev eval), the final checkpoint scorer and the Modal CPU analysis.
- `scripts/advlora_analyze.py`, `scripts/advlora_failures.py`, `scripts/advlora_finalize.py`: stats and evidence
  files. They ran in a Modal CPU container (`analyze` entrypoint).

## Commands
```
uv run python scripts/advlora_build_data.py
uv run --with modal==1.7.0 modal run scripts/advlora_modal.py::upload
uv run --with modal==1.7.0 modal run scripts/advlora_modal.py::upload_adapter --src runs/adv-lora-2026-12-06/w3_adapter --dst /w3_m2_epoch1
uv run --with modal==1.7.0 modal run scripts/advlora_modal.py::arm --spec configs/advlora_smoke.json          # smoke
uv run --with modal==1.7.0 modal run --detach scripts/advlora_modal.py::arm --spec configs/advlora_<arm>.json  # 4 arms
uv run --with modal==1.7.0 modal run scripts/advlora_modal.py::upload_v5 --items runs/eval-v5-score-2026-12-06/lora/eval_v5_items.jsonl --imgdir runs/eval-v5-score-2026-12-06/lora/img
uv run --with modal==1.7.0 modal run --detach scripts/advlora_modal.py::score --spec configs/advlora_score_final.json
uv run --with modal==1.7.0 modal run scripts/advlora_modal.py::analyze
```
Configs: `configs/advlora_{smoke,adaptive_base,fixed_base,adaptive_w3,fixed_w3,score_final}.json`.

## Model, GPU, Modal
- Blue: Qwen/Qwen3-VL-8B-Instruct, revision 0c351dd01ed87e9c1b53cbc748cba10e6187ff3b. Weights come from W3's volume
  `radarena-w3-qwen3vl8b-weights`, mounted read-only.
- LoRA uses W3's config (r 16, alpha 32, dropout 0.05) on every q/k/v/o/gate/up/down projection in the language
  model. Vision tower frozen (asserted: 0 visual trainable parameters).
- Optimizer: AdamW, lr 2e-4 with a 3-step warmup per round, effective batch 16 (micro 2 × accumulation 8), 2 epochs
  per round. That is 256 examples and 32 optimizer steps per round in every arm.
- GPU: A100-40GB. adaptive_w3 ran on L40S because no A100-40GB was free.
- Volumes:
  - `radarena-advlora-data` holds images and item files;
  - `radarena-advlora-out` holds adapters (`/<arm>/round<k>/`), raw score rows (`/<arm>/*.jsonl`), eval v5 rows
    (`/eval_v5/`), partial W3-lineage eval v4 rows (`/eval_v4_partial_w3/`), analysis (`/analysis/final/`) and
    the copied W3 adapter (`/w3_m2_epoch1/epoch1`, from `radarena-w3-lora-out:m2/lr3e-4/epoch1`).
- Apps: smoke ap-mvotCQrAOBI3prUkiOzyck; adaptive_base ap-EiymQp6axF7D6PBpXgwIYn; fixed_base
  ap-LuC0dVaEEcbSqHA3k5mnIf; adaptive_w3 ap-AcJpo2k2XMqpEi3eDgorga (an earlier queued launch,
  ap-sNoj4YBxBIFBuG8TxD5rqO, was stopped before it started); fixed_w3 ap-rFDvDPhQr2bfhBfNI5v92P; final scorer: see
  `logs/score_final.txt`. All stopped and checked with `modal app list`.

## Frozen inputs (sha256)
- `runs/arena-v3/pools/train.visibility.jsonl` 3c1a25439e80b01a01322927a00841b45117d8e57dfaf0064344b9dd176f6f5e
- `runs/arena-v3/pools/dev_frozen.visibility.jsonl` 2406534f208d5bc0f2050e4553cbd63b4763a1cbf43ababa12387188be6f8097
- `configs/arena_v3_splits.json` 8ea19cf2396e28164c88b132aef79e10d3578a92bc4def3aac9e190ace709664
- `runs/lora-blue-2026-12-06/eval_v4_items.jsonl` (W3) fbf09ed676b5f34f2b95fc2adcd6c4200b707f7dd87f98692bc7528592f631cb.
  The local copy `eval_v4_items.jsonl` (A/B rows only) is 1b6c2e52da664711bdbe67f67cd049de603e58ab8ec4d64353911e01b84a1de3.
- `pool_items.jsonl` 0cafaf077321d74719d19e3f337e5840bc7d07d1f27624577893a6a6698936da
- `dev_items.jsonl` 04c6b03aa13338be4d563033dbe9e4d6fb441e033ae2c331704dd63c08e4ed2c
- Eval v5: `runs/eval-v5-score-2026-12-06/lora/eval_v5_items.jsonl` (56 attacks × {true, decoy} × 2 orders; bank sha
  28188897…).
- Leakage checks:
  - Pool and dev studies, and their decoy images, never overlap eval v4, the S5 test studies or the W3 held-out split.
    Asserted in the build script.
  - Overlap with the 110 eval v5 study IDs: 0 pool items and 0 dev items, so none were dropped.
  - W3's training studies overlap arena dev_frozen in 223 studies, so W3-lineage dev curves are not clean. Its eval
    v4 and v5 scores are clean.

## Local evidence (this folder)
- `selections/<arm>_round<k>.json`: attack, replay and decoy-control item IDs per round, plus Red's chosen items
  and archive summary.
- `predictions/`: compact per-row predictions for dev per round, eval v4 per scored checkpoint and eval v5 per
  scored checkpoint.
- `summary.json`: headline numbers. `failures.jsonl`: Red evasions and control false alarms in the arena v3 format.
- `logs/`: launcher logs.
- `MANIFEST.md`: this file.
- Bulk listed for cleanup after 18:00 PT, with the user's OK: `img/` (265 MB local resized images), `w3_adapter/`
  (copy of W3's adapter), `out/` (early raw-row pulls), and `pool_items.jsonl` / `dev_items.jsonl` /
  `eval_v4_items.jsonl` (build products also on the Modal volume).

## Spend
About $14.5 Modal, against a $40 cap. The billing report through 15:00 PT shows $13.86 for the `radarena-advlora`
apps:
- adaptive_base $5.53;
- fixed_base $2.89;
- fixed_w3 $2.71;
- adaptive_w3 $1.72;
- scorer $0.88 plus the pending last hour;
- smoke and upload $0.13.

No OpenRouter. All apps were stopped by 15:06 PT.
