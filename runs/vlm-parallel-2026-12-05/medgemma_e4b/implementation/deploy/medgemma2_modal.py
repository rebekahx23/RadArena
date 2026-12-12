"""Authenticated Modal RPC worker. No public HTTP endpoint or local GPU required.

Deploy: uv run --with 'modal==1.7.0' modal deploy deploy/medgemma2_modal.py
Requires Modal secret radarena-huggingface containing authorized HF_TOKEN.
"""
import os
import hashlib
from pathlib import Path
import modal

app = modal.App("radarena-medgemma2")
HF_SECRET_NAME = os.getenv("RADARENA_HF_SECRET", "radarena-huggingface")
weights = modal.Volume.from_name("radarena-medgemma2-weights", create_if_missing=True)


def validate_runtime():
    """Catch missing processor dependencies during the CPU image build."""
    from transformers import Gemma4Processor, AutoModelForMultimodalLM
    import torchvision
    assert Gemma4Processor is not None and AutoModelForMultimodalLM is not None
    assert torchvision.__version__.startswith("0.24.1")


image = (modal.Image.debian_slim(python_version="3.12")
         .pip_install("torch==2.9.1", "transformers==5.15.0", "accelerate==1.12.0", "pillow==12.0.0")
         .pip_install("torchvision==0.24.1")
         .run_function(validate_runtime)
         .env({"HF_HOME": "/weights", "HF_HUB_DISABLE_TELEMETRY": "1"}))


@app.cls(image=image, gpu="L4", cpu=2, memory=16384, min_containers=0,
         max_containers=1, scaledown_window=120, timeout=600, startup_timeout=900,
         retries=0, volumes={"/weights": weights},
         secrets=[modal.Secret.from_name(HF_SECRET_NAME)])
class MedGemma2:
    revision: str = modal.parameter()

    @modal.enter()
    def setup(self):
        self.model = None

    def _load_model(self):
        import re
        import time
        import torch
        from transformers import AutoProcessor, AutoModelForMultimodalLM
        if not re.fullmatch(r"[0-9a-f]{40}", self.revision):
            raise ValueError("A full pinned checkpoint commit SHA is required")
        start = time.monotonic()
        self.model_id = "google/medgemma-2-E4B-it"
        self.processor = AutoProcessor.from_pretrained(self.model_id, revision=self.revision)
        print("MedGemma processor ready", flush=True)
        self.model = AutoModelForMultimodalLM.from_pretrained(
            self.model_id, revision=self.revision, torch_dtype=torch.bfloat16, device_map="auto")
        self.model.eval()
        self.load_seconds = time.monotonic() - start
        self.first_request = True
        print(f"MedGemma weights ready after {self.load_seconds:.1f}s; first parameter device: {next(self.model.parameters()).device}; GPU allocated={torch.cuda.memory_allocated()/1e9:.2f}GB", flush=True)
        weights.commit()
        print("MedGemma weight cache committed", flush=True)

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
        content.append({"type": "text", "text":
                        "Answer the focused image question using only these views. "
                        "Describe visible evidence and uncertainty. Do not infer missing history. "
                        "Do not give treatment advice. Question: " + question})
        # A load error now fails this one audited input; it cannot repeatedly
        # fail the container's enter hook while the client waits for startup.
        if self.model is None:
            self._load_model()
        start = time.monotonic()
        inputs = self.processor.apply_chat_template(
            [{"role": "user", "content": content}], tokenize=True, return_dict=True,
            return_tensors="pt", add_generation_prompt=True, enable_thinking=False).to(self.model.device)
        input_len = inputs["input_ids"].shape[-1]
        print(f"MedGemma generation starting: {input_len} input tokens; GPU allocated={torch.cuda.memory_allocated()/1e9:.2f}GB", flush=True)
        with torch.inference_mode():
            output = self.model.generate(**inputs, max_new_tokens=max_new_tokens, do_sample=False)
        generated = output[0][input_len:]
        response = self.processor.decode(generated, skip_special_tokens=False)
        parsed = self.processor.parse_response(response, prefix=inputs["input_ids"])
        final = parsed["content"]
        if not isinstance(final, str) or not final.strip():
            raise ValueError("No final model response")
        cold = self.first_request
        self.first_request = False
        return {"model": self.model_id, "revision": self.revision, "observation": final,
                "worker_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                "images_supplied": len(images),
                "limitations": "Fallible research model; paired-view protocol is unvalidated. "
                                "The observation may be incomplete or incorrect.",
                "generation": {"do_sample": False, "enable_thinking": False,
                               "max_new_tokens": max_new_tokens, "image_token_budget": "processor default"},
                "input_tokens": input_len, "output_tokens": len(generated),
                "output_cap_reached": len(generated) >= max_new_tokens,
                "inference_seconds": time.monotonic() - start,
                "first_request_in_container": cold, "load_seconds": self.load_seconds,
                "gpu": "L4", "cost_usd": None}
