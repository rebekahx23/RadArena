"""P13 worker: Qwen/Qwen3.8-27B (hybrid thinking toggle) on one H100 with vLLM. Ephemeral app; stops on exit.

Weights: read-only mount of the existing volume radarena-bakeoff-qwen38-27b-weights (pinned snapshot 37561816...);
this app never writes to it. Thinking is switched only through chat_template_kwargs enable_thinking; everything
else (images, prompt, sampling, max_tokens) is identical across modes.

  uv run --frozen --with modal==1.7.0 modal run p13_modal.py --jobs JOBS.json --out ROWS.jsonl [--chunk 96]
"""
import json
import os
import time

import modal

MODEL_ID = "Qwen/Qwen3.8-27B"
REV = "37561816e66b5b9153b1b64c10968c18c1e6f4a0"
SNAP = f"/weights/hub/models--Qwen--Qwen3.8-27B/snapshots/{REV}"
app = modal.App("radarena-p13-thinking-qwen38")
weights = modal.Volume.from_name("radarena-bakeoff-qwen38-27b-weights").read_only()
image = (modal.Image.debian_slim(python_version="3.12")
         .pip_install("vllm==0.34.0", "pillow")
         .env({"HF_HUB_OFFLINE": "1", "VLLM_NO_USAGE_STATS": "1", "DO_NOT_TRACK": "1",
               "HF_HUB_DISABLE_TELEMETRY": "1"}))


@app.cls(image=image, gpu="H100", cpu=8, memory=65536, timeout=3600, startup_timeout=1800, retries=0,
         scaledown_window=60, max_containers=1, volumes={"/weights": weights})
class Worker:
    @modal.enter()
    def load(self):
        from vllm import LLM
        t0 = time.monotonic()
        self.llm = LLM(model=SNAP, tokenizer=SNAP, dtype="bfloat16", max_model_len=16384,
                       limit_mm_per_prompt={"image": 2, "video": 0}, gpu_memory_utilization=0.90, seed=0,
                       max_num_seqs=128, enable_prefix_caching=True)
        self.tok = self.llm.get_tokenizer()
        self.think_end = self.tok.convert_tokens_to_ids("</think>")
        self.image_pad = self.tok.convert_tokens_to_ids("<|image_pad|>")
        self.load_seconds = time.monotonic() - t0
        self.t_start = time.time()
        print(f"p13 load_done {self.load_seconds:.0f}s think_end={self.think_end}", flush=True)

    @modal.method()
    def info(self):
        import vllm
        from transformers import AutoProcessor
        p = AutoProcessor.from_pretrained(SNAP)
        ip = p.image_processor
        return {"model": MODEL_ID, "revision": REV, "vllm": vllm.__version__, "gpu": "H100",
                "load_seconds": round(self.load_seconds, 1), "processor_size": dict(ip.size),
                "patch_size": ip.patch_size, "merge_size": ip.merge_size, "think_end_id": self.think_end,
                "container_start": self.t_start}

    @modal.method()
    def run_chunk(self, jobs: list, blobs: dict):
        import base64
        import hashlib
        from vllm import SamplingParams
        think = jobs[0]["think"]
        assert all(j["think"] == think for j in jobs)
        convs, sps = [], []
        for j in jobs:
            content = []
            for p in j["images"]:
                content.append({"type": "image_url", "image_url": {
                    "url": "data:image/png;base64," + base64.b64encode(blobs[p]).decode()}})
            content.append({"type": "text", "text": j["prompt"]})
            convs.append([{"role": "user", "content": content}])
            sps.append(SamplingParams(temperature=j["temperature"], top_p=0.95, top_k=20, max_tokens=j["max_tokens"],
                                      seed=j["seed"]))
        t0 = time.monotonic()
        outs = self.llm.chat(convs, sps, use_tqdm=False,
                             chat_template_kwargs={"enable_thinking": bool(think), "preserve_thinking": False})
        dt = time.monotonic() - t0
        rows = []
        for j, o in zip(jobs, outs):
            c = o.outputs[0]
            ids = list(c.token_ids)
            pids = list(o.prompt_token_ids or [])
            if self.think_end in ids:
                k = ids.index(self.think_end)
                thinking = self.tok.decode(ids[:k], skip_special_tokens=True)
                answer = self.tok.decode(ids[k + 1:], skip_special_tokens=True)
                n_think, closed = k, True
            else:
                thinking, answer = (self.tok.decode(ids, skip_special_tokens=True), "") if think else ("", c.text)
                n_think, closed = (len(ids) if think else 0), not think
            rows.append({"key": j["key"], "think": think, "answer": answer, "thinking": thinking,
                         "think_tokens": n_think, "think_closed": closed, "output_tokens": len(ids),
                         "input_tokens": len(pids), "image_tokens": sum(1 for t in pids if t == self.image_pad),
                         "finish_reason": c.finish_reason, "truncated": c.finish_reason == "length",
                         "received_sha256": [hashlib.sha256(blobs[p]).hexdigest()[:16] for p in j["images"]],
                         "chunk_seconds": round(dt, 1), "chunk_n": len(jobs)})
        return {"rows": rows, "seconds": dt}


@app.local_entrypoint()
def main(jobs: str, out: str, chunk: int = 96, limit: int = 0, then_dtj: str = "", max_seconds: int = 0):
    from pathlib import Path
    root = Path(__file__).resolve().parents[3]
    t0 = time.time()
    js = json.loads(Path(jobs).read_text())
    done = set()
    if Path(out).exists():
        done = {json.loads(x).get("key") for x in Path(out).read_text().splitlines() if x.strip()
                and not json.loads(x).get("error")}
    todo = [j for j in js if j["key"] not in done]
    if limit:
        todo = todo[:limit]
    print(f"jobs {len(js)} done {len(done)} todo {len(todo)}", flush=True)
    if not todo:
        return
    w = Worker()
    if "__processor__" not in done:
        info = w.info.remote()
        info["key"] = "__processor__"
        info["local_start"] = t0
        with open(out, "a") as f:
            f.write(json.dumps(info) + "\n")
        print("processor", json.dumps(info), flush=True)
    def stage(todo):
        groups = [[j for j in todo if j["think"] == t] for t in (False, True)]
        for g in groups:
            for i in range(0, len(g), chunk):
                if max_seconds and time.time() - t0 > max_seconds:
                    print("max_seconds reached; stopping", flush=True)
                    return False
                if not run_part(g[i:i + chunk], i):
                    return False
        return True

    def run_part(part, i):
        paths = sorted({p for j in part for p in j["images"]})
        blobs = {p: (root / p).read_bytes() for p in paths}
        try:
            res = w.run_chunk.remote(part, blobs)
            rows = res["rows"]
        except Exception as exc:  # noqa: BLE001
            rows = [{"key": j["key"], "error": f"{type(exc).__name__}: {str(exc)[:300]}"} for j in part]
        with open(out, "a") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")
        ntr = sum(1 for r in rows if r.get("truncated"))
        err = sum(1 for r in rows if r.get("error"))
        print(f"think={part[0]['think']} arm={part[0]['arm']} chunk {i} n={len(rows)} trunc={ntr} err={err} "
              f"elapsed={time.time() - t0:.0f}s", flush=True)
        if err == len(rows):
            print("all-error chunk; stopping", flush=True)
            return False
        return True

    ok = stage(todo)
    if ok and then_dtj:
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from build_jobs import load_items, phase_dtj
        rows = [json.loads(l) for p in then_dtj.split(",") + [out] for l in Path(p).read_text().splitlines() if l.strip()]
        rows = [r for r in rows if not r.get("error")]
        done2 = {r["key"] for r in rows}
        dj = [j for j in phase_dtj(load_items(), rows) if j["key"] not in done2]
        dj.sort(key=lambda j: (j["think"], j["item_id"]))
        print(f"dtj stage: {len(dj)} jobs", flush=True)
        ok = stage(dj)
    with open(out, "a") as f:
        f.write(json.dumps({"key": "__end__", "local_end": time.time(), "local_start": t0}) + "\n")
    print("done wall", round(time.time() - t0, 1), flush=True)
    return
    for g in []:
        for i in range(0, len(g), chunk):
            part = g[i:i + chunk]
            paths = sorted({p for j in part for p in j["images"]})
            blobs = {p: (root / p).read_bytes() for p in paths}
            try:
                res = w.run_chunk.remote(part, blobs)
                rows = res["rows"]
            except Exception as exc:  # noqa: BLE001
                rows = [{"key": j["key"], "error": f"{type(exc).__name__}: {str(exc)[:300]}"} for j in part]
            with open(out, "a") as f:
                for r in rows:
                    f.write(json.dumps(r) + "\n")
            ntr = sum(1 for r in rows if r.get("truncated"))
            err = sum(1 for r in rows if r.get("error"))
            print(f"think={part[0]['think']} chunk {i} n={len(rows)} trunc={ntr} err={err} "
                  f"elapsed={time.time() - t0:.0f}s", flush=True)
            if err == len(rows):
                print("all-error chunk; stopping", flush=True)
                return
    with open(out, "a") as f:
        f.write(json.dumps({"key": "__end__", "local_end": time.time(), "local_start": t0}) + "\n")
    print("done wall", round(time.time() - t0, 1), flush=True)
