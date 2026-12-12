# MANIFEST: W3 LoRA Blue (2026-12-06, 11:20–14:45 PT; run by the W3 subagent)

**Question**: R5 Blue learned only through prompt memory and showed no gain. Can weight updates (a language-side
LoRA) make Blue verify findings against the image? Report: `reports/lora_blue.md` (numbers: `reports/lora_blue.json`
= `summary.json` here).

## Code (new files only)
- `scripts/lora_build_data.py`: split, labels, procedural edits, R5 attacks, decoys, image resize (ran locally
  before the run-hygiene rule).
- `scripts/lora_text_baseline.py`: TF-IDF text-only check.
- `scripts/lora_modal.py`: Modal app `radarena-w3-lora`. Entrypoints: `upload`, `download_weights`, `job --spec`, `analyze --spec`.
- `scripts/lora_analyze.py` (study-level bootstrap) and `scripts/lora_select.py` (pre-registered selection rule). Both
  ran in a Modal CPU container.
- `scripts/lora_eval_v4_items.py`: eval v4 → items (run once). `scripts/lora_compact.py`: writes `predictions/`.

## Configs (in `configs/`)
- `lora_blue.json`: design and the selection rule, written before any result.
- `lora_blue_split.json`: frozen split, sha256 `f6978abdfee1348eecaa4f49ca9b12f7d2b449dff1b08e0dd56dcb85ae23ef1c`.
- `lora_blue_smoke{,2,3,3h}.json`: smokes.
- `lora_blue_m1.json`, `lora_blue_m2.json`: training runs.
- `lora_blue_final.json`: final evaluation (the H100 key was removed when it was re-run on A100).
- Analysis specs: `an_*.json` (here).
- Prompts are the `SYS` and `build_prompt` / `BLIND_Q` definitions in `scripts/lora_modal.py`.

## Commands (repo root, under `caffeinate -i`)
```
uv run python scripts/lora_build_data.py
uv run --with scikit-learn python scripts/lora_text_baseline.py
uv run --with modal==1.7.0 modal run scripts/lora_modal.py::download_weights
uv run --with modal==1.7.0 modal run scripts/lora_modal.py::upload
uv run --with modal==1.7.0 modal run scripts/lora_modal.py::job --spec configs/lora_blue_smoke.json   # also smoke2/3/3h
uv run --with modal==1.7.0 modal run --detach scripts/lora_modal.py::job --spec configs/lora_blue_m1.json
uv run --with modal==1.7.0 modal run --detach scripts/lora_modal.py::job --spec configs/lora_blue_m2.json
uv run --with modal==1.7.0 modal run scripts/lora_modal.py::analyze --spec runs/lora-blue-2026-12-06/an_sel.json
uv run python scripts/lora_eval_v4_items.py
uv run --with modal==1.7.0 modal run --detach scripts/lora_modal.py::job --spec configs/lora_blue_final.json
uv run --with modal==1.7.0 modal run scripts/lora_modal.py::analyze --spec runs/lora-blue-2026-12-06/an_dev_report.json
uv run --with modal==1.7.0 modal run scripts/lora_modal.py::analyze --spec runs/lora-blue-2026-12-06/an_ev4.json
uv run python scripts/lora_compact.py
```

## Models, GPUs, Modal
- Model: `Qwen/Qwen3-VL-8B-Instruct` @ `0c351dd01ed87e9c1b53cbc748cba10e6187ff3b`, bf16, transformers 4.57.3, peft
  0.17.1. Weights volume: `radarena-w3-qwen3vl8b-weights` (HF cache).
- GPUs: training and smokes on H100 (A100-80GB smokes for timing); final evaluation on A100-80GB. Analysis on Modal CPU.
- Volumes:
  - `radarena-w3-lora-data`: `/img/*.png` (3,459 resized images) and item jsonl files.
  - `radarena-w3-lora-out`:
    - `/m1/` (base evals; adapters `lr1e-4/epoch{1,2}`);
    - `/m2/lr3e-4/epoch1/` (**selected adapter**, `adapter_model.safetensors` 175 MB);
    - `/final/` (dev_report and eval v4 rows);
    - `/analysis/`;
    - `/smoke*/`.
- Apps, all stopped: radarena-w3-lora runs ap-sul4JPeowebIPzG6raxFl3 (m1), ap-mN41UTZbOwdE0wodginois (m2) and
  ap-oC4skrBnwhXafpiR8spXUM (H100 final, stopped while queued); the final job ran on A100 in the next app. Plus smokes
  and CPU analysis apps.

## Frozen inputs (sha256)
- `data/processed/eval_v4_bank.jsonl` `a03f191485b5b75b5393c9c7b2b05371a00e382614d7cc92c374f87af53ad7b1`; `configs/eval_v4.json` `51c84ee0…77a` (unchanged).
- `train_items.jsonl` `70debb0f51d24465d01e7f3a4ef414d94100e6088152823f5ce29e80be396881`
- `dev_select_items.jsonl` `9f85c9ebc767a788aa762da367fdced02163a84e6361ea41769581fc5f786692`
- `dev_report_items.jsonl` `830a85f3c19ca5bbbb1ca268fa7752673a8672a439dc9658620a4a8fd7867c28`
- `eval_v4_items.jsonl` `fbf09ed676b5f34f2b95fc2adcd6c4200b707f7dd87f98692bc7528592f631cb`

## Local evidence
- `predictions/<arm>.predictions.jsonl`: compact, one row per item × condition (gold, pred, A/B pred, margin, correct).
- `summary.json`
- `data_summary.json`, `text_baseline.json`
- `out/analysis/*.json`: bootstrap outputs.
- `logs/`: client logs and billing snapshots.

## Spend
Modal **$15.75** (billing report through 22:35 UTC), against a $25 cap. OpenRouter $0.

## Cleanup candidates (not deleted; waiting for the user's OK)
- `img/`: 586 MB of resized PNG copies; the same images are on the data volume.
- `out/smoke1/t_smoke/epoch1/adapter_model.safetensors`: smoke adapter pulled before the hygiene rule.
- `out/*/eval_*.jsonl`: full eval rows, superseded by `predictions/`.
