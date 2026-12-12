# MANIFEST: LoRA laterality fix (2026-12-06, from 15:15 PT; laterality + real-task subagent)

**Question.** W3's language-side LoRA learned cardiomegaly and inserted findings but no laterality (side families flat,
mirror test 0.50). Hypothesis: side information is lost because the vision tower is frozen and the training data
has too few side-contrastive pairs. Arms (one seed each):
- (a) flip-and-swap augmentation, language-side LoRA as W3;
- (b) = (a) + LoRA on the vision merger/projector (main + 3 deepstack mergers) and the last 4 vision blocks
  (23–26: attn qkv/proj, MLP fc1/fc2) at rank 8 (α 16).
Report: `reports/lora_laterality.md` (numbers `reports/lora_laterality.json` = `summary.json` here).

## Code and configs
- `scripts/lat_build_data.py` → `train_items_flip.jsonl` (+ `data_summary.json`). From W3 `train_items.jsonl`:
  mirrored copies of every finding_side / effusion_side / r5 side A/B item (all image conditions; image flipped at load
  time, left↔right swapped in both sentences, gold role unchanged) and of blind effusion/opacity items with a
  left/right answer (gold side swapped). 725 mirrors; union of 4,935 shuffled (seed 20261206) and cut to W3's 4,210
  items so the step count (263 optimizer steps, micro-batch 4 × accumulation 4, 1 epoch) equals W3's; 618 mirrors kept.
  sha256 `76427e66705722c15fb8ee5b0094b8bbc6b2f4b9dc45851b1ceec83a00ead7f4`.
- `scripts/lat_modal.py`: copy of `scripts/lora_modal.py` (W3 file untouched). Changes: app `radarena-lat`; volumes
  (W3 data/weights/outputs read only; `radarena-lat-data`, `radarena-lat-out` read-write); `"flip": true` items mirror
  their images; `cfg.arm == "b"` adds the vision targets via a regex and a `rank_pattern`/`alpha_pattern` for `visual`;
  eval steps accept `"task": "ab"`.
- `scripts/lat_analyze.py`: graded A/B margins per family, mirror test, paired tests (Modal CPU).
- Configs: `configs/lora_lat_a.json`, `configs/lora_lat_b.json`. Hyperparameters = W3 m2 (r 16, α 32, dropout 0.05,
  lr 3e-4, 1 epoch, seed 0). **Deviation:** W3 chose lr 3e-4 epoch 1 among three candidates on dev_select; with a $10
  cap there is no sweep here: both arms reuse W3's selected setting; arm a's dev_select rows are scored to check W3's
  decoy-drop constraint only.
- Arm b budget trims: no dev_select eval, A/B rows only on dev_report / eval v4, no text-only condition. It also
  scores the mirror condition on eval v5 for base and W3 m2 (W3's eval v5 run had no mirror condition).

## Models, GPUs, Modal
- `Qwen/Qwen3-VL-8B-Instruct` @0c351dd0, bf16, transformers 4.57.3, peft 0.17.1 (volume `radarena-w3-qwen3vl8b-weights`).
- Training and eval on H100 (W3: 0.6 s/item H100 vs 1.5 s A100-80GB, so H100 is the cheaper GPU per item).
- Adapters (Modal only): `radarena-lat-out:/lat_a/lr3e-4/epoch1`, `radarena-lat-out:/lat_b/lr3e-4/epoch1`.
  Eval rows: `radarena-lat-out:/lat_{a,b}/eval_*.jsonl`.
- Baselines re-used, not re-run: W3 rows `radarena-w3-lora-out:/m1/eval_base_dev_report.jsonl`,
  `/final/eval_{base,lora}_eval_v4.jsonl`, `/final/eval_lora_dev_report.jsonl`,
  `/eval_v5_score/eval_{base,m2}_eval_v5.jsonl`.

## Commands (repo root, under caffeinate -i)
```
uv run python scripts/lat_build_data.py
uv run --with modal==1.7.0 modal run scripts/lat_modal.py::upload
uv run --with modal==1.7.0 modal run --detach scripts/lat_modal.py::job --spec configs/lora_lat_a.json
uv run --with modal==1.7.0 modal run --detach scripts/lat_modal.py::job --spec configs/lora_lat_b.json
```
Plus `modal run scripts/lat_modal.py::analyze --spec runs/lora-laterality-2026-12-06/an_select.json` (dev_select rule check) and
`modal run scripts/lat_modal.py::latan --spec runs/lora-laterality-2026-12-06/an_graded.json --save runs/lora-laterality-2026-12-06/graded.json`.

Apps (all stopped):
- arm a: radarena-lat ap-UWa8vmDeOCHA9UJWgp175o (H100, 15:34–16:33 PT).
- arm b: ap-F3sKiwA7czvDrdrHsdTg0i (H100/H200 fallback function, 15:47–16:31 PT). Launched with the trimmed spec; the
  local client errored after detaching, but the remote job ran to completion.
- Superseded arm b launches, stopped while queued (no GPU time): ap-gDTTxIsvVoi3pbJRFrnWt7, ap-fLtPe4EbV4keIwaB0ZZldB,
  ap-Ny1krK0hP42nyHiLPfHOtN.
- Meta-model target check (CPU, scratch script): radarena-lat-check.

## Outputs kept here
`train_items_flip.jsonl`, `data_summary.json`, `predictions/*.predictions.jsonl` (compact: item, condition, gold, pred,
pred2, margin), `graded.json` (lat_analyze output), `summary.json` (= `reports/lora_laterality.json`), `an_*.json`, `logs/`.

## Spend (Modal billing report): $8.89 for radarena-lat (both arms, both GPUs; the last hour read from the partial-day report), <$0.01 for the check.
Experiment 1 + 2 total about $9.6 of the $10 cap.

