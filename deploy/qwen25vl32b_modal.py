"""Authenticated Modal RPC worker for Qwen2.5-VL-32B-Instruct (S1b larger-inspector test).

Modeled on deploy/medgemma2_modal.py: no public HTTP endpoint, pinned HF revision,
deterministic decoding, per-view calls from the client, one GPU worker, no warm minimum.

Fallback choice: google/medgemma-27b-it was the first choice but the HF token in the
Modal secret has no access (GatedRepoError 403; reports/medgemma27b_access_2026-12-06.json).

Prefetch weights on CPU (avoids paying GPU time for the download):
  RADARENA_HF_SECRET=huggingface-secret uv run --with 'modal==1.7.0' modal run deploy/qwen25vl32b_modal.py::prefetch --revision <sha>
Deploy:
  RADARENA_HF_SECRET=huggingface-secret uv run --with 'modal==1.7.0' modal deploy deploy/qwen25vl32b_modal.py
Stop:
  uv run --with 'modal==1.7.0' modal app stop radarena-qwen25vl32b --yes
"""
import os
import hashlib
from pathlib import Path
import modal

MODEL_ID = "Qwen/Qwen2.5-VL-32B-Instruct"
GPU = "A100-80GB"
# Cap visual tokens per view (~2048 tokens of 28x28 patches). Chest films are ~2048x2500
# pixels; the processor default (12.8M px) would give ~6.5k tokens per view.
MAX_PIXELS = 2048 * 28 * 28
MIN_PIXELS = 256 * 28 * 28

app = modal.App("radarena-qwen25vl32b")
HF_SECRET_NAME = os.getenv("RADARENA_HF_SECRET", "radarena-huggingface")
weights = modal.Volume.from_name("radarena-qwen25vl32b-weights", create_if_missing=True)


def validate_runtime():
    """Catch missing processor dependencies during the CPU image build."""
    from transformers import AutoProcessor, AutoModelForImageTextToText, Qwen2_5_VLForConditionalGeneration
    import torchvision
    assert AutoProcessor and AutoModelForImageTextToText and Qwen2_5_VLForConditionalGeneration
    assert torchvision.__version__.startswith("0.24.1")


image = (modal.Image.debian_slim(python_version="3.12")
         .pip_install("torch==2.9.1", "transformers==5.15.0", "accelerate==1.12.0", "pillow==12.0.0")
         .pip_install("torchvision==0.24.1")
         .run_function(validate_runtime)
         .env({"HF_HOME": "/weights", "HF_HUB_DISABLE_TELEMETRY": "1"}))


def _check_revision(revision):
    import re
    if not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise ValueError("A full pinned checkpoint commit SHA is required")


@app.function(image=image, cpu=4, memory=8192, timeout=3600, retries=0,
              volumes={"/weights": weights}, secrets=[modal.Secret.from_name(HF_SECRET_NAME)])
def prefetch(revision: str):
    """CPU-only weight download into the cache volume (no GPU billed)."""
    import time
    from huggingface_hub import snapshot_download
    _check_revision(revision)
    start = time.monotonic()
    path = snapshot_download(MODEL_ID, revision=revision)
    weights.commit()
    size = sum(p.stat().st_size for p in Path(path).rglob("*") if p.is_file())
    return {"model": MODEL_ID, "revision": revision, "bytes": size,
            "seconds": time.monotonic() - start}


@app.cls(image=image, gpu=GPU, cpu=4, memory=32768, min_containers=0,
         max_containers=1, scaledown_window=120, timeout=900, startup_timeout=900,
         retries=0, volumes={"/weights": weights},
         secrets=[modal.Secret.from_name(HF_SECRET_NAME)])
class Qwen25VL32B:
    revision: str = modal.parameter()

    @modal.enter()
    def setup(self):
        self.model = None

    def _load_model(self):
        import time
        import torch
        from transformers import AutoProcessor, AutoModelForImageTextToText
        _check_revision(self.revision)
        start = time.monotonic()
        self.model_id = MODEL_ID
        self.processor = AutoProcessor.from_pretrained(
            self.model_id, revision=self.revision, min_pixels=MIN_PIXELS, max_pixels=MAX_PIXELS)
        print("Qwen2.5-VL processor ready", flush=True)
        self.model = AutoModelForImageTextToText.from_pretrained(
            self.model_id, revision=self.revision, torch_dtype=torch.bfloat16, device_map="cuda",
            attn_implementation="sdpa")
        self.model.eval()
        self.load_seconds = time.monotonic() - start
        self.first_request = True
        print(f"Qwen2.5-VL weights ready after {self.load_seconds:.1f}s; "
              f"GPU allocated={torch.cuda.memory_allocated()/1e9:.2f}GB", flush=True)

    @modal.method()
    def inspect(self, images: list[bytes], question: str, max_new_tokens: int = 512):
        import io
        import time
        import torch
        from PIL import Image
        if not 1 <= len(images) <= 2 or not question.strip() or len(question) > 4000:
            raise ValueError("Expected 1-2 images and a focused question")
        if not 1 <= max_new_tokens <= 512:
            raise ValueError("Output cap must be 1-512 tokens")
        content = []
        for raw in images:
            if not raw or len(raw) > 12 * 1024 * 1024:
                raise ValueError("Image exceeds pilot byte bound")
            with Image.open(io.BytesIO(raw)) as picture:
                if picture.width * picture.height > 20_000_000:
                    raise ValueError("Image exceeds pilot pixel bound")
                content.append({"type": "image", "image": picture.convert("RGB")})
        # Same instruction wrapper as the MedGemma-2 worker, for comparability.
        content.append({"type": "text", "text":
                        "Answer the focused image question using only these views. "
                        "Describe visible evidence and uncertainty. Do not infer missing history. "
                        "Do not give treatment advice. Question: " + question})
        if self.model is None:
            self._load_model()
        start = time.monotonic()
        inputs = self.processor.apply_chat_template(
            [{"role": "user", "content": content}], tokenize=True, return_dict=True,
            return_tensors="pt", add_generation_prompt=True).to(self.model.device)
        input_len = inputs["input_ids"].shape[-1]
        print(f"Qwen2.5-VL generation starting: {input_len} input tokens", flush=True)
        with torch.inference_mode():
            output = self.model.generate(**inputs, max_new_tokens=max_new_tokens, do_sample=False)
        generated = output[0][input_len:]
        final = self.processor.decode(generated, skip_special_tokens=True).strip()
        if not final:
            raise ValueError("No final model response")
        cold = self.first_request
        self.first_request = False
        gen_cfg = self.model.generation_config
        return {"model": self.model_id, "revision": self.revision, "observation": final,
                "worker_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                "images_supplied": len(images),
                "limitations": "Fallible research model; paired-view protocol is unvalidated. "
                               "The observation may be incomplete or incorrect.",
                "generation": {"do_sample": False, "max_new_tokens": max_new_tokens,
                               "repetition_penalty": getattr(gen_cfg, "repetition_penalty", None),
                               "min_pixels": MIN_PIXELS, "max_pixels": MAX_PIXELS},
                "input_tokens": input_len, "output_tokens": len(generated),
                "output_cap_reached": len(generated) >= max_new_tokens,
                "inference_seconds": time.monotonic() - start,
                "first_request_in_container": cold, "load_seconds": self.load_seconds,
                "gpu": GPU, "cost_usd": None}
