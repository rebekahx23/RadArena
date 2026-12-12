# MANIFEST: MedGemma 2 LoRA arm (2026-12-06, 15:16 PT onwards; run by the MG2-LoRA subagent)

**Question**: does the W3 LoRA recipe, which gave Qwen3-VL-8B an image-grounded gain on cardiomegaly and inserted
findings, do the same for the newest medical VLM, MedGemma 2 (26B-A4B MoE)? Report: `reports/medgemma2_lora.md`
(numbers: `reports/medgemma2_lora.json` = `summary.json` here).

## Code (new files only; scripts/lora_modal.py is unchanged)
- `scripts/mg2lora_probe.py`: Modal CPU. `main` pins revisions and saves the model card, configs and the module list
  (meta device, no weights) to `probe/`. `dl` downloads weights to the own volume `radarena-mg2lora-weights`.
- `scripts/mg2lora_modal.py`: a copy of `scripts/lora_modal.py` adapted to gemma4. Prompts (`SYS`, `build_prompt`,
  `BLIND_Q`) are imported verbatim from `scripts/lora_modal.py`. The selection step calls `scripts/lora_select.py`.
- `scripts/mg2lora_analyze.py`: Modal CPU. Study-level bootstrap (`scripts/lora_analyze.py`), plus pair-level graded
  margins and exact McNemar tests (the logic of `runs/eval-v5-score-2026-12-06/analyze_v5.py`). On the Qwen eval v5
  rows it reproduces the published W3 numbers: image dependence +1.084, true-image both-orders 2-way 33 → 42,
  p = 0.049 (`an_check_qwen.json`).

## Configs
- `configs/mg2lora.json`: design and selection rule, written 15:25 PT, before any MedGemma result.
- `configs/mg2lora_smoke.json`: smoke (12 dev_select items, 6 optimizer steps on 48 train items).
- `configs/mg2lora_main.json`: main run, written after the smoke and before any non-smoke result.

## Commands (repo root)
```
RADARENA_HF_SECRET=huggingface-secret uv run --with modal==1.7.0 modal run scripts/mg2lora_probe.py
RADARENA_HF_SECRET=huggingface-secret uv run --with modal==1.7.0 modal run scripts/mg2lora_probe.py::dl
RADARENA_HF_SECRET=huggingface-secret caffeinate -i uv run --with modal==1.7.0 modal run scripts/mg2lora_modal.py::job --spec configs/mg2lora_smoke.json
RADARENA_HF_SECRET=huggingface-secret caffeinate -i uv run --with modal==1.7.0 modal run --detach scripts/mg2lora_modal.py::job --spec configs/mg2lora_main.json
uv run --with modal==1.7.0 modal run scripts/mg2lora_analyze.py --spec runs/medgemma2-lora-2026-12-06/an_main.json --local-out runs/medgemma2-lora-2026-12-06/out/analysis_main.json
```

## Model, GPU, Modal
- `google/medgemma-2-26B-A4B-it` @ `7b3cfd24a9016d61812993108993b225c840f38e` (HF last modified 2026-12-03),
  `Gemma4ForConditionalGeneration`, 25.8B parameters. It has 30 layers; each has 128 routed experts (top-8) plus a
  dense shared MLP. bf16, sdpa, transformers 5.15.0, peft 0.21.0, torch 2.9.1.
- Fallback, not used: `google/medgemma-2-E4B-it` @ `394ee9f08c07a240872abc64a7b63e0bb8cbc13b`.
- GPU: A100-80GB, one container at a time. Smoke: A100-SXM4. Main run: A100 80GB PCIe.
- App: `radarena-mg2lora` (plus `radarena-mg2lora-probe` and `radarena-mg2lora-analyze` on CPU).
- Volumes:
  - `radarena-mg2lora-weights`: HF cache, about 51.6 GB.
  - `radarena-w3-lora-data`: W3 items and resized images, mounted **read-only**.
  - `radarena-mg2lora-out`:
    - `/smoke26/`;
    - `/main26/`: eval rows `eval_*.jsonl`, adapters at `lr3e-4/half` and `lr3e-4/full`, `select.json`, `info.json`;
    - `/analysis/`.

## Frozen inputs (sha256)
- `configs/lora_blue_split.json` `f6978abdfee1348eecaa4f49ca9b12f7d2b449dff1b08e0dd56dcb85ae23ef1c`
- `train_items.jsonl` `70debb0f51d24465d01e7f3a4ef414d94100e6088152823f5ce29e80be396881`
- `dev_select_items.jsonl` `9f85c9ebc767a788aa762da367fdced02163a84e6361ea41769581fc5f786692`
- `dev_report_items.jsonl` `830a85f3c19ca5bbbb1ca268fa7752673a8672a439dc9658620a4a8fd7867c28`
- `eval_v4_items.jsonl` `fbf09ed676b5f34f2b95fc2adcd6c4200b707f7dd87f98692bc7528592f631cb`
- `eval_v5_items.jsonl` (W3 LoRA items) `bad6c8ab5f8370707fba60d83d5e781d384e75bd555abbcf2886038528a16816`
- `data/processed/eval_v5_bank.jsonl` `28188897e69e1e3535d6311a574a1e9369ceae26ac3d1f2e5789b87ca4c4eba1`; `configs/eval_v5.json` `7ad5fcef…d9`
- `configs/mg2lora.json` `67e4826f…250`; `configs/mg2lora_main.json` `348cc4da…7b`

## Runs
- Smoke: app ap-3rDAhKitcvHJlIasVHLKTK, A100-SXM4. Load, base scoring, 6 LoRA steps, checkpoint evals, selection and
  adapter eval all worked.
  - At the processor default (1,120 soft tokens per image, about 2,200 per study) training took 2.2 s per item.
  - Main run budget set from this: 560 per image (1,075 per study) and a 2,000-item subsample.
- Main: app ap-sFnPtBvq8mLETxqp6O0tws, A100 80GB PCIe, 15:39–17:11 PT (5,528 s). Training: 125 steps, peak 57.7 GB,
  about 1.07 s per item.
  - Selection (`/main26/select.json`): the full pass was selected; the half pass failed the decoy-drop constraint.
  - Held-out evals: eval v5, eval v4, dev_report; base and LoRA each scored once.
- Analysis (CPU): an_v5.json, an_v4.json, an_dev_report.json → `out/analysis_*.json`.
- `build_summary.py` writes `predictions/` and `summary.json`. Full eval rows were pulled to scratch only.

## Spend
Modal about $6.3 in total (billing snapshots in `logs/`). Main run $5.90, smoke $0.26, probe and download $0.10,
analysis under $0.01. Cap $15. All apps stopped (`modal app list`). OpenRouter $0.

## Cleanup candidates
- `logs/smoke26.txt` and `logs/main26.txt` client logs. They contain no prompts or images.
- Smoke rows: scratch only.

## Full-data run (user-approved follow-up, 17:17–19:20 PT)
- Config: `configs/mg2lora_full.json`, written before results; spec `configs/mg2lora_full_spec.json`.
- Trained on all 4,210 training items, 264 steps, seed 0. Same LoRA, image budget, prompts and selection rule.
- Base rows reused from `/main26/`.
- Command:
  `RADARENA_HF_SECRET=huggingface-secret caffeinate -i uv run --with modal==1.7.0 modal run --detach scripts/mg2lora_modal.py::job --spec configs/mg2lora_full_spec.json`
- Run: app ap-wvLDZMq0thtIvbwhgPzh48, A100-SXM4, 5,882 s, 16.1 s per step, peak 57.7 GB.
- Selected: the half pass (`/full26/lr3e-4/half`); dev_select A/B balanced 0.797 vs base 0.773. The full pass is at
  `/full26/lr3e-4/full`. Selection record: `/full26/select.json`.
- Analysis on Modal CPU: `an_full_v5.json`, `an_full_v4.json`, `an_full.json` → `out/analysis_full*.json`. Per-arm
  eval v5 CIs are under `arm_cis`.
- Predictions: `predictions/mg2full_*.predictions.jsonl`.
- Figure: `paper/figs/fig_medgemma2.py` → `.pdf` / `.png`.
- Spend: $6.38 billed at 19:15. Cap $11. App stopped.
