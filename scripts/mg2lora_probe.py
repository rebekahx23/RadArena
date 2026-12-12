"""MedGemma 2 LoRA arm: CPU probe (no GPU). Pins the revision, saves small config files and the model card, and
lists the language-model linear module names on the meta device (no weights loaded).
  RADARENA_HF_SECRET=huggingface-secret uv run --with modal==1.7.0 modal run scripts/mg2lora_probe.py
"""
import json
import os
from pathlib import Path

import modal

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runs/medgemma2-lora-2026-12-06/probe"
app = modal.App("radarena-mg2lora-probe")
img = (modal.Image.debian_slim(python_version="3.12")
       .pip_install("torch==2.9.1", "torchvision==0.24.1", "transformers==5.15.0", "peft==0.21.0", "accelerate==1.12.0",
                    "pillow==12.0.0", "huggingface-hub")
       .env({"HF_HUB_DISABLE_TELEMETRY": "1"}))
SECRET = os.environ.get("RADARENA_HF_SECRET", "huggingface-secret")


@app.function(image=img, cpu=4, memory=32768, timeout=1200, secrets=[modal.Secret.from_name(SECRET)])
def probe(repos: list):
    import re
    from collections import Counter

    import torch
    from huggingface_hub import HfApi, hf_hub_download
    api = HfApi()
    res = {}
    for repo in repos:
        info = api.model_info(repo, files_metadata=True)
        r = {"sha": info.sha, "last_modified": str(info.last_modified),
             "files": {s.rfilename: s.size for s in info.siblings}, "text": {}}
        for f in ("config.json", "processor_config.json", "chat_template.jinja", "README.md", "generation_config.json",
                  "tokenizer_config.json"):
            try:
                r["text"][f] = Path(hf_hub_download(repo, f, revision=info.sha)).read_text()
            except Exception as e:  # noqa: BLE001
                r["text"][f] = f"ERR {type(e).__name__}"
        try:
            from transformers import AutoConfig, AutoModelForMultimodalLM, AutoProcessor
            cfg = AutoConfig.from_pretrained(repo, revision=info.sha)
            with torch.device("meta"):
                m = AutoModelForMultimodalLM.from_config(cfg)
            r["model_class"] = type(m).__name__
            pat = Counter()
            cls = {}
            params = Counter()
            for n, mod in m.named_modules():
                if isinstance(mod, torch.nn.Linear) or "Linear" in type(mod).__name__:
                    k = re.sub(r"\.\d+\.", ".N.", n)
                    pat[k] += 1
                    cls[k] = type(mod).__name__
            for n, p in m.named_parameters():
                k = re.sub(r"\.\d+\.", ".N.", n)
                params[k] += p.numel()
            r["linear_patterns"] = {k: [pat[k], cls[k]] for k in sorted(pat)}
            r["param_patterns"] = dict(sorted(params.items()))
            r["n_params"] = sum(params.values())
            proc = AutoProcessor.from_pretrained(repo, revision=info.sha)
            tok = proc.tokenizer
            r["letter_ids"] = {c: tok.convert_tokens_to_ids(c) for c in "ABCD"}
            msgs = [{"role": "system", "content": [{"type": "text", "text": "SYS"}]},
                    {"role": "user", "content": [{"type": "image"}, {"type": "text", "text": "Q?"}]}]
            g = proc.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False)
            full = proc.apply_chat_template(msgs + [{"role": "assistant", "content": [{"type": "text", "text": "B"}]}],
                                            tokenize=False, enable_thinking=False)
            r["gen_prompt"] = g
            r["full_prompt"] = full
            r["enc_tail"] = tok.convert_ids_to_tokens(tok(g + "B", add_special_tokens=False)["input_ids"][-6:])
            r["image_token"] = getattr(proc, "image_token", None)
            r["image_token_id"] = getattr(proc, "image_token_id", None)
            ip = proc.image_processor
            r["image_processor"] = {k: (v if isinstance(v, (int, float, str, list, dict, type(None))) else str(v))
                                    for k, v in vars(ip).items() if not k.startswith("_")}
        except Exception as e:  # noqa: BLE001
            import traceback
            r["error"] = traceback.format_exc()[-3000:]
        res[repo] = r
    return res


@app.local_entrypoint()
def main():
    OUT.mkdir(parents=True, exist_ok=True)
    res = probe.remote(["google/medgemma-2-26B-A4B-it", "google/medgemma-2-E4B-it"])
    for repo, r in res.items():
        tag = repo.split("/")[1]
        for f, t in r.pop("text").items():
            (OUT / f"{tag}__{f}").write_text(t)
        (OUT / f"{tag}__probe.json").write_text(json.dumps(r, indent=1))
        print(repo, r["sha"], r.get("model_class"), r.get("n_params"), "error" in r)


wvol = modal.Volume.from_name("radarena-mg2lora-weights", create_if_missing=True)


@app.function(image=img, cpu=8, memory=16384, timeout=3600, volumes={"/weights": wvol},
              secrets=[modal.Secret.from_name(SECRET)], env={"HF_HOME": "/weights", "HF_XET_HIGH_PERFORMANCE": "1"})
def download(repo: str, revision: str):
    import time
    from huggingface_hub import snapshot_download
    t = time.monotonic()
    p = snapshot_download(repo, revision=revision)
    wvol.commit()
    return {"repo": repo, "revision": revision, "path": p, "files": sorted(os.listdir(p)), "s": round(time.monotonic() - t)}


@app.local_entrypoint()
def dl(repo: str = "google/medgemma-2-26B-A4B-it", revision: str = "7b3cfd24a9016d61812993108993b225c840f38e"):
    print(download.remote(repo, revision))
