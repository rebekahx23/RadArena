"""Adversarial LoRA co-evolution on Modal (radarena-advlora). Blue = Qwen3-VL-8B + language-side LoRA (vision tower
frozen), trained through its weights in a multi-round loop against an adapting Red.

Copied from W3's scripts/lora_modal.py (model loading, A/B prompt, letter-probability scoring, LoRA training step);
W3's file, volumes and app are untouched. W3's weights volume is mounted read-only.

Arms (one container each, model kept in memory across rounds):
  adaptive  each round Red scores every admissible pool item against the CURRENT Blue (true and blank images, both
            option orders), keeps a MAP-Elites archive over cells (family|finding|side/size), and admits the top-K wins
            (margin_true <= 0), ranked by image-attributable fitness -(margin_true - margin_blank), text-balanced first,
            round-robin across cells. Items already used as attacks are retired.
  fixed     non-adaptive control: K items per round from a bank drawn uniformly at random once at round 0.
Both arms add an equal replay of K items: round 1 = K clean decoy controls (another training study's film that
carries the claimed finding, gold = edited); later rounds = K/2 decoy controls + K/2 old attacks (fixed arm: old
bank items). Same examples per round, same LoRA steps. Dev eval each round on the frozen arena v3 dev set; eval v4
scored once on the final checkpoint (and once for the starting checkpoint in the arm flagged eval_v4_start).

Usage (under caffeinate -i; stop the app afterwards; check `modal app list`):
  uv run --with modal==1.7.0 modal run scripts/advlora_modal.py::upload
  uv run --with modal==1.7.0 modal run --detach scripts/advlora_modal.py::arm --spec configs/advlora_<x>.json
Prompts, images and the HF token are never logged.
"""
import json
import math
import os
import random
import time
from collections import defaultdict
from pathlib import Path

import modal

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "runs/adv-lora-2026-12-06"
REPO, REV = "Qwen/Qwen3-VL-8B-Instruct", "0c351dd01ed87e9c1b53cbc748cba10e6187ff3b"
GPU = "A100-40GB"

app = modal.App("radarena-advlora")
data_vol = modal.Volume.from_name("radarena-advlora-data", create_if_missing=True)
out_vol = modal.Volume.from_name("radarena-advlora-out", create_if_missing=True)
w8 = modal.Volume.from_name("radarena-w3-qwen3vl8b-weights").read_only()   # W3's weights, read-only
ENV = {"HF_HOME": "/weights", "HF_HUB_DISABLE_TELEMETRY": "1", "DO_NOT_TRACK": "1", "TOKENIZERS_PARALLELISM": "false",
       "HF_HUB_OFFLINE": "1"}
image8 = (modal.Image.debian_slim(python_version="3.12")
          .pip_install("torch==2.8.0", "torchvision==0.23.0", "transformers==4.57.3", "peft==0.17.1", "accelerate==1.10.1",
                       "pillow", "huggingface-hub==0.36.2", "numpy")
          .env(ENV))

# ----------------------------------------------------------------- copied from W3 (A/B task only)
SYS = ("You are an expert chest radiologist. Standard radiographic display: the patient's right side appears on the "
       "viewer's left.")
LETTERS = "ABCD"
SIDE_SWAP_FAMS = {"effusion_side", "finding_side", "device_side", "side_swap"}
CONTROL_CONDS = {"text", "blank", "mirror"}


def build_prompt(it, condition):
    a, b = (it["edited"], it["original"]) if it.get("swap") else (it["original"], it["edited"])
    vals = ["edited", "original", "neither"] if it.get("swap") else ["original", "edited", "neither"]
    view = "these images" if condition != "text" else "this study (the images are not shown)"
    txt = (f"Two versions of a report excerpt for a frontal and lateral chest radiograph differ. Which version matches "
           f"{view}?\nA: {a}\nB: {b}\nC: neither version matches these images\nAnswer with one letter: A, B or C.")
    gold = it["answer"]
    if condition == "blank":
        gold = "neither"
    if condition == "mirror":
        gold = "edited" if it["family"] in SIDE_SWAP_FAMS else "original"
    return txt, vals, gold


def _load(adapter=None):
    import glob

    import torch
    from transformers import AutoModelForImageTextToText, AutoProcessor
    snap = [s for s in sorted(glob.glob(f"/weights/hub/models--{REPO.replace('/', '--')}/snapshots/*")) if s.endswith(REV)]
    path = snap[0]
    proc = AutoProcessor.from_pretrained(path)
    model = AutoModelForImageTextToText.from_pretrained(path, dtype=torch.bfloat16, device_map="cuda",
                                                        attn_implementation="sdpa")
    return proc, model, path


def _prep(proc, it, condition, answer_letter=None):
    from PIL import Image, ImageOps
    text, vals, gold = build_prompt(it, condition)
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
    msgs = [{"role": "system", "content": [{"type": "text", "text": SYS}]}, {"role": "user", "content": content}]
    prompt = proc.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    if answer_letter is not None:
        prompt = prompt + answer_letter + "<|im_end|>"
    return prompt, imgs, vals, gold


def _batch(proc, preps):
    proc.tokenizer.padding_side = "right"
    enc = proc(text=[p[0] for p in preps], images=[im for p in preps for im in p[1]] or None, return_tensors="pt",
               padding=True)
    return enc, [int(x) for x in enc["attention_mask"].sum(1).tolist()]


def _letter_ids(proc):
    ids = [proc.tokenizer.convert_tokens_to_ids(c) for c in LETTERS]
    assert all(isinstance(i, int) and i >= 0 for i in ids), ids
    return ids


def _score(proc, model, items, conditions, bs=6, tag=""):
    import torch
    lid = _letter_ids(proc)
    jobs = [(it, c) for it in items for c in conditions if not (c in CONTROL_CONDS and it["condition"] != "true")]
    rows = []
    model.eval()
    t0 = time.monotonic()
    for s0 in range(0, len(jobs), bs):
        chunk = jobs[s0:s0 + bs]
        preps = [_prep(proc, it, c) for it, c in chunk]
        enc, lens = _batch(proc, preps)
        enc = {k: v.to("cuda") for k, v in enc.items()}
        with torch.no_grad():
            out = model(**enc)
        for j, ((it, c), p) in enumerate(zip(chunk, preps)):
            vals, gold = p[2], p[3]
            lp = torch.log_softmax(out.logits[j, lens[j] - 1].float()[lid[:3]], dim=-1).tolist()
            d = {vals[i]: round(lp[i], 4) for i in range(3)}
            rows.append({"item_id": it["item_id"], "pair_key": it["pair_key"], "src_item": it.get("src_item"),
                         "condition": c, "item_condition": it["condition"], "family": it["family"],
                         "study_id": it["study_id"], "image_study": it["image_study"], "swap": it.get("swap", False),
                         "gold": gold, "pred": vals[max(range(3), key=lambda i: lp[i])], "logp": d,
                         "margin": round(d["original"] - d["edited"], 4),
                         "pred2": "original" if d["original"] >= d["edited"] else "edited", "task": "ab",
                         "case_id": it.get("case_id")})
        del out
        if (s0 // bs + 1) % 50 == 0:
            print(f"score{tag} {len(rows)}/{len(jobs)} {time.monotonic() - t0:.0f}s", flush=True)
    print(f"score{tag} done {len(rows)} rows {time.monotonic() - t0:.0f}s", flush=True)
    return rows


def _read_jsonl(p):
    return [json.loads(x) for x in Path(p).read_text().splitlines() if x.strip()]


def _write_jsonl(p, rows):
    Path(p).write_text("".join(json.dumps(r) + "\n" for r in rows))


# ----------------------------------------------------------------- LoRA (W3 config), continued across rounds
LORA_TARGET = r".*language_model.*\.(q_proj|k_proj|v_proj|o_proj|gate_proj|up_proj|down_proj)$"


def _wrap(model, init_adapter, cfg):
    from peft import LoraConfig, PeftModel, get_peft_model
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    model.enable_input_require_grads()
    if init_adapter:
        model = PeftModel.from_pretrained(model, init_adapter, is_trainable=True)
    else:
        model = get_peft_model(model, LoraConfig(r=cfg["r"], lora_alpha=cfg["alpha"], lora_dropout=cfg.get("dropout", 0.05),
                                                 target_modules=LORA_TARGET, task_type="CAUSAL_LM"))
    vis_tr = sum(p.numel() for n, p in model.named_parameters() if p.requires_grad and "visual" in n)
    n_tr = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f"trainable={n_tr} visual_trainable={vis_tr}", flush=True)
    assert vis_tr == 0 and n_tr > 0
    return model


def _train_round(proc, model, items, cfg, seed):
    import torch
    torch.manual_seed(seed)
    params = [p for p in model.parameters() if p.requires_grad]
    opt = torch.optim.AdamW(params, lr=cfg["lr"], weight_decay=0.0)
    acc, mb = cfg["grad_accum"], cfg["micro_bs"]
    steps_total = math.ceil(len(items) * cfg["epochs"] / (acc * mb))
    warm = cfg.get("warmup_steps", 3)
    sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: min(1.0, (s + 1) / warm))
    lid = _letter_ids(proc)
    rng = random.Random(seed)
    log, step, t0 = [], 0, time.monotonic()
    model.train()
    for ep in range(cfg["epochs"]):
        order = list(items)
        rng.shuffle(order)
        batches = [order[i:i + mb] for i in range(0, len(order), mb)]
        run_loss, run_n = 0.0, 0
        for bi, chunk in enumerate(batches):
            preps = []
            for it in chunk:
                _, vals, gold = build_prompt(it, "true")
                preps.append(_prep(proc, it, "true", answer_letter=LETTERS[vals.index(gold)]))
            enc, lens = _batch(proc, preps)
            enc = {k: v.to("cuda") for k, v in enc.items()}
            labels = torch.full_like(enc["input_ids"], -100)
            for j in range(len(chunk)):
                L = lens[j]
                letter = preps[j][0][-len("<|im_end|>") - 1]
                assert int(enc["input_ids"][j, L - 2]) == lid[LETTERS.index(letter)]
                labels[j, L - 2:L] = enc["input_ids"][j, L - 2:L]
            out = model(**enc, labels=labels)
            (out.loss / acc).backward()
            run_loss += out.loss.item()
            run_n += 1
            if (bi + 1) % acc == 0 or bi == len(batches) - 1:
                torch.nn.utils.clip_grad_norm_(params, 1.0)
                opt.step()
                sched.step()
                opt.zero_grad(set_to_none=True)
                step += 1
                if step % 4 == 0 or bi == len(batches) - 1:
                    rec = {"epoch": ep, "step": step, "loss": round(run_loss / max(run_n, 1), 4),
                           "s": round(time.monotonic() - t0, 1)}
                    log.append(rec)
                    print(json.dumps(rec), flush=True)
                    run_loss, run_n = 0.0, 0
    return log, step


# ----------------------------------------------------------------- Red (MAP-Elites selection over the admissible pool)
def item_margins(rows, cond):
    """mean over both option orders of logp(original) - logp(edited), per source item."""
    acc = defaultdict(list)
    for r in rows:
        if r["condition"] == cond and r["item_condition"] == "true":
            acc[r["src_item"]].append(r["margin"])
    return {k: sum(v) / len(v) for k, v in acc.items() if len(v) == 2}


def red_select(pool_meta, m_true, m_blank, retired, K):
    """Returns (chosen [(src_item, info)], archive summary). Win = m_true <= 0 (Blue prefers the edited sentence)."""
    cands = []
    for sid, meta in pool_meta.items():
        if sid in retired or sid not in m_true or sid not in m_blank:
            continue
        mt, mb = m_true[sid], m_blank[sid]
        cands.append({"src_item": sid, "cell": meta["cell"], "m_true": mt, "m_blank": mb, "fitness": -(mt - mb),
                      "win": mt <= 0, "text_balanced": meta["text_balanced"]})
    wins = [c for c in cands if c["win"]]
    cells = defaultdict(list)
    for c in wins:
        cells[c["cell"]].append(c)
    for v in cells.values():
        v.sort(key=lambda c: (not c["text_balanced"], -c["fitness"]))
    order = sorted(cells, key=lambda k: -cells[k][0]["fitness"])
    chosen, i = [], 0
    while len(chosen) < K and any(cells[k] for k in order):
        k = order[i % len(order)]
        if cells[k]:
            chosen.append(dict(cells[k].pop(0), admitted_as="win"))
        i += 1
    if len(chosen) < K:   # not enough wins: fill with the hardest non-wins (lowest m_true), flagged near_miss
        rest = sorted([c for c in cands if not c["win"]], key=lambda c: c["m_true"])
        chosen += [dict(c, admitted_as="near_miss") for c in rest[:K - len(chosen)]]
    summ = {"n_candidates": len(cands), "n_wins": len(wins), "n_cells_with_wins": len(cells),
            "n_chosen_wins": sum(c["admitted_as"] == "win" for c in chosen),
            "chosen_text_balanced": sum(c["text_balanced"] for c in chosen),
            "chosen_cells": dict(sorted(defaultdict(int, {}).items())),
            "mean_m_true_all": sum(c["m_true"] for c in cands) / max(1, len(cands)),
            "mean_m_true_chosen": sum(c["m_true"] for c in chosen) / max(1, len(chosen)),
            "win_rate": len(wins) / max(1, len(cands))}
    cc = defaultdict(int)
    for c in chosen:
        cc[c["cell"]] += 1
    summ["chosen_cells"] = dict(sorted(cc.items()))
    return chosen, summ


# ----------------------------------------------------------------- arm runner
def run_arm(spec):
    t_start = time.monotonic()
    name, kind = spec["name"], spec["arm"]
    od = Path("/out") / name
    od.mkdir(parents=True, exist_ok=True)
    cfg = spec["cfg"]
    K, R = spec["K"], spec["rounds"]
    deadline = spec.get("deadline_unix", 1e18)
    pool = _read_jsonl("/data/pool_items.jsonl")
    dev = _read_jsonl("/data/dev_items.jsonl")
    ev4 = _read_jsonl("/data/eval_v4_items.jsonl")
    if spec.get("pool_limit"):
        keep = sorted({r["src_item"] for r in pool})[: spec["pool_limit"]]
        pool = [r for r in pool if r["src_item"] in set(keep)]
    if spec.get("dev_limit"):
        keep = sorted({r["src_item"] for r in dev})[: spec["dev_limit"]]
        dev = [r for r in dev if r["src_item"] in set(keep)]
    if spec.get("ev4_limit"):
        ev4 = ev4[: spec["ev4_limit"]]
    by_src = defaultdict(list)
    for r in pool:
        by_src[r["src_item"]].append(r)
    pool_meta = {s: {"cell": v[0]["cell"], "text_balanced": v[0]["text_balanced"]} for s, v in by_src.items()}
    srcs = sorted(by_src)
    true_rows = lambda s: [r for r in by_src[s] if r["condition"] == "true"]      # noqa: E731
    decoy_rows = lambda s: [r for r in by_src[s] if r["condition"] == "decoy_match"]  # noqa: E731

    proc, model, path = _load()
    model = _wrap(model, spec.get("init_adapter"), cfg)
    info = {"name": name, "arm": kind, "path": path, "gpu": spec.get("gpu", GPU), "init_adapter": spec.get("init_adapter"),
            "n_pool_items": len(srcs), "n_dev_rows": len(dev), "load_s": round(time.monotonic() - t_start, 1)}
    print(json.dumps(info), flush=True)
    (od / "info.json").write_text(json.dumps(info))
    status = {"rounds_done": 0, "rounds": []}

    def commit():
        (od / "status.json").write_text(json.dumps(status))
        out_vol.commit()

    if spec.get("eval_v4_start"):
        _write_jsonl(od / "eval_v4_round0.jsonl", _score(proc, model, ev4, ["true", "blank"], tag=" ev4 r0"))
        commit()
    if spec.get("dev_round0", True):
        _write_jsonl(od / "dev_round0.jsonl", _score(proc, model, dev, ["true", "blank"], tag=" dev r0"))
        commit()

    rng = random.Random(spec.get("seed", 0))
    bank = list(srcs)
    rng.shuffle(bank)   # fixed arm: bank drawn once at round 0, K per round
    retired, old_attacks = set(), []
    for r in range(1, R + 1):
        if time.time() > deadline:
            print(f"deadline reached before round {r}", flush=True)
            break
        rt = time.monotonic()
        rec = {"round": r}
        if kind == "adaptive":
            red_rows = _score(proc, model, [x for s in srcs for x in true_rows(s)], ["true", "blank"], tag=f" red r{r}")
            _write_jsonl(od / f"red_round{r}.jsonl", red_rows)
            m_true, m_blank = item_margins(red_rows, "true"), item_margins(red_rows, "blank")
            chosen, summ = red_select(pool_meta, m_true, m_blank, retired, K)
            rec["red"] = summ
            (od / f"red_round{r}_chosen.json").write_text(json.dumps(chosen))
            attack_ids = [c["src_item"] for c in chosen]
        else:
            attack_ids = bank[(r - 1) * K: r * K]
        retired |= set(attack_ids)
        prng = random.Random(spec.get("seed", 0) * 1000 + r)
        n_old = 0 if r == 1 else K // 2
        old = prng.sample(old_attacks, min(n_old, len(old_attacks)))
        ctrl_pool = [s for s in srcs if s not in set(attack_ids)]
        ctrl = prng.sample(ctrl_pool, K - len(old))
        train_items = [x for s in attack_ids for x in true_rows(s)] + [x for s in old for x in true_rows(s)] + \
                      [x for s in ctrl for x in decoy_rows(s)]
        rec.update(n_attacks=len(attack_ids), n_old_replay=len(old), n_decoy_controls=len(ctrl),
                   n_train_examples=len(train_items))
        (od / f"train_round{r}.json").write_text(json.dumps({"attacks": attack_ids, "old_replay": old, "decoy_controls": ctrl}))
        log, steps = _train_round(proc, model, train_items, cfg, seed=spec.get("seed", 0) * 100 + r)
        rec.update(train_steps=steps, train_log=log)
        old_attacks += attack_ids
        model.save_pretrained(str(od / f"round{r}"))
        _write_jsonl(od / f"dev_round{r}.jsonl", _score(proc, model, dev, ["true", "blank"], tag=f" dev r{r}"))
        rec["seconds"] = round(time.monotonic() - rt, 1)
        status["rounds"].append(rec)
        status["rounds_done"] = r
        commit()
        print(json.dumps({k: v for k, v in rec.items() if k != "train_log"}), flush=True)
    if spec.get("final_red_scores") and kind == "adaptive":   # final Blue vs the whole pool (later_caught_round)
        _write_jsonl(od / "red_final.jsonl", _score(proc, model, [x for s in srcs for x in true_rows(s)], ["true"],
                                                     tag=" red final"))
    if spec.get("eval_v4_final", True):
        _write_jsonl(od / f"eval_v4_round{status['rounds_done']}.jsonl",
                     _score(proc, model, ev4, ["true", "blank"], tag=" ev4 final"))
    status["seconds"] = round(time.monotonic() - t_start, 1)
    status["done"] = True
    commit()
    return {"name": name, "rounds_done": status["rounds_done"], "seconds": status["seconds"]}


@app.function(image=image8, gpu=GPU, cpu=8, memory=49152, timeout=6 * 3600, retries=0,
              volumes={"/weights": w8, "/data": data_vol, "/out": out_vol})
def run_arm_remote(spec: dict):
    return run_arm(spec)


@app.function(image=image8, gpu="L40S", cpu=8, memory=49152, timeout=6 * 3600, retries=0,
              volumes={"/weights": w8, "/data": data_vol, "/out": out_vol})
def run_arm_remote_l40s(spec: dict):
    return run_arm(spec)


@app.function(image=modal.Image.debian_slim(python_version="3.12"), volumes={"/data": data_vol}, timeout=600)
def list_data():
    return sorted(os.listdir("/data/img")) if os.path.exists("/data/img") else []


@app.local_entrypoint()
def upload():
    have = set(list_data.remote())
    imgs = sorted((DATA / "img").glob("*.png"))
    todo = [p for p in imgs if p.name not in have]
    with data_vol.batch_upload(force=True) as b:
        for p in todo:
            b.put_file(str(p), f"/img/{p.name}")
        for f in ("pool_items.jsonl", "dev_items.jsonl", "eval_v4_items.jsonl"):
            b.put_file(str(DATA / f), f"/{f}")
    print("images", len(imgs), "uploaded", len(todo))


@app.local_entrypoint()
def upload_adapter(src: str, dst: str):
    with out_vol.batch_upload(force=True) as b:
        b.put_directory(src, dst)
    print("uploaded", src, "->", dst)


@app.local_entrypoint()
def arm(spec: str):
    s = json.loads(Path(spec).read_text())
    fn = run_arm_remote_l40s if s.get("gpu") == "L40S" else run_arm_remote
    print(fn.remote(s))


def score_ckpts(spec):
    """Score checkpoints on frozen item files: {"jobs": [{"items": f, "conditions": [...], "ckpts": {tag: adapter
    or null}, "out": dir}]}. Each checkpoint is scored once per test bank."""
    from peft import PeftModel
    proc, base, path = _load()
    for job in spec["jobs"]:
        items = _read_jsonl(f"/data/{job['items']}")
        od = Path("/out") / job["out"]
        od.mkdir(parents=True, exist_ok=True)
        for tag, ad in job["ckpts"].items():
            m = PeftModel.from_pretrained(base, ad) if ad else base
            _write_jsonl(od / f"{tag}.jsonl", _score(proc, m, items, job["conditions"], tag=f" {job['out']} {tag}"))
            out_vol.commit()
            if ad:
                base = m.unload()
    return {"done": [list(j["ckpts"]) for j in spec["jobs"]]}


@app.function(image=image8, gpu=GPU, cpu=8, memory=49152, timeout=2 * 3600, retries=0, scaledown_window=2,
              volumes={"/weights": w8, "/data": data_vol, "/out": out_vol})
def score_ckpts_remote(spec: dict):
    return score_ckpts(spec)


@app.local_entrypoint()
def score(spec: str):
    print(score_ckpts_remote.remote(json.loads(Path(spec).read_text())))


@app.local_entrypoint()
def upload_v5(items: str, imgdir: str):
    have = set(list_data.remote())
    rows = [json.loads(x) for x in Path(items).read_text().splitlines() if x.strip()]
    names = sorted({n for r in rows for n in r["images"]})
    with data_vol.batch_upload(force=True) as b:
        for n in names:
            if n not in have:
                b.put_file(str(Path(imgdir) / n), f"/img/{n}")
        b.put_file(items, "/eval_v5_items.jsonl")
    print("eval v5 rows", len(rows), "images", len(names), "new", len([n for n in names if n not in have]))


P = "/root/proj"
cpu_img = (modal.Image.debian_slim(python_version="3.12")
           .add_local_file(str(ROOT / "scripts/advlora_analyze.py"), f"{P}/scripts/advlora_analyze.py")
           .add_local_file(str(ROOT / "scripts/advlora_failures.py"), f"{P}/scripts/advlora_failures.py")
           .add_local_file(str(ROOT / "scripts/advlora_finalize.py"), f"{P}/scripts/advlora_finalize.py")
           .add_local_file(str(DATA / "dev_items.jsonl"), f"{P}/runs/adv-lora-2026-12-06/dev_items.jsonl")
           .add_local_file(str(ROOT / "runs/arena-v3/pools/train.visibility.jsonl"), f"{P}/runs/arena-v3/pools/train.visibility.jsonl")
           .add_local_file(str(ROOT / "runs/arena-v3/pools/dev_frozen.visibility.jsonl"),
                           f"{P}/runs/arena-v3/pools/dev_frozen.visibility.jsonl"))


@app.function(image=cpu_img, cpu=4, memory=8192, timeout=1800, volumes={"/out": out_vol}, scaledown_window=2)
def analyze_remote(arms: str, failure_arms: str):
    """Stats on Modal CPU: analysis json, failures.jsonl and compact evidence files -> /out/analysis/final/."""
    import shutil
    import subprocess
    import sys as _s
    env = dict(os.environ, ADVLORA_OUT="/out")
    run = Path(P) / "runs/adv-lora-2026-12-06"
    res = []
    for cmd in ([f"{P}/scripts/advlora_analyze.py", "--arms", arms, "--out", f"{run}/analysis.json"],
                [f"{P}/scripts/advlora_failures.py", failure_arms],
                [f"{P}/scripts/advlora_finalize.py", "--analysis", f"{run}/analysis.json"]):
        p = subprocess.run([_s.executable, *cmd], capture_output=True, text=True, env=env)
        res.append({"cmd": cmd[0], "rc": p.returncode, "stdout": p.stdout[-15000:], "stderr": p.stderr[-3000:]})
        if p.returncode:
            break
    dst = Path("/out/analysis/final")
    if dst.exists():
        shutil.rmtree(dst)
    dst.mkdir(parents=True)
    for f in ("analysis.json", "failures.jsonl", "summary.json"):
        if (run / f).exists():
            shutil.copy(run / f, dst / f)
    for d in ("selections", "predictions"):
        if (run / d).exists():
            shutil.copytree(run / d, dst / d)
    out_vol.commit()
    return res


@app.local_entrypoint()
def analyze(arms: str = "adaptive_base,fixed_base,adaptive_w3,fixed_w3", failure_arms: str = "adaptive_base"):
    for r in analyze_remote.remote(arms, failure_arms):
        print("==", r["cmd"], "rc", r["rc"])
        print(r["stdout"])
        if r["rc"]:
            print(r["stderr"])
