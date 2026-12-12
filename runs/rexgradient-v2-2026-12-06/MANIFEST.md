# MANIFEST: rexgradient-v2-2026-12-06

- **Question:** same as v1 (`runs/rexgradient-2026-12-06/MANIFEST.md`), on a larger slice of the ReXGradient
  public test split. The aim was more scarce-family (laterality) attacks.
- **When / who:** 2026-12-06, 14:49–16:25 PT. Run by the ReXGradient sub-agent for the orchestrator.
- **Approval (user, verbatim):** "Then just do like 50% read. That should be fine." The user was told that
  the "only download what's necessary" clause makes this doubtful and that the risk is theirs. Recorded in
  `docs/final/AUTONOMY_POLICY.md`.

## Read scope
- `scripts/rexgradient_modal.py::stream --cap-gb 0`: cap = 50% of the archive = 77,481,378,911 of
  154,962,757,822 bytes.
- Read 77,485,573,214 bytes (one 4 MB chunk over the cap) and scanned 135,553 files.
- Kept only the selected public-test frontal + lateral PNGs (one study per patient; 3,316 selected), skipping
  the 1,402 images already present. 1,964 new images were written; everything else was discarded while
  streaming.
- Result: **1,683 complete studies.** Nothing left Modal. The summary is on the volume as
  `stream_extract_test_cap77481378911.json`.

## Commands (repo root; `caffeinate -i uv run --with modal==1.7.0 modal run scripts/rexgradient_bank_modal.py::<x>`)
- `BANK_VERSION = "v2"`, so outputs go to `/data/bank_v2`. v1 stays frozen at `/data/bank`.
- Stages in order: `cands`, `admit2`, `freeze`, `baselines`, `results`, `export`, `overlap`.
- The `admit2` and `baselines` stages ran at most 2 GPU containers at a time.
- `python scripts/rexgradient_report.py` writes `reports/rexgradient_baselines.json` (v1 + v2).

## Protocol
Code identical to v1 apart from these three changes:
1. Pools use a hash-mod split, fixed before any model call: attack 981, control 523, calibration 179.
2. Only the order-debiased log-prob checks are run.
3. CheXOne runs after Qwen2.5-VL, to stay within 2 GPUs at once.

Prompts and constants: `config_and_prompts.json`.

## Models / GPUs
As in v1: Qwen3.8-27B (text-only Blue and image Blue, thinking on), Qwen2.5-VL-32B (admission checker),
CheXOne (secondary only), MedGemma 27B (report-blind readout).
- GPU spec `["A100-80GB", "H100"]`, which is Modal's automatic fallback. There was no timed 15-minute rule.
  CheXOne ran on `["L4", "A10G"]`.

## Frozen hashes
- Candidates: `7a8361b227c938cb9b46deb3d53b0dc239bcd07a09f296699cb378b405606754`
- **Bank v2** (`/data/bank_v2/bank.jsonl`; 82 attacks + 80 controls, 162 studies):
  `5f13f1691f0f3b9fc623f845acdf0ada819fa3b280d8ab2403e0eaee79266ebd`
- Overlap with v1: 34 shared studies, 20 identical attack cases.

## Local files (no images, no report text, hashed item IDs)
- `stages.jsonl` and `summary.json`.
- `predictions_qwen38_blue.jsonl` (648 rows) and `predictions_admission.jsonl` (350 rows).
- Raw outputs and full reasoning stay on the Modal volume `radarena-rexgradient-data:/bank_v2/`.

## Spend
- Modal GPU $7.11 accounted (H100 rate): text-only Blue $1.45, Qwen2.5-VL checks $0.90, CheXOne $0.09,
  MedGemma $0.69, Qwen Blue + text floor $3.99.
- CPU plus the 77 GB stream add under $0.2.
- Phase total about $7.3 of the $10 cap. OpenRouter $0.
- All `radarena-rexgradient*` apps stopped (`modal app list`).
