"""Authenticated CheXagent-2 RPC; no HTTP endpoint.

Deploy (root agent only): uv run --with modal==1.7.0 modal deploy deploy/chexagent_modal.py
Call modal.Cls.from_name('radarena-chexagent2', 'MedicalInspector')(
    revision=PINNED_REVISION).inspect.remote([png_bytes], question, 384).

Reviewed pinned configuration/model/tokenizer/visual source before opting into
trust_remote_code. Upstream visual code requires transformers==4.40.0 and
loads a separate SigLIP repo; both snapshots are pinned below. Local snapshot
paths also pin the tokenizer loaded inside the model constructor. MIT model
card; upstream derived source retains Apache-2.0 notices; research use only.
"""
import modal

MODEL_ID = "StanfordAIMI/CheXagent-2-3b"
PINNED_REVISION = "8f19b53a2eceda4c33b0acec6c81fbc293ad80d0"
VISION_ID = "StanfordAIMI/XraySigLIP__vit-l-16-siglip-384__webli"
VISION_REVISION = "f0edbf5d90dba44edb7f4f96d8663537cb0749bf"
app = modal.App("radarena-chexagent2")
weights = modal.Volume.from_name("radarena-chexagent2-weights", create_if_missing=True)


def validate_runtime():
    """CPU build check: dependencies only; no weights or GPU allocation."""
    import albumentations
    import cv2
    import einops
    import matplotlib
    import pyarrow
    import requests
    import sentencepiece
    import torch
    import torchvision
    import transformers
    from transformers import AutoConfig, AutoModelForCausalLM, AutoTokenizer
    assert transformers.__version__ == "4.40.0"
    assert torch.__version__.startswith("2.7.1")
    assert torchvision.__version__.startswith("0.22.1")
    assert all((AutoConfig, AutoModelForCausalLM, AutoTokenizer))


image = (
    modal.Image.debian_slim(python_version="3.11")
    .pip_install(
        "torch==2.7.1", "torchvision==0.22.1", "transformers==4.40.0",
        "accelerate==0.30.1", "huggingface-hub==0.36.0", "numpy==1.26.4",
        "pillow==11.3.0", "albumentations==1.3.1", "opencv-python-headless==4.10.0.84",
        "einops==0.8.1", "pyarrow==19.0.1", "matplotlib==3.9.4",
        "requests==2.32.5", "sentencepiece==0.2.1", "protobuf==5.29.5",
    )
    .run_function(validate_runtime)
    .env({"HF_HOME": "/weights", "HF_HUB_DISABLE_TELEMETRY": "1"})
)


@app.cls(
    image=image, gpu="L4", cpu=2, memory=16384, min_containers=0,
    max_containers=1, scaledown_window=30, timeout=600, startup_timeout=600,
    retries=0, volumes={"/weights": weights},
    secrets=[modal.Secret.from_name("huggingface-secret")],
)
class MedicalInspector:
    revision: str = modal.parameter()

    def _load_model(self):
        import os
        import time
        import torch
        from huggingface_hub import snapshot_download
        from transformers import AutoConfig, AutoModelForCausalLM, AutoTokenizer
        start = time.monotonic()
        print("chexagent phase=download_start", flush=True)
        local = snapshot_download(MODEL_ID, revision=self.revision, token=os.environ.get("HF_TOKEN"))
        vision = snapshot_download(VISION_ID, revision=VISION_REVISION, token=os.environ.get("HF_TOKEN"))
        print(f"chexagent phase=download_done seconds={time.monotonic()-start:.3f}", flush=True)
        config = AutoConfig.from_pretrained(local, trust_remote_code=True, local_files_only=True)
        config.name_or_path = local
        config.visual = dict(config.visual, vision_model_name_or_path=vision)
        tokenizer = AutoTokenizer.from_pretrained(local, trust_remote_code=True, local_files_only=True)
        model = AutoModelForCausalLM.from_pretrained(
            local, config=config, trust_remote_code=True, local_files_only=True,
            torch_dtype=torch.bfloat16, device_map={"": "cuda:0"},
            use_safetensors=True,
        ).eval()
        # The reference API explicitly calls model.to(dtype) AFTER loading.
        # Nested constructors can retain FP32 parameters (e.g. embeddings/norms)
        # despite from_pretrained(torch_dtype=...). Phi attention disables CUDA
        # autocast internally, so outer autocast cannot repair mixed inputs.
        from collections import Counter
        before_dtypes = dict(Counter(str(p.dtype) for p in model.parameters() if p.is_floating_point()))
        model = model.to(device="cuda:0", dtype=torch.bfloat16)
        after_dtypes = dict(Counter(str(p.dtype) for p in model.parameters() if p.is_floating_point()))
        if set(after_dtypes) != {"torch.bfloat16"}:
            raise RuntimeError("CheXagent floating parameters did not normalize to BF16")
        print(f"chexagent phase=dtype_normalized before={before_dtypes} after={after_dtypes}", flush=True)
        def dtype_probe(label):
            emitted = False
            def hook(module, args, kwargs):
                nonlocal emitted
                value = args[0] if args else kwargs.get("hidden_states")
                if value is None:
                    value = kwargs.get("pixel_values")
                if not emitted:
                    print(f"chexagent phase=dtype_probe boundary={label} "
                          f"input_dtype={getattr(value, 'dtype', None)} "
                          f"weight_dtype={module.weight.dtype} autocast={torch.is_autocast_enabled()}", flush=True)
                    emitted = True
            return hook
        model.model.visual.model.embeddings.patch_embedding.register_forward_pre_hook(
            dtype_probe("vision_patch_embedding"), with_kwargs=True)
        model.model.layers[0].self_attn.q_proj.register_forward_pre_hook(
            dtype_probe("decoder_first_q_proj"), with_kwargs=True)
        torch.cuda.synchronize()
        self.model, self.tokenizer = model, tokenizer
        self.load_seconds = time.monotonic() - start
        weights.commit()
        print(f"chexagent phase=load_done seconds={self.load_seconds:.3f} "
              f"allocated_bytes={torch.cuda.memory_allocated()} "
              f"reserved_bytes={torch.cuda.memory_reserved()}", flush=True)

    @modal.method()
    def inspect(self, images: list[bytes], question: str, max_new_tokens: int = 384) -> dict:
        import hashlib
        import io
        import pathlib
        import tempfile
        import time
        import warnings
        import torch
        from PIL import Image
        if self.revision != PINNED_REVISION:
            raise ValueError("Only the reviewed pinned CheXagent revision is supported")
        if not isinstance(images, list) or len(images) != 1:
            raise ValueError("Expected exactly one image byte string")
        if not isinstance(question, str) or not question.strip() or len(question) > 4000:
            raise ValueError("Expected a nonempty question of at most 4000 characters")
        if "<|" in question or "\x00" in question:
            raise ValueError("Question cannot contain model control tokens")
        if type(max_new_tokens) is not int or not 1 <= max_new_tokens <= 384:
            raise ValueError("Output cap must be an integer from 1 to 384")
        # Re-encode decoded pixels to fresh temporary files. Model image paths
        # never come from user text; upstream's HTTP image loader is not used.
        with tempfile.TemporaryDirectory(prefix="cxr-") as directory:
            paths = []
            for index, raw in enumerate(images):
                if not isinstance(raw, bytes) or not raw or len(raw) > 12 * 1024 * 1024:
                    raise ValueError("Each image must contain 1 byte to 12 MiB")
                with warnings.catch_warnings():
                    warnings.simplefilter("error", Image.DecompressionBombWarning)
                    with Image.open(io.BytesIO(raw)) as picture:
                        if picture.format not in ("PNG", "JPEG") or getattr(picture, "n_frames", 1) != 1:
                            raise ValueError("Expected a single-frame PNG or JPEG")
                        if min(picture.size) < 32 or max(picture.size) > 8192 or picture.width * picture.height > 20_000_000:
                            raise ValueError("Image dimensions exceed bounded CXR input")
                        picture.load()
                        path = str(pathlib.Path(directory) / f"view-{index}.png")
                        picture.convert("RGB").save(path)
                        paths.append(path)
            cold = getattr(self, "model", None) is None
            if cold:
                self._load_model()
            # Official findings_generation() template with empty indication. The
            # caller question is intentionally not treated as clinical history.
            start = time.monotonic()
            query = self.tokenizer.from_list_format(
                [{"image": path} for path in paths] + [{"text":
                    'Given the indication: "", write a structured findings section for the CXR.'}])
            conv = [{"from": "system", "value": "You are a helpful assistant."},
                    {"from": "human", "value": query}]
            input_ids = self.tokenizer.apply_chat_template(
                conv, add_generation_prompt=True, return_tensors="pt")
            input_len = int(input_ids.shape[-1])
            context_limit = int(self.model.config.max_position_embeddings)
            if input_len + max_new_tokens > context_limit:
                raise ValueError("Question/images/output exceed the 2048-token native context; "
                                 "use one view per call and/or a shorter question/output cap")
            torch.cuda.reset_peak_memory_stats()
            print(f"chexagent phase=generation_start input_tokens={input_len} images={len(paths)}", flush=True)
            generation = dict(do_sample=False, num_beams=1, temperature=1.0,
                              top_p=1.0, use_cache=True, max_new_tokens=max_new_tokens)
            # Explicit post-load BF16 normalization follows the official API;
            # upstream Phi attention itself disables autocast.
            with torch.inference_mode():
                output = self.model.generate(input_ids.to("cuda:0"), **generation)[0]
            torch.cuda.synchronize()
            generated = output[input_len:]
            # Unlike the reference's [:-1], only remove actual special tokens;
            # preserve the final text token when generation reaches its cap.
            observation = self.tokenizer.decode(generated, skip_special_tokens=True).strip()
            if not observation:
                raise ValueError("CheXagent returned an empty observation")
            elapsed = time.monotonic() - start
            free, total = torch.cuda.mem_get_info()
            gpu = {"requested": "L4", "name": torch.cuda.get_device_name(0),
                   "total_bytes": total, "free_bytes": free,
                   "allocated_bytes": torch.cuda.memory_allocated(),
                   "reserved_bytes": torch.cuda.memory_reserved(),
                   "peak_allocated_bytes": torch.cuda.max_memory_allocated()}
            print(f"chexagent phase=generation_done seconds={elapsed:.3f} "
                  f"output_tokens={len(generated)} peak_allocated_bytes={gpu['peak_allocated_bytes']}", flush=True)
            return {
                "model": MODEL_ID, "revision": self.revision,
                "observation": observation,
                "limitations": "Fallible research CXR model; no validated report-error or laterality "
                    "verification. Native 2048-token context usually requires one view per call. "
                    "Question adapted to native neutral findings generation with empty indication.",
                "worker_sha256": hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),
                "generation": dict(generation, precision="explicit_post_load_model_to_bfloat16", autocast=False, question_adaptation="replaced by official findings_generation template; empty indication",
                                   native_prompt='Given the indication: "", write a structured findings section for the CXR.',
                                   image_transform="official 512x512 RGB resize/normalize"),
                "load_seconds": self.load_seconds if cold else 0.0,
                "inference_seconds": elapsed, "input_tokens": input_len,
                "output_tokens": int(len(generated)), "images_supplied": len(images),
                "gpu": gpu, "first_request_in_container": cold,
                "output_cap_reached": len(generated) >= max_new_tokens,
                "vision_model": VISION_ID, "vision_revision": VISION_REVISION,
            }
