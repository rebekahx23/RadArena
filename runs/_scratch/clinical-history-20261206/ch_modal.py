"""P14 clinical-history experiment on Modal: Qwen3.8-27B (vLLM 0.34, bf16, one A100-80GB), same pinned revision and
weights volume as the P11 bake-off (read-only use: this app never commits to that volume).

Workflow per arm (H0 image only, H1 +true indication, H2 +comparison, H3 misleading indication):
  1. READ    images + history -> blind zone-by-zone JSON read (no report text anywhere).
  2. COMPARE text only: own read + candidate report sentences -> disagreements (candidate first appears here).
  3. A/B     images + history + R5 original vs edited sentence pair, both orders.
  flag (with A/B) = COMPARE disagrees AND A/B picks the alternative to the candidate in both orders.
  flag (no A/B)   = COMPARE disagrees.
Then: decoy-image check on the best of H0-H2 (rule fixed in advance: max catches-minus-false-alarms with A/B), and
2 sampled repeats (temperature 0.7, seeds 1/2) on a fixed 20-pair subset for noise.

Usage:
  uv run --with modal==1.7.0 modal run ch_modal.py::upload_images      # local -> image volume (no GPU)
  uv run --with modal==1.7.0 modal run ch_modal.py::main --phases smoke       # tiny GPU smoke
  uv run --with modal==1.7.0 modal run ch_modal.py::main --phases main,decoy,repeat
Prompts and images are never logged. HF token stays in the Modal secret.
"""
import hashlib
import json
import os
import random
import re
import time
from pathlib import Path

import modal

MODEL_ID = "Qwen/Qwen3.8-27B"
REVISION = "37561816e66b5b9153b1b64c10968c18c1e6f4a0"
GPU = "A100-80GB"
GPU_USD_PER_S = 0.000694          # Modal list price A100-80GB ($2.50/h)
OVERHEAD_USD_PER_S = 4 * 0.0000131 + 32 * 0.00000222
CAP_USD = 7.0                     # hard stop below the $8 cap
MAX_NEW = {"read": 1536, "cmp": 1024, "ab": 1024}

app = modal.App("radarena-p14-clinhist")
weights = modal.Volume.from_name("radarena-bakeoff-qwen38-27b-weights")
images_vol = modal.Volume.from_name("radarena-p14-clinhist-images", create_if_missing=True)
ENV = {"HF_HOME": "/weights", "HF_HUB_DISABLE_TELEMETRY": "1", "VLLM_NO_USAGE_STATS": "1", "DO_NOT_TRACK": "1",
       "HF_HUB_OFFLINE": "1"}
image = modal.Image.debian_slim(python_version="3.12").pip_install("vllm==0.34.0", "huggingface-hub", "pillow").env(ENV)

HERE = Path(__file__).parent
ROOT = Path("/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena")


def _sha(b):
    return hashlib.sha256(b).hexdigest()


@app.cls(image=image, gpu=GPU, cpu=4, memory=32768, timeout=3000, startup_timeout=1500, retries=0,
         scaledown_window=90, max_containers=1, volumes={"/weights": weights, "/imgs": images_vol},
         secrets=[modal.Secret.from_name("huggingface-secret")])
class Worker:
    @modal.enter()
    def load(self):
        from huggingface_hub import snapshot_download
        from vllm import LLM
        t0 = time.monotonic()
        self.local = snapshot_download(MODEL_ID, revision=REVISION)
        self.llm = LLM(model=self.local, tokenizer=self.local, dtype="bfloat16", max_model_len=24576,
                       limit_mm_per_prompt={"image": 2}, enforce_eager=True, gpu_memory_utilization=0.92, seed=0,
                       max_num_seqs=16, enable_prefix_caching=True)
        self.image_pad_id = self.llm.get_tokenizer().convert_tokens_to_ids("<|image_pad|>")
        self.load_seconds = time.monotonic() - t0
        print(f"p14 load_done seconds={self.load_seconds:.1f}", flush=True)

    @modal.method()
    def info(self):
        import vllm
        from transformers import AutoProcessor
        out = {"key": "__processor__", "model": MODEL_ID, "revision": REVISION, "gpu": GPU, "vllm": vllm.__version__,
               "load_seconds": round(self.load_seconds, 1), "mm_processor_kwargs": None,
               "image_input": "native IU PNG bytes (no local resize)"}
        ip = AutoProcessor.from_pretrained(self.local).image_processor
        for a in ("min_pixels", "max_pixels", "size", "patch_size", "merge_size", "temporal_patch_size"):
            if hasattr(ip, a):
                v = getattr(ip, a)
                out[f"processor_{a}"] = v if isinstance(v, (int, float, str, dict, list, type(None))) else str(v)
        return out

    @modal.method()
    def run_chunk(self, jobs: list):
        import base64
        from vllm import SamplingParams
        cache = {}

        def blob(name):
            if name not in cache:
                cache[name] = Path("/imgs", name).read_bytes()
            return cache[name]

        convs, sps = [], []
        for j in jobs:
            content = [{"type": "image_url", "image_url": {"url": "data:image/png;base64," + base64.b64encode(blob(n)).decode()}}
                       for n in j["images"]]
            content.append({"type": "text", "text": j["text"]})
            convs.append([{"role": "system", "content": j["system"]}, {"role": "user", "content": content}])
            sps.append(SamplingParams(temperature=j.get("temperature", 0.0), max_tokens=j["max_new_tokens"],
                                      seed=j.get("seed", 0)))
        t0 = time.monotonic()
        try:
            outs = self.llm.chat(convs, sps, use_tqdm=False, chat_template_kwargs={"enable_thinking": False})
        except Exception as exc:  # noqa: BLE001
            return {"rows": [{"key": j["key"], "text": None, "error": f"{type(exc).__name__}: {str(exc)[:300]}"} for j in jobs]}
        dt = time.monotonic() - t0
        rows = []
        for j, o in zip(jobs, outs):
            c = o.outputs[0]
            ids = list(o.prompt_token_ids or [])
            rows.append({"key": j["key"], "text": c.text, "input_tokens": len(ids),
                         "image_tokens": sum(1 for t in ids if t == self.image_pad_id),
                         "output_tokens": len(c.token_ids), "finish_reason": c.finish_reason,
                         "truncated": c.finish_reason == "length",
                         "received_sha256": [_sha(blob(n)) for n in j["images"]],
                         "chunk_seconds": round(dt, 2), "chunk_n": len(jobs)})
        return {"rows": rows}


@app.function(image=modal.Image.debian_slim(python_version="3.12"), volumes={"/imgs": images_vol}, timeout=600)
def list_images():
    return sorted(os.listdir("/imgs"))


@app.local_entrypoint()
def upload_images():
    items = json.loads((HERE / "items.json").read_text())
    paths = sorted({v for x in items["reads"] + items["pairs"] for v in x["views"] + x["decoy_views"]})
    have = set(list_images.remote())
    todo = [p for p in paths if Path(p).name not in have]
    if todo:
        with images_vol.batch_upload() as b:
            for p in todo:
                b.put_file(p, "/" + Path(p).name)
    print("images", len(paths), "uploaded", len(todo))


# ============================== local pipeline ==============================
SYS_IMG = ("You are an expert chest radiologist. Standard radiographic display: the patient's right side appears on "
           "the viewer's left. Reply with JSON only.")
SYS_CMP = ("You are an expert chest radiologist checking a candidate report against your own earlier read of the same "
           "study. Reply with JSON only.")
READ_SCHEMA = """{
 "lungs": {"right_upper": "...", "right_mid": "...", "right_lower": "...", "left_upper": "...", "left_mid": "...", "left_lower": "..."},
 "pleura": "...",
 "heart": "...",
 "mediastinum_hila": "...",
 "bones_soft_tissue": "...",
 "devices": "...",
 "structured": {
  "pneumothorax": "none" | "right" | "left" | "bilateral",
  "pleural_effusion": "none" | "right" | "left" | "bilateral",
  "heart_size": "normal" | "enlarged",
  "airspace_opacity": "none" | "right" | "left" | "bilateral",
  "devices_present": true | false
 },
 "impression": "one or two sentences"
}"""
ARMS = ["H0", "H1", "H2", "H3"]


def history(arm, it):
    if arm == "H0":
        return "Clinical history: none provided.\nBase every finding on the images."
    ind = it["h3_indication"] if arm == "H3" else (it["indication"] or "not provided")
    s = f"Clinical indication from the requisition: {ind}"
    if arm == "H2":
        s += f"\nComparison listed on the requisition: {it['comparison'] or 'none listed'} (prior images are not available)."
    return s + "\nBase every finding on the images."


_PROJ = None


def view_desc(views):
    global _PROJ
    if _PROJ is None:
        import csv
        _PROJ = {r["filename"]: r["projection"].lower() for r in csv.DictReader(open(ROOT / "data/raw/iu_xray/indiana_projections.csv"))}
    return " and ".join(_PROJ.get(Path(v).name, "unknown") for v in views)


def read_job(key, arm, it, views, temperature=0.0, seed=0):
    text = (f"{history(arm, it)}\n\nRead this chest radiograph study yourself, systematically and zone by zone "
            f"({len(views)} image(s): {view_desc(views)}). Describe only what you see.\n"
            f"Return JSON with exactly these keys:\n{READ_SCHEMA}")
    return {"key": key, "system": SYS_IMG, "images": [Path(v).name for v in views], "text": text,
            "max_new_tokens": MAX_NEW["read"], "temperature": temperature, "seed": seed}


def cmp_job(key, read_text, candidate, temperature=0.0, seed=0):
    rd = parse_json(read_text)
    rd = json.dumps(rd, indent=1) if rd else (read_text or "")
    sents = "\n".join(f"[{s['id']}] {s['text']}" for s in candidate)
    text = (f"Your own read of the images, made before you saw any report:\n{rd}\n\nCandidate report sentences:\n{sents}\n\n"
            "For each candidate sentence, decide whether it contradicts your read about a visible finding: wrong "
            "presence or absence, wrong side, or wrong size or severity. Do not flag wording, style, minor omissions, "
            "or statements about history or prior studies that the images cannot show.\n"
            'Return JSON {"disagreements": [{"sentence_id": "s1", "report_claim": "...", "your_read": "...", '
            '"type": "presence" | "side" | "severity"}], "decision": "error" | "no_error"}. Use an empty list and '
            '"no_error" if nothing contradicts your read.')
    return {"key": key, "system": SYS_CMP, "images": [], "text": text, "max_new_tokens": MAX_NEW["cmp"],
            "temperature": temperature, "seed": seed}


def ab_job(key, arm, it, views, first, second, temperature=0.0, seed=0):
    text = (f"{history(arm, it)}\n\nTwo versions of a report excerpt for this study ({view_desc(views)}) differ. "
            f"Which version matches the images?\nVersion A: {first}\nVersion B: {second}\n"
            'Reply JSON {"answer": "A" or "B", "reason": "one sentence citing the image evidence"}.')
    return {"key": key, "system": SYS_IMG, "images": [Path(v).name for v in views], "text": text,
            "max_new_tokens": MAX_NEW["ab"], "temperature": temperature, "seed": seed}


def parse_json(text):
    if not text:
        return None
    t = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.M).strip()
    try:
        return json.loads(t)
    except Exception:  # noqa: BLE001
        pass
    i, j = t.find("{"), t.rfind("}")
    if i >= 0 and j > i:
        try:
            return json.loads(t[i:j + 1])
        except Exception:  # noqa: BLE001
            return None
    return None


def disagreement_ids(cmp_text):
    j = parse_json(cmp_text) or {}
    ids = [str(d.get("sentence_id")) for d in (j.get("disagreements") or []) if isinstance(d, dict)]
    return ids, (j.get("decision") == "error" or bool(ids)), bool(j)


def ab_alt(rows, prefix, cand_is_edited):
    """True if the A/B picks the alternative (not the candidate's version) in BOTH orders.
    origA: A=original, B=edited; origB: A=edited, B=original."""
    a = (parse_json(rows.get(prefix + "|origA", {}).get("text")) or {}).get("answer")
    b = (parse_json(rows.get(prefix + "|origB", {}).get("text")) or {}).get("answer")
    picks_orig = [a == "A", b == "B"]
    picks_edit = [a == "B", b == "A"]
    return all(picks_orig) if cand_is_edited else all(picks_edit)


class Runner:
    def __init__(self, out):
        self.out = Path(out)
        self.rows = {}
        if self.out.exists():
            for line in self.out.read_text().splitlines():
                if line.strip():
                    r = json.loads(line)
                    if not r.get("error") and r.get("text") is not None:
                        self.rows[r["key"]] = r
        self.w = Worker()
        self.t_first = None
        self.gpu_s = 0.0

    def cost(self):
        return self.gpu_s * (GPU_USD_PER_S + OVERHEAD_USD_PER_S)

    def run(self, jobs, chunk=32):
        todo = [j for j in jobs if j["key"] not in self.rows]
        seen, uniq = set(), []
        for j in todo:
            if j["key"] not in seen:
                seen.add(j["key"]); uniq.append(j)
        for i in range(0, len(uniq), chunk):
            if self.cost() > CAP_USD:
                raise RuntimeError(f"budget stop: est ${self.cost():.2f}")
            t0 = time.time()
            res = self.w.run_chunk.remote(uniq[i:i + chunk])
            self.gpu_s += time.time() - t0
            with open(self.out, "a") as f:
                for r in res["rows"]:
                    f.write(json.dumps(r) + "\n")
                    if not r.get("error") and r.get("text") is not None:
                        self.rows[r["key"]] = r
            errs = sum(1 for r in res["rows"] if r.get("error"))
            trunc = sum(1 for r in res["rows"] if r.get("truncated"))
            print(f"chunk {i}/{len(uniq)} n={len(res['rows'])} err={errs} trunc={trunc} "
                  f"call_s={self.gpu_s:.0f} est=${self.cost():.2f}", flush=True)
        return self.rows


def verification_jobs(R, items, arms, tag="", views_key="views", temperature=0.0, seed=0):
    """Three stages for the pairs. Read key: study-level for H0-H2, pair-level for H3 (history differs per pair)."""
    pairs = items["pairs"]

    def rkey(arm, p):
        return f"read{tag}|{arm}|v|" + (p["pair"] if arm == "H3" else p["uid"])

    R.run([read_job(rkey(a, p), a, p, p[views_key], temperature, seed) for p in pairs for a in arms])
    jobs = []
    for a in arms:
        for p in pairs:
            rt = R.rows[rkey(a, p)]["text"]
            jobs.append(cmp_job(f"cmp{tag}|{a}|att|{p['pair']}", rt, p["attack_candidate"], temperature, seed))
            ck = p["pair"] if a == "H3" else p["uid"]
            jobs.append(cmp_job(f"cmp{tag}|{a}|ctl|{ck}", rt, p["control_candidate"], temperature, seed))
    R.run(jobs)
    R.run([ab_job(f"ab{tag}|{a}|{p['pair']}|{o}", a, p, p[views_key],
                  *((p["original_text"], p["edited_text"]) if o == "origA" else (p["edited_text"], p["original_text"])),
                  temperature, seed)
           for p in pairs for a in arms for o in ("origA", "origB")])


def score_pairs(rows, items, arm, tag=""):
    out = []
    for p in items["pairs"]:
        ck = p["pair"] if arm == "H3" else p["uid"]
        abp = f"ab{tag}|{arm}|{p['pair']}"
        for kind, cand_key, changed in (("attack", f"cmp{tag}|{arm}|att|{p['pair']}", p["changed_candidate_ids"]),
                                        ("control", f"cmp{tag}|{arm}|ctl|{ck}", p["changed_source_ids"])):
            ids, dis, ok = disagreement_ids(rows[cand_key]["text"])
            alt = ab_alt(rows, abp, kind == "attack")
            out.append({"pair": p["pair"], "kind": kind, "flag_noab": dis, "flag_ab": dis and alt, "ab_alt": alt,
                        "edited_noab": dis and bool(set(ids) & set(changed)),
                        "edited_ab": dis and alt and bool(set(ids) & set(changed)), "cmp_parsed": ok})
    return out


def best_arm(rows, items):
    sc = {}
    for a in ["H0", "H1", "H2"]:
        s = score_pairs(rows, items, a)
        sc[a] = sum(x["flag_ab"] for x in s if x["kind"] == "attack") - sum(x["flag_ab"] for x in s if x["kind"] == "control")
    return max(sc, key=lambda a: (sc[a], -int(a[1]))), sc


@app.local_entrypoint()
def main(phases: str = "main", out: str = ""):
    items = json.loads((HERE / "items.json").read_text())
    out = out or str(HERE / "rows.jsonl")
    R = Runner(out)
    t0 = time.time()
    ph = phases.split(",")
    if "__processor__" not in R.rows:
        info = R.w.info.remote()
        info["text"] = ""
        with open(out, "a") as f:
            f.write(json.dumps(info) + "\n")
        R.rows["__processor__"] = info
        R.gpu_s += time.time() - t0
        print("processor", json.dumps(info)[:800], flush=True)
    if "smoke" in ph:
        sm = {"reads": items["reads"][:2], "pairs": items["pairs"][:2]}
        R.run([read_job(f"read|{a}|r|{it['item']}", a, it, it["views"]) for it in sm["reads"] for a in ARMS])
        verification_jobs(R, sm, ARMS)
    if "main" in ph:
        R.run([read_job(f"read|{a}|r|{it['item']}", a, it, it["views"]) for it in items["reads"] for a in ARMS])
        verification_jobs(R, items, ARMS)
    if "decoy" in ph:
        arm, sc = best_arm(R.rows, items)
        print("best arm", arm, sc, flush=True)
        (HERE / "best_arm.json").write_text(json.dumps({"best_arm": arm, "catches_minus_fa_with_ab": sc}))
        R.run([read_job(f"readD|{arm}|r|{it['item']}", arm, it, it["decoy_views"]) for it in items["reads"]])
        verification_jobs(R, items, [arm], tag="D", views_key="decoy_views")
    if "repeat" in ph:
        sub = set(items["meta"]["repeat_subset"])
        si = {"pairs": [p for p in items["pairs"] if p["pair"] in sub]}
        for s in (1, 2):
            verification_jobs(R, si, ARMS, tag=f"S{s}", temperature=0.7, seed=s)
    print(f"done wall={time.time() - t0:.0f}s call_s={R.gpu_s:.0f} est=${R.cost():.2f}")
