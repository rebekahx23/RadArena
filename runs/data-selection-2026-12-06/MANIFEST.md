# Data selection: which training items make a LoRA verifier look at the image?

Date: December 6, 2026 (Part 3 single-seed run ~13:00 PT; replication 15:00–16:22 PT; extra seeds 17:35–18:08 PT).
Status: FINAL, 24 runs (visible 5, random 5, matched 5, adversary 3, teacher 3, abstain 3, base 1).

This folder holds the working evidence (item sets, specs, analysis scripts, raw row exports and logs) behind
the paper's data-selection table and figure. It was moved here from `runs/_scratch/adversary-vs-teacher/` on
December 6, 18:49 PT, at the user's request. `runs/_scratch/adversary-vs-teacher` is now a symlink to `work/`,
so scripts with hard-coded paths still run. Nothing inside was edited by the move.

## Question
Fine-tune Qwen3-VL-8B (W3 LoRA recipe, language side, r16, vision frozen) on 400-item training sets chosen in
different ways, and measure image dependence (true − decoy log-prob margin) on held-out eval v5 (56 attacks) and
eval v4 (34 attacks). Arms: visible (reader-visible, clean), random, matched (random with visible's family and
condition mix), adversary (items Red/MAP-Elites ranks hardest), teacher (failure-filtered, visible and clean),
abstain (visible plus "neither" items), base (no LoRA).

## Where things are
- Write-up and numbers: `reports/data_selection.md`, `reports/data_selection.json` (24-run FINAL; includes the
  superseded 18-run interpretation). Part 1–3 context: `reports/adversary_vs_teacher.md`.
- Compact per-run predictions: `runs/adversary-vs-teacher-2026-12-06/predictions/replication/`.
- Summary of the earlier single-seed parts: `runs/adversary-vs-teacher-2026-12-06/summary.json` and its MANIFEST.
- Paper figure: `paper/figs/fig_data_selection.{pdf,png}` (script `paper/figs/fig_data_selection.py`).
- `work/` (this folder's evidence):
  - Part 1–3 (single seed): `p3_*_items.jsonl` (training sets), `p3_selection.json`, `spec_*.json`,
    `part1.py`–`part3_v5.py` with their JSON outputs, `teacher_lora_modal.py` (training/eval on Modal),
    `vis_tag_*` (reader visibility tags), `r5_*` (R5 episode items).
  - `work/rep/` (replication + extra seeds): `<arm>_s<k>_items.jsonl` and `spec_<arm>_s<k>.json` per run,
    `build_extra.py` (extra-seed builder; matched seeds 0 and 4 use a re-implemented sampler, see the report),
    `rep_analyze.py` → `rep_analysis.json` (24 runs) and `rep_analysis_18runs.json` (superseded),
    `make_report.py` (regenerates `reports/data_selection.md`), `interpretation.md`, `spend_rep.py` /
    `spend_rep.json`, `rows/` (raw scored rows), job and queue logs.

## Models, compute, storage
- Model: Qwen/Qwen3-VL-8B-Instruct; LoRA r16, α32, lr 3e-4, 1 epoch (W3 recipe).
- Modal: H100 for the replication and extra seeds (teacher seed 0 = Part 3 run on A100); stats on Modal CPU.
- Adapters: Modal volume `radarena-teacher-out` (not copied locally).
- Spend: replication ~$17.63 + extra seeds ~$7.68 (≈$25.3 for the 24-run study); see `reports/data_selection.json`
  → `spend`.

## Rules followed
Nothing trained or tuned on eval v4, eval v5 or the S5 test studies. Adversary and teacher arms reuse one fixed item
set across seeds (only training order changes).
