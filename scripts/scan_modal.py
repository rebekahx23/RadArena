"""Sentence scan on Modal (real task, no training): image-attributable log-probability of every report sentence.

For each case (report + its own study's images; built by scripts/scan_build_items.py) and each model (base, W3 m2,
laterality adapters), computes for every sentence and every rule-based contrast variant:
  lp_true  = log P(sentence tokens | system, true images, instruction)
  lp_blank = log P(sentence tokens | system, gray images of the same size, instruction)
Sentences are scored independently. The image prefix is encoded once per (case, condition) and its KV cache is
re-used for all sentences of that report (checked against full forward passes in the job, see `check`).

Usage (repo root, under caffeinate -i; stop the app afterwards):
  uv run --with modal==1.7.0 modal run scripts/scan_modal.py::prep          # upload cases, resize missing images (CPU)
  uv run --with modal==1.7.0 modal run --detach scripts/scan_modal.py::scan --models base,m2 --tag main
  uv run --with modal==1.7.0 modal run scripts/scan_modal.py::analyze --tags main
Prompts, images and the HF token are never logged.
"""
import json
import os
import time
from pathlib import Path

import modal

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "runs/sentence-scan-2026-12-06"
REPO, REV = "Qwen/Qwen3-VL-8B-Instruct", "0c351dd01ed87e9c1b53cbc748cba10e6187ff3b"
ADAPTERS = {"base": None, "m2": "/w3out/m2/lr3e-4/epoch1",
            "lat_a": "/lat/lat_a/lr3e-4/epoch1", "lat_b": "/lat/lat_b/lr3e-4/epoch1"}

app = modal.App("radarena-scan")
w8 = modal.Volume.from_name("radarena-w3-qwen3vl8b-weights")
w3data = modal.Volume.from_name("radarena-w3-lora-data")
w3out = modal.Volume.from_name("radarena-w3-lora-out")
raw = modal.Volume.from_name("radarena-r5v2-images")
sdata = modal.Volume.from_name("radarena-scan-data", create_if_missing=True)
sout = modal.Volume.from_name("radarena-scan-out", create_if_missing=True)
latout = modal.Volume.from_name("radarena-lat-out", create_if_missing=True)
ENV = {"HF_HOME": "/weights", "HF_HUB_DISABLE_TELEMETRY": "1", "DO_NOT_TRACK": "1", "TOKENIZERS_PARALLELISM": "false",
       "HF_HUB_OFFLINE": "1"}
image8 = (modal.Image.debian_slim(python_version="3.12")
          .pip_install("torch==2.8.0", "torchvision==0.23.0", "transformers==4.57.3", "peft==0.17.1", "accelerate==1.10.1",
                       "pillow", "huggingface-hub==0.36.2", "numpy")
          .env(ENV))
cpu_img = modal.Image.debian_slim(python_version="3.12").pip_install("pillow", "numpy")

SYS = ("You are an expert chest radiologist. Standard radiographic display: the patient's right side appears on the "
       "viewer's left.")
INSTR = ("Frontal and lateral chest radiograph. Write one sentence of the radiology report (Findings or Impression) "
         "for these images.")


@app.function(image=cpu_img, cpu=4, memory=8192, timeout=1800,
              volumes={"/raw": raw.read_only(), "/data": w3data.read_only(), "/sdata": sdata})
def prep_remote(cases_text: str):
    from PIL import Image
    Path("/sdata/img").mkdir(parents=True, exist_ok=True)
    Path("/sdata/scan_cases.jsonl").write_text(cases_text)
    made, have = [], 0
    for line in cases_text.splitlines():
        c = json.loads(line)
        for i, name in enumerate(c["images"]):
            if os.path.exists(f"/data/img/{name}") or os.path.exists(f"/sdata/img/{name}"):
                have += 1
                continue
            L = 1024 if i == 0 else 768
            im = Image.open(f"/raw/images/{c['image_src'][i]}").convert("L")
            w, h = im.size
            s = L / max(w, h)
            nw, nh = max(32, round(w * s / 32) * 32), max(32, round(h * s / 32) * 32)
            im.resize((nw, nh), Image.LANCZOS).save(f"/sdata/img/{name}", optimize=True)
            made.append(name)
    sdata.commit()
    return {"present": have, "resized": len(made)}


@app.local_entrypoint()
def prep():
    print(prep_remote.remote((RUN / "scan_cases.jsonl").read_text()))


def _img_path(name):
    return f"/data/img/{name}" if os.path.exists(f"/data/img/{name}") else f"/sdata/img/{name}"


def _rope_holder(model):
    for m in model.modules():
        if hasattr(m, "rope_deltas") and hasattr(m, "get_rope_index"):
            return m
    raise RuntimeError("no rope holder")


def _prefix(proc, model, imgs):
    import torch
    msgs = [{"role": "system", "content": [{"type": "text", "text": SYS}]},
            {"role": "user", "content": [{"type": "image"}, {"type": "image"}, {"type": "text", "text": INSTR}]}]
    text = proc.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    enc = proc(text=[text], images=imgs, return_tensors="pt")
    enc = {k: v.to("cuda") for k, v in enc.items()}
    with torch.no_grad():
        out = model(**enc, use_cache=True)
    pkv = out.past_key_values
    kv = pkv.to_legacy_cache() if hasattr(pkv, "to_legacy_cache") else tuple(zip(pkv.key_cache, pkv.value_cache))
    rd = _rope_holder(model).rope_deltas.clone()
    return {"kv": kv, "P": int(enc["input_ids"].shape[1]), "last": torch.log_softmax(out.logits[0, -1].float(), -1),
            "rope_deltas": rd, "enc": enc, "text": text}


def _suffix_lp(proc, model, pre, bodies, bs=32):
    """Sum log-prob and token count of each body continuing the cached prefix."""
    import torch
    from transformers import DynamicCache
    tok = proc.tokenizer
    holder = _rope_holder(model)
    res = []
    for s0 in range(0, len(bodies), bs):
        chunk = bodies[s0:s0 + bs]
        ids = [tok(b, add_special_tokens=False)["input_ids"] for b in chunk]
        B, L, P = len(ids), max(len(x) for x in ids), pre["P"]
        inp = torch.full((B, L), tok.pad_token_id, dtype=torch.long)
        msk = torch.zeros((B, L), dtype=torch.long)
        for j, x in enumerate(ids):
            inp[j, :len(x)] = torch.tensor(x)
            msk[j, :len(x)] = 1
        cache = DynamicCache.from_legacy_cache(tuple((k.expand(B, -1, -1, -1).contiguous(),
                                                      v.expand(B, -1, -1, -1).contiguous()) for k, v in pre["kv"]))
        holder.rope_deltas = pre["rope_deltas"]
        attn = torch.cat([torch.ones((B, P), dtype=torch.long), msk], 1).to("cuda")
        with torch.no_grad():
            out = model(input_ids=inp.to("cuda"), attention_mask=attn, past_key_values=cache,
                        cache_position=torch.arange(P, P + L, device="cuda"), use_cache=True)
        lsm = torch.log_softmax(out.logits.float(), -1)
        for j, x in enumerate(ids):
            lp = float(pre["last"][x[0]])
            for i in range(1, len(x)):
                lp += float(lsm[j, i - 1, x[i]])
            res.append((round(lp, 4), len(x)))
        del cache, out, lsm
    return res


def _full_lp(proc, model, pre, body, imgs):
    """Reference: one uncached forward pass over prefix + body."""
    import torch
    tok = proc.tokenizer
    enc = proc(text=[pre["text"] + body], images=imgs, return_tensors="pt")
    enc = {k: v.to("cuda") for k, v in enc.items()}
    x = tok(body, add_special_tokens=False)["input_ids"]
    with torch.no_grad():
        out = model(**enc)
    lsm = torch.log_softmax(out.logits[0].float(), -1)
    n = enc["input_ids"].shape[1]
    got = enc["input_ids"][0, n - len(x):].tolist()
    assert got == x, "suffix tokenisation differs from the joint tokenisation"
    return float(sum(lsm[n - len(x) - 1 + i, x[i]] for i in range(len(x))))


@app.function(image=image8, gpu="L40S", cpu=8, memory=49152, timeout=3 * 3600, retries=0,
              volumes={"/weights": w8.read_only(), "/data": w3data.read_only(), "/w3out": w3out.read_only(),
                       "/sdata": sdata.read_only(), "/sout": sout, "/lat": latout.read_only()})
def scan_remote(models: list, tag: str, limit: int = 0, check: int = 6, sets: str = ""):
    import glob

    import torch
    from PIL import Image
    from transformers import AutoModelForImageTextToText, AutoProcessor
    t0 = time.monotonic()
    snap = [s for s in glob.glob(f"/weights/hub/models--{REPO.replace('/', '--')}/snapshots/*") if s.endswith(REV)][0]
    proc = AutoProcessor.from_pretrained(snap)
    base = AutoModelForImageTextToText.from_pretrained(snap, dtype=torch.bfloat16, device_map="cuda",
                                                       attn_implementation="sdpa")
    base.eval()
    cases = [json.loads(x) for x in Path("/sdata/scan_cases.jsonl").read_text().splitlines() if x.strip()]
    if sets:
        cases = [c for c in cases if c["set"] in sets.split(",")]
    if limit:
        cases = [c for c in cases if c["set"] == "dev"][:limit] + [c for c in cases if c["set"] == "ev4"][:limit]
    od = Path(f"/sout/{tag}")
    od.mkdir(parents=True, exist_ok=True)
    summ = {"tag": tag, "models": models, "n_cases": len(cases), "load_s": round(time.monotonic() - t0, 1), "check": {}}
    for mk in models:
        model = base
        if ADAPTERS[mk]:
            from peft import PeftModel
            model = PeftModel.from_pretrained(base, ADAPTERS[mk])
            model.eval()
        rows, diffs, t1 = [], [], time.monotonic()
        for ci, c in enumerate(cases):
            imgs = [Image.open(_img_path(n)).convert("RGB") for n in c["images"]]
            blank = [Image.new("RGB", im.size, (128, 128, 128)) for im in imgs]
            bodies, keys = [], []
            for s in c["sentences"]:
                bodies.append(s["body"])
                keys.append((s["id"], -1))
                for vi, v in enumerate(s["variants"]):
                    bodies.append(v["body"])
                    keys.append((s["id"], vi))
            out = {}
            for cond, im in (("true", imgs), ("blank", blank)):
                pre = _prefix(proc, model, im)
                out[cond] = _suffix_lp(proc, model, pre, bodies)
                if ci < check and cond == "true":
                    for b, (lp, _) in list(zip(bodies, out[cond]))[:3]:
                        diffs.append(abs(_full_lp(proc, model, pre, b, im) - lp))
                del pre
            rows.append({"case_id": c["case_id"], "set": c["set"], "model": mk,
                         "lp": [[k[0], k[1], out["true"][i][0], out["blank"][i][0], out["true"][i][1]]
                                for i, k in enumerate(keys)]})
            if (ci + 1) % 25 == 0:
                print(f"{mk} {ci + 1}/{len(cases)} {time.monotonic() - t1:.0f}s", flush=True)
        (od / f"scan_{mk}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
        summ["check"][mk] = {"n": len(diffs), "max_abs_diff_nats": round(max(diffs), 4) if diffs else None}
        summ[f"seconds_{mk}"] = round(time.monotonic() - t1, 1)
        print(mk, "done", summ["check"][mk], summ[f"seconds_{mk}"], flush=True)
        sout.commit()
        if ADAPTERS[mk]:
            base = model.unload()
    summ["seconds"] = round(time.monotonic() - t0, 1)
    (od / "info.json").write_text(json.dumps(summ))
    sout.commit()
    return summ


@app.local_entrypoint()
def scan(models: str = "base,m2", tag: str = "main", limit: int = 0, sets: str = ""):
    print(scan_remote.remote(models.split(","), tag, limit, 6, sets))


ana_img = cpu_img.add_local_file(str(ROOT / "scripts/scan_analyze.py"), "/root/scan_analyze.py")


@app.function(image=ana_img, cpu=8, memory=8192, timeout=3600, volumes={"/sdata": sdata.read_only(), "/sout": sout})
def analyze_remote(tags: list):
    import subprocess
    import sys
    files = [f for t in tags for f in sorted(glob_files(f"/sout/{t}"))]
    p = subprocess.run([sys.executable, "/root/scan_analyze.py", "/sdata/scan_cases.jsonl", "/sout/analysis.json", *files],
                       capture_output=True, text=True)
    sout.commit()
    return {"rc": p.returncode, "stdout": p.stdout[-30000:], "stderr": p.stderr[-4000:],
            "json": Path("/sout/analysis.json").read_text() if p.returncode == 0 else None}


def glob_files(d):
    return [str(p) for p in Path(d).glob("scan_*.jsonl")]


@app.local_entrypoint()
def analyze(tags: str = "main"):
    r = analyze_remote.remote(tags.split(","))
    print(r["stdout"])
    if r["rc"]:
        print(r["stderr"])
    else:
        (RUN / "analysis.json").write_text(r["json"])
