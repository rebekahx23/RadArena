# Run hygiene (December 6, user request)

User, 2026-12-06 ~14:05 PT: "run things on the modal server and only save key files that we would need to show
that we actually did the work need ot keep the clean traces and have a record of experiments we have done and
learnings"

## Where things run
All model inference, training, image processing and reader scoring run on Modal. The laptop only launches jobs and
does light stats over small jsonl files.

## What stays on Modal only (never copy to the repo)
- Images, resized copies, image caches, blank or decoy renders.
- Model weights, LoRA adapters and optimizer states. Record the volume and path in the run's manifest instead.
- Raw vLLM or server logs, full per-token logprob dumps, embedding and feature caches.
- Intermediate shards, retries and smoke outputs.

## What each run keeps locally (the evidence), in `runs/<run>/`
1. `MANIFEST.md`:
   - the question asked, date and time, who ran it;
   - command lines, config path and git-free code pointers (script paths);
   - model IDs, GPU type and Modal app and volume names, with paths to weights and adapters;
   - sha256 of any frozen bank or split;
   - spend.
2. Config and prompt files actually used. Prompts are saved before any held-out output is seen.
3. One compact predictions file per arm (`predictions.jsonl`), one row per item × condition:
   - item_id, condition (true / decoy / blank), verdict or margin, and correct/caught flags;
   - a short rationale only if it is under ~500 characters.

   No images, no full reasoning traces. Full traces stay on the Modal volume, referenced in the manifest.
4. `summary.json` with the headline numbers that the report quotes.
5. `failures.jsonl` only where the failure-record spec applies (ARENA_V3_SPEC.md).

## The shared record
- `reports/<experiment>.{md,json}`: the write-up and numbers.
- `docs/final/EXPERIMENT_LEDGER.md`: one row per experiment (question, config, run folder, result, spend).
- `docs/final/LEARNINGS.md`: what we learned, newest first, written by the orchestrator from verified reports.
- Every number in the paper traces through `paper/NUMBERS.md` to a `summary.json` or `predictions.jsonl` above.

## Cleanup
After 18:00 PT, once every run has its manifest, local bulk is listed in `docs/archive/planning/CLEANUP_CANDIDATES.md`
(`runs/_scratch`, local image copies under `runs/*/img*`, and so on). Nothing is deleted without the user's yes.
