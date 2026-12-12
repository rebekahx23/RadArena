"""Arena v3 Blue scorer (T2): teacher-forced sentence log-probabilities and forced-choice A/B token
probabilities from an open VLM on Modal (vLLM, one H100, ephemeral app, stops on exit).

Each job is one (item, image_mode). Inside a job the worker runs four requests on the same images:
  sent_src / sent_edit : the prompt, then the sentence as the assistant reply. log P(sentence tokens | images,
                         prompt) is read from vLLM prompt_logprobs (teacher forcing, no sampling).
  ab_0 / ab_1          : "which statement is consistent with the images? A or B", source as A then source as B.
                         The first answer token's log-probabilities for "A" and "B" are read (top-20 logprobs).
Thinking is off (Qwen chat_template_kwargs enable_thinking=False; MedGemma has no thinking mode).

Weights are read-only mounts of existing volumes; nothing is downloaded and no HF secret is needed.

  uv run --with modal==1.7.0 modal run scripts/arena_v3_modal_scorer.py --model qwen38-27b \
      --jobs JOBS.json --out RAW.jsonl [--chunk 48] [--max-seconds 0]

JOBS.json: list of {key, prompt_sent, prompt_ab, ab_prefix, sentences: [src, edit], ab_pairs: [[A, B], [A, B]],
images: [{file, sha256, blank}]}. Source PNGs are read from the volume radarena-arena-v3-images and resized in the
container (prepare_image); the laptop does no image work. RAW.jsonl gets one row per job plus a "__run__" row with timing.
"""
import io
import json
import os
import time

import modal

MODELS = {
    "qwen38-27b": {"hf": "Qwen/Qwen3.8-27B", "rev": "37561816e66b5b9153b1b64c10968c18c1e6f4a0",
                   "volume": "radarena-bakeoff-qwen38-27b-weights", "max_len": 8192, "image_token": "<|image_pad|>"},
    "medgemma-27b": {"hf": "google/medgemma-27b-it", "rev": "2d3e00ea38b50018bf5dd3aa1009457cd2d5a48f",
                     "volume": "radarena-medgemma27b-weights", "max_len": 4096, "image_token": "<image_soft_token>"},
}
USD_PER_CONTAINER_SECOND = 0.00134
# idle seconds before the GPU container stops; a scorer.session() raises this so one container serves a whole round
SCALEDOWN = int(os.environ.get("ARENA_V3_SCALEDOWN", "60"))
# GPU for margin scoring (forward passes only). A100-80GB fits a 27B model in bf16 and costs less per hour;
# H100 was used for the first dev/train pass; same bf16 weights and precision, so no parity run was made.
GPU = os.environ.get("ARENA_V3_GPU", "A100-80GB")
_RATE = {"H100": 0.00144, "A100-80GB": 0.00099}   # $/s all-in (GPU $4.29 or $2.69/h + 8 CPU + 64 GiB), `modal billing rates`

app = modal.App("radarena-arena-v3-scorer")
image = (modal.Image.debian_slim(python_version="3.12")
         .pip_install("vllm==0.34.0", "pillow")
         .env({"HF_HUB_OFFLINE": "1", "VLLM_NO_USAGE_STATS": "1", "DO_NOT_TRACK": "1",
               "HF_HUB_DISABLE_TELEMETRY": "1"}))


def snapshot(name):
    m = MODELS[name]
    return f"/weights/hub/models--{m['hf'].replace('/', '--')}/snapshots/{m['rev']}"


class _Base:
    NAME = ""

    def _load(self):
        from transformers import AutoProcessor
        from vllm import LLM
        t0 = time.monotonic()
        snap = snapshot(self.NAME)
        cfg = MODELS[self.NAME]
        self.llm = LLM(model=snap, tokenizer=snap, dtype="bfloat16", max_model_len=cfg["max_len"],
                       limit_mm_per_prompt={"image": 2}, gpu_memory_utilization=0.90, seed=0,
                       max_num_seqs=64, enable_prefix_caching=True, enforce_eager=True)
        self.proc = AutoProcessor.from_pretrained(snap)
        self.tok = self.proc.tokenizer
        self.img_tok = self.tok.convert_tokens_to_ids(cfg["image_token"])
        bos = self.tok.bos_token
        probe = self.tok("a").input_ids
        self.strip_bos = bool(bos) and len(probe) > 0 and probe[0] == self.tok.bos_token_id
        self.bos = bos
        self.ab_ids = {}
        for letter in ("A", "B"):
            self.ab_ids[letter] = sorted({self.tok.encode(v, add_special_tokens=False)[0] for v in (letter, " " + letter)})
        self.load_seconds = time.monotonic() - t0
        self.container_start = time.time()

    def _render(self, prompt, n_images):
        content = [{"type": "image"} for _ in range(n_images)] + [{"type": "text", "text": prompt}]
        msgs = [{"role": "user", "content": content}]
        kw = {"enable_thinking": False} if self.NAME.startswith("qwen") else {}
        text = self.proc.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, **kw)
        if self.strip_bos and text.startswith(self.bos):
            text = text[len(self.bos):]  # vLLM's tokenizer adds BOS itself
        return text

    def _ids(self, text):
        return self.tok(text).input_ids

    def _run(self, jobs, blobs):
        import hashlib
        import io
        from PIL import Image
        from vllm import SamplingParams
        reqs, meta = [], []
        from concurrent.futures import ThreadPoolExecutor
        pil, srcsha, bad = {}, {}, {}
        uniq = {}
        for j in jobs:
            for ref in j["images"]:
                uniq.setdefault((ref["file"], bool(ref.get("blank"))), ref)

        def _prep(item):
            k, ref = item
            try:
                return k, prepare_image(ref), None
            except Exception as exc:  # noqa: BLE001  (e.g. file not on the images volume)
                return k, (None, None), f"{type(exc).__name__}: {str(exc)[:200]}"

        # PNG decode + LANCZOS resize was the wall-clock bottleneck (GPU idle); PIL releases the GIL here
        with ThreadPoolExecutor(8) as ex:
            for k, (im, sh), err in ex.map(_prep, uniq.items()):
                pil[k], srcsha[k] = im, sh
                if err:
                    bad[k] = err
        errors = {}
        for j in jobs:
            miss = [bad[(r["file"], bool(r.get("blank")))] for r in j["images"] if (r["file"], bool(r.get("blank"))) in bad]
            if miss:
                errors[j["key"]] = miss[0]
        jobs_ok = [j for j in jobs if j["key"] not in errors]
        for j in jobs_ok:
            ims = [pil[(r["file"], bool(r.get("blank")))] for r in j["images"]]
            mm = {"image": ims} if ims else None
            pre = self._render(j["prompt_sent"], len(ims))
            pre_ids = self._ids(pre)
            for which, sent in zip(("src", "edit"), j["sentences"]):
                full = pre + sent
                full_ids = self._ids(full)
                ok = full_ids[:len(pre_ids)] == pre_ids
                k = len(full_ids) - len(pre_ids) if ok else len(self.tok.encode(sent, add_special_tokens=False))
                reqs.append(({"prompt": full, "multi_modal_data": mm} if mm else {"prompt": full},
                             SamplingParams(max_tokens=1, temperature=0.0, prompt_logprobs=1)))
                meta.append((j["key"], "sent_" + which, k, ok, full_ids[-k:]))
            for o, (a, b) in enumerate(j["ab_pairs"]):
                p = self._render(j["prompt_ab"].replace("{A}", a).replace("{B}", b), len(ims)) + j.get("ab_prefix", "")
                reqs.append(({"prompt": p, "multi_modal_data": mm} if mm else {"prompt": p},
                             SamplingParams(max_tokens=1, temperature=0.0, logprobs=20)))
                meta.append((j["key"], f"ab_{o}", 0, True, None))
        t0 = time.monotonic()
        outs = self.llm.generate([r[0] for r in reqs], [r[1] for r in reqs], use_tqdm=False) if reqs else []
        dt = time.monotonic() - t0
        res = {}
        for j in jobs_ok:
            got = [srcsha[(r["file"], bool(r.get("blank")))] for r in j["images"]]
            res[j["key"]] = {"key": j["key"], "source_sha256": got,
                             "source_sha_ok": all(not r.get("sha256") or r["sha256"] == g
                                                  for r, g in zip(j["images"], got))}
        for (key, what, k, ok, exp_ids), o in zip(meta, outs):
            r = res[key]
            pids = list(o.prompt_token_ids or [])
            r.setdefault("input_tokens", {})[what] = len(pids)
            r["image_tokens"] = sum(1 for t in pids if t == self.img_tok)
            if what.startswith("sent"):
                plp = o.prompt_logprobs or []
                tail_ids = pids[-k:]
                lps = []
                for pos in range(len(pids) - k, len(pids)):
                    d = plp[pos] if pos < len(plp) else None
                    lps.append(float(d[pids[pos]].logprob) if d and pids[pos] in d else None)
                r[what] = {"logp": sum(x for x in lps if x is not None), "n_tokens": k,
                           "n_missing": sum(x is None for x in lps), "boundary_ok": ok,
                           "ids_match": list(tail_ids) == list(exp_ids), "token_logps": lps}
            else:
                top = o.outputs[0].logprobs[0] if o.outputs and o.outputs[0].logprobs else {}
                floor = min((v.logprob for v in top.values()), default=-50.0)
                lp = {}
                for letter, ids in self.ab_ids.items():
                    vals = [top[i].logprob for i in ids if i in top]
                    lp[letter] = max(vals) if vals else None
                r[what] = {"logp_A": lp["A"], "logp_B": lp["B"], "floor": floor,
                           "argmax": self.tok.decode(o.outputs[0].token_ids) if o.outputs else None}
        for r in res.values():
            r["chunk_seconds"] = round(dt, 2)
            r["chunk_n"] = len(jobs)
        return list(res.values()) + [{"key": k, "error": e} for k, e in errors.items()], dt


USD_PER_CONTAINER_SECOND = _RATE.get(GPU, 0.00134)
IMG_LONG = 1152
BLANK_GRAY = 128


def prepare_image(ref):
    """In-container image preparation (nothing is resized on the laptop): grayscale, longest edge IMG_LONG, sides
    rounded to multiples of 32 (Qwen: 32 px per visual token), LANCZOS; blank = uniform gray of the same size.
    Returns (RGB PIL image, sha256 of the source PNG)."""
    import hashlib
    from PIL import Image
    raw = open(f"/images/{ref['file']}", "rb").read()
    im = Image.open(io.BytesIO(raw)).convert("L")
    w, h = im.size
    sc = IMG_LONG / max(w, h)
    nw, nh = max(32, round(w * sc / 32) * 32), max(32, round(h * sc / 32) * 32)
    im = Image.new("L", (nw, nh), BLANK_GRAY) if ref.get("blank") else im.resize((nw, nh), Image.LANCZOS)
    return im.convert("RGB"), hashlib.sha256(raw).hexdigest()


IMAGES = modal.Volume.from_name("radarena-arena-v3-images", create_if_missing=True)


def _volume(name):
    return modal.Volume.from_name(MODELS[name]["volume"]).read_only()


@app.cls(image=image, gpu=GPU, cpu=8, memory=65536, timeout=3600, startup_timeout=1800, retries=0,
         scaledown_window=SCALEDOWN, max_containers=1, volumes={"/weights": _volume("qwen38-27b"), "/images": IMAGES.read_only()})
class QwenWorker(_Base):
    NAME = "qwen38-27b"

    @modal.enter()
    def load(self):
        self._load()

    @modal.method()
    def run_chunk(self, jobs: list, blobs: dict):
        rows, dt = self._run(jobs, blobs)
        return {"rows": rows, "seconds": dt, "load_seconds": self.load_seconds,
                "container_start": self.container_start}


@app.cls(image=image, gpu=GPU, cpu=8, memory=65536, timeout=3600, startup_timeout=1800, retries=0,
         scaledown_window=SCALEDOWN, max_containers=1, volumes={"/weights": _volume("medgemma-27b"), "/images": IMAGES.read_only()})
class GemmaWorker(_Base):
    NAME = "medgemma-27b"

    @modal.enter()
    def load(self):
        self._load()

    @modal.method()
    def run_chunk(self, jobs: list, blobs: dict):
        rows, dt = self._run(jobs, blobs)
        return {"rows": rows, "seconds": dt, "load_seconds": self.load_seconds,
                "container_start": self.container_start}


WORKERS = {"qwen38-27b": QwenWorker, "medgemma-27b": GemmaWorker}


def run_jobs(worker, model, todo, out, root, chunk=48, max_seconds=0, log=print):
    """Send jobs through a live worker in chunks, appending rows (and a closing __run__ row) to out."""
    from pathlib import Path
    t0 = time.time()
    first_start, gpu_seconds, n_rows = None, 0.0, 0
    for i in range(0, len(todo), chunk):
        if max_seconds and time.time() - t0 > max_seconds:
            log("max_seconds reached; stopping")
            break
        part = todo[i:i + chunk]
        blobs = {}   # images are read from the radarena-arena-v3-images volume inside the container
        try:
            res = worker.run_chunk.remote(part, blobs)
            rows = res["rows"]
            if first_start is None:
                # a warm container (session) was started earlier: count only from this call
                first_start = max(res["container_start"] - res["load_seconds"], t0)
            gpu_seconds += res["seconds"]
        except Exception as exc:  # noqa: BLE001
            rows = [{"key": j["key"], "error": f"{type(exc).__name__}: {str(exc)[:300]}"} for j in part]
        for r in rows:
            r["model"] = model
        with open(out, "a") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")
        n_rows += len(rows)
        err = sum(1 for r in rows if r.get("error"))
        log(f"chunk {i} n={len(rows)} err={err} elapsed={time.time() - t0:.0f}s (gpu compute {gpu_seconds:.0f}s)")
        if err == len(rows):
            log("all-error chunk; stopping")
            break
    end = time.time()
    container_s = (end - first_start) if first_start else 0.0
    run = {"key": "__run__", "model": model, "n_rows": n_rows, "local_wall_s": round(end - t0, 1),
           "container_s_est": round(container_s, 1), "gpu_compute_s": round(gpu_seconds, 1),
           "usd_est": round(container_s * USD_PER_CONTAINER_SECOND, 4), "t_end": end}
    with open(out, "a") as f:
        f.write(json.dumps(run) + "\n")
    log("run " + json.dumps(run))
    return run


@app.local_entrypoint()
def main(model: str, jobs: str, out: str, chunk: int = 48, limit: int = 0, max_seconds: int = 0):
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    js = json.loads(Path(jobs).read_text())
    done = set()
    if Path(out).exists():
        for line in Path(out).read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                if not r.get("error"):
                    done.add(r.get("key"))
    todo = [j for j in js if j["key"] not in done]
    if limit:
        todo = todo[:limit]
    print(f"model {model} jobs {len(js)} cached {len(done)} todo {len(todo)}", flush=True)
    if not todo:
        return
    run = run_jobs(WORKERS[model](), model, todo, out, root, chunk, max_seconds,
                   log=lambda m: print(m, flush=True))
    # ephemeral app: + one scale-down window after the last call
    extra = SCALEDOWN * USD_PER_CONTAINER_SECOND
    with open(out, "a") as f:
        f.write(json.dumps({"key": "__run_tail__", "model": model, "usd_est": round(extra, 4)}) + "\n")


# ---------------------------------------------------------------- PSPNet CTR / lung geometry (P9 recipe), on Modal

seg_image = (modal.Image.debian_slim(python_version="3.12")
             .pip_install("torch==2.9.1", "torchvision==0.24.1", "torchxrayvision==1.3.5", "scikit-image", "pillow")
             .run_commands("python -c \"import torchxrayvision as xrv; xrv.baseline_models.chestx_det.PSPNet()\""))


@app.function(image=seg_image, gpu="L4", cpu=4, memory=16384, timeout=3600, retries=0,
              volumes={"/images": IMAGES.read_only()})
def seg_batch(jobs: list) -> list:
    """jobs: [{study_id, file}] (frontal film). Returns CTR + lung geometry per study."""
    import math as _m
    import numpy as np
    import skimage.io
    import skimage.measure
    import skimage.transform
    import torch
    import torchxrayvision as xrv
    seg = xrv.baseline_models.chestx_det.PSPNet().eval().cuda()
    T = seg.targets

    def lcc(m):
        lab = skimage.measure.label(m)
        if lab.max() == 0:
            return m
        sz = np.bincount(lab.ravel())
        sz[0] = 0
        return lab == sz.argmax()

    out = []
    for j in jobs:
        try:
            im = skimage.io.imread(f"/images/{j['file']}")
            if im.ndim == 3:
                im = im[:, :, :3].mean(2)
            im = im.astype(np.uint8)
            h, w = im.shape
            s = max(h, w)
            sq = np.zeros((s, s), np.uint8)
            sq[(s - h) // 2:(s - h) // 2 + h, (s - w) // 2:(s - w) // 2 + w] = im
            x = xrv.datasets.normalize(sq.astype(np.float32), 255)
            x = skimage.transform.resize(x, (512, 512), preserve_range=True, anti_aliasing=True).astype(np.float32)
            with torch.no_grad():
                y = torch.sigmoid(seg(torch.from_numpy(x)[None, None].cuda()))[0].cpu().numpy()
            mk = {t: lcc(y[i] > 0.5) for i, t in enumerate(T)}
            H, LL, RL = mk["Heart"], mk["Left Lung"], mk["Right Lung"]
            r = {"study_id": j["study_id"], "seg_ok": bool(H.sum() > 500 and LL.sum() > 1000 and RL.sum() > 1000),
                 "seg_where": "modal-L4"}
            if r["seg_ok"]:
                hx = np.where(H.any(0))[0]
                lx = np.where((LL | RL).any(0))[0]
                r["ctr"] = float((hx.max() - hx.min() + 1) / (lx.max() - lx.min() + 1))
                r["lung_area_log_L_over_R"] = float(_m.log(LL.sum() / RL.sum()))
                r["lung_bottom_L_minus_R"] = float((np.where(LL.any(1))[0].max() - np.where(RL.any(1))[0].max()) / 512)
        except Exception as exc:  # noqa: BLE001
            r = {"study_id": j["study_id"], "seg_ok": False, "error": f"{type(exc).__name__}: {str(exc)[:200]}"}
        out.append(r)
    return out


@app.local_entrypoint()
def seg_main(jobs: str, out: str, chunk: int = 200):
    from pathlib import Path
    js = json.loads(Path(jobs).read_text())
    parts = [js[i:i + chunk] for i in range(0, len(js), chunk)]
    t0 = time.time()
    with open(out, "a") as f:
        for rows in seg_batch.map(parts):
            for r in rows:
                f.write(json.dumps(r) + "\n")
            print("seg rows", len(rows), round(time.time() - t0), flush=True)


# ---------------------------------------------------------------- aggregator training + bootstrap, on Modal CPU

from pathlib import Path as _P  # noqa: E402

agg_image = (modal.Image.debian_slim(python_version="3.12").pip_install("numpy==2.2.6")
             .add_local_file(str(_P(__file__).resolve().parents[1] / "src/radarena/arena_v3/aggregator.py"),
                             "/root/arena_v3_aggregator.py"))


@app.function(image=agg_image, cpu=4, memory=8192, timeout=1800, retries=0)
def aggregate(payload: dict) -> dict:
    import sys
    sys.path.insert(0, "/root")
    import arena_v3_aggregator as A
    return A.fit_and_evaluate(**payload)
