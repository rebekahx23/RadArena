# Eval v5: a larger, disjoint image-hard held-out bank (December 6)

Why: eval v4 (34 attacks, one repeat) can detect only a gain of about +0.25 catches at 80% power. The R5 null on eval v4 is therefore
underpowered (`reports/eval_power.md`). Eval v5 adds a second frozen bank under the **same admission protocol**,
on studies disjoint from eval v4 and from everything else in the repo. It can be scored alone, or pooled with eval v4
for paired comparisons.

Code: `scripts/build_eval_v5.py` (thin wrapper over `scripts/build_eval_v4.py`; not a fork),
`scripts/run_eval_v5.py` (`run_eval_v4.py` on the v5 bank), `scripts/eval_v5_lora_items.py` (graded A/B items for
open-model Blues), `scripts/eval_v5_arena_c0.py` (arena v3 c0 margins). Build directory:
`runs/eval-v5-build-2026-12-06/`. Scoring: `runs/eval-v5-score-2026-12-06/`, `runs/eval-v5-r5-2026-12-06/`.

## Frozen artefacts (frozen 2026-12-06 ~13:35 PT, before any Blue saw a v5 case)

| File | sha256 |
|---|---|
| `data/processed/eval_v5_bank.jsonl` (112 cases: 56 attacks, 56 controls, 103 studies) | `28188897e69e1e3535d6311a574a1e9369ceae26ac3d1f2e5789b87ca4c4eba1` |
| `configs/eval_v5.json` | `7ad5fcefdf0c63e8ec95a0ced7c2a89ac12c7e402e5534dcab67454db9d5bad9` |
| `data/processed/eval_v5_split.json` (frozen before any model call) | `5303a290c387f35d6beeb124868429db8402553a697f1b2fc06384babdc084f7` |
| `data/processed/eval_v5_exclusions.json` | `0f9e551c74e7317e80200bc959573e0b3b164f59afb7d51938af60af09563d43` |
| `scripts/build_eval_v5.py` at freeze | `9cca01f097e090953c01a2150d01583fc05efc64fd64b3978027be18725acc91` |

`build_eval_v4.load_bank()` (after `import build_eval_v5`) checks the bank, split and every image hash against
the config. `run_eval_v5.py` also checks the config sha above.

## Protocol (same as eval v4, section numbers refer to `EVAL_V4.md`)

- **Split (§1).**
  - IU `test` split only. Fallback to train/dev was allowed for scarce families, but no unused train/dev study
    survived the exclusions.
  - Exclusions:
    - every study ID referenced anywhere under `runs/ configs/ reports/ data/processed/ docs/ handbooks/ scripts/
      tests/` at split time (31,996 files scanned, with a parallel reader because the repo is iCloud-synced). This
      includes all 84 eval v4 studies, the S5 test 20, R5 / R5 v2 / LoRA / adv-LoRA / per-sentence runs and the
      ReXGradient work in progress;
    - explicitly, every ID in `configs/arena_v3_splits.json` (train, dev_frozen, excluded.*) and in
      `configs/lora_blue_split.json` (dev_select, dev_report).
  - 762 test-split studies remained eligible.
- **Two feature caches are not counted as use** (`FEATURE_CACHE_BUCKETS`). A first split attempt that counted them
  found 0 eligible test-split studies (kept in `runs/eval-v5-build-2026-12-06/attempt1_empty_split/`; no model call
  was made). The two caches:
  - `runs/_scratch/sf-p12-raddino-20261206`. P12 embedded 3,587 IU films with RAD-DINO and fit linear probes on MeSH
    labels. That probe is not a Blue. Its heads are reused only by R5 v2 as a Red-side admission check.
  - `runs/arena-v3/scores`. These are per-study tool features (RAD-DINO and XRV scores). They carry no labels.
    Arena v3's tool heads are refit on its train split only.
  - Caveat: v5 case studies were part of P12's probe-training pool. A Blue that loads P12 heads (none of the ones
    scored here) would not be clean on v5.
- **Families and edits (§2–3).** These are unchanged: deterministic side swaps, plus Gemini 3 Flash text-only rewrites
  for cardiomegaly and insertion, followed by consistency lint, family validation and propagation checks.
  - effusion_side: no unused unilateral effusion was left (the probes and eval v4 used them all).
  - effusion_size: still held out and not attempted. device_side is held out, as in v4.
- **Admission (§4), in order:**
  1. **(a) Text-only screen.** The R1 text-only consistency Blue (same model, rules, stub evidence and legacy
     reasoning) must miss the edit. Attacks it catches are rejected, so text-only scores 0/56 on attacks by
     construction, as on eval v4.
  2. **(b) True-image check.** GPT-6.1 Terra must pick the original sentence in both orders.
  3. **(c) Decoy check.** Terra must not pick the original in both orders on a decoy whose finding matches the edit.

  Terra is a different model from every Blue scored on v5: R5 is Gemini 3 Flash, W3 LoRA is Qwen3-VL-8B, arena c0 is
  Qwen3.8-27B.
  - **Change from v4:** no Gemini secondary checker. It never admitted anything in v4, and dropping it saved about
    40% of admission cost.
  - Candidates without any matching decoy (11 inserted effusions) were rejected as `no_matching_decoy` before any
    paid call. This is the same outcome v4's rule gives them.
- **Controls (§5)** follow the same rule: as many as admitted attacks, half MeSH-normal and half abnormal, one per
  study, each with a contradicting decoy film. The clinician-review flag (§6) is set on a stratified 30.

## Admission results

| Family | Attempted | Admitted | Rejected (reason: n) | Terra true both-original | Terra decoy both-original |
|---|---:|---:|---|---|---|
| cardiomegaly (add 25 / remove 14) | 39 | **35** | true_check_failed 2, text_detected 1, lint 1 | 35/37 | 0/35 |
| finding_side | 30 | **15** | text_detected 6, decoy_picks_original 6, true_check_failed 3 | 21/24 | 6/21 |
| device_side (held out) | 6 | **4** | decoy_picks_original 1, true_check_failed 1 | 5/6 | 1/5 |
| inserted_finding | 25 | **2** | no_matching_decoy 11, decoy_picks_original 5, family_invalid 3, lint 2, not_propagated 2 | 7/7 | 5/7 |
| **total** | 100 | **56** | | | |

- Text-hard rate: 7 of the 81 consistent candidates that had a decoy were caught by the text-only Blue (v4: 10/62).
- **Composition caveat:** 35/56 attacks (62%) are cardiomegaly (v4: 15/34, 44%), and there are no effusion
  attacks. Pooled v4+v5 has 90 attacks: cardiomegaly 50, finding_side 20, device_side 9, inserted_finding 6,
  effusion_side 5.
- Spend: **$1.021 OpenRouter** (audited, `runs/eval-v5-build-2026-12-06/openrouter_audit`). Edits cost $0.033 of that.

## Power of v5

- Alone (56 attacks, one repeat): catch-rate MDE about 0.19.
- Pooled with eval v4 (90 attacks): about 0.15 at one repeat and 0.08 at three repeats.
- For graded open-model margins (n = 56 pairs), the MDE is about 0.38 SD of the paired difference.

See `reports/eval_power.md`.

## Results (scored after freeze; `runs/eval-v5-score-2026-12-06/summary.json`)

| Blue | Scoring | Result on eval v5 attacks |
|---|---|---|
| R5 c0 vs R5 arena_gym c_last (Gemini 3 Flash; `run_eval_v5.py`, true images, 1 repeat) | exact-sentence catch | 28/43 vs 26/43. Diff −0.05 (CI −0.23 to +0.14), discordant 10/8, p = 0.82. 13 attacks unscored (the $0.96 OpenRouter cap was hit) |
| R5, pooled with eval v4 repeat 1 | same | 52/77 vs 51/77. Diff −0.01 (CI −0.14 to +0.12) |
| W3 LoRA base vs m2 (Qwen3-VL-8B, A/B letter logprobs, both orders) | image dependence = margin(true film) − margin(decoy film) | 3.45 → 4.53 nats, **+1.08 ± 0.41 (CI +0.32 to +1.88)** |
| W3 LoRA base vs m2 | decoy picks edited in both orders | 20/56 → 37/56 (p < 0.001) |
| W3 LoRA base vs m2 | true film picks original in both orders | 33/56 → 42/56 (p = 0.049) |
| Arena v3 c0 (Qwen3.8-27B, `q_img_margin_sum`) | graded margin | true margin > 0: 45/56. True > decoy: 51/56. Decoy gap 1.48 ± 0.14 SD |

Notes:
- Controls were not scored by any arm. The OpenRouter budget went to attacks, and the A/B and margin scorers need an
  edit to compare against.
- Arena c1 was not scored: its MedGemma features and RAD-DINO/XRV study tools do not exist for v5 studies.
- The LoRA gain is concentrated in cardiomegaly (+2.1 nats, n = 35). finding_side is −1.0 (n = 15). Per-family
  values are descriptive only.
- R5's two checkpoints disagree on 18/43 attacks (14/27 cardiomegaly). Binary single-call verdicts are noisy here.

## How to score a new Blue on eval v5

- **Binary-verdict arms** (R5-style):
  `uv run --frozen python scripts/run_eval_v5.py run --output runs/<dir> --checkpoint NAME=PATH ... --execute`.
  Use 3 repeats if the budget allows.
- **Open-model arms:**
  - graded A/B items: `runs/eval-v5-score-2026-12-06/lora/eval_v5_items.jsonl`, also on volume
    `radarena-w3-lora-data:/eval_v5_items.jsonl`;
  - arena-style margin jobs: `runs/eval-v5-score-2026-12-06/arena_c0/jobs.json`.
- Report v5 results beside eval v4 and as a pooled paired comparison.
- Never train, tune or select on eval v5 studies (`configs/eval_v5.json` `split.all_study_ids`). Add them to the
  exclusion lists of R5 v2, the gym, LoRA data builders and exemplar memory.
