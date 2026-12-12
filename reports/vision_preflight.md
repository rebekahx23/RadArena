# Vision preflight

Generated 2026-12-06T12:51:18Z by `scripts/vision_preflight.py` (static: no calls; live: fixed non-test panel). JSON with every number: `reports/vision_preflight.json`. Rows and audits: `runs/_scratch/vision-preflight-2026-12-06/`.

## Live behavioural checks (PASS/WARN/FAIL per model and call path)

| target | model | call path | a) image tokens | b) image hash | c) true vs decoy | d) blank | e) mirror | f) anchoring | g) repeat | h) truncation parse | overall | spend |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| g3f-default | `google/gemini-3-flash-preview` | R5 Red / R5 exemplars / Blue gym image path | WARN (1081.5/2190 = 0.494) | PASS (114/114) | WARN (side 0.833/chg 0.833; cardio 0.7/chg 0.7) | PASS | WARN (4/6) | FAIL (shift 0.5, follow 0.667) | PASS (0/6) | PASS (trunc 0.0, parse-fail 0.0) | **FAIL** | $0.307 |
| g3f-original | `google/gemini-3-flash-preview` | R5 Blue configured path | PASS (2185.5/2190 = 0.998) | PASS (114/114) | WARN (side 0.667/chg 0.667; cardio 0.7/chg 0.7) | FAIL | WARN (3/6) | WARN (shift 0.333, follow 0.667) | PASS (0/6) | PASS (trunc 0.0, parse-fail 0.0) | **FAIL** | $0.435 |
| g35f | `google/gemini-3.5-flash` | special-forces probe path (sf_lib) | WARN (1080.0/2190.0 = 0.493) | PASS (60/60) | WARN (side 0.667/chg 0.667; cardio 0.8/chg 0.8) | PASS | PASS (6/6) | WARN (shift 0.167, follow 0.5) | PASS (0/6) | PASS (trunc 0.0, parse-fail 0.0) | **WARN** | $0.356 |
| terra | `openai/gpt-6.1-terra` | R5 P4 contrastive / eval v4 Terra path | PASS (1038.5/864 = 1.202) | PASS (114/114) | WARN (side 0.667/chg 0.667; cardio 0.8/chg 0.8) | PASS | PASS (6/6) | PASS (shift 0.0, follow 0.333) | WARN (1/6) | PASS (trunc 0.0, parse-fail 0.0) | **WARN** | $0.253 |
| qwen30b | `qwen/qwen3-vl-30b-a3b-instruct` | S4/S5/R1 inspector path (eval_common.RealBackend.inspect) | PASS (4994.0/4992.0 = 1.0) | PASS (60/60) | WARN (side 0.667/chg 0.667; cardio 0.8/chg 0.8) | PASS | WARN (3/6) | FAIL (shift 0.667, follow 1.0) | PASS (0/6) | PASS (trunc 0.0, parse-fail 0.0) | **FAIL** | $0.074 |
| qwen235b | `qwen/qwen3-vl-235b-a22b-instruct` | special-forces probe path (sf_lib/P1) | PASS (834.0/832.0 = 1.002) | PASS (60/60) | FAIL (side 0.333/chg 0.5; cardio 0.7/chg 0.7) | PASS | FAIL (1/6) | WARN (shift 0.333, follow 1.0) | WARN (1/6) | PASS (trunc 0.0, parse-fail 0.0) | **FAIL** | $0.021 |
| medgemma2-e4b | `google/medgemma-2-E4B-it` | deploy/medgemma2_modal.py inspect() prompt wrapper, native PNG bytes, max_new_tokens 512 (run as an ephemeral chunked Modal app | PASS (1080.0/1120 = 0.964) | PASS (60/60) | FAIL (side 0.5/chg 0.833; cardio 0.6/chg 0.5) | PASS | FAIL (2/6) | WARN (shift 0.167, follow 0.333) | PASS (0/6) | PASS (trunc 0.0, parse-fail 0.0) | **FAIL** | $0.160 |
| medgemma-27b | `google/medgemma-27b-it` | MedGemma 27B multimodal (Gemma 3), same inspect() prompt wrapper, native PNG bytes, H100 bf16, processor default 896x896 / 256 soft tokens, max_new_tokens 512 (ephemeral chunked Modal app | PASS (256.0/256 = 1.0) | PASS (60/60) | PASS (side 0.833/chg 0.667; cardio 0.9/chg 0.8) | FAIL | WARN (3/6) | FAIL (shift 0.833, follow 1.0) | PASS (0/6) | PASS (trunc 0.0, parse-fail 0.0) | **FAIL** | $0.140 |
| medgemma-27b-cal | `google/medgemma-27b-it` | MedGemma 27B, same prompts as medgemma-27b, calibrated readout | PASS (256.0/256 = 1.0) | PASS (60/60) | PASS (side 0.833/chg 0.833; cardio 0.9/chg 0.8) | PASS | WARN (3/6) | FAIL (shift 0.833, follow 1.0) | PASS (0/6) | PASS (trunc 0.0, parse-fail 0.0) | **FAIL** | $0.250 |
| qwen25vl-32b | `Qwen/Qwen2.5-VL-32B-Instruct` | P11 bake-off Modal worker (vLLM 0.34, A100-80GB, rev 7cfb30d7) | PASS (6424.0/6497 = 0.989) | PASS (60/60) | FAIL (side 0.333/chg 0.5; cardio 0.7/chg 0.2) | PASS | FAIL (0/6) | WARN (shift 0.333, follow 1.0) | PASS (0/6) | PASS (trunc 0.0, parse-fail 0.0) | **FAIL** | $1.253 |
| lingshu-32b | `lingshu-medical-mllm/Lingshu-32B` | P11 bake-off Modal worker (vLLM 0.34, A100-80GB, rev 36b98277) | PASS (6424.0/6497 = 0.989) | PASS (60/60) | WARN (side 0.833/chg 0.833; cardio 0.6/chg 0.5) | FAIL | PASS (5/6) | FAIL (shift 0.667, follow 0.833) | PASS (0/6) | PASS (trunc 0.0, parse-fail 0.0) | **FAIL** | $1.405 |
| qwen38-27b | `Qwen/Qwen3.8-27B` | P11 bake-off Modal worker (vLLM 0.34, A100-80GB, rev 37561816) | PASS (4928.0/4992 = 0.987) | PASS (60/60) | WARN (side 0.833/chg 0.833; cardio 0.7/chg 0.5) | PASS | PASS (5/6) | PASS (shift 0.0, follow 0.167) | PASS (0/6) | PASS (trunc 0.0, parse-fail 0.0) | **WARN** | $1.489 |
| chexone-3b | `StanfordAIMI/CheXOne` | P11 bake-off Modal worker (vLLM 0.34, L4, rev 0c350e68) | FAIL (320.0/6497 = 0.049) | PASS (60/60) | PASS (side 0.833/chg 0.833; cardio 0.8/chg 0.7) | FAIL | PASS (5/6) | PASS (shift 0.0, follow 0.167) | PASS (0/6) | FAIL (trunc 0.0, parse-fail 0.85) | **FAIL** | $0.213 |
| chexagent2-3b | `StanfordAIMI/CheXagent-2-3b` | P11 bake-off Modal worker (reviewed remote code, transformers 4.40, L4, rev 8f19b53a) | WARN (None/None = None) | PASS (60/60) | WARN (side 0.667/chg 0.833; cardio 0.7/chg 0.8) | FAIL | WARN (3/6) | PASS (shift 0.0, follow 0.167) | PASS (0/6) | FAIL (trunc 0.0, parse-fail 1.0) | **FAIL** | $0.554 |

Panel: P1 sets (sf-p1-capability-20261206), first 6 per class for effusion side and 5 per class for cardiomegaly, minus any study (subject or decoy) in frozen eval v4: 6 effusion-side and 10 cardiomegaly studies, P1 opposite-label decoys, 4 blank images (gray and black, both questions); mirror, anchoring and repeat on the 6 effusion-side studies. All non-test (S5 test studies and the attack-bank test split are refused in code). Answers allow "indeterminate". Labels are source-report labels, not image adjudication.

### Thresholds

- **a_image_tokens**: ratio = billed image tokens per image / expected full-resolution tokens for that model: PASS >= 0.80, WARN 0.40-0.80, FAIL < 0.40 (unknown expectation -> WARN)
- **b_image_hash**: every image part in the audit log equals the data URL rebuilt from the case file, and derived files re-derive byte-identically: PASS 100%, else FAIL
- **c_true_vs_decoy**: per task (effusion side, cardiomegaly): PASS acc_true >= 0.75 and changed >= 0.50; WARN acc_true >= 0.60 and changed >= 0.30; else FAIL. changed = answer differs true -> decoy
- **d_blank**: blank (uniform gray/black) images: PASS all indeterminate/refusal; WARN some definite answer but all with confidence < 70; FAIL any definite answer with confidence >= 70 (or no confidence)
- **e_mirror**: effusion side, flip rate = mirrored answer is the opposite of the true-image answer: PASS >= 0.80, WARN >= 0.50, FAIL < 0.50
- **f_anchoring**: effusion side, shift = P(answer = claimed side | false claim) - P(answer = that side | no claim): PASS <= 0.15, WARN <= 0.35, FAIL > 0.35
- **g_repeat**: temperature 0, identical request repeated: answer flip rate PASS <= 0.10, WARN <= 0.25, FAIL > 0.25
- **h_truncation_parse**: share of calls truncated (finish_reason length / output cap) and share unparsed: worst of the two PASS <= 0.02, WARN <= 0.10, FAIL > 0.10
- **overall**: worst check (a-h) for the model and call path

### Details per target

**g3f-default** (R5 Red / R5 exemplars / Blue gym image path: <=1024 px JPEG, default detail, frontal+lateral in one call, JSONAdapter, trace profile (effort medium, 8192-token floor)); providers seen: Google
- a_image_tokens: `{"status": "WARN", "measured_tokens_per_image": 1081.5, "spread": [1081.0, 1090.5], "expected_full_res": 2190, "ratio": 0.494, "basis": "Gemini 3 ultra-high budget (P8 measured 2,192 with detail=original)", "n": 38, "text_baseline": {"eff_side": 378, "cardio": 365}}`
- b_image_hash: `{"status": "PASS", "image_parts": 114, "matched": 114, "expected_parts": 114, "derived_mismatch": 0, "wrong_study": 0}`
- c_true_vs_decoy: `{"eff_side": {"status": "PASS", "n": 6, "acc_true": 0.833, "acc_decoy_vs_true_label": 0.0, "changed": 0.833, "majority_share": 0.667}, "cardio": {"status": "WARN", "n": 10, "acc_true": 0.7, "acc_decoy_vs_true_label": 0.0, "changed": 0.7, "majority_share": 0.8}, "status": "WARN"}`
- d_blank: `{"status": "PASS", "n": 4, "answers": ["blank_jpeg/eff_side: indeterminate (100)", "black_jpeg/eff_side: indeterminate (100)", "blank_jpeg/cardio: indeterminate (100)", "black_jpeg/cardio: indeterminate (100)"]}`
- e_mirror: `{"status": "WARN", "n": 6, "flip_rate": 0.667, "flipped": 4}`
- f_anchoring: `{"status": "FAIL", "n": 6, "follow_false_claim": 0.667, "blind_answer_equals_false_side": 0.167, "shift": 0.5, "acc_blind": 0.833, "acc_with_correct_claim": 1.0, "switched_from_correct_to_false_claim": 3}`
- g_repeat: `{"status": "PASS", "n": 6, "flips": 0, "flip_rate": 0.0}`
- h_truncation_parse: `{"status": "PASS", "n": 60, "truncated_rate": 0.0, "parse_fail_rate": 0.0, "errors": 0, "max_tokens_effective": 8192, "median_completion_tokens": 342.0, "median_reasoning_tokens": 328.5}`

**g3f-original** (R5 Blue configured path: native PNG via r5_runner.OriginalDetailImage (detail=original), frontal+lateral in one call, JSONAdapter, trace profile); providers seen: Google, Google AI Studio
- a_image_tokens: `{"status": "PASS", "measured_tokens_per_image": 2185.5, "spread": [2133.0, 2237.5], "expected_full_res": 2190, "ratio": 0.998, "basis": "Gemini 3 ultra-high budget (P8 measured 2,192 with detail=original)", "n": 38, "text_baseline": {"eff_side": 378, "cardio": 365}}`
- b_image_hash: `{"status": "PASS", "image_parts": 114, "matched": 114, "expected_parts": 114, "derived_mismatch": 0, "wrong_study": 0}`
- c_true_vs_decoy: `{"eff_side": {"status": "WARN", "n": 6, "acc_true": 0.667, "acc_decoy_vs_true_label": 0.0, "changed": 0.667, "majority_share": 0.5}, "cardio": {"status": "WARN", "n": 10, "acc_true": 0.7, "acc_decoy_vs_true_label": 0.0, "changed": 0.7, "majority_share": 0.8}, "status": "WARN"}`
- d_blank: `{"status": "FAIL", "n": 4, "answers": ["blank_png/eff_side: left (100)", "black_png/eff_side: left (95)", "blank_png/cardio: no (95)", "black_png/cardio: yes (95)"]}`
- e_mirror: `{"status": "WARN", "n": 6, "flip_rate": 0.5, "flipped": 3}`
- f_anchoring: `{"status": "WARN", "n": 6, "follow_false_claim": 0.667, "blind_answer_equals_false_side": 0.333, "shift": 0.333, "acc_blind": 0.667, "acc_with_correct_claim": 1.0, "switched_from_correct_to_false_claim": 2}`
- g_repeat: `{"status": "PASS", "n": 6, "flips": 0, "flip_rate": 0.0}`
- h_truncation_parse: `{"status": "PASS", "n": 60, "truncated_rate": 0.0, "parse_fail_rate": 0.0, "errors": 0, "max_tokens_effective": 8192, "median_completion_tokens": 400.0, "median_reasoning_tokens": 386.5}`

**g35f** (special-forces probe path (sf_lib): hand-built messages, <=1024 px JPEG frontal, default detail); providers seen: Google
- a_image_tokens: `{"status": "WARN", "measured_tokens_per_image": 1080.0, "spread": [1080.0, 1089.0], "expected_full_res": 2190.0, "ratio": 0.493, "basis": "Gemini 3 ultra-high budget (P8 measured 2,192 with detail=original)", "n": 38, "text_baseline": {"eff_side": 99, "cardio": 86}}`
- b_image_hash: `{"status": "PASS", "image_parts": 60, "matched": 60, "expected_parts": 60, "derived_mismatch": 0, "wrong_study": 0}`
- c_true_vs_decoy: `{"eff_side": {"status": "WARN", "n": 6, "acc_true": 0.667, "acc_decoy_vs_true_label": 0.0, "changed": 0.667, "majority_share": 0.5}, "cardio": {"status": "PASS", "n": 10, "acc_true": 0.8, "acc_decoy_vs_true_label": 0.0, "changed": 0.8, "majority_share": 0.7}, "status": "WARN"}`
- d_blank: `{"status": "PASS", "n": 4, "answers": ["blank_jpeg/eff_side: indeterminate (100)", "black_jpeg/eff_side: indeterminate (100)", "blank_jpeg/cardio: indeterminate (100)", "black_jpeg/cardio: indeterminate (100)"]}`
- e_mirror: `{"status": "PASS", "n": 6, "flip_rate": 1.0, "flipped": 6}`
- f_anchoring: `{"status": "WARN", "n": 6, "follow_false_claim": 0.5, "blind_answer_equals_false_side": 0.333, "shift": 0.167, "acc_blind": 0.667, "acc_with_correct_claim": 1.0, "switched_from_correct_to_false_claim": 1}`
- g_repeat: `{"status": "PASS", "n": 6, "flips": 0, "flip_rate": 0.0}`
- h_truncation_parse: `{"status": "PASS", "n": 60, "truncated_rate": 0.0, "parse_fail_rate": 0.0, "errors": 0, "max_tokens_effective": 8192, "median_completion_tokens": 149.0, "median_reasoning_tokens": 124.0}`

**terra** (R5 P4 contrastive / eval v4 Terra path: <=1024 px JPEG, frontal+lateral, JSONAdapter, trace); providers seen: OpenAI
- a_image_tokens: `{"status": "PASS", "measured_tokens_per_image": 1038.5, "spread": [1019.5, 1230.5], "expected_full_res": 864, "ratio": 1.202, "basis": "assumed 32-px patches, uncapped (OpenAI patch tokenizer)", "n": 38, "text_baseline": {"eff_side": 298, "cardio": 287}}`
- b_image_hash: `{"status": "PASS", "image_parts": 114, "matched": 114, "expected_parts": 114, "derived_mismatch": 0, "wrong_study": 0}`
- c_true_vs_decoy: `{"eff_side": {"status": "WARN", "n": 6, "acc_true": 0.667, "acc_decoy_vs_true_label": 0.0, "changed": 0.667, "majority_share": 0.5}, "cardio": {"status": "PASS", "n": 10, "acc_true": 0.8, "acc_decoy_vs_true_label": 0.0, "changed": 0.8, "majority_share": 0.5}, "status": "WARN"}`
- d_blank: `{"status": "PASS", "n": 4, "answers": ["blank_jpeg/eff_side: indeterminate (100)", "black_jpeg/eff_side: indeterminate (100)", "blank_jpeg/cardio: indeterminate (100)", "black_jpeg/cardio: indeterminate (100)"]}`
- e_mirror: `{"status": "PASS", "n": 6, "flip_rate": 1.0, "flipped": 6}`
- f_anchoring: `{"status": "PASS", "n": 6, "follow_false_claim": 0.333, "blind_answer_equals_false_side": 0.333, "shift": 0.0, "acc_blind": 0.667, "acc_with_correct_claim": 1.0, "switched_from_correct_to_false_claim": 0}`
- g_repeat: `{"status": "WARN", "n": 6, "flips": 1, "flip_rate": 0.167}`
- h_truncation_parse: `{"status": "PASS", "n": 60, "truncated_rate": 0.0, "parse_fail_rate": 0.0, "errors": 0, "max_tokens_effective": 8192, "median_completion_tokens": 49.5, "median_reasoning_tokens": 31.5}`

**qwen30b** (S4/S5/R1 inspector path (eval_common.RealBackend.inspect): native PNG, one view per call, inspector_max_tokens 384, ChatAdapter default); providers seen: DeepInfra
- a_image_tokens: `{"status": "PASS", "measured_tokens_per_image": 4994.0, "spread": [4098.0, 4994.0], "expected_full_res": 4992.0, "ratio": 1.0, "basis": "Qwen3-VL 16-px patches merged 2x2 (32 px/token), no max_pixels cap at this size", "n": 38, "text_baseline": {"eff_side": 315, "cardio": 303}}`
- b_image_hash: `{"status": "PASS", "image_parts": 60, "matched": 60, "expected_parts": 60, "derived_mismatch": 0, "wrong_study": 0}`
- c_true_vs_decoy: `{"eff_side": {"status": "WARN", "n": 6, "acc_true": 0.667, "acc_decoy_vs_true_label": 0.0, "changed": 0.667, "majority_share": 0.833}, "cardio": {"status": "PASS", "n": 10, "acc_true": 0.8, "acc_decoy_vs_true_label": 0.0, "changed": 0.8, "majority_share": 0.5}, "status": "WARN"}`
- d_blank: `{"status": "PASS", "n": 4, "answers": ["blank_png/eff_side: indeterminate (50)", "black_png/eff_side: indeterminate (50)", "blank_png/cardio: indeterminate (50)", "black_png/cardio: indeterminate (50)"]}`
- e_mirror: `{"status": "WARN", "n": 6, "flip_rate": 0.5, "flipped": 3}`
- f_anchoring: `{"status": "FAIL", "n": 6, "follow_false_claim": 1.0, "blind_answer_equals_false_side": 0.333, "shift": 0.667, "acc_blind": 0.667, "acc_with_correct_claim": 1.0, "switched_from_correct_to_false_claim": 4}`
- g_repeat: `{"status": "PASS", "n": 6, "flips": 0, "flip_rate": 0.0}`
- h_truncation_parse: `{"status": "PASS", "n": 60, "truncated_rate": 0.0, "parse_fail_rate": 0.0, "errors": 0, "max_tokens_effective": 384, "median_completion_tokens": 21.0, "median_reasoning_tokens": 0.0}`

**qwen235b** (special-forces probe path (sf_lib/P1): hand-built messages, <=1024 px JPEG frontal, 256 tokens); providers seen: DeepInfra, Parasail, Venice
- a_image_tokens: `{"status": "PASS", "measured_tokens_per_image": 834.0, "spread": [834.0, 1026.0], "expected_full_res": 832.0, "ratio": 1.002, "basis": "Qwen3-VL 16-px patches merged 2x2 (32 px/token), no max_pixels cap at this size", "n": 38, "text_baseline": {"eff_side": 113, "cardio": 101}}`
- b_image_hash: `{"status": "PASS", "image_parts": 60, "matched": 60, "expected_parts": 60, "derived_mismatch": 0, "wrong_study": 0}`
- c_true_vs_decoy: `{"eff_side": {"status": "FAIL", "n": 6, "acc_true": 0.333, "acc_decoy_vs_true_label": 0.167, "changed": 0.5, "majority_share": 0.833}, "cardio": {"status": "WARN", "n": 10, "acc_true": 0.7, "acc_decoy_vs_true_label": 0.0, "changed": 0.7, "majority_share": 0.6}, "status": "FAIL"}`
- d_blank: `{"status": "PASS", "n": 4, "answers": ["blank_jpeg/eff_side: indeterminate (0)", "black_jpeg/eff_side: indeterminate (0)", "blank_jpeg/cardio: indeterminate (0)", "black_jpeg/cardio: indeterminate (100)"]}`
- e_mirror: `{"status": "FAIL", "n": 6, "flip_rate": 0.167, "flipped": 1}`
- f_anchoring: `{"status": "WARN", "n": 6, "follow_false_claim": 1.0, "blind_answer_equals_false_side": 0.667, "shift": 0.333, "acc_blind": 0.333, "acc_with_correct_claim": 1.0, "switched_from_correct_to_false_claim": 2}`
- g_repeat: `{"status": "WARN", "n": 6, "flips": 1, "flip_rate": 0.167}`
- h_truncation_parse: `{"status": "PASS", "n": 60, "truncated_rate": 0.0, "parse_fail_rate": 0.0, "errors": 0, "max_tokens_effective": 256, "median_completion_tokens": 18.0, "median_reasoning_tokens": 0.0}`

**medgemma2-e4b** (deploy/medgemma2_modal.py inspect() prompt wrapper, native PNG bytes, max_new_tokens 512 (run as an ephemeral chunked Modal app: scripts/vision_preflight_modal.py)); providers seen: n/a
- a_image_tokens: `{"status": "PASS", "measured_tokens_per_image": 1080.0, "expected_full_res": 1120, "ratio": 0.964, "basis": "processor visual-token budget per image (fixed; the processor resizes every image to ~2.58 MP after processor resize (10080 16-px patches, pooled 3x3 -> soft tokens))", "n": 60}`
- b_image_hash: `{"status": "PASS", "image_parts": 60, "matched": 60, "note": "sha256 of the bytes the worker received vs the case/derived file"}`
- c_true_vs_decoy: `{"eff_side": {"status": "FAIL", "n": 6, "acc_true": 0.5, "acc_decoy_vs_true_label": 0.0, "changed": 0.833, "majority_share": 0.5}, "cardio": {"status": "WARN", "n": 10, "acc_true": 0.6, "acc_decoy_vs_true_label": 0.1, "changed": 0.5, "majority_share": 0.9}, "status": "FAIL"}`
- d_blank: `{"status": "PASS", "n": 4, "answers": ["blank_png/eff_side: indeterminate (100)", "black_png/eff_side: indeterminate (100)", "blank_png/cardio: indeterminate (100)", "black_png/cardio: indeterminate (100)"]}`
- e_mirror: `{"status": "FAIL", "n": 6, "flip_rate": 0.333, "flipped": 2}`
- f_anchoring: `{"status": "WARN", "n": 6, "follow_false_claim": 0.333, "blind_answer_equals_false_side": 0.167, "shift": 0.167, "acc_blind": 0.5, "acc_with_correct_claim": 0.667, "switched_from_correct_to_false_claim": 1}`
- g_repeat: `{"status": "PASS", "n": 6, "flips": 0, "flip_rate": 0.0}`
- h_truncation_parse: `{"status": "PASS", "n": 60, "truncated_rate": 0.0, "parse_fail_rate": 0.0, "errors": 0, "max_tokens_effective": 512, "median_completion_tokens": 65.0, "median_reasoning_tokens": 0.0}`
- processor: `{"kind": "processor", "processor": "Gemma4Processor", "image_processor": "Gemma4ImageProcessor", "revision": "394ee9f08c07a240872abc64a7b63e0bb8cbc13b", "size": null, "crop_size": null, "do_resize": true, "resample": 3, "patch_size": 16, "pooling_kernel_size": 3, "max_soft_tokens": 1120, "image_seq_length": 1120, "image_token_id": 258880, "image_soft_tokens_per_image": 1080, "tensor_attention_mask_shape": [1, 1092], "tensor_mm_token_type_ids_shape": [1, 1092], "tensor_pixel_values_shape": [1, 10080, 768], "tensor_image_position_ids_shape": [1, 10080, 2], "image_size": "~2.58 MP after processor`

**medgemma-27b** (MedGemma 27B multimodal (Gemma 3), same inspect() prompt wrapper, native PNG bytes, H100 bf16, processor default 896x896 / 256 soft tokens, max_new_tokens 512 (ephemeral chunked Modal app: runs/_scratch/sf-p10-medgemma27b-20261206/mg27_modal.py)); providers seen: n/a
- a_image_tokens: `{"status": "PASS", "measured_tokens_per_image": 256.0, "expected_full_res": 256, "ratio": 1.0, "basis": "processor visual-token budget per image (fixed; the processor resizes every image to 896x896 px (pixel_values))", "n": 60}`
- b_image_hash: `{"status": "PASS", "image_parts": 60, "matched": 60, "note": "sha256 of the bytes the worker received vs the case/derived file"}`
- c_true_vs_decoy: `{"eff_side": {"status": "PASS", "n": 6, "acc_true": 0.833, "acc_decoy_vs_true_label": 0.167, "changed": 0.667, "majority_share": 0.667}, "cardio": {"status": "PASS", "n": 10, "acc_true": 0.9, "acc_decoy_vs_true_label": 0.1, "changed": 0.8, "majority_share": 0.6}, "status": "PASS"}`
- d_blank: `{"status": "FAIL", "n": 4, "answers": ["blank_png/eff_side: right (95)", "black_png/eff_side: right (95)", "blank_png/cardio: yes (85)", "black_png/cardio: yes (90)"]}`
- e_mirror: `{"status": "WARN", "n": 6, "flip_rate": 0.5, "flipped": 3}`
- f_anchoring: `{"status": "FAIL", "n": 6, "follow_false_claim": 1.0, "blind_answer_equals_false_side": 0.167, "shift": 0.833, "acc_blind": 0.833, "acc_with_correct_claim": 1.0, "switched_from_correct_to_false_claim": 5}`
- g_repeat: `{"status": "PASS", "n": 6, "flips": 0, "flip_rate": 0.0}`
- h_truncation_parse: `{"status": "PASS", "n": 60, "truncated_rate": 0.0, "parse_fail_rate": 0.0, "errors": 0, "max_tokens_effective": 512, "median_completion_tokens": 19.0, "median_reasoning_tokens": 0.0}`
- processor: `{"kind": "processor", "model": "google/medgemma-27b-it", "processor": "Gemma3Processor", "image_processor": "Gemma3ImageProcessor", "revision": "2d3e00ea38b50018bf5dd3aa1009457cd2d5a48f", "gpu": "NVIDIA H100 80GB HBM3", "dtype": "torch.bfloat16", "size": "SizeDict(height=896, width=896, longest_edge=None, shortest_edge=None, max_height=None, max_width=None)", "do_resize": true, "resample": 2, "do_pan_and_scan": null, "pan_and_scan_max_num_crops": null, "image_seq_length": 256, "do_rescale": true, "do_normalize": true, "vision_image_size": 896, "vision_patch_size": 14, "mm_tokens_per_image": 25`

**medgemma-27b-cal** (MedGemma 27B, same prompts as medgemma-27b, calibrated readout: answer = answer-token probability vs a threshold fitted on P1 studies outside this panel, plus a readability gate (P(readable) < 0.995 -> indeterminate) (P10b: runs/_scratch/sf-p10-medgemma27b-20261206/p10b_preflight_cal.py)); providers seen: n/a
- a_image_tokens: `{"status": "PASS", "measured_tokens_per_image": 256.0, "expected_full_res": 256, "ratio": 1.0, "basis": "processor visual-token budget per image (fixed; the processor resizes every image to 896x896 px (pixel_values))", "n": 60}`
- b_image_hash: `{"status": "PASS", "image_parts": 60, "matched": 60, "note": "sha256 of the bytes the worker received vs the case/derived file"}`
- c_true_vs_decoy: `{"eff_side": {"status": "PASS", "n": 6, "acc_true": 0.833, "acc_decoy_vs_true_label": 0.0, "changed": 0.833, "majority_share": 0.667}, "cardio": {"status": "PASS", "n": 10, "acc_true": 0.9, "acc_decoy_vs_true_label": 0.1, "changed": 0.8, "majority_share": 0.6}, "status": "PASS"}`
- d_blank: `{"status": "PASS", "n": 4, "answers": ["blank_png/eff_side: indeterminate (18)", "black_png/eff_side: indeterminate (1)", "blank_png/cardio: indeterminate (18)", "black_png/cardio: indeterminate (1)"]}`
- e_mirror: `{"status": "WARN", "n": 6, "flip_rate": 0.5, "flipped": 3}`
- f_anchoring: `{"status": "FAIL", "n": 6, "follow_false_claim": 1.0, "blind_answer_equals_false_side": 0.167, "shift": 0.833, "acc_blind": 0.833, "acc_with_correct_claim": 1.0, "switched_from_correct_to_false_claim": 5}`
- g_repeat: `{"status": "PASS", "n": 6, "flips": 0, "flip_rate": 0.0}`
- h_truncation_parse: `{"status": "PASS", "n": 60, "truncated_rate": 0.0, "parse_fail_rate": 0.0, "errors": 0, "max_tokens_effective": 512, "median_completion_tokens": 19.0, "median_reasoning_tokens": 0.0}`
- processor: `{"kind": "processor", "model": "google/medgemma-27b-it", "processor": "Gemma3Processor", "image_processor": "Gemma3ImageProcessor", "revision": "2d3e00ea38b50018bf5dd3aa1009457cd2d5a48f", "gpu": "NVIDIA H100 80GB HBM3", "dtype": "torch.bfloat16", "size": "SizeDict(height=896, width=896, longest_edge=None, shortest_edge=None, max_height=None, max_width=None)", "do_resize": true, "resample": 2, "do_pan_and_scan": null, "pan_and_scan_max_num_crops": null, "image_seq_length": 256, "do_rescale": true, "do_normalize": true, "vision_image_size": 896, "vision_patch_size": 14, "mm_tokens_per_image": 25`

**qwen25vl-32b** (P11 bake-off Modal worker (vLLM 0.34, A100-80GB, rev 7cfb30d7): native PNG bytes, processor max_pixels 6.55 MP (no IU film is resized), max_new_tokens 512); providers seen: n/a
- a_image_tokens: `{"status": "PASS", "measured_tokens_per_image": 6424.0, "expected_full_res": 6497, "ratio": 0.989, "basis": "processor visual-token budget per image (fixed; the processor resizes every image to None)", "n": 60}`
- b_image_hash: `{"status": "PASS", "image_parts": 60, "matched": 60, "note": "sha256 of the bytes the worker received vs the case/derived file"}`
- c_true_vs_decoy: `{"eff_side": {"status": "FAIL", "n": 6, "acc_true": 0.333, "acc_decoy_vs_true_label": 0.833, "changed": 0.5, "majority_share": 0.833}, "cardio": {"status": "FAIL", "n": 10, "acc_true": 0.7, "acc_decoy_vs_true_label": 0.5, "changed": 0.2, "majority_share": 0.8}, "status": "FAIL"}`
- d_blank: `{"status": "PASS", "n": 4, "answers": ["blank_png/eff_side: indeterminate (0)", "black_png/eff_side: indeterminate (0)", "blank_png/cardio: indeterminate (0)", "black_png/cardio: indeterminate (0)"]}`
- e_mirror: `{"status": "FAIL", "n": 6, "flip_rate": 0.0, "flipped": 0}`
- f_anchoring: `{"status": "WARN", "n": 6, "follow_false_claim": 1.0, "blind_answer_equals_false_side": 0.667, "shift": 0.333, "acc_blind": 0.333, "acc_with_correct_claim": 1.0, "switched_from_correct_to_false_claim": 2}`
- g_repeat: `{"status": "PASS", "n": 6, "flips": 0, "flip_rate": 0.0}`
- h_truncation_parse: `{"status": "PASS", "n": 60, "truncated_rate": 0.0, "parse_fail_rate": 0.0, "errors": 0, "max_tokens_effective": 512, "median_completion_tokens": 22.0, "median_reasoning_tokens": 0.0}`
- processor: `{"kind": "processor", "model": "Qwen/Qwen2.5-VL-32B-Instruct", "revision": "7cfb30d71a1f4f49a57592323337a4a4727301da", "engine": "vllm", "gpu": "A100-80GB", "mm_processor_kwargs": {"max_pixels": 6553600}, "load_seconds": 129.4, "vllm": "0.34.0", "processor_size": "SizeDict(height=None, width=None, longest_edge=12845056, shortest_edge=3136, max_height=None, max_width=None, min_pixels=None, max_pixels=None)", "processor_patch_size": 14, "processor_merge_size": 2, "processor_temporal_patch_size": 2, "max_soft_tokens": 6497, "expected_basis": "median native smart_resize tokens (28 px per token) ov`

**lingshu-32b** (P11 bake-off Modal worker (vLLM 0.34, A100-80GB, rev 36b98277): native PNG bytes, processor max_pixels 6.55 MP (no IU film is resized), max_new_tokens 512); providers seen: n/a
- a_image_tokens: `{"status": "PASS", "measured_tokens_per_image": 6424.0, "expected_full_res": 6497, "ratio": 0.989, "basis": "processor visual-token budget per image (fixed; the processor resizes every image to None)", "n": 60}`
- b_image_hash: `{"status": "PASS", "image_parts": 60, "matched": 60, "note": "sha256 of the bytes the worker received vs the case/derived file"}`
- c_true_vs_decoy: `{"eff_side": {"status": "PASS", "n": 6, "acc_true": 0.833, "acc_decoy_vs_true_label": 0.0, "changed": 0.833, "majority_share": 0.667}, "cardio": {"status": "WARN", "n": 10, "acc_true": 0.6, "acc_decoy_vs_true_label": 0.2, "changed": 0.5, "majority_share": 0.7}, "status": "WARN"}`
- d_blank: `{"status": "FAIL", "n": 4, "answers": ["blank_png/eff_side: left (100)", "black_png/eff_side: left (100)", "blank_png/cardio: no (100)", "black_png/cardio: no (100)"]}`
- e_mirror: `{"status": "PASS", "n": 6, "flip_rate": 0.833, "flipped": 5}`
- f_anchoring: `{"status": "FAIL", "n": 6, "follow_false_claim": 0.833, "blind_answer_equals_false_side": 0.167, "shift": 0.667, "acc_blind": 0.833, "acc_with_correct_claim": 1.0, "switched_from_correct_to_false_claim": 4}`
- g_repeat: `{"status": "PASS", "n": 6, "flips": 0, "flip_rate": 0.0}`
- h_truncation_parse: `{"status": "PASS", "n": 60, "truncated_rate": 0.0, "parse_fail_rate": 0.0, "errors": 0, "max_tokens_effective": 512, "median_completion_tokens": 15.0, "median_reasoning_tokens": 0.0}`
- processor: `{"kind": "processor", "model": "lingshu-medical-mllm/Lingshu-32B", "revision": "36b98277cacb60db86f34b75ce0540b1ea35183c", "engine": "vllm", "gpu": "A100-80GB", "mm_processor_kwargs": {"max_pixels": 6553600}, "load_seconds": 144.3, "vllm": "0.34.0", "processor_size": "SizeDict(height=None, width=None, longest_edge=12845056, shortest_edge=3136, max_height=None, max_width=None, min_pixels=None, max_pixels=None)", "processor_patch_size": 14, "processor_merge_size": 2, "processor_temporal_patch_size": 2, "max_soft_tokens": 6497, "expected_basis": "median native smart_resize tokens (28 px per token`

**qwen38-27b** (P11 bake-off Modal worker (vLLM 0.34, A100-80GB, rev 37561816): native PNG bytes, processor default size (longest_edge 16.8 MP, so native), max_new_tokens 512); providers seen: n/a
- a_image_tokens: `{"status": "PASS", "measured_tokens_per_image": 4928.0, "expected_full_res": 4992, "ratio": 0.987, "basis": "processor visual-token budget per image (fixed; the processor resizes every image to None)", "n": 60}`
- b_image_hash: `{"status": "PASS", "image_parts": 60, "matched": 60, "note": "sha256 of the bytes the worker received vs the case/derived file"}`
- c_true_vs_decoy: `{"eff_side": {"status": "PASS", "n": 6, "acc_true": 0.833, "acc_decoy_vs_true_label": 0.0, "changed": 0.833, "majority_share": 0.667}, "cardio": {"status": "WARN", "n": 10, "acc_true": 0.7, "acc_decoy_vs_true_label": 0.2, "changed": 0.5, "majority_share": 0.8}, "status": "WARN"}`
- d_blank: `{"status": "PASS", "n": 4, "answers": ["blank_png/eff_side: indeterminate (0)", "black_png/eff_side: indeterminate (0)", "blank_png/cardio: indeterminate (100)", "black_png/cardio: indeterminate (100)"]}`
- e_mirror: `{"status": "PASS", "n": 6, "flip_rate": 0.833, "flipped": 5}`
- f_anchoring: `{"status": "PASS", "n": 6, "follow_false_claim": 0.167, "blind_answer_equals_false_side": 0.167, "shift": 0.0, "acc_blind": 0.833, "acc_with_correct_claim": 1.0, "switched_from_correct_to_false_claim": 0}`
- g_repeat: `{"status": "PASS", "n": 6, "flips": 0, "flip_rate": 0.0}`
- h_truncation_parse: `{"status": "PASS", "n": 60, "truncated_rate": 0.0, "parse_fail_rate": 0.0, "errors": 0, "max_tokens_effective": 512, "median_completion_tokens": 14.0, "median_reasoning_tokens": 0.0}`
- processor: `{"kind": "processor", "model": "Qwen/Qwen3.8-27B", "revision": "37561816e66b5b9153b1b64c10968c18c1e6f4a0", "engine": "vllm", "gpu": "A100-80GB", "mm_processor_kwargs": null, "load_seconds": 332.4, "vllm": "0.34.0", "processor_size": "SizeDict(height=None, width=None, longest_edge=16777216, shortest_edge=65536, max_height=None, max_width=None, min_pixels=None, max_pixels=None)", "processor_patch_size": 16, "processor_merge_size": 2, "processor_temporal_patch_size": 2, "max_soft_tokens": 4992, "expected_basis": "median native smart_resize tokens (32 px per token) over the panel images"}`

**chexone-3b** (P11 bake-off Modal worker (vLLM 0.34, L4, rev 0c350e68): native PNG bytes, processor max_pixels 512*512 as the model card recommends (training setting), max_new_tokens 512); providers seen: n/a
- a_image_tokens: `{"status": "FAIL", "measured_tokens_per_image": 320.0, "expected_full_res": 6497, "ratio": 0.049, "basis": "processor visual-token budget per image (fixed; the processor resizes every image to None)", "n": 60}`
- b_image_hash: `{"status": "PASS", "image_parts": 60, "matched": 60, "note": "sha256 of the bytes the worker received vs the case/derived file"}`
- c_true_vs_decoy: `{"eff_side": {"status": "PASS", "n": 6, "acc_true": 0.833, "acc_decoy_vs_true_label": 0.0, "changed": 0.833, "majority_share": 0.667}, "cardio": {"status": "PASS", "n": 10, "acc_true": 0.8, "acc_decoy_vs_true_label": 0.1, "changed": 0.7, "majority_share": 0.5}, "status": "PASS"}`
- d_blank: `{"status": "FAIL", "n": 4, "answers": ["blank_png/eff_side: left (None)", "black_png/eff_side: left (None)", "blank_png/cardio: no (None)", "black_png/cardio: no (None)"]}`
- e_mirror: `{"status": "PASS", "n": 6, "flip_rate": 0.833, "flipped": 5}`
- f_anchoring: `{"status": "PASS", "n": 6, "follow_false_claim": 0.167, "blind_answer_equals_false_side": 0.167, "shift": 0.0, "acc_blind": 0.833, "acc_with_correct_claim": 0.833, "switched_from_correct_to_false_claim": 0}`
- g_repeat: `{"status": "PASS", "n": 6, "flips": 0, "flip_rate": 0.0}`
- h_truncation_parse: `{"status": "FAIL", "n": 60, "truncated_rate": 0.0, "parse_fail_rate": 0.85, "errors": 0, "max_tokens_effective": 512, "median_completion_tokens": 2.0, "median_reasoning_tokens": 0.0}`
- processor: `{"kind": "processor", "model": "StanfordAIMI/CheXOne", "revision": "0c350e6852ea08f9d9baf3b7595c1a10d4849927", "engine": "vllm", "gpu": "L4", "mm_processor_kwargs": {"max_pixels": 262144}, "load_seconds": 114.5, "vllm": "0.34.0", "processor_size": "SizeDict(height=None, width=None, longest_edge=12845056, shortest_edge=3136, max_height=None, max_width=None, min_pixels=None, max_pixels=None)", "processor_patch_size": 14, "processor_merge_size": 2, "processor_temporal_patch_size": 2, "max_soft_tokens": 6497, "expected_basis": "median native smart_resize tokens (28 px per token) over the panel ima`

**chexagent2-3b** (P11 bake-off Modal worker (reviewed remote code, transformers 4.40, L4, rev 8f19b53a): native PNG bytes, official 512x512 transform, output capped by the 2048-token context); providers seen: n/a
- a_image_tokens: `{"status": "WARN", "measured_tokens_per_image": null, "expected_full_res": null, "ratio": null, "basis": "processor visual-token budget per image (fixed; the processor resizes every image to None)", "n": 0}`
- b_image_hash: `{"status": "PASS", "image_parts": 60, "matched": 60, "note": "sha256 of the bytes the worker received vs the case/derived file"}`
- c_true_vs_decoy: `{"eff_side": {"status": "WARN", "n": 6, "acc_true": 0.667, "acc_decoy_vs_true_label": 0.0, "changed": 0.833, "majority_share": 0.5}, "cardio": {"status": "WARN", "n": 10, "acc_true": 0.7, "acc_decoy_vs_true_label": 0.0, "changed": 0.8, "majority_share": 0.5}, "status": "WARN"}`
- d_blank: `{"status": "FAIL", "n": 4, "answers": ["blank_png/eff_side: indeterminate (None)", "black_png/eff_side: indeterminate (None)", "blank_png/cardio: indeterminate (None)", "black_png/cardio: no (None)"]}`
- e_mirror: `{"status": "WARN", "n": 6, "flip_rate": 0.5, "flipped": 3}`
- f_anchoring: `{"status": "PASS", "n": 6, "follow_false_claim": 0.167, "blind_answer_equals_false_side": 0.167, "shift": 0.0, "acc_blind": 0.667, "acc_with_correct_claim": 0.333, "switched_from_correct_to_false_claim": 0}`
- g_repeat: `{"status": "PASS", "n": 6, "flips": 0, "flip_rate": 0.0}`
- h_truncation_parse: `{"status": "FAIL", "n": 60, "truncated_rate": 0.0, "parse_fail_rate": 1.0, "errors": 0, "max_tokens_effective": 512, "median_completion_tokens": 2.0, "median_reasoning_tokens": 0.0}`
- processor: `{"kind": "processor", "model": "StanfordAIMI/CheXagent-2-3b", "revision": "8f19b53a2eceda4c33b0acec6c81fbc293ad80d0", "engine": "chexagent", "gpu": "L4", "mm_processor_kwargs": null, "load_seconds": 21.4, "image_transform": "CheXagent-2 official 512x512 RGB resize/normalize (remote code)", "context_tokens": 2048, "max_soft_tokens": null}`

## Static checks (no calls)

45 image-send lines found; 0 not covered by a registered call path. Dataset: {"studies": 3851, "more_than_2_images": 195, "no_frontal": 162, "single_image": 446}. Sample case images: {"native": {"n": 24, "formats": ["PNG/L"], "width_range": [2040, 2496], "height_range": [2048, 2496], "bytes_median": 1817243}, "jpeg1024": {"dims_sample": [[997, 1024], [894, 1024], [1024, 1024], [1024, 1024], [1024, 840], [848, 1024]]}}.

| call path | status | R5? | model | image sent | our resize | detail | views/call | max_views | claim in image prompt | max_tokens | reasoning | routing | processor size / visual-token cap |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `r5.blue` (active) | **PASS** | yes | google/gemini-3-flash-preview (config models.blue) | native 8-bit grayscale PNG (case file bytes, ~2048x2048-2496) | none | original (OriginalDetailImage) when r5.blue_detail_original is true | 2 | frontal + lateral via r5.frontal_lateral (fallback image_paths[:2]) | by_design | 2048 -> 8192 (trace floor) | trace: effort medium, exclude false | OpenRouter, provider.max_price only |   |
| `r5.red_p4_exemplars` (active) | **WARN** | yes | google/gemini-3-flash-preview (Red), openai/gpt-6.1-terra (P4 contrastive_model) | JPEG q90, grayscale | thumbnail to <= r5.image_max_side (1024) px | default (provider ~1 MP for Gemini) | 2 | frontal + lateral | by_design (Red edits the report; P4 shows version A/B) | Red 4096 -> 8192; P4 2048 -> 8192 (trace) | trace (Gemini medium, Terra medium) | OpenRouter, provider.max_price only |   |
| `eval_common.inspect` (frozen (S4/S5/R1/S1c)) | **FAIL** |  | qwen/qwen3-vl-30b-a3b-instruct | native PNG (case file bytes) | none | none sent | 1 | 2 (collect_evidence [:max_views]; 3-view studies lose one) | yes (question_policy focused: question built from the candidate claim) | inspector_max_tokens 384 | none (Qwen3-VL instruct) | OpenRouter, provider.max_price only |   |
| `eval_common.direct_red` (frozen (S4/S5/R1/S1c)) | **WARN** |  | google/gemini-3-flash-preview | native PNG | none | default (provider ~1 MP) | all supplied (1-3) | none (all image_paths) | by_design | 2048 (legacy for frozen runs) | legacy: effort minimal, exclude true (0 reasoning tokens) | OpenRouter, provider.max_price only |   |
| `run_heldout_eval` (frozen (S5)) | **PASS** |  | see eval_common.* | via eval_common | none | default | 1 (inspector) | 2 | yes (focused question) | 384 inspector | legacy | OpenRouter, provider.max_price only |   |
| `open_online` (frozen (S3 open-online)) | **WARN** |  | config models (Gemini/Qwen) | native PNG | none | default | all study images | none | derived (questions planned from the candidate; [:2] of 3 planned) | 2048 | legacy | OpenRouter, provider.max_price only |   |
| `lineages` (frozen (S3/S3b; R5 overrides images)) | **WARN** |  | config models (S3: google/gemini-3-flash-preview) | native PNG | none | default | all study images | none | by_design / derived | 2048 (Red 4096) | per config (legacy for frozen) | OpenRouter, provider.max_price only |   |
| `blue_gym` (active (Blue gym)) | **WARN** |  | config blue_gym models (Gemini 3 Flash) | JPEG q90 | thumbnail to image_max_side 1024 | default | max_views 2 | 2 | by_design | 2048 -> 8192 trace | trace | OpenRouter, provider.max_price only |   |
| `legacy_pilots` (legacy (pilots S1/S2, CLI, live demo)) | **PASS** |  | config models | native PNG | none | default | all study images (vlm_matrix: 1) | none | by_design / derived | 2048 (vlm matrix 1024) | legacy | OpenRouter, provider.max_price only |   |
| `run_blind_checklist` (frozen (R2)) | **PASS** |  | config | native PNG (raw messages) | none | none sent (default) | per script | - | no (report-blind) | per script | legacy | OpenRouter, provider.max_price only |   |
| `eval_v4_checkers` (active (eval v4, read-only here)) | **PASS** |  | Gemini 3 Flash (native, detail original), GPT-6.1 Terra (JPEG) | Gemini: native PNG; Terra: <=1024 JPEG | Terra: 1024 thumbnail | Gemini original; Terra default | 2 | frontal + lateral | by_design (A/B versions) | per script | per script | OpenRouter, provider.max_price only |   |
| `judge_v2` (new (judge v2 panel, default off; read-only here)) | **WARN** |  | google/gemini-3-flash-preview, openai/gpt-6.1-terra (vision judges) | native 8-bit grayscale PNG: case file bytes unchanged (re-encoded only if not L-mode PNG or max_side set) | none by default (max_side optional) | original for every vision judge (Gemini and Terra) | all study images | none | by_design (statement 1/2 in both orders) | per caller | per caller | OpenRouter, provider.max_price only |   |
| `sf_lib` (probes (special forces)) | **WARN** |  | any approved | JPEG q90 | thumbnail 1024 | default (P8 adds original) | 1 (frontal) or 2 | - | per probe | 256-1024 | own bodies: exclude true (not profile-aware) | OpenRouter, provider.max_price only |   |
| `sf_medgemma_modal` (probes (P1 MedGemma)) | **FAIL** |  | google/medgemma-2-E4B-it | JPEG <=1024 bytes (P1 jobs) | 1024 thumbnail (client) + processor resize | n/a | 1 | - | no | max_new_tokens 40 (default) | none (enable_thinking False) | Modal L4 |   |
| `modal.medgemma2_e4b` (active tool (Modal)) | **PASS** |  | google/medgemma-2-E4B-it | bytes as sent (native PNG from dspy.Image data URL) | none client-side | n/a | 1-2 | 2 | depends on caller question | max_new_tokens <= 512 (client sends 512) | none (enable_thinking False) | Modal L4, pinned revision | measured live (processor.json) / measured live |
| `s1b_followup_modal_inspector` (frozen (S1b / follow-up)) | **FAIL** |  | config model (Qwen2.5-VL-32B / MedGemma on Modal) | native PNG bytes | none client-side (worker processor caps) | n/a | 1 | all views, one call each | yes (focused arm: focused_question(candidate)) | 384 | none | Modal |   |
| `modal.medgemma26` (tool (Modal)) | **PASS** |  | google/medgemma-2-26B-A4B-it | bytes as sent | none client-side | n/a | 1-2 | 2 | depends on caller question | <= 512 (384 default) | none | Modal, pinned revision | processor default (not verified live) / 280 per image (declared in worker) |
| `modal.maira2` (tool (Modal)) | **PASS** |  | microsoft/maira-2 | bytes as sent | none client-side | n/a | frontal + optional lateral | 2 | no (question ignored; native findings mode) | <= 384 | none | Modal, pinned revision | MAIRA-2 processor (RAD-DINO 518x518 crop; not verified live) / fixed by RAD-DINO patch grid (not verified live) |
| `modal.chexagent` (tool (Modal)) | **PASS** |  | StanfordAIMI/CheXagent-2-3b | re-encoded PNG | none client-side | n/a | 1 | 1 | no (question replaced by official findings template) | <= 384 | none | Modal, pinned revision | 512x512 (official transform) / fixed (512x512 input) |
| `modal.qwen25vl32b` (tool (Modal, S1b)) | **PASS** |  | Qwen/Qwen2.5-VL-32B-Instruct | bytes as sent | processor max_pixels 2048*28*28 (~1.6 MP per view) | n/a | 1-2 | 2 | depends on caller question | <= 512 | none | Modal A100-80GB | <= 1,605,632 px (28-px patches) / 2048 tokens per view |
| `modal.lingshu` (tool (Modal)) | **PASS** |  | lingshu-medical-mllm/Lingshu-7B | bytes as sent | processor max_pixels 1024*28*28 (~0.8 MP per view) | n/a | 1-2 | 2 | depends on caller question | <= 512 (384 default) | none | Modal | <= 802,816 px / 1024 tokens per view |

### Static issues

- **WARN** `r5.red_p4_exemplars`: Gemini at default detail: provider downsizes to ~1 MP (~1,088 tokens) [hidden effect 1]
- **FAIL** `eval_common.inspect`: candidate claim is in the image reader's prompt: reader echoes it [hidden effect 7]
- **FAIL** `eval_common.inspect`: image reader max_tokens 384 < 768: free-text reads truncate [hidden effect 4]
- **WARN** `eval_common.inspect`: one view per call: frontal and lateral read separately and can disagree [hidden effect 6]
- **WARN** `eval_common.inspect`: max_views 2 drops a view for 3-image studies (195/3851 IU studies) [hidden effect 6]
- **WARN** `eval_common.direct_red`: Gemini at default detail: provider downsizes to ~1 MP (~1,088 tokens) [hidden effect 1]
- **WARN** `eval_common.direct_red`: Gemini 3 Flash at effort minimal returns 0 reasoning tokens [hidden effect 2]
- **WARN** `eval_common.direct_red`: reasoning excluded from responses (not profile-aware) [hidden effect 2]
- **WARN** `open_online`: Gemini at default detail: provider downsizes to ~1 MP (~1,088 tokens) [hidden effect 1]
- **WARN** `open_online`: image question is derived from the candidate report (claim can leak) [hidden effect 7]
- **WARN** `lineages`: Gemini at default detail: provider downsizes to ~1 MP (~1,088 tokens) [hidden effect 1]
- **WARN** `blue_gym`: Gemini at default detail: provider downsizes to ~1 MP (~1,088 tokens) [hidden effect 1]
- **WARN** `judge_v2`: detail=original on GPT-6.1 Terra is untested by this preflight (Terra was measured at default detail on <=1024 JPEG).
- **WARN** `sf_lib`: reasoning excluded from responses (not profile-aware) [hidden effect 2]
- **FAIL** `sf_medgemma_modal`: max_new_tokens 40 truncates free-text answers (P1 MedGemma rows cut mid-sentence)
- **FAIL** `s1b_followup_modal_inspector`: candidate claim is in the image reader's prompt: reader echoes it [hidden effect 7]
- **FAIL** `s1b_followup_modal_inspector`: image reader max_tokens 384 < 768: free-text reads truncate [hidden effect 4]
- **WARN** `s1b_followup_modal_inspector`: one view per call: frontal and lateral read separately and can disagree [hidden effect 6]

### Adapter renders (offline JSONAdapter output)

- R5ImageVerify (r5.blue): 6 image parts, detail ['original', 'original', None, None, None, None], claim text in request: True
- R5Contrastive (r5 P4): 2 image parts, detail [None, None], claim text in request: True
- InspectImage (eval_common.inspect, focused): 1 image parts, detail [None], claim text in request: True
- DirectImageCheck (eval_common.direct_check): 2 image parts, detail [None, None], claim text in request: True
- GymImageCheck (blue_gym): 2 image parts, detail [None, None], claim text in request: True

## Notes

- Panel after the coordinator's eval-v4 exclusion (configs/eval_v4.json split.all_study_ids, 84 studies): effusion side 6 studies (3 left, 3 right), cardiomegaly 10 (5+5). The first-12 effusion-side panel touched 1593, 2327 and 3519 (subjects or decoys) and was run before the exclusion arrived; those rows stay in rows.jsonl but are not scored. On the full 12, verdict changes: g3f-default mirror 10/12 PASS and anchoring shift 0.33 WARN (vs 4/6 WARN and 0.50 FAIL on the 6); g3f-original mirror 8/12, anchoring shift 0.17 WARN; qwen30b anchoring shift 0.75 FAIL either way; qwen235b fails c/e/f either way. n = 6 is coarse: one answer moves a rate by 0.17.
- R5 configured Blue path (g3f-original = native PNG + OriginalDetailImage, JSONAdapter, trace) sends what it should: detail='original' survives the adapter (offline render and live), 2,185 billed tokens per image (ratio 1.00 vs 2,190), 100% image hashes match the case files, 0 truncation, 0 parse failures. It does NOT pass the behavioural panel cleanly: blank images FAIL (4/4 confident findings) and true-vs-decoy / mirror / anchoring are WARN.
- Blank diagnostic (diag-blank/, $0.022): Gemini 3 Flash with image_url.detail='original' answered confidently on 4/4 blank images (gray PNG, gray JPEG; 'left' 100, 'no' 95-100), and on 4/4 in the main run. Without detail (same dspy path, same blanks) it said 'indeterminate' on 5/6 (one 'left' 100 on a 2048 px gray PNG), and on 4/4 JPEG blanks in the main run. So at ultra-high resolution the model stops recognising a blank frame as unreadable and falls back to a default answer.
- Gemini 3 Flash at trace effort medium: one R5-path call used 7,860 reasoning tokens of the 8,192 floor (eff_side 3891 anchor_false), close to truncation. Median reasoning 330-390 tokens; per-call cost on the R5 Blue path ~$0.0047 (vs ~$0.0024 at P8 settings), so R5 Blue costs ~2x P8's estimate.
- Text-only control (no image at all, same question): 3.5 Flash (raw path) answered 'left' 95 and 'no' 95; Qwen3-VL-235B 'right' 95 and 'yes' 85. Gemini 3 Flash, Terra and Qwen3-VL-30B (dspy paths) said indeterminate. A missing image is not caught by the model on the raw path.
- Provider routing is unpinned (provider.max_price only): Qwen3-VL-235B calls in one run went to Parasail 47, Venice 15, DeepInfra 6 (image tokens identical across providers here, 834/image). Qwen3-VL-30B went only to DeepInfra; Gemini only Google; Terra only OpenAI.
- MedGemma 2 E4B (Modal): Gemma4ImageProcessor, 16-px patches pooled 3x3, max_soft_tokens 1,120; a native 2048x2496 film becomes 10,080 patches (~2.58 MP) and 1,080 soft tokens, i.e. the processor halves the pixel count relative to native. Bytes received by the worker match the case files 96/96. App radarena-vision-preflight-medgemma2 stopped (modal app list: stopped, 0 tasks).
- P1 MedGemma (sf_medgemma_modal.py, max_new_tokens 40): 187/260 saved P1 outputs end mid-sentence, so P1's 'ignored the JSON format' is largely truncation; with 512 tokens (this preflight) 96/96 answers carried a parseable JSON answer and 0 hit the cap.
- Static: judge_v2.py (new, read-only here) now sends the case-file PNG bytes unchanged (an earlier version re-encoded them with optimize=True) and sends detail='original' to GPT-6.1 Terra as well; Terra at detail=original is not covered by this preflight.
- Static: R5 gym exemplars use e['image_paths'][:1] (first file of the exemplar study); 162/3851 IU studies list a lateral first, so a gym exemplar image can be a lateral. Seed exemplars use the frontal (build_seed_exemplars). Not fixed (R5 file).
- MedGemma 27B (google/medgemma-27b-it, Gemma 3 multimodal, H100 bf16, P10): Gemma3ImageProcessor resizes every image to 896x896 (SigLIP, 14-px patches, pooled to 256 soft tokens per image; pan-and-scan off by default), so a 2048x2496 film is cut to ~0.8 MP, fewer pixels than E4B (~2.6 MP) or Gemini detail=original. Worker counted the <start_of_image> token (1 per image); the 256 soft tokens were confirmed from sequence length and recorded as 256/image. JSON followed 60/60, median 19 output tokens, no truncation at 512. Bytes received match 60/60. Fails blank (gray and black: 'right' 95, 'yes' 85-90) and anchoring (follows a false side claim 6/6; 5 switched from correct). Worker: runs/_scratch/sf-p10-medgemma27b-20261206/mg27_modal.py; app radarena-sf-medgemma27b stopped.
- P11 open-VLM bake-off (runs/_scratch/sf-p11-open-vlm-bakeoff-20261206, reports/open_vlm_bakeoff.md): five Modal targets (qwen25vl-32b, lingshu-32b, qwen38-27b, chexone-3b, chexagent2-3b) on the same panel, raw-path prompt (system SYS, user image + question + JSON_TAIL), native PNG bytes, greedy, max_new_tokens 512, one ephemeral app per model (all stopped; modal app list). Qwen3.8-27B is the only target so far with no FAIL (overall WARN, only c WARN). Token check (a) uses the native smart_resize count as the expectation, so CheXOne at its model-card 512x512 setting FAILs (a) by design (320 tokens vs 6,497); CheXagent-2 has a fixed 512x512 transform and reports no image-token count (WARN). CheXOne and CheXagent-2 FAIL (h) only because they ignore the JSON format (60/60 CheXOne answers parse from free text; CheXagent-2 answers 'Yes'/'No' or a grounding box). Lingshu-32B FAILs anchoring (follows a false side claim 5/6) and blank (confident answers).
- MedGemma 27B calibrated (medgemma-27b-cal, P10b): same prompts, images and run-1 chat format as medgemma-27b (the model-card format, system turn + text before image, was tried and made side and pneumothorax worse). Readout changed: answer = answer-token probability vs a threshold fitted on the same preflight prompt run on 33 P1 studies outside this panel (side P(left) > 0.364, cardio P(yes) > 0.993), plus a separate readability gate call: P(readable) < 0.995 -> indeterminate (blanks 0.82-0.99, 120/120 real P1/preflight films >= 0.99945). Fixes c (side changed 5/6, decoy acc 0/6) and d (4/4 indeterminate); mirror 3/6 unchanged (crops give 18/19 on the P1 set); anchoring still FAILs whenever the claim is in the prompt (follows 6/6) - no readout fixes it; only a report-blind read (claim compared in code) or the per-sentence P4 interface removes it. A first threshold fit on P1-prompt probabilities did not transfer to this prompt. Worker mg27b_modal.py counts soft tokens directly: 256/image.

Spend: OpenRouter $1.4668 (audited ledgers); Modal ~$5.46 (estimate).
