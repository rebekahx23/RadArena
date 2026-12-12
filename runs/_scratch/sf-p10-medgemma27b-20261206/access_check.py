"""CPU-only gated-repo access check (config.json only, no weights). Never prints the token."""
import os
import modal

app = modal.App("radarena-medgemma27b-access-check")
image = modal.Image.debian_slim(python_version="3.12").pip_install("huggingface_hub==1.33.0")


@app.function(image=image, secrets=[modal.Secret.from_name(
    os.getenv("RADARENA_HF_SECRET", "radarena-huggingface"))], timeout=120, retries=0)
def check(models: list[str]):
    import hashlib, json
    from pathlib import Path
    from huggingface_hub import hf_hub_download, whoami
    try:
        account = whoami().get("name")
    except Exception as exc:
        account = f"whoami failed: {type(exc).__name__}"
    out = {"hf_account": account, "results": []}
    for model in models:
        try:
            path = Path(hf_hub_download(model, "config.json"))
            cfg = json.loads(path.read_text())
            out["results"].append({"model": model, "status": "ok",
                "config_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                "model_type": cfg.get("model_type"),
                "has_vision_config": "vision_config" in cfg})
        except Exception as exc:
            resp = getattr(exc, "response", None)
            out["results"].append({"model": model, "status": "failed",
                "exception_type": type(exc).__name__,
                "http_status": getattr(resp, "status_code", None)})
    out["scope"] = "Config download only; no model weights or GPU inference"
    return out


@app.local_entrypoint()
def main(output: str):
    import json
    from pathlib import Path
    res = check.remote(["google/medgemma-27b-it", "google/medgemma-2-26B-A4B-it"])
    Path(output).write_text(json.dumps(res, indent=2) + "\n")
    print(json.dumps(res, indent=2))
