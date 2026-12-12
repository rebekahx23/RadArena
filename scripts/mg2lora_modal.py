"""MedGemma 2 LoRA arm (copy of scripts/lora_modal.py adapted to gemma4; the original is unchanged).

Same task, items, prompts (SYS / build_prompt / BLIND_Q imported verbatim from scripts/lora_modal.py), LoRA rank/alpha,
loss (answer letter + end-of-turn), readout (answer-letter log-probs at the first assistant token) and selection rule
(scripts/lora_select.py) as W3. Differences forced by the model:
  - chat template: Gemma 4 turn format, thinking disabled (generation prompt ends with an empty thought channel);
    the training target is gen_prompt + letter + "<turn|>" so training and readout see the same prefix.
  - image budget: native Gemma4ImageProcessor (max_soft_tokens 1120 per image, patch 16, pooling 3) on the same
    pre-resized W3 PNGs (frontal 1024 px, lateral 768 px); actual image-token counts are logged per row.
  - LoRA targets (26B MoE): language-model self_attn q/k/v/o + the dense shared MLP gate/up/down of every layer.
    The 128 routed experts (fused 3-D parameters experts.gate_up_proj / experts.down_proj), the router, the vision
    tower and the vision embedder are frozen (asserted).
  - logits are computed only at the positions read (logits_to_keep), because the vocabulary is 262k.
Volumes: weights radarena-mg2lora-weights (own), data radarena-w3-lora-data (read-only), outputs radarena-mg2lora-out.
Usage: RADARENA_HF_SECRET=huggingface-secret uv run --with modal==1.7.0 modal run --detach scripts/mg2lora_modal.py::job --spec configs/mg2lora_<x>.json
"""
import json
import math
import os
import random
import sys
import time
from pathlib import Path

import modal

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

MODELS = {
    "mg2_26b": {"repo": "google/medgemma-2-26B-A4B-it", "revision": "7b3cfd24a9016d61812993108993b225c840f38e"},
    "mg2_e4b": {"repo": "google/medgemma-2-E4B-it", "revision": "394ee9f08c07a240872abc64a7b63e0bb8cbc13b"},
}
TARGET = r".*language_model\.layers\.\d+\.(self_attn\.(q_proj|k_proj|v_proj|o_proj)|mlp\.(gate_proj|up_proj|down_proj))$"
END = "<turn|>"
SECRET = os.environ.get("RADARENA_HF_SECRET", "huggingface-secret")

app = modal.App("radarena-mg2lora")
data_vol = modal.Volume.from_name("radarena-w3-lora-data").read_only()
out_vol = modal.Volume.from_name("radarena-mg2lora-out", create_if_missing=True)
wvol = modal.Volume.from_name("radarena-mg2lora-weights", create_if_missing=True)
ENV = {"HF_HOME": "/weights", "HF_HUB_DISABLE_TELEMETRY": "1", "DO_NOT_TRACK": "1", "TOKENIZERS_PARALLELISM": "false",
       "HF_HUB_OFFLINE": "1", "PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True"}
image = (modal.Image.debian_slim(python_version="3.12")
         .pip_install("torch==2.9.1", "torchvision==0.24.1", "transformers==5.15.0", "peft==0.21.0", "accelerate==1.12.0",
                      "pillow==12.0.0", "numpy")
         .env(ENV)
         .add_local_file(str(ROOT / "scripts/lora_modal.py"), "/root/lora_modal.py")
         .add_local_file(str(ROOT / "scripts/lora_analyze.py"), "/root/lora_analyze.py")
         .add_local_file(str(ROOT / "scripts/lora_select.py"), "/root/lora_select.py"))

LETTERS = "ABCD"
CONTROL_CONDS = {"text", "blank", "mirror"}


def _bp():
    sys.path.insert(0, "/root")
    import lora_modal  # prompts are W3's, verbatim
    return lora_modal


def _load(model_key):
    import glob

    import torch
    from transformers import AutoModelForMultimodalLM, AutoProcessor
    m = MODELS[model_key]
    path = glob.glob(f"/weights/hub/models--{m['repo'].replace('/', '--')}/snapshots/{m['revision']}")[0]
    proc = AutoProcessor.from_pretrained(path)
    model = AutoModelForMultimodalLM.from_pretrained(path, dtype=torch.bfloat16, device_map={"": "cuda:0"},
                                                     attn_implementation="sdpa")
    return proc, model, path


def _prep(proc, it, condition, answer_letter=None):
    from PIL import Image, ImageOps
    lm = _bp()
    text, vals, gold = lm.build_prompt(it, condition)
    content, imgs = [], []
    if condition != "text":
        for name in it["images"]:
            im = Image.open(f"/data/img/{name}").convert("RGB")
            if condition == "blank":
                im = Image.new("RGB", im.size, (128, 128, 128))
            elif condition == "mirror":
                im = ImageOps.mirror(im)
            imgs.append(im)
            content.append({"type": "image"})
    content.append({"type": "text", "text": text})
    msgs = [{"role": "system", "content": [{"type": "text", "text": lm.SYS}]}, {"role": "user", "content": content}]
    prompt = proc.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False)
    if answer_letter is not None:
        prompt = prompt + answer_letter + END
    return prompt, imgs, vals, gold


def _batch(proc, preps):
    proc.tokenizer.padding_side = "right"
    texts = [p[0] for p in preps]
    has = [bool(p[1]) for p in preps]
    assert all(has) or not any(has), "mixed text/image batch"
    kw = {"images": [p[1] for p in preps]} if all(has) else {}
    enc = proc(text=texts, return_tensors="pt", padding=True, add_special_tokens=False, **kw)
    lens = [int(x) for x in enc["attention_mask"].sum(1).tolist()]
    return enc, lens


def _letter_ids(proc):
    tok = proc.tokenizer
    ids = [tok.convert_tokens_to_ids(c) for c in LETTERS]
    assert all(isinstance(i, int) and i >= 0 for i in ids), ids
    return ids


def _logits_at(model, enc, positions):
    """Return logits [B, len(positions), V] for the given absolute positions (shared across the batch)."""
    import torch
    idx = torch.tensor(positions, device="cuda")
    out = model(**enc, logits_to_keep=idx)
    return out.logits


def _jobs(items, conditions):
    jobs = []
    for cond in conditions:  # condition-major so a batch never mixes text-only and image rows
        for it in items:
            if cond in CONTROL_CONDS and it["condition"] != "true":
                continue
            if cond == "mirror" and it["task"] == "blind" and it["question"] in ("cardiomegaly", "pneumothorax"):
                continue
            jobs.append((it, cond))
    return jobs


def _score(proc, model, items, conditions, log_every=400, bs=8):
    import torch
    lid = _letter_ids(proc)
    img_id = getattr(proc, "image_token_id", None)
    jobs = _jobs(items, conditions)
    rows = []
    model.eval()
    t0 = time.monotonic()
    s0 = 0
    while s0 < len(jobs):
        chunk = jobs[s0:s0 + bs]
        if any(c == "text" for _, c in chunk) and not all(c == "text" for _, c in chunk):
            k = next(i for i, (_, c) in enumerate(chunk) if (c == "text") != (chunk[0][1] == "text"))
            chunk = chunk[:k]
        s0 += len(chunk)
        preps = [_prep(proc, it, cond) for it, cond in chunk]
        enc, lens = _batch(proc, preps)
        enc = {k: v.to("cuda") for k, v in enc.items()}
        pos = sorted({L - 1 for L in lens})
        with torch.no_grad():
            lg = _logits_at(model, enc, pos)
        for j, ((it, cond), p) in enumerate(zip(chunk, preps)):
            vals, gold = p[2], p[3]
            logits = lg[j, pos.index(lens[j] - 1)].float()
            k = len(vals)
            lp = torch.log_softmax(logits[lid[:k]], dim=-1).tolist()
            pred = vals[max(range(k), key=lambda i: lp[i])]
            ids = enc["input_ids"][j, :lens[j]]
            row = {"item_id": it["item_id"], "condition": cond, "family": it["family"], "task": it["task"],
                   "item_condition": it["condition"], "study_id": it["study_id"], "pair_key": it.get("pair_key"),
                   "image_study": it["image_study"], "gold": gold, "pred": pred,
                   "logp": {vals[i]: round(lp[i], 4) for i in range(k)},
                   "p_letters_full": round(float(torch.logsumexp(torch.log_softmax(logits, -1)[lid[:k]], 0).exp()), 4),
                   "n_tokens": int(lens[j]), "image_tokens": int((ids == img_id).sum()) if img_id is not None else None}
            if it["task"] == "ab":
                ia, ib = vals.index("original"), vals.index("edited")
                row["pred2"] = "original" if lp[ia] >= lp[ib] else "edited"
            rows.append(row)
        if len(rows) // log_every != (len(rows) - len(chunk)) // log_every:
            print(f"score n={len(rows)}/{len(jobs)} {time.monotonic() - t0:.0f}s", flush=True)
    return rows


def _read_jsonl(p):
    return [json.loads(x) for x in Path(p).read_text().splitlines() if x.strip()]


def _write(path, rows):
    Path(path).write_text("".join(json.dumps(r) + "\n" for r in rows))
    out_vol.commit()


def _train(proc, model, items, cfg, out_dir, ckpt_fn=None):
    import torch
    import torch.nn.functional as F
    from peft import LoraConfig, get_peft_model
    torch.manual_seed(cfg.get("seed", 0))
    if cfg.get("grad_ckpt", True):
        model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
        model.enable_input_require_grads()
    lcfg = LoraConfig(r=cfg["r"], lora_alpha=cfg["alpha"], lora_dropout=cfg.get("dropout", 0.05), target_modules=TARGET,
                      task_type="CAUSAL_LM")
    model = get_peft_model(model, lcfg)
    names = sorted({n.rsplit(".lora_A", 1)[0] for n, _ in model.named_parameters() if ".lora_A" in n})
    n_tr = sum(p.numel() for p in model.parameters() if p.requires_grad)
    vis_tr = sum(p.numel() for n, p in model.named_parameters()
                 if p.requires_grad and ("vision" in n or "audio" in n or "experts" in n or "router" in n))
    import re
    pats = sorted({re.sub(r"\.\d+\.", ".N.", n) for n in names})
    info = {"trainable": n_tr, "frozen_part_trainable": vis_tr, "n_lora_modules": len(names), "lora_module_patterns": pats}
    print(json.dumps(info), flush=True)
    Path(f"{out_dir}/lora_modules.json").write_text(json.dumps(info, indent=1))
    assert vis_tr == 0
    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=cfg["lr"], weight_decay=0.0)
    acc, mb = cfg["grad_accum"], cfg.get("micro_bs", 1)
    steps_total = math.ceil(len(items) * cfg["epochs"] / (acc * mb))
    warm = max(1, int(0.05 * steps_total))
    sched = torch.optim.lr_scheduler.LambdaLR(
        opt, lambda s: min(1.0, (s + 1) / warm) * 0.5 * (1 + math.cos(math.pi * min(1.0, s / steps_total))))
    n_steps = min(steps_total, cfg.get("max_steps") or steps_total)
    save_steps = {max(1, int(round(float(f) * n_steps))): tag for tag, f in cfg.get("save_at", {"epoch1": 1.0}).items()}
    lid = _letter_ids(proc)
    end_id = proc.tokenizer.convert_tokens_to_ids(END)
    log, step = [], 0
    rng = random.Random(cfg.get("seed", 0))
    t0 = time.monotonic()
    order = list(items)
    rng.shuffle(order)  # one epoch (W3 m2 recipe)
    model.train()
    run_loss, run_n = 0.0, 0
    batches = [order[i:i + mb] for i in range(0, len(order), mb)]
    for bi, chunk in enumerate(batches):
        lm = _bp()
        preps = []
        for it in chunk:
            _, vals, gold = lm.build_prompt(it, "true")
            preps.append(_prep(proc, it, "true", answer_letter=LETTERS[vals.index(gold)]))
        enc, lens = _batch(proc, preps)
        enc = {k: v.to("cuda") for k, v in enc.items()}
        tgt_pos, tgt_ids = [], []
        for j in range(len(chunk)):
            L = lens[j]
            letter = preps[j][0][-len(END) - 1]
            assert int(enc["input_ids"][j, L - 2]) == lid[LETTERS.index(letter)], "answer letter is not a single token"
            assert int(enc["input_ids"][j, L - 1]) == end_id
            tgt_pos.append((j, L - 3, lid[LETTERS.index(letter)]))
            tgt_pos.append((j, L - 2, end_id))
        pos = sorted({p for _, p, _ in tgt_pos})
        lg = _logits_at(model, enc, pos)
        sel = torch.stack([lg[j, pos.index(p)] for j, p, _ in tgt_pos]).float()
        loss = F.cross_entropy(sel, torch.tensor([t for _, _, t in tgt_pos], device="cuda"))
        (loss / acc).backward()
        run_loss += loss.item()
        run_n += 1
        if (bi + 1) % acc == 0 or bi == len(batches) - 1:
            torch.nn.utils.clip_grad_norm_([p for p in model.parameters() if p.requires_grad], 1.0)
            opt.step()
            sched.step()
            opt.zero_grad(set_to_none=True)
            step += 1
            if step % 10 == 0 or step <= 3:
                rec = {"step": step, "of": steps_total, "loss": round(run_loss / max(run_n, 1), 4),
                       "lr": sched.get_last_lr()[0], "s": round(time.monotonic() - t0, 1),
                       "mem_gb": round(torch.cuda.max_memory_allocated() / 1e9, 1)}
                log.append(rec)
                print(json.dumps(rec), flush=True)
                run_loss, run_n = 0.0, 0
            if step in save_steps:
                ck = f"{out_dir}/{save_steps[step]}"
                model.save_pretrained(ck)
                Path(f"{out_dir}/train_log.json").write_text(json.dumps(log))
                out_vol.commit()
                if ckpt_fn:
                    ckpt_fn(model, save_steps[step])
                model.train()
            if cfg.get("max_steps") and step >= cfg["max_steps"]:
                break
    Path(f"{out_dir}/train_log.json").write_text(json.dumps(log))
    out_vol.commit()
    return model, log


def run_spec(spec):
    """Steps (executed in order, in ONE container):
      {"op": "eval", "items": f, "conditions": [...], "limit": N, "which": "base"|"lora", "tag": t}
      {"op": "train", "tag": t, "cfg": {...,"save_at": {"half": 0.5, "epoch1": 1.0}}, "ckpt_eval": {"items": f, "conditions": [...]}}
      {"op": "select", "base": "eval_<tag>.jsonl", "cands": {"name": "eval_<tag>.jsonl"}, "paths": {"name": "/out/.."}}
    'lora' evals use the adapter chosen by the last select step (or the last trained one)."""
    import torch
    t_start = time.monotonic()
    od = Path("/out") / spec["name"]
    od.mkdir(parents=True, exist_ok=True)
    proc, model, path = _load(spec["model"])
    if spec.get("max_soft_tokens"):
        proc.image_processor.max_soft_tokens = spec["max_soft_tokens"]
        if hasattr(proc.image_processor, "image_seq_length"):
            proc.image_processor.image_seq_length = spec["max_soft_tokens"]
        it0 = [x for x in _read_jsonl(f"/data/{spec['steps'][0]['items']}") if x["task"] == "ab"][0]
        enc0, _ = _batch(proc, [_prep(proc, it0, "true")])
        n_img = int((enc0["input_ids"][0] == proc.image_token_id).sum())
        print(json.dumps({"image_tokens_check": n_img, "n_tokens": int(enc0["input_ids"].shape[1])}), flush=True)
        assert n_img <= 2 * spec["max_soft_tokens"] + 8, n_img
    info = {"model": spec["model"], "repo": MODELS[spec["model"]]["repo"], "revision": MODELS[spec["model"]]["revision"],
            "path": path, "load_s": round(time.monotonic() - t_start, 1), "gpu": torch.cuda.get_device_name(0),
            "mem_after_load_gb": round(torch.cuda.memory_allocated() / 1e9, 1)}
    ip = proc.image_processor
    info["image_tokens_check"] = n_img if spec.get("max_soft_tokens") else None
    for a in ("max_soft_tokens", "patch_size", "pooling_kernel_size", "image_seq_length", "do_resize"):
        if hasattr(ip, a):
            info[f"processor_{a}"] = getattr(ip, a)
    import peft
    import transformers
    info["versions"] = {"torch": torch.__version__, "transformers": transformers.__version__, "peft": peft.__version__}
    print(json.dumps(info), flush=True)
    (od / "info.json").write_text(json.dumps(info))
    out_vol.commit()
    state = {"model": model, "adapter": None}

    def lora_model():
        from peft import PeftModel
        m = state["model"]
        if isinstance(m, PeftModel) and state.get("loaded") == state["adapter"]:
            return m
        base = m.unload() if isinstance(m, PeftModel) else m
        m = PeftModel.from_pretrained(base, state["adapter"])
        state["model"], state["loaded"] = m, state["adapter"]
        return m

    for st in spec["steps"]:
        t1 = time.monotonic()
        if st["op"] == "eval":
            items = _read_jsonl(f"/data/{st['items']}")[: st.get("limit")]
            if st.get("which", "base") == "lora":
                rows = _score(proc, lora_model(), items, st["conditions"], bs=st.get("bs", 8))
            else:
                from peft import PeftModel
                m = state["model"]
                if isinstance(m, PeftModel):
                    with m.disable_adapter():
                        rows = _score(proc, m, items, st["conditions"], bs=st.get("bs", 8))
                else:
                    rows = _score(proc, m, items, st["conditions"], bs=st.get("bs", 8))
            _write(od / f"eval_{st['tag']}.jsonl", rows)
            print(f"eval {st['tag']} rows={len(rows)} step_s={time.monotonic() - t1:.0f} t={time.monotonic() - t_start:.0f}s",
                  flush=True)
        elif st["op"] == "train":
            items = _read_jsonl(f"/data/{st.get('items', 'train_items.jsonl')}")
            if st.get("subsample"):
                items = random.Random(st.get("subsample_seed", 0)).sample(items, st["subsample"])
            items = items[: st.get("limit")]
            tdir = od / st["tag"]
            tdir.mkdir(parents=True, exist_ok=True)
            (tdir / "cfg.json").write_text(json.dumps(st["cfg"]))
            ce = st.get("ckpt_eval")

            def ckpt_fn(m, ck, ce=ce, tag=st["tag"]):
                if not ce:
                    return
                ev = _read_jsonl(f"/data/{ce['items']}")[: ce.get("limit")]
                rows = _score(proc, m, ev, ce["conditions"], bs=ce.get("bs", 8))
                _write(od / f"eval_{tag}_{ck}.jsonl", rows)
                print(f"eval {tag}_{ck} rows={len(rows)} t={time.monotonic() - t_start:.0f}s", flush=True)
            m, log = _train(proc, state["model"], items, st["cfg"], str(tdir), ckpt_fn)
            if hasattr(m.base_model.model, "gradient_checkpointing_disable"):
                m.base_model.model.gradient_checkpointing_disable()
            state["model"] = m
            state["adapter"] = str(tdir / list(st["cfg"].get("save_at", {"epoch1": 1}))[-1])
            state["loaded"] = state["adapter"]  # the in-memory model holds the last checkpoint's weights
            print(f"train {st['tag']} done steps={len(log)} t={time.monotonic() - t_start:.0f}s", flush=True)
        elif st["op"] == "select":
            sys.path.insert(0, "/root")
            import lora_select
            base = lora_select.summary(str(od / st["base"]))
            cands = {k: lora_select.summary(str(od / v)) for k, v in st["cands"].items()}
            ok = {k: v for k, v in cands.items() if v["decoy_drop"] >= base["decoy_drop"]}
            pick = max(ok, key=lambda k: (ok[k]["ab_balanced"], ok[k]["blind_balanced_mean"])) if ok else None
            res = {"base": base, "candidates": cands, "eligible": sorted(ok), "selected": pick,
                   "fallback": None if pick else "no candidate met the decoy-drop constraint; using the highest ab_balanced"}
            if pick is None:
                pick = max(cands, key=lambda k: (cands[k]["ab_balanced"], cands[k]["blind_balanced_mean"]))
            res["used"] = pick
            res["used_path"] = st["paths"][pick]
            (od / "select.json").write_text(json.dumps(res, indent=1))
            out_vol.commit()
            print("SELECT", json.dumps(res), flush=True)
            state["adapter"] = st["paths"][pick]
    total = time.monotonic() - t_start
    (od / f"done_{int(time.time())}.json").write_text(json.dumps({"seconds": round(total, 1)}))
    out_vol.commit()
    return {"name": spec["name"], "seconds": round(total, 1)}


KW = dict(image=image, cpu=8, memory=98304, timeout=4 * 3600, retries=0,
          volumes={"/weights": wvol, "/data": data_vol, "/out": out_vol}, secrets=[modal.Secret.from_name(SECRET)])


@app.function(gpu="A100-80GB", **KW)
def run_a100(spec: dict):
    return run_spec(spec)


@app.function(gpu="H100", **KW)
def run_h100(spec: dict):
    return run_spec(spec)


@app.function(gpu="L4", **KW)
def run_l4(spec: dict):
    return run_spec(spec)


@app.local_entrypoint()
def job(spec: str):
    s = json.loads(Path(spec).read_text())
    fn = {"A100-80GB": run_a100, "H100": run_h100, "L4": run_l4}[s.get("gpu", "A100-80GB")]
    print(fn.remote(s))
