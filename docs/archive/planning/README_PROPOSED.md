> Archived historical planning document. Its dates, job states, proposed work and
> machine-specific instructions describe an earlier project state; use the root
> README for current setup, navigation and experiment reproduction.

# Proposed README section: reproducing the final results

Status: proposal (2026-12-06 evening). `README.md` was not changed.

**What README.md covers now.** Its "Results so far" section and `python3 scripts/reproduce_results.py` reproduce
only the Nov 4 online experiment, which the final paper does not cite. It never mentions `paper/NUMBERS.md`, the
eval v4/v5 banks, the LoRA arms, ReXGradient, the run MANIFESTs, or how to call Modal. It also still says the
held-out comparison "remains pending".

Proposed change: replace "Results so far" with the section below, or add it after that section.

---

## Reproducing the final paper's numbers

### 1. Trace any number
Every number in `paper/main.tex` / `paper/main.md` is listed in **`paper/NUMBERS.md`**, by paper section.
Each row points to one of three places:
- a report (`reports/<experiment>.{md,json}`);
- a run folder `runs/<run>/` with `MANIFEST.md`, `summary.json` and compact `predictions*.jsonl`;
- for a few probes, a results file under `runs/_scratch/...`.

Each run's `MANIFEST.md` gives:
- the question and the exact command lines;
- model IDs and revisions, GPU type and Modal app;
- the volume paths for weights, adapters and full traces;
- frozen-bank sha256 values and spend.

The one-row-per-experiment index is `docs/final/EXPERIMENT_LEDGER.md`. What was learned is in
`docs/final/LEARNINGS.md`.

### 2. Environment
```bash
uv sync --frozen --group dev
uv run pytest -q                      # offline checks; no network, no Modal
```
Modal: the system `modal` CLI in this environment is broken (`modal --version` raises a TypeError). Always use
```bash
uv run --with modal==1.7.0 modal run scripts/<name>_modal.py[::function] [args]
```
GPU jobs need a Modal account with the `huggingface-secret` secret (`HF_TOKEN`). The account allows at most 10
concurrent GPUs. Images, weights, adapters and full traces live on Modal volumes (named in each MANIFEST), not in
the repo.

Data: IU X-ray goes in `data/raw/iu_xray/` (`scripts/download_dataset.sh`, then `python3 scripts/verify_dataset.py`).
ReXGradient-160K is read on Modal only, under its terms (`docs/final/REXGRADIENT_PLAN.md`). The repo holds only
hashed item IDs and aggregates.

### 3. Three levels of reproduction
1. **Check the numbers (free, offline).** Open the `summary.json` / `predictions*.jsonl` files that NUMBERS.md
   cites, and re-run the local analysis scripts that read only those files, for example:
   - `python3 runs/eval-v5-score-2026-12-06/power.py`, `.../graded.py` (eval v5 graded A/B and power);
   - `python3 scripts/rexgradient_report.py` (ReXGradient v1/v2 table from `stages.jsonl`);
   - `uv run pytest tests/test_arena_v3_league.py tests/test_arena_v3_loop.py -q` (arena v3 league logic).
2. **Re-score frozen checkpoints (Modal, a few dollars).** Re-run the scoring commands from a MANIFEST against
   the stored adapters and frozen banks.
3. **Re-train or re-run (Modal, the costs in each MANIFEST).** Run the full command sequence in the MANIFEST.

### 4. Where each paper section comes from

| Paper section (NUMBERS.md) | Report | Run folder(s) | Main code |
|---|---|---|---|
| §4 first arena (S5) | `reports/s5_heldout_eval.md` | `runs/s5-heldout-eval-2026-12-06{,-memory,-ergo}` | `scripts/run_heldout_eval.py`, `scripts/analyze_heldout_eval.py`, `src/radarena/` |
| §5 eval v4 / v5 baselines, power | `reports/eval_v4_baselines.md`, `reports/eval_power.md` | `runs/eval-v4-{build,baselines,r5}-2026-12-06`, `runs/eval-v5-{build,score}-2026-12-06` | `scripts/build_eval_v4.py`, `scripts/run_eval_v4.py`, `scripts/build_eval_v5.py`, `scripts/run_eval_v5.py` |
| §6 is the model looking? | `reports/s1c_image_swap.md`, `reports/vision_preflight.json`, `reports/medgemma27b.md`, `reports/gate_error_audit.md` | `runs/r1-text-only-blue-…`, `runs/r2-blind-checklist-…`, `runs/_scratch/sf-p10-…` | see CODE_MAP |
| §7 thinking and context | `reports/modal_thinking_prompts.md`, `reports/forced_thinking.md`, `reports/clinical_history.md` | `runs/_scratch/{modal-thinking,forced-thinking,clinical-history}-*` | scripts inside those folders |
| §8 adversary as teacher | `reports/adversary_vs_teacher.md`, `reports/adversarial_lora_coevolution.md`, `reports/r5_coevolution.md`, `reports/r5v2.md`, `reports/lora_blue.md` | `runs/adversary-vs-teacher-…`, `runs/adv-lora-…`, `runs/r5-coevolution-…`, `runs/r5v2-…`, `runs/lora-blue-…` | `scripts/lora_modal.py`, `scripts/advlora_modal.py`, `scripts/r5v2_modal.py` |
| §9 data selection (Table 3, Fig. 3) | `reports/data_selection.{md,json}` | `runs/data-selection-2026-12-06/work/rep/` (24 runs) | `rep/*.py`, which drive `scripts/lora_modal.py` |
| §10 auditor (Table 4) | `reports/per_sentence_verification.md`, `reports/sentence_scan.md`, `reports/ab_attention_vs_perception.md`, `reports/abstention.md`, `reports/lora_laterality.md`, `reports/medgemma2_lora.md` | `runs/{per-sentence,sentence-scan,ab-probe,abstention,lora-laterality,medgemma2-lora}-2026-12-06` | `scripts/scan_modal.py`, `scripts/lat_modal.py`, `scripts/mg2lora_modal.py`, scripts under the run folders |
| §11 ReXGradient-160K | `reports/rexgradient_baselines.md` | `runs/rexgradient{,-v2}-2026-12-06` | `scripts/rexgradient_modal.py`, `scripts/rexgradient_bank_modal.py` |
| Appendix D, R5 failures | `docs/final/FAILURE_GALLERY.md` | `runs/failure-gallery/` | `scripts/build_failure_gallery.py` |

Note: several producers live under `runs/` rather than `scripts/`. See `docs/final/CODE_MAP.md`.

### 5. Known gaps
- Some pre-14:05 runs from Dec 6 have no `MANIFEST.md` (eval v4 baselines/R5, R5 co-evolution, S-series). Their
  configs and the reports describe them. See `docs/final/CLEANUP_CANDIDATES.md`, "Run hygiene audit".
- The MedGemma numbers may be contaminated (`reports/medgemma2_lora.md`).
- Spend figures are reconciled with Modal billing where stated; the others are container-second estimates.
