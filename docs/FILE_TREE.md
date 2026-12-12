# Repository map

Checked December 11, 2026. This is an annotated navigation tree, with representative
files expanded. It groups experiment families instead of listing every saved trace,
prediction and audit file. Local caches and raw data are listed separately below.

```text
CS329Z RadArena/
├── README.md                     Setup, credentials, quickstart, navigation and experiment reproduction
├── LICENSE                      Project code licence; dataset terms are recorded separately
├── pyproject.toml               Package metadata, Python requirements, extras and pytest settings
├── uv.lock                      Locked dependency versions
├── .env.example                 Credential/configuration template without personal keys
├── .gitignore                   Excludes credentials, raw data, caches and temporary output
├── .gitattributes               Git attributes for repository files
├── .github/
│   └── workflows/checks.yml      CI: installation, doctor, tests and historical metric recomputation
│
├── src/radarena/                 Importable application and research implementation
│   ├── cli.py                   `radarena` command entry point
│   ├── agents.py                Typed agent signatures, edits, findings and verdict validation
│   ├── runtime.py               Model-client construction and runtime configuration
│   ├── data.py, paths.py         Dataset loading and portable path resolution
│   ├── attack_validation.py     Checks proposed report edits
│   ├── neutral_blue.py          Evidence-based neutral verifier
│   ├── structured_blue.py       Structured evidence/verdict verification variant
│   ├── judge.py, judge_v2.py      Reviewer implementations and judge-panel logic
│   ├── memory.py                Role-specific strategy memory
│   ├── memory_policy.py         Memory review and promotion rules
│   ├── learning.py, lineages.py  Learning loops and experiment lineages
│   ├── r5.py, r5_runner.py       R5 protocol and experiment runner
│   ├── r5v2.py                  Open-weight R5 v2 experiment implementation
│   ├── red_v2.py                Attack generation and validation
│   ├── red_v2_runner.py         Red v2 orchestration
│   ├── blue_gym.py              Blue training/practice environment
│   ├── arena_v3/                Generator, admission, Red search, league, scorer and visibility checks
│   ├── benchmark.py             Benchmark construction/support
│   ├── evaluate.py, outcomes.py  Evaluation and outcome accounting
│   ├── batch.py, open_online.py  Earlier batch and online experiment workflows
│   ├── medgemma.py              Hosted medical-image tool client
│   ├── rexgradient.py           ReXGradient evaluation support
│   ├── reasoning.py, tracing.py Reasoning settings, request traces and cost auditing
│   ├── trajectory.py            Portable, readable episode/trajectory schema
│   ├── trajectory_convert.py    Convert saved runs into trajectories
│   ├── trace_viewer.py          Offline trajectory viewer generator
│   ├── viewer.py                Local viewer server
│   ├── live.py, live_runner.py  Interactive experiment execution
│   ├── viewer_experiments.py    Viewer-facing experiment support
│   ├── viewer_static/           Browser HTML, JavaScript and CSS
│   └── knowledge/graph helpers  knowledge.py, cards.py, handbook.py, report_graph.py,
│                                clinical_context.py and package __init__.py
│
├── scripts/                     Runnable research, data and analysis entry points
│   ├── quickstart.py            Recompute saved headline tables offline, or run selected API cases
│   ├── fetch_iu_subset.py       Install/hash-check the images needed for selected cases
│   ├── download_dataset.sh      Download/extract the full IU export
│   ├── verify_dataset.py        Check the local dataset inventory and provenance
│   ├── reproduce_results.py     Recompute the earlier online-experiment metrics
│   ├── build_eval_v4.py          Build/check the frozen eval v4 bank
│   ├── build_eval_v5.py          Build/check the eval v5 bank
│   ├── run_eval_v4.py            Run or analyze eval v4 conditions and arms
│   ├── run_eval_v5.py            Eval v5 entry point
│   ├── run_r5.py, run_r5v2.py    R5/R5 v2 experiment entry points
│   ├── run_arena_v3.py           Arena v3 orchestration
│   ├── fig_sentence_scan.py     Generate the sentence-scan figure in paper/figs/
│   └── additional scripts       LoRA training/analysis, cross-play, image swaps, vision preflight,
│                                VLM probes, hosted jobs, followups and report generation
│
├── configs/                     Frozen experiment settings, arms, model choices, banks and splits
│   ├── eval_v4*.json             Eval v4 bank and baseline-arm configuration
│   ├── eval_v5.json              Eval v5 configuration
│   ├── r5_coevolution.json       R5 experiment settings
│   ├── r5v2.json                 Open-weight R5 v2 settings
│   ├── arena_v3*.json            Arena v3 settings and study splits
│   └── other *.json             LoRA, held-out tests, followups, model probes and experiment plans
│
├── data/
│   ├── README.md, LICENSE.md    Dataset installation, attribution and terms
│   ├── processed/              Study records, attack banks, eval v4/v5 banks and frozen splits
│   │   └── human_review/       Saved human-review materials
│   ├── provenance/             Layout-migration record and source-access evidence
│   ├── raw/                    Local downloaded IU images/CSVs; Git-ignored
│   └── downloads/              Local dataset archives; Git-ignored
│
├── deploy/                     Modal deployment definitions for hosted image tools
│   └── *_modal.py              MedGemma, MAIRA, CheXagent, Lingshu, NV-Reason and Qwen workers
├── knowledge/                  Machine-readable reference packs and local reference material
│   ├── README.md               Knowledge-pack guidance
│   ├── reporting_v1.json       Reporting/reference cards
│   ├── cxr_cards_v1.json       Chest-X-ray finding cards and anatomy rules
│   └── *.pdf                   Local copyrighted reference books; Git-ignored
├── handbooks/
│   └── radiology-handbook/     Handbook manifest, source attribution and role-specific references
│
├── reports/                    Readable Markdown/HTML analyses and machine-readable JSON summaries
│   ├── README.md               Summary index and interpretation/provenance cautions
│   ├── eval_v4_baselines.*      Eval v4 outcomes and image-use controls
│   ├── data_selection.*         Analysis of the 24 LoRA data-selection runs
│   ├── crossplay_seeds.json     Multi-seed cross-play analysis
│   └── other summaries          R5, LoRA, medical VLMs, failure probes and earlier experiments
├── runs/                       Saved experimental evidence, rather than application source
│   ├── README.md               Run-record interpretation and dataset terms
│   ├── eval-v4-*/              Bank construction, predictions, audits and comparison snapshots
│   ├── eval-v5-*/              Bank construction and saved evaluation/scoring outputs
│   ├── data-selection-*/       Selection/training specifications and per-run evaluation rows
│   ├── r5-*/, r5v2-*/          R5/R5 v2 checkpoints, episodes, predictions and audits
│   ├── arena-v3/               Candidate pools, search/league results and scores
│   ├── sentence-scan-*/        Inputs/results for the sentence-scan analysis and figure
│   ├── other experiment dirs   LoRA, ReXGradient, held-out tests, probes and historical live runs
│   └── _scratch/               Retained scripts, small inputs and per-item evidence used by analyses;
│                                includes a relative link to the data-selection work directory
│
├── paper/
│   └── figs/                   Only figure-related material remains; 22 files
│       ├── *.py                Figure generators plus shared pubstyle.py
│       ├── *.pdf               Exported figures, including the architecture diagram
│       └── *.png               Raster exports for previews and reuse
├── tests/                      Unit, protocol, validation and regression checks
├── docs/
│   ├── README.md               Documentation index
│   ├── FILE_TREE.md            This repository map and current submission-spec assessment
│   ├── architecture.md         System architecture and code walkthrough
│   ├── EXPERIMENT_GUIDE.md     Detailed experiment setup and operation
│   ├── REPRODUCIBILITY.md      Historical reproduction guidance
│   ├── publishing.md           Public-source versus local-artifact guidance
│   ├── images/                Selected viewer screenshots used by documentation
│   ├── final/                 Experiment ledger, protocols, findings, demo notes and cleanup audits;
│   │                          some dated plans describe older project states
│   ├── archive/               Superseded planning, migration records and non-manuscript variants
│   │   ├── README.md          Historical-document index
│   │   ├── planning/          Earlier readiness, README, report/demo and cleanup proposals
│   │   └── migration/         Snapshot integration, cleanup and path-normalization history
│   └── history/               Local historical planning material; Git-ignored
└── submission/
    ├── README.md              Explains the remaining artifact-link files
    ├── repository_url.txt     Configured GitHub repository URL
    └── artifact_links.txt     Organized intended links to code, results, evidence and figures
```

Grouped labels such as `additional scripts` and wildcard names describe file
families, not literal extra directories. The tree is a guide to contents, not a
list of files already committed to Git.

## Local-only files and working directories

Some of these are recreated by tools and may be absent immediately after cleanup.

| Path | Purpose | Include in a code handoff? |
| --- | --- | --- |
| `.env` | Personal API/configuration values; contents were not inspected for this map | No; use `.env.example` |
| `.venv/` | Installed Python environment | No; recreate from `uv.lock` |
| `.cache/` | uv packages, model caches, DSPy cache and viewer runtime files | No |
| `.pytest_cache/`, `__pycache__/` | Test/Python caches | No |
| `tmp/` | Temporary work area, created only when needed | No |
| `.DS_Store` | macOS Finder metadata | No |
| `.git/` | Local Git history and repository metadata | Managed by Git, not a submission artifact |

`runs/_scratch/` is different from a disposable cache: analyses and figure scripts
read retained files there. Keep those inputs and their saved outputs. Source raw
images and embedding caches remain separate from the compact experiment evidence.

## Current submission-spec assessment

Compared against the supplied CS329Z final-submission specification, December 11,
2026. The specification is assessment criteria, not authorization to restore a
manuscript or publish files.

| Requirement | Current status |
| --- | --- |
| README explains dependency installation | Present: uv commands and Python requirements |
| README explains API credentials | Present: `.env.example`, key setup and setup checks |
| README explains how to run the system | Present: viewer/live-system and CLI instructions |
| README provides an inexpensive quickstart and evaluation reproduction | Present: the README offline quickstart and experiment reproduction map; the most recent offline check had zero differing rows |
| Final GitHub repository URL | Present in `submission/repository_url.txt`; final publication and grader access are unverified |
| Text file of organized artifact links | Present in `submission/artifact_links.txt`; links need publication/access checks and should be frozen to the submitted version |
| Final report PDF | Not present in this checkout, by author request; must be supplied separately for submission |
| At most 8 main-text pages in the required ICLR format; abstract 200-300 words | Cannot verify a current external report because none was supplied for this check |
| Required report content, citations, authorship and AI-use statements | Must be checked in the separately submitted report; the AI-use statement must follow authorship |
| Predominantly human-written report; AI limited to minor prose edits | Author previously confirmed human authorship and AI assistance with figures; the actual submitted PDF must accurately disclose AI use, including assistance in this session history |

The spec does not require keeping report source or a PDF inside Git. A figures-only
`paper/` directory can therefore be compatible with the repository requirement.
It does not replace the separate report deliverable. The complete submission is
not yet verified: supply/check that report and verify the final hosted artifact
links before claiming full compliance. This assessment does not restore the
previous report or claim that anything has been uploaded.

Local verification on December 12, 2026 recorded 546 passes, 3 skips and no
failures. The offline quickstart reproduced eval v4 and data-selection tables
with zero differing rows. Real image admission still needs the excluded
embedding cache; its unit test uses a synthetic fixture. Vision-preflight
coverage is checked statically and does not verify live provider behavior.
