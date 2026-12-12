"""MedGemma 27B worker v2 (P10b): configurable chat format, pan-and-scan, answer-token probabilities.

Same image, weights volume, revision and GPU as mg27_modal.py. Differences:
- jobs carry explicit chat structure: optional system turn (official card: role "system", "You are an expert
  radiologist.") and an ordered user content list of {"type":"text"} / {"type":"image","idx":i} parts;
- the prompt is rendered with the model's chat template (tokenize=False) and then passed through the processor
  with the job's image kwargs (do_pan_and_scan etc.), so pan-and-scan crops are counted;
- soft image tokens are counted with config.image_token_index (<image_soft_token>), not <start_of_image>;
- answer-token probabilities: with greedy decoding, the step at which the JSON answer value starts
  ('"answer": "' just generated) is located, and the softmax probability of the first token of each option is
  recorded (raw, and renormalised over the options).

Usage: RADARENA_HF_SECRET=huggingface-secret uv run --frozen --with modal==1.7.0 modal run mg27b_modal.py --jobs J --out O
"""
import json
import os
import time

import modal

MODEL = "google/medgemma-27b-it"
REVISION = "2d3e00ea38b50018bf5dd3aa1009457cd2d5a48f"
app = modal.App("radarena-sf-medgemma27b-v2")
weights = modal.Volume.from_name("radarena-medgemma27b-weights", create_if_missing=False)
secret = modal.Secret.from_name(os.getenv("RADARENA_HF_SECRET", "radarena-huggingface"))
image = (modal.Image.debian_slim(python_version="3.12")
         .pip_install("torch==2.9.1", "transformers==5.15.0", "accelerate==1.12.0", "pillow==12.0.0",
                      "huggingface_hub==1.33.0")
         .pip_install("torchvision==0.24.1")
         .env({"HF_HOME": "/weights", "HF_HUB_DISABLE_TELEMETRY": "1", "HF_HUB_OFFLINE": "1"}))


@app.cls(image=image, gpu="H100", cpu=4, memory=65536, timeout=1200, retries=0, scaledown_window=60,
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
        self.soft_id = int(self.model.config.image_token_index)
        self.boi_id = int(getattr(self.model.config, "boi_token_index", 255999))
        self.load_seconds = time.monotonic() - t0

    def _first_ids(self, options):
        tok = self.proc.tokenizer
        return {o: tok.encode(o, add_special_tokens=False)[0] for o in options}

    @modal.method()
    def run_chunk(self, jobs: list):
        import hashlib
        import io
        import re
        import torch
        from PIL import Image
        out = []
        for j in jobs:
            s = time.monotonic()
            sha = [hashlib.sha256(b).hexdigest() for b in j["images"]]
            try:
                imgs = [Image.open(io.BytesIO(b)).convert("RGB") for b in j["images"]]
                content, order = [], []
                for part in j["content"]:
                    if part["type"] == "image":
                        content.append({"type": "image"})
                        order.append(imgs[part["idx"]])
                    else:
                        content.append({"type": "text", "text": part["text"]})
                msgs = []
                if j.get("system"):
                    msgs.append({"role": "system", "content": [{"type": "text", "text": j["system"]}]})
                msgs.append({"role": "user", "content": content})
                text = self.proc.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
                kw = dict(j.get("image_kwargs") or {})
                inputs = self.proc(text=text, images=order or None, return_tensors="pt", **kw)
                inputs = inputs.to(self.model.device, dtype=torch.bfloat16)
                n = inputs["input_ids"].shape[-1]
                with torch.inference_mode():
                    g = self.model.generate(**inputs, max_new_tokens=j["max_new_tokens"], do_sample=False,
                                            output_scores=True, return_dict_in_generate=True)
                gen = g.sequences[0][n:]
                textout = self.proc.decode(gen, skip_special_tokens=True)
                probs = None
                opts = j.get("options")
                if opts:
                    ids = self._first_ids(opts)
                    step = None
                    for i in range(len(gen)):
                        if re.search(r'"answer"\s*:\s*"$', self.proc.decode(gen[:i], skip_special_tokens=True)):
                            step = i
                            break
                    if step is not None and step < len(g.scores):
                        p = torch.softmax(g.scores[step][0].float(), -1)
                        raw = {o: float(p[t]) for o, t in ids.items()}
                        tot = sum(raw.values()) or 1.0
                        probs = {"step": step, "raw": raw, "norm": {o: v / tot for o, v in raw.items()},
                                 "mass_on_options": tot, "first_token_ids": ids}
                pv = inputs.get("pixel_values")
                out.append({"key": j["key"], "text": textout, "input_tokens": int(n),
                            "image_tokens": int((inputs["input_ids"] == self.soft_id).sum()),
                            "boi_count": int((inputs["input_ids"] == self.boi_id).sum()),
                            "pixel_values_shape": list(pv.shape) if pv is not None else None,
                            "output_tokens": int(len(gen)), "output_cap_reached": len(gen) >= j["max_new_tokens"],
                            "probs": probs, "received_sha256": sha, "seconds": round(time.monotonic() - s, 2),
                            "prompt_rendered_head": text[:300]})
            except Exception as exc:  # noqa: BLE001
                out.append({"key": j["key"], "error": f"{type(exc).__name__}: {str(exc)[:400]}", "text": None,
                            "received_sha256": sha})
        return {"load_seconds": self.load_seconds, "rows": out}


@app.local_entrypoint()
def main(jobs: str, out: str, chunk: int = 20, limit: int = 0):
    from pathlib import Path
    t0 = time.time()
    js = json.loads(Path(jobs).read_text())
    done = set()
    if Path(out).exists():
        done = {json.loads(x).get("key") for x in Path(out).read_text().splitlines() if x.strip()}
    todo = [j for j in js if j["key"] not in done]
    if limit:
        todo = todo[:limit]
    w = Worker()
    for i in range(0, len(todo), chunk):
        part = [dict({k: v for k, v in j.items() if k in ("key", "system", "content", "max_new_tokens",
                                                            "image_kwargs", "options")},
                     images=[Path(p).read_bytes() for p in j["images_local"]]) for j in todo[i:i + chunk]]
        res = w.run_chunk.remote(part)
        with open(out, "a") as f:
            for r in res["rows"]:
                f.write(json.dumps(r) + "\n")
        secs = [r.get("seconds", 0) for r in res["rows"]]
        errs = [r["error"] for r in res["rows"] if r.get("error")]
        print("chunk", i, len(res["rows"]), "errors", len(errs), (errs[:1] if errs else ""), "sec/job",
              round(sum(secs) / max(1, len(secs)), 2), "load", round(res["load_seconds"], 1),
              "wall", round(time.time() - t0, 1), flush=True)
    print("done; wall seconds", round(time.time() - t0, 1))
