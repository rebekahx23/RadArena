# MANIFEST: adversary vs teacher selection (hypotheses A and C), 2026-12-06

- **Question:**
  - A: does rewarding failure select faint or mislabeled cases, and does teacher selection train Blue better?
  - C: does adversarial search find verifier failures more efficiently than random or procedural edits?
- **Who:** subagent "adversary-vs-teacher", for the orchestrator, 12:50–about 14:45 PT.
- **Write-up:** `reports/adversary_vs_teacher.{md,json}`.
- **Ledger:** row "A/C-adversary-vs-teacher" in `docs/final/EXPERIMENT_LEDGER.md`.

## Code (all in `runs/_scratch/adversary-vs-teacher/`, which is kept as is)

| script | what it does |
|---|---|
| `r5_items.py` | Flattens the 300 R5 full_v3 episodes and maps them to visibility items. |
| `vis_tag_modal.py` | Modal CPU, app `radarena-teacher-vis`. Refits the existing arena v3 visibility readers (`src/radarena/arena_v3/visibility.py`) from stored features and embeddings on volume `radarena-arena-v3-visibility-data` (read only), then tags the R5 items. It reproduced 60/60 stored pool tags. |
| `w3_vis_items.py`, `vis_tag_w3_modal.py` | Same for the 4,210 W3 LoRA training items (app `radarena-teacher-vis2`). |
| `part1.py`, `part2.py`, `agg_arm.py` | Light stats over jsonl. `agg_arm.py` is a numpy refit of the 12-feature arena v3 c1 head on 800 rows. |
| `teacher_lora_modal.py` | COPY of `scripts/lora_modal.py`: app `radarena-teacher`, own output volume `radarena-teacher-out`. W3's volumes `radarena-w3-qwen3vl8b-weights` and `radarena-w3-lora-data` are read only. |
| `select_p3.py` | Builds the Part 3 selection. |
| `part3_analyze.py` | Part 3 read-out. It calls `scripts/lora_analyze.py` read only. |
| `assemble.py` | Builds `reports/adversary_vs_teacher.json`. |

Specs: `spec_base.json`, `spec_adversary.json`, `spec_teacher.json`, `spec_eval.json`.

Commands (run from the scratch folder):

    uv run --with modal==1.7.0 modal run vis_tag_modal.py
    uv run --with modal==1.7.0 modal run vis_tag_w3_modal.py
    uv run --with modal==1.7.0 modal run --detach teacher_lora_modal.py::job --spec spec_base.json   # base scores on train items
    python3 select_p3.py eval_base_train.jsonl
    uv run --with modal==1.7.0 modal run teacher_lora_modal.py::put_items --files p3_adversary_items.jsonl,p3_teacher_items.jsonl
    uv run --with modal==1.7.0 modal run --detach teacher_lora_modal.py::job --spec spec_adversary.json
    uv run --with modal==1.7.0 modal run --detach teacher_lora_modal.py::job --spec spec_teacher.json
    uv run --with modal==1.7.0 modal run --detach teacher_lora_modal.py::job --spec spec_eval.json   # base on eval v4 + dev_select
    python3 part3_analyze.py

## Models, GPU, data

- **Blue:** Qwen/Qwen3-VL-8B-Instruct, revision `0c351dd01ed87e9c1b53cbc748cba10e6187ff3b`. Language-side LoRA (r = 16, alpha = 32, dropout 0.05), lr 2e-4, 3 epochs, effective batch 16, seed 0, vision tower frozen. Identical for both arms.
- **GPU:** A100-80GB for all GPU jobs (the cheapest that fits 8B LoRA training at micro-batch 4). Visibility tagging ran on 4-vCPU CPU containers.
- **Training pool:** W3 `runs/lora-blue-2026-12-06/train_items.jsonl` (sha256 70debb0f…6880be396881), training studies only.
- **Adversary set:** the 400 items with the highest base loss.
- **Teacher set:** the 400 highest-loss items among those the base gets wrong, the reader rates visible, and that aren't label-noise suspects. The two sets share 106 items. Item IDs are in `selection/`.
- **Control arms** (added after (i) and (ii) collapsed), same recipe on H100 (A100 capacity was queued). Specs `spec_random.json` and `spec_visible.json`:
  - random: 400 uniform train items;
  - visible: 400 visible, not-suspect items sampled regardless of base outcome.
- **Eval v5 scoring:** `spec_v5.json` (H100) on W3's `eval_v5_items.jsonl` (built by `scripts/eval_v5_lora_items.py`), conditions true, text and blank, both orders. 0 training items overlap the 110 eval v5 studies (`configs/eval_v5.json`). Analysis: `part3_v5.py`.
- **Evaluation:** eval v4 (`eval_v4_items.jsonl`, 351 items, scored once per arm) and W3 dev_select (494 items, held-out non-eval studies). Neither was used for selection.

## Modal outputs (stay on Modal; not copied locally)

| volume `radarena-teacher-out` path | contents |
|---|---|
| `/teacher_base/eval_base_train.jsonl` | Base scores on train items. A local copy is kept because the selection is built from it. |
| `/teacher_adversary/adversary/epoch{1,2,3}` | Adversary adapters |
| `/teacher_adversary/eval_adversary_{ev4,devsel}.jsonl` | Adversary eval rows |
| `/teacher_teacher/teacher/epoch{1,2,3}` | Teacher adapters |
| `/teacher_teacher/eval_teacher_{ev4,devsel}.jsonl` | Teacher eval rows |
| `/teacher_eval/eval_base_{ev4,devsel}.jsonl` | Base eval rows |
| `/teacher_v5/eval_{base,adversary,teacher}_v5.jsonl` | Eval v5 rows for base, adversary and teacher |
| `/teacher_{random,visible}/...` | Control-arm adapters and eval rows |
| `/items/` | Uploaded selection and eval item files |

## Local evidence

- `selection/`: adversary and teacher item IDs, base train scores (compact), selection summary.
- `predictions/<arm>_{ev4,devsel}.jsonl`: compact, one row per item × condition.
- `summary.json`: headline numbers.

## Spend

- **Modal, estimated:** $8.21. Per-job breakdown is in `runs/_scratch/adversary-vs-teacher/spend.json` and `summary.json`.
- **OpenRouter:** $0.
- **Apps:** every `radarena-teacher*` app was stopped and checked with `modal app list` at about 14:50 PT.

## Replication across seeds (added 15:00–17:30 PT; write-up `reports/data_selection.{md,json}`)

- **Question:** does visible > random > adversary hold across seeds? Does a composition-matched random set explain the visible gain? Does adding abstention items restore "neither" on blank films?
- **Code (in `runs/_scratch/adversary-vs-teacher/rep/`):**
  - `queue.sh` / `queue2.sh`: launcher; a pid count keeps at most 3 GPU containers running.
  - `spec_<arm>_s<seed>.json`: one H100 job per run (train + eval v5 + eval v4).
  - `rep_analyze.py`: stats, run on Modal CPU through `cpu_modal.py` (app `radarena-teacher-cpu`).
  - `make_report.py`: formats the report.
  - `fetch_and_report.sh`: fetches finished rows and rebuilds the report.
- **Training-code change:** `teacher_lora_modal.py` training now honours an item field `train_condition` ("blank" = gray images, gold "neither"). It is used only by the abstention arm.
- **Seeds:** set-sampling seed 20261206 + s for visible and random; 777 + s for matched; training-order seed s. Seed 0 is the Part 3 run.
- **Item IDs:** `selection/replication/`.
- **Modal outputs:** volume `radarena-teacher-out`, paths `/rep_<arm>_s<seed>/` (adapters epoch1–3, `eval_*_{v5,ev4}.jsonl`, `train_log.json`). Adapters stay on Modal.
- **GPU:** H100. It finished both earlier H100 jobs without queueing, while the A100 queued for 30 min. L40S wasn't tried: it is unverified for this 8B image recipe at micro-batch 4, and would roughly double wall-clock against a 17:30 deadline.
- **Spend:** about $17.63 Modal, all H100, final (`runs/_scratch/adversary-vs-teacher/rep/spend_rep.json`; cap $30). Final status: 18/18 runs done at 16:22 PT. Compact predictions are in `predictions/replication/`. All radarena-teacher apps are stopped.

## Extra seeds (17:30 – 18:10 PT)

- **Runs added:** matched s0 and s4, abstain s1 and s2, teacher s1 and s2.
- **Item sets:** built by `runs/_scratch/adversary-vs-teacher/rep/build_extra.py`. Teacher uses the identical Part 3 set, `p3_teacher_items.jsonl`.
- **Cost:** about $7.68 Modal (cap $8). Replication total is about $25.31.
- **Outputs:** compact predictions are in `predictions/replication/`. The figure is `paper/figs/fig_data_selection.{pdf,png}`.
- **Superseded:** the 18-run analysis is kept at `runs/_scratch/adversary-vs-teacher/rep/rep_analysis_18runs.json`.
- **Apps:** all radarena-teacher apps are stopped.
