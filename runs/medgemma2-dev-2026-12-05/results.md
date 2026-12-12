# MedGemma 2 one-study development pilot

Completed December 5, 2026. This tests deployment and a fixed source-relative edit/control pair, with empty memory. It is not a learning experiment or a clinical accuracy estimate.

| Blue image inspector | Edited sentence flagged | Unchanged control flagged | Correct laterality category |
| --- | ---: | ---: | ---: |
| Qwen3-VL 30B | 0/1 | 0/1 | 0/1 |
| MedGemma 2 E4B | 1/1 | 1/1 | 0/1 |

Gemini 3.1 Pro Preview planned and assessed in both arms. The fixed edit replaces left with right at s4 in development study 1094. The MedGemma-backed accusation names s4, but labels presence/absence rather than laterality and raises the same type of accusation on the unchanged source. Qwen supports each report's named side. Both methods match the source-relative report label on one of two candidates. The source itself has not been clinically adjudicated.

## Observable issues

The planner names the claimed side in its image question; responses should be tested for anchoring with neutral questions. MedGemma says a single view despite receiving two images; this warrants checking paired-view use and does not prove that a view was ignored. The assessor upgrades “no obvious” findings and stated uncertainty into confident contradictions. Validate image preprocessing and clinical labels before concluding which model is wrong.

## Attempts and runtime

Four accepted episode outcomes followed three failed attempts. Failures were a missing torchvision dependency, a 180-second cold-start timeout and an unsupported diagnostic attribute. Raw attempts, original implementation hashes/source, resume plans and amendments are retained. Latest-outcome metrics in summary.json are accompanied by separate all-attempt accounting; they do not erase the failures.

The L4 worker reached generation with approximately 16 GB allocated. The successful recovery loaded weights in 15.0 seconds; successful generation times were 7.1, 9.6, 8.7, 9.2 seconds. These are successful-recovery measurements, not the initial uncached startup duration. The worker was stopped after completion.

## Cost accounting

The local OpenRouter ledger accounts for $0.09574560 across 15 audited calls, including repeated model-reported cost for cached outputs. This is a conservative local accounting quantity, not a reconciled invoice. Seven Modal attempts contain three technical failures and four successful checks. Actual Modal billing, including startup and idle time, remains unknown; null does not mean free. Current list pricing suggests roughly $0.92/hour for the configured L4 plus CPU/RAM, without asserting a measured GPU bill.

## Reproduction and interpretation

Use the exact checkpoint revision, selected case/image hashes, general-model settings, implementation snapshots and protocol amendments. Run a new directory for a fresh inference replication. Resume keeps the same pair and accepted outcomes, and requires a saved amendment when code or attempt limits change. Do not select a different study because this result is unfavorable.

The next experiments should isolate neutral question construction and uncertainty handling, then compare fixed/learned strategies on new fixed cases. A base Gemma 4 E4B versus MedGemma 2 E4B tool ablation is a useful later test of medical adaptation; it was not run here.
