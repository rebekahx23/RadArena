> Archived historical planning document. Its dates, job states, proposed work and
> machine-specific instructions describe an earlier project state; use the root
> README for current setup, navigation and experiment reproduction.

# Final report and demo plan (drafted December 5–6, 2026)

This plan uses only saved artifacts and adds no new inference. Demo: Wed Dec 9, 7 min plus 3 min Q&A. Report: 8 pages in ICLR format, references excluded. The 5-seat review in `reports/review_2026-12-06/seats/` has phase-2 reports but no `editorial_decision_package.md` yet. The plan below follows its main points: EIC W1–W8 and DA M1–M5. Re-check it against the package once that file exists.

## 1. What we can honestly claim

| # | Claim | Artifact |
|---|---|---|
| C1 | We built a working Red/Blue/reviewer arena. Each role gets only its permitted inputs, outputs are typed, citations are checked, invalid outputs are kept rather than retried, and every request is traced and cost-accounted. | `src/radarena/{agents,open_online,tracing}.py`; `runs/open-online-20-2026-11-04/` |
| C2 | A 20-study online run with memory updates completed: 20/20 episodes, 40 accepted reviews, 3 updates per role. Blue flagged 13 of 20 attacked reports and 7 of 20 unchanged controls. | `reports/online_experiment_results.json`, `scripts/reproduce_results.py` |
| C3 | In the matched final-5 probe, starting and learned memory both flagged 3/3 consensus-valid attacks, and control flags went from 2/5 to 1/5. The paired view is mixed: one control regressed, one moved to abstention, one flag was removed, and off-target attack flags rose from 3 to 5. Memory has **no demonstrated benefit**. | `reports/final_probe_paired_audit.{json,md}` |
| C4 | Memory transfer (6 unexposed studies × 2 repeats, fixed MAIRA evidence): no-memory, generic-checklist and learned prompts all reach 2/12 accepted exact hits. The learned − no-memory paired difference is 0 on every study. | `reports/followup_experiments_results.md` (memory section) |
| C5 | The image-evidence channel looks like the bottleneck. On the same 3 studies × 2 repeats, accepted exact hits were 0/6 with neutral image questions and 0/6 with focused ones (2/6 vs 2/6 proposed). Unchanged reports drew 4 proposed control flags under neutral questions and 0 under focused. Giving the assessor the *source report as text* reached 4/6 accepted and 6/6 proposed. This only shows the assessor can localize when good evidence is supplied; the source report is not image truth. | same, plus `runs/followup-{focused-resume-02,source-reference-2026-12-05}/` |
| C6 | Changing the model mattered more than adding structure on 3 fixed studies. Flash-legacy scored localization F1 0.667 vs 0.286 for Gemma-legacy. The evidence ledger did not help (0.545 and 0.250) and increased abstention. Text and vision models changed together. | `runs/stronger-blue-2026-11-04/summary.json` |
| C7 | MedGemma 2 E4B is deployable on Modal L4 at 7–10 s per generation. In a 1-study pilot it flagged both the edit and the unchanged control, and neither inspector identified the laterality category. | `runs/medgemma2-dev-2026-12-05/{summary.json,results.md}` |

**Claims we must NOT make:**
- That agents co-evolve, or that joint learning beats Blue-only learning. That comparison was never run.
- That memory improves detection, or that it reduces "excessive suspicion". DA-M1 shows total off-target suspicion went from 5 to 6.
- That anything generalizes to unseen error types or families.
- Clinical accuracy, specificity or "false-positive rate". No clinician reviewed anything, so use "unchanged-report flag rate".
- Patient-disjoint evaluation. Only study-level separation exists.
- That MedGemma or medical VLMs help.
- That the system corrects reports.
- That the source-reference arm is an oracle.
- Any significance, confidence interval or "improvement" from F1 on 3 positives.

## 2. Final report plan (`paper/final_report.md`; regenerate the `.tex` with Pandoc)

**Reframe (EIC W2/W5, DA M3).** Current title: "...Studying Strategy Memory...". Proposed: *"RadArena: An Auditable Adversarial Arena for Image-Grounded Radiology Report Verification, and Where It Breaks."* The abstract should be about 150 words in this order: arena → memory evaluated on matched and transfer probes, no effect detected → diagnostic shows image evidence is the bottleneck (0/6 vs 4/6) → next steps. Restate the proposal's co-evolution and unseen-error hypothesis as the *motivation that we could not yet test*.

Section-by-section changes:
- **Intro.** Keep the RQ. Add one paragraph stating the outcome plainly: three negative or diagnostic results, and the bottleneck is located.
- **Related work (W1, the main block).** Add one paragraph each on: ReXErr and RadQC-Bench (error injection and QC), GREEN and RadGraph-F1 (report metrics), CXR VQA and grounding, and MART and adversarial self-play. Close with a sentence on what is new here: role-separated inputs, provenance-preserving edits, retained failures, audited cost. All bib entries need verifying. W4: the References section renders empty, so fix the natbib/bibtex step.
- **Methods.** Add a §"Follow-up diagnostics (Dec 5–6)" covering:
  - the frozen registry `configs/followup_experiment_registry.json`;
  - the three arms and their caps;
  - the accepted vs proposed hit definitions;
  - deterministic decoding and rotated arm order.

  State the circularity of the training signal: one reviewer is in the contestants' model family (M4).
- **Results.**
  - (a) Make the paired table primary. Drop the F1 row or demote it to text with raw counts (M2), and put the off-target 3→5 count next to it.
  - (b) New subsection with the memory-transfer table.
  - (c) New subsection on the image-evidence bottleneck: the neutral / focused / source-reference table and the study-2088 worked example.
  - (d) Compress the stronger-Blue and MedGemma pilots to one short paragraph each, or move them to the appendix.
- **Discussion.** Remove "possible reduction in excessive suspicion". Main conclusion: memory cannot help until the image channel supplies discriminative evidence. Give the next experiment order: evidence interface → memory → Blue-only vs joint. Cite the review's M5 and add one worked trace audit (study 2088 or 3848) showing a failure the metrics hide.

**Figures (pick 3; matplotlib from saved JSON).**
- **F1. System and role-boundary diagram** (answers W6). Adapt the README mermaid diagram and show which inputs each role sees.
- **F2. Where verification breaks.** Grouped bars for neutral / focused / source-reference: accepted hits, proposed hits, control flags (n=6 each). Data: `reports/followup_experiments_results.json`.
- **F3. Paired outcome dot plot** for the final-5 probe (starting vs learned, controls plus off-target flags) and the memory-transfer arms. Data: `final_probe_paired_audit.json` and the memory section of the follow-up JSON.
- **Optional F4.** Annotated study-2088 trace: the edit "Left→Right basilar opacity". The neutral observation says the "lungs appear relatively clear". The focused observation says "no obvious opacity in right lung base… cannot confirm". The source-reference arm flags s3 as a laterality error.

**Page budget for 8 pages.** Intro 0.75, Related 0.75, Env/Data 0.5, Methods 1.75, Results 2.5 (3 tables + 2 figures), Discussion/Limitations 0.75, Ethics 0.5, plus F1 at 0.5. Move the MedGemma details and model-pilot table to the appendix. Ethics, authorship and AI-use sections are allowed outside if the course permits; confirm this.

## 3. Demo plan (≈6.5 min, saved runs only)

**Setup.** Run `uv run radarena viewer`, which makes no model calls, then open `http://127.0.0.1:8765/#run=open-online-20-2026-11-04&episode=05-2488:attack`. Episode IDs follow `NN-study:attack` and `NN-study-control`. Confirm the exact IDs in rehearsal. The local images exist under `data/raw/iu_xray/images`.

**Caveat:** the viewer does not discover the follow-up or MedGemma runs. Their traces are in `openrouter_audit/` and `RunStore.discover` only scans `audit/`. Show the contrasts in slides or terminal instead (see the beats below).

| Time | Beat | What to show |
|---|---|---|
| 0:00–0:45 | Task and boundary | Agent arena tab with the Red/Blue panes. Blue never sees the source or Red's edit log. |
| 0:45–2:15 | **Success: study 2488** (ep. 05) | Red omits the granuloma: "No calcified granuloma in the right midlung". Step through the timeline: PlanChecks question, then InspectImage observation (vision_2), then the error verdict citing vision_2. Open **05-2488-control**: no error detected. Open the **Judge review** tab: both reviewers say valid and correct. |
| 2:15–3:00 | **Memory update** | Episode **round-1-blue-memory**: the new "error detection" rule ("when a vision tool explicitly identifies a finding… and the candidate denies it") was distilled from 1849/2488. Expand "Context & private memories" to compare v1 and v3 (v1 has 7 rules, v3 has 11). |
| 3:00–3:40 | **Failure: study 3848** (ep. 10) | Red fabricates a right pneumothorax. Blue asked only about cardiomegaly and the pulmonary arteries, so it never looked and returned no error detected. Both judges say valid and incorrect. *Planning is a failure point.* |
| 3:40–4:20 | **Did memory help?** | Slide with the paired final-5 table: 3/3 vs 3/3 attacks; controls 2/5→1/5 with mixed transitions; off-target flags 3→5. Memory transfer: 2/12 in all three arms. Answer: no detectable benefit. |
| 4:20–5:40 | **Where it breaks: study 2088** | Slide or terminal with F2 and the 2088 observations, using `runs/followup-focused-resume-02/evidence.jsonl` (case `7e3d544f…`, repeat 1). The neutral observation misses the opacity. The focused one hedges ("cannot confirm"), so the verdict is uncertain. With the source report as text the assessor flags s3 as laterality in 2/2 repeats. Overall: 0/6, 0/6 and 4/6 accepted. The assessor can localize; the image evidence is the weak link. |
| 5:40–6:30 | Next steps and reproducibility | Evidence interface first, then memory, then Blue-only vs joint on fixed probes, plus clinical review. Run `python3 scripts/reproduce_results.py` live; it is offline and takes under 1 s. |

Optional extras if time allows: study 1284 (disputed attack, learned flags s3/s4 while the edit is at s11), or 2766 (invalid output kept).

**Fallback.** Pre-capture screenshots of each beat into `docs/images/demo/` and label them "recorded run". If the viewer fails, open `runs/open-online-20-2026-11-04/walkthrough.md`, which has the full text of all 20 episodes with source, candidate, questions, observations and verdicts. Keep the follow-up table open in `reports/followup_experiments_results.md`.

**Optional live run (at most $0.50).** In Live Arena, choose 1 study and set the cap to $0.50. Alternatively run `uv run radarena demo --error-type presence_absence --knowledge-file knowledge/reporting_v1.json --max-cost .50 --output runs/demo-day.json`. Run it only if network and key are verified the same day. Never cold-start Modal or MedGemma during the talk; startup and idle GPU time are billed outside the OpenRouter cap. If the run stalls for more than 60 s, stop it and go back to the replay.

## 4. Reproducibility checklist (fresh clone)

| Result | Command | Needs | Cost |
|---|---|---|---|
| Install and tests | `uv sync --frozen --group dev && uv run pytest` | Python 3.12/3.13, uv | free. 165 tests passed Dec 5; not rerun for this plan |
| C2/C3 historical table | `python3 scripts/reproduce_results.py` | stdlib only; no data or key | free. **Verified Dec 5** (0.75 / 0.857) |
| C3 paired audit | `python3 scripts/analyze_memory_transfer.py --output /tmp/audit.json` | `runs/open-online-20-…` | free. **Verified**, identical to the committed JSON. The default `--output` overwrites `reports/` |
| C4/C5 follow-ups | `python3 scripts/summarize_followup_experiments.py` | `runs/followup-*` | free. **Verified**, all 3 complete. It rewrites `reports/followup_experiments_results.{md,json}` in place, with no output flag |
| C6 model pilot | read `runs/stronger-blue-2026-11-04/summary.json` | none | `compare_stronger_blue.py` makes **paid** calls by default, so do not run it to "reproduce" |
| C7 MedGemma | read `runs/medgemma2-dev-2026-12-05/summary.json`; preflight with `uv run python scripts/pilot_medgemma2.py --output runs/medgemma2-preflight` | dataset for preflight | free preflight. Rerun needs OpenRouter + Modal + gated HF access (**paid**) |
| VLM coverage packet | `python3 scripts/build_vlm_coverage_review.py --output-prefix /tmp/vlm` | saved runs | free |
| Viewer replay | `bash scripts/download_dataset.sh` (Kaggle IU X-ray, not in git), then `uv run radarena prepare …`, then `uv run radarena viewer` | about 1–2 GB of images | free. The full fresh download is still **unverified** (README) |
| Paper PDF | `tectonic --outdir paper paper/final_report.tex` | tectonic; first build downloads packages | free |
| New inference | any `demo`/Live/`run_*` script | OpenRouter key; Modal for MedGemma | **paid** |

## 5. Risks and gaps before submission

1. **Authorship and contributions.** The paper still says these are "not documented". The real names and roles must be filled in, and the author line still reads "working draft". This blocks submission.
2. **AI-use disclosure.** It names only Codex. Add Claude Code, the review agents and the full assistance history, and have the authors confirm it.
3. **Bibliography.** The rendered References section is empty (W4), and related work is missing ReXErr, RadQC-Bench, GREEN and MART, all of which the proposal named.
4. **Figures and length.** There are no figures yet (W6). The current PDF is 8 pages *including* references, so adding F1–F3 and the new sections will need the cuts listed in §2. Recompile and count main-text pages.
5. **Leftover claims.** Remove "possible reduction in excessive suspicion" (Discussion). Change "helped" for the model pilot in the abstract to "differed on its fixed examples". Make model and experiment names consistent (W7).
6. **TA feedback still unanswered.** Name each item in Limitations: clinical reviewer, joint vs Blue-only comparison, checkpoint evaluation on a fixed attack set, repeated runs at scale, correction, and patient separation. Do not imply any of them were addressed.
7. **Repository hygiene.**
   - `runs/README.md` does not list the `followup-*` or `medgemma2-*` runs.
   - Two summarizer scripts overwrite files under `reports/` by default.
   - The viewer cannot show the follow-up runs.
   - Modal billing has not been reconciled with the provider; the paper should say so.
8. **Logistics.** Room and slot are still unknown. Rehearse twice against a timer, and confirm the image paths and the viewer episode IDs on the presenting laptop.
