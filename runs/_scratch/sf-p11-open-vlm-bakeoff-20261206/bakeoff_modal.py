"""P11 open-VLM bake-off worker (ephemeral Modal app per model; stops when the local entrypoint exits).

Select the model with BAKEOFF_MODEL (key of MODELS). The key is baked into the container image env, so the
container imports the same registry entry.

  # CPU-only weight download into the cache volume (no GPU billed):
  BAKEOFF_MODEL=lingshu32b uv run --with modal==1.7.0 modal run bakeoff_modal.py::prefetch
  # GPU run (chunks of <= 20 jobs per remote call):
  BAKEOFF_MODEL=lingshu32b uv run --with modal==1.7.0 modal run bakeoff_modal.py --jobs jobs.json --out rows.jsonl

Engines: vLLM (Qwen2.5-VL / Qwen3.5-family architectures; greedy, temperature 0, max_tokens 512) and the
reviewed CheXagent-2 remote code (pinned StanfordAIMI revision, transformers 4.40, same loader as
deploy/chexagent_modal.py). Images are sent as the case-file bytes (native PNG); the processor decides the size.
The worker returns the sha256 of the bytes it received and the number of image tokens in the prompt.
No HTTP endpoint. Never logs prompts or images.
"""
import json
import os
import time

import modal

KEY = os.environ.get("BAKEOFF_MODEL", "qwen25vl32b")

MODELS = {
    "qwen25vl32b": dict(model_id="Qwen/Qwen2.5-VL-32B-Instruct", revision="7cfb30d71a1f4f49a57592323337a4a4727301da",
                        volume="radarena-qwen25vl32b-weights", gpu="A100-80GB", engine="vllm",
                        # 8,300 visual tokens per image (28-px tokens): every IU film (<= 2496x2496) stays native.
                        mm_kwargs={"max_pixels": 6_553_600}, max_model_len=24576, image_pad="<|image_pad|>"),
    "lingshu32b": dict(model_id="lingshu-medical-mllm/Lingshu-32B", revision="36b98277cacb60db86f34b75ce0540b1ea35183c",
                       volume="radarena-bakeoff-lingshu32b-weights", gpu="A100-80GB", engine="vllm",
                       mm_kwargs={"max_pixels": 6_553_600}, max_model_len=24576, image_pad="<|image_pad|>"),
    "qwen38_27b": dict(model_id="Qwen/Qwen3.8-27B", revision="37561816e66b5b9153b1b64c10968c18c1e6f4a0",
                       volume="radarena-bakeoff-qwen38-27b-weights", gpu="A100-80GB", engine="vllm",
                       mm_kwargs=None, max_model_len=24576, image_pad="<|image_pad|>",
                       chat_kwargs={"enable_thinking": False}),
    "chexone": dict(model_id="StanfordAIMI/CheXOne", revision="0c350e6852ea08f9d9baf3b7595c1a10d4849927",
                    volume="radarena-bakeoff-chexone-weights", gpu="L4", engine="vllm",
                    # model card: "We recommend max_pixels=512*512 to align with the training setting."
                    mm_kwargs={"max_pixels": 512 * 512}, max_model_len=8192, image_pad="<|image_pad|>"),
    "chexone_full": dict(model_id="StanfordAIMI/CheXOne", revision="0c350e6852ea08f9d9baf3b7595c1a10d4849927",
                         volume="radarena-bakeoff-chexone-weights", gpu="L4", engine="vllm",
                         mm_kwargs={"max_pixels": 6_553_600}, max_model_len=20480, image_pad="<|image_pad|>"),
    "chexagent2": dict(model_id="StanfordAIMI/CheXagent-2-3b", revision="8f19b53a2eceda4c33b0acec6c81fbc293ad80d0",
                       volume="radarena-chexagent2-weights", gpu="L4", engine="chexagent"),
}
CFG = MODELS[KEY]
VISION_ID = "StanfordAIMI/XraySigLIP__vit-l-16-siglip-384__webli"
VISION_REVISION = "f0edbf5d90dba44edb7f4f96d8663537cb0749bf"
HF_SECRET = os.getenv("RADARENA_HF_SECRET", "huggingface-secret")

app = modal.App(f"radarena-bakeoff-{KEY.replace('_', '-')}")
weights = modal.Volume.from_name(CFG["volume"], create_if_missing=True)
ENV = {"HF_HOME": "/weights", "HF_HUB_DISABLE_TELEMETRY": "1", "BAKEOFF_MODEL": KEY, "VLLM_NO_USAGE_STATS": "1",
       "DO_NOT_TRACK": "1"}

if CFG["engine"] == "vllm":
    image = (modal.Image.debian_slim(python_version="3.12")
             .pip_install("vllm==0.34.0", "huggingface-hub", "pillow")
             .env(ENV))
else:
    image = (modal.Image.debian_slim(python_version="3.11")
             .pip_install("torch==2.7.1", "torchvision==0.22.1", "transformers==4.40.0", "accelerate==0.30.1",
                          "huggingface-hub==0.36.0", "numpy==1.26.4", "pillow==11.3.0", "albumentations==1.3.1",
                          "opencv-python-headless==4.10.0.84", "einops==0.8.1", "pyarrow==19.0.1",
                          "matplotlib==3.9.4", "requests==2.32.5", "sentencepiece==0.2.1", "protobuf==5.29.5")
             .env(ENV))
cpu_image = modal.Image.debian_slim(python_version="3.12").pip_install("huggingface-hub", "hf-xet").env(ENV)


@app.function(image=cpu_image, cpu=4, memory=8192, timeout=3600, retries=0, volumes={"/weights": weights},
              secrets=[modal.Secret.from_name(HF_SECRET)])
def prefetch():
    """CPU-only download of the pinned snapshot into the cache volume (no GPU billed)."""
    from pathlib import Path
    from huggingface_hub import snapshot_download
    t0 = time.monotonic()
    path = snapshot_download(CFG["model_id"], revision=CFG["revision"])
    out = {"model": CFG["model_id"], "revision": CFG["revision"]}
    if CFG["engine"] == "chexagent":
        snapshot_download(VISION_ID, revision=VISION_REVISION)
    weights.commit()
    out["bytes"] = sum(p.stat().st_size for p in Path(path).rglob("*") if p.is_file())
    out["seconds"] = round(time.monotonic() - t0, 1)
    return out


def _sha(b):
    import hashlib
    return hashlib.sha256(b).hexdigest()


@app.cls(image=image, gpu=CFG["gpu"], cpu=4, memory=32768 if CFG["gpu"] != "L4" else 16384, timeout=1500,
         startup_timeout=1500, retries=0, scaledown_window=60, max_containers=1, volumes={"/weights": weights},
         secrets=[modal.Secret.from_name(HF_SECRET)])
class Worker:
    @modal.enter()
    def load(self):
        from huggingface_hub import snapshot_download
        t0 = time.monotonic()
        self.local = snapshot_download(CFG["model_id"], revision=CFG["revision"])
        if CFG["engine"] == "vllm":
            from vllm import LLM
            kw = dict(model=self.local, tokenizer=self.local, dtype="bfloat16", max_model_len=CFG["max_model_len"],
                      limit_mm_per_prompt={"image": 2}, enforce_eager=True, gpu_memory_utilization=0.92, seed=0,
                      max_num_seqs=8)
            if CFG.get("mm_kwargs"):
                kw["mm_processor_kwargs"] = CFG["mm_kwargs"]
            self.llm = LLM(**kw)
            tok = self.llm.get_tokenizer()
            self.image_pad_id = tok.convert_tokens_to_ids(CFG["image_pad"])
        else:
            self._load_chexagent()
        weights.commit()
        self.load_seconds = time.monotonic() - t0
        print(f"bakeoff phase=load_done model={KEY} seconds={self.load_seconds:.1f}", flush=True)

    def _load_chexagent(self):
        import torch
        from huggingface_hub import snapshot_download
        from transformers import AutoConfig, AutoModelForCausalLM, AutoTokenizer
        vision = snapshot_download(VISION_ID, revision=VISION_REVISION)
        config = AutoConfig.from_pretrained(self.local, trust_remote_code=True, local_files_only=True)
        config.name_or_path = self.local
        config.visual = dict(config.visual, vision_model_name_or_path=vision)
        self.tokenizer = AutoTokenizer.from_pretrained(self.local, trust_remote_code=True, local_files_only=True)
        model = AutoModelForCausalLM.from_pretrained(self.local, config=config, trust_remote_code=True,
                                                     local_files_only=True, torch_dtype=torch.bfloat16,
                                                     device_map={"": "cuda:0"}, use_safetensors=True).eval()
        self.model = model.to(device="cuda:0", dtype=torch.bfloat16)

    @modal.method()
    def info(self):
        out = {"kind": "processor", "model": CFG["model_id"], "revision": CFG["revision"], "engine": CFG["engine"],
               "gpu": CFG["gpu"], "mm_processor_kwargs": CFG.get("mm_kwargs"), "load_seconds": round(self.load_seconds, 1)}
        if CFG["engine"] == "vllm":
            import vllm
            out["vllm"] = vllm.__version__
            try:
                from transformers import AutoProcessor
                p = AutoProcessor.from_pretrained(self.local)
                ip = p.image_processor
                for a in ("min_pixels", "max_pixels", "size", "patch_size", "merge_size", "temporal_patch_size"):
                    if hasattr(ip, a):
                        v = getattr(ip, a)
                        out[f"processor_{a}"] = v if isinstance(v, (int, float, str, dict, list, type(None))) else str(v)
            except Exception as exc:  # noqa: BLE001
                out["processor_error"] = type(exc).__name__
        else:
            out["image_transform"] = "CheXagent-2 official 512x512 RGB resize/normalize (remote code)"
            out["context_tokens"] = int(self.model.config.max_position_embeddings)
        return out

    def _run_vllm(self, jobs):
        import base64
        from vllm import SamplingParams
        convs, metas = [], []
        for j in jobs:
            msgs = []
            for m in j["messages"]:
                if m["role"] == "system":
                    msgs.append({"role": "system", "content": m["text"]})
                    continue
                content = []
                for part in m["parts"]:
                    if "image" in part:
                        b = j["blobs"][part["image"]]
                        mime = "image/png" if b[:4] == b"\x89PNG" else "image/jpeg"
                        content.append({"type": "image_url", "image_url": {
                            "url": f"data:{mime};base64," + base64.b64encode(b).decode()}})
                    else:
                        content.append({"type": "text", "text": part["text"]})
                msgs.append({"role": "user", "content": content})
            convs.append(msgs)
        sp = SamplingParams(temperature=0.0, max_tokens=jobs[0]["max_new_tokens"], seed=0)
        t0 = time.monotonic()
        kw = {"use_tqdm": False}
        if CFG.get("chat_kwargs"):
            kw["chat_template_kwargs"] = CFG["chat_kwargs"]
        outs = self.llm.chat(convs, sp, **kw)
        dt = time.monotonic() - t0
        rows = []
        for j, o in zip(jobs, outs):
            c = o.outputs[0]
            ids = list(o.prompt_token_ids or [])
            rows.append({"key": j["key"], "text": c.text, "input_tokens": len(ids),
                         "image_tokens": sum(1 for t in ids if t == self.image_pad_id),
                         "output_tokens": len(c.token_ids), "finish_reason": c.finish_reason,
                         "output_cap_reached": c.finish_reason == "length",
                         "received_sha256": [_sha(j["blobs"][p["image"]]) for m in j["messages"] if m["role"] == "user"
                                             for p in m["parts"] if "image" in p],
                         "seconds": round(dt / len(jobs), 2)})
        return rows

    def _run_chexagent(self, jobs):
        import io
        import pathlib
        import tempfile
        import torch
        from PIL import Image
        rows = []
        for j in jobs:
            s = time.monotonic()
            try:
                with tempfile.TemporaryDirectory(prefix="cxr-") as d:
                    parts, shas = [], []
                    text_prefix = " ".join(m["text"] for m in j["messages"] if m["role"] == "system")
                    texts = []
                    for m in j["messages"]:
                        if m["role"] != "user":
                            continue
                        for i, part in enumerate(m["parts"]):
                            if "image" in part:
                                b = j["blobs"][part["image"]]
                                shas.append(_sha(b))
                                path = str(pathlib.Path(d) / f"v{len(parts)}.png")
                                Image.open(io.BytesIO(b)).convert("RGB").save(path)
                                parts.append({"image": path})
                            else:
                                texts.append(part["text"])
                    parts.append({"text": (text_prefix + " " + " ".join(texts)).strip()})
                    query = self.tokenizer.from_list_format(parts)
                    conv = [{"from": "system", "value": "You are a helpful assistant."}, {"from": "human", "value": query}]
                    ids = self.tokenizer.apply_chat_template(conv, add_generation_prompt=True, return_tensors="pt")
                    n = int(ids.shape[-1])
                    cap = min(j["max_new_tokens"], int(self.model.config.max_position_embeddings) - n)
                    with torch.inference_mode():
                        o = self.model.generate(ids.to("cuda:0"), do_sample=False, num_beams=1, temperature=1.0,
                                                top_p=1.0, use_cache=True, max_new_tokens=cap)[0]
                    gen = o[n:]
                    rows.append({"key": j["key"], "text": self.tokenizer.decode(gen, skip_special_tokens=True).strip(),
                                 "input_tokens": n, "image_tokens": None, "output_tokens": int(len(gen)),
                                 "output_cap_reached": len(gen) >= cap, "effective_max_new_tokens": cap,
                                 "received_sha256": shas, "seconds": round(time.monotonic() - s, 2)})
            except Exception as exc:  # noqa: BLE001
                rows.append({"key": j["key"], "text": None, "error": f"{type(exc).__name__}: {str(exc)[:200]}",
                             "received_sha256": []})
        return rows

    @modal.method()
    def run_chunk(self, jobs: list):
        try:
            rows = self._run_vllm(jobs) if CFG["engine"] == "vllm" else self._run_chexagent(jobs)
        except Exception as exc:  # noqa: BLE001
            rows = [{"key": j["key"], "text": None, "error": f"{type(exc).__name__}: {str(exc)[:300]}"} for j in jobs]
        return {"rows": rows}


@app.local_entrypoint()
def main(jobs: str, out: str, chunk: int = 20):
    from pathlib import Path
    t0 = time.time()
    js = json.loads(Path(jobs).read_text())
    done = set()
    if Path(out).exists():
        done = {json.loads(x).get("key") for x in Path(out).read_text().splitlines() if x.strip()
                and not json.loads(x).get("error")}
    w = Worker()
    if "__processor__" not in done:
        info = w.info.remote()
        info["key"] = "__processor__"
        with open(out, "a") as f:
            f.write(json.dumps(info) + "\n")
        print("processor", json.dumps(info)[:600], flush=True)
    todo = [j for j in js if j["key"] not in done]
    for i in range(0, len(todo), chunk):
        part = []
        for j in todo[i:i + chunk]:
            paths = sorted({p["image"] for m in j["messages"] if m["role"] == "user" for p in m["parts"] if "image" in p})
            part.append(dict(j, blobs={p: Path(p).read_bytes() for p in paths}))
        res = w.run_chunk.remote(part)
        with open(out, "a") as f:
            for r in res["rows"]:
                f.write(json.dumps(r) + "\n")
        errs = sum(1 for r in res["rows"] if r.get("error"))
        print(f"chunk {i} n={len(res['rows'])} errors={errs} elapsed={time.time() - t0:.0f}s", flush=True)
    print("done; wall seconds", round(time.time() - t0, 1))
