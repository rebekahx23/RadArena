"""Vision preflight worker for MedGemma 2 E4B (ephemeral Modal app; stops when the local entrypoint exits).

Usage:
  uv run --frozen python scripts/vision_preflight.py modal-jobs --target medgemma2-e4b
  uv run --with modal==1.7.0 modal run scripts/vision_preflight_modal.py \
      --jobs runs/_scratch/vision-preflight-2026-12-06/medgemma2-e4b/jobs.json \
      --out runs/_scratch/vision-preflight-2026-12-06/medgemma2-e4b/modal_rows.jsonl
  uv run --frozen python scripts/vision_preflight.py modal-ingest --target medgemma2-e4b

Same container image, weights volume, HF secret and pinned revision as deploy/medgemma2_modal.py and
runs/_scratch/sf_lib/sf_medgemma_modal.py. Each job is run exactly like MedGemma2.inspect() in
deploy/medgemma2_modal.py (chat template, enable_thinking False, greedy, decode + parse_response), but the
prompt is passed in whole (the job builder prepends the same wrapper text). The worker also reports what the
processor does to the image (image size, soft tokens per image) and the sha256 of the bytes it received.
Jobs run in chunks (default 20 per remote call) so no single call approaches the function timeout.
"""
import json
import os
import time

import modal

REVISION = "394ee9f08c07a240872abc64a7b63e0bb8cbc13b"
app = modal.App("radarena-vision-preflight-medgemma2")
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
        import torch
        from transformers import AutoModelForMultimodalLM, AutoProcessor
        t0 = time.monotonic()
        mid = "google/medgemma-2-E4B-it"
        self.proc = AutoProcessor.from_pretrained(mid, revision=REVISION)
        self.model = AutoModelForMultimodalLM.from_pretrained(mid, revision=REVISION, torch_dtype=torch.bfloat16,
                                                              device_map="auto").eval()
        self.load_seconds = time.monotonic() - t0

    def _image_token_id(self):
        for attr in ("image_token_id", "image_token_index"):
            v = getattr(self.proc, attr, None) or getattr(self.model.config, attr, None)
            if isinstance(v, int):
                return v
        tok = getattr(self.proc, "image_token", None)
        return self.proc.tokenizer.convert_tokens_to_ids(tok) if tok else None

    @modal.method()
    def processor_info(self, sample: bytes):
        import io
        from PIL import Image
        ip = getattr(self.proc, "image_processor", None)
        info = {"kind": "processor", "processor": type(self.proc).__name__,
                "image_processor": type(ip).__name__ if ip else None, "revision": REVISION}
        for attr in ("size", "crop_size", "do_resize", "resample", "patch_size", "pooling_kernel_size",
                     "max_soft_tokens", "image_seq_length", "max_patches", "do_pan_and_scan", "min_pixels", "max_pixels"):
            for obj in (ip, self.proc):
                if obj is not None and hasattr(obj, attr):
                    v = getattr(obj, attr)
                    info[attr] = v if isinstance(v, (int, float, str, bool, list, dict, type(None))) else str(v)
                    break
        content = [{"type": "image", "image": Image.open(io.BytesIO(sample)).convert("RGB")},
                   {"type": "text", "text": "x"}]
        inputs = self.proc.apply_chat_template([{"role": "user", "content": content}], tokenize=True, return_dict=True,
                                               return_tensors="pt", add_generation_prompt=True, enable_thinking=False)
        tid = self._image_token_id()
        info["image_token_id"] = tid
        info["image_soft_tokens_per_image"] = int((inputs["input_ids"] == tid).sum()) if tid is not None else None
        for k, v in inputs.items():
            if hasattr(v, "shape") and k != "input_ids":
                info[f"tensor_{k}_shape"] = list(v.shape)
        pv = inputs.get("pixel_values")
        if pv is not None and len(pv.shape) == 4:
            info["image_size"] = f"{pv.shape[-1]}x{pv.shape[-2]} px (pixel_values)"
        elif pv is not None:
            info["image_size"] = f"pixel_values shape {list(pv.shape)}"
        info["load_seconds"] = round(self.load_seconds, 1)
        return info

    @modal.method()
    def run_chunk(self, jobs: list):
        import hashlib
        import io
        import torch
        from PIL import Image
        tid = self._image_token_id()
        out = []
        for j in jobs:
            s = time.monotonic()
            try:
                content = [{"type": "image", "image": Image.open(io.BytesIO(b)).convert("RGB")} for b in j["images"]]
                content.append({"type": "text", "text": j["prompt"]})
                inputs = self.proc.apply_chat_template([{"role": "user", "content": content}], tokenize=True,
                                                       return_dict=True, return_tensors="pt", add_generation_prompt=True,
                                                       enable_thinking=False).to(self.model.device)
                n = inputs["input_ids"].shape[-1]
                with torch.inference_mode():
                    o = self.model.generate(**inputs, max_new_tokens=j["max_new_tokens"], do_sample=False)
                gen = o[0][n:]
                response = self.proc.decode(gen, skip_special_tokens=False)
                try:
                    text = self.proc.parse_response(response, prefix=inputs["input_ids"])["content"]
                except Exception:  # noqa: BLE001
                    text = self.proc.decode(gen, skip_special_tokens=True)
                out.append({"key": j["key"], "text": text, "input_tokens": int(n),
                            "image_tokens": int((inputs["input_ids"] == tid).sum()) if tid is not None else None,
                            "output_tokens": int(len(gen)), "output_cap_reached": len(gen) >= j["max_new_tokens"],
                            "received_sha256": [hashlib.sha256(b).hexdigest() for b in j["images"]],
                            "seconds": round(time.monotonic() - s, 2)})
            except Exception as exc:  # noqa: BLE001
                out.append({"key": j["key"], "error": type(exc).__name__, "text": None,
                            "received_sha256": [hashlib.sha256(b).hexdigest() for b in j["images"]]})
        return {"load_seconds": self.load_seconds, "rows": out}


@app.local_entrypoint()
def main(jobs: str, out: str, chunk: int = 20):
    from pathlib import Path
    t0 = time.time()
    js = json.loads(Path(jobs).read_text())
    done = set()
    if Path(out).exists():
        done = {json.loads(x).get("key") for x in Path(out).read_text().splitlines() if x.strip()}
    w = Worker()
    if "__processor__" not in done:
        sample = next(j for j in js if j["cond"] == "true")
        info = w.processor_info.remote(Path(sample["images_local"][0]).read_bytes())
        info["key"] = "__processor__"
        with open(out, "a") as f:
            f.write(json.dumps(info) + "\n")
        print("processor", json.dumps(info)[:800], flush=True)
    todo = [j for j in js if j["key"] not in done]
    for i in range(0, len(todo), chunk):
        part = [{"key": j["key"], "prompt": j["prompt"], "max_new_tokens": j["max_new_tokens"],
                 "images": [Path(p).read_bytes() for p in j["images_local"]]} for j in todo[i:i + chunk]]
        res = w.run_chunk.remote(part)
        with open(out, "a") as f:
            for r in res["rows"]:
                f.write(json.dumps(r) + "\n")
        secs = [r.get("seconds", 0) for r in res["rows"]]
        print("chunk", i, len(res["rows"]), "sec/job", round(sum(secs) / max(1, len(secs)), 2), flush=True)
    print("done; wall seconds", round(time.time() - t0, 1))
