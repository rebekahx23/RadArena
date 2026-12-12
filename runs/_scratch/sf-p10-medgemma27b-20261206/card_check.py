"""CPU-only: fetch the MedGemma 27B model card, chat template and processor configs (text files, no weights)."""
import os
import modal
app = modal.App("radarena-medgemma27b-card")
image = modal.Image.debian_slim(python_version="3.12").pip_install("huggingface_hub==1.33.0")


@app.function(image=image, secrets=[modal.Secret.from_name(os.getenv("RADARENA_HF_SECRET", "radarena-huggingface"))], timeout=120)
def get():
    from pathlib import Path
    from huggingface_hub import hf_hub_download
    out = {}
    for f in ["README.md", "chat_template.jinja", "processor_config.json", "preprocessor_config.json", "generation_config.json"]:
        try:
            out[f] = Path(hf_hub_download("google/medgemma-27b-it", f, revision="2d3e00ea38b50018bf5dd3aa1009457cd2d5a48f")).read_text()
        except Exception as e:
            out[f] = f"ERR {type(e).__name__}"
    return out


@app.local_entrypoint()
def main(outdir: str):
    from pathlib import Path
    for k, v in get.remote().items():
        (Path(outdir) / k).write_text(v)
        print(k, len(v))
