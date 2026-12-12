"""CPU-only gated-checkpoint access check. Does not download model weights."""
import os
import modal

app = modal.App("radarena-medgemma-access-check")
image = modal.Image.debian_slim(python_version="3.12").pip_install("huggingface_hub==1.33.0")


@app.function(image=image, secrets=[modal.Secret.from_name(
    os.getenv("RADARENA_HF_SECRET", "radarena-huggingface"))], timeout=60, retries=0)
def check(revision: str):
    import hashlib
    import json
    from pathlib import Path
    from huggingface_hub import hf_hub_download
    model = "google/medgemma-2-E4B-it"
    try:
        path = Path(hf_hub_download(model, "config.json", revision=revision))
        config = json.loads(path.read_text())
        return {"status": "ok", "model": model, "revision": revision,
                "config_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                "model_type": config.get("model_type"),
                "scope": "Config download only; no model weights or GPU inference"}
    except Exception as exc:
        response = getattr(exc, "response", None)
        return {"status": "failed", "model": model, "revision": revision,
                "exception_type": type(exc).__name__,
                "http_status": getattr(response, "status_code", None),
                "scope": "Config download only; no model weights or GPU inference"}


@app.local_entrypoint()
def main(revision: str, output: str = "reports/medgemma2_access_2026-12-05.json"):
    import json
    from pathlib import Path
    result = check.remote(revision)
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
