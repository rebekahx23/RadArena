# P13 Modal budget log (cap $10 Modal, $0 OpenRouter)

Prices (Modal list, as used in P10): H100 $0.001097/s ($3.95/h); CPU $0.0000131/core/s; memory $0.00000222/GiB/s.
Container: 1x H100, 8 CPU, 64 GiB -> ~$0.00134/s all-in (~$4.83/h). Weights: read-only mount of the existing
volume radarena-bakeoff-qwen38-27b-weights (no download, no writes).

## Runs
- Smoke (app ap-p9j8eU6BerqLvqr0Mzcl2G): 60 jobs, 6 items. Local wall 303 s (container start ~130 s after launch, load 108 s)
  + 60 s scaledown -> ~300 s container time -> ~$0.40.
- Phase A (app ap-B5LAevFtTTlU0tbv0ESh83): container 11:32:41-12:14:29 UTC = 2,508 s -> ~$3.37. 1,522 of 2,020 jobs
  written; thinking chunk 5 (128 jobs, ~980 s, ~$1.3) was cancelled when the local client disconnected (laptop sleep),
  so that GPU time was wasted. Later runs used `caffeinate -i`.
- Run B (app ap-OyFQCT7T6jsUID6AD1y3HX): remaining 498 phase-A jobs + 298 decoy (base, both modes) + 404 dtj;
  container 12:30:39-13:26:27 UTC = 3,357 s -> ~$4.49. 0 errors.

## Total
~6,165 H100-container seconds -> **~$8.26 Modal** (cap $10). OpenRouter $0. Image builds/CPU negligible.
All P13 apps stopped (verified with `modal app list`). The weights volume was mounted read-only and not modified.
