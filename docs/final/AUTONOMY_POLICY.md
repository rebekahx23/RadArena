# Autonomous follow-up policy (set December 6, at the user's request)

The user asked us to keep going without supervision: when the current wave (S3, S5 memory arms,
S5 Ergo arm, S4, S1c) finishes, reflect, record learnings, then launch the next wave.

## Budget and stop rules
- OpenRouter key headroom at 23:50 PT Dec 5: $157.5 of $200. Current wave cap: ≤ $6.9.
- **Wave 2 cap: $50 OpenRouter (raised from $25 on Dec 6 at the user's request: "lets increase openrouter cap to $50"), $20 Modal** (raised Dec 6 00:30 PT at the user's request: "use enough to validate our experiments"). Current-wave chain raised to $15; S5 chain $8; S4 $4; S1c finished at $1 cap. Each run gets its own audited cap. No single run over
  $3 without a smoke test first. Stop the wave if accounted spend reaches the cap.
- Modal apps are stopped after every run; verify with `modal app list`.
- Never touch the frozen S2 test bank's labels or reuse its studies for training.
- Never commit, push or delete. Scratch output goes in `runs/_scratch/`.
- A run blocked by permissions waits for the user; other runs proceed.

## Loop at each checkpoint
1. Verify results against files, not agent summaries.
2. Write a LEARNINGS checkpoint: what we learned, what changes, what we stop doing.
3. Add ledger rows. Update the report placeholders and demo slot when results are final.
4. Pick the next experiments from the queue below by expected information per dollar.

## Candidate queue (conditional on wave-1 results)
| # | Experiment | Run it if | Cost |
|---|---|---|---|
| Q1 | Tool-use / MAS failure taxonomy over saved Blue traces (S3, S5) | always | ≤ $0.5 (or manual) |
| Q2 | Ergo as a non-contestant judge, both orders, on S3 saved attacks and Blue accusations; per-category agreement with existing judges | always | ≤ $1 |
| Q3 | Question-budget fix: Blue plans 3 questions but the arena runs only 2 (`open_online.py` `[:2]`); a 3-question arm on S5 frozen Blue | S5 shows missed edits whose question was dropped | ≤ $1.5 |
| Q4 | S5b GEPA-optimized static Blue on the S2 train pool, scored on the test bank | memory arms ≈ frozen Blue | ≤ $1.5 |
| Q5 | Replay-curriculum arm: Blue-only lineage trained on replayed hard cases with Red frozen | joint ≥ Blue-only on S5 or S4 | ≤ $1.5 |
| Q6 | **Triggered by S1c.** Text-only Blue arm (no image evidence) on S5 v1 cases + image-reliance interface fix: claim-specific yes/no questions on single views, keep only observations that change under S1c swap | S1c shows observations barely change with the image | ≤ $2 (Modal + OR) |
| Q7 | Second S5 repeat seed or larger dev evaluation for CI width | CIs too wide to read and budget remains | ≤ $2 |
| Q8 | Offline: map edit families to ReXErr/CRIMSON, severity-weighted scoring | done | $0 |
| Q9 | Blue output repair (one validator-guided retry for non-substring quotes) + inspector max_tokens raise for the 16 failed collections; new protocol version | 24% of frozen-Blue rows unusable in S5 v1 | ≤ $1.5 |

## Added December 6, 00:10 PT (user request)
- **S3b, family-assigned Red:** Red never tried severity in S3. S3b assigns Red a target family per
  episode (presence_absence → laterality → severity), restricted to eligible training studies, with
  Red's max_tokens raised to 4096. Lineages: blue_only and joint, 3 × 5. Launch after S3 finishes,
  so the two runs don't compete for the Gemma reviewer's rate limit. Cap $2.0. S3 stays the
  free-choice-Red condition; S5 can add S3b c3 arms in wave 2.

- Validation priorities for the larger budget: S1c full coverage; a 3rd S5 repeat on v1 evidence (reviewers asked for at least 3); Q9 v2 re-collection; Q6 text-only Blue arm.

## Added December 6 (user request): reasoning on by default
"Ask for reasoning ... for all our model vendors ... keep them on and increase thinking level if needed."
New runs use a "trace" reasoning profile: reasoning returned (not excluded) for every model that
supports it, effort raised to the lowest level that returns text, max_tokens raised so reasoning
cannot truncate answers. Frozen runs keep a "legacy" profile for reproducibility. Because higher
effort changes model behaviour, R5 results are not pooled with S3/S5 results at effort "minimal".

## R5 launch (user approved December 6: "launch R5 with that setup once the gym finishes")
Trigger: the Blue gym, Red v2 and reasoning-profile agents have all reported and been verified.
Setup (LEARNINGS checkpoint 3h):
- Blue: Gemini 3 Flash image reader (both views, report-blind read first, then a contrastive check
  of the accused sentence); k = 4 image exemplars in memory.
- Red v2: visible-finding families only. Validity requires all three: text-only Blue misses the
  edit; the contrastive check passes on the true image; it fails on a decoy.
- Reason-level scoring. Gate fix: accept hedges, not-visible counts as unassessable, inspector
  max_tokens ≥ 768.
- Reasoning "trace" profile on; trajectories emitted.
- Lineages: arena-only, arena+gym, gym-only. Forgetting matrix and exploit retirement (K = 3) on.
- Training studies only. Smoke ≤ $1 first, then the full run, cap $8 OpenRouter.
- Added before R5 (Dec 6): P8 resolution probe (≤ $1.50) and eval v4 image-hard held-out bank
  (≤ $3). R5 launches after gym + reasoning profile; its final evaluation is on eval v4, not S5.

## Budget change (December 6, user): "lets hold off on openrouter then and use more modal for now, we have $100 budget for modal"
- OpenRouter: no new experiments. Runs already running (R5 full_v3, eval v4 baselines) finish within
  their existing caps.
- Modal: the cap is now $100. Prefer self-hosted open models (MedGemma 27B, other open VLMs) for new
  probes and Blue arms.
- Rules: chunked jobs, apps stopped after every run, `modal app list` verified.
- The user added: "can be more aggressive there before we do our validated runs when we have more confidence with openrouter".
  Explore broadly on Modal: open models, probes, development versions of the arena. OpenRouter is
  kept for the final validated runs, once the protocol is fixed. This matches the original
  "develop on Modal, finalise on OpenRouter" policy.
- Exception approved Dec 6 (user: "Try Should I run the forced-thinking test on OpenRouter now (about $1)"): one forced-thinking test on R5 Blue verdicts, audited cap $1.50. The OpenRouter hold otherwise stands.
- Extension approved Dec 6 (user: "Let's just try it so we have understanding"): the forced-thinking test adds two prompt arms (structured fields; describe-then-judge), audited cap raised to $3.50 OpenRouter. Separate Modal thinking-on/off × prompt experiment (P13), cap $10 Modal. Modal committed so far: about $67 of $100.
- Dec 6 (user: "I feel like these issues can be resolved try a couple of things is it configuration issue don't give up so easily"): MedGemma 27B follow-up P10b covers prompt format, laterality convention/crops, pan-and-scan, logprob confidence and report-blind anchoring fixes. Up to $10 more Modal. Modal committed: about $77 of $100.
- Dec 6 (user: "I believe our data set gives you like the clinical notes, clinical history. So we should try some experiment with it"): P14 clinical-history experiment on Modal, cap $8. Allowed context is indication + comparison only; MeSH and Problems are derived from the report and must never be given. Modal committed: about $85 of $100.

## Parallel wave (December 6, 11:20 PT; user: "let's just parallelize this work and score R5 on eval v4, and also try to do the modal rerun, and then see if we could do some fine-tuning with LoRa ... or just from first principle thinking, if there's any ways to like fundamentally change how we do things, so blue can actually learn and red can also improve")
- W1, R5 on eval v4 (OpenRouter): finish the stalled baselines run within its $7 cap (stalled at 720/816 since 03:35), then score R5 c0 and c_last of each lineage. New cap $2.50 OpenRouter.
- W2, R5 v2 on Modal: Qwen3.8-27B Blue (thinking on), Red diversity fixes, frozen probe exclusions, 3 seeds, cross-play. Cap $25 Modal.
- W3, LoRA on Modal: fine-tune an open VLM on training-study tasks with exact labels; test on held-out non-eval studies, then eval v4 once. Cap $25 Modal.
- W4, first-principles redesign doc (no spend).
- Modal: ~$25 spent; this wave reserves $50, leaving ~$25 headroom. Eval v4 and the 20 S5 test studies are never used for training, tuning or selection; eval v4 is scored once per final arm.
- Added Dec 6 (user: "we should give red access to the image as well"): W2 adds an image-aware Red arm (flag, default off) as an ablation against text-only Red, inside its $25 cap, with label-error guards (contrastive admission, independent RAD-DINO audit).
- Added Dec 6 (user: "Let's kick off subagent team to spike on arena v3 with the redesign considerations"): arena v3 spike team T1–T4 per `docs/final/ARENA_V3_SPEC.md`, $15 Modal total, no OpenRouter. Modal after this: ~$25 spent + $50 (W2/W3) + $15 reserved ≈ $90 of $100.
- Cap bumps (Dec 6, user: "Actively monitor them if they do hit the dollar caps then bump"): the manager raises a cap when a run hits it and the result is still worth finishing. OpenRouter: W1 R5 arms $2.50 → $4.00 and baselines $7.00 → $7.50 (+$2 total). Modal: bumps come from the remaining ~$10 under the $100 ceiling, granted by the manager per request; the $100 Modal ceiling itself is not raised without the user.
- Dec 6 (user, visibility decisions): visibility-reader agent, $5 Modal from the reserve (CPU first). SIIM segmenter only after the user accepts the Kaggle terms.
- Dec 6 12:10 PT, cap bump: W2 (R5 v2) $25 → $32 Modal (+$5 reserve, +$2 unused from T1's arena v3 allocation). Modal is now fully committed at ~$100; any further Modal need goes to the user.
- Dec 6 (user: "yes raise the cap"): baselines arm gemini_original cap $1.95 → $2.20 to finish repeat 2 (~$0.17); global cap stays $7.50.
- Dec 6 (user: "Add $25"): Modal ceiling raised $100 → $125; the extra $25 is reserved for ReXGradient-160K (download a subset to a Modal volume, build an image-hard bank, self-hosted baselines). API models only if the dataset terms allow.
- Dec 6 (user, directly, answering "Do you approve running the ReXGradient Modal jobs (metadata first, then a ~4k-study subset, about $14–20)?": "Yes, run them"): ReXGradient plan approved, Modal only, cap $25, self-hosted models only, subset download via range reads (no full-repository download), no images or report text redistributed.
- Dec 6 (user, directly, answering "Approve reading the start of the image archive, stopping by 30 GB (about 13% of it)?": "Yes let's do that"): ReXGradient bounded prefix stream approved: decompress from byte 0, keep only selected test-study PNGs (plus valid for reader validation if needed), stop when all selected images are seen, hard abort at 30 GB read.
- Dec 6 ~12:45 PT (user: "why do we need h100 we should keep the cost down reasonably so we have enough budget to do more analysis but the goal is to get to a publication ready state by tonight"): new GPU jobs use the cheapest GPU that fits (A100-80GB or L40S with FP8 for 27B models; L4/A10 for ≤ 8B and scoring heads), no idle GPUs. Experiment cutoff 18:00 PT: anything not finished by then is reported as ongoing. Paper drafting starts now in parallel.

## 2026-12-06 ~13:00 PT: reversal experiments (user: "Okay, let's do experiments on these and confirm they're true")
- B per-sentence forced verification on eval v4: Modal cap $3, cheapest GPU that fits, one run plus repeat.
- A adversary vs teacher selection: analysis of existing data first ($0); optional small LoRA pair capped at $10 Modal total.
- C adversarial search as audit tool: analysis of existing archives only, $0 model spend.
- Literature review on teacher/curriculum vs adversary: web only, no spend.
- Same constraints as before: no heavy local CPU, stop Modal apps after use, eval v4 never used for training, 18:00 PT cutoff.

## 2026-12-06 ~13:15 PT: Modal ceiling raised to $200 (user: "I'll bump the budget for modal to 200, so we have enough to experiment with")
- Purpose: exhaust adversarial co-evolution variants before calling it negative ("try harder, spend more subagents if needed"), and still run the teacher test.
- New allocations: adversary coverage audit $0; weight-update adversarial loop $40; eval power / larger held-out set $10; teacher LoRA pair raised from optional $10 to mandatory $20.
- Unallocated reserve stays for cap bumps on running jobs. Cheapest-GPU rule, no idle GPUs and the 18:00 PT cutoff still apply.
- 2026-12-06 13:30: T2 finished at ~$7.2 vs $7 cap ($0.2 over, inside the $200 ceiling); recorded, no further T2 spend.
- 2026-12-06 13:35: W2 R5 v2 cap raised $32 -> $45 from the $200 ceiling, so episodes need not be cut (user: "try harder, spend more subagents if needed").
- 2026-12-06 13:40: T3 finished at ~$4.1-4.5 vs $4 cap (inside $200 ceiling).

## 2026-12-06 13:06 PT: adversarial LoRA co-evolution (radarena-advlora), from the $40 weight-update allocation above
- Audited cap **$40 Modal** (no OpenRouter). Smoke test (A100-40GB, ~2 min, < $0.20) passed 13:04 PT; full run of 4 arms
  (adaptive/fixed × base/W3-adapter start) launched 13:06 PT on A100-40GB, one container per arm, est. ~$12.
- Own apps/volumes only (`radarena-advlora`, `radarena-advlora-data`, `radarena-advlora-out`); W3 weights volume mounted
  read-only; W3 adapter copied, not modified. Eval v4 scored once per final checkpoint. Round cutoff 16:40 PT.

## 2026-12-06 ~14:05 PT: run hygiene (user: "run things on the modal server and only save key files that we would need to show that we actually did the work need ot keep the clean traces and have a record of experiments we have done and learnings")
- Rules in docs/final/RUN_HYGIENE.md, sent to every running agent. Heavy outputs stay on Modal volumes; each run keeps MANIFEST.md, configs/prompts, compact predictions.jsonl, summary.json, failures.jsonl where applicable.
- Disk: HF and pip caches deleted on the user's "Yes, clear caches" (freed only ~1 GB, disk still 95.5% full). The uv cache was kept because running jobs import from it.
- 2026-12-06 14:15: W2 cap $45 -> $55 so eval v4 covers c0+c2 for all 3 seeds with the decoy condition (power report: 3 repeats/seeds cut MDE from ~0.25 to ~0.13).
- 2026-12-06 14:50: A/B attention-vs-perception probe, Modal cap $2 (user: "what are we blocked on, worse case download the data fresh on modal to do the testing"). Images read from Modal volumes only.
- 2026-12-06 14:55: Modal workspace limit is 10 concurrent GPUs (user: "model limits 10 GPUs usage concurrently. Not $10, 10, number 10. CPU, there doesn't seem to be any limitations"). Slots: R5 v2 4, adv-LoRA 2, teacher <=2, A/B probe 1. Analysis on Modal CPU.

## 2026-12-06 ~15:05 PT: ReXGradient 50% archive read (user: "Then just do like 50% read. That should be fine.")
- User's decision, after being told the agreement's "only download that portion of the Data that is necessary" clause makes a large partial read doubtful and the risk is theirs.
- Scope: stream the archive inside Modal up to a hard stop at 50% of its compressed size (~78 GB), keep only selected test-split frontal+lateral PNGs (one study per patient), discard everything else immediately. Nothing leaves Modal; no images or report text in the repo.
- Then rebuild the bank and rerun baselines: Modal cap $10, at most 2 GPU containers (10-GPU workspace limit), report by 17:45 PT.
- Recommended afterwards: the user emails the maintainers describing exactly what was read and kept.

## 2026-12-06 ~15:20 PT: focus decision (user: "double down on that direction if it does work well and cut the direction that's already we know won't be meaningful ... razor focused")
- Double down: training-data selection for a weight-updated Blue (visible/clean vs failure-mined vs random), replicated across seeds with a composition-matched control and an abstention ("neither" on blank) arm. Modal cap $16, at most 3 GPU containers, report by 17:30.
- Finish, don't extend: R5 v2 (scoring only), adaptive LoRA loop (current arms only), ReXGradient 50% read (protocol replication), abstention analysis.
- Cut: no new prompt-memory co-evolution, MAP-Elites search, per-sentence prompting, or arena v3 runs.
- 2026-12-06 15:25: data-selection replication raised to 5 seeds for visible/random (user: "double down our strongest findings and use more seeds then if we want to confirm per arm"). Cap $16 -> $30; GPU containers 3 now, up to 6 once R5 v2 releases its 4.
- 2026-12-06 15:45: LoRA laterality fix (flip-and-swap augmentation + vision-merger LoRA) and real-task sentence-scan test (user: "Laterality + real task"). Modal cap $10, at most 2 GPU containers, report by 17:45.
- 2026-12-06 15:55: MedGemma 2 LoRA arm (user: "add the Mad Gemma 2, like the newest, the best Laura arm ... fine tune the newest Mad Gemma model from Google, from Hugging Face"). Target google/medgemma-2-26B-A4B-it, fallback google/medgemma-2-E4B-it. Modal cap $15, 1 GPU container, report by 17:45.
- 2026-12-06 17:32: User: "just run the extras, and so we have more confidence and figures and data to show. Do we do any full runs? We should do a full run if we haven't." Modal billing Dec 5-7 UTC = $182.69 of the $200 ceiling ($17.3 left). Launched within ceiling: data-selection extra seeds (teacher +2, abstain +2, matched +2; cap $8, <=3 GPUs) and sentence scan on laterality adapters (cap $1). MedGemma 2 full-data run and R5 v2 full scoring need a ceiling raise: asked user.
- 2026-12-06 17:35: User raised the Modal ceiling to $215 ("Raise to $215": runs MedGemma 2 full-data only; R5 v2 stays as scored). MedGemma 2 full-data run: cap $11, 1 GPU.
