"""R5 v2 model servers on Modal (W2). OpenAI-compatible vLLM servers exposed through modal.forward tunnels
(no 150 s web-endpoint limit; thinking calls can run for minutes). Every server requires an API key that is
generated locally (runs/r5v2-*/.endpoint_key, never printed) and passed in as a Modal secret at launch.

  blue  : Qwen/Qwen3.8-27B @37561816 (P13 Blue), bf16, 1x H100 (P13 setup; a 2x H100 tensor-parallel attempt died twice on a FlashInfer all-reduce JIT that needs nvcc), reasoning parser qwen3.
          Served names qwen38-blue / qwen38-red / qwen38-upd are aliases of the same weights (Blue, Red, updater);
          the client sets enable_thinking per role (chat_template_kwargs).
  admit : 1x L4 with two vLLM processes:
          chexone   StanfordAIMI/CheXOne @0c350e68 (P11 bake-off best P4 verifier; max_pixels 512*512) -> contrastive check
          qwen3-4b  Qwen/Qwen3-4B-Instruct-2507 (text only, non-thinking)                       -> text-only Blue
          Both differ from Blue (Qwen3.8-27B). Same vendor family (Qwen) for the text model: recorded as a caveat.

  R5V2_API_KEY=... caffeinate -i uv run --with modal==1.7.0 modal run scripts/r5v2_modal.py --hours 3
  (endpoint URLs go to the modal.Dict radarena-r5v2-endpoints; stop with `modal app stop radarena-r5v2`)
  uv run --with modal==1.7.0 modal run scripts/r5v2_modal.py::prefetch     # one-time Qwen3-4B download (CPU)
"""
import os
import subprocess
import time

import modal

QWEN38 = "/q38/hub/models--Qwen--Qwen3.8-27B/snapshots/37561816e66b5b9153b1b64c10968c18c1e6f4a0"
CHEXONE = "/chex/hub/models--StanfordAIMI--CheXOne/snapshots/0c350e6852ea08f9d9baf3b7595c1a10d4849927"
Q4_ID = "Qwen/Qwen3-4B-Instruct-2507"
HF_SECRET = os.getenv("RADARENA_HF_SECRET", "huggingface-secret")

app = modal.App("radarena-r5v2")
q38 = modal.Volume.from_name("radarena-bakeoff-qwen38-27b-weights").read_only()
chex = modal.Volume.from_name("radarena-bakeoff-chexone-weights").read_only()
q4vol = modal.Volume.from_name("radarena-r5v2-qwen3-4b-weights", create_if_missing=True)
endpoints = modal.Dict.from_name("radarena-r5v2-endpoints", create_if_missing=True)
ENV = {"VLLM_NO_USAGE_STATS": "1", "DO_NOT_TRACK": "1", "HF_HUB_DISABLE_TELEMETRY": "1"}
image = (modal.Image.debian_slim(python_version="3.12")
         .pip_install("vllm==0.34.0", "pillow", "huggingface-hub")
         .env(ENV))
key_secret = modal.Secret.from_dict({"R5V2_API_KEY": os.environ.get("R5V2_API_KEY", "unset")})


def _wait(port, proc, name, timeout=1500):
    import urllib.request
    t0 = time.time()
    while time.time() - t0 < timeout:
        if proc.poll() is not None:
            raise RuntimeError(f"{name} exited with {proc.returncode}")
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=5)
            print(f"r5v2 {name} ready after {time.time() - t0:.0f}s", flush=True)
            return
        except Exception:  # noqa: BLE001
            time.sleep(5)
    raise TimeoutError(name)


def _hold(name, urls, hours):
    endpoints[name] = {"urls": urls, "started": time.time(), "hours": hours}
    print(f"r5v2 {name} tunnels published", flush=True)
    end = time.time() + hours * 3600
    while time.time() < end:
        time.sleep(30)


# Dec 6 cost rule: cheapest GPU that fits bf16 Qwen3.8-27B (~54 GB weights) -> A100-80GB by default.
BLUE_GPU = os.environ.get("R5V2_GPU", "A100-80GB")


@app.function(image=image, gpu=BLUE_GPU, cpu=8, memory=65536, timeout=6 * 3600, max_containers=4, retries=0,
              volumes={"/q38": q38}, secrets=[key_secret])
def blue(hours: float = 3.0, idx: int = 0):
    key = os.environ["R5V2_API_KEY"]
    assert key and key != "unset"
    cmd = ["vllm", "serve", QWEN38, "--served-model-name", "qwen38-blue", "qwen38-red", "qwen38-upd",
           "--dtype", "bfloat16", "--max-model-len", "24576",
           "--limit-mm-per-prompt", '{"image": 6, "video": 0}', "--reasoning-parser", "qwen3",
           "--enable-prefix-caching", "--max-num-seqs", "256", "--gpu-memory-utilization", "0.92",
           "--seed", "0", "--host", "0.0.0.0", "--port", "8000", "--api-key", key]
    # vLLM 0.34 TP>1 defaults to a FlashInfer all-reduce that JIT-compiles with nvcc (absent on this runtime
    # image): first launch died with "Could not find nvcc". Use NCCL/custom all-reduce instead.
    env = dict(os.environ, VLLM_ALLREDUCE_USE_FLASHINFER="0")
    proc = subprocess.Popen(cmd, env=env)
    _wait(8000, proc, "blue")
    name = "blue" if idx == 0 else f"blue{idx}"
    with modal.forward(8000) as t:
        _hold(name, {name: t.url}, hours)
    proc.terminate()


@app.function(image=image, gpu="L4", cpu=8, memory=32768, timeout=6 * 3600, max_containers=1, retries=0,
              volumes={"/chex": chex, "/q4": q4vol}, secrets=[key_secret])
def admit(hours: float = 3.0):
    from huggingface_hub import snapshot_download
    key = os.environ["R5V2_API_KEY"]
    assert key and key != "unset"
    q4 = snapshot_download(Q4_ID, cache_dir="/q4/hub", local_files_only=True)
    print("r5v2 qwen3-4b snapshot", q4, flush=True)
    p1 = subprocess.Popen(["vllm", "serve", CHEXONE, "--served-model-name", "chexone", "--dtype", "bfloat16",
                           "--max-model-len", "8192", "--limit-mm-per-prompt", '{"image": 2, "video": 0}',
                           "--mm-processor-kwargs", '{"max_pixels": 262144}', "--gpu-memory-utilization", "0.38",
                           "--max-num-seqs", "32", "--seed", "0", "--host", "0.0.0.0", "--port", "8001",
                           "--api-key", key])
    _wait(8001, p1, "chexone")
    p2 = subprocess.Popen(["vllm", "serve", q4, "--served-model-name", "qwen3-4b", "--dtype", "bfloat16",
                           "--max-model-len", "16384", "--gpu-memory-utilization", "0.52", "--max-num-seqs", "32",
                           "--seed", "0", "--host", "0.0.0.0", "--port", "8002", "--api-key", key])
    _wait(8002, p2, "qwen3-4b")
    with modal.forward(8001) as t1, modal.forward(8002) as t2:
        _hold("admit", {"chexone": t1.url, "qwen3-4b": t2.url, "qwen3_4b_snapshot": q4}, hours)
    p1.terminate()
    p2.terminate()


@app.function(image=image, cpu=4, memory=16384, timeout=1800, volumes={"/q4": q4vol},
              secrets=[modal.Secret.from_name(HF_SECRET)])
def prefetch():
    from huggingface_hub import snapshot_download
    p = snapshot_download(Q4_ID, cache_dir="/q4/hub")
    q4vol.commit()
    return p


@app.local_entrypoint()
def main(hours: float = 3.0, only: str = "", n_blue: int = 1, first_blue: int = 0):
    keys = (["admit"] if only in ("", "admit") else []) + \
        (["blue" if i == 0 else f"blue{i}" for i in range(first_blue, first_blue + n_blue)] if only in ("", "blue") else [])
    for k in keys:
        try:
            endpoints.pop(k)
        except KeyError:
            pass
    calls = []
    if only in ("", "blue"):
        calls += [blue.spawn(hours, i) for i in range(first_blue, first_blue + n_blue)]
    if only in ("", "admit"):
        calls.append(admit.spawn(hours))
    print("spawned", len(calls), flush=True)
    for c in calls:
        try:
            c.get()
        except Exception as exc:  # noqa: BLE001
            print("server ended:", type(exc).__name__, str(exc)[:300], flush=True)
