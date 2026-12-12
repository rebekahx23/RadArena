# Final evaluation protocol draft — December 5, 2026

Status: proposed protocol, not a completed experiment. Instructor feedback is the primary design constraint. Freeze a dated protocol and source commit before evaluating final cases. The MedGemma compatibility pilot is a separate development experiment.

## Questions and primary contrasts

Does learned Blue memory improve report checking on new studies when the model and image tool are fixed? Does adapting Red add benefit beyond Blue-only learning? Does a specialized image tool help independently of learning?

| Arm | Training | Evaluation |
| --- | --- | --- |
| Direct image verification | None | Existing direct VLM baseline, fixed model and images |
| Frozen Blue agent | None | Starting memory, focused image tools |
| Blue-only learning | Update Blue; freeze Red policy and memory | Freeze the resulting Blue checkpoint |
| Joint learning | Update both Red and Blue | Freeze the resulting Blue checkpoint |

Primary memory contrasts: Blue-only minus frozen Blue, and joint minus Blue-only. Compare each against direct verification. Do not infer co-evolution from early-versus-late online win rates. Joint learning must improve against the same fixed probes before making a benefit claim.

Both learning conditions start from the SAME initial Red/Blue checkpoints and use the SAME ordered training studies, training rounds, feedback gates, model versions, image access, and update limits. Freeze Red generation settings and starting memory in Blue-only training. Generate and save its training attacks before Blue updates. Joint Red may generate different attacks: that difference is part of the treatment, but it must never change final evaluation inputs. Log training costs and rejected attacks separately. Hold attempted training episodes and upper tool budgets equal; report actual valid training support, which may differ.

## Data and leakage audit

The current frozen benchmark contains 50 train, 20 dev, and 30 test STUDIES, each with a corruption and unchanged control. The existing patient grouping is unverified. Exact report and image deduplication is already implemented; this does not prove patient separation.

Before calling a final set held out, inventory study IDs, report hashes, image hashes, and available patient identifiers against every training/update/calibration artifact and historical evaluation. The existing `test` label alone is insufficient evidence. Remove previously exposed items before viewing their new outcomes, record counts/reasons, and freeze a replacement manifest if needed. Keep all views and reports for a verified patient in one split. If patient identifiers cannot be established, explicitly report study separation and unresolved patient overlap; do not claim patient-disjoint evaluation.

Use development data to choose the tool, prompts, thresholds, memory policy, and checkpoint rule. Freeze these before final testing. Target all 30 eligible test studies; the final count depends on the exposure audit. Include each unchanged source report. Keep original-source concerns separate from introduced changes.

A second generalization test should hold out an error FAMILY during all training and development. Proposed family: severity. Existing memories have seen multiple categories, so they cannot support an unseen-family claim. This requires fresh training restricted to presence/absence and laterality, and an exposure-audited severity test slice. If that cannot be completed, omit the claim rather than relabel existing results.

## Fixed probes and checkpoints

Freeze development attacks and controls before training. Save Blue checkpoints at initialization and after each scheduled update in BOTH learning conditions; evaluate every checkpoint on identical development probes with no feedback returned to training. Select the checkpoint using a preregistered development criterion, then run final test once per registered repeat. Never select the best test checkpoint.

Final attacks must be generated/frozen independently of the learning trajectory before final evaluation. Source reports, images, indications and candidate wording are identical across arms. Retain invalid, disputed and rejected attack counts; do not silently replace them until each arm has enough successes. A separate fixed Red versus learned Red comparison can measure attacker progress against a frozen Blue checkpoint, with validity-adjusted success and no-op rates reported.

## Matched inference budgets

Use one general model for planning/assessment and one image model across the four PRIMARY arms. Keep images/resolution, indication context, reference pack, generation caps, temperature, repair policy and retries fixed. Use at most TWO image checks per Blue episode and the same token/time ceilings. Direct verification uses its standard one image call; describe the comparison as a shared upper resource budget, not identical realized compute. If an equal-compute direct baseline is added, preregister the extra calls and deterministic aggregation; do not choose the best response after seeing labels.

The current generic `evaluate` command defaults to THREE Blue checks. A final matched runner must explicitly support and record the two-check setting before using it for these comparisons. The new MedGemma pilot already pins two checks. Do not present the generic command's defaults as this completed protocol.

Keep specialist-tool testing separate: first compare the same frozen Blue agent with its general image tool versus MedGemma 2, then repeat the four-arm memory comparison with the selected tool held fixed if budget permits. Do not change the tool only in the learned arm. The new pilot substitutes only Blue's inspector; Red and the direct baseline retain their original image model.

## Repeated runs and uncertainty

Target THREE registered, fresh inference repeats per candidate/arm, with the same case/arm order schedule across repeats and all failures retained. Clear or isolate response caches and record seeds/sampling settings. Cache replay is not an independent repeat. Under deterministic decoding, record that repeats measure backend variability rather than new sampled reasoning. Independently trained memory seeds, if run, are an additional axis and must be distinguished from inference repeats.

At 30 studies, two candidates, four arms and three repeats, the target is 720 verification episodes, excluding checkpoint probes and training. Measure pilot costs first; this is NOT authorization or a prediction that it fits the historical $10 project cap. If only fewer repeats fit, freeze the reduced design before outcomes and report the reduced scope. Never report the luckiest run. Use study-clustered paired bootstrap intervals for arm differences, retaining all attack/control/repeat records for a sampled study; if verified patient IDs exist, cluster by patient. With only one trained trajectory per condition, intervals do not capture training variability.

## Outcomes and denominators

Report all planned studies/candidates/attempts, completion and invalid-output rates, uncertainty/abstention, and decision coverage first. For adjudicated valid introduced errors, report detection recall separately from precision and sentence/category localization. Uncertainty on a valid attack is a non-detection for recall; it remains a distinct status. Runtime failures remain in attempted denominators and also get a separate conditional-on-completion table.

For controls, report unchanged-report flag rate. Call it clinical false-positive rate only for the subset clinically confirmed to be correct. For attacked candidates, separate flags on introduced errors, flags on unchanged sentences, and original-report concerns. A flag anywhere in an attacked report is not necessarily detection of the introduced error.

Primary success requires improved introduced-error detection/localization without an unacceptable rise in control flags; preregister any allowed tradeoff on development data. Report TP/FP/FN counts, category slices and 95% intervals alongside summaries. Report correction accuracy only if a correction module and independent correction labels are actually implemented; current evidence is detection/localization, not correction.

Report disputed attacks in their own table with all arm decisions, reviewer reasons and counts. Show consensus-conditioned metrics with their smaller denominator AND all-attempt outcomes; if expert review is unavailable, call labels model-consensus labels. Include simple sensitivity bounds treating disputed attacks as valid versus invalid, clearly labelled assumptions. Do not resolve disagreements by whichever label improves a result.

## Clinical review packet

Recruitment/contact requires the researcher's action; no clinician has been contacted by this work. If a qualified reviewer is available, sample before looking at condition-level results: target 12 studies/24 paired reports, stratified across error families and including disputed/uncertain cases. A disagreement-enriched sample must not be used to estimate population agreement without weighting. Preserve a randomly sampled core and report enriched slices separately.

First show images and each report in blinded, randomized order and ask about image support. Then reveal the source/candidate pair to distinguish a newly introduced error from a possible pre-existing source error. Record valid / invalid / indeterminate edits, image-supported / unsupported / indeterminate Blue accusations, location/category, source-report concerns, confidence and reviewer qualification. Keep experimental condition, memory state and model identity hidden. Obtain permission before naming a reviewer. Report sample counts and judge/expert agreement, not only adjudicated final labels. No expert review is currently documented.

## Cost, provenance, and readiness gates

Preserve exact case and image hashes, implementation snapshots, memory lineage, model revisions, generation settings, prompts, rejected outputs, retries and per-stage timing. Separate known provider costs, unknown reserves and actual reconciled Modal bills. Modal loading/idle time is billable; an OpenRouter `--max-cost` guard does not cover it. Limit worker count, output size, request count and lifetime, but do not represent these as a strict dollar cap.

Before final execution: finish exposure/patient audit; train both learning conditions with traceable lineage; freeze checkpoints/probes; implement two-check matched runner and study-clustered multi-repeat analysis; validate clinical-review rubric if expert access exists; reconcile remaining budget. These are outstanding work, not completed results.

## Corrections from the independent approach audit

Freeze attack validity in a separate, arm-blind pass before evaluating verifier outcomes. That pass receives images/source/candidate, with Blue outputs and Red's rationale hidden. Score each arm's accusations separately against the locked labels. Add a frozen handwritten checklist control, matched approximately for rule count and prompt length, to the memory-transfer analysis. A learned-memory gain against an empty prompt alone does not show that feedback-derived rules outperform generic advice.

Promotion and checkpoint-selection endpoints must require detection of an annotated introduced error, not any report-level accusation. Preserve unrelated/source-report flags separately. The existing online promotion gate does not meet that endpoint yet. Add an explicit hashed export between categorized online memory and the generic verifier; keep all active rules and role boundaries. Do not silently truncate to satisfy the old five-rule loader.

The joint-versus-Blue-only contrast identifies the total training-curriculum effect. Reserve stronger claims about reciprocal adaptation for an additional replay-curriculum control or suitably narrower evidence. Describe error-family transfer as absence from adaptation episodes when the family is already taught in shared instructions. All repeated trials require immutable repeat/attempt IDs; latest-outcome resumption summaries are not all-attempt or multi-repeat analyses.
