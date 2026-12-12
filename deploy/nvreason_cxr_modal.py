"""NV-Reason-CXR-3B on Modal (authenticated RPC, no public endpoint, no local GPU).

Used by scripts/probe_nvreason_cxr.py, which runs this app ephemerally (`with app.run()`), so nothing stays deployed.
Loading follows NVIDIA's own wrapper (NVIDIA-Medtech/medical-AI-skills, skills/nv-reason-cxr/scripts/
run_nv_reason_cxr.py): AutoModelForImageTextToText + AutoProcessor(use_fast=True), pinned revision, the model's
chat template, one image + one text turn. Differences from the wrapper: bfloat16 on GPU (the wrapper's own CUDA
default), greedy decoding (do_sample=False) for repeatability, and a 2,048-token output cap.
The model is not gated; no Hugging Face token is needed.
"""
import hashlib
from pathlib import Path

import modal

MODEL_ID = "nvidia/NV-Reason-CXR-3B"
REVISION = "056bd0383b35226554da9dc5866e095df174ae19"   # same pin as NVIDIA's wrapper
GPU = "L4"

app = modal.App("radarena-nvreason-cxr")
weights = modal.Volume.from_name("radarena-nvreason-cxr-weights", create_if_missing=True)
image = (modal.Image.debian_slim(python_version="3.12")
         .pip_install("torch==2.7.1", "torchvision==0.22.1", "transformers==4.56.1", "accelerate==1.10.1",
                      "pillow==11.3.0")
         .env({"HF_HOME": "/weights", "HF_HUB_DISABLE_TELEMETRY": "1"}))


@app.cls(image=image, gpu=GPU, cpu=2, memory=16384, min_containers=0, max_containers=8, scaledown_window=60,
         timeout=3600, startup_timeout=900, retries=0, volumes={"/weights": weights})
class NVReasonCXR:
    @modal.enter()
    def load(self):
        import time
        import torch
        from transformers import AutoModelForImageTextToText, AutoProcessor
        t = time.monotonic()
        self.model = AutoModelForImageTextToText.from_pretrained(
            MODEL_ID, revision=REVISION, dtype=torch.bfloat16).eval().to("cuda")
        self.processor = AutoProcessor.from_pretrained(MODEL_ID, revision=REVISION, use_fast=True)
        weights.commit()
        self.load_seconds = time.monotonic() - t
        print(f"loaded {MODEL_ID}@{REVISION[:12]} in {self.load_seconds:.1f}s", flush=True)

    @modal.method()
    def run(self, jobs: list[dict], max_new_tokens: int = 2048) -> list[dict]:
        max_new_tokens = jobs[0].get("max_new_tokens", max_new_tokens) if jobs else max_new_tokens
        """jobs: [{"key": str, "image": bytes, "prompt": str}] -> [{"key", "text", "output_tokens", ...}]"""
        import io
        import time
        import torch
        from PIL import Image
        out = []
        for j in jobs:
            t = time.monotonic()
            img = Image.open(io.BytesIO(j["image"])).convert("RGB")
            messages = [{"role": "user", "content": [{"type": "image", "image": img},
                                                     {"type": "text", "text": j["prompt"]}]}]
            for turn in j.get("followups", []):      # optional extra turns: [(assistant_text, user_text), ...]
                messages += [{"role": "assistant", "content": [{"type": "text", "text": turn[0]}]},
                             {"role": "user", "content": [{"type": "text", "text": turn[1]}]}]
            text = self.processor.apply_chat_template(messages, add_generation_prompt=True) + j.get("prefill", "")
            kw = {"max_pixels": j["max_pixels"]} if j.get("max_pixels") else {}
            inputs = self.processor(text=text, images=[img], return_tensors="pt", **kw).to(self.model.device)
            with torch.inference_mode():
                gen = self.model.generate(**inputs, max_new_tokens=max_new_tokens, do_sample=False)
            trimmed = gen[0][inputs.input_ids.shape[-1]:]
            out.append({"key": j["key"],
                        "text": self.processor.decode(trimmed, skip_special_tokens=True,
                                                      clean_up_tokenization_spaces=False),
                        "input_tokens": int(inputs.input_ids.shape[-1]), "output_tokens": int(trimmed.shape[-1]),
                        "truncated": int(trimmed.shape[-1]) >= max_new_tokens,
                        "image_sha256": hashlib.sha256(j["image"]).hexdigest(),
                        "seconds": round(time.monotonic() - t, 2)})
        return out

    @modal.method()
    def info(self) -> dict:
        return {"model": MODEL_ID, "revision": REVISION, "gpu": GPU, "load_seconds": self.load_seconds,
                "worker_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
