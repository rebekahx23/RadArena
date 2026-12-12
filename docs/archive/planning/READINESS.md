> Archived historical planning document. Its dates, job states, proposed work and
> machine-specific instructions describe an earlier project state; use the root
> README for current setup, navigation and experiment reproduction.

# Final preparation status — December 5, 2026

Demo Day is Wednesday, December 9, 3:30–6:30 p.m. Pacific. The supplied PDF specifies seven minutes presenting plus three minutes of questions. The course report requirement is eight pages in ICLR format, with references outside the page limit. Specific room/slot and final report submission timestamp still need confirmation from the course.

## Prepared

- [Working report](../../../paper/final_report.md), [ICLR-style PDF](../../../paper/final_report.pdf), [LaTeX source](../../../paper/final_report.tex), bibliography and separate evidence map. Eight pages total including references in the current draft; no claim that it is the final eight-page submission. Author/contribution confirmation and substantial final evaluation remain outstanding.
- [Seven-minute demo script and rehearsal plan](../../final/DEMO_SCRIPT.md), grounded in saved results and explicitly labelled future work.
- [Matched evaluation protocol](../../final/EVALUATION_PROTOCOL.md) addressing both rounds of instructor feedback: direct/frozen/Blue-only/joint conditions; fixed probes; equal resource ceilings; disputes, original-report concerns, uncertainty and repeated trials.
- [CS329Z connections](../../final/COURSE_CONNECTIONS.md) from the locally available evaluation and judge slide decks. Memory and multi-agent slide PDFs remain a follow-up reading task, not verified sources for new claims.
- [MedGemma 2 Modal adapter and setup](../../final/MEDGEMMA2_MODAL.md). Optional inspector injection leaves existing defaults intact. One-study frozen development pilot uses Gemini 3.1 Pro Preview as the shared text model and Qwen3-VL 30B as the general image tool; its medical tool checkpoint is pinned in `configs/medgemma2_pilot.json`.

## Checks completed

- All 165 offline tests passed after the adapter and pilot edits.
- The deployment definition imported successfully with Modal 1.7.0; no deployment or GPU call was triggered.
- Offline preflight verified one real development attack/control pair and image hashes, with no model calls.
- Saved metric recomputation reproduced the historical final-probe F1 values .750 and .857142857, with unchanged attack detection 3/3 and control flags 2/5 versus 1/5.
- The official ICLR 2026 template was downloaded, the draft compiled, and all seven pages rendered and visually inspected. Citations received an independent check, with the Reflexion conference author list corrected.
- Modal CLI authentication works. The user created `huggingface-secret`; a CPU-only remote check successfully downloaded the pinned gated checkpoint configuration. No token was exposed. The full GPU container built successfully, but Modal blocked L4 deployment until a payment method is added. No GPU or OpenRouter inference ran; the failed GPU app and completed CPU check are stopped.

## Immediate next action: one authorized experimental run

The user selected stronger general agents plus a MedGemma image tool, then authorized one experimental run hosted on Modal. Checkpoint authorization is now verified using the user-created `huggingface-secret`. Cloud inference is waiting for a Modal payment method, which the service requires for L4 deployment. The user has been informed and asked to confirm billing setup. Do not change billing settings, purchase credits, ask for a token in chat or write it to tracked files.

After the user confirms billing setup: deploy the already-built worker with `RADARENA_HF_SECRET=huggingface-secret`, perform one development pair using the pinned revision and two paired image-tool arms, retain failed attempts and actual costs, inspect observations and any truncation, and stop the deployed app. A fresh cloud build can expose dependency or L4 memory problems; no remote compatibility or quality result is yet established. Do not expand the run automatically.

## Work still needed for the final paper

1. Audit study/patient exposure and freeze a final set. The existing benchmark's `test` label and exact duplicate checks do not prove patient-disjoint or untouched evaluation.
2. Train matched Blue-only and joint conditions from the same initial state; document training/model/feedback lineage. Existing online checkpoints do not supply both conditions.
3. Implement and test a final runner with fixed two-check ceilings, matched checkpoints and independent repeats. The existing generic evaluator defaults to three checks. Add study/patient-clustered uncertainty analysis over repeated paired outcomes.
4. If available, obtain blinded qualified clinical review of a prespecified sample. No clinician has been contacted or reviewed cases in this work. Separate invalid/disputed edits, introduced errors and possible original-report issues.
5. Reconcile remaining project budget across OpenRouter and Modal before expanding beyond the one-study pilot. The historical $10 cap does not imply available balance.
6. Replace the draft's exploratory tables only with completed final evidence; add clear figures, error analysis and all-attempt denominators. Correction accuracy and co-evolution benefit are currently unestablished.
7. Confirm all authors, outside collaborations, contributions and complete AI-use history. Finalize required ethics/authorship/disclosure sections, page count, bibliography and submitted repository link.
8. Verify the README quickstart from a fresh source copy with one new inference task. Saved-output metric arithmetic and mocked tests are insufficient substitutes for that reproducibility check. Rehearse the demo with a real saved episode/control/failure and the assigned logistics.

## Suggested order before Demo Day

December 5: checkpoint access and one bounded cloud pilot; choose the model/tool only from development evidence. December 6: freeze matched protocol and finish exposure audit/training conditions. December 7: execute the budgeted matched evaluation and analyze all outcomes. December 8: complete the paper, final figures, README verification and timed rehearsal. December 9: verify room/slot, bring saved replay fallback and attend assigned peer-review presentations. This is a proposed work sequence, not a scheduled automation or a claim these steps are complete.

## Completed pilot and independent review update

The user cleared Modal billing. The one-study pilot completed four accepted report outcomes with three technical failures retained. MedGemma flagged both the edited sentence and unchanged control; Qwen flagged neither. Both methods matched one of two source-relative report labels, and neither identified the laterality category. L4 reached generation at about 16 GB allocated and generated each successful observation in 7–10 seconds. The app is stopped. Actual Modal charges remain unreconciled. See `runs/medgemma2-dev-2026-12-05/results.md`.

Three independent agents audited evaluation, runtime and paper/demo gaps. The consolidated review is `APPROACH_REVIEW.md`. An offline paired audit revealed mixed control transitions and additional source-sentence flags; results are in `reports/final_probe_paired_audit.json`. The paper and demo draft now include these findings. Memory format export, introduced-error-aware promotion, frozen blind validity labels, repeat-aware analysis, worker build attestation and an exclusive run lock remain outstanding.
