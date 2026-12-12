# CS329Z material applied to RadArena

Read December 5, 2026. These are concrete design implications, not claims that the course validates our radiology system.

## Evaluation Fundamentals & Benchmark Design

Read the full 71-page local deck `~/Downloads/lecture13.pdf`, with focused extraction of pages 28–31 and 60–68. Its title page matches the [course slide link](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf).

The lecture distinguishes the task from the evaluation protocol and discusses Goodhart's law, benchmark durability, fair resource access, reproducibility, error bars and honest test use. Apply this by freezing the candidate set, recording tool/call/token budgets and exact models, retaining all trials, and selecting checkpoints only on development data. Benchmark exact-duplicate checks are insufficient for a patient-disjoint claim. The practical experiment contract is: candidate-report verification request; fixed images and bounded tools as environment; structured verdict or explicit failure as stopping condition; separate code-based provenance checks and clinical validity review as scorers.

Pages 65–68 directly motivate our matched four-arm comparison, full cost/settings report and untouched final-set rule. The current five-study probe cannot substitute for that test.

## LLM-as-Judge & Evaluation Infrastructure

Read the full 88-page local deck `~/Downloads/lecture15.pdf`, concentrating on pages 8–23, 69–82 and 83–88. Its title matches the [course slide link](https://web.stanford.edu/class/cs329z/slides/lecture15.pdf).

The lecture distinguishes code, human and model graders; highlights position, verbosity and self-preference biases; and discusses human calibration and repeated-run reliability. Apply this by using code for exact edit/citation bookkeeping, independent model families for fallible screening, and a blinded qualified clinical sample for image truth. Model agreement is not medical ground truth. Randomize displayed candidates/conditions; save original-report concerns separately from attack validity.

Report expected per-attempt outcomes and all-trials consistency, along with the repeat count. At-least-one success among several attempts is inappropriate as the headline when every verifier output could reach a user. Replayed cached outputs are not new trials. Some slides contain apparent transcription/label errors, so definitions and paper-level claims must be checked against their original references before quoting formulas.

## Memory architecture and multi-agent lectures

The [course schedule](https://cs329z.stanford.edu/) lists Agent Memory Architectures and Multi-Agent Systems, with [lecture 7](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf) and [lecture 8](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf). Their PDFs were not successfully retrieved in this session, so no detailed claim about their contents is attributed here. Read them next for memory-write/retrieval policies and coordination costs. The Blue-only versus joint-learning ablation follows the supplied instructor feedback, not an unverified reading of these decks.

## Changes in the deliverables

The final evaluation protocol now separates architecture, memory learning, attacker adaptation and specialist vision effects. The report draft describes completed exploratory findings and leaves co-evolution benefit unestablished. The demo script shows an error/control pair and a failure case, then explains the missing causal comparison. The preparation status recorded at that time is archived in `docs/archive/planning/READINESS.md`; it is not the current task list.
