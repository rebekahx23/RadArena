"""MedGemma 27B (multimodal, google/medgemma-27b-it) batch worker on Modal (ephemeral app; stops on exit).

Weights are cached in the Modal volume `radarena-medgemma27b-weights` by a CPU-only download step, so the GPU
never waits on the download. Inference: H100, bf16, native processor resolution (Gemma 3 SigLIP processor,
896x896, 256 soft tokens per image, pan-and-scan off = processor default), greedy, chunked remote calls
(<= 20 jobs per call) to stay far below the function timeout.

Usage (secret name: RADARENA_HF_SECRET=huggingface-secret):
  uv run --frozen --with modal==1.7.0 modal run mg27_modal.py::download
  uv run --frozen --with modal==1.7.0 modal run mg27_modal.py::run --jobs JOBS.json --out OUT.jsonl
JOBS.json: [{"key", "prompt", "max_new_tokens", "images_local": [path, ...]}]  (the vision_preflight
modal-jobs format; P1/P4 job files use the same keys). Output rows carry received sha256, input/image/output
token counts, output_cap_reached and seconds. A first row "__processor__" records the processor config.
"""
import json
import os
import time

import modal

MODEL = "google/medgemma-27b-it"
REVISION = "2d3e00ea38b50018bf5dd3aa1009457cd2d5a48f"
GPU = os.getenv("MG27_GPU", "H100")
app = modal.App("radarena-sf-medgemma27b")
weights = modal.Volume.from_name("radarena-medgemma27b-weights", create_if_missing=True)
secret = modal.Secret.from_name(os.getenv("RADARENA_HF_SECRET", "radarena-huggingface"))
image = (modal.Image.debian_slim(python_version="3.12")
         .pip_install("torch==2.9.1", "transformers==5.15.0", "accelerate==1.12.0", "pillow==12.0.0",
                      "huggingface_hub==1.33.0")
         .pip_install("torchvision==0.24.1")
         .env({"HF_HOME": "/weights", "HF_HUB_DISABLE_TELEMETRY": "1"}))


@app.function(image=image, cpu=4, memory=8192, timeout=3600, retries=0, volumes={"/weights": weights},
              secrets=[secret])
def fetch():
    from huggingface_hub import snapshot_download
    t0 = time.monotonic()
    path = snapshot_download(MODEL, revision=REVISION,
                             allow_patterns=["*.json", "*.safetensors", "*.model", "*.jinja", "*.txt"])
    weights.commit()
    size = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(path) for f in fs)
    return {"path": path, "gb": round(size / 1e9, 2), "seconds": round(time.monotonic() - t0, 1)}


@app.cls(image=image, gpu=GPU, cpu=4, memory=65536, timeout=1200, retries=0, scaledown_window=60,
         max_containers=1, volumes={"/weights": weights}, secrets=[secret])
class Worker:
    @modal.enter()
    def load(self):
        import torch
        from transformers import AutoModelForImageTextToText, AutoProcessor
        t0 = time.monotonic()
        self.proc = AutoProcessor.from_pretrained(MODEL, revision=REVISION)
        self.model = AutoModelForImageTextToText.from_pretrained(
            MODEL, revision=REVISION, torch_dtype=torch.bfloat16, device_map="cuda").eval()
        self.load_seconds = time.monotonic() - t0
        self.gpu_name = torch.cuda.get_device_name(0)

    def _image_token_id(self):
        # Gemma 3: count the expanded soft tokens (<image_soft_token>, config.image_token_index), not
        # <start_of_image> (boi, 255999), which appears once per image.
        tok = getattr(self.proc, "image_token", None)
        if tok:
            tid = self.proc.tokenizer.convert_tokens_to_ids(tok)
            if isinstance(tid, int) and tid != getattr(self.model.config, "boi_token_index", -1):
                return tid
        v = getattr(self.model.config, "image_token_index", None)
        if isinstance(v, int):
            return v
        for attr in ("image_token_id",):
            v = getattr(self.proc, attr, None) or getattr(self.model.config, attr, None)
            if isinstance(v, int):
                return v
        tok = getattr(self.proc, "image_token", None)
        return self.proc.tokenizer.convert_tokens_to_ids(tok) if tok else None

    def _inputs(self, images, prompt):
        import io
        from PIL import Image
        content = [{"type": "image", "image": Image.open(io.BytesIO(b)).convert("RGB")} for b in images]
        content.append({"type": "text", "text": prompt})
        return self.proc.apply_chat_template([{"role": "user", "content": content}], tokenize=True,
                                             return_dict=True, return_tensors="pt", add_generation_prompt=True)

    @modal.method()
    def processor_info(self, sample: bytes):
        ip = getattr(self.proc, "image_processor", None)
        info = {"kind": "processor", "model": MODEL, "processor": type(self.proc).__name__,
                "image_processor": type(ip).__name__ if ip else None, "revision": REVISION,
                "gpu": self.gpu_name, "dtype": str(self.model.dtype)}
        for attr in ("size", "do_resize", "resample", "do_pan_and_scan", "pan_and_scan_max_num_crops",
                     "image_seq_length", "patch_size", "max_soft_tokens", "do_rescale", "do_normalize"):
            for obj in (ip, self.proc):
                if obj is not None and hasattr(obj, attr):
                    v = getattr(obj, attr)
                    info[attr] = v if isinstance(v, (int, float, str, bool, list, dict, type(None))) else str(v)
                    break
        vc = getattr(self.model.config, "vision_config", None)
        if vc is not None:
            info["vision_image_size"] = getattr(vc, "image_size", None)
            info["vision_patch_size"] = getattr(vc, "patch_size", None)
        info["mm_tokens_per_image"] = getattr(self.model.config, "mm_tokens_per_image", None)
        inputs = self._inputs([sample], "x")
        tid = self._image_token_id()
        info["image_token_id"] = tid
        info["image_soft_tokens_per_image"] = int((inputs["input_ids"] == tid).sum()) if tid is not None else None
        for k, v in inputs.items():
            if hasattr(v, "shape") and k != "input_ids":
                info[f"tensor_{k}_shape"] = list(v.shape)
        pv = inputs.get("pixel_values")
        if pv is not None and len(pv.shape) == 4:
            info["image_size"] = f"{pv.shape[-1]}x{pv.shape[-2]} px (pixel_values)"
        info["load_seconds"] = round(self.load_seconds, 1)
        return info

    @modal.method()
    def run_chunk(self, jobs: list):
        import hashlib
        import torch
        tid = self._image_token_id()
        out = []
        for j in jobs:
            s = time.monotonic()
            sha = [hashlib.sha256(b).hexdigest() for b in j["images"]]
            try:
                inputs = self._inputs(j["images"], j["prompt"]).to(self.model.device, dtype=torch.bfloat16)
                n = inputs["input_ids"].shape[-1]
                with torch.inference_mode():
                    o = self.model.generate(**inputs, max_new_tokens=j["max_new_tokens"], do_sample=False)
                gen = o[0][n:]
                text = self.proc.decode(gen, skip_special_tokens=True)
                out.append({"key": j["key"], "text": text, "input_tokens": int(n),
                            "image_tokens": int((inputs["input_ids"] == tid).sum()) if tid is not None else None,
                            "output_tokens": int(len(gen)), "output_cap_reached": len(gen) >= j["max_new_tokens"],
                            "received_sha256": sha, "seconds": round(time.monotonic() - s, 2)})
            except Exception as exc:  # noqa: BLE001
                out.append({"key": j["key"], "error": f"{type(exc).__name__}: {str(exc)[:300]}", "text": None,
                            "received_sha256": sha})
        return {"load_seconds": self.load_seconds, "rows": out}


@app.local_entrypoint()
def download():
    print(json.dumps(fetch.remote()))


@app.local_entrypoint()
def run(jobs: str, out: str, chunk: int = 20, limit: int = 0):
    from pathlib import Path
    t0 = time.time()
    js = json.loads(Path(jobs).read_text())
    done = set()
    if Path(out).exists():
        done = {json.loads(x).get("key") for x in Path(out).read_text().splitlines() if x.strip()}
    w = Worker()
    if "__processor__" not in done:
        sample = next(j for j in js if j.get("images_local") and "BLANK" not in j["images_local"][0])
        info = w.processor_info.remote(Path(sample["images_local"][0]).read_bytes())
        info["key"] = "__processor__"
        with open(out, "a") as f:
            f.write(json.dumps(info) + "\n")
        print("processor", json.dumps(info)[:900], flush=True)
    todo = [j for j in js if j["key"] not in done]
    if limit:
        todo = todo[:limit]
    for i in range(0, len(todo), chunk):
        part = [{"key": j["key"], "prompt": j["prompt"], "max_new_tokens": j["max_new_tokens"],
                 "images": [Path(p).read_bytes() for p in j["images_local"]]} for j in todo[i:i + chunk]]
        res = w.run_chunk.remote(part)
        with open(out, "a") as f:
            for r in res["rows"]:
                f.write(json.dumps(r) + "\n")
        secs = [r.get("seconds", 0) for r in res["rows"]]
        errs = sum(1 for r in res["rows"] if r.get("error"))
        print("chunk", i, len(res["rows"]), "errors", errs, "sec/job", round(sum(secs) / max(1, len(secs)), 2),
              "load", round(res["load_seconds"], 1), "wall", round(time.time() - t0, 1), flush=True)
    print("done; wall seconds", round(time.time() - t0, 1))
