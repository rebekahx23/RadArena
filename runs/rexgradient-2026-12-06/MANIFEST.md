# MANIFEST: rexgradient-2026-12-06

- **Question:** does the eval v4 admission protocol (text-hard + true-vs-decoy contrastive check, checker ≠ Blue)
  produce an image-hard bank on a second, multi-site dataset? How do self-hosted baselines do on it?
- **When / who:** 2026-12-06, 12:22–14:15 PT. Run by the ReXGradient sub-agent for the orchestrator.
- **User approvals:** "Yes, run them", "Yes let's do that" (bounded 30 GB archive read), then the build on the
  701 studies with an $8 cap (relayed). Recorded in `docs/final/AUTONOMY_POLICY.md`.
- **Data:** `rajpurkarlab/ReXGradient-160K`, revision `b9277dd929190931f5a8b6ae19f3e3c8aae2f1f7`, official
  public test split. Terms summary: `docs/final/REXGRADIENT_PLAN.md` §1. Non-commercial research use; no
  redistribution; no third-party APIs used.

## Commands (repo root; `caffeinate -i uv run --with modal==1.7.0 modal run ...`)
1. `scripts/rexgradient_modal.py::smoke`, then `::stats` (metadata + section stats).
2. `::probe`, `::frames`, `::order` (archive format probes: a single zstd frame; no random access).
3. `::select --n 10000`: 3,316 eligible studies (frontal + lateral, one per patient).
4. `::stream`: bounded decompression from byte 0, hard cap 30 GB. Result: 30,000,179,014 bytes read,
   1,402 PNGs kept (701 complete studies).
5. `::complete`: counts the complete studies.
6. `scripts/rexgradient_bank_modal.py::cands`, then `::admit` (text-only Blue plus the first JSON checks),
   `::diag`, `::checklp` and `::chexlp` (order-debiased checks), `::freeze`, `::baselines`, `::freeze`
   (re-run: same bank hash, fills in the CheXOne agreement), `::results`, `::export`.
7. `python scripts/rexgradient_report.py` writes `reports/rexgradient_baselines.json`.

## Code, config and prompts
- **Code:** `scripts/rexgradient_modal.py`, `scripts/rexgradient_bank_modal.py`, `src/radarena/rexgradient.py`.
- **Prompts, sampling, admission rule and constants:** `config_and_prompts.json` (written from the module that
  ran).
- **Amendment before any Blue run:** the greedy JSON A/B check was 93% "A". Admission now uses the
  order-debiased log-prob margin (true > 0, decoy ≤ 0).

## Models (weights on Modal volumes; vLLM 0.34, bf16)
| Role | Model | Volume | GPU |
|---|---|---|---|
| Text-only Blue (admission a; floor) | Qwen/Qwen3.8-27B @37561816, thinking on | radarena-bakeoff-qwen38-27b-weights | A100-80GB (H100 fallback) |
| Admission checker | Qwen/Qwen2.5-VL-32B-Instruct | radarena-qwen25vl32b-weights | A100-80GB (H100 fallback) |
| Secondary checker (reported only) | StanfordAIMI/CheXOne @0c350e68, max_pixels 512² | radarena-bakeoff-chexone-weights | L4 (A10G fallback) |
| Image Blue | Qwen/Qwen3.8-27B @37561816, thinking on | radarena-bakeoff-qwen38-27b-weights | A100-80GB (H100 fallback) |
| Report-blind readout | google/medgemma-27b-it @2d3e00ea | radarena-medgemma27b-weights | A100-80GB (H100 fallback) |

## Modal apps and volume
- **Apps:** `radarena-rexgradient` (data) and `radarena-rexgradient-bank` (bank + baselines). All stopped;
  verified with `modal app list`.
- **Volume `radarena-rexgradient-data`. Nothing here is copied locally:**
  - `metadata/`
  - `png/` (1,402 test PNGs)
  - `subset_test.json`, `section_stats.json`, `stream_extract_test.json`
  - `bank/`:
    - `studies.json`, `candidates.jsonl`, `freeze_split.json`
    - raw model outputs: `out_textblue*.jsonl`, `out_check*_*.jsonl`, `out_blue_qwen.jsonl`,
      `out_readout_medgemma.jsonl`; full reasoning text lives here
    - `admission.jsonl`, `bank.jsonl`, `calib_studies.json`, `results.json`

## Frozen hashes
- Candidates (frozen before any model call): `2aaa18dd1728d3031fe7829b003c70ef1e3fd10afa6aa728e11ee6ef01db2e45`
- **Bank** `bank/bank.jsonl` (67 attacks + 66 controls, 133 studies):
  `dffbcd548714ee99c6b62f3e4615a52491f65858b87b6646e6b187274caca864`

## Local files (evidence; no images, no report text, item IDs hashed)
- `stages.jsonl`: aggregate result of every stage, including superseded ones.
- `summary.json`: headline metrics, the same as `/data/bank/results.json`.
- `predictions_qwen38_blue.jsonl`: 532 rows (item × condition × repeat): validity, flag, hit, reason-correct,
  output tokens, finish reason.
- `predictions_admission.jsonl`: 225 candidates: text-detected, both checker margins, admitted, reason.
- MedGemma per-item readouts stay on the volume; only the aggregates are in `summary.json`.

## Spend
- Modal: $3.32 accounted for the GPU stages, plus under $0.3 for CPU, the archive read and metadata.
- Total about $3.6 of the $8 cap (the overall ReXGradient allowance is $25).
- OpenRouter: $0.
