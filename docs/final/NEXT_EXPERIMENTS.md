# Next experiments after the VLM runtime repairs

The current six-study probe diagnoses the pipeline; it does not establish
clinical accuracy, a winning image model, or learning. Runtime and formatting
repairs should be separated from changes to the scientific method.

1. **Find the failing stage before adding learning.** On the existing development
   cases, annotate whether the frozen observation mentions the target finding,
   anatomical side, and severity. Give the same assessor a manually checked
   textual observation as a diagnostic oracle condition. If it fails with that
   evidence, fix assessment/localization; if it succeeds only with that evidence,
   the image-evidence interface is the main bottleneck. Source-report text alone
   is not clinical image truth; label this diagnostic accordingly.
2. **Test claim-focused verification against neutral descriptions.** Use MAIRA
   and CheXagent as pragmatic candidates after their completed runtime tests,
   without declaring them superior. Compare a neutral description with a
   report-derived question that explicitly asks whether a finding, side, or
   severity is supported, contradicted, or unassessable. Do not disclose the edit
   log, gold sentence, or expected answer to the model. Fix the same image-call,
   token and crop budgets across arms. Apply both conditions to controls too.
   Log observation coverage, contradictory views, uncertainty, and quote validity.
   Audit the uncertainty policy separately: the current lexical gate can block a
   finding because of a qualification elsewhere in the same observation. Its
   blanket abstentions are a pipeline limitation, not proof of model inability.
   Preserve ungated results and test claim-specific uncertainty handling without
   silently changing the primary endpoint.
3. **Then test memory on a larger held-out set.** Freeze the model and verification
   interface first. Use patient-disjoint studies and at least one held-out error
   family; include unchanged reports. Compare no memory, a generic checklist,
   and learned memory with the same calls. Evaluate each checkpoint on fixed
   attacks. Compare Blue-only learning with joint learning only after this
   baseline works. Preserve all attempted outputs and report invalid/abstention
   rates alongside detection, exact localization/category, and correction.

For a time-limited final demo, prioritize stages 1 and 2 plus a reproducible
small instance. Expand to around 20 held-out studies with repeated inference
only after fixing the interface and confirming the remaining spending budget.
Twenty studies would still be exploratory; repeats do not increase the number
of independent patients. Obtain a qualified clinical review sample if available,
and report introduced errors, source-report disagreements, and disputed cases
separately. A negative learning result with a transparent arena is a valid
outcome; a learning or co-evolution claim needs its own controlled evidence.
