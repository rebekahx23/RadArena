> Archived historical planning document. Its dates, job states, proposed work and
> machine-specific instructions describe an earlier project state; use the root
> README for current setup, navigation and experiment reproduction.

# Cleanup candidates

## Final hand-in audit (2026-12-06, ~18:40 PT)

This is a proposal only. Nothing was deleted, moved or renamed, and none of the commands below were run.
Sizes come from `du -sh` at about 18:30 PT. The older Dec 5 audit (git and LFS cache, foreign paths, secrets
scan) is kept unchanged further down. Its 13G `.git/lfs/objects` item is gone already: `.git` is now 37M.

**Disk:** `/System/Volumes/Data` has 460Gi, 389Gi used, **16–17Gi free (96%)**. At this level iCloud is
evicting project files (LEARNINGS 3x).

**Jobs still running (checked with `ps`, 18:30 PT). Do not clear any cache yet.**
- `modal run --detach scripts/mg2lora_modal.py::job --spec configs/mg2lora_full_spec.json`, started 17:33.
- Two `modal run scripts/r5v2_modal.py ...` clients, started 11:46 and 12:16. `reports/r5v2.md` says no
  r5v2 app is running on Modal, so these are probably stale local clients. Check with
  `uv run --with modal==1.7.0 modal app list` before you kill them.
- All three clients run the `modal` binary from `~/.cache/uv/archive-v0/...`. Deleting the uv cache now
  would break them.

**iCloud caveat.** The project sits in `~/Documents`, which iCloud syncs. Deleting a file here also deletes
it from iCloud. A file iCloud has already evicted frees almost no local space, so the real gain can be less
than `du` shows. Moving items to `~/.Trash` first keeps the deletion reversible.

### Summary

| Tier | What | Reclaimable |
|---|---|---:|
| A | Local image copies and caches that can be rebuilt from `data/raw/iu_xray` or are already on a Modal volume; smoke dirs; `__pycache__` | **≈ 1.3G** |
| B | Copies that are on Modal (verify the volume first) and large per-seed search dumps (compress them instead of deleting) | **≈ 1.26G** (≈ 0.7–1.1G if B2 is compressed rather than deleted) |
| C | Machine caches: `~/.cache/uv`, project `.cache/uv`, `.venv`, pip. **Only after every job above has finished** | **≈ 4.9G** |
| | **Total** | **≈ 7.4G** (plus an optional 0.45G for the RadGraph model cache) |

**Five biggest items:**
1. `data/raw/iu_xray` 13G: **KEEP**. It is the source for every image cache, and the demo and paper use two of its films.
2. `~/.cache/uv` 3.6G: tier C.
3. `runs/_scratch/sf-p12-raddino-20261206/emb` 831M: **KEEP**. Code still reads it.
4. Project `.cache/uv` 778M: tier C.
5. `runs/lora-blue-2026-12-06/img` 576M: tier A.

Next in size: `runs/arena-v3/scores/img` 486M (B), `.venv` 459M (C), `runs/arena-v3/red/proxy_vis` 424M (B).

### Tier A: low risk

| Path | Size | What it is | Why it is safe (the evidence kept elsewhere) | Risk |
|---|---:|---|---|---|
| `runs/lora-blue-2026-12-06/img/` | 576M | Resized PNG copies (3,459) for W3 LoRA | MANIFEST: "the same images are on the data volume" `radarena-w3-lora-data:/img`. The predictions, summary and MANIFEST stay | Low |
| `runs/adv-lora-2026-12-06/img/` | 265M | Resized PNGs for adversarial LoRA | The MANIFEST lists it for cleanup; the images are on `radarena-advlora-data` | Low |
| `runs/adv-lora-2026-12-06/w3_adapter/`, `out/` | 12K + 1.8M | A copy of W3's adapter config, and early raw-row pulls | The MANIFEST lists both for cleanup. The adapter is on `radarena-w3-lora-out`. The final predictions are in `predictions/` | Low |
| `runs/eval-v5-score-2026-12-06/lora/img/` | 33M | Eval v5 images, resized for LoRA | Its MANIFEST says these are also on `radarena-w3-lora-data` | Low |
| `runs/eval-v5-build-2026-12-06/img_cache/` | 12M | JPEG cache from admission | Can be rebuilt from `data/raw`. The bank (`admission.jsonl`, `candidates.jsonl`, sha256 values in docs/final/EVAL_V5.md) stays | Low |
| `runs/eval-v4-build-2026-12-06/img_cache/` | 8.4M | JPEG cache from admission | As above (docs/final/EVAL_V4.md) | Low |
| Image caches under `runs/_scratch/*` (only the `img_cache/`, `img/` and `r5*_img_cache/` dirs) | ≈ 394M | Resized films cached by probes: sf-p10 119M, sf-p11 92M, modal-thinking `img` 91M, vision-preflight 30M, sf_lib 27M, r5_img_cache 18M, blue-gym ×4 16M, and smaller ones | Pure caches. `r5_runner.py`, `vision_preflight.py` and the others rebuild them from `data/raw`. **Delete only these subfolders, never the whole `_scratch` (see KEEP)** | Low |
| `runs/r5-coevolution-2026-12-06/smoke*`, plus their logs | 11M | R5 smoke runs | `reports/r5_coevolution.md` cites `full_v3` and the main arms, not the smoke runs | Low |
| `__pycache__/` (6 dirs), `.pytest_cache/` | 2.2M + 56K | Bytecode | Rebuilt automatically | None |

### Tier B: medium risk (check the Modal volume or compress first)

| Path | Size | What it is | Evidence kept / check first | Risk |
|---|---:|---|---|---|
| B1 `runs/arena-v3/scores/img/` | 486M | 1152-px true and blank PNGs for the arena v3 scorer | They are on the volume `radarena-arena-v3-images` (`reports/arena_v3_spike.md`). Check with `modal volume ls radarena-arena-v3-images` first. `scripts/build_eval_v5.py` treats `runs/arena-v3/scores` as a feature-cache bucket. The scored `*.jsonl` files stay | Medium |
| B2 `runs/arena-v3/red/proxy/` and `proxy_vis/` | 354M + 424M | Per-seed MAP-Elites and random-search populations (`seed*/scored.jsonl`, `elites.jsonl`), produced on Modal CPU by `scripts/arena_v3_red_cpu_modal.py` | `aggregate.json` and `per_seed.json` hold the cited numbers. It is not certain the volume `radarena-arena-v3-red-data` has copies of the per-seed files. **Suggest `tar czf` instead of deleting** | Medium |

### Tier C: machine caches (only after all jobs have finished)

| Path | Size | Notes | Risk |
|---|---:|---|---|
| `~/.cache/uv` | 3.6G | Holds the `modal==1.7.0` environment that all three running clients use. **Not safe now.** Afterwards, `uv cache clean` rebuilds what it needs on the next `uv run` | Low after jobs finish |
| `<project>/.cache/uv` | 778M | The project-local uv cache | Low after jobs finish |
| `<project>/.venv` | 459M | Rebuilt with `uv sync` | Low (the next run needs a reinstall, which iCloud slows down) |
| `~/Library/Caches/pip` | 32M | pip cache | None |
| `<project>/.cache/radgraph` | 445M | The RadGraph model, used only by the Nov 4 RadGraph experiments | Medium. It has to be downloaded again to reproduce those experiments. Optional |
| HuggingFace cache | — | `~/.cache/huggingface` does not exist; the project's `.cache/huggingface` is 8K. Nothing has come back | — |

### Small items reviewed but not worth deleting
- **rows/raw dumps** (≈ 24M in total, plus `runs/arena-v3/scores/raw` 9.3M). The largest are
  `_scratch/modal-thinking-2026-12-06/rows_{A,B}.jsonl` (19M) and `_scratch/clinical-history-20261206/rows.jsonl` (2.5M).
  These are the **only per-item evidence** behind `summary.json` and `results.json` files that NUMBERS.md cites.
  KEEP them.
- **Logs:** all `*.log` under `runs/` add up to 8.7M; the largest are the r5v2 server logs at about 2M. Some
  record spend and trims (`runs/r5v2-2026-12-06/logs/spend_events.txt`). KEEP them.
- `runs/*/exemplar_cache` (about 3M in total). These are the R5 exemplar images; R5 reproducibility uses them. KEEP.

### KEEP: must not go on any delete list
- **Every path that `paper/NUMBERS.md` cites.** Grepped 18:30 PT. None of the cited files is on the lists above:
  - all `reports/*.{md,json}` it cites;
  - `runs/lora-laterality-2026-12-06/summary.json`, `runs/rexgradient-v2-2026-12-06/summary.json`;
  - `runs/r1-text-only-blue-2026-12-06/analysis/r1.md`;
  - `runs/r2-blind-checklist-2026-12-06/{comparison_vs_s5.md,image_dependence.json}`;
  - **three files under `runs/_scratch`:** `clinical-history-20261206/results.json`,
    `forced-thinking-2026-12-06/results.json` and `modal-thinking-2026-12-06/summary.json`.
- **`runs/_scratch` as a whole.** Do not delete the folder. Reports and the paper's code reference about 40
  paths inside it. The most important:
  - `adversary-vs-teacher/rep/` (15M): the 24-run data-selection evidence for the paper's Table 3
    (`reports/data_selection.md`), with item files, job logs, `make_report.py` and `build_extra.py`;
  - `sf_lib/`;
  - `sf-p10*`, `sf-p11*`, `sf-p12*` results;
  - `sf-p9-segtools-20261206/features.jsonl`, an input to arena v3 Red;
  - `vision-preflight-2026-12-06/*/rows.jsonl`.
- **`runs/_scratch/sf-p12-raddino-20261206/emb/` (831M):** RAD-DINO embeddings of 3,587 films. Read by
  `scripts/arena_v3_red_cpu_modal.py` (`DATA_DIRS`), `scripts/r5v2_raddino.py` and `scripts/build_eval_v5.py`.
  Rebuilding them would take a Modal GPU job.
- `runs/arena-v3/red/cache/` (32M): `film_features.npz` and `eligibility.json`, inputs to arena v3 Red.
- **Failure-gallery thumbnails** `runs/failure-gallery/img/*.jpg` (152K) and `index.html`. The deck and demo
  use them (docs/final/DEMO_ASSETS.md, FAILURE_GALLERY.md).
- **`data/raw/iu_xray/` (13G).** The demo shows `images/2088_IM-0719-2001.dcm.png` and
  `images/2488_IM-1015-1001.dcm.png`, and every tier-A cache is rebuilt from here.
- **ReXGradient hashed-ID files** in `runs/rexgradient-2026-12-06/` and `runs/rexgradient-v2-2026-12-06/`
  (`predictions_admission.jsonl`, `predictions_qwen38_blue.jsonl`, `stages.jsonl`, `summary.json`,
  `config_and_prompts.json`, MANIFEST). Item IDs are `rx-<12 hex>`. Needed for reproducibility.
- All MANIFEST.md, summary.json and predictions files, plus `failures.jsonl`.

### Proposed commands (grouped, NOT run)

```bash
cd "."
# 0. Preconditions
ps aux | grep -E 'modal (run|deploy)' | grep -v grep     # must print nothing before group C
uv run --with modal==1.7.0 modal app list                # no radarena apps running
df -h /System/Volumes/Data

# A. Low risk (move to Trash, so it can be undone; iCloud deletes the cloud copy too)
mv runs/lora-blue-2026-12-06/img                ~/.Trash/lora-blue-img
mv runs/adv-lora-2026-12-06/img                 ~/.Trash/adv-lora-img
mv runs/adv-lora-2026-12-06/w3_adapter          ~/.Trash/adv-lora-w3_adapter
mv runs/adv-lora-2026-12-06/out                 ~/.Trash/adv-lora-out
mv runs/eval-v5-score-2026-12-06/lora/img       ~/.Trash/eval-v5-score-lora-img
mv runs/eval-v5-build-2026-12-06/img_cache      ~/.Trash/eval-v5-build-img_cache
mv runs/eval-v4-build-2026-12-06/img_cache      ~/.Trash/eval-v4-build-img_cache
mkdir -p ~/.Trash/scratch-img-caches
find runs/_scratch -type d \( -name img_cache -o -name img -o -name 'r5*_img_cache' \) -prune -print   # review the list first
find runs/_scratch -type d \( -name img_cache -o -name img -o -name 'r5*_img_cache' \) -prune \
  -exec sh -c 'for d; do mv "$d" ~/.Trash/scratch-img-caches/"$(echo "$d" | tr / _)"; done' _ {} +
mkdir -p ~/.Trash/r5-smoke && mv runs/r5-coevolution-2026-12-06/smoke* ~/.Trash/r5-smoke/
find . -path ./.venv -prune -o -type d -name __pycache__ -prune -exec rm -rf {} +
rm -rf .pytest_cache

# B1. Only after checking the volume has the images
uv run --with modal==1.7.0 modal volume ls radarena-arena-v3-images | wc -l   # expect >= local PNG count
ls runs/arena-v3/scores/img | wc -l
mv runs/arena-v3/scores/img ~/.Trash/arena-v3-scores-img

# B2. Compress rather than delete (keeps the evidence, frees most of the space)
tar czf runs/arena-v3/red/proxy_seeds.tgz runs/arena-v3/red/proxy/*/*/seed* runs/arena-v3/red/proxy_vis/*/*/seed* \
  && tar tzf runs/arena-v3/red/proxy_seeds.tgz | wc -l
# then, after checking the archive:
# find runs/arena-v3/red/proxy runs/arena-v3/red/proxy_vis -type d -name 'seed*' -prune -exec rm -rf {} +

# C. Only after ps shows no modal/uv jobs
uv cache clean                               # ~/.cache/uv
UV_CACHE_DIR=.cache/uv uv cache clean        # project-local cache
rm -rf .venv                                 # rebuild later with: uv sync
pip cache purge 2>/dev/null || rm -rf ~/Library/Caches/pip
# optional: rm -rf .cache/radgraph           # re-downloaded when the Nov RadGraph runs are reproduced
```

## Run hygiene audit (runs dated 2026-12-06)

Rule (docs/final/RUN_HYGIENE.md, set 14:05 PT): each run keeps `MANIFEST.md`, `summary.json` and compact
`predictions.jsonl`. Runs that finished before 14:05 predate the rule. Their evidence is in other files, and
the experiment ledger and reports describe them. They still lack the standard files.

**Complete** (MANIFEST + summary + predictions): `ab-probe`, `adv-lora`, `adversary-vs-teacher`,
`eval-v5-score`, `lora-blue`, `lora-laterality`, `medgemma2-lora`, `per-sentence`, `rexgradient`,
`rexgradient-v2`, `sentence-scan` (all `-2026-12-06`).

**Gaps:**

| Run folder | MANIFEST | summary.json | predictions | What exists instead / suggested fix |
|---|---|---|---|---|
| `abstention-2026-12-06` | yes | yes | no `predictions.jsonl` | `confidence_rows.jsonl` holds the per-item rows. Fine; optionally note it in the MANIFEST |
| `r5v2-2026-12-06` | yes | **no top-level** | no top-level | `export/eval_v4_combined/summary.json` and `export/*` hold them, and `reports/r5v2.json` has the numbers. Add a top-level `summary.json` pointer |
| `eval-v4-baselines-2026-12-06` | **no** | **no** | yes | `config.json`, `config_history.jsonl`, `spend_summary.json`; numbers in `reports/eval_v4_baselines.json` (NUMBERS-cited). Needs a MANIFEST |
| `eval-v4-r5-2026-12-06` | **no** | **no** | yes | as above |
| `eval-v5-r5-2026-12-06` | **no** | **no** | yes | as above; scored inside `eval-v5-score` |
| `eval-v4-build-2026-12-06`, `eval-v5-build-2026-12-06` | **no** | `admission_summary.json` | n/a (bank builds) | Bank hashes are in docs/final/EVAL_V4.md and EVAL_V5.md. Needs a MANIFEST |
| `eval-v4-smoke-2026-12-06` | no | no | yes | Smoke; acceptable |
| `judge-v2-validation-2026-12-06` | **no** | **no** | **no** | `items*.jsonl`, `rows/`, `chair_plan.json`; numbers in `reports/judge_v2_validation.md`. Not cited in the paper |
| `r1-text-only-blue-2026-12-06` | no | yes | yes | `analysis/r1.md` (NUMBERS-cited). Needs a MANIFEST |
| `r2-blind-checklist-2026-12-06` | no | no | yes | `analysis.json`, `comparison_vs_s5.md` and `image_dependence.json` (NUMBERS-cited). Needs a MANIFEST |
| `r3-xrv-classifier-2026-12-06` | no | no | yes | `config.json`, `swap_dependence.json` |
| `r5-coevolution-2026-12-06` | **no** | **no** | **no** | Arms' traces, `planned_selection*.json`; numbers in `reports/r5_coevolution.md` (NUMBERS-cited). **Weakest evidence trail** |
| `s1b-inspector-qwen25vl32b`, `s1c-image-swap`, `s4-crossplay` | no | no | yes | `config.json` |
| `s3-lineages` and `-resume-01` | no | no | no | `config.json`, episodes, traces. `-resume-02` has a `summary.json` |
| `s3b-family-assigned` | no | yes | no | `config.json`, episodes |
| `s5-heldout-eval`, `-ergo`, `-memory` | no | yes | yes | `config.json` (NUMBERS cites `reports/s5_heldout_eval.md`) |
| `arena-v3/` (no date suffix, Dec 6) | **no** | no top-level | `league/integration/predictions` | `league/integration/` has MANIFEST, summary and predictions. Top level has `pools/manifest.json`. Add a top-level MANIFEST |
| `failure-gallery/` | no | `cause_counts.json` | `failures.jsonl` | Fine as an artifact |
| **`runs/data-selection-2026-12-06/work/rep/`** | **no** | `selection_summary.json` | per-arm item files and job logs | **The paper's Table 3 (24-run data selection) has its evidence under `_scratch` with no MANIFEST.** Suggest promoting it to `runs/data-selection-2026-12-06/` with a MANIFEST (needs your OK, since it is a move) |
| `runs/_scratch/{clinical-history-20261206, forced-thinking-2026-12-06, modal-thinking-2026-12-06}` | no | `results.json` / `summary.json` | `rows*.jsonl` | NUMBERS.md cites these. Add a MANIFEST or promote them out of `_scratch` |

## ReXGradient content check (18:30 PT)

- **No ReXGradient images:** no `.png`, `.jpg` or `.dcm` files under `runs/rexgradient*`, and no file or
  folder named `*rexgrad*` outside the expected code, report, plan and run dirs.
- **No study IDs:** `grep -E 'GRDN[A-Z0-9]{4,}'` (the ReXGradient ID prefix) over `runs/rexgradient*`,
  `reports`, `scripts`, `configs`, `docs`, `paper` and `src` found nothing. The same grep over the `_scratch`
  JSON and markdown files also found nothing.
- **No report text:** the four local prediction files hold only hashed `rx-<12 hex>` IDs, family, flags,
  margins and token counts. No string field is longer than 80 characters (checked with a parser).
  `reports/rexgradient_baselines.json` has one long string, a spend note. `stages.jsonl` holds aggregates only.
- **Code:**
  - `scripts/rexgradient_bank_modal.py` contains prompt templates (`BLUE_SYS` etc.), not dataset text;
  - `scripts/rexgradient_report.py` reads aggregates only;
  - `src/radarena/rexgradient.py` is a loader.
- **Nothing suspicious found.** `docs/final/REXGRADIENT_PLAN.md` describes the terms. This check did not
  cover the paper or deck figures; other agents are editing those.


---

## Earlier audit (2026-12-05 ~23:00 PST, kept unchanged)


Read-only audit, 2026-12-05 ~23:00 PST. Nothing was deleted, moved, committed or
changed. Sizes come from `du -sh`. Git state: 2 commits (`e846b4d`, `c47b3d9`),
9 modified tracked files, and about 1,186 untracked non-ignored files. Other sessions
were writing files during this audit, for example `configs/experiment_plan_2026-12-06.json`,
`docs/final/EXPERIMENT_PLAN_2026-12-06.md`, `src/radarena/neutral_blue.py` and new tests.
Re-run `git status` before acting.

Experiment IDs (E01–E17) refer to `docs/final/EXPERIMENT_LEDGER.md`.

## Disk overview

| Path | Size | Git status |
|---|---:|---|
| `data/raw/` (`iu_xray/`) | 13G | ignored (`/data/raw/`) |
| `.git/lfs/objects/` | 13G (7,467 files) | Local Git LFS object cache. No commit in history contains an LFS pointer (checked with `git grep` over all revs). `git lfs` is not installed. `.gitattributes` has no LFS filters |
| `.cache/` | 1.8G (`uv` 1.0G, `radgraph` 842M, `dspy` 4.0M, `huggingface` 488K) | ignored |
| `.venv/` | 223M | ignored |
| `data/downloads/iu_xray.zip.part` | 120M (partial download) | ignored (`/data/downloads/`) |
| `runs/` | 53M total; December runs about 26M untracked | mixed |
| `knowledge/` | 12M (two textbook PDFs) | PDFs ignored (`/knowledge/*.pdf`) |
| `submission_445924531.pdf` | 2.6M | **untracked, not ignored** |
| `reports/` | 2.6M | mixed |

## KEEP: commit (needed to reproduce a catalogued or cited result)

| Item | Size | Why |
|---|---:|---|
| `runs/medgemma2-dev-2026-12-05/` | 1.7M | E11, cited in the paper (table and evidence map E9) |
| `runs/vlm-parallel-2026-12-05-retry-01/` | 7.2M | E13 MAIRA root. Also the `reuse_provenance.json` source for every resume-02 root |
| `runs/vlm-assess-resume-02/` | 4.7M | E13 roots for Lingshu, E4B and Qwen |
| `runs/vlm-medgemma26-assess-resume-02/` | 1.7M | E13 MedGemma26 root |
| `runs/vlm-chexagent-retry-02/` | 1.3M | E13 CheXagent root |
| `runs/vlm-parallel-2026-12-05/` | 3.1M | Superseded first attempt, but retry-01 reuses its evidence (`reused_evidence_provenance.json`) and the budget audit counts its calls. Keep it to preserve the provenance chain |
| `runs/followup-source-reference-2026-12-05/` | 772K | E15 |
| `runs/followup-focused-execute-01/`, `-resume-01/`, `-resume-02/` | 1.0M / 900K / 384K | E16. Holds all three cost ledgers and the evidence chain (frozen E4B evidence was collected in execute-01) |
| `runs/followup-memory-evidence-2026-12-05/` | 504K | E17 frozen MAIRA evidence (hash pinned in `configs/followup_memory_execution.json`) |
| `runs/followup-memory-transfer-2026-12-05/` | 3.1M | E17 |
| `configs/followup_*.json`, `configs/vlm_*.json`, `configs/medgemma2_pilot.json`, `configs/pilot_model_catalog_2026-12-05.json` | 4–16K each | Frozen protocol configs |
| `reports/experiment_budget_audit_2026-12-05.{md,json}`, `reports/experiment_budget_audit_method_2026-12-05.py`, `reports/experiment_budget_modal_state_2026-12-05.json`, `reports/modal_billing_2026-12-05_snapshot.json` | 4–56K | Budget evidence |
| `reports/final_probe_paired_audit.{md,json}` | 12K | Paper evidence E8 |
| `reports/followup_experiments_results.{md,json}`, `reports/vlm_*` | ~2.1M total | E13–E17 readouts |
| New `scripts/*.py` (analyze_memory_transfer, summarize_*, build_vlm_coverage_review, audit_*, run_*/pilot_*/collect_*/resume_*, check_*) | 4–28K each | Producers and reproducers |
| `deploy/*.py` (5 Modal workers) | 136K incl. `__pycache__` | Worker SHA-256 values are pinned in run plans |
| `src/radarena/medgemma.py` plus the 9 modified tracked files | small | Code behind E11–E17 (review the diff before committing) |
| `paper/` (md, tex, bib, sty, bst) and `docs/final/` | 168K / 104K | Deliverables |
| `tests/test_followup_*.py`, `test_medgemma*.py`, `test_vlm_matrix.py`, etc. | small | Offline tests |

## KEEP-BUT-DON'T-COMMIT (local only)

| Item | Size | Ignored? | Note |
|---|---:|---|---|
| `data/raw/` | 13G | yes | Dataset images |
| `data/downloads/iu_xray.zip.part` | 120M | yes | Partial download. Safe to delete if `data/raw/iu_xray` verifies (`python3 scripts/verify_dataset.py`) |
| `.cache/` | 1.8G | yes | `dspy` may hold cached responses that contain report text |
| `.venv/` | 223M | yes | |
| `.env` | 4K | yes | Contains `OPENROUTER_API_KEY` plus 3 model settings (values not printed). Only `.env.example` is tracked |
| `.pytest_cache/`, `__pycache__/` (incl. `deploy/__pycache__`, `scripts/__pycache__`), `.DS_Store` | small | yes | |
| `knowledge/*.pdf` | ~12M | yes | Copyrighted textbooks |
| `docs/history/` | 80K | yes | Local planning (`/docs/history/`) |
| `.git/lfs/objects/` | 13G | n/a | See REVIEW |

## ARCHIVE (superseded, smoke or debugging; keep out of the headline evidence)

| Item | Size | Tracked? | Reason |
|---|---:|---|---|
| `runs/followup-focused-2026-12-05/` | 404K | untracked | Initialized (config, cases, implementation, `.lock`) but never executed. Superseded by `followup-focused-execute-01` |
| `runs/vlm-chexagent-smoke-2026-12-05/` | 8K | untracked | 8-token runtime smoke (E12). Referenced in VLM_DEBUGGING as a non-quality check, so archiving is fine but deletion is not recommended |
| `runs/midpoint-dev-smoke-v1/`, `-v2/`, `-gemma-v1/`, `-gemma-v2/` | 60K / 44K / 256K / 48K | **already committed** | Failed or abandoned E01 attempts. Leave them in git history. Moving them would break historical cross-references |
| `runs/midpoint-red-blue-demo.judge.setup-failure*.json`, `.judge.v1-inconsistent.json` | 4K each | committed | Retained failures by design. No action |
| `runs/live-20261106-061711-25546738/` | 292K | committed | Incomplete live session. No action |
| 0-byte `.lock` files in 10 December run dirs | 0 | untracked | Runtime lock files. Do not commit (see the gitignore proposal) |

## REVIEW (needs a human decision)

| Item | Size | Question |
|---|---:|---|
| `.git/lfs/objects/` | **13G** | Leftover LFS cache (remote `rebekahx23/RadArena` LFS config and `.git/lfs-hook-backup/`). No commit references LFS objects, so it is probably reclaimable. Confirm nobody needs it before removal. Removal is irreversible locally unless the remote LFS store has copies |
| `Rebekah_Xing_CS_329_Z_Final_Project_Proposal 2.pdf` (root) | 80K | Byte-identical (`cmp`) to ignored `docs/history/project-proposal.pdf`. A redundant copy at the root; the filename carries a person's name |
| `submission_445924531.pdf` | 2.6M | Untracked, not ignored, purpose unclear (looks like a course submission export). Decide whether to commit it or ignore it |
| `paper/final_report.pdf` | 55K | Build output, but not ignored. Commit it only if the PDF is a deliverable |
| `reports/review_2026-12-06/` | 212K | A paper review panel, not an experiment. Commit it as a review record, or keep it local |
| `configs/next_experiments_data_audit.json` | 412K | Large offline inventory. Commit or regenerate (`scripts/audit_next_experiments_data.py`) |
| `reports/vlm_coverage_review.md` (180K) / `.json` (544K) and run `evidence.jsonl` / `predictions.jsonl` | — | Contain dataset report text or quotes. `runs/README.md` flags the upstream NoDerivatives question for modified report text. Confirm publishing policy (`docs/publishing.md`) before pushing |
| `*.log` in December runs (32 files: `*.assess.log`, `*.collect.log`, `*.cleanup.log`, `collect.log`) | small | **Ignored by `*.log`**, yet they record collect/assess/cleanup outcomes (for example the `VIRTUAL_ENV` warnings and cleanup results) that exist nowhere else. If they should be preserved, force-add them (`git add -f`) or add a `!runs/**/*.log` exception. The 8 committed-era `live-*/worker.log` files are also ignored |
| `configs/experiment_plan_2026-12-06.json`, `docs/final/EXPERIMENT_PLAN_2026-12-06.md`, `docs/final/FINAL_REPORT_AND_DEMO_PLAN.md`, `src/radarena/neutral_blue.py`, `tests/test_neutral_blue.py` | small | Created by another session during this audit. Do not commit until that work settles |
| 9 modified tracked files (`README.md`, `docs/README.md`, `reports/README.md`, `src/radarena/{agents,runtime,structured_blue,tracing}.py`, `tests/test_script_imports.py`, `tests/test_tracing.py`) | small | Uncommitted code changes that E13–E17 depend on. Review the diff and commit them with the runs |

## Foreign absolute paths (`/Users/rebekahxing/...`)

These artifacts embed another user's home path (`/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena`,
plus uv cache paths). The data is historical; per `runs/README.md`, do not rewrite it.
The loader translates paths in memory.

- Run plans/configs: `runs/vlm-parallel-2026-12-05/*/plan.json` (6),
  `runs/vlm-parallel-2026-12-05-retry-01/*/plan.json` (6),
  `runs/vlm-assess-resume-02/{lingshu,medgemma_e4b,qwen}/{plan,reuse_provenance}.json`,
  `runs/vlm-medgemma26-assess-resume-02/medgemma26/{plan,reuse_provenance}.json`,
  `runs/vlm-chexagent-retry-02/chexagent/plan.json`, `runs/medgemma2-dev-2026-12-05/plan.json`,
  `runs/followup-memory-evidence-2026-12-05/{collection_status.json,maira/plan.json}`.
- Attempts/logs: `runs/followup-focused-execute-01/{attempts,cleanup,focused/attempts}.jsonl`,
  `runs/followup-memory-transfer-2026-12-05/{attempts,generic/attempts}.jsonl`, and VLM `*.log` files.
- Selections (Nov runs, already committed): `runs/open-online-20-2026-11-04/selection.json`,
  `runs/learning-pilot-2026-11-04/organizer/selection.json`, all 8 `runs/live-*/selection.json`.
  Other Nov run files also contain the path (for example 34 in `red-blue-judge-10`, 21 in `open-online-20`).
- Reports: `reports/vlm_assessment_resume_diagnostics.json`, `vlm_gate_sensitivity.json`,
  `vlm_retry_diagnostics.json`, `vlm_retry_results.json`.
- Tracked data: `data/processed/{studies,synthetic_benchmark_v1,synthetic_benchmark_v2}.jsonl`,
  `data/processed/human_review/blinded_cases.jsonl` (image paths).
- The E16 resumes reference `~/...` instead. Cross-machine provenance
  therefore relies on the SHA-256 values in `resume_provenance.json`.

These paths reveal a username and local directory layout. Decide whether that is
acceptable before making the repository public.

## Secrets check

- Scanned all 1,186 untracked, non-ignored files for OpenRouter (`sk-or-v1-…`),
  HuggingFace (`hf_…`), Bearer, Modal (`ak-`/`as-`) token patterns and `KEY=`/`TOKEN=`
  assignments. **No matches.** Values were never printed.
- `.env` is ignored and untracked. `git ls-files` shows only `.env.example`.
- No `.claude/settings.local.json`, `kaggle.json` or `access_token` file exists in the tree.
- `configs/medgemma2_pilot.json` names a Modal secret (`huggingface-secret` / `HF_TOKEN`) but
  holds no value.

## Gitignore gaps

| Pattern | Reason |
|---|---|
| `runs/**/.lock` | 10 zero-byte runtime locks would otherwise be committed |
| `/submission_*.pdf` and `/*Proposal*.pdf` (if not deliverables) | Root PDFs are untracked and unignored |
| `/paper/*.pdf` (only if the PDF is rebuilt, not delivered) | Build output |
| `!runs/**/*.log` (an **exception**, if logs are evidence) | `*.log` currently hides December run logs |
| `/.git/lfs` | Not applicable (inside `.git`). Handle with `git lfs prune` or manual removal after review |

## Proposed commands for a human to run later (none were run)

```bash
cd "."

# 0. Re-check state first (other sessions were writing files).
git status --short

# 1. Gitignore additions (review first).
cat >> .gitignore <<'EOF'

# Runtime lock files
runs/**/.lock
EOF
# Optional, if run logs are evidence:
# printf '!runs/**/*.log\n' >> .gitignore

# 2. Archive superseded/smoke runs instead of deleting them (untracked only).
mkdir -p runs/_archive
mv runs/followup-focused-2026-12-05 runs/_archive/
mv runs/vlm-chexagent-smoke-2026-12-05 runs/_archive/   # optional; it is referenced in docs

# 3. Remove the redundant root proposal copy (identical to docs/history/project-proposal.pdf).
mv "Rebekah_Xing_CS_329_Z_Final_Project_Proposal 2.pdf" ~/.Trash/

# 4. Reclaim the partial download after verifying the dataset.
python3 scripts/verify_dataset.py && mv data/downloads/iu_xray.zip.part ~/.Trash/

# 5. Reclaim the 13G LFS cache ONLY after confirming no one needs it (irreversible locally).
du -sh .git/lfs/objects
# rm -rf .git/lfs/objects    # deliberately commented out

# 6. Stage the evidence needed for E11–E17 on a branch (review the diff first).
git switch -c experiments-dec05
git add configs/followup_*.json configs/vlm_*.json configs/medgemma2_pilot.json \
        configs/pilot_model_catalog_2026-12-05.json \
        runs/medgemma2-dev-2026-12-05 runs/vlm-parallel-2026-12-05 \
        runs/vlm-parallel-2026-12-05-retry-01 runs/vlm-assess-resume-02 \
        runs/vlm-medgemma26-assess-resume-02 runs/vlm-chexagent-retry-02 \
        runs/followup-source-reference-2026-12-05 runs/followup-focused-execute-01 \
        runs/followup-focused-resume-01 runs/followup-focused-resume-02 \
        runs/followup-memory-evidence-2026-12-05 runs/followup-memory-transfer-2026-12-05 \
        reports/experiment_budget_audit_2026-12-05.* reports/experiment_budget_audit_method_2026-12-05.py \
        reports/experiment_budget_modal_state_2026-12-05.json reports/modal_billing_2026-12-05_snapshot.json \
        reports/final_probe_paired_audit.* reports/followup_experiments_results.* reports/vlm_* \
        deploy/*.py src/radarena/medgemma.py docs/final paper   # docs/final also holds in-progress files from another session; review
# Optional: git add -f runs/vlm-*/*.log runs/followup-memory-evidence-2026-12-05/collect.log
git status --short   # confirm .env, .cache, .venv and data/raw are NOT staged
```
