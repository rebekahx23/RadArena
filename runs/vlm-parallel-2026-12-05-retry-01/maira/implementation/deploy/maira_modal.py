"""Native MAIRA-2 findings generation through authenticated Modal RPC.

Deploy: uv run --with 'modal==1.7.0' modal deploy deploy/maira_modal.py
Requires HF_TOKEN in huggingface-secret and accepted microsoft/maira-2 access.
The model is gated under MSRLA and is for research use only.
"""

import modal

MODEL_ID = "microsoft/maira-2"
PINNED_REVISION = "795a2b1cd4a310624b4e3d14b5a23e41fd273deb"
app = modal.App("radarena-maira2")
weights = modal.Volume.from_name("radarena-maira2-weights", create_if_missing=True)


def validate_runtime():
    """Fail dependency imports during CPU image build, before GPU allocation."""
    import torch
    import torchvision
    import transformers
    import sentencepiece
    import google.protobuf
    from transformers import AutoModelForCausalLM, AutoProcessor, LlamaForCausalLM

    assert transformers.__version__ == "4.51.3"
    assert torch.__version__.split("+")[0] == "2.6.0"
    assert torchvision.__version__.split("+")[0] == "0.21.0"
    assert AutoProcessor and AutoModelForCausalLM and LlamaForCausalLM
    assert sentencepiece and google.protobuf


image = (
    modal.Image.debian_slim(python_version="3.11")
    .pip_install(
        "torch==2.6.0", "torchvision==0.21.0", "transformers==4.51.3",
        "accelerate==1.6.0", "pillow==11.1.0", "sentencepiece==0.2.0",
        "protobuf==5.29.4", "huggingface-hub==0.30.2",
    )
    .run_function(validate_runtime)
    .env({"HF_HOME": "/weights", "HF_HUB_DISABLE_TELEMETRY": "1"})
)


def _phase(name):
    # Fixed phase names only: never log images, questions, prompts, or findings.
    print(f"MAIRA-2 phase={name}", flush=True)


def _view_roles(images, view_positions):
    """Map explicit current-study projection metadata; never infer input order."""
    if not isinstance(images, list) or not 1 <= len(images) <= 2:
        raise ValueError("Expected one or two current-study images")
    if not isinstance(view_positions, list) or len(view_positions) != len(images):
        raise ValueError("Explicit view_positions are required for every image")
    frontal, lateral = [], []
    for index, view in enumerate(view_positions):
        if not isinstance(view, str):
            raise ValueError("View positions must be strings")
        normalized = view.strip().upper()
        if normalized in {"AP", "PA", "FRONTAL"}:
            frontal.append(index)
        elif normalized in {"LATERAL", "LL", "LAT"}:
            lateral.append(index)
        else:
            raise ValueError("Unsupported or ambiguous current-study projection")
    if len(frontal) != 1 or len(lateral) != len(images) - 1:
        raise ValueError("Native reporting needs exactly one frontal and at most one lateral")
    return frontal[0], lateral[0] if lateral else None


@app.cls(
    image=image, gpu="L4", cpu=2, memory=24576,
    min_containers=0, max_containers=1, scaledown_window=30,
    timeout=600, startup_timeout=600, retries=0,
    volumes={"/weights": weights},
    secrets=[modal.Secret.from_name("huggingface-secret")],
)
class MedicalInspector:
    revision: str = modal.parameter(default=PINNED_REVISION)

    @modal.enter()
    def setup(self):
        self.model = None

    def _load_model(self):
        import time
        import torch
        from transformers import AutoModelForCausalLM, AutoProcessor

        # Pin both weights and remote processor/model code to reviewed candidate.
        if self.revision != PINNED_REVISION:
            raise ValueError("Revision must match the pinned MAIRA-2 candidate")
        start = time.monotonic()
        _phase("loading_processor")
        self.processor = AutoProcessor.from_pretrained(
            MODEL_ID, revision=self.revision, code_revision=self.revision,
            trust_remote_code=True,
        )
        _phase("loading_weights")
        loaded = AutoModelForCausalLM.from_pretrained(
            MODEL_ID, revision=self.revision, code_revision=self.revision,
            trust_remote_code=True, torch_dtype=torch.bfloat16,
            device_map={"": "cuda:0"}, low_cpu_mem_usage=True,
        )
        self.model = loaded.eval()
        self.load_seconds = time.monotonic() - start
        self.first_request = True
        weights.commit()
        _phase("model_ready")

    @modal.method()
    def inspect(
        self, images: list[bytes], question: str, max_new_tokens: int = 384,
        view_positions: list[str] | None = None,
    ) -> dict:
        import hashlib
        import io
        from pathlib import Path
        import time
        import warnings
        import torch
        from PIL import Image

        frontal_index, lateral_index = _view_roles(images, view_positions)
        if not isinstance(question, str) or len(question) > 4000:
            raise ValueError("Question must be a string of at most 4000 characters")
        if type(max_new_tokens) is not int or not 1 <= max_new_tokens <= 384:
            raise ValueError("Output cap must be an integer from 1 to 384")
        if self.revision != PINNED_REVISION:
            raise ValueError("Revision must match the pinned MAIRA-2 candidate")
        pictures = []
        _phase("validating_images")
        for raw in images:
            if not isinstance(raw, bytes) or not 1 <= len(raw) <= 12 * 1024 * 1024:
                raise ValueError("Each image must be bytes of at most 12 MiB")
            with warnings.catch_warnings():
                warnings.simplefilter("error", Image.DecompressionBombWarning)
                with Image.open(io.BytesIO(raw)) as picture:
                    if picture.width * picture.height > 20_000_000:
                        raise ValueError("Image exceeds 20 million pixels")
                    if getattr(picture, "n_frames", 1) != 1:
                        raise ValueError("Only single-frame images are supported")
                    pictures.append(picture.convert("RGB"))
        worker_sha256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        if self.model is None:
            # Load in the RPC so a load failure is bounded by this request.
            self._load_model()
        start = time.monotonic()
        _phase("preprocessing_native_findings")
        # Official native reporting API; no arbitrary question/report is injected.
        inputs = self.processor.format_and_preprocess_reporting_input(
            current_frontal=pictures[frontal_index],
            current_lateral=pictures[lateral_index] if lateral_index is not None else None,
            prior_frontal=None, prior_report=None,
            indication=None, technique=None, comparison=None,
            return_tensors="pt", get_grounding=False,
        ).to(self.model.device)
        input_tokens = int(inputs["input_ids"].shape[-1])
        if input_tokens > 8192:
            raise ValueError("Native input exceeds 8192-token pilot bound")
        _phase("generating_native_findings")
        with torch.inference_mode():
            output = self.model.generate(
                **inputs, max_new_tokens=max_new_tokens, do_sample=False,
                num_beams=1, use_cache=True,
            )
        generated = output[0][input_tokens:]
        decoded = self.processor.decode(generated, skip_special_tokens=True).lstrip()
        observation = self.processor.convert_output_to_plaintext_or_grounded_sequence(decoded)
        if not isinstance(observation, str) or not observation.strip():
            raise ValueError("Native non-grounded reporting returned no plaintext findings")
        output_tokens = int(generated.shape[-1])
        cold = self.first_request
        self.first_request = False
        _phase("complete")
        return {
            "model": MODEL_ID, "revision": self.revision, "observation": observation,
            "limitations": (
                "Research-only, fallible adult CXR findings generator. Arbitrary question "
                "is ignored because native MAIRA-2 does not support general VQA. "
                "No indication, prior study, prior report, technique or comparison supplied. "
                "View mapping depends on caller-provided current-study metadata. "
                "Findings are not independently verified."
            ),
            "worker_sha256": worker_sha256,
            "generation": {
                "mode": "native_findings_generation", "question_used": False,
                "get_grounding": False, "do_sample": False, "num_beams": 1,
                "use_cache": True, "max_new_tokens": max_new_tokens,
                "image_preprocessing": "pinned native MAIRA-2 processor defaults",
                "frontal_input_index": frontal_index, "lateral_input_index": lateral_index,
                "dtype": "bfloat16",
            },
            "load_seconds": self.load_seconds,
            "inference_seconds": time.monotonic() - start,
            "input_tokens": input_tokens, "output_tokens": output_tokens,
            "images_supplied": len(images), "gpu": "L4",
            "first_request_in_container": cold,
            "output_cap_reached": output_tokens >= max_new_tokens,
        }
