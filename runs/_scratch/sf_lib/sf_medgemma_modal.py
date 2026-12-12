"""Special-forces batch runner for MedGemma 2 E4B on Modal (ephemeral app; stops on exit).

Usage: uv run --with modal==1.7.0 modal run runs/_scratch/sf_lib/sf_medgemma_modal.py --jobs JOBS.json --out OUT.jsonl
JOBS.json = [{"key":..., "images":[path,...], "prompt": "..."}]. Same image, weights volume, secret and
pinned revision as deploy/medgemma2_modal.py (runs/medgemma2-dev-2026-12-05). Greedy, thinking off.
"""
import json
import os
import modal

REVISION = "394ee9f08c07a240872abc64a7b63e0bb8cbc13b"
app = modal.App("radarena-sf-medgemma2")
weights = modal.Volume.from_name("radarena-medgemma2-weights", create_if_missing=True)
image = (modal.Image.debian_slim(python_version="3.12")
         .pip_install("torch==2.9.1", "transformers==5.15.0", "accelerate==1.12.0", "pillow==12.0.0")
         .pip_install("torchvision==0.24.1")
         .env({"HF_HOME": "/weights", "HF_HUB_DISABLE_TELEMETRY": "1"}))


@app.cls(image=image, gpu="L4", cpu=2, memory=16384, timeout=900, retries=0, scaledown_window=60,
         max_containers=1, volumes={"/weights": weights},
         secrets=[modal.Secret.from_name(os.getenv("RADARENA_HF_SECRET", "radarena-huggingface"))])
class Worker:
    @modal.enter()
    def load(self):
        import time, torch
        from transformers import AutoProcessor, AutoModelForMultimodalLM
        t0 = time.monotonic()
        mid = "google/medgemma-2-E4B-it"
        self.proc = AutoProcessor.from_pretrained(mid, revision=REVISION)
        self.model = AutoModelForMultimodalLM.from_pretrained(mid, revision=REVISION, torch_dtype=torch.bfloat16, device_map="auto").eval()
        self.load_seconds = time.monotonic() - t0

    @modal.method()
    def run_chunk(self, jobs: list, max_new_tokens: int = 40):
        import io, time, torch
        from PIL import Image
        out = []
        for j in jobs:
            s = time.monotonic()
            content = [{"type": "image", "image": Image.open(io.BytesIO(b)).convert("RGB")} for b in j["images"]]
            content.append({"type": "text", "text": j["prompt"]})
            inputs = self.proc.apply_chat_template([{"role": "user", "content": content}], tokenize=True, return_dict=True,
                                                   return_tensors="pt", add_generation_prompt=True, enable_thinking=False).to(self.model.device)
            n = inputs["input_ids"].shape[-1]
            with torch.inference_mode():
                o = self.model.generate(**inputs, max_new_tokens=max_new_tokens, do_sample=False)
            text = self.proc.decode(o[0][n:], skip_special_tokens=True)
            out.append({"key": j["key"], "text": text, "input_tokens": n, "seconds": round(time.monotonic() - s, 2)})
        return {"load_seconds": self.load_seconds, "rows": out}


@app.local_entrypoint()
def main(jobs: str, out: str, max_new_tokens: int = 40, chunk: int = 20):
    from pathlib import Path
    js = json.loads(Path(jobs).read_text())
    done = set()
    if Path(out).exists():
        done = {json.loads(l)["key"] for l in Path(out).read_text().splitlines()}
    js = [j for j in js if j["key"] not in done]
    w = Worker()
    for i in range(0, len(js), chunk):
        part = [{"key": j["key"], "prompt": j["prompt"], "images": [Path(p).read_bytes() for p in j["images"]]} for j in js[i:i + chunk]]
        res = w.run_chunk.remote(part, max_new_tokens)
        with open(out, "a") as f:
            for r in res["rows"]:
                f.write(json.dumps(r) + "\n")
        print("chunk", i, len(res["rows"]), "load", round(res["load_seconds"], 1), "sec/job", round(sum(r["seconds"] for r in res["rows"]) / len(res["rows"]), 2), flush=True)
    print("done")
