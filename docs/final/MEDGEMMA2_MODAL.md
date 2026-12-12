# MedGemma 2 on Modal: development pilot

Status December 5, 2026: local adapter and dry-run pilot implemented; cloud image build and gated config access verified, with GPU deployment blocked pending a Modal payment method. No model-weight download, GPU inference or quality result yet. Offline tests exercise boundaries and accounting with synthetic responses. GPU runtime compatibility, L4 memory fit, image preprocessing and output parsing require a real smoke test.

The user confirmed **MedGemma 2**, not Gemma 2 or MedGemma 1.5. Start with `google/medgemma-2-E4B-it`. The [checkpoint card](https://huggingface.co/google/medgemma-2-E4B-it) recommends recent Transformers support. Its E4B name is not its total weight count; do not size the GPU from “4B” alone. The 26B MoE checkpoint is a later comparison, not an enabled default. The older `STRONGER_MODELS_AND_MODAL.md` describes a different 1.5 proposal and dated prices.

## What changes

`BlueVerifier(..., image_tool=...)` and `StructuredBlueVerifier(..., image_tool=...)` accept an optional focused inspector. The inspector gets only inline image bytes and a question. Red's model, the planner, final assessment and direct VLM baseline remain separately configured. Existing CLI and Live Arena behavior remain unchanged; the new pilot is a terminal research path.

`src/radarena/medgemma.py` uses authenticated Modal RPC, checks the model/revision in responses, logs image hashes instead of pixels, persists attempted calls (including failures), and never labels unknown GPU costs as zero. The remote worker uses no public HTTP endpoint, one L4 worker, no warm minimum, a 30-second scale-down window, a 180-second method timeout, a 900-second startup timeout and a 512-token generation cap. The GPU choice is provisional.

Decoding is greedy with thinking disabled and processor-default image token settings. This is an explicitly bounded experiment configuration, not a reproduction of Google's sampled benchmark settings. Record actual resolution/token behavior before final evaluation. Model observations remain fallible; the tool does not supply a clinical verdict. Final response parsing follows the checkpoint's documented processor interface.

## Offline preflight

From the repo root, after installing the normal environment and preparing local data:

```bash
uv run python scripts/pilot_medgemma2.py --output runs/medgemma2-preflight
```

This verifies the frozen benchmark and image hashes and writes a plan for the first development study and its unchanged control. It makes zero inference calls. It intentionally refuses an existing output directory. It does not test Modal credentials, gated checkpoint access or GPU compatibility.

## Cloud setup and bounded execution

1. Accept the checkpoint's HAI-DEF access terms in Hugging Face using the account that owns your token. Obtain the exact checkpoint commit SHA from its file history. Do not use `main` for a reported run.
2. Install/authenticate the optional Modal client: `uv run --with 'modal==1.7.0' modal setup`. Local Modal configuration exists on this machine, but account validity has not been checked.
3. In the Modal dashboard, create secret `radarena-huggingface` containing an authorized `HF_TOKEN`. No HF token was found in this project's shell configuration; a remote Modal secret may already exist and has not been inspected. Never paste tokens into a report or commit them.
4. Confirm available project compute budget and Modal billing controls. Deploy with:

```bash
uv run --with 'modal==1.7.0' modal deploy deploy/medgemma2_modal.py
```

5. Set `MEDGEMMA_REVISION` in the shell to the exact 40-character checkpoint commit SHA, then run one paired development study in a NEW directory:

```bash
uv run --with 'modal==1.7.0' python scripts/pilot_medgemma2.py \
  --revision "$MEDGEMMA_REVISION" \
  --output runs/medgemma2-dev-01 --limit-studies 1 \
  --max-openrouter-cost .50 --execute
```

The general and specialist arms use the SAME configured planner, empty starting memory by default, candidate/control, two-check maximum and empty optional context/reference inputs. Supply `--blue-memory` to give BOTH arms the same checkpoint. No Red is regenerated. A single pair tests mechanics and gross failures, not effectiveness. Start with one pair, inspect typed observations and image usage, then register a broader development comparison.

The script saves a plan, per-arm verdicts and errors, OpenRouter audit, Modal attempt log and mechanical synthetic-edit metrics. Its experimental order is general then specialist for each case; this is not a latency-balanced benchmark. It stops on a failure and does not silently retry/resume or replace cases. Use new run directories after fixing problems. Frozen-checkpoint training and the four-arm final memory experiment are separate work.

## Costs and shutdown

The `$0.50` argument caps only audited OpenRouter calls. Modal request limits are not a dollar bound. Startup, model loading, idle worker time, CPU/RAM, storage and inference may all incur charges. Reconcile actual Modal usage before scaling beyond the first study; the script records `null` for unknown Modal costs. The historical $10 project cap remains a planning constraint, and remaining credit has not been established.

Stop the deployed app from the Modal dashboard or with `uv run --with 'modal==1.7.0' modal app stop radarena-medgemma2` when finished. Cached weights occupy a separate volume; do not delete shared volumes without checking their use. Confirm the app has stopped and review billing, rather than assuming the client exiting stops deployed resources.

Sources checked: [Google model card](https://developers.google.com/health-ai-developer-foundations/medgemma/model-card), [checkpoint usage](https://huggingface.co/google/medgemma-2-E4B-it), [Modal lifecycle](https://modal.com/docs/guide/lifecycle-functions), [autoscaling](https://modal.com/docs/guide/scale). Dependency pins in the experimental worker are proposed pins and have not been built remotely.

## Access and reproducibility for another user

OpenRouter's public model catalog was checked December 5, 2026 and contained no MedGemma entry. An OpenAI-compatible endpoint is not automatically an OpenRouter-hosted model. This implementation therefore keeps OpenRouter and Modal as two separate services.

For the one-study pilot the explicit general-model default is `google/gemini-2.5-flash`, which already has audited price/context bounds in the repository. `--general-model` selects another approved model without changing `.env`. Newer Pro-class models were found in the current catalog, but need compatible budget accounting and a cost check before enabling them; availability alone does not establish a RadArena accuracy ranking. We do not bypass the audit allowlist to try a model.

A grader can deploy the committed worker into THEIR OWN Modal workspace and provide their own accepted HF checkpoint token plus their own OpenRouter key. Our app name resolves within the authenticated Modal environment, so they do not need our Modal account or credentials. They need checkpoint access, not ownership of the model. Record their deployment/library versions and GPU as part of the rerun.

The checkpoint revision verified for this pilot is `394ee9f08c07a240872abc64a7b63e0bb8cbc13b`; its public metadata reports last modification December 3, 2026. The prepared configuration is `configs/medgemma2_pilot.json`. Another user can rerun fixed inputs and settings, but provider/backend differences may change predictions. Saved outputs and `scripts/reproduce_results.py` support exact metric recomputation separately from fresh inference. No remote secret has been created by this session.


## Setup update after secret creation — December 5, 2026

The user created Modal secret `huggingface-secret` containing `HF_TOKEN`. Deploy using `RADARENA_HF_SECRET=huggingface-secret` before the command to select it; the default documented secret name is still supported. The container image built successfully with the pinned package set, but Modal refused L4 function deployment until a payment method is added. The failed app is stopped with zero running tasks; no GPU inference has occurred. A separate CPU-only config-download check is being used to validate checkpoint authorization.

The former Gemini 2.5 Flash pilot default is no longer served. The pilot now uses Gemini 3.1 Pro Preview for TEXT planning/assessment, with `qwen/qwen3-vl-30b-a3b-instruct` as the general vision inspector. Only that inspector changes to MedGemma in the other arm. Pro's new audited profile rejects image input, limits serialized text/schema payloads to 32 KiB, reserves one token per byte plus 1,024 framing tokens and the output cap, and retains existing per-run USD/call guards. Its price caps and model metadata are recorded in `configs/pilot_model_catalog_2026-12-05.json`. The prototype's default `.env` was not modified.

After billing is enabled, the prepared one-study command is:

```bash
RADARENA_HF_SECRET=huggingface-secret uv run --with 'modal==1.7.0' modal deploy deploy/medgemma2_modal.py
uv run --with 'modal==1.7.0' python scripts/pilot_medgemma2.py \
  --revision 394ee9f08c07a240872abc64a7b63e0bb8cbc13b \
  --output runs/medgemma2-dev-2026-12-05 --limit-studies 1 \
  --max-openrouter-cost .50 --execute
```

This is a fixed lexical laterality edit and unchanged control from development study 1094, two views each. No memory is trained in this pilot and no clinical validity label is implied by provenance.

The CPU access check completed successfully; see `reports/medgemma2_access_2026-12-05.json`. It downloaded `config.json` only and then stopped its ephemeral app. The user has been asked to add a Modal payment method; no inference run has occurred.

## Completed pilot update

The billing block was cleared and the one-study comparison completed. The worker now includes torchvision 0.24.1 with CPU import validation; model loading occurs inside the RPC method with a 600-second timeout, and the scale-down window is 120 seconds. Explicit amended resume preserves successful episode outputs and all failure attempts. L4 fit the model; successful generations took 7–10 seconds. MedGemma flagged both the edited and unchanged report, so this pilot does not establish a quality gain. The deployed app was stopped. See the run results and amendments at `runs/medgemma2-dev-2026-12-05/`; dated setup blocks above describe the earlier progression, not the final live state.
