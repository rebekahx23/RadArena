# RadArena

Adversarial agents for image-grounded radiology report verification.


## Offline quickstart

Run commands from the repository root. This README covers setup, repository
navigation, credentials, experiment reproduction and known limitations. See the
[annotated file tree](docs/FILE_TREE.md) for a fuller directory map.

- [Run the system](#run-the-system)
- [Reproduce experiment results](#reproducing-experiment-results)
- [Explore the repository](#explore-the-repository)
- [Figures and local data](#figures-and-local-data)
- [Verification and known limitations](#verification-and-known-limitations)

```bash
uv sync --frozen --extra analysis
uv run python scripts/quickstart.py --offline
```

This recomputes the eval v4 and 24-run data-selection tables from saved predictions;
it needs no images or API keys. Outputs go to `runs/quickstart/offline/`.
For an image-based rerun, [scripts/fetch_iu_subset.py](scripts/fetch_iu_subset.py)
can fetch or extract only the cases you select; see [data/README.md](data/README.md).


RadArena tests whether strategies learned from adversarial feedback help an agent verify
chest X-ray reports. Red edits a source report, Blue checks the candidate against image
evidence, and model reviewers assess the result. Each agent keeps a separate, bounded
strategy memory.

The project uses Python, DSPy, Pydantic, OpenRouter, and a local JavaScript viewer. It
is a research prototype. Model reviews provide fallible evaluation signals and have not
been clinically validated.

![RadArena experiment viewer with Red and Blue agents, study images, and a request replay timeline](docs/images/arena-overview.png)

*Historical run replay: compare the attack, image evidence, and Blue's response.*

## Run the system

Use Python 3.12 or 3.13 and [uv](https://docs.astral.sh/uv/). Run commands from the repository root.
Python serves the frontend, so you don't need Node.js or a separate frontend build.

### 1. Install and add your OpenRouter key

```bash
uv sync --frozen --group dev --extra analysis
# Create the local config without overwriting an existing .env:
cp -n .env.example .env
```

Create an API key through [OpenRouter](https://openrouter.ai/docs/quickstart), then open `.env` and fill in:

```dotenv
OPENROUTER_API_KEY=your_openrouter_api_key
```

The `analysis` extra installs numpy, scipy, scikit-learn and matplotlib for
offline analyses, arena v3 and figure generation. Tests that read images require
the IU files under `data/raw/iu_xray`; no images are needed for the offline
headline-table check.

Keep the other settings from `.env.example` for your first CLI run. Check that the
application detects the key without making a model request:

```bash
uv run radarena doctor
```

### 2. Download and prepare the X-ray dataset

Raw images and CSVs are downloaded separately; they are not committed to Git. From the
repository root:

```bash
bash scripts/download_dataset.sh
```

The script saves the ZIP under `data/downloads/` with `curl`, extracts it
to `data/raw/iu_xray/`, and checks the CSV hashes and image inventory. It preserves
existing extracted files and checks that the referenced image filenames exist.

A curl range request returned HTTP 206 with the expected ZIP signature. A full fresh
download and extraction has not been verified. If the script fails, download the ZIP
from [Kaggle](https://www.kaggle.com/datasets/raddar/chest-xrays-indiana-university), save it as `data/downloads/iu_xray.zip`, and rerun the script. Kaggle may
require sign-in. See the [full dataset guide](data/README.md) for manual commands and expected contents.

```bash
uv run radarena prepare --format iu-csv \
  --reports data/raw/iu_xray/indiana_reports.csv \
  --projections data/raw/iu_xray/indiana_projections.csv \
  --images data/raw/iu_xray/images
```

This creates `data/processed/studies.jsonl`. The loader supports flat `images/*.png` files and
the upstream `images/images_normalized/*.png` layout. It resolves historical paths against this
checkout and leaves saved records intact. For an existing local dataset, run
`python3 scripts/verify_dataset.py` first; no download is needed.

### 3. Open the UI and start a run

```bash
uv run radarena viewer
```

Open [Live Arena](http://127.0.0.1:8765/#page=live). Choose 1 study, set a spending cap (start with $0.50), and
click **Start live run**. The UI runs Red, Blue, controls, and the reviewer panel, and
displays requests, image evidence, judgments, costs, and optional memory updates as
stages finish. Missing setup requirements appear in the launch panel.

![Live Arena setup showing the reviewer panel, spending cap, and Start live run button](docs/images/live-arena.png)

Live Arena has a built-in Gemini contestant configuration and reviewer panel. Terminal
demos use the CLI model settings in `.env`. Both use your OpenRouter key and
spend provider credits when you start a new run. Starting the server or replaying saved
runs makes no model calls. See [model configuration and budgets](docs/MODELS_AND_BUDGET.md) for the local request guards and
provider spending limits.

Keep the viewer terminal running; press **Ctrl+C** to stop the server. Use
`uv run radarena viewer --port 8766` if the default port is occupied.

### Or start an episode from the terminal

After steps 1 and 2, run this in another terminal while the viewer is open:

```bash
uv run radarena demo --error-type presence_absence \
  --knowledge-file knowledge/reporting_v1.json \
  --max-cost .50 --output runs/quickstart.json
```

This makes paid Red/Blue calls and saves the episode for the **Historical runs** tab at
**[the viewer](http://127.0.0.1:8765)**. Select `quickstart` to inspect it. Red can abstain when
the selected study does not support the requested edit; choose another
`--study-id` or `--error-type` in that case. Add `--control` to verify
the unchanged source report instead. The CLI demo runs Red/Blue; use Live Arena for a
run with the reviewer panel and optional memory updates.

To explore without data or API calls:

```bash
python3 scripts/reproduce_results.py  # Recompute saved experiment metrics
uv run pytest                       # Offline software checks
```

You can replay the included historical runs without an API key once the images are
downloaded. New model calls require your own key.

## The system

```mermaid
flowchart LR
    S[Source report and X-rays] --> R[Red: generate report changes]
    R --> C[Candidate report]
    C --> B[Blue: plan checks and inspect images]
    B --> V[Structured verdict and evidence]
    S --> J[Model reviewers]
    C --> J
    V --> J
    J --> M[Training feedback and separate strategy memories]
    M --> R
    M --> B
```

Blue receives the candidate and its own memory. The controller withholds the original
report, Red's private edit log, and Red's memory. Image tools receive only focused
questions and images. Python code constructs each role's inputs within one trusted
process; the roles do not have OS-level isolation.

The implementation includes:

- Typed agent outputs, limited image inspections, and checks
  that cited sentence and evidence identifiers actually exist.
- Frozen attack/control pairs, three baseline methods,
  paired study-level comparisons, and explicit abstention/failure accounting.
- Separate versioned Red/Blue memories, with a newer
  conflict-review and measured-promotion policy implemented for further evaluation.
- Request/response traces, cost ledgers, resumable research
  runners, and a local viewer for replaying evidence, reviews, and memory updates.

## Reproducing experiment results

This section maps saved experiment results to their code, commands, configs, outputs,
analysis summaries and costs. Manuscript files are not included; figure assets and
plotting scripts remain in `paper/figs/`. Results can be checked at three levels:

1. **Offline recomputation** from saved outputs: no key, no GPU, no images. Start with
   `uv run python scripts/quickstart.py --offline`, which recomputes the eval v4 and data-selection tables and
   compares them with the saved reports. Other per-result offline commands are in the last column below.
2. **A small paid rerun** of the main evaluation through OpenRouter:
   `uv run python scripts/quickstart.py` (one case, capped at $0.50). For the whole eval v4 bank, run
   `uv run python scripts/quickstart.py --full --cap 3` (68 cases, 272 calls, about $1.5). It compares every
   headline metric with the saved report's 95% CI.
3. **The full rerun**: the commands below. They cost real money: OpenRouter credits for API runs, Modal GPU time
   for the open-weight model runs.

Paths are relative to the repository root. Commands are copied from the run `MANIFEST.md` files, script
docstrings and reports. **UNCONFIRMED** marks a command that was reconstructed from the code, not copied from a
recorded invocation. Costs are the audited ledger totals (OpenRouter) or the Modal billing figures recorded at
the time.

### Prerequisites for the GPU experiments (Modal)

- Install nothing extra. Every Modal command runs as `uv run --with modal==1.7.0 modal run …`. A system-wide
  `modal` may be broken by a click/typer version clash (see `docs/final/CODE_MAP.md` §4).
- Run `modal token new` once. Modal bills your own account.
- Gated Hugging Face checkpoints (MedGemma, ReXGradient data) are read from a Modal secret holding `HF_TOKEN`.
  The workers default to a secret named `radarena-huggingface`. These runs used
  `RADARENA_HF_SECRET=huggingface-secret`. Create a Modal secret with that name holding
  `HF_TOKEN`. Do not put the token on the command line.
- Model weights, adapters and raw GPU outputs stayed on Modal volumes (`radarena-*`). They are **not** in this
  repository. The repository holds compact predictions, summaries and analysis outputs.
- Some producers hard-code the original machine's checkout path or live under the retained `runs/_scratch/` directory.
  These are noted per row. Run them from the folder named in the row, and edit the `cd` line of the `queue*.sh`
  files.

### Experiment reproduction map

<details>
<summary>Expand all experiment commands, configurations, outputs and recorded costs</summary>

| Experiment | Script(s) | Exact command | Config | Output folder | Report | Approx. cost / hardware | Offline check (no model calls) |
|---|---|---|---|---|---|---|---|
| **Eval v4 baselines** (text-only, Gemini default, Gemini detail=original, GPT-6.1 Terra; true images) | `scripts/run_eval_v4.py`, `scripts/analyze_heldout_eval.py`; bank from `scripts/build_eval_v4.py` | `uv run --frozen python scripts/run_eval_v4.py run --config configs/eval_v4_baselines.json --arms text_only,gemini_default,gemini_original,gpt_terra --output runs/eval-v4-baselines-<date> --global-cap 7.5 --execute` (UNCONFIRMED: flags exist, invocation reconstructed) | `configs/eval_v4_baselines.json`, `configs/eval_v4.json` (sha256 `51c84ee0…`), `data/processed/eval_v4_bank.jsonl` | `runs/eval-v4-baselines-2026-12-06` | `reports/eval_v4_baselines.{md,json}`, `docs/final/EVAL_V4.md` | OpenRouter **$6.49** total ledger, including smoke and Terra preflight. Per arm: text_only $0.30, gemini_default $1.61, gemini_original $2.07, gpt_terra $2.16. Bank build $1.31 | `uv run python scripts/quickstart.py --offline` (recomputes from `runs/eval-v4-r5-2026-12-06/combined`, the snapshot the report used) |
| **Decoy test / image dependence; blank image** | same runner (`@decoy`, `@blank` conditions) | included in the baseline run above | same | same | `reports/eval_v4_baselines.md` "Decoy" and "Blank" | included above | same as above. Single case: `uv run python scripts/quickstart.py` |
| S1c image swap (S5 inspector) | `scripts/run_s1c_image_swap.py` | see script docstring | — | `runs/s1c-image-swap-2026-12-06` | `reports/s1c_image_swap.{md,json}` | OpenRouter $0.39–$0.63 (ledger and report disagree) | `uv run --frozen python scripts/run_s1c_image_swap.py --analyze-only` |
| **Co-evolution R5** (arena_only / arena_gym / gym_only lineages) | `scripts/run_r5.py`, `src/radarena/r5*.py`, `scripts/report_r5.py` | per lineage: `uv run --frozen python scripts/run_r5.py run --lineage arena_only --output runs/r5-coevolution-2026-12-06/full_v3/arena_only --api-cap 2.7` (docstring template; the exact full_v3 flags are UNCONFIRMED) | `configs/r5_coevolution.json` | `runs/r5-coevolution-2026-12-06/full_v3/` | `reports/r5_coevolution.{md,json}` | OpenRouter ~$8.70 (report), or $11.75 including discarded pilots (ledger). Models: Gemini 3 Flash, GPT-6.1 Terra | `uv run --frozen python scripts/report_r5.py --runs <full_v3 lineage dirs> --smoke <smoke dirs> --out <new dir>` |
| R5 checkpoints on eval v4 | `scripts/run_eval_v4.py` | `uv run --frozen python scripts/run_eval_v4.py run --output runs/eval-v4-r5-<date> --r5-lineages arena_only,arena_gym,gym_only --arm-cap 0.8 --global-cap 4 --compare-with runs/eval-v4-baselines-2026-12-06 --execute` (`gemini_original_k4` comes from `--config configs/eval_v4_baselines.json --arms gemini_original_k4`; caps from the report, invocation UNCONFIRMED) | R5 `c_last.json` checkpoints | `runs/eval-v4-r5-2026-12-06` (+ `combined/`) | `reports/eval_v4_baselines.md` "R5 arms" | OpenRouter $2.45 | `uv run --frozen python scripts/run_eval_v4.py analyze --output runs/eval-v4-r5-2026-12-06 --compare-with runs/eval-v4-baselines-2026-12-06` (**overwrites `combined/`**: copy it first, or use `quickstart.py --offline`) |
| **R5v2** (open-weight co-evolution on Modal) | `scripts/r5v2_modal.py`, `scripts/r5v2_orchestrate_modal.py`, `scripts/run_r5v2.py`, `scripts/r5v2_eval_v4.py`, `scripts/r5v2_report.py` | `uv run --with modal==1.7.0 modal run scripts/r5v2_orchestrate_modal.py --jobs runs/r5v2-2026-12-06/jobs/main.json` (then `eval_D.json`, `final_report.json`, …; see MANIFEST) | `configs/r5v2.json` | `runs/r5v2-2026-12-06/export/` (full tree on Modal volume `radarena-r5v2-runs`) | `reports/r5v2.{md,json}` | Modal ~$51–52.5. Qwen3.8-27B vLLM on A100-80GB (H100 early); Qwen3-4B and CheXOne on L4 | The numbers are in `runs/r5v2-2026-12-06/export/eval_v4_combined/summary.json`. `r5v2_report.py` needs the Modal volume (not reproducible from local files) |
| **Arena v3** (procedural Red, MAP-Elites, league) | `scripts/run_arena_v3.py`, `src/radarena/arena_v3/`, `scripts/arena_v3_modal_scorer.py`, `scripts/arena_v3_visibility_modal.py` | `uv run python scripts/run_arena_v3.py --config configs/arena_v3.json --rounds 3 --cap 2.0`, then `uv run python scripts/run_arena_v3.py --out runs/arena-v3/league/integration --evidence --report-md reports/arena_v3_tables.md` | `configs/arena_v3.json`, `configs/arena_v3_splits.json` | `runs/arena-v3/` | `reports/arena_v3_spike.md`, `reports/arena_v3_visibility.md` | Modal $1.20 (A100-80GB scorer + CPU Red); visibility ~$0.6 CPU | `uv run python scripts/run_arena_v3.py --out runs/arena-v3 --league-only` |
| **Adaptive (adversarial) LoRA co-evolution** | `scripts/advlora_build_data.py`, `scripts/advlora_modal.py`, `scripts/advlora_analyze.py` | `uv run --with modal==1.7.0 modal run --detach scripts/advlora_modal.py::arm --spec configs/advlora_<arm>.json` for `<arm>` in `adaptive_base, fixed_base, adaptive_w3, fixed_w3`; then `… scripts/advlora_modal.py::score --spec configs/advlora_score_final.json`; then `… scripts/advlora_modal.py::analyze` | `configs/advlora_*.json` | `runs/adv-lora-2026-12-06` | `reports/adversarial_lora_coevolution.{md,json}` | Modal ~$14 (A100-40GB; L40S for adaptive_w3) | `uv run python scripts/advlora_analyze.py --arms adaptive_base,fixed_base,adaptive_w3,fixed_w3` (reads `out/`; completeness UNCONFIRMED) |
| Adversary vs teacher (Parts 1–3) | `runs/data-selection-2026-12-06/work/{part1,part2,agg_arm,select_p3,part3_v5,part3_analyze}.py`, `work/teacher_lora_modal.py` | from `runs/data-selection-2026-12-06/work/`: `uv run --with modal==1.7.0 modal run --detach teacher_lora_modal.py::job --spec spec_teacher.json` (and the other `spec_*.json`; see `runs/adversary-vs-teacher-2026-12-06/MANIFEST.md`) | `work/spec_*.json` | `runs/adversary-vs-teacher-2026-12-06` | `reports/adversary_vs_teacher.{md,json}` | Modal ~$8.2 (A100-80GB + CPU) | from the repository root: `uv run python runs/data-selection-2026-12-06/work/part2.py` (and the other part scripts; they read `runs/_scratch/adversary-vs-teacher`, a link to that `work/` folder) |
| **Data selection, 24 LoRA runs** (visible / random / matched / adversary / teacher / abstain / base) | `work/teacher_lora_modal.py` (copy of `scripts/lora_modal.py`), `work/rep/{queue*.sh,rep_analyze.py,make_report.py}` | one H100 job per run, from `runs/data-selection-2026-12-06/work/`: `uv run --with modal==1.7.0 modal run --detach teacher_lora_modal.py::job --spec rep/spec_<arm>_s<k>.json` (`rep/queue.sh` loops over runs; edit its `cd` line) | `work/rep/spec_<arm>_s<k>.json` (r16, see specs for lr/epochs: the MANIFEST's "lr 3e-4, 1 epoch" conflicts with them) | `runs/data-selection-2026-12-06/work/rep/rows/` | `reports/data_selection.{md,json}`, figure `paper/figs/fig_data_selection.py` | Modal **$25.3** (H100): replication $17.63 + extra seeds $7.68 | `uv run python scripts/quickstart.py --offline` (runs `rep_analyze.py` into `runs/quickstart/offline/`; `make_report.py` overwrites the report) |
| LoRA Blue (W3) | `scripts/lora_build_data.py`, `scripts/lora_modal.py`, `scripts/lora_select.py`, `scripts/lora_analyze.py`, `scripts/lora_eval_v4_items.py` | `uv run --with modal==1.7.0 modal run --detach scripts/lora_modal.py::job --spec configs/lora_blue_m2.json` (other stages in `runs/lora-blue-2026-12-06/MANIFEST.md`) | `configs/lora_blue*.json` | `runs/lora-blue-2026-12-06` | `reports/lora_blue.{md,json}` | Modal $15.75 (H100 train, A100-80GB eval) | `uv run python scripts/lora_analyze.py --rows runs/lora-blue-2026-12-06/out/final/eval_base_eval_v4.jsonl --rows runs/lora-blue-2026-12-06/out/final/eval_lora_eval_v4.jsonl` |
| **LoRA laterality** (flip-and-swap augmentation) | `scripts/lat_build_data.py`, `scripts/lat_modal.py`, `scripts/lat_analyze.py` | `uv run --with modal==1.7.0 modal run --detach scripts/lat_modal.py::job --spec configs/lora_lat_a.json` (and `lora_lat_b.json`); then `uv run --with modal==1.7.0 modal run scripts/lat_modal.py::latan --spec runs/lora-laterality-2026-12-06/an_graded.json --save runs/lora-laterality-2026-12-06/graded.json` | `configs/lora_lat_{a,b}.json` | `runs/lora-laterality-2026-12-06` | `reports/lora_laterality.{md,json}` | Modal $8.89 (H100/H200) | Saved `graded.json` and `summary.json`. The analysis reads rows on Modal volumes (not local) |
| **MedGemma 2 LoRA** | `scripts/mg2lora_probe.py`, `scripts/mg2lora_modal.py`, `scripts/mg2lora_analyze.py` | `RADARENA_HF_SECRET=huggingface-secret uv run --with modal==1.7.0 modal run --detach scripts/mg2lora_modal.py::job --spec configs/mg2lora_main.json` (and `configs/mg2lora_full_spec.json`); analysis `uv run --with modal==1.7.0 modal run scripts/mg2lora_analyze.py --spec runs/medgemma2-lora-2026-12-06/an_main.json --local-out <dir>` | `configs/mg2lora*.json` | `runs/medgemma2-lora-2026-12-06` | `reports/medgemma2_lora.{md,json}` | Modal ~$6.3 + ~$6.4 (A100-80GB); gated HF checkpoint | Saved `out/analysis_*.json`, `summary.json`. The analyzer is Modal-only |
| MedGemma 27B probe | `runs/_scratch/sf-p10-medgemma27b-20261206/` (retained scratch inputs) | UNCONFIRMED (scripts `mg27_modal.py`, `p10*_jobs.py` in that folder) | — | scratch only | `reports/medgemma27b.md` | Modal ~$5.95 (H100) | `p10*_analyze.py` in `runs/_scratch/sf-p10-medgemma27b-20261206/` (UNCONFIRMED) |
| **ReXGradient-160K transfer** (v1 and v2 banks) | `scripts/rexgradient_modal.py`, `scripts/rexgradient_bank_modal.py`, `src/radarena/rexgradient.py`, `scripts/rexgradient_report.py` | `RADARENA_HF_SECRET=huggingface-secret uv run --with modal==1.7.0 modal run scripts/rexgradient_bank_modal.py::<stage>` for stages `cands, admit, diag, checklp, chexlp, freeze, baselines, results, export` (v1). v2: `BANK_VERSION=v2` with `cands, admit2, freeze, baselines, results, export, overlap` (see both MANIFESTs) | `runs/rexgradient{,-v2}-2026-12-06/config_and_prompts.json` | `runs/rexgradient-2026-12-06`, `runs/rexgradient-v2-2026-12-06` | `reports/rexgradient_baselines.{md,json}` | Modal ~$3.6 (v1) + ~$7.3 (v2). Qwen3.8-27B, Qwen2.5-VL-32B, MedGemma 27B on A100-80GB/H100; CheXOne on L4/A10G | `python3 scripts/rexgradient_report.py` (reads only the saved `stages.jsonl`) |
| **Sentence scan** (Figure 4) | `scripts/scan_build_items.py`, `scripts/scan_modal.py`, `scripts/scan_analyze.py`, `scripts/scan_compact.py`, `scripts/fig_sentence_scan.py` | `uv run --with modal==1.7.0 modal run --detach scripts/scan_modal.py::scan --models base,m2 --tag main`; `… ::scan --models base,m2 --tag decoy --sets ev4d,ev5d`; addendum `… ::scan --models lat_a,lat_b --tag lat`; `… ::analyze --tags main,decoy,lat` | — | `runs/sentence-scan-2026-12-06` | `reports/sentence_scan.{md,json}` | Modal ~$0.70 + $0.43 (L40S) | `uv run --with matplotlib python scripts/fig_sentence_scan.py` (figure from saved analysis). Raw scan rows are on the Modal volume |
| **Failure gallery** (Appendix D) | `scripts/build_failure_gallery.py`, `scripts/failure_gallery_raddino_check.py` | `uv run python scripts/build_failure_gallery.py` (`--no-render` skips thumbnails, which otherwise need `data/raw/iu_xray/images`) | — | `runs/failure-gallery/` | `docs/final/FAILURE_GALLERY.md` | $0 (offline) | same command. RAD-DINO check: `uv run --frozen --with scikit-learn python scripts/failure_gallery_raddino_check.py` (needs the RAD-DINO embedding cache `runs/_scratch/sf-p12-raddino-20261206/emb`, which is not in the repository; rebuild it with `embed_modal.py` in that folder) |
| Eval v5 and power analysis | `scripts/build_eval_v5.py`, `scripts/run_eval_v5.py`, `scripts/eval_v5_lora_items.py`, `runs/eval-v5-score-2026-12-06/{power,analyze_v5}.py` | see `runs/eval-v5-score-2026-12-06/MANIFEST.md` | `configs/eval_v5.json` | `runs/eval-v5-{build,r5,score}-2026-12-06` | `reports/eval_power.{md,json}`, `docs/final/EVAL_V5.md` | OpenRouter $1.89 + Modal ≤$1.1 (H100) | from the repository root: `uv run python runs/eval-v5-score-2026-12-06/power.py <out>.json && uv run python runs/eval-v5-score-2026-12-06/analyze_v5.py <out2>.json` (both read paths relative to the root) |
| S5 held-out evaluation | `scripts/run_heldout_eval.py`, `scripts/analyze_heldout_eval.py` | see `docs/final/EXPERIMENT_LEDGER.md` | `configs/s5_heldout_eval*.json` | `runs/s5-heldout-eval-2026-12-06{,-memory}` | `reports/s5_heldout_eval.md` | OpenRouter $1.77 | `uv run --frozen python scripts/analyze_heldout_eval.py --run runs/s5-heldout-eval-2026-12-06-memory --output-json <f> --output-md <f>` |
| Per-sentence verification (Table 4) | `runs/per-sentence-2026-12-06/{build_jobs,hypb_modal,analyze}.py` | see that folder's MANIFEST | — | `runs/per-sentence-2026-12-06` | `reports/per_sentence_verification.md` | Modal $2.90 (A100) | `uv run --frozen python runs/per-sentence-2026-12-06/analyze.py rows.jsonl` |
| Attention vs perception (A/B probe) | `runs/ab-probe-2026-12-06/{build_jobs,ab_modal,analyze_modal}.py` | see that folder's MANIFEST | — | `runs/ab-probe-2026-12-06` | `reports/ab_attention_vs_perception.md` | Modal $0.85 (A100) | Modal CPU only (`analyze_modal.py`) |
| Abstention | `runs/abstention-2026-12-06/abstention_modal.py` | `uv run --with modal==1.7.0 modal run runs/abstention-2026-12-06/abstention_modal.py` | — | `runs/abstention-2026-12-06` | `reports/abstention.md` | Modal <$0.05 (CPU) | same (Modal CPU) |
| Forced thinking, clinical history, Qwen thinking prompts | `runs/_scratch/{forced-thinking-2026-12-06,clinical-history-20261206,modal-thinking-2026-12-06}/` (retained scratch inputs) | UNCONFIRMED | — | scratch only | `reports/forced_thinking.md`, `reports/clinical_history.md`, `reports/modal_thinking_prompts.md` | OpenRouter $2.56; Modal $4.84 (A100); UNCONFIRMED | Saved results only: `runs/_scratch/{forced-thinking-2026-12-06,clinical-history-20261206}/results.json` and `runs/_scratch/modal-thinking-2026-12-06/` |


</details>

### Data and licences

- **IU chest X-rays** (Kaggle export by raddar, CC BY-NC-ND 4.0; see `data/LICENSE.md`). Download it yourself.
  `bash scripts/download_dataset.sh` fetches the full ~14 GB ZIP. Unauthenticated Kaggle downloads returned
  HTTP 404 on 2026-12-06, so you may need to sign in and download the ZIP from the dataset page. For the quick
  start, `scripts/fetch_iu_subset.py` installs and hash-checks only the files a case needs: 4 PNGs plus 2 CSVs,
  about 8 MB. All 68 eval v4 cases take about 280 MB.
- **ReXGradient-160K** (`rajpurkarlab/ReXGradient-160K` on Hugging Face) is gated. The terms require
  non-commercial research use and no redistribution, so each user needs their own access. This repository
  stores **no ReXGradient images, report text or raw identifiers**: only hashed item IDs (`rx-…`), per-item
  scores and stage summaries. To rerun, request access on the dataset's Hugging Face page, accept its terms,
  and put your HF token in the Modal secret named above.
- Gated model checkpoints (MedGemma) need their own Hugging Face licence acceptance.

## Historical online experiment (November 2026)

The November online experiment used 20 studies, 39 images, 20 unchanged controls, and 40 accepted
model reviews, with three memory updates per role. Its final five studies compared
starting and learned Blue memories on identical saved candidates.

| Final matched probe | Starting memory | Learned memory |
| --- | ---: | ---: |
| Consensus-valid attacks flagged | 3/3 | 3/3 |
| Unchanged controls flagged | 2/5 | 1/5 |
| Conditional report-detection F1 | 0.750 | 0.857 |

Learned memory produced one fewer control flag. This small probe does not establish
general improvement or clinical accuracy. The F1 calculation excludes disputed attacks
and relies on model-reviewer consensus. The historical run used an earlier memory policy
and two reviewers; Live Arena and the gated research runner now use different protocols.

Recompute these numbers with Python's standard library, without data, credentials, or
model calls:

```bash
python3 scripts/reproduce_results.py
```

The script calculates metrics from the text-free saved decisions in [`reports/online_experiment_results.json`](reports/online_experiment_results.json).
It recomputes metrics from saved outputs without rerunning model predictions. See the
[experiment protocol](docs/OPEN_ONLINE_20.md) and [reproducibility guide](docs/REPRODUCIBILITY.md) for methods and limitations.

## Explore the repository

| Path | Contents |
| --- | --- |
| [`src/radarena/`](src/radarena/) | Agent signatures, orchestration, evaluation, memory, and viewer |
| [`tests/`](tests/) | Offline tests for behavior, boundaries, accounting, and interfaces |
| [`scripts/`](scripts/README.md) | Result reproduction, analysis, and research experiment entry points |
| [`configs/`](configs/) | Budget planning, ablations, and private calibration references |
| [`reports/`](reports/README.md) | Selected result summaries and text-free metric inputs |
| [`data/`](data/README.md) | Download guide, attribution, frozen benchmarks, and review records |
| [`runs/`](runs/README.md) | Saved experiments, prompts, outputs, reviews, checkpoints, and source snapshots |
| [`handbooks/`](handbooks/) | Role-routed reference handbook and source attribution |
| [`knowledge/`](knowledge/README.md) | Shared reporting reference pack; local books are excluded |
| [`docs/`](docs/README.md) | Architecture, experiment protocols, findings, and limitations |
| [`data/processed/`](data/processed/) | Processed study records, frozen banks and study splits |
| [`paper/figs/`](paper/figs/) | Figure assets, generators and shared plotting style |
| [`docs/final/EXPERIMENT_LEDGER.md`](docs/final/EXPERIMENT_LEDGER.md) | Experiment history |
| [`submission/`](submission/) | Repository URL and organized artifact links |
| [`docs/archive/`](docs/archive/README.md) | Superseded planning notes and migration records |

Start with the [architecture walkthrough](docs/architecture.md) for the code, the [experiment reproduction map](#experiment-reproduction-map) for saved results, or
the [experiment guide](docs/EXPERIMENT_GUIDE.md) for detailed commands.

## Figures and local data

The `paper/` directory contains only [figs/](paper/figs/): figure assets,
generation scripts and shared plotting style. Manuscripts, compiled reports,
bibliographies and LaTeX templates were removed at the author's request. Older
experiment records can refer to those historical manuscript paths.

For a small image subset, use `scripts/fetch_iu_subset.py`; for the full IU dataset,
use `bash scripts/download_dataset.sh`. Raw images under `data/raw/` and personal
credentials in `.env` are Git-ignored. Start new machines from `.env.example` and
use your own credentials for paid runs.

Arena v3 and the eval v5 builder can require the excluded RAD-DINO embedding
cache. Its rebuild entry point is
`runs/_scratch/sf-p12-raddino-20261206/embed_modal.py`. The portable
`runs/_scratch/adversary-vs-teacher` link points to the included
`runs/data-selection-2026-12-06/work` directory.

Keep experiment inputs and per-item outputs under `runs/_scratch/`: analyses and
figure scripts read them. The dependency environment, model caches and cached
model responses are separate from temporary Python/test caches.

Dataset attribution and distribution questions remain documented in
[data/LICENSE.md](data/LICENSE.md), [runs/README.md](runs/README.md), and the
dated research notes. Documentation cleanup does not resolve those questions or
publish files.

## Verification and known limitations

Local verification on December 12, 2026: the full suite passed with 546 passed,
3 skipped and no failures. The offline quickstart had zero differing rows for
eval v4 and data selection (500 bootstrap resamples). Use `uv run pytest` to
rerun the software suite.

The admission unit test uses a synthetic image-check fixture; real image
admission still requires the excluded RAD-DINO embedding cache. The vision
preflight registry covers the scanned inference sites through static inspection;
this does not establish live provider behavior. CI also runs the offline
quickstart with the locked analysis dependencies.

Superseded readiness checklists, README proposals and machine-specific cleanup
plans are indexed in [the archive](docs/archive/README.md). They are historical
records rather than current operational instructions.

## Demo and MedGemma 2 pilot

The [demo script](docs/final/DEMO_SCRIPT.md) describes the system and saved results.
Figures and generation scripts are in [paper/figs/](paper/figs/).

The optional [MedGemma 2 on Modal guide](docs/final/MEDGEMMA2_MODAL.md) describes a
Blue-only image-tool experiment. Preview its fixed development attack/control pair
without making model calls:

```bash
uv run python scripts/pilot_medgemma2.py --output runs/medgemma2-preflight
```

Fresh inference requires your own OpenRouter key, Modal account, and authorized
Hugging Face checkpoint token. One development attack/control pilot completed on L4: the medical-tool condition flagged both the edited report and its unchanged control. This does not establish improved accuracy. OpenRouter and Modal charges are accounted separately.

## References and acknowledgments

The optional radiology handbook includes selected summaries with page citations from
Kenneth C. Eze, _Radiology for Medical Students_, Mindex Publishing Co. Ltd., 2012, ISBN
978-978-8448-41-9. The supplied background library also includes J. S. Benseler,
[_The Radiology Handbook: A Pocket Guide to Medical Imaging_](https://www.ohioswallow.com/9780821417089/the-radiology-handbook/), Ohio University Press, 2006, ISBN 978-0-8214-1708-9.

See [reference provenance and usage](knowledge/README.md) for the distinction between the page-mapped Eze summaries and the
Benseler background reference. Full textbooks are not redistributed or sent wholesale to
agents. Reference notes are separate from case evidence and learned strategy memory.

The IU chest X-ray collection is credited to Demner-Fushman et al. (2016),
[_Preparing a collection of radiology examinations for distribution and retrieval_](https://doi.org/10.1093/jamia/ocv080), with the CSV/PNG export provided by raddar on Kaggle.
Dataset-specific attribution and CC BY-NC-ND 4.0 terms are recorded in
[data/LICENSE.md](data/LICENSE.md).

Public-release details and the local artifact policy are documented in
[the publishing guide](docs/publishing.md).

## License

RadArena's original code and documentation are licensed under the [MIT License](LICENSE).
Third-party datasets, dataset-derived content, reference books, and dependencies retain
their respective terms. See [the dataset notice](data/LICENSE.md) and [reference provenance](knowledge/README.md) for attribution
and usage details.
