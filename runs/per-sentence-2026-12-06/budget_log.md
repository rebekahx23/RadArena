# Hypothesis B Modal budget log (cap $3 Modal, $0 OpenRouter)

Prices (Modal list): A100-80GB $0.000694/s ($2.50/h); CPU $0.0000131/core/s x 8; memory $0.00000222/GiB/s x 64 GiB
-> ~$0.00094/s all-in (~$3.39/h). Weights: read-only mount of radarena-bakeoff-qwen38-27b-weights (no writes).
Container time is estimated from the run logs (container start = load end - load seconds; end = last chunk + 60 s scaledown).

## Runs
- Smoke (app ap-oRtPePfqXs2s1mb4an8kYF, 10 jobs): load 213 s, chunk 46 s, + 60 s scaledown, plus ~60 s
  container boot -> ~380 s -> ~$0.36. App stopped on exit.
- Main (ap-elrOIsXI9DiqrtQjs9EUES): 288/812 jobs (48 eval v4 cases complete) before the 2,400 s wall guard. GPU busy
  ~1,000 s; the rest was local iCloud reads/uploads with the container idle. Billed $1.62.
- Resume 1 (ap-qJnbidwxWv5EIRK1gzlcA8): ~27 min A100 queue; guard (counted from launch) stopped it before any chunk.
  Billed $0.20. Guard fixed to count from container ready.
- Resume 2 (ap-z9QZvuqXYXQ4Il9Ha8XxW9): remaining 120 eval v4 jobs + 74 per-sentence jobs on the 37 gallery R5 misses
  (images pre-read locally). Billed $0.77.

## Total (modal billing report, read ~14:30 PT): $2.896 of $3.00. OpenRouter $0. All apps stopped (modal app list).
(Smoke billed $0.302, not the $0.36 estimated above.)
