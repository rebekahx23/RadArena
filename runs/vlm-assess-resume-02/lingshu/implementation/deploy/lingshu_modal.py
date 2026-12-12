"""Authenticated Modal RPC worker; no public endpoint.

Source: https://huggingface.co/lingshu-medical-mllm/Lingshu-7B
Pinned comparison revision: b98aecd41dfd9d7545a6b8e2f4743ae8471bd7a9
Deploy (starts no inference): uv run --with 'modal==1.7.0' modal deploy deploy/lingshu_modal.py
RPC: modal.Cls.from_name("radarena-lingshu7b", "MedicalInspector")(revision=PINNED_SHA).inspect.remote(images, question, max_new_tokens=384)
Requires existing Modal secret huggingface-secret containing authorized HF_TOKEN.
"""
import modal

MODEL_ID = "lingshu-medical-mllm/Lingshu-7B"
PINNED_REVISION = "b98aecd41dfd9d7545a6b8e2f4743ae8471bd7a9"
GPU = "L4"
app = modal.App("radarena-lingshu7b")
weights = modal.Volume.from_name("radarena-lingshu7b-weights", create_if_missing=True)


def validate_runtime():
    """CPU image-build checks; no checkpoint download and no inference."""
    from transformers import AutoProcessor, Qwen2_5_VLForConditionalGeneration
    import torchvision
    assert AutoProcessor is not None and Qwen2_5_VLForConditionalGeneration is not None
    from qwen_vl_utils import process_vision_info
    assert callable(process_vision_info)


image = (modal.Image.debian_slim(python_version="3.12")
         .pip_install("torch==2.7.0", "torchvision==0.22.0", "transformers==4.52.1", "accelerate==1.7.0", "pillow==12.0.0", "qwen-vl-utils==0.0.11")
         .run_function(validate_runtime)
         .env({"HF_HOME": "/weights", "HF_HUB_DISABLE_TELEMETRY": "1"}))


def _validate_request(images, question, max_new_tokens):
    if not isinstance(images, list) or not 1 <= len(images) <= 2:
        raise ValueError("Expected 1-2 encoded images")
    if not isinstance(question, str) or not question.strip() or len(question) > 4000:
        raise ValueError("Expected a nonempty question of at most 4000 characters")
    if type(max_new_tokens) is not int or not 1 <= max_new_tokens <= 512:
        raise ValueError("Output cap must be an integer in 1-512")
    if any(not isinstance(raw, bytes) or not raw or len(raw) > 12 * 1024 * 1024 for raw in images):
        raise ValueError("Each image must contain 1 byte to 12 MiB")


def _decode_images(images):
    import io
    import warnings
    from PIL import Image, UnidentifiedImageError
    pictures = []
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            for raw in images:
                with Image.open(io.BytesIO(raw)) as picture:
                    if picture.format not in {"JPEG", "PNG"} or getattr(picture, "n_frames", 1) != 1:
                        raise ValueError("Only single-frame PNG/JPEG images are supported")
                    if not 1 <= picture.width * picture.height <= 20_000_000:
                        raise ValueError("Image exceeds the 20 million pixel bound")
                    pictures.append(picture.convert("RGB"))
    except (OSError, UnidentifiedImageError, Image.DecompressionBombError, Image.DecompressionBombWarning):
        raise ValueError("Image decode failed or image exceeds safe bounds") from None
    return pictures


def _phase(name, start):
    import json
    import time
    # Never include questions, generated observations, patient text, or pixels.
    print(json.dumps({"phase": name, "elapsed_seconds": round(time.monotonic() - start, 3)}), flush=True)


@app.cls(image=image, gpu=GPU, cpu=4, memory=32768, min_containers=0,
         max_containers=1, scaledown_window=30, timeout=600, startup_timeout=900,
         retries=0, volumes={"/weights": weights},
         secrets=[modal.Secret.from_name("huggingface-secret")])
class MedicalInspector:
    revision: str = modal.parameter()

    def _load_model(self):
        import re
        import time
        import torch
        from transformers import AutoProcessor, Qwen2_5_VLForConditionalGeneration
        if not isinstance(self.revision, str) or not re.fullmatch(r"[0-9a-f]{40}", self.revision):
            raise ValueError("A full pinned 40-character checkpoint SHA is required")
        start = time.monotonic()
        processor = AutoProcessor.from_pretrained(MODEL_ID, revision=self.revision, min_pixels=4 * 28 * 28, max_pixels=1024 * 28 * 28)
        _phase("processor_loaded", start)
        model = Qwen2_5_VLForConditionalGeneration.from_pretrained(
            MODEL_ID, revision=self.revision, torch_dtype=torch.bfloat16,
            device_map={"": "cuda:0"}, attn_implementation="sdpa")
        model.eval()
        torch.cuda.synchronize()
        self.processor = processor
        self.model = model
        self.load_seconds = time.monotonic() - start
        _phase("weights_loaded", start)
        commit_start = time.monotonic()
        weights.commit()
        _phase("weight_cache_committed", commit_start)

    @modal.method()
    def inspect(self, images: list[bytes], question: str, max_new_tokens: int = 384) -> dict:
        import hashlib
        from pathlib import Path
        import re
        import time
        _validate_request(images, question, max_new_tokens)
        if not isinstance(self.revision, str) or not re.fullmatch(r"[0-9a-f]{40}", self.revision):
            raise ValueError("A full pinned 40-character checkpoint SHA is required")
        start = time.monotonic()
        pictures = _decode_images(images)
        _phase("images_decoded", start)
        # Loading inside the audited request avoids enter-hook restart loops.
        cold = getattr(self, "model", None) is None
        if cold:
            self._load_model()
        import torch
        start = time.monotonic()
        content = [{"type": "image", "image": picture, "max_pixels": 1024 * 28 * 28}
                   for picture in pictures]
        content.append({"type": "text", "text":
                        "Answer the focused image question using only these views. "
                        "Describe visible evidence and uncertainty. Do not infer missing history. "
                        "Do not give treatment advice. Question: " + question})
        messages = [{"role": "user", "content": content}]
        from qwen_vl_utils import process_vision_info
        text = self.processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        image_inputs, video_inputs = process_vision_info(messages)
        inputs = self.processor(text=[text], images=image_inputs, videos=video_inputs,
                                padding=True, return_tensors="pt").to("cuda:0")
        input_len = int(inputs["input_ids"].shape[-1])
        if input_len > 8192:
            raise ValueError("Processed input exceeds the 8192-token pilot bound")
        _phase("inputs_prepared", start)
        generation_start = time.monotonic()
        with torch.inference_mode():
            output = self.model.generate(**inputs, max_new_tokens=max_new_tokens, do_sample=False)
        torch.cuda.synchronize()
        _phase("generation_completed", generation_start)
        generated = output[0][input_len:]
        final = self.processor.batch_decode([generated], skip_special_tokens=True,
                                            clean_up_tokenization_spaces=False)[0]
        if not isinstance(final, str) or not final.strip():
            raise ValueError("No final model response")
        return {"model": MODEL_ID, "revision": self.revision, "observation": final.strip(),
                "limitations": "Fallible research model; this paired-view protocol is unvalidated. "
                                "Observations may be incomplete or incorrect; not clinical advice.",
                "worker_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                "generation": {"do_sample": False, "max_new_tokens": max_new_tokens,
                               "max_pixels_per_image": 1024 * 28 * 28, "image_token_budget": "up to 1024 per image"},
                "load_seconds": self.load_seconds, "inference_seconds": time.monotonic() - start,
                "input_tokens": input_len, "output_tokens": int(generated.shape[-1]),
                "images_supplied": len(images), "gpu": GPU,
                "first_request_in_container": cold,
                "output_cap_reached": int(generated.shape[-1]) >= max_new_tokens}
