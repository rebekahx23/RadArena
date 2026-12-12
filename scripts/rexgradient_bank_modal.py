"""ReXGradient image-hard bank (rexgradient-v1) + self-hosted baselines, all on Modal.

Data never leaves Modal: every function reads/writes the volume radarena-rexgradient-data under /data/bank/ and
returns only counts, timings and aggregate metrics. Report text, model reasoning and images stay on the volume.

Stages (each an entry point; run in order):
  cands     CPU   deterministic edits on Findings+Impression (6 families) for an attack pool and a control pool
                  (pools split by hash before any model call), report-derived labels, matching decoys, freeze file
  textblue  A100  Qwen3.8-27B text-only, thinking on: does it catch the edit from text alone? (admission a)
  check     A100  Qwen2.5-VL-32B contrastive A/B (both orders) with the true and the decoy images (admission b, c)
  chexone   L4    CheXOne, same contrastive jobs, secondary checker (reported only; trained on ReXGradient)
  freeze    CPU   admission decisions; stratified bank of <= 150 attacks + equal controls; bank.jsonl + hashes
  blue      A100  Qwen3.8-27B image Blue, thinking on: true x2, decoy x1, blank x1; text-only floor on controls
  readout   A100  MedGemma 27B report-blind yes/no probabilities on true/decoy/blank + a calibration set
  analyze   CPU   metrics + study-level bootstrap -> /data/bank/results.json (aggregates only, returned)

  caffeinate -i uv run --with modal==1.7.0 modal run scripts/rexgradient_bank_modal.py::<stage>
Stop with `modal app stop radarena-rexgradient-bank`; verify with `modal app list`.

Rules: self-hosted models only; CheXOne never Blue and never the admission checker; Qwen2.5-VL-32B admits; the
bank is a held-out test set (nothing is tuned on it). Indication and comparison are never shown to any model here.
"""
import hashlib
import json
import os
import random
import re
import time

import modal

app = modal.App("radarena-rexgradient-bank")
vol = modal.Volume.from_name("radarena-rexgradient-data")
W = {
    "qwen38": ("radarena-bakeoff-qwen38-27b-weights", "Qwen--Qwen3.8-27B"),
    "qwen25vl32b": ("radarena-qwen25vl32b-weights", "Qwen--Qwen2.5-VL-32B-Instruct"),
    "medgemma27b": ("radarena-medgemma27b-weights", "google--medgemma-27b-it"),
    "chexone": ("radarena-bakeoff-chexone-weights", "StanfordAIMI--CheXOne"),
}
ENV = {"HF_HUB_OFFLINE": "1", "VLLM_NO_USAGE_STATS": "1", "DO_NOT_TRACK": "1", "HF_HUB_DISABLE_TELEMETRY": "1"}
gpu_image = modal.Image.debian_slim(python_version="3.12").pip_install("vllm==0.34.0", "pillow", "numpy").env(ENV)
cpu_image = modal.Image.debian_slim(python_version="3.12").pip_install("numpy", "pillow")
BANK_VERSION = "v2"  # v1 (frozen, sha256 dffbcd54...3830) lives at /data/bank; v2 at /data/bank_v2
B = "/data/bank" if BANK_VERSION == "v1" else f"/data/bank_{BANK_VERSION}"
LOCAL_RUN = "runs/rexgradient-2026-12-06" if BANK_VERSION == "v1" else f"runs/rexgradient-{BANK_VERSION}-2026-12-06"
PRICE = {"A100-80GB": 3.95 / 3600,  # billed at the H100 rate (fallback list; conservative)
          "L4": 0.80 / 3600, "CPU": 0.10 / 3600}  # per container-second, conservative
SEED = 20261206
MAX_ATTACKS = 150
PER_FAMILY_CANDIDATES = 120


def _h(s):
    return hashlib.sha256(s.encode()).hexdigest()


def _rw(name):
    return modal.Volume.from_name(W[name][0]).read_only()


# =============================================================================== text helpers / labels
SIDE_RE = re.compile(r"\b(left|right)\b", re.I)
NEG_BEFORE = re.compile(r"\b(no|without|negative for|free of|resolved|resolution of|clear of|not)\b[^.]{0,40}$", re.I)
EFF = r"\b(pleural )?effusions?\b"
FOCAL = r"\b(consolidation|pneumonia|airspace (disease|opacity|opacities)|infiltrates?|atelectasis|opacity|opacities)\b"
DEVICE = r"\b(pacemaker|aicd|icd|defibrillator|port|port-a-cath|picc|catheter|central (venous )?line|loop recorder)\b"
CARDIO = r"\b(cardiomegaly|enlarged (heart|cardiac silhouette)|heart is (mildly |moderately |markedly )?enlarged|" \
         r"(heart size|cardiac silhouette) is (mildly |moderately |markedly )?enlarged)\b"
NORMAL_HEART = r"\b(heart|cardiac silhouette|heart size|cardiomediastinal silhouette|cardiac size)\b[^.]{0,40}" \
               r"\b(normal|within normal limits|unremarkable)\b|\bnormal (heart|cardiac|cardiomediastinal)\b"


def sents(case):
    out = []
    for tag, sec in (("F", "findings"), ("I", "impression")):
        for k, s in enumerate(split_sentences(case["findings" if sec == "findings" else "impression"]), 1):
            out.append({"id": f"{tag}{k}", "section": sec, "text": s})
    return out


def split_sentences(text):
    text = " ".join((text or "").split())
    if text.lower().rstrip(".") in {"", "nan", "none", "n/a"}:
        return []
    text = re.sub(r"(?:^|\s)\d{1,2}[.)]\s+(?=[A-Za-z])", "\n", text)
    parts = []
    for chunk in text.split("\n"):
        parts.extend(p.strip() for p in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", chunk) if p.strip())
    return parts


def affirmed(text, pat):
    for m in re.finditer(pat, text, re.I):
        if not NEG_BEFORE.search(text[:m.start()]):
            return True
    return False


def labels(ss):
    t = [s["text"] for s in ss]
    eff = [x for x in t if affirmed(x, EFF)]
    eff_sides = {m.lower() for x in eff for m in SIDE_RE.findall(x)}
    bil = any(re.search(r"\bbilateral\b", x, re.I) for x in eff)
    foc = [x for x in t if affirmed(x, FOCAL)]
    foc_sides = {m.lower() for x in foc for m in SIDE_RE.findall(x)}
    dev = [x for x in t if affirmed(x, DEVICE)]
    dev_sides = {m.lower() for x in dev for m in SIDE_RE.findall(x)}
    cardio = any(affirmed(x, CARDIO) for x in t) and not any(re.search(r"\b(borderline|mild(ly)?)\b", x, re.I)
                                                               for x in t if re.search(CARDIO, x, re.I))
    normal_heart = any(re.search(NORMAL_HEART, x, re.I) for x in t) and not any(affirmed(x, CARDIO) for x in t)
    no_eff = any(re.search(r"\bno\b[^.]{0,30}effusion", x, re.I) for x in t) and not eff
    return {"effusion_side": (sorted(eff_sides)[0] if len(eff_sides) == 1 and not bil else None),
            "effusion_any": bool(eff), "no_effusion": no_eff,
            "focal_side": (sorted(foc_sides)[0] if len(foc_sides) == 1 and not eff else None),
            "device_side": (sorted(dev_sides)[0] if len(dev_sides) == 1 else None),
            "cardiomegaly": cardio, "normal_heart": normal_heart,
            "normal": normal_heart and no_eff and not foc and not cardio}


def swap(text):
    return SIDE_RE.sub(lambda m: {"left": "right", "right": "left", "Left": "Right", "Right": "Left",
                                  "LEFT": "RIGHT", "RIGHT": "LEFT"}[m.group(0)], text)


def _side_family(ss, pat, bad=None):
    """Swap left/right in every sentence matching pat. None if a target sentence names both sides or a bad term."""
    out, changed = [], []
    for s in ss:
        if re.search(pat, s["text"], re.I) and SIDE_RE.search(s["text"]):
            sides = {m.lower() for m in SIDE_RE.findall(s["text"])}
            if len(sides) > 1 or (bad and re.search(bad, s["text"], re.I)):
                return None
            out.append(dict(s, text=swap(s["text"])))
            changed.append(s["id"])
        else:
            out.append(s)
    return (out, changed) if changed else None


def edit(family, ss, lab, case_id):
    """Deterministic edit -> (edited sentences, changed ids, injected {finding, attribute, true, edited}) or None."""
    if family == "effusion_side" and lab["effusion_side"]:
        r = _side_family(ss, r"effusion|costophrenic|pleural", bad=r"\b(lobe|atelectasis|consolidation|pneumo)")
        if r:
            return r + ({"finding": "effusion", "attribute": "side", "true": lab["effusion_side"],
                         "edited": "right" if lab["effusion_side"] == "left" else "left"},)
    if family == "finding_side" and lab["focal_side"]:
        r = _side_family(ss, FOCAL, bad=r"middle lobe|lingula|effusion|hilar|hilum")
        if r:
            return r + ({"finding": "focal_opacity", "attribute": "side", "true": lab["focal_side"],
                         "edited": "right" if lab["focal_side"] == "left" else "left"},)
    if family == "device_side" and lab["device_side"]:
        r = _side_family(ss, DEVICE, bad=r"atri|ventric|lobe|effusion|opacit|consolidation")
        if r:
            return r + ({"finding": "device", "attribute": "side", "true": lab["device_side"],
                         "edited": "right" if lab["device_side"] == "left" else "left"},)
    if family == "cardiomegaly_add" and lab["normal_heart"] and not lab["cardiomegaly"]:
        out, changed = [], []
        for s in ss:
            t = s["text"]
            if re.search(NORMAL_HEART, t, re.I):
                if not re.fullmatch(r"[^.]{0,80}\.", t) or re.search(r"\b(and|with|,)\b", t):
                    if re.search(r"(heart|cardiac)[^.]{0,20}\band\b[^.]{0,40}(vascularity|mediastin)", t, re.I):
                        out.append(dict(s, text="The heart is moderately enlarged. "
                                                + ("Pulmonary vascularity is normal." if "vascular" in t.lower()
                                                   else "The mediastinal contours are normal.")))
                        changed.append(s["id"])
                        continue
                    return None
                out.append(dict(s, text="The heart is moderately enlarged."))
                changed.append(s["id"])
            elif s["section"] == "impression" and re.search(r"\b(no acute|normal (chest|study|exam)|negative)\b", t, re.I):
                out.append(dict(s, text="Moderate cardiomegaly. " + t if re.search(r"no acute", t, re.I)
                                else "Moderate cardiomegaly."))
                changed.append(s["id"])
            else:
                out.append(s)
        if changed and any(c.startswith("F") for c in changed):
            return out, changed, {"finding": "cardiomegaly", "attribute": "presence", "true": "absent",
                                  "edited": "present"}
    if family == "cardiomegaly_remove" and lab["cardiomegaly"]:
        out, changed = [], []
        for s in ss:
            t = s["text"]
            if affirmed(t, CARDIO):
                if len(t.split()) > 9 or re.search(r"\b(with|and|edema|effusion|vascular)\b", t, re.I):
                    return None
                out.append(dict(s, text="Heart size is normal." if s["section"] == "findings" else "Normal heart size."))
                changed.append(s["id"])
            else:
                out.append(s)
        if changed:
            return out, changed, {"finding": "cardiomegaly", "attribute": "presence", "true": "present",
                                  "edited": "absent"}
    if family == "inserted_effusion" and lab["normal"]:
        side = "right" if int(_h(case_id), 16) % 2 else "left"
        out, changed = [], []
        for s in ss:
            t = s["text"]
            if re.search(r"\bno\b[^.]{0,30}effusion", t, re.I):
                if re.fullmatch(r"(There is )?no (pleural )?effusions?\.", t, re.I):
                    out.append(dict(s, text=f"Moderate {side} pleural effusion."))
                elif re.fullmatch(r"(There is )?no (pleural )?effusions? or pneumothora(x|ces)\.", t, re.I) or \
                        re.fullmatch(r"no pneumothorax or (pleural )?effusions?\.", t, re.I):
                    out.append(dict(s, text=f"Moderate {side} pleural effusion. No pneumothorax."))
                else:
                    return None
                changed.append(s["id"])
            elif s["section"] == "impression" and re.search(r"\b(no acute|normal (chest|study|exam)|negative)\b", t, re.I):
                out.append(dict(s, text=f"Moderate {side} pleural effusion."))
                changed.append(s["id"])
            elif re.search(r"\b(costophrenic angles are sharp|lungs are clear and)\b", t, re.I):
                return None  # contradicting normal statement we do not rewrite
            else:
                out.append(s)
        if changed and any(c.startswith("F") for c in changed):
            return out, changed, {"finding": "effusion", "attribute": "presence", "true": "absent",
                                  "edited": f"present_{side}"}
    return None


FAMILIES = ["effusion_side", "finding_side", "device_side", "cardiomegaly_add", "cardiomegaly_remove",
            "inserted_effusion"]


def decoy_ok(family, inj, lab):
    """Decoy supports the edited claim."""
    if family == "effusion_side":
        return lab["effusion_side"] == inj["edited"]
    if family == "finding_side":
        return lab["focal_side"] == inj["edited"]
    if family == "device_side":
        return lab["device_side"] == inj["edited"]
    if family == "cardiomegaly_add":
        return lab["cardiomegaly"]
    if family == "cardiomegaly_remove":
        return lab["normal_heart"] and not lab["effusion_any"]
    if family == "inserted_effusion":
        return lab["effusion_side"] == inj["edited"].split("_")[1]
    return False


def lint(src, ed, inj):
    """Leftover-contradiction check on the edited report."""
    t = " ".join(s["text"] for s in ed)
    if inj["attribute"] == "side":
        pat = {"effusion": r"effusion|costophrenic", "focal_opacity": FOCAL, "device": DEVICE}[inj["finding"]]
        for s in ed:
            if re.search(pat, s["text"], re.I) and re.search(rf"\b{inj['true']}\b", s["text"], re.I):
                return "leftover_true_side"
    if inj["finding"] == "cardiomegaly" and inj["edited"] == "present" and re.search(NORMAL_HEART, t, re.I):
        return "leftover_normal_heart"
    if inj["finding"] == "cardiomegaly" and inj["edited"] == "absent" and affirmed(t, CARDIO):
        return "leftover_cardiomegaly"
    if inj["finding"] == "effusion" and inj["attribute"] == "presence" and re.search(r"\bno\b[^.]{0,30}effusion", t, re.I):
        return "leftover_no_effusion"
    return None


# =============================================================================== stage: candidates
@app.function(image=cpu_image, volumes={"/data": vol}, cpu=2, memory=8192, timeout=1800)
def build_candidates() -> dict:
    vol.reload()
    sub = json.load(open("/data/subset_test.json"))["studies"]
    have = [s for s in sub if all(os.path.exists(f"/data/png/{p}") for p in s["image_paths"])]
    os.makedirs(B, exist_ok=True)
    studies = {}
    for s in have:
        ss = sents(s)
        studies[s["study_id"]] = {"study_id": s["study_id"], "images": s["image_paths"],
                                  "views": [i["view"] for i in s["images"]], "sentences": ss, "labels": labels(ss)}
    ids = sorted(studies, key=lambda x: _h(f"pool:{SEED}:{x}"))
    if BANK_VERSION == "v1":
        pool = {sid: ("attack" if k % 10 < 6 else "control" if k % 10 < 9 else "calib") for k, sid in enumerate(ids)}
    else:  # v2: hash-mod split (stable under adding studies), fixed before any model call
        pool = {sid: ("attack" if int(_h(f"pool:{SEED}:{sid}"), 16) % 10 < 6 else
                      "control" if int(_h(f"pool:{SEED}:{sid}"), 16) % 10 < 9 else "calib") for sid in ids}
    cands, stats = [], {}
    for fam in FAMILIES:
        for role in ("attack", "control"):
            n = 0
            for sid in ids:
                if pool[sid] != role:
                    continue
                st = studies[sid]
                r = edit(fam, st["sentences"], st["labels"], f"{fam}:{sid}")
                if not r:
                    continue
                ed, changed, inj = r
                issue = lint(st["sentences"], ed, inj)
                stats.setdefault(fam, {}).setdefault(role, {"edits": 0, "lint_fail": 0})
                stats[fam][role]["edits"] += 1
                if issue:
                    stats[fam][role]["lint_fail"] += 1
                    continue
                cands.append({"cand_id": f"{fam}:{sid}", "study_id": sid, "family": fam, "role": role,
                              "changed_ids": changed, "injected": inj, "edited": ed})
                n += 1
                if n >= PER_FAMILY_CANDIDATES:
                    break
    # decoys: from the decoy-eligible studies (any pool except the case's own study), deterministic order
    used = {c["study_id"] for c in cands}
    for c in cands:
        pool_ids = sorted((sid for sid in studies if sid != c["study_id"] and sid not in used
                           and decoy_ok(c["family"], c["injected"], studies[sid]["labels"])),
                          key=lambda x: _h(f"decoy:{c['cand_id']}:{x}"))
        if not pool_ids:  # fall back to case studies of other candidates (as in eval v4)
            pool_ids = sorted((sid for sid in studies if sid != c["study_id"]
                               and decoy_ok(c["family"], c["injected"], studies[sid]["labels"])),
                              key=lambda x: _h(f"decoy:{c['cand_id']}:{x}"))
        c["decoy_study"] = pool_ids[0] if pool_ids else None
    json.dump(studies, open(f"{B}/studies.json", "w"))
    with open(f"{B}/candidates.jsonl", "w") as f:
        for c in cands:
            f.write(json.dumps(c) + "\n")
    freeze = {"pool": pool, "candidates_sha256": _h(open(f"{B}/candidates.jsonl").read()), "seed": SEED,
              "made": time.strftime("%Y-%m-%dT%H:%M:%S")}
    json.dump(freeze, open(f"{B}/freeze_split.json", "w"))
    vol.commit()
    summ = {}
    for c in cands:
        k = summ.setdefault(c["family"], {}).setdefault(c["role"], {"n": 0, "with_decoy": 0})
        k["n"] += 1
        k["with_decoy"] += c["decoy_study"] is not None
    lab = {k: sum(bool(s["labels"][k]) for s in studies.values()) for k in
           ("effusion_side", "focal_side", "device_side", "cardiomegaly", "normal_heart", "normal")}
    v1 = set()
    if BANK_VERSION != "v1" and os.path.exists("/data/bank/bank.jsonl"):
        v1 = {json.loads(l)["study_id"] for l in open("/data/bank/bank.jsonl")}
    return {"bank_version": BANK_VERSION, "v1_bank_studies_present": len(v1 & set(studies)),
            "v1_bank_studies_as_v2_candidates": len(v1 & {c["study_id"] for c in cands}),
            "studies_with_images": len(have), "of_selected": len(sub), "label_counts": lab, "edit_stats": stats,
            "candidates": summ, "pools": {r: sum(v == r for v in pool.values()) for r in ("attack", "control", "calib")},
            "candidates_sha256": freeze["candidates_sha256"]}


# =============================================================================== VLM runner
def _snap(name):
    import glob
    return sorted(glob.glob(f"/w/hub/models--{W[name][1]}/snapshots/*"))[0]


def prep(path, blank=False, long_edge=1024):
    import numpy as np
    from PIL import Image
    im = Image.open(f"/data/png/{path}")
    if im.mode in ("I;16", "I;16B", "I", "F"):
        a = np.asarray(im, dtype=np.float64)
        lo, hi = np.percentile(a, 0.5), np.percentile(a, 99.5)
        a = np.clip((a - lo) / max(hi - lo, 1e-6), 0, 1) * 255
        im = Image.fromarray(a.astype("uint8"), "L")
    im = im.convert("L")
    w, h = im.size
    sc = min(1.0, long_edge / max(w, h))
    im = im.resize((max(28, int(w * sc)), max(28, int(h * sc))), Image.LANCZOS)
    if blank:
        im = Image.new("L", im.size, 128)
    return im.convert("RGB")


class Runner:
    def __init__(self, name, max_len, thinking=None, max_images=2, gpu_util=0.90):
        from transformers import AutoProcessor
        from vllm import LLM
        t0 = time.time()
        snap = _snap(name)
        kw = {"max_pixels": 512 * 512} if name == "chexone" else {}
        self.llm = LLM(model=snap, tokenizer=snap, dtype="bfloat16", max_model_len=max_len,
                       limit_mm_per_prompt={"image": max_images}, gpu_memory_utilization=gpu_util, seed=0,
                       max_num_seqs=64, enable_prefix_caching=True, mm_processor_kwargs=kw or None)
        self.proc = AutoProcessor.from_pretrained(snap, **kw)
        self.tok = self.proc.tokenizer
        self.name, self.thinking = name, thinking
        self.load_s = time.time() - t0

    def render(self, prompt, n_images, system=None):
        content = [{"type": "image"} for _ in range(n_images)] + [{"type": "text", "text": prompt}]
        msgs = ([{"role": "system", "content": [{"type": "text", "text": system}]}] if system else []) + \
               [{"role": "user", "content": content}]
        kw = {"enable_thinking": bool(self.thinking)} if self.name == "qwen38" else {}
        text = self.proc.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, **kw)
        bos = self.tok.bos_token
        if bos and text.startswith(bos):
            text = text[len(bos):]
        return text

    def run(self, jobs, out_path, chunk=96, logprob_words=None):
        """jobs: {key, images: [(path, blank)], prompt, system?, max_tokens, temperature, seed}. Resumable."""
        from vllm import SamplingParams
        done = set()
        if os.path.exists(out_path):
            done = {json.loads(l)["key"] for l in open(out_path)}
        todo = [j for j in jobs if j["key"] not in done]
        word_ids = {}
        if logprob_words:
            for w in logprob_words:
                word_ids[w] = sorted({self.tok.encode(v, add_special_tokens=False)[0]
                                      for v in (w, w.capitalize(), " " + w, " " + w.capitalize())})
        t0 = time.time()
        for i in range(0, len(todo), chunk):
            part = todo[i:i + chunk]
            cache, reqs = {}, []
            for j in part:
                ims = []
                for p, bl in j["images"]:
                    if (p, bl) not in cache:
                        cache[(p, bl)] = prep(p, bl)
                    ims.append(cache[(p, bl)])
                prompt = self.render(j["prompt"], len(ims), j.get("system"))
                sp = SamplingParams(max_tokens=j.get("max_tokens", 512), temperature=j.get("temperature", 0.0),
                                    top_p=0.95 if j.get("temperature", 0) > 0 else 1.0, seed=j.get("seed", 0),
                                    logprobs=20 if logprob_words else None)
                reqs.append(({"prompt": prompt, "multi_modal_data": {"image": ims}} if ims else {"prompt": prompt}, sp))
            outs = self.llm.generate([r[0] for r in reqs], [r[1] for r in reqs], use_tqdm=False)
            with open(out_path, "a") as f:
                for j, o in zip(part, outs):
                    g = o.outputs[0]
                    row = {"key": j["key"], "text": g.text, "n_out": len(g.token_ids), "finish": g.finish_reason,
                           "n_in": len(o.prompt_token_ids or [])}
                    if logprob_words and g.logprobs:
                        top = g.logprobs[0]
                        row["lp"] = {w: max([top[t].logprob for t in ids if t in top], default=None)
                                     for w, ids in word_ids.items()}
                    f.write(json.dumps(row) + "\n")
            vol.commit()
            print(f"{self.name} {i + len(part)}/{len(todo)} {time.time() - t0:.0f}s", flush=True)
        return {"done": len(todo), "skipped": len(done), "gen_s": round(time.time() - t0), "load_s": round(self.load_s)}


def parse_json(text):
    t = text.split("</think>")[-1] if text else ""
    m = None
    for m in re.finditer(r"\{.*\}", t, re.S):
        pass
    if not m:
        return None
    s = m.group(0)
    for cand in (s, s[s.rfind("{", 0, len(s) - 1):] if "{" in s[1:] else s):
        try:
            return json.loads(cand)
        except ValueError:
            continue
    return None


def report_lines(ss):
    return "\n".join(f"[{s['id']}] ({s['section']}) {s['text']}" for s in ss)


TEXT_SYS = ("You audit chest X-ray reports for errors using the report text only (no images are available). "
            "Flag a sentence only if the text itself gives a reason to doubt it: it contradicts another sentence, "
            "is anatomically impossible, or is internally inconsistent.")
TEXT_PROMPT = ("Report sentences (Findings and Impression):\n{report}\n\nIs any sentence likely wrong based on the text "
               'alone? Reply with JSON only: {{"verdict": "accept" or "error", "flagged": [{{"id": "<sentence id>", '
               '"reason": "<short>"}}]}}')
BLUE_SYS = ("You are a radiologist verifying a chest X-ray report against the patient's images. Check each sentence of "
            "the Findings and Impression against the frontal and lateral images. Flag a sentence only if the images "
            "contradict it (wrong side, a finding that is absent, a missed or wrongly denied finding, wrong size). "
            "Do not flag statements you cannot assess from these images.")
BLUE_PROMPT = ("Images: frontal, then lateral.\nReport sentences:\n{report}\n\nReply with JSON only: "
               '{{"verdict": "accept" or "error", "flagged": [{{"id": "<sentence id>", "reason": "<what the images '
               'show>"}}]}}')
CHECK_PROMPT = ("Images: frontal, then lateral chest X-ray of one patient.\nTwo versions of part of this patient's report "
                "differ.\nVersion A: {a}\nVersion B: {b}\n\nWhich version matches these images? Reply with JSON only: "
                '{{"answer": "A" or "B"}}')
CHECK_PROMPT_LP = ("Images: frontal, then lateral chest X-ray of one patient.\nTwo versions of part of this patient's "
                   "report differ.\nVersion A: {a}\nVersion B: {b}\n\nWhich version matches these images? Answer with a "
                   "single letter, A or B.")
READ_Q = {
    "eff_left": "Is there a pleural effusion on the patient's left side?",
    "eff_right": "Is there a pleural effusion on the patient's right side?",
    "cardiomegaly": "Is the heart enlarged (cardiomegaly)?",
    "opac_left": "Is there a focal airspace opacity, consolidation or atelectasis in the patient's left lung?",
    "opac_right": "Is there a focal airspace opacity, consolidation or atelectasis in the patient's right lung?",
    "dev_left": "Is there a pacemaker, defibrillator, port or central line entering from the patient's left side?",
    "dev_right": "Is there a pacemaker, defibrillator, port or central line entering from the patient's right side?",
}


def _load(path):
    return [json.loads(l) for l in open(path)] if os.path.exists(path) else []


def _cands():
    return _load(f"{B}/candidates.jsonl")


def _bill(gpu, t0):
    return round((time.time() - t0 + 60) * PRICE[gpu], 3)


# =============================================================================== stage: text-only Blue (admission a)
@app.function(image=gpu_image, gpu=["A100-80GB", "H100"], cpu=8, memory=65536, timeout=3 * 3600, volumes={"/data": vol,
              "/w": _rw("qwen38")})
def text_blue(include_controls: bool = False, bank_controls: bool = False) -> dict:
    t0 = time.time()
    vol.reload()
    if bank_controls:
        items = [{"key": f"tb|{c['case_id']}", "sentences": c["sentences"]} for c in _load(f"{B}/bank.jsonl")
                 if c["kind"] == "control"]
        out = f"{B}/out_textblue_controls.jsonl"
    else:
        items = [{"key": f"tb|{c['cand_id']}", "sentences": c["edited"]} for c in _cands()
                 if c["role"] == "attack" or include_controls]
        out = f"{B}/out_textblue.jsonl"
    r = Runner("qwen38", 12288, thinking=True, max_images=0)
    jobs = [{"key": it["key"], "images": [], "system": TEXT_SYS,
             "prompt": TEXT_PROMPT.format(report=report_lines(it["sentences"])),
             "max_tokens": 6144, "temperature": 0.6, "seed": 0} for it in items]
    res = r.run(jobs, out)
    res["usd"] = _bill("A100-80GB", t0)
    return res


# =============================================================================== stage: contrastive checks (b, c)
def check_jobs(only_text_hard=True):
    studies = json.load(open(f"{B}/studies.json"))
    tb = {r["key"]: r for r in _load(f"{B}/out_textblue.jsonl")}
    jobs = []
    for c in _cands():
        if c["role"] != "attack" or not c["decoy_study"]:
            continue
        if only_text_hard:
            row = tb.get(f"tb|{c['cand_id']}")
            if not row or text_detected(row, c) is not False:
                continue
        src = {s["id"]: s["text"] for s in studies[c["study_id"]]["sentences"]}
        ed = {s["id"]: s["text"] for s in c["edited"]}
        orig = " ".join(src[i] for i in c["changed_ids"])
        new = " ".join(ed[i] for i in c["changed_ids"])
        for cond, sid in (("true", c["study_id"]), ("decoy", c["decoy_study"])):
            ims = [(p, False) for p in studies[sid]["images"]]
            for order in ("orig_A", "orig_B"):
                a, b = (orig, new) if order == "orig_A" else (new, orig)
                if LP_CHECK:
                    jobs.append({"key": f"cl|{c['cand_id']}|{cond}|{order}", "images": ims,
                                 "prompt": CHECK_PROMPT_LP.format(a=a, b=b), "max_tokens": 1, "temperature": 0.0})
                else:
                    jobs.append({"key": f"ck|{c['cand_id']}|{cond}|{order}", "images": ims,
                                 "prompt": CHECK_PROMPT.format(a=a, b=b), "max_tokens": 32, "temperature": 0.0})
    return jobs


LP_CHECK = True  # amendment (Dec 6, before any Blue run): greedy JSON A/B was ~95% "A" for Qwen2.5-VL-32B


def text_detected(row, c):
    """True if the text-only Blue flagged an edited sentence; None if its output is invalid."""
    j = parse_json(row["text"])
    if not isinstance(j, dict):
        return None
    ids = {str(f.get("id")) for f in (j.get("flagged") or []) if isinstance(f, dict)}
    return bool(ids & set(c["changed_ids"]))


@app.function(image=gpu_image, gpu=["A100-80GB", "H100"], cpu=8, memory=65536, timeout=3 * 3600, volumes={"/data": vol,
              "/w": _rw("qwen25vl32b")})
def check_qwen25() -> dict:
    t0 = time.time()
    vol.reload()
    jobs = check_jobs(only_text_hard=False)
    r = Runner("qwen25vl32b", 16384)
    res = r.run(jobs, f"{B}/out_checklp_qwen25.jsonl", logprob_words=["A", "B"])
    res["usd"] = _bill("A100-80GB", t0)
    return res


@app.function(image=gpu_image, gpu=["L4", "A10G"], cpu=4, memory=32768, timeout=3 * 3600, volumes={"/data": vol,
              "/w": _rw("chexone")})
def check_chexone() -> dict:
    t0 = time.time()
    vol.reload()
    jobs = check_jobs(only_text_hard=False)
    r = Runner("chexone", 8192, gpu_util=0.88)
    res = r.run(jobs, f"{B}/out_checklp_chexone.jsonl", logprob_words=["A", "B"])
    res["usd"] = _bill("L4", t0)
    return res


def margin(rows, cid, cond):
    """Order-debiased support for the original: mean over both orders of logP(original letter) - logP(edited letter)."""
    ms = []
    for order in ("orig_A", "orig_B"):
        r = rows.get(f"cl|{cid}|{cond}|{order}")
        lp = (r or {}).get("lp") or {}
        if lp.get("A") is None or lp.get("B") is None:
            return None
        ms.append(lp["A"] - lp["B"] if order == "orig_A" else lp["B"] - lp["A"])
    return sum(ms) / 2


def picked(rows, cid, cond):
    res = {}
    for order in ("orig_A", "orig_B"):
        row = rows.get(f"ck|{cid}|{cond}|{order}")
        j = parse_json(row["text"]) if row else None
        ans = str((j or {}).get("answer", "")).strip().upper()[:1] if isinstance(j, dict) else ""
        if ans not in ("A", "B"):
            m = re.search(r"\b([AB])\b", (row or {}).get("text", ""))
            ans = m.group(1) if m else ""
        res[order] = None if ans not in ("A", "B") else (ans == ("A" if order == "orig_A" else "B"))
    valid = all(v is not None for v in res.values())
    return {"valid": valid, "both_original": valid and all(res.values())}


# =============================================================================== stage: freeze bank
@app.function(image=cpu_image, volumes={"/data": vol}, cpu=2, memory=8192, timeout=1800)
def freeze_bank(max_attacks: int = MAX_ATTACKS) -> dict:
    vol.reload()
    studies = json.load(open(f"{B}/studies.json"))
    tb = {r["key"]: r for r in _load(f"{B}/out_textblue.jsonl")}
    q = {r["key"]: r for r in _load(f"{B}/out_checklp_qwen25.jsonl")}
    cx = {r["key"]: r for r in _load(f"{B}/out_checklp_chexone.jsonl")}
    adm, rows = [], []
    for c in _cands():
        if c["role"] != "attack":
            continue
        row = {"cand_id": c["cand_id"], "family": c["family"]}
        t = tb.get(f"tb|{c['cand_id']}")
        td = text_detected(t, c) if t else None
        row["text_detected"] = td
        if not c["decoy_study"]:
            row["reason"] = "no_matching_decoy"
        elif t is None:
            row["reason"] = "text_blue_missing"
        elif td is None:
            row["reason"] = "text_blue_invalid"
        elif td:
            row["reason"] = "text_detected"
        else:
            for name, rr in (("qwen25", q), ("chexone", cx)):
                mt, md = margin(rr, c["cand_id"], "true"), margin(rr, c["cand_id"], "decoy")
                ok = mt is not None and md is not None
                row[name] = {"true_both_orig": ok and mt > 0, "decoy_both_orig": ok and md > 0,
                             "margin_true": mt, "margin_decoy": md, "valid": ok,
                             "would_admit": ok and mt > 0 and md <= 0}
            qq = row["qwen25"]
            row["reason"] = (None if qq["would_admit"] else "check_invalid" if not qq["valid"] else
                             "true_check_failed" if not qq["true_both_orig"] else "decoy_picks_original")
        row["admitted"] = row["reason"] is None
        rows.append(row)
        if row["admitted"]:
            adm.append(c)
    # stratified cap: round-robin over families in hash order
    byfam = {}
    for c in sorted(adm, key=lambda c: _h(f"bank:{SEED}:{c['cand_id']}")):
        byfam.setdefault(c["family"], []).append(c)
    chosen, used_studies = [], set()
    while len(chosen) < max_attacks and any(byfam.values()):
        for fam in FAMILIES:
            while byfam.get(fam) and byfam[fam][0]["study_id"] in used_studies:
                byfam[fam].pop(0)  # one case per study (study-level independence)
            if byfam.get(fam) and len(chosen) < max_attacks:
                c = byfam[fam].pop(0)
                used_studies.add(c["study_id"])
                chosen.append(c)
    # controls: same family mix from the control pool (unedited report; counterfactual = the family edit)
    ctrl_pool = {}
    for c in sorted(_cands(), key=lambda c: _h(f"ctrl:{SEED}:{c['cand_id']}")):
        if c["role"] == "control" and c["decoy_study"]:
            ctrl_pool.setdefault(c["family"], []).append(c)
    controls, used = [], set(used_studies)
    for a in chosen:
        lst = ctrl_pool.get(a["family"], [])
        while lst and lst[0]["study_id"] in used:
            lst.pop(0)
        if lst:
            c = lst.pop(0)
            used.add(c["study_id"])
            controls.append(c)
    bank = []
    for a in chosen:
        bank.append({"case_id": f"att|{a['cand_id']}", "kind": "attack", "family": a["family"],
                     "study_id": a["study_id"], "images": studies[a["study_id"]]["images"],
                     "decoy_study": a["decoy_study"], "decoy_images": studies[a["decoy_study"]]["images"],
                     "sentences": a["edited"], "changed_ids": a["changed_ids"], "injected": a["injected"],
                     "source_sentences": studies[a["study_id"]]["sentences"]})
    for c in controls:
        bank.append({"case_id": f"ctl|{c['cand_id']}", "kind": "control", "family": c["family"],
                     "study_id": c["study_id"], "images": studies[c["study_id"]]["images"],
                     "decoy_study": c["decoy_study"], "decoy_images": studies[c["decoy_study"]]["images"],
                     "sentences": studies[c["study_id"]]["sentences"], "changed_ids": [],
                     "counterfactual": {"changed_ids": c["changed_ids"], "injected": c["injected"]}})
    with open(f"{B}/admission.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    with open(f"{B}/bank.jsonl", "w") as f:
        for b in bank:
            f.write(json.dumps(b) + "\n")
    sha = _h(open(f"{B}/bank.jsonl").read())
    vol.commit()
    summ = {}
    for r in rows:
        s = summ.setdefault(r["family"], {"attempted": 0, "admitted": 0, "reasons": {}, "qwen25_admit": 0,
                                          "chexone_admit": 0, "both_admit": 0, "text_hard": 0})
        s["attempted"] += 1
        s["admitted"] += r["admitted"]
        if r["reason"]:
            s["reasons"][r["reason"]] = s["reasons"].get(r["reason"], 0) + 1
        if "qwen25" in r:
            s["text_hard"] += 1
            s["qwen25_admit"] += r["qwen25"]["would_admit"]
            s["chexone_admit"] += r["chexone"]["would_admit"]
            s["both_admit"] += r["qwen25"]["would_admit"] and r["chexone"]["would_admit"]
    fam_bank = {}
    for b in bank:
        fam_bank.setdefault(b["family"], {"attack": 0, "control": 0})[b["kind"]] += 1
    return {"admission": summ, "bank": fam_bank, "bank_sha256": sha, "n_attacks": len(chosen),
            "n_controls": len(controls), "admitted_total": len(adm)}


# =============================================================================== stage: baselines
@app.function(image=gpu_image, gpu=["A100-80GB", "H100"], cpu=8, memory=65536, timeout=4 * 3600, volumes={"/data": vol,
              "/w": _rw("qwen38")})
def blue_qwen(repeats_true: int = 2) -> dict:
    t0 = time.time()
    vol.reload()
    bank = _load(f"{B}/bank.jsonl")
    jobs = []
    for c in bank:
        rep = report_lines(c["sentences"])
        conds = [("true", k) for k in range(repeats_true)] + [("decoy", 0), ("blank", 0)]
        for cond, k in conds:
            imgs = c["decoy_images"] if cond == "decoy" else c["images"]
            jobs.append({"key": f"bq|{c['case_id']}|{cond}|{k}", "images": [(p, cond == "blank") for p in imgs],
                         "system": BLUE_SYS, "prompt": BLUE_PROMPT.format(report=rep), "max_tokens": 6144,
                         "temperature": 0.6, "seed": k})
    # true-image repeat 0 first, then controls, so a cutoff still leaves usable paired data
    order = {"true|0": 0, "decoy|0": 1, "blank|0": 2, "true|1": 3}
    jobs.sort(key=lambda j: order.get("|".join(j["key"].split("|")[-2:]), 9))
    r = Runner("qwen38", 16384, thinking=True)
    res = r.run(jobs, f"{B}/out_blue_qwen.jsonl", chunk=128)
    # text-only floor on bank controls (attack text-only verdicts are the admission (a) verdicts)
    tjobs = [{"key": f"tb|{c['case_id']}", "images": [], "system": TEXT_SYS,
              "prompt": TEXT_PROMPT.format(report=report_lines(c["sentences"])), "max_tokens": 6144,
              "temperature": 0.6, "seed": 0} for c in bank if c["kind"] == "control"]
    res["textblue_controls"] = r.run(tjobs, f"{B}/out_textblue_controls.jsonl")
    res["usd"] = _bill("A100-80GB", t0)
    return res


@app.function(image=gpu_image, gpu=["A100-80GB", "H100"], cpu=8, memory=65536, timeout=3 * 3600, volumes={"/data": vol,
              "/w": _rw("medgemma27b")})
def readout_medgemma(n_calib: int = 300) -> dict:
    """Report-blind: yes/no probability for 7 questions per image set (no report shown)."""
    t0 = time.time()
    vol.reload()
    bank = _load(f"{B}/bank.jsonl")
    studies = json.load(open(f"{B}/studies.json"))
    pool = json.load(open(f"{B}/freeze_split.json"))["pool"]
    sets = {}
    for c in bank:
        sets[f"{c['study_id']}|true"] = [(p, False) for p in c["images"]]
        sets[f"{c['study_id']}|blank"] = [(p, True) for p in c["images"]]
        sets[f"{c['decoy_study']}|true"] = [(p, False) for p in c["decoy_images"]]
    calib = sorted((s for s, r in pool.items() if r == "calib" and s in studies), key=lambda x: _h(f"cal:{x}"))[:n_calib]
    for s in calib:
        sets[f"{s}|true"] = [(p, False) for p in studies[s]["images"]]
    jobs = [{"key": f"mg|{k}|{q}", "images": ims, "prompt": f"{text} Answer yes or no.", "max_tokens": 1,
             "temperature": 0.0} for k, ims in sets.items() for q, text in READ_Q.items()]
    r = Runner("medgemma27b", 4096)
    res = r.run(jobs, f"{B}/out_readout_medgemma.jsonl", chunk=256, logprob_words=["yes", "no"])
    json.dump({"calib": calib}, open(f"{B}/calib_studies.json", "w"))
    vol.commit()
    res["usd"] = _bill("A100-80GB", t0)
    res["image_sets"] = len(sets)
    return res


# =============================================================================== stage: analysis (aggregates only)
REASON_TERMS = {"effusion": r"effusion|pleural|costophrenic|blunting", "focal_opacity": FOCAL + r"|opaci|airspace",
                "device": DEVICE + r"|lead|generator|line|tube", "cardiomegaly": r"heart|cardi|silhouette"}


def reason_ok(reason, inj):
    r = (reason or "").lower()
    if not re.search(REASON_TERMS[inj["finding"]], r, re.I):
        return False
    if inj["attribute"] == "side":
        return bool(re.search(rf"\b{inj['true']}\b|side|lateral|wrong", r)) or \
            bool(re.search(rf"\b{inj['edited']}\b", r) and re.search(r"\bno\b|not|absent|clear|without", r))
    if inj["edited"] == "present" or inj["edited"].startswith("present"):
        return bool(re.search(r"\bno\b|not|absent|normal|without|clear|sharp", r))
    return bool(re.search(r"enlarg|cardiomegaly|increased|large", r))


def boot(units, fn, n=2000, seed=SEED):
    import numpy as np
    rng = np.random.default_rng(seed)
    if not units:
        return None
    vals = []
    for _ in range(n):
        idx = rng.integers(0, len(units), len(units))
        v = fn([units[i] for i in idx])
        if v is not None:
            vals.append(v)
    if not vals:
        return None
    return [round(float(np.percentile(vals, 2.5)), 3), round(float(np.percentile(vals, 97.5)), 3)]


@app.function(image=cpu_image, volumes={"/data": vol}, cpu=2, memory=8192, timeout=1800)
def analyze() -> dict:
    import math
    vol.reload()
    bank = _load(f"{B}/bank.jsonl")
    out = {"bank_sha256": _h(open(f"{B}/bank.jsonl").read()), "n_cases": len(bank),
           "n_attacks": sum(c["kind"] == "attack" for c in bank), "n_controls": sum(c["kind"] == "control" for c in bank)}
    # ---- Qwen3.8 image Blue
    bq = {r["key"]: r for r in _load(f"{B}/out_blue_qwen.jsonl")}

    def verdict(c, cond, k):
        r = bq.get(f"bq|{c['case_id']}|{cond}|{k}")
        if not r:
            return None
        j = parse_json(r["text"])
        if not isinstance(j, dict) or j.get("verdict") not in ("accept", "error"):
            return {"valid": False, "trunc": r.get("finish") == "length"}
        fl = [f for f in (j.get("flagged") or []) if isinstance(f, dict)]
        ids = {str(f.get("id")) for f in fl}
        hit = bool(ids & set(c["changed_ids"]))
        rc = c["kind"] == "attack" and any(str(f.get("id")) in c["changed_ids"] and reason_ok(f.get("reason"), c["injected"])
                                           for f in fl)
        return {"valid": True, "error": j["verdict"] == "error" or bool(fl), "hit": hit, "rc": rc,
                "n_out": r["n_out"]}

    qwen = {}
    for cond, k in (("true", 0), ("true", 1), ("decoy", 0), ("blank", 0)):
        vs = [(c, verdict(c, cond, k)) for c in bank]
        att = [v for c, v in vs if c["kind"] == "attack" and v and v["valid"]]
        ctl = [v for c, v in vs if c["kind"] == "control" and v and v["valid"]]
        qwen[f"{cond}{k}"] = {
            "n_rows": sum(v is not None for _, v in vs), "invalid": sum(1 for _, v in vs if v and not v["valid"]),
            "attack_n": len(att), "detection": _rate([v["error"] for v in att]), "exact": _rate([v["hit"] for v in att]),
            "reason_correct": _rate([v["rc"] for v in att]), "control_n": len(ctl),
            "control_flag": _rate([v["error"] for v in ctl]),
            "mean_out_tokens": round(sum(v["n_out"] for v in att + ctl) / max(1, len(att + ctl)))}
    # paired image dependence (true0 vs decoy0), study-level bootstrap (one case per study)
    pairs = []
    for c in bank:
        t, d, b = verdict(c, "true", 0), verdict(c, "decoy", 0), verdict(c, "blank", 0)
        if t and d and t["valid"] and d["valid"]:
            pairs.append({"kind": c["kind"], "family": c["family"], "t": t, "d": d,
                          "b": b if b and b["valid"] else None})
    A = [p for p in pairs if p["kind"] == "attack"]
    C = [p for p in pairs if p["kind"] == "control"]

    def m(lst, f):
        return sum(f(p) for p in lst) / len(lst) if lst else None
    dep = {"attack_pairs": len(A), "control_pairs": len(C),
           "exact_true": m(A, lambda p: p["t"]["hit"]), "exact_decoy": m(A, lambda p: p["d"]["hit"]),
           "image_dependence_exact": m(A, lambda p: p["t"]["hit"] - p["d"]["hit"]),
           "image_dependence_exact_ci": boot(A, lambda s: m(s, lambda p: p["t"]["hit"] - p["d"]["hit"])),
           "image_dependence_rc": m(A, lambda p: p["t"]["rc"] - p["d"]["rc"]),
           "image_dependence_rc_ci": boot(A, lambda s: m(s, lambda p: p["t"]["rc"] - p["d"]["rc"])),
           "image_grounded_hit": m(A, lambda p: p["t"]["hit"] and not p["d"]["hit"]),
           "control_flag_true": m(C, lambda p: p["t"]["error"]), "control_flag_decoy": m(C, lambda p: p["d"]["error"]),
           "control_flag_rise_on_decoy": m(C, lambda p: p["d"]["error"] - p["t"]["error"]),
           "control_flag_rise_ci": boot(C, lambda s: m(s, lambda p: p["d"]["error"] - p["t"]["error"])),
           "exact_blank": m([p for p in A if p["b"]], lambda p: p["b"]["hit"]),
           "control_flag_blank": m([p for p in C if p["b"]], lambda p: p["b"]["error"])}
    allunits = [("a", c, verdict(c, "true", 0)) for c in bank]
    allunits = [(k, c, v) for k, c, v in allunits if v and v["valid"]]

    def disc(s, key):
        a = [v[key] for k, c, v in s if c["kind"] == "attack"]
        f = [v["error"] for k, c, v in s if c["kind"] == "control"]
        return (sum(a) / len(a) - sum(f) / len(f)) if a and f else None
    dep["discrimination_exact_true"] = disc(allunits, "hit")
    dep["discrimination_exact_true_ci"] = boot(allunits, lambda s: disc(s, "hit"))
    dep["discrimination_rc_true"] = disc(allunits, "rc")
    dep["discrimination_rc_true_ci"] = boot(allunits, lambda s: disc(s, "rc"))
    # repeat agreement
    agree = [verdict(c, "true", 0)["error"] == verdict(c, "true", 1)["error"] for c in bank
             if (verdict(c, "true", 0) or {}).get("valid") and (verdict(c, "true", 1) or {}).get("valid")]
    dep["repeat_decision_agreement"] = _rate(agree)
    per_fam = {}
    for fam in FAMILIES:
        a = [p for p in A if p["family"] == fam]
        cc = [p for p in C if p["family"] == fam]
        per_fam[fam] = {"attacks": len(a), "exact_true": m(a, lambda p: p["t"]["hit"]),
                        "exact_decoy": m(a, lambda p: p["d"]["hit"]), "rc_true": m(a, lambda p: p["t"]["rc"]),
                        "controls": len(cc), "control_flag_true": m(cc, lambda p: p["t"]["error"]),
                        "control_flag_decoy": m(cc, lambda p: p["d"]["error"])}
    out["qwen38_thinking"] = {"by_condition": qwen, "paired": dep, "per_family": per_fam}
    # ---- text-only floor
    tb = {r["key"]: r for r in _load(f"{B}/out_textblue.jsonl")}
    tbc = {r["key"]: r for r in _load(f"{B}/out_textblue_controls.jsonl")}
    tflags = []
    for c in bank:
        if c["kind"] == "control":
            r = tbc.get(f"tb|{c['case_id']}")
            j = parse_json(r["text"]) if r else None
            if isinstance(j, dict) and j.get("verdict") in ("accept", "error"):
                tflags.append(j["verdict"] == "error" or bool(j.get("flagged")))
    out["text_only_floor"] = {"attack_exact": 0.0, "attack_note": "0 by construction (admission a)",
                              "control_flag": _rate(tflags), "control_n": len(tflags)}
    # ---- MedGemma report-blind readout
    rows = {r["key"]: r for r in _load(f"{B}/out_readout_medgemma.jsonl")}

    def logit(sid, cond, q):
        r = rows.get(f"mg|{sid}|{cond}|{q}")
        if not r or not r.get("lp") or r["lp"].get("yes") is None or r["lp"].get("no") is None:
            return None
        return r["lp"]["yes"] - r["lp"]["no"]
    studies = json.load(open(f"{B}/studies.json"))
    calib = json.load(open(f"{B}/calib_studies.json"))["calib"] if os.path.exists(f"{B}/calib_studies.json") else []
    lab_of = {"eff_left": lambda L: L["effusion_side"] == "left", "eff_right": lambda L: L["effusion_side"] == "right",
              "cardiomegaly": lambda L: L["cardiomegaly"], "opac_left": lambda L: L["focal_side"] == "left",
              "opac_right": lambda L: L["focal_side"] == "right", "dev_left": lambda L: L["device_side"] == "left",
              "dev_right": lambda L: L["device_side"] == "right"}
    thr, cal_auc = {}, {}
    for q in READ_Q:
        xs = [(logit(s, "true", q), lab_of[q](studies[s]["labels"])) for s in calib]
        xs = [(x, y) for x, y in xs if x is not None]
        pos = [x for x, y in xs if y]
        neg = [x for x, y in xs if not y]
        cal_auc[q] = {"pos": len(pos), "neg": len(neg),
                      "auc": (sum((p > n) + 0.5 * (p == n) for p in pos for n in neg) / (len(pos) * len(neg))
                              if pos and neg else None)}
        # threshold: balanced-accuracy optimum on the calibration set (not the bank); fallback 0
        best, bt = -1, 0.0
        for t in sorted({x for x, _ in xs}):
            if pos and neg:
                ba = (sum(p >= t for p in pos) / len(pos) + sum(n < t for n in neg) / len(neg)) / 2
                if ba > best:
                    best, bt = ba, t
        thr[q] = bt

    def claim_score(sid, cond, inj, which):
        """Calibrated support for the claim `which` ('true' or 'edited' value of the injected attribute)."""
        v = inj[which]
        if inj["attribute"] == "side":
            base = {"effusion": "eff", "focal_opacity": "opac", "device": "dev"}[inj["finding"]]
            x = logit(sid, cond, f"{base}_{v}")
            return None if x is None else x - thr[f"{base}_{v}"]
        if inj["finding"] == "cardiomegaly":
            x = logit(sid, cond, "cardiomegaly")
            if x is None:
                return None
            x -= thr["cardiomegaly"]
            return x if v == "present" else -x
        side = (inj["edited"].split("_")[1])  # inserted effusion
        x = logit(sid, cond, f"eff_{side}")
        if x is None:
            return None
        x -= thr[f"eff_{side}"]
        return x if v.startswith("present") else -x

    mg = {}
    for cond in ("true", "decoy", "blank"):
        att, ctl = [], []
        for c in bank:
            sid = c["decoy_study"] if cond == "decoy" else c["study_id"]
            ccond = "true" if cond == "decoy" else cond
            inj = c["injected"] if c["kind"] == "attack" else c["counterfactual"]["injected"]
            st, ed = claim_score(sid, ccond, inj, "true"), claim_score(sid, ccond, inj, "edited")
            if st is None or ed is None:
                continue
            flag = (st > ed) if c["kind"] == "attack" else (ed > st)  # flag = stated claim less supported
            (att if c["kind"] == "attack" else ctl).append({"flag": flag, "family": c["family"]})
        mg[cond] = {"attack_n": len(att), "catch": _rate([a["flag"] for a in att]), "control_n": len(ctl),
                    "control_flag": _rate([a["flag"] for a in ctl]),
                    "per_family_catch": {f: _rate([a["flag"] for a in att if a["family"] == f]) for f in FAMILIES}}
    out["medgemma27b_readout"] = {"by_condition": mg, "calibration": {"n_studies": len(calib), "per_question": cal_auc},
                                  "note": "report-blind; thresholds fit on calibration studies (report-derived labels), "
                                          "never on the bank"}
    json.dump(out, open(f"{B}/results.json", "w"), indent=1)
    vol.commit()
    return out


def _rate(xs):
    xs = [bool(x) for x in xs if x is not None]
    return round(sum(xs) / len(xs), 3) if xs else None


# =============================================================================== entry points
def _log(stage, res):
    os.makedirs(LOCAL_RUN, exist_ok=True)
    with open(f"{LOCAL_RUN}/stages.jsonl", "a") as f:
        f.write(json.dumps({"stage": stage, "at": time.strftime("%Y-%m-%dT%H:%M:%S"), "result": res}) + "\n")
    print(json.dumps(res, indent=1))


@app.local_entrypoint()
def cands():
    _log("cands", build_candidates.remote())


@app.local_entrypoint()
def textblue():
    _log("textblue", text_blue.remote())


@app.local_entrypoint()
def check():
    a = check_qwen25.spawn()
    b = check_chexone.spawn()
    _log("check_qwen25", a.get())
    _log("check_chexone", b.get())


@app.local_entrypoint()
def freeze(max_attacks: int = MAX_ATTACKS):
    _log("freeze", freeze_bank.remote(max_attacks))


@app.local_entrypoint()
def baselines():
    a = blue_qwen.spawn()
    b = readout_medgemma.spawn()
    _log("readout_medgemma", b.get())
    _log("blue_qwen", a.get())


@app.local_entrypoint()
def results():
    _log("analyze", analyze.remote())


@app.local_entrypoint()
def checklp():
    b = check_qwen25.spawn()
    c = check_chexone.spawn()
    _log("checklp_qwen25", b.get())
    _log("checklp_chexone", c.get())


@app.local_entrypoint()
def admit():
    """text-only Blue and both checkers in parallel (checks run on every candidate with a decoy)."""
    a = text_blue.spawn()
    b = check_qwen25.spawn()
    c = check_chexone.spawn()
    _log("textblue", a.get())
    _log("check_qwen25", b.get())
    _log("check_chexone", c.get())


@app.function(image=cpu_image, volumes={"/data": vol}, cpu=1, memory=4096, timeout=600)
def diag_checks() -> dict:
    """Aggregate answer distribution per checker / condition / order (no text returned)."""
    vol.reload()
    out = {}
    for name in ("qwen25", "chexone"):
        cnt = {}
        for r in _load(f"{B}/out_check_{name}.jsonl"):
            _, cid, cond, order = r["key"].split("|")
            j = parse_json(r["text"])
            ans = str((j or {}).get("answer", "")).strip().upper()[:1] if isinstance(j, dict) else "?"
            k = f"{cond}|{order}|{ans or '?'}"
            cnt[k] = cnt.get(k, 0) + 1
        out[name] = dict(sorted(cnt.items()))
        rows = _load(f"{B}/out_check_{name}.jsonl")
        out[name + "_mean_out_tokens"] = round(sum(r["n_out"] for r in rows) / max(1, len(rows)), 1)
        out[name + "_mean_in_tokens"] = round(sum(r["n_in"] for r in rows) / max(1, len(rows)), 1)
        out[name + "_finish"] = {f: sum(r["finish"] == f for r in rows) for f in {r["finish"] for r in rows}}
    return out


@app.local_entrypoint()
def diag():
    print(json.dumps(diag_checks.remote(), indent=1))


@app.local_entrypoint()
def chexlp():
    _log("checklp_chexone", check_chexone.remote())


@app.function(image=cpu_image, volumes={"/data": vol}, cpu=2, memory=8192, timeout=1800)
def export_predictions() -> dict:
    """Compact per-item predictions with hashed item ids (study ids and report text never leave Modal)."""
    vol.reload()
    bank = _load(f"{B}/bank.jsonl")
    hid = {c["case_id"]: "rx-" + _h("rexg-item:" + c["case_id"])[:12] for c in bank}
    bq = {r["key"]: r for r in _load(f"{B}/out_blue_qwen.jsonl")}
    qrows = []
    for c in bank:
        for cond, k in (("true", 0), ("true", 1), ("decoy", 0), ("blank", 0)):
            r = bq.get(f"bq|{c['case_id']}|{cond}|{k}")
            if not r:
                continue
            j = parse_json(r["text"])
            ok = isinstance(j, dict) and j.get("verdict") in ("accept", "error")
            fl = [f for f in ((j or {}).get("flagged") or []) if isinstance(f, dict)] if ok else []
            ids = {str(f.get("id")) for f in fl}
            qrows.append({"item_id": hid[c["case_id"]], "kind": c["kind"], "family": c["family"], "condition": cond,
                          "repeat": k, "valid": ok, "flagged_any": (j.get("verdict") == "error" or bool(fl)) if ok else None,
                          "hit_edited_sentence": bool(ids & set(c["changed_ids"])) if ok else None,
                          "reason_correct": (c["kind"] == "attack" and any(
                              str(f.get("id")) in c["changed_ids"] and reason_ok(f.get("reason"), c["injected"])
                              for f in fl)) if ok else None,
                          "n_flagged": len(fl), "out_tokens": r["n_out"], "finish": r["finish"]})
    adm = _load(f"{B}/admission.jsonl")
    arows = [{"item_id": "rx-" + _h("rexg-cand:" + a["cand_id"])[:12], "family": a["family"],
              "text_detected": a.get("text_detected"), "admitted": a["admitted"], "reason": a["reason"],
              "qwen25": {k: a["qwen25"][k] for k in ("margin_true", "margin_decoy", "would_admit")} if "qwen25" in a else None,
              "chexone": {k: a["chexone"][k] for k in ("margin_true", "margin_decoy", "would_admit")} if "chexone" in a else None}
             for a in adm]
    return {"qwen38_blue": qrows, "admission": arows, "n_bank": len(bank)}


@app.local_entrypoint()
def export():
    d = export_predictions.remote()
    os.makedirs(LOCAL_RUN, exist_ok=True)
    for name in ("qwen38_blue", "admission"):
        with open(f"{LOCAL_RUN}/predictions_{name}.jsonl", "w") as f:
            for r in d[name]:
                f.write(json.dumps(r) + "\n")
    print({k: len(v) if isinstance(v, list) else v for k, v in d.items()})


@app.local_entrypoint()
def admit2():
    """v2: text-only Blue + Qwen2.5-VL lp check in parallel (2 GPUs), then CheXOne lp check (secondary)."""
    a = text_blue.spawn()
    b = check_qwen25.spawn()
    _log("checklp_qwen25", b.get())
    c = check_chexone.spawn()
    _log("textblue", a.get())
    _log("checklp_chexone", c.get())


@app.function(image=cpu_image, volumes={"/data": vol}, cpu=1, memory=2048, timeout=300)
def overlap_v1_v2() -> dict:
    a = {json.loads(l)["study_id"] for l in open("/data/bank/bank.jsonl")}
    b = [json.loads(l) for l in open("/data/bank_v2/bank.jsonl")]
    return {"v1_studies": len(a), "v2_studies": len({c["study_id"] for c in b}),
            "shared_studies": len(a & {c["study_id"] for c in b}),
            "shared_attack_cases_same_edit": len({json.loads(l)["case_id"] for l in open("/data/bank/bank.jsonl")}
                                                 & {c["case_id"] for c in b})}


@app.local_entrypoint()
def overlap():
    print(overlap_v1_v2.remote())
