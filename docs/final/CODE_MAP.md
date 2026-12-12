# CODE_MAP: code audit of `scripts/`, `deploy/` and `src/radarena/`

Read-only audit, 2026-12-06. I deleted, moved, renamed and ran nothing. Purposes come from module docstrings.
Evidence comes from `paper/NUMBERS.md`, `reports/*.md`, `runs/*-2026-12-06/MANIFEST.md`, `docs/final/*.md`, and an
AST import graph of `scripts/`, `deploy/` and `src/`. `scripts/judge_v2_build_set.py` does not parse on the Python
3.11 used for the audit (backslash inside an f-string, line 362). It needs Python 3.12+.

## Status legend

| Status | Meaning |
|---|---|
| **(a) USED-BY-PAPER** | Produced a run or report that the current paper (`paper/main.tex` via `paper/NUMBERS.md`) cites. The proof column names the run or report |
| **(b) LIBRARY** | Imported by (a) code, or setup tooling those scripts need |
| **(c) ONE-OFF/SUPERSEDED** | Smoke test, access check, dry-run harness, or replaced by a newer script |
| **(d) UNKNOWN** | No saved run or report shows it was ever executed |
| **(e) RESULT-NOT-IN-PAPER** | Produced a real result (Nov 4 online experiment, Dec 5 draft E1–E17, or Dec 6 side studies), but `NUMBERS.md` does not cite it. Added because neither (c) nor (d) fits |
| **(f) APP/UI** | `src/` code for the CLI, Live Arena demo and viewer. Not on any experiment path |

## Counts

| Status | scripts/ (107 .py + 1 .sh) | deploy/ (6) | src/radarena/ (53) | Total (167) |
|---|---:|---:|---:|---:|
| (a) USED-BY-PAPER | 60 | 2 | 0 | 62 |
| (b) LIBRARY | 8 | 0 | 36 | 44 |
| (c) ONE-OFF/SUPERSEDED | 3 | 0 | 0 | 3 |
| (d) UNKNOWN | 3 | 0 | 0 | 3 |
| (e) RESULT-NOT-IN-PAPER | 34 | 4 | 10 | 48 |
| (f) APP/UI | 0 | 0 | 7 | 7 |

**About 119 more experiment `.py` files live under `runs/`** (for example `runs/_scratch/*/`, `runs/ab-probe-2026-12-06/`,
`runs/per-sentence-2026-12-06/`, `runs/eval-v5-score-2026-12-06/`). Several of them produced paper numbers that no file in
`scripts/` produced:

| Paper source | Producer under `runs/` |
|---|---|
| `reports/data_selection.md` (Section 9, Table 3) | `runs/data-selection-2026-12-06/work/rep/*.py` (20 files), driving `scripts/lora_modal.py` |
| `reports/modal_thinking_prompts.md` (Section 7) | `runs/_scratch/modal-thinking-2026-12-06/{build_items,prompts,build_jobs,p13_modal,analyze}.py` |
| `reports/forced_thinking.md` (Section 7) | `runs/_scratch/forced-thinking-2026-12-06/*.py` |
| `reports/clinical_history.md` (Section 7) | `runs/_scratch/clinical-history-20261206/*.py` |
| `reports/medgemma27b.md` (Section 6, row 21) | `runs/_scratch/sf-p10-medgemma27b-20261206/` (17 files) |
| `reports/open_vlm_bakeoff.md` | `runs/_scratch/sf-p11-open-vlm-bakeoff-20261206/` |
| `reports/ab_attention_vs_perception.md` (Section 10) | `runs/ab-probe-2026-12-06/{build_jobs,ab_modal,analyze,analyze_modal}.py` |
| `reports/per_sentence_verification.md` (Section 10) | `runs/per-sentence-2026-12-06/{build_jobs,hypb_modal,analyze,prompts}.py` |
| `reports/abstention.md` (Section 10) | `runs/abstention-2026-12-06/abstention_modal.py` |
| `reports/eval_power.md` (Sections 5 and 8) | `runs/eval-v5-score-2026-12-06/{power,graded,analyze_v5}.py` |

These files are out of scope for the inventory below. Any tidy-up or reproduction guide has to cover them too.

---

## 1. Inventory

### (a) USED-BY-PAPER: scripts and deploy (62)

| Path | Purpose | Proof (run / report) |
|---|---|---|
| `scripts/verify_dataset.py` | Verify IU CSV export and image inventory | `reports/benchmark_inventory.json` (IU counts, Section 4) |
| `scripts/build_attack_bank_v3.py` | Freeze attack bank v3 (S2), offline | Upstream of S5 (bank of the 20 held-out studies). Inferred from docstring and ledger |
| `scripts/run_heldout_eval.py` | S5 four-arm held-out eval (also the R1 text-only arms) | `reports/s5_heldout_eval.md`; `runs/r1-text-only-blue-2026-12-06/analysis/r1.md` |
| `scripts/analyze_heldout_eval.py` | Offline S5/eval v4 analyzer | `reports/eval_v4_baselines.md` line 6; `r1.md` |
| `scripts/run_s1c_image_swap.py` | S1c image-dependence control for the S5 inspector | Writes `reports/s1c_image_swap.md` (Section 4) |
| `scripts/run_blind_checklist.py` | R2 report-blind checklist read with a decoy check | `runs/r2-blind-checklist-2026-12-06` (Section 4) |
| `scripts/compare_r2_vs_s5.py` | R2 vs S5 per-family paired bootstrap | `runs/r2-blind-checklist-2026-12-06/comparison_vs_s5.md` |
| `scripts/gate_error_audit.py` | How often the evidence gate blocked a correct flag | `reports/gate_error_audit.md` (Section 6, row 10) |
| `scripts/run_lineages.py` | S3 matched Blue-only vs joint lineages | Indirect: `runs/s3-lineages-2026-12-06*` and `s3b`, read by `gate_error_audit.py` |
| `scripts/run_crossplay.py` | S4 cross-play matrix | Indirect: `runs/s4-crossplay-2026-12-06`, read by `gate_error_audit.py` |
| `scripts/vision_preflight.py` | Vision-call configuration and "is it looking" preflight | `reports/vision_preflight.json` (Fig. 3); `PAPER_NOTES_HIDDEN_CONFIG.md` |
| `scripts/vision_preflight_modal.py` | Preflight worker for MedGemma 2 E4B on Modal | Named in `reports/vision_preflight.md` |
| `scripts/build_eval_v4.py` | Eval v4 image-hard bank builder | `reports/r5_coevolution.md`; `runs/ab-probe` MANIFEST; `EVAL_V4.md` |
| `scripts/run_eval_v4.py` | Eval v4 runner (Blue arms × true/decoy/blank) | `reports/eval_v4_baselines.md`, `r5v2.md`, `medgemma27b.md`, `per_sentence_verification.md` |
| `scripts/build_eval_v5.py` | Eval v5 bank (thin wrapper over `build_eval_v4`) | `runs/eval-v5-score-2026-12-06/MANIFEST.md`; `EVAL_V5.md` |
| `scripts/run_eval_v5.py` | Eval v5 runner (`run_eval_v4` repointed) | `eval-v5-score` MANIFEST |
| `scripts/eval_v5_arena_c0.py` | Score arena v3 c0 on eval v5 | `eval-v5-score` MANIFEST |
| `scripts/eval_v5_lora_items.py` | Eval v5 → LoRA A/B items | `eval-v5-score` and `adversary-vs-teacher` MANIFESTs; `reports/medgemma2_lora.md` |
| `scripts/run_r5.py` | R5 co-evolution launcher | `reports/r5_coevolution.md` (Section 8) |
| `scripts/report_r5.py` | Summarize R5 runs | Writes `reports/r5_coevolution.{md,json}` |
| `scripts/run_arena_v3.py` | Arena v3 loop + league (T4) | `reports/arena_v3_spike.md` (Section 8) |
| `scripts/arena_v3_modal_scorer.py` | Arena v3 Blue VLM scorer on Modal (vLLM, H100) | `ab-probe` and `eval-v5-score` MANIFESTs. Also imported by `red_search.py` |
| `scripts/arena_v3_visibility_modal.py` | Arena v3 visibility readers on Modal CPU | `reports/arena_v3_visibility.md`, `reports/abstention.md` (Limitations) |
| `scripts/advlora_modal.py` | Adversarial LoRA co-evolution on Modal | `runs/adv-lora-2026-12-06/MANIFEST.md`; `reports/adversarial_lora_coevolution.md` |
| `scripts/advlora_build_data.py` | Build adv-LoRA A/B items | `adv-lora` MANIFEST |
| `scripts/advlora_analyze.py` | Analyze adv-LoRA run | `adv-lora` MANIFEST; writes `reports/adversarial_lora_coevolution.json` |
| `scripts/advlora_failures.py` | Write adv-LoRA `failures.jsonl` | `adv-lora` MANIFEST |
| `scripts/advlora_finalize.py` | Compact adv-LoRA evidence | `adv-lora` MANIFEST |
| `scripts/lora_modal.py` | W3 LoRA Blue train and score on Modal | `lora-blue`, `adv-lora`, `adversary-vs-teacher`, `lora-laterality`, `medgemma2-lora`, `eval-v5-score` MANIFESTs; `reports/lora_blue.md`, `adversary_vs_teacher.md`, `data_selection.md` |
| `scripts/lora_build_data.py` | W3 frozen split and training items | `lora-blue` MANIFEST; `reports/lora_blue.md` |
| `scripts/lora_eval_v4_items.py` | Eval v4 → LoRA A/B items | `lora-blue` MANIFEST; `reports/lora_blue.md` |
| `scripts/lora_select.py` | Pre-registered checkpoint selection | `lora-blue`, `medgemma2-lora` MANIFESTs |
| `scripts/lora_analyze.py` | Score LoRA eval rows with study bootstrap | `lora-blue`, `adv-lora`, `adversary-vs-teacher`, `medgemma2-lora` MANIFESTs |
| `scripts/lora_compact.py` | Compact per-arm predictions | `lora-blue` MANIFEST |
| `scripts/lora_text_baseline.py` | Text-only TF-IDF baseline on A/B items | `lora-blue` MANIFEST; `reports/lora_blue.md` |
| `scripts/lat_modal.py` | Laterality LoRA (copy of `lora_modal.py` + flip/swap) | `runs/lora-laterality-2026-12-06/MANIFEST.md`; `reports/lora_laterality.md` |
| `scripts/lat_build_data.py` | Flip-and-swap augmented items | `lora-laterality` MANIFEST |
| `scripts/lat_analyze.py` | Laterality margins per family | `lora-laterality` MANIFEST → `summary.json` (cited) |
| `scripts/mg2lora_modal.py` | MedGemma 2 LoRA (copy of `lora_modal.py` for gemma4) | `runs/medgemma2-lora-2026-12-06/MANIFEST.md`; `reports/medgemma2_lora.md` |
| `scripts/mg2lora_probe.py` | CPU probe: pin revision, list modules | `medgemma2-lora` MANIFEST |
| `scripts/mg2lora_analyze.py` | MedGemma 2 LoRA analysis on Modal CPU | `medgemma2-lora` MANIFEST; `reports/medgemma2_lora.md` |
| `scripts/scan_build_items.py` | Sentence-scan cases | `runs/sentence-scan-2026-12-06/MANIFEST.md` |
| `scripts/scan_modal.py` | Sentence scan on Modal | `sentence-scan` MANIFEST; `reports/sentence_scan.md` |
| `scripts/scan_analyze.py` | Sentence-scan analysis | `sentence-scan` MANIFEST |
| `scripts/scan_compact.py` | Compact scan predictions | `sentence-scan` MANIFEST; writes `reports/sentence_scan.json` |
| `scripts/fig_sentence_scan.py` | Figure 4 (sentence scan) | `reports/sentence_scan.md`; `paper/figs/fig_sentence_scan.pdf` |
| `scripts/run_r5v2.py` | R5 v2 launcher (W2) | `runs/r5v2-2026-12-06/MANIFEST.md`; `reports/r5v2.md` |
| `scripts/r5v2_modal.py` | R5 v2 vLLM servers on Modal | `r5v2` MANIFEST |
| `scripts/r5v2_orchestrate_modal.py` | Run R5 v2 orchestrators in a Modal CPU container | `r5v2` MANIFEST |
| `scripts/r5v2_check_images.py` | R5 v2 image preflight | `r5v2` MANIFEST |
| `scripts/r5v2_eval.py` | R5 v2 dev-bank scoring and cross-play | `r5v2` MANIFEST |
| `scripts/r5v2_eval_v4.py` | Eval v4 for R5 v2 checkpoints | `r5v2` MANIFEST; `reports/r5v2.md` |
| `scripts/r5v2_raddino.py` | RAD-DINO check of R5 v2 attacks | `r5v2` MANIFEST |
| `scripts/r5v2_report.py` | R5 v2 analysis | `r5v2` MANIFEST; writes `reports/r5v2.json` |
| `scripts/r5v2_ev4_analyze.py` | Combine per-server R5 v2 eval v4 dirs | Weak: `EXPERIMENT_LEDGER.md` R5v2 row only, not in MANIFEST |
| `scripts/rexgradient_modal.py` | ReXGradient-160K stages on Modal | `runs/rexgradient{,-v2}-2026-12-06/MANIFEST.md`; `reports/rexgradient_baselines.md` |
| `scripts/rexgradient_bank_modal.py` | ReXGradient bank and baselines on Modal | Same |
| `scripts/rexgradient_report.py` | Write `reports/rexgradient_baselines.json` | Same |
| `scripts/build_failure_gallery.py` | Failure gallery from saved runs | `docs/final/FAILURE_GALLERY.md` (Appendix D) |
| `scripts/failure_gallery_raddino_check.py` | RAD-DINO label-noise check for the gallery | `FAILURE_GALLERY.md` (Appendix D, RAD-DINO p values) |
| `deploy/medgemma2_modal.py` | MedGemma 2 E4B Modal RPC worker | `reports/vision_preflight.md`; Section 6 rows |
| `deploy/chexagent_modal.py` | CheXagent-2 Modal RPC worker | `reports/open_vlm_bakeoff.md` line 17 (Limitations) |

### (b) LIBRARY: scripts (8)

| Path | Purpose | Imported by |
|---|---|---|
| `scripts/eval_common.py` | Shared S4/S5 harness (audit, budget, evidence) | `run_heldout_eval`, `run_crossplay`, `run_eval_v4`, `build_eval_v4`, `run_s1c_image_swap`, `vision_preflight`, `judge_v2_*`, `run_blue_gym` |
| `scripts/eval_v4_tools.py` | Eval v4 arm (f) image tools | `run_eval_v4` |
| `scripts/checklist_compare.py` | R2 comparator (pure functions) | `run_blind_checklist` |
| `scripts/audit_claim_specific_gate.py` | Claim-specific gate (S1). Also wrote `reports/s1_claim_specific_gate.md` | `analyze_heldout_eval`, `eval_common`, `run_s1c_image_swap` (it is the primary gate in S5/R1) |
| `scripts/run_vlm_matrix.py` | Frozen image-only evidence comparison (Dec 5 E13) | `eval_common`, `run_followup_experiments`, `run_s1b_inspector`, … |
| `scripts/run_followup_experiments.py` | Dec 5 bounded follow-ups (E15–E16) | `eval_common`, `run_s1b_inspector` |
| `scripts/arena_v3_red_cpu_modal.py` | Arena v3 Red CPU work on Modal | `arena_v3/loop.py`, `arena_v3/red_search.py` |
| `scripts/download_dataset.sh` | IU dataset download and verify (setup) | README Quickstart |

### (b) LIBRARY: src/radarena on the paper path (36)

| Module | Purpose | Main importers |
|---|---|---|
| `__init__.py` | Package marker | — |
| `agents.py` | Typed DSPy agents | `eval_common`, `vision_preflight`, `build_attack_bank_v3`, 12 src modules |
| `data.py` | IU/OpenI ingestion | 13 scripts, 19 src modules |
| `tracing.py` | Sequential call audit and spend reserve | 19 scripts |
| `runtime.py` | Model config, credentials, caches | 14 scripts |
| `paths.py` | Dataset path resolution | `run_eval_v4`, `run_heldout_eval`, `xrv_infer`, 11 src modules |
| `reasoning.py` | Provider reasoning profiles | `eval_common`, `vision_preflight`, `lineages`, `runtime` |
| `clinical_context.py` | Indication-only IU context | `eval_common`, `run_eval_v4`, `r5v2_eval` |
| `knowledge.py` | Versioned reference packs | `eval_common`, `run_eval_v4`, `r5v2_eval` |
| `handbook.py` | Role-scoped handbook | `knowledge` |
| `neutral_blue.py` | Report-blind frozen-evidence assessment | `eval_common`, `run_eval_v4`, `audit_claim_specific_gate` |
| `lineages.py` | S3 lineages (also the base for R5) | `run_lineages`, `run_r5`, `run_r5v2`, `run_eval_v4`, `eval_common` |
| `open_online.py` | Open-ended attacks and online arena | `lineages`, `eval_common`, `run_crossplay` |
| `memory.py` | Load one role checkpoint | `open_online` |
| `memory_policy.py` | Rewards and promotion gates | `lineages`, `blue_gym`, `open_online` |
| `red_v2.py` | Image-hard Red v2 | `build_eval_v4`, `run_eval_v4`, `analyze_heldout_eval`, `lora_build_data`, arena v3 |
| `red_v2_runner.py` | Red v2 lineage runner | `lineages`, `r5_runner`, `r5v2` |
| `r5.py` | R5 helpers | `run_r5`, `run_r5v2`, `run_eval_v4` |
| `r5_runner.py` | R5 runner | `run_eval_v4`, `lineages`, `r5v2` |
| `r5v2.py` | R5 v2 co-evolution | `run_r5v2`, `r5v2_eval` |
| `blue_gym.py` | Blue gym practice (R5 gym arms) | `run_r5`, `run_r5v2`, `run_eval_v4` |
| `benchmark.py` | Frozen synthetic benchmark and seed attacker | `build_attack_bank_v3` |
| `trajectory.py` | Trajectory format (RTF) | `run_eval_v4`, `lineages`, `r5_runner` |
| `trajectory_convert.py` | Saved runs → traces | `trajectory` |
| `rexgradient.py` | ReXGradient loader (stdlib) | Copied into the Modal image by `rexgradient_modal.py` (`add_local_file`), not imported |
| `arena_v3/__init__.py` | Package marker | — |
| `arena_v3/schema.py` | Shared items and score rows | Arena v3 modules |
| `arena_v3/splits.py` | Study splits | `run_arena_v3`, arena v3 |
| `arena_v3/generator.py` | Procedural edit grammar | `red_search`, `visibility` |
| `arena_v3/admission.py` | T1 admission checks | `generator`, `red_search`, `visibility` |
| `arena_v3/scorer.py` | Blue VLM margins | `eval_v5_arena_c0`, `loop`, `aggregator` |
| `arena_v3/aggregator.py` | Antisymmetric Blue head | `loop`, `advlora_build_data` |
| `arena_v3/red_search.py` | MAP-Elites Red | `loop`, `arena_v3_red_cpu_modal` |
| `arena_v3/visibility.py` | Visibility readers | `arena_v3_visibility_modal`, `red_search` |
| `arena_v3/league.py` | Cross-play payoff and Nash | `run_arena_v3`, `loop` |
| `arena_v3/loop.py` | Co-evolution loop | `run_arena_v3` |

### (c) ONE-OFF/SUPERSEDED (3)

| Path | Purpose | Why |
|---|---|---|
| `scripts/check_medgemma_access.py` | Gated-checkpoint access check (CPU) | One-off; wrote `reports/medgemma2_access_2026-12-05.json` |
| `scripts/check_vlm_access.py` | Checkpoint authorization check | One-off; wrote `reports/vlm_access_2026-12-05.json` |
| `scripts/run_blue_gym.py` | Standalone gym harness (dry run by default) | Spike. Superseded by the gym arms in `run_r5.py`/`run_r5v2.py` via `radarena.blue_gym` |

### (d) UNKNOWN (3)

| Path | Purpose | Note |
|---|---|---|
| `scripts/severity_weighted_score.py` | Severity-weighted detection from S5 analyzer JSON | Has a test and an `ERROR_TAXONOMY_MAPPING.md` recipe. No report found |
| `scripts/judge_eval_v4_reasons.py` | Optional LLM reason judge for eval v4 | `EVAL_V4.md` marks it "optional". No output found |
| `scripts/arena_v3_red_rewrite_modal.py` | Arena v3 Red R2 rewrites with Granite 8B (L4) | Named only in a `red_search.py` docstring. `arena_v3_spike.md` never mentions rewrites |

### (e) RESULT-NOT-IN-PAPER (48)

| Path | Purpose | Result it backs |
|---|---|---|
| `scripts/reproduce_results.py` | Recompute Nov 4 online metrics (stdlib) | README "Results so far"; `paper/EVIDENCE_MAP.md` E3 (old `final_report`) |
| `scripts/run_open_online.py` | Nov gated online experiment | `runs/open-online-20-2026-11-04` |
| `scripts/analyze_open_online.py` | Nov online metrics and traces | Same |
| `scripts/analyze_memory_transfer.py` | Paired-memory audit | `reports/final_probe_paired_audit.json` (old E8) |
| `scripts/run_ten_study_batch.py` | Ten-study Red/Blue batch | Nov batch |
| `scripts/analyze_ten_study_batch.py` | Nov batch audit | Nov batch |
| `scripts/recover_batch_reviews.py` | Recover failed batch judges | Nov batch |
| `scripts/resume_evaluation.py` | Finish unattempted baseline episodes | Nov baseline |
| `scripts/compare_radgraph_runs.py` | Graph vs no-graph runs | `reports/radgraph_ablation_2026-11-04.json` |
| `scripts/compare_stronger_blue.py` | 2×2 stronger-Blue pilot | `runs/stronger-blue-2026-11-04` |
| `scripts/run_indication_pilot.py` | Indication ablation | `runs/indication-ablation-2026-11-04` |
| `scripts/summarize_indication_pilot.py` | Summarize indication ablation | Same |
| `scripts/build_learning_walkthrough.py` | Learning-pilot transcript | `runs/learning-pilot-2026-11-04` |
| `scripts/build_run_walkthrough.py` | Markdown run walkthrough | Nov runs |
| `scripts/audit_next_experiments_data.py` | Artifact-exposure inventory | `reports/next_experiments_data_audit.txt` |
| `scripts/pilot_medgemma2.py` | MedGemma 2 Blue image-tool pilot | Old `EVIDENCE_MAP.md` E7, E11 |
| `scripts/run_parallel_vlms.py` | Parallel VLM collection (E13) | `runs/vlm-*-2026-12-05*` |
| `scripts/collect_followup_memory.py` | Frozen evidence for E17 | `runs/followup-memory-evidence-2026-12-05` |
| `scripts/resume_followup_assessments.py` | Continue follow-up assessments | E16 resumes |
| `scripts/summarize_followup_experiments.py` | E15–E17 readout | `reports/followup_experiments_results.md` |
| `scripts/summarize_vlm_retry.py` | E13 retry readout | `reports/vlm_retry_results.md` |
| `scripts/analyze_vlm_failures.py` | Summarize a VLM run (library of `summarize_vlm_retry`) | E13 |
| `scripts/build_vlm_coverage_review.py` | Offline VLM coverage packet | `reports/vlm_coverage_review*` |
| `scripts/audit_vlm_gate_sensitivity.py` | Exploratory gate sensitivity | `reports/vlm_gate_sensitivity.md` |
| `scripts/run_s1b_inspector.py` | S1b larger inspector | `reports/s1b_inspector_qwen25vl32b.md` |
| `scripts/analyze_s1b_inspector.py` | S1b comparison | Same |
| `scripts/xrv_infer.py` | R3 TorchXRayVision inference | `reports/r3_xrv_classifier.md` |
| `scripts/xrv_compare.py` | R3 comparator | Same |
| `scripts/judge_v2_build_set.py` | Judge v2 validation set (needs py3.12) | `reports/judge_v2_validation.md` |
| `scripts/judge_v2_core_subset.py` | Judge v2 84-item core subset | Same |
| `scripts/judge_v2_run.py` | Run one judge model | Same |
| `scripts/judge_v2_chair.py` | Judge v2 chair round | Same |
| `scripts/judge_v2_analyze.py` | Judge v2 analysis | Same |
| `scripts/build_s6_packet.py` | S6 clinician packet | `docs/final/S6_CLINICIAN_PACKET.md` |
| `deploy/lingshu_modal.py` | Lingshu-7B Modal RPC worker | E13 VLM matrix (Dec 5) |
| `deploy/maira_modal.py` | MAIRA-2 Modal RPC worker | E13 |
| `deploy/medgemma26_modal.py` | MedGemma 2 26B-A4B Modal RPC worker | E13 |
| `deploy/qwen25vl32b_modal.py` | Qwen2.5-VL-32B worker | S1b; `reports/medgemma27b_access_2026-12-06.json` |
| `src/radarena/batch.py` | Ten-study batch | Nov batch scripts |
| `src/radarena/judge.py` | Post-hoc research judge | `batch`, `recover_batch_reviews` |
| `src/radarena/evaluate.py` | Baseline runner | Nov scripts, `judge`, `learning`, `cli` |
| `src/radarena/learning.py` | Role-private strategy learning (Nov pilot) | `cli` only |
| `src/radarena/structured_blue.py` | Full-report evidence verdicts | `batch`, `evaluate`, `compare_stronger_blue` |
| `src/radarena/attack_validation.py` | Controlled-attribute edit validator | `batch`, `cli` |
| `src/radarena/report_graph.py` | Optional RadGraph extraction | `evaluate`, `resume_evaluation` |
| `src/radarena/medgemma.py` | Optional MedGemma Blue tool | `pilot_medgemma2` |
| `src/radarena/cards.py` | CXR knowledge cards | `judge_v2_run`, `judge_v2_chair` |
| `src/radarena/judge_v2.py` | Judge v2 panel | `judge_v2_*` |

### (f) APP/UI: src/radarena (7)

| Module | Purpose |
|---|---|
| `cli.py` | `radarena` console entry point (`pyproject.toml [project.scripts]`) |
| `live.py` | Live demo launch control |
| `live_runner.py` | Fresh, uncached arena demo worker (subprocess of `live`) |
| `viewer.py` | Local trace observer and Live Arena UI (`viewer_static/`) |
| `viewer_experiments.py` | Read-only adapters for saved runs |
| `outcomes.py` | Display-only arena outcomes |
| `trace_viewer.py` | Static offline trace site |

---

## 2. Near-duplicates

Overlap = order-preserving shared non-blank lines (`difflib.SequenceMatcher`), as a share of each file.

| Family | Files (non-blank lines) | Overlap | Note |
|---|---|---|---|
| **LoRA Modal trainers** | `lora_modal.py` (368), `lat_modal.py` (416) | **95% / 84%** | `lat_modal` is a declared copy plus flip/swap and a vision-merger arm. Prime candidate for one script with flags |
| | `lora_modal.py` vs `mg2lora_modal.py` (366) | 37% / 37% | Declared copy for gemma4. Already imports `SYS`/`build_prompt` and `lora_select` from `lora_modal` |
| | `lora_modal.py` vs `advlora_modal.py` (444) | 34% / 28% | Same training core plus a Red loop |
| **Arena v3 scorer copies** | `scripts/arena_v3_modal_scorer.py` (342) vs `runs/ab-probe-2026-12-06/ab_modal.py` (259) | 73% / **97%** | A copy of the scorer under `runs/` produced Section 10 numbers |
| **Deploy RPC workers** | `deploy/lingshu_modal.py` (139) vs `deploy/medgemma26_modal.py` (136) | **80% / 82%** | Same template, different checkpoint |
| | `deploy/medgemma2_modal.py` (104) vs `deploy/qwen25vl32b_modal.py` (133) | 68% / 53% | qwen25 is "modeled on" medgemma2 |
| | `maira_modal.py` vs `chexagent_modal.py` | 22% / 19% | Model-specific generation code |
| **Eval → LoRA items** | `lora_eval_v4_items.py` (57) vs `eval_v5_lora_items.py` (44) | 37% / 48% | Same item format. Could be one script with `--bank v4/v5` |
| **Eval v4 / v5 runners** | `build_eval_v5.py`, `run_eval_v5.py` | Wrappers, not forks | They import and repoint `build_eval_v4`/`run_eval_v4`. Low risk |
| **R5 v1 / v2** | `run_r5.py` (141) vs `run_r5v2.py` (154) | 31% / 29% | Both cited. v2 adds Modal endpoints. `report_r5` vs `r5v2_report` share 8% / 3% |
| | `run_eval_v4.py` vs `r5v2_eval_v4.py` | 1% / 11% | `r5v2_eval_v4` reuses `run_eval_v4` by import, not by copying |
| **`*_analyze.py`** | `lora_analyze` vs `lat_analyze` / `mg2lora_analyze` / `advlora_analyze` | 5–11% | Not duplicates. `mg2lora_analyze` and `lora_select` import `lora_analyze` |
| **Modal CPU wrappers** | `arena_v3_red_cpu_modal`, `arena_v3_visibility_modal`, `r5v2_orchestrate_modal`, `vision_preflight_modal` | 7–14% pairwise | Same pattern (upload inputs, run in a CPU container), little copied code |
| **Access checks** | `check_medgemma_access` vs `check_vlm_access` | 11% / 16% | Same idea, small files |
| **S4/S5 runners** | `run_heldout_eval` vs `run_crossplay` | 14% / 19% | Shared parts are already in `eval_common` |
| **`analyze_*` (Nov)** | `analyze_open_online` vs `analyze_ten_study_batch`; `summarize_vlm_retry` vs `analyze_vlm_failures` | 9–12% | Different experiments. Not duplicates |
| **ReXGradient** | `rexgradient_modal` (502) vs `rexgradient_bank_modal` (1013) | 4% / 2% | Sequential stages (data, then bank and baselines). Not duplicates |

Summary: the real copy-paste is `lora_modal` → `lat_modal`, the deploy worker template (`lingshu` ↔ `medgemma26`, `medgemma2` ↔ `qwen25vl32b`), and the arena scorer copied into `runs/ab-probe`. The v4/v5 and R5v2 eval code reuses by import.

---

## 3. Proposed tidy layout (proposal only, nothing done)

```
scripts/
  modal/     *_modal.py apps: lora, lat, mg2lora, advlora, scan, rexgradient{,_bank}, r5v2, r5v2_orchestrate,
             arena_v3_{modal_scorer,red_cpu,red_rewrite,visibility}, vision_preflight_modal
  eval/      build_eval_v4/v5, run_eval_v4/v5, eval_v4_tools, eval_common, run_heldout_eval, run_crossplay,
             analyze_heldout_eval, audit_claim_specific_gate, run_s1c_image_swap, run_blind_checklist, checklist_compare,
             compare_r2_vs_s5, gate_error_audit, vision_preflight, build_attack_bank_v3, verify_dataset, download_dataset.sh
  build/     lora_build_data, lora_eval_v4_items, eval_v5_lora_items, eval_v5_arena_c0, lat_build_data, advlora_build_data,
             scan_build_items, mg2lora_probe, r5v2_check_images
  analysis/  lora_{analyze,select,compact,text_baseline}, lat_analyze, mg2lora_analyze, advlora_{analyze,failures,finalize},
             scan_{analyze,compact}, fig_sentence_scan, r5v2_{eval,eval_v4,ev4_analyze,raddino,report}, report_r5,
             rexgradient_report, build_failure_gallery, failure_gallery_raddino_check, severity_weighted_score
  runners/   run_r5, run_r5v2, run_lineages, run_arena_v3
  legacy/    every (c) and (e) script above (Nov online pipeline, Dec 5 E11–E17, S1b, R3, judge v2, S6),
             plus run_vlm_matrix and run_followup_experiments, but only if eval_common stops importing them
deploy/      unchanged, or deploy/legacy/ for lingshu, maira, medgemma26, qwen25vl32b
```

What would break, and what to update:

- **ROOT resolution.** 58 scripts or workers derive ROOT from their own location (`parents[1]`, `.parent.parent`, `_HERE/..`). One more directory level breaks every one of them.
- **Flat sibling imports.** 16 scripts call `sys.path.insert(0, ROOT/"scripts")` or `Path(__file__).parent` and then import siblings by bare name, for example `run_eval_v4` → `build_eval_v4`, `eval_common`, `analyze_heldout_eval`, `run_heldout_eval`, `eval_v4_tools`. `eval_common` imports `audit_claim_specific_gate`, `run_vlm_matrix` and `run_followup_experiments`, so these cannot go to `legacy/` without a shim. A `scripts/__init__.py` package or a path shim would be needed.
- **Tests that load scripts by path** need updates:
  - `tests/test_script_imports.py` (11 names, all `legacy/` candidates, via `SCRIPTS / name`).
  - `spec_from_file_location` / `runpy`: `test_arena_v3_loop.py` (run_arena_v3, also a subprocess call), `test_attack_bank_v3.py`, `test_claim_specific_gate.py`, `test_dataset_verification.py`, `test_followup_summary.py`, `test_followup_experiments.py` (also `deploy/medgemma2_modal.py`), `test_medgemma_pilot.py`, `test_xrv_compare.py`, `test_vlm_matrix.py`.
  - `sys.path.insert(ROOT/"scripts")` plus bare imports: `test_checklist_compare.py`, `test_eval_v4.py`, `test_blue_gym.py`, `test_heldout_eval.py`, `test_r5.py`, `test_run_eval_v4.py`, `test_severity_weighted_score.py`, `test_reasoning_profiles.py`, `test_vision_preflight.py`, `test_s1c_image_swap.py`. `test_text_only_arm.py` and `test_heldout_assessor_override.py` depend on these indirectly through `test_heldout_eval`.
- **Provenance.** 11 run MANIFESTs contain sha256 hashes (for example `prompt_freeze.txt` hashes scripts), and run plans pin deploy-worker sha256 values. Every MANIFEST command line uses `scripts/<x>.py`. Moving files makes the commands stale; contents stay hash-identical only if files are moved unchanged. Cheapest safe option: leave the (a)/(b) files where they are and add only `scripts/INDEX.md`. Or move just `legacy/` after fixing its ROOT lines.

---

## 4. How to invoke Modal

- The system `modal` (`/Library/Frameworks/Python.framework/Versions/3.11/bin/modal`) is **broken**. `modal --version`
  ends in `TypeError: Secondary flag is not valid for non-boolean flag.` (a click/typer version clash). `modal` is not a
  project dependency in `pyproject.toml`.
- Working form, matching 42 docstrings in `scripts/` and `deploy/` and every MANIFEST:
  ```bash
  uv run --with modal==1.7.0 modal run scripts/<x>_modal.py [::function] [args]
  uv run --with modal==1.7.0 modal deploy deploy/<worker>_modal.py   # RPC workers (deploy/)
  ```
- Some scripts run a local Python entry point that calls Modal internally, for example
  `uv run --frozen python scripts/vision_preflight.py …`. Each docstring has the exact command.
- Secrets: workers read the HF token from a Modal secret (default name `radarena-huggingface`; `reports/medgemma27b.md`
  notes `RADARENA_HF_SECRET=huggingface-secret` on this account). Never put tokens on the command line.
