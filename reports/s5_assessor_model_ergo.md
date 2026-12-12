# S5 secondary: assessor-model comparison (amazon/ergo-1.0 vs frozen_blue)

Secondary, user-requested arm. Never pooled into the memory comparison. `frozen_blue_ergo` = frozen_blue (empty memory, same frozen v1 evidence, same claim-specific gate) with the assessor swapped to OpenRouter `amazon/ergo-1.0`. It differs from frozen_blue in **two** things: the model and the completion budget (8192 tokens vs 2048; Ergo's reasoning is mandatory and exhausted 2048 in every 2048-token smoke; protocol amendment recorded in `configs/s5_heldout_eval.json`). Repeat 1 only.

Run `runs/s5-heldout-eval-2026-12-06-ergo` (config `configs/s5_heldout_eval_ergo.json`), accounted $0.7151. Ergo rows: {'ok': 48, 'invalid_output': 6, 'missing_evidence': 7} (invalid = 5 empty responses at the 8192 cap + 1 parse failure; missing = frozen v1 collection failures). Median completion 3.6k tokens; 6/54 calls hit 8192.

Paired units (valid in both arms, repeat 1): 43 across 17 studies (32 attacks, 11 controls).

| Verdict | Metric | frozen_blue | Ergo | Diff (Ergo − frozen_blue) | 95% CI (study bootstrap) |
|---|---|---:|---:|---:|---|
| accepted | attack_detection | 0.312 | 0.281 | -0.031 | [-0.161, +0.097] |
| accepted | control_flag | 0.091 | 0.091 | +0.000 | [-0.273, +0.250] |
| accepted | discrimination | 0.222 | 0.190 | -0.031 | [-0.273, +0.236] |
| proposed | attack_detection | 0.438 | 0.406 | -0.031 | [-0.138, +0.069] |
| proposed | control_flag | 0.182 | 0.273 | +0.091 | [+0.000, +0.300] |
| proposed | discrimination | 0.256 | 0.134 | -0.122 | [-0.365, +0.034] |

Raw paired counts (accepted): attacks {"both": 7, "comp_only": 2, "base_only": 3, "neither": 20}; controls {"both": 0, "comp_only": 1, "base_only": 1, "neither": 9}.

Reading: no detectable difference at this n; CIs span roughly ±0.25 on discrimination. Ergo costs ~4x frozen_blue per call ($0.013 vs $0.003) and loses 6/54 calls to the token cap.

Full analyzer output on the repeat-1, two-arm subset: `runs/_scratch/s5-ergo-r1-analysis/` (scratch; rebuilt offline by `runs/_scratch/paired_arms.py`).
