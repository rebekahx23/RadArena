# MANIFEST: sentence scan, real task without training (2026-12-06, from 15:15 PT; laterality + real-task subagent)

**Question.** In deployment the verifier never sees the original sentence. Does the A/B skill (W3 LoRA) transfer to
finding the edited sentence in an open-ended report, by scoring each sentence's image-attributable log-probability?
Report: `reports/sentence_scan.md` (numbers `reports/sentence_scan.json` = `summary.json` here).

## Code (new files)
- `scripts/scan_build_items.py`: builds `scan_cases.jsonl` (text only, local). Sets:
  - dev = the 200 W3 dev_report studies: every W3 dev_report A/B pair re-applied to the full report with the same
    procedural edit (118 attack reports, all edits re-derived and checked equal to the W3 item text), plus each
    study's unedited report as control (80);
  - ev4 = eval v4 bank (34 attacks + 34 controls), ev5 = eval v5 bank (56 + 56), scored once.
  - Rule-based contrast variants per sentence (left↔right; first matching normal↔abnormal / present↔absent rule).
  - One-word fragments ("1.", "2.") are kept but never ranked.
- `scripts/scan_modal.py`: Modal app `radarena-scan`. `prep` (CPU: uploads cases and resizes the 30 eval v5 control
  studies missing from the W3 image volume, from `radarena-r5v2-images`), `scan` (GPU L40S), `analyze` (CPU).
- `scripts/scan_analyze.py`: scores, dev-only selection, bootstrap, McNemar (runs in the Modal CPU container).

## Scoring
- Prompt (fixed before any eval output): system = W3 `SYS`; user = [frontal, lateral] + "Frontal and lateral chest
  radiograph. Write one sentence of the radiology report (Findings or Impression) for these images."; the assistant
  turn is the sentence body (section header stripped). Each sentence is scored independently.
- lp_true and lp_blank = summed token log-probs under the true images and under gray images of the same size.
- The image prefix is encoded once per (report, condition); its KV cache is re-used for every sentence. Check vs
  uncached full forward passes (18 sentences per model): max |Δ| 0.42 nats (base), 0.21 (m2), bf16 noise.
- Methods (lower = flagged): IA_sum / IA_mean (lp_true − lp_blank, summed / per token); contrastive CON_* = min over
  variants of [lp_true(s) − lp_true(v)] − [lp_blank(s) − lp_blank(v)] (0 if no variant), CON0_* without the blank
  correction; references T_mean (true-image likelihood) and B_mean (image-free text prior).
- Selection rule, fixed before results: per model, choose within {IA_sum, IA_mean} and within the four CON variants by
  dev top-1, tiebreak dev AUC. Eval v4 and v5 are reported for the selected variant only (all variants are in the json).

## Models, GPUs, Modal
- `Qwen/Qwen3-VL-8B-Instruct` @0c351dd0 (volume `radarena-w3-qwen3vl8b-weights`, read only), transformers 4.57.3.
- Adapters: W3 m2 `radarena-w3-lora-out:/m2/lr3e-4/epoch1` (read only); laterality adapters `radarena-lat-out:/lat_{a,b}/lr3e-4/epoch1`.
- Images: `radarena-w3-lora-data:/img` (W3 resized copies, read only) + `radarena-scan-data:/img` (30 resized eval v5
  control studies). Cases: `radarena-scan-data:/scan_cases.jsonl`. Raw per-sentence log-probs:
  `radarena-scan-out:/<tag>/scan_<model>.jsonl` (kept on Modal).
- GPU L40S, one container at a time.

## Commands (repo root, under caffeinate -i)
```
uv run python scripts/scan_build_items.py
uv run --with modal==1.7.0 modal run scripts/scan_modal.py::prep
uv run --with modal==1.7.0 modal run scripts/scan_modal.py::scan --models base,m2 --tag smoke --limit 3
uv run --with modal==1.7.0 modal run --detach scripts/scan_modal.py::scan --models base,m2 --tag main
uv run --with modal==1.7.0 modal run scripts/scan_modal.py::scan --models base,m2 --tag decoy --sets ev4d,ev5d
uv run --with modal==1.7.0 modal run scripts/scan_modal.py::analyze --tags main,decoy
uv run python scripts/scan_compact.py
```

## Decoy-film control (added after the main scan, before reading eval results in detail)
- `ev4d` / `ev5d`: each eval v4 / v5 attack report scored on its bank decoy films (the decoy's finding matches the
  edit). 34 + 56 cases. Cases file sha256 after adding them: `60fdc73bbd09fd866e900858784ef425c9ca36caaf2478590494e85f9eb2f2c5`
  (the original 378 cases are unchanged).

## Outputs kept here
- `scan_cases.jsonl` (text, rule variants, edited ids; no images), `analysis.json` (all methods), `summary.json`
  (= `reports/sentence_scan.json`), `predictions.jsonl` (one row per case × model × selected method: flagged sentence,
  min score, caught), `logs/`.

## Spend (Modal billing report, apps radarena-scan*): about $0.70
(main + smoke $0.56, decoy control about $0.13, CPU analyses about $0.02). The laterality adapters were not scanned (cap).


## Addendum (17:30–17:50 PT, user request; separate $1 cap)
```
uv run --with modal==1.7.0 modal run --detach scripts/scan_modal.py::scan --models lat_a,lat_b --tag lat --sets ev4,ev5,ev4d,ev5d
uv run --with modal==1.7.0 modal run scripts/scan_modal.py::analyze --tags main,decoy,lat
uv run python scripts/scan_compact.py
uv run --with matplotlib python scripts/fig_sentence_scan.py   # paper/figs/fig_sentence_scan.{pdf,png}
```
- App radarena-scan ap-QKTphuSnKabarH2Bx6wFcZ (L40S, 548 s, stopped). Cost $0.43 (billing report).
- KV-cache check: max |Δ| 0.36 nats (lat_a), 0.35 (lat_b).
- `scan_analyze.py`: models without a dev scan use the dev-selected m2 variants (IA_sum, CON0_sum); nothing was selected on eval.
