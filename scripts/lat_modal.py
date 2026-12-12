"""Laterality fix (Experiment 1, copy of scripts/lora_modal.py with flip-and-swap items and an optional
vision-merger LoRA arm). Original W3 docstring follows.

W3 LoRA Blue on Modal: train a language-side LoRA (vision tower frozen) on the A/B contrastive check and
report-blind questions, and score items by answer-letter probabilities (one forward pass per item, no sampling).

Data: runs/lora-blue-2026-12-06/ (built by scripts/lora_build_data.py), uploaded to volume radarena-w3-lora-data.
Outputs (adapters, eval rows, train logs) go to volume radarena-w3-lora-out and are pulled back locally.

Usage (always under caffeinate -i; stop the app afterwards and check `modal app list`):
  uv run --with modal==1.7.0 modal run scripts/lora_modal.py::upload
  uv run --with modal==1.7.0 modal run scripts/lora_modal.py::download_weights --model qwen3vl8b
  uv run --with modal==1.7.0 modal run --detach scripts/lora_modal.py::job --spec configs/lora_blue_<x>.json
A spec is a JSON list of steps: {"op": "eval", ...} or {"op": "train", ...}; see run_spec().
Prompts, images and the HF token are never logged.
"""
import json
import math
import os
import random
import time
from pathlib import Path

import modal

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "runs/lora-blue-2026-12-06"

MODELS = {
    "qwen3vl8b": {"repo": "Qwen/Qwen3-VL-8B-Instruct", "revision": "0c351dd01ed87e9c1b53cbc748cba10e6187ff3b",
                  "volume": "radarena-w3-qwen3vl8b-weights", "gpu": "A100-80GB",
                  "usd_per_s": 0.000694 + 8 * 0.0000131 + 64 * 0.00000222, "tf": "4.57.3"},
    "qwen38_27b": {"repo": "Qwen/Qwen3.8-27B", "revision": "37561816e66b5b9153b1b64c10968c18c1e6f4a0",
                   "volume": "radarena-bakeoff-qwen38-27b-weights", "gpu": "H100",
                   "usd_per_s": 0.001097 + 8 * 0.0000131 + 64 * 0.00000222, "tf": "5"},
}

app = modal.App("radarena-lat")
data_vol = modal.Volume.from_name("radarena-w3-lora-data")  # read only (W3 images + items)
ldata_vol = modal.Volume.from_name("radarena-lat-data", create_if_missing=True)
out_vol = modal.Volume.from_name("radarena-lat-out", create_if_missing=True)
w8 = modal.Volume.from_name("radarena-w3-qwen3vl8b-weights")
ENV = {"HF_HOME": "/weights", "HF_HUB_DISABLE_TELEMETRY": "1", "DO_NOT_TRACK": "1", "TOKENIZERS_PARALLELISM": "false"}
image8 = (modal.Image.debian_slim(python_version="3.12")
          .pip_install("torch==2.8.0", "torchvision==0.23.0", "transformers==4.57.3", "peft==0.17.1", "accelerate==1.10.1",
                       "pillow", "huggingface-hub==0.36.2", "numpy")
          .env(ENV))

SYS = ("You are an expert chest radiologist. Standard radiographic display: the patient's right side appears on the "
       "viewer's left.")
BLIND_Q = {
    "effusion": ("Is there a pleural effusion on these images?", ["no pleural effusion", "left pleural effusion",
                                                                 "right pleural effusion", "bilateral pleural effusions"],
                 ["none", "left", "right", "bilateral"]),
    "opacity": ("Is there a focal lung opacity (consolidation, airspace disease, infiltrate or atelectasis)?",
                ["no focal opacity", "focal opacity in the left lung", "focal opacity in the right lung"],
                ["none", "left", "right"]),
    "cardiomegaly": ("Is the heart enlarged (cardiomegaly)?", ["no, the heart size is normal", "yes, the heart is enlarged"],
                     ["no", "yes"]),
    "pneumothorax": ("Is there a pneumothorax?", ["no pneumothorax", "yes, there is a pneumothorax"], ["no", "yes"]),
}
LETTERS = "ABCD"
MIRROR_FLIP = {"left": "right", "right": "left"}
SIDE_SWAP_FAMS = {"effusion_side", "finding_side", "device_side"}
CONTROL_CONDS = {"text", "blank", "mirror"}


def build_prompt(it, condition):
    """Return (text, option_values, gold_value) for one item under an image condition.
    Conditions: true (item's own image_study), text (no image), blank (gray images), mirror (flipped images)."""
    if it["task"] == "ab":
        a, b = (it["edited"], it["original"]) if it.get("swap") else (it["original"], it["edited"])
        vals = ["edited", "original", "neither"] if it.get("swap") else ["original", "edited", "neither"]
        view = "these images" if condition != "text" else "this study (the images are not shown)"
        txt = (f"Two versions of a report excerpt for a frontal and lateral chest radiograph differ. Which version matches "
               f"{view}?\nA: {a}\nB: {b}\nC: neither version matches these images\nAnswer with one letter: A, B or C.")
        gold = it["answer"]
        if condition == "blank":
            gold = "neither"
        if condition == "mirror":  # left/right swapped by the flip: a side-swap edit now matches; others unchanged
            gold = "edited" if it["family"] in SIDE_SWAP_FAMS else "original"
        return txt, vals, gold
    q, opts, vals = BLIND_Q[it["question"]]
    view = "" if condition != "text" else " (The images are not shown.)"
    txt = f"Frontal and lateral chest radiograph.{view} {q}\n" + "\n".join(f"{LETTERS[i]}: {o}" for i, o in enumerate(opts)) + \
        f"\nAnswer with one letter: {', '.join(LETTERS[:len(opts)])}."
    gold = it["answer"]
    if condition == "mirror":
        gold = MIRROR_FLIP.get(gold, gold) if it["question"] in ("effusion", "opacity") else gold
    if condition == "blank":
        gold = None
    return txt, vals, gold


def gpu_cls(model_key):
    m = MODELS[model_key]
    return m


@app.function(image=image8, cpu=4, memory=16384, timeout=3600, volumes={"/weights": w8.read_only()},
              secrets=[modal.Secret.from_name("huggingface-secret")])
def download_8b():
    from huggingface_hub import HfApi, snapshot_download
    repo = MODELS["qwen3vl8b"]["repo"]
    rev = HfApi().model_info(repo).sha
    p = snapshot_download(repo, revision=rev)
    w8.commit()
    return {"repo": repo, "revision": rev, "path": p, "files": sorted(os.listdir(p))}


@app.function(image=modal.Image.debian_slim(python_version="3.12"), volumes={"/data": data_vol}, timeout=600)
def list_data():
    return sorted(os.listdir("/data/img")) if os.path.exists("/data/img") else []


def _load(model_key, adapter=None, train=False):
    import glob

    import torch
    from transformers import AutoModelForImageTextToText, AutoProcessor
    m = MODELS[model_key]
    snap = sorted(glob.glob(f"/weights/hub/models--{m['repo'].replace('/', '--')}/snapshots/*"))
    path = [s for s in snap if m.get("revision") is None or s.endswith(m["revision"])][0]
    proc = AutoProcessor.from_pretrained(path)
    model = AutoModelForImageTextToText.from_pretrained(path, dtype=torch.bfloat16, device_map="cuda",
                                                        attn_implementation="sdpa")
    if adapter:
        from peft import PeftModel
        model = PeftModel.from_pretrained(model, adapter, is_trainable=train)
    return proc, model, path


def _prep(proc, it, condition, answer_letter=None):
    from PIL import Image, ImageOps
    text, vals, gold = build_prompt(it, condition)
    content = []
    imgs = []
    if condition != "text":
        for name in it["images"]:
            im = Image.open(f"/data/img/{name}").convert("RGB")
            if condition == "blank":
                im = Image.new("RGB", im.size, (128, 128, 128))
            elif condition == "mirror":
                im = ImageOps.mirror(im)
            if it.get("flip"):  # flip-and-swap training copy (text already side-swapped)
                im = ImageOps.mirror(im)
            imgs.append(im)
            content.append({"type": "image"})
    content.append({"type": "text", "text": text})
    msgs = [{"role": "system", "content": [{"type": "text", "text": SYS}]}, {"role": "user", "content": content}]
    prompt = proc.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    if answer_letter is not None:
        prompt = prompt + answer_letter + "<|im_end|>"
    return prompt, imgs, vals, gold


def _batch(proc, preps):
    """Right-padded batch; returns (enc, lengths)."""
    proc.tokenizer.padding_side = "right"
    texts = [p[0] for p in preps]
    imgs = [im for p in preps for im in p[1]]
    enc = proc(text=texts, images=imgs or None, return_tensors="pt", padding=True)
    lens = enc["attention_mask"].sum(1).tolist()
    return enc, [int(x) for x in lens]


def _encode(proc, it, condition, answer_letter=None):
    p = _prep(proc, it, condition, answer_letter)
    enc, _ = _batch(proc, [p])
    return enc, p[2], p[3]


def _letter_ids(proc):
    tok = proc.tokenizer
    ids = [tok.convert_tokens_to_ids(c) for c in LETTERS]
    assert all(isinstance(i, int) and i >= 0 for i in ids), ids
    return ids


def _score(proc, model, items, conditions, log_every=400, bs=8):
    import torch
    lid = _letter_ids(proc)
    pad_img = proc.tokenizer.convert_tokens_to_ids("<|image_pad|>")
    jobs = []
    for it in items:
        for cond in conditions:
            if cond in CONTROL_CONDS and it["condition"] != "true":
                continue  # controls only on the item's own (true) images
            if cond == "mirror" and it["task"] == "blind" and it["question"] in ("cardiomegaly", "pneumothorax"):
                continue
            jobs.append((it, cond))
    rows = []
    model.eval()
    t0 = time.monotonic()
    for s0 in range(0, len(jobs), bs):
        chunk = jobs[s0:s0 + bs]
        preps = [_prep(proc, it, cond) for it, cond in chunk]
        enc, lens = _batch(proc, preps)
        enc = {k: v.to("cuda") for k, v in enc.items()}
        with torch.no_grad():
            out = model(**enc)
        for j, ((it, cond), p) in enumerate(zip(chunk, preps)):
            vals, gold = p[2], p[3]
            logits = out.logits[j, lens[j] - 1].float()
            k = len(vals)
            lp = torch.log_softmax(logits[lid[:k]], dim=-1).tolist()
            pred = vals[max(range(k), key=lambda i: lp[i])]
            ids = enc["input_ids"][j, :lens[j]]
            row = {"item_id": it["item_id"], "condition": cond, "family": it["family"], "task": it["task"],
                   "item_condition": it["condition"], "study_id": it["study_id"], "pair_key": it.get("pair_key"),
                   "image_study": it["image_study"], "gold": gold, "pred": pred,
                   "logp": {vals[i]: round(lp[i], 4) for i in range(k)},
                   "n_tokens": int(lens[j]), "image_tokens": int((ids == pad_img).sum())}
            if it["task"] == "ab":  # binary readout over A/B only (comparable with the 2-way R5 check)
                ia, ib = vals.index("original"), vals.index("edited")
                row["pred2"] = "original" if lp[ia] >= lp[ib] else "edited"
            rows.append(row)
        if (s0 // bs + 1) % max(1, log_every // bs) == 0:
            print(f"score n={len(rows)}/{len(jobs)} {time.monotonic() - t0:.0f}s", flush=True)
    return rows


def _read_jsonl(p):
    alt = Path("/ldata") / Path(p).name
    if str(p).startswith("/data/") and alt.exists():
        p = alt
    return [json.loads(x) for x in Path(p).read_text().splitlines() if x.strip()]


def _train(proc, model, items, cfg, out_dir, eval_fn=None):
    import torch
    from peft import LoraConfig, get_peft_model
    torch.manual_seed(cfg.get("seed", 0))
    if cfg.get("grad_ckpt", True):
        model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
        model.enable_input_require_grads()
    # language side only: every linear projection inside the language model's decoder layers
    target = r".*language_model.*\.(q_proj|k_proj|v_proj|o_proj|gate_proj|up_proj|down_proj)$"
    rank_pattern, alpha_pattern = {}, {}
    if cfg.get("arm") == "b":  # + vision merger/projector (main + deepstack) and the last few vision blocks, low rank
        vb = "|".join(str(i) for i in cfg["vision_blocks"])
        vis_merge = r".*visual\.(?:merger|deepstack_merger_list\.\d+)\.(?:linear_fc1|linear_fc2)$"
        vis_blocks = rf".*visual\.blocks\.(?:{vb})\.(?:attn\.qkv|attn\.proj|mlp\.linear_fc1|mlp\.linear_fc2)$"
        target = rf"(?:{target})|(?:{vis_merge})|(?:{vis_blocks})"
        rank_pattern = {r".*visual.*": cfg["vision_r"]}
        alpha_pattern = {r".*visual.*": cfg["vision_alpha"]}
    lcfg = LoraConfig(r=cfg["r"], lora_alpha=cfg["alpha"], lora_dropout=cfg.get("dropout", 0.05), target_modules=target,
                      rank_pattern=rank_pattern, alpha_pattern=alpha_pattern, task_type="CAUSAL_LM")
    model = get_peft_model(model, lcfg)
    n_tr = sum(p.numel() for p in model.parameters() if p.requires_grad)
    vis_tr = sum(p.numel() for n, p in model.named_parameters() if p.requires_grad and "visual" in n)
    print(f"trainable={n_tr} visual_trainable={vis_tr}", flush=True)
    vis_mods = sorted({n.split(".lora_")[0] for n, p in model.named_parameters() if p.requires_grad and "visual" in n})
    print(f"visual lora modules={len(vis_mods)} e.g. {vis_mods[:3]}", flush=True)
    assert (vis_tr > 0) if cfg.get("arm") == "b" else (vis_tr == 0)
    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=cfg["lr"], weight_decay=0.0)
    acc = cfg["grad_accum"]
    steps_total = math.ceil(len(items) * cfg["epochs"] / (acc * cfg.get("micro_bs", 1)))
    warm = max(1, int(0.05 * steps_total))
    sched = torch.optim.lr_scheduler.LambdaLR(
        opt, lambda s: min(1.0, (s + 1) / warm) * 0.5 * (1 + math.cos(math.pi * min(1.0, s / steps_total))))
    lid = _letter_ids(proc)
    log = []
    step = 0
    rng = random.Random(cfg.get("seed", 0))
    t0 = time.monotonic()
    for ep in range(cfg["epochs"]):
        order = list(items)
        rng.shuffle(order)
        model.train()
        run_loss, run_n = 0.0, 0
        mb = cfg.get("micro_bs", 1)
        batches = [order[i:i + mb] for i in range(0, len(order), mb)]
        for bi, chunk in enumerate(batches):
            preps = []
            for it in chunk:
                _, vals, gold = build_prompt(it, "true")
                preps.append(_prep(proc, it, "true", answer_letter=LETTERS[vals.index(gold)]))
            enc, lens = _batch(proc, preps)
            enc = {k: v.to("cuda") for k, v in enc.items()}
            labels = torch.full_like(enc["input_ids"], -100)
            for j, it in enumerate(chunk):
                L = lens[j]
                letter = preps[j][0][-len("<|im_end|>") - 1]
                assert int(enc["input_ids"][j, L - 2]) == lid[LETTERS.index(letter)], "answer letter is not a single token"
                labels[j, L - 2:L] = enc["input_ids"][j, L - 2:L]  # answer letter + <|im_end|>
            out = model(**enc, labels=labels)
            (out.loss / acc).backward()
            run_loss += out.loss.item()
            run_n += 1
            if (bi + 1) % acc == 0 or bi == len(batches) - 1:
                torch.nn.utils.clip_grad_norm_([p for p in model.parameters() if p.requires_grad], 1.0)
                opt.step()
                sched.step()
                opt.zero_grad(set_to_none=True)
                step += 1
                if step % 10 == 0:
                    rec = {"epoch": ep, "step": step, "loss": round(run_loss / max(run_n, 1), 4),
                           "lr": sched.get_last_lr()[0], "s": round(time.monotonic() - t0, 1)}
                    log.append(rec)
                    print(json.dumps(rec), flush=True)
                    run_loss, run_n = 0.0, 0
        ck = f"{out_dir}/epoch{ep + 1}"
        model.save_pretrained(ck)
        Path(f"{out_dir}/train_log.json").write_text(json.dumps(log))
        out_vol.commit()
        if eval_fn:
            eval_fn(model, ep + 1)
    return model, log


@app.function(image=image8, gpu="A100-80GB", cpu=8, memory=65536, timeout=6 * 3600, retries=0,
              volumes={"/weights": w8.read_only(), "/data": data_vol.read_only(), "/ldata": ldata_vol, "/out": out_vol,
                       "/w3out": modal.Volume.from_name("radarena-w3-lora-out").read_only()},
              secrets=[modal.Secret.from_name("huggingface-secret")])
def run_spec_8b(spec: dict):
    return run_spec(spec)


@app.function(image=image8, gpu="H100", cpu=8, memory=65536, timeout=6 * 3600, retries=0,
              volumes={"/weights": w8.read_only(), "/data": data_vol.read_only(), "/ldata": ldata_vol, "/out": out_vol,
                       "/w3out": modal.Volume.from_name("radarena-w3-lora-out").read_only()},
              secrets=[modal.Secret.from_name("huggingface-secret")])
def run_spec_8b_h100(spec: dict):
    return run_spec(spec)


@app.function(image=image8, gpu=["H100", "H200"], cpu=8, memory=65536, timeout=6 * 3600, retries=0,
              volumes={"/weights": w8.read_only(), "/data": data_vol.read_only(), "/ldata": ldata_vol, "/out": out_vol,
                       "/w3out": modal.Volume.from_name("radarena-w3-lora-out").read_only()},
              secrets=[modal.Secret.from_name("huggingface-secret")])
def run_spec_8b_fast(spec: dict):
    """H100, or H200 when no H100 is free (same code; H200 is faster per item)."""
    return run_spec(spec)


def run_spec(spec):
    """spec: {"model": key, "name": run name, "steps": [...]}. Steps:
      {"op": "eval", "items": "dev_select_items.jsonl", "conditions": [...], "limit": N, "adapter": null|"/out/..", "tag": ".."}
      {"op": "train", "cfg": {...}, "eval_each_epoch": {"items": .., "conditions": [..], "limit": N}}
    Each eval writes /out/<name>/eval_<tag>.jsonl; training writes /out/<name>/<train tag>/epochK adapters."""
    t_start = time.monotonic()
    name = spec["name"]
    od = Path("/out") / name
    od.mkdir(parents=True, exist_ok=True)
    proc, model, path = _load(spec["model"])
    info = {"model": spec["model"], "path": path, "load_s": round(time.monotonic() - t_start, 1)}
    ip = proc.image_processor
    for a in ("min_pixels", "max_pixels", "size", "patch_size", "merge_size", "temporal_patch_size"):
        if hasattr(ip, a):
            v = getattr(ip, a)
            info[f"processor_{a}"] = v if isinstance(v, (int, float, str, dict, list, type(None))) else str(v)
    print(json.dumps(info), flush=True)
    (od / "info.json").write_text(json.dumps(info))
    base_model = model
    for st in spec["steps"]:
        if st["op"] == "eval":
            items = _read_jsonl(f"/data/{st['items']}")[: st.get("limit")]
            if st.get("task"):  # e.g. A/B rows only (budget)
                items = [i for i in items if i["task"] == st["task"]]
            m = base_model
            if st.get("adapter"):
                from peft import PeftModel
                m = PeftModel.from_pretrained(base_model, st["adapter"])
            rows = _score(proc, m, items, st["conditions"])
            (od / f"eval_{st['tag']}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
            out_vol.commit()
            if st.get("adapter"):
                base_model = m.unload() if hasattr(m, "unload") else base_model
            print(f"eval {st['tag']} rows={len(rows)} t={time.monotonic() - t_start:.0f}s", flush=True)
        elif st["op"] == "train":
            items = _read_jsonl(f"/data/{st.get('items', 'train_items.jsonl')}")[: st.get("limit")]
            tdir = od / st["tag"]
            tdir.mkdir(parents=True, exist_ok=True)
            ee = st.get("eval_each_epoch")

            def eval_fn(m, ep, ee=ee, tag=st["tag"]):
                if not ee:
                    return
                ev_items = _read_jsonl(f"/data/{ee['items']}")[: ee.get("limit")]
                rows = _score(proc, m, ev_items, ee["conditions"])
                (od / f"eval_{tag}_epoch{ep}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
                out_vol.commit()
                print(f"eval {tag} epoch{ep} rows={len(rows)} t={time.monotonic() - t_start:.0f}s", flush=True)
            m, log = _train(proc, base_model, items, st["cfg"], str(tdir), eval_fn)
            (tdir / "cfg.json").write_text(json.dumps(st["cfg"]))
            base_model = m.unload()  # back to the clean base for any later step
            out_vol.commit()
    total = time.monotonic() - t_start
    (od / f"done_{int(time.time())}.json").write_text(json.dumps({"seconds": round(total, 1)}))
    out_vol.commit()
    return {"name": name, "seconds": round(total, 1)}


cpu_img = (modal.Image.debian_slim(python_version="3.12")
           .add_local_file(str(ROOT / "scripts/lora_analyze.py"), "/root/lora_analyze.py")
           .add_local_file(str(ROOT / "scripts/lora_select.py"), "/root/lora_select.py"))


@app.function(image=cpu_img, cpu=8, memory=8192, timeout=3600, volumes={"/out": out_vol, "/w3out": modal.Volume.from_name("radarena-w3-lora-out").read_only()})
def analyze_remote(jobs: list):
    """Run lora_analyze / lora_select in a CPU container (keeps bootstrap loops off the laptop).
    jobs: [{"kind": "analyze"|"select", "argv": [...], "out": "/out/analysis/x.json"}] (paths inside /out)."""
    import subprocess
    import sys as _s
    os.makedirs("/out/analysis", exist_ok=True)
    res = []
    for j in jobs:
        script = "/root/lora_analyze.py" if j["kind"] == "analyze" else "/root/lora_select.py"
        p = subprocess.run([_s.executable, script, *j["argv"], "--out", j["out"]], capture_output=True, text=True)
        res.append({"out": j["out"], "rc": p.returncode, "stdout": p.stdout[-20000:], "stderr": p.stderr[-3000:]})
    out_vol.commit()
    return res


@app.local_entrypoint()
def analyze(spec: str):
    jobs = json.loads(Path(spec).read_text())
    for r in analyze_remote.remote(jobs):
        print("==", r["out"], "rc", r["rc"])
        print(r["stdout"])
        if r["rc"]:
            print(r["stderr"])


@app.local_entrypoint()
def upload():
    lat = ROOT / "runs/lora-laterality-2026-12-06"
    with ldata_vol.batch_upload(force=True) as b:
        for f in lat.glob("*_items*.jsonl"):
            b.put_file(str(f), f"/{f.name}")
            print("put", f.name)


@app.local_entrypoint()
def download_weights(model: str = "qwen3vl8b"):
    assert model == "qwen3vl8b"
    r = download_8b.remote()
    print(json.dumps({k: v for k, v in r.items() if k != "files"}), len(r["files"]), "files")


@app.local_entrypoint()
def job(spec: str):
    s = json.loads(Path(spec).read_text())
    assert s["model"] == "qwen3vl8b"
    fn = {"H100": run_spec_8b_h100, "FAST": run_spec_8b_fast}.get(s.get("gpu"), run_spec_8b)
    print(fn.remote(s))


lat_cpu_img = cpu_img.add_local_file(str(ROOT / "scripts/lat_analyze.py"), "/root/lat_analyze.py")


@app.function(image=lat_cpu_img, cpu=8, memory=8192, timeout=3600,
              volumes={"/out": out_vol, "/w3out": modal.Volume.from_name("radarena-w3-lora-out").read_only()})
def lat_analyze_remote(groups: list, out: str):
    """Graded per-family analysis (scripts/lat_analyze.py) in a CPU container; groups = SET:MODEL=path[,path]."""
    import subprocess
    import sys as _s
    os.makedirs("/out/analysis", exist_ok=True)
    have = [g for g in groups if all(os.path.exists(p) for p in g.split("=", 1)[1].split(","))]
    p = subprocess.run([_s.executable, "/root/lat_analyze.py", out, *have], capture_output=True, text=True)
    out_vol.commit()
    return {"rc": p.returncode, "used": have, "stdout": p.stdout[-40000:], "stderr": p.stderr[-4000:],
            "json": Path(out).read_text() if p.returncode == 0 else None}


@app.local_entrypoint()
def latan(spec: str, save: str = ""):
    s = json.loads(Path(spec).read_text())
    r = lat_analyze_remote.remote(s["groups"], s["out"])
    print("used", len(r["used"]), "of", len(s["groups"]))
    print(r["stdout"])
    if r["rc"]:
        print(r["stderr"])
    elif save:
        Path(save).write_text(r["json"])
