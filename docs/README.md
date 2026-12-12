# Documentation

Commands in these documents run from the repository root unless stated otherwise.

## Start here

- [Annotated repository tree and submission-spec status](FILE_TREE.md): current files,
  directory purposes, local-only material and remaining submission requirements.

- [Architecture and code walkthrough](architecture.md): roles, boundaries, modules,
  execution paths, and evaluation design.
- [Reproducibility](REPRODUCIBILITY.md): recompute public results, verify the
  prototype, and understand the limits of historical replication.
- [Experiment guide](EXPERIMENT_GUIDE.md): installation, dataset preparation,
  viewer operation, and detailed command examples.
- [Publishing guide](publishing.md): public source versus local research artifacts.

## Experiment protocols and findings

| Topic | Documentation |
| --- | --- |
| Eval v4 and v5 banks | [Eval v4](final/EVAL_V4.md), [eval v5](final/EVAL_V5.md) |
| Experiment history and findings | [Ledger](final/EXPERIMENT_LEDGER.md), [learnings](final/LEARNINGS.md) |
| Figures and generation scripts | [Figure assets](../paper/figs/) |
| Frozen benchmark and baselines | [Evaluation](EVALUATION.md), [initial findings](PILOT_FINDINGS.md) |
| Earlier strategy-learning pilot | [Learning pilot](LEARNING_PILOT.md) |
| Main historical online experiment | [Twenty-study experiment](OPEN_ONLINE_20.md) |
| Newer memory-promotion policy | [Memory promotion](MEMORY_PROMOTION.md) |
| Ten-study review batch | [Batch protocol and findings](TEN_STUDY_BATCH.md) |
| Optional indication context | [Indication ablation](INDICATION_ABLATION.md) |
| Optional report-graph extraction | [RadGraph](RADGRAPH.md), [ablation results](RADGRAPH_ABLATION_2026-11-04.md) |
| Structured evidence and model comparisons | [Stronger Blue pilot](STRONGER_BLUE_PILOT.md) |
| Reference material | [Knowledge pack](KNOWLEDGE.md), [handbook](HANDBOOK.md) |
| Model configuration and planning | [Models and budget](MODELS_AND_BUDGET.md) |
| Reviewer design | [Judge](JUDGE.md), [proposed clinical scoring protocol](JUDGING_PROTOCOL_V2.md) |

## Historical protocols

Historical protocols retain the settings used for each experiment. Live Arena, the
earlier two-reviewer online run, and the newer gated-memory runner use different rules;
results from one do not describe the others.

## Archived planning

Superseded readiness checklists, README proposals, machine-specific cleanup plans
and snapshot migration records are indexed in [the archive](archive/README.md).
