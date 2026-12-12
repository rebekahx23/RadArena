> Historical notes supplied with the imported reproducibility snapshot, preserved below.
> The snapshot is now integrated at the repository root; see the root `README.md`.
> Verification counts below describe the source snapshot, not this merged checkout.

# Clean copy of RadArena

This folder is a trimmed copy of the RadArena project. It holds the code, configs, paper and the saved run
outputs behind every number in `paper/main.tex`, and nothing else. It was built and checked on 2026-12-11.

## What is here

| Folder | Contents |
|---|---|
| `src/radarena/` | The package: Red and Blue agents, arena loops (R5, R5 v2, arena v3), memory and reflection, scoring, trace viewer |
| `scripts/` | 90 scripts: bank builders, experiment runners, analyses, Modal jobs and the scripts the tests import. Older one-off scripts that no result or test uses were left out |
| `tests/` | The full test suite |
| `configs/` | One config per experiment, including the hashed eval v4 and v5 banks |
| `data/processed/` | Processed IU records and the frozen banks (the S6 answer key is left out) |
| `paper/` | `main.tex`, `references.bib`, the ICLR style files, figures and their scripts, `NUMBERS.md` |
| `reports/` | The analysis outputs (JSON and Markdown) the paper cites |
| `runs/` | Saved predictions, episodes, audits and traces for the runs the paper uses (about 30 run folders) |
| `runs/_scratch/` | Only the small inputs and results the code reads (no image caches) |
| `docs/`, `handbooks/`, `knowledge/` | Guides, the experiment ledger, and the reference cards the agents read (no PDFs) |

Not included: the raw IU images (`data/raw`, 13 GB, download them), the RAD-DINO embedding cache
(`runs/_scratch/sf-p12-raddino-20261206/emb`, 831 MB, derived from IU images), model weights and adapters (on
Modal volumes), `.env`, caches, demo packages and older paper drafts. ReXGradient files hold only hashed IDs,
scores and prompt templates.

In the copy on the author's machine, `data/raw` and the embedding cache are symbolic links to the original
project folder. On a fresh machine, download the IU data (`bash scripts/download_dataset.sh`) and rebuild the
embeddings with `runs/_scratch/sf-p12-raddino-20261206/embed_modal.py` if you need arena v3 or the eval v5
builder.

## How to check it

From this folder:

```bash
uv sync --extra analysis
uv run pytest
uv run python scripts/quickstart.py --offline
```

The other offline checks are listed per result in `REPRODUCE.md`. Run them from the repository root.

## What was verified (2026-12-11)

- **Tests**: 543 passed, 3 skipped, 1 failed. The failure (`test_vision_preflight.py::test_every_image_send_site_is_registered`)
  also fails in the original project. The skips need a frozen-bank rebuild flag or two run folders the paper does
  not use.
- **Offline recomputation, compared number by number with the saved outputs**: eval v4 tables and data selection
  (quickstart, 0 rows differ), R5 report (650 numbers; only the smoke-run cost differs because smoke runs were
  not passed in), adaptive LoRA (703), LoRA Blue eval v4 metrics (106), S5 held-out eval, memory and non-memory
  runs (8,847 and 3,692), S1c image swap (922), R5 v2 cross-play (57), eval v5 power (323) and analysis (135),
  ReXGradient report (byte-identical), data-selection part 2 (identical), failure gallery R5 causes (identical).
  No number differed.
- **Figures**: all seven figure scripts rerun; every PNG is pixel-identical to the original.
- **Paper**: `paper/main.tex` builds with `tectonic` to 20 pages whose text is identical to the original PDF.
- **Not checkable offline**: LoRA laterality and the MedGemma 2 LoRA analysis read rows that are only on Modal
  volumes; R5 v2's full report needs the `radarena-r5v2-runs` volume. Their saved summaries are included.

## Changes from the original project

- `pyproject.toml` and `uv.lock`: new `analysis` extra with numpy, scipy, scikit-learn and matplotlib, which
  the code imports but the project did not declare. The lock file only gained packages.
- `REPRODUCE.md`: an Install section; the eval v5 and data-selection offline commands now run from the
  repository root (the old `cd` versions failed); scratch-folder notes updated.
- `scripts/build_failure_gallery.py`: parses verdicts that were saved as JSON strings (it crashed on them).
- `.gitignore`: keeps the small `runs/_scratch` inputs, and ignores the `data/raw` and embedding links.
- `runs/_scratch/adversary-vs-teacher`: a link to `runs/data-selection-2026-12-06/work`, as in the original.
