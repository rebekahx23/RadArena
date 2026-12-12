# Final demo draft — Wednesday, December 9, 2026

Session: 3:30–6:30 p.m. Pacific, per the supplied course requirements. The assigned room and individual slot are not yet known. The attached specification gives **7 minutes presenting + 3 minutes questions**. This is a rehearsal script and visual plan, not a finished slide deck.

## 0:00–0:40 — Show the task

Visual: one real saved candidate report beside its X-ray, with one changed sentence highlighted only in the organizer view.

“RadArena asks whether an agent can identify report claims that conflict with the image. Red changes a report; Blue checks the candidate using focused image questions. We are studying verification strategies, not deploying an autonomous clinical reader. A flag on a correct report can be harmful, so we include unchanged controls.”

Do not reveal the source or Red's private changes in Blue's displayed input panel. Briefly define Red, Blue and a control before using those names repeatedly.

## 0:40–1:25 — Show the architecture and boundary

Visual: the existing README architecture diagram, simplified to source/images → Red → candidate → Blue image checks → structured verdict; model review → separate memories.

“Blue receives the candidate, images and its own strategy memory. It does not receive the source report or Red's private edit log. The controller checks sentence and tool citations. A valid citation proves that a referenced observation exists; it does not prove the observation is clinically right. Learning here updates bounded textual strategies, not model weights.”

## 1:25–3:10 — Replay a completed episode and its control

Open Historical runs in the local viewer before presenting. Select a real saved episode after checking image paths and the actual verdict. Show: candidate, focused question, returned observation, final flag and cited evidence. Then show its unchanged control. Pick the specific case only after inspecting it; do not invent a successful example or label an unreviewed image as clinically confirmed.

Narration: “Here is the actual question Blue asked, the image-tool response and the evidence it cited. Now compare the unchanged source report. This tells us whether Blue detects the change or is simply becoming more suspicious.”

Show a real uncertainty/false-alarm/disputed example as well. Distinguish an allegation about an unchanged sentence from detection of the introduced edit. If the model response is wrong or ambiguous, say so directly.

## 3:10–4:20 — Show measured results and limits

Visual: final-five probe table from `paper/final_report.md`, always with denominators visible. Starting/learned: valid attacks flagged 3/3 and 3/3; controls flagged 2/5 and 1/5; conditional detection F1 .750 and .857.

“Both memories flagged the same three consensus-valid attacks. The apparent improvement comes from one fewer flag on five unchanged controls. This is promising but small. Model reviewers disagreed on other attacks, and the result does not establish clinical accuracy or a general learning benefit.”

If the expanded comparison is completed before Demo Day, replace this visual and narration with its frozen results, intervals and all-attempt denominators. Do not present planned experiments as completed. Keep the historical table in backup material.

## 4:20–5:30 — Explain the causal comparison

Visual: four rows: direct image verifier; frozen Blue; Blue-only learning with fixed Red; joint Red/Blue learning. A fixed attack/control column feeds all four. Show identical models, image tools and resource ceilings.

“The final comparison asks whether memory beats both direct verification and the same agent without learning. To test whether adapting Red helps, we compare joint learning with Blue-only learning. Every checkpoint faces fixed probes so changing attack difficulty cannot masquerade as Blue's progress.”

If still pending, call this the registered next experiment. Do not call the historical online run proof of co-evolution.

## 5:30–6:15 — Show the MedGemma experiment status

Visual: Blue inspector adapter and paired pilot plan, or actual verified pilot outputs if available.

“MedGemma 2 is a separate image-tool experiment. We keep the planner and candidate fixed and change the inspector. Its medical specialization is a reason to test it, not evidence that it improves this task.”

For the completed one-study pilot: “The L4 deployment works. The medical-tool condition flagged both the edit and its unchanged control, so this example shows a sensitivity-versus-suspicion tradeoff rather than established improvement.” Do not run a cold model download during the presentation or imply the existing Live Arena UI selects the new tool.

## 6:15–7:00 — Show reproducibility and one limitation

Visual: repository URL, `python3 scripts/reproduce_results.py`, and one trace. State the actual known limitation most relevant to the final evidence, including absent clinical review if still true.

“The repository preserves configurations, predictions and cost accounting. This command recomputes the saved metrics without an API key; it does not rerun inference. Our most important remaining validation is a larger matched comparison and qualified clinical review of attack and detection labels.”

Finish before seven minutes. If multiple authors are confirmed, assign speaking segments before rehearsal; do not invent team members.

## Three minutes of questions: prepared answers

- **Did learning improve detection?** In the historical matched probe, attack detection was unchanged; one fewer control was flagged. Use new matched results only after they exist.
- **How do you know Red is wrong?** Exact edits establish provenance; model reviewers provide fallible labels. Only a qualified review can strengthen image-truth claims. Report disputes and original-report issues separately.
- **Why two agents?** Joint adaptation is a hypothesis. Blue-only versus joint learning on identical frozen probes tests whether it adds value.
- **Why MedGemma?** It is a medical multimodal candidate. Evaluate its incremental benefit with the same planner and resource ceiling.
- **Can you correct reports?** Current evidence measures detection/localization. There is no independently evaluated correction claim.
- **Are test patients separate?** Study separation and exact duplicate checks exist; patient identity is currently unverified. Do not overstate this.

## Rehearsal and fallback

Before the session: verify the README install/run path in a fresh copy, data image paths, local viewer, selected historical episode/control/failure, screen size, network and any cloud warm-up cost. Keep the metric command ready in a second terminal. Rehearse twice with a timer, including switching between the viewer and results. Keep screenshots of inspected completed episodes as a clearly labelled replay fallback; keep report excerpts consistent with dataset terms. No keys or private feedback should be visible.

If live calls fail, stop retrying and show the saved trace, explicitly saying it is a recorded run. A replay demonstrates observable artifacts; a screenshot is not a new evaluation. The specification says live presenters do not submit a recording; this local fallback does not change course submission requirements.

## Updated historical result narration

Show the five-row paired-control table from `reports/final_probe_paired_audit.md`. The net 2/5 to 1/5 reduction includes uncertain-to-error, error-to-uncertain and error-to-no-error transitions; two controls remain unflagged. Say explicitly that this is mixed behavior, with decisive control coverage 4/5 in both conditions. The completed specialist pilot is saved at `runs/medgemma2-dev-2026-12-05`; use it to show leading questions and uncertainty propagation, not to claim learning or clinical accuracy.
