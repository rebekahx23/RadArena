# P10 MedGemma 27B: Modal budget log

Cap: $15 Modal (raised from $6 by the lead, 2026-12-06), $0 OpenRouter.
Prices used (Modal list): H100 $0.001097/s ($3.95/h); CPU $0.0000131/core/s; memory $0.00000222/GiB/s.

## Estimate before any GPU call
- Weights: 54.9 GB bf16 safetensors (HF API total 27.43 B params). Downloaded by a CPU-only function into
  volume radarena-medgemma27b-weights: ~10-20 min x 4 CPU + 8 GiB = ~$0.10.
- Load from volume to H100: ~3-5 min per container start.
- Generation (HF generate, bf16, 27B, 1 H100): ~20-25 tok/s; prompts are ~350 tokens with 256 image tokens;
  outputs ~40-200 tokens -> ~3-9 s per job.
- Jobs: vision preflight ~70; P1 = 2 x (36 + 19 + 30 + 13) + 8 blank = ~204. Total ~275 jobs x ~6 s = ~28 min.
- GPU estimate: 28 min + 2 loads x 5 min + overhead = ~45 min H100 + CPU/memory = ~$3.3. With 50% margin: ~$5.
- Optional P4 (25 cases x 2 orders x 3 conditions = 150 jobs) ~15 min + load ~= $1.3.

## Actual
- Access checks (CPU, ~10 s): <$0.01. Weight download (CPU fetch 237 s + image build): ~$0.02.
- Run 1 (preflight 60 + P1 204 jobs in one H100 container): 11:07:09–11:13:54 UTC = 405 s + 60 s scaledown;
  load 58 s; 1.0-1.2 s/job. ~$0.60.
- Total Modal ~$0.62 of $15. OpenRouter $0. P4 / eval v4 arm not run (gate not met).

## P10b (cap +$10; Modal list price $0.001291/s for H100 + 4 CPU + 64 GiB; wall clock + 60 s scaledown, conservative)
- card/config fetch (CPU) <$0.01
- run 2 (1,250 jobs: format, laterality, resolution, blank, anchoring, P4 A/B) 1,854 s ~$2.39
- run 3 (618 jobs: run-1 format with probabilities, crops in run-1 format, P4 per-sentence) 1,029 s until the app was
  stopped from outside at 12:14 UTC ~$1.33; resume (98 jobs) 472 s ~$0.61
- run 4 (199 jobs: mirror, anchoring, preflight with probabilities, gate) 416 s ~$0.54
- run 5 (80 gate jobs) 190 s ~$0.25; run 6 (33 same-prompt threshold-fit jobs) 153 s ~$0.20
- P10b total ~$5.33; P10 + P10b ~$5.95. OpenRouter $0.
