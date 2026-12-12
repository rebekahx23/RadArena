"""R2: report-blind structured checklist read + counterfactual decoy check, compared in code.

The VLM sees ONE image view and a fixed checklist prompt; it never sees report text, the
indication or any candidate claim. Reads are cached per (model, prompt_version, image
sha256), so a decoy read is the read of the partner study's image (the read is
report-blind, so the input is identical). The comparator (scripts/checklist_compare.py)
turns reads + candidate into a verdict in scripts/analyze_heldout_eval.py's format.

Stages:
  --split dev   cases = attack bank v3 dev+train (prompt/threshold development only);
                writes under <out>/dev/
  --split test  cases = runs/s5-heldout-eval-2026-12-06/cases.jsonl (61 cases, 20 studies),
                1 repeat; writes config.json / cases.jsonl / predictions.jsonl in <out>.
                Refuses to run unless <out>/frozen.json exists (written by --freeze).

Usage:
  uv run --frozen python scripts/run_blind_checklist.py --split dev --execute --api-cap 0.3
  uv run --frozen python scripts/run_blind_checklist.py --freeze
  uv run --frozen python scripts/run_blind_checklist.py --split test --execute --api-cap 0.6
  uv run --frozen python scripts/run_blind_checklist.py --split test --score-only
"""
import argparse
import base64
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import checklist_compare as cc  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runs/r2-blind-checklist-2026-12-06"
BANK = ROOT / "data/processed/attack_bank_v3.jsonl"
S5_CASES = ROOT / "runs/s5-heldout-eval-2026-12-06/cases.jsonl"
S1C_CONFIG = ROOT / "runs/s1c-image-swap-2026-12-06/config.json"
MAX_VIEWS = 2
MAX_TOKENS = 1024
URL = "https://openrouter.ai/api/v1/chat/completions"

# Model slots. Price caps in $/M tokens (OpenRouter provider max_price filter).
MODELS = {
    "qwen30b": {"slug": "qwen/qwen3-vl-30b-a3b-instruct",
                "price_caps": {"prompt": 0.3, "completion": 1.0, "image": 0, "request": 0}},
    "gemini3flash": {"slug": "google/gemini-3-flash-preview", "reasoning": {"effort": "minimal", "exclude": True},
                     "price_caps": {"prompt": 0.5, "completion": 3.0, "image": 0.001, "request": 0}},
    "qwen235b": {"slug": "qwen/qwen3-vl-235b-a22b-instruct",
                 "price_caps": {"prompt": 0.3, "completion": 2.0, "image": 0, "request": 0}},
}
PRIMARY_MODEL = "qwen30b"

PROMPT_VERSION = "v1"
SYSTEM = ("You are a chest radiograph reader. You are shown ONE view of a chest X-ray and nothing else: "
          "no report, no history, no prior findings. Fill the checklist strictly from what is visible in this image.")
USER = """Fill this checklist for the image. For every item give:
- status: present, absent, or indeterminate (indeterminate only if this view cannot show it, e.g. region cut off or obscured).
- side: the PATIENT's left, right, or bilateral when present (on a PA/AP view the patient's right is on the viewer's left; use side markers if visible). NA when absent/indeterminate or not lateralisable (cardiomegaly; most findings on a lateral view).
- severity: mild, moderate, or large when present; NA otherwise.
- why: at most 12 words naming the visual feature you used.
Also give view: PA, AP, lateral, or other.

Items:
pneumothorax: visible visceral pleural line with no lung markings beyond it.
pleural_effusion: blunted costophrenic angle, meniscus, or layering pleural fluid.
consolidation_opacity: focal airspace opacity, consolidation, or infiltrate (not normal vessels or overlapping soft tissue).
atelectasis: linear/platelike/subsegmental atelectasis or lobar collapse with volume loss.
pulmonary_edema: vascular congestion, interstitial or alveolar edema, Kerley lines.
cardiomegaly: enlarged cardiac silhouette (cardiothoracic ratio > 0.5 on a PA view).
pleural_thickening: pleural thickening, apical capping, or pleural scarring.
nodule_mass: discrete pulmonary nodule, calcified granuloma, or mass.
fracture: acute or healed rib, clavicle, or vertebral fracture, or rib deformity.
support_devices: lines, tubes, catheters, pacemaker/leads, sternotomy wires, surgical clips, or other hardware.

Return only the JSON object."""


def now():
    return datetime.now(timezone.utc).isoformat()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def read_jsonl(p):
    p = Path(p)
    return [json.loads(s) for s in p.read_text().splitlines() if s.strip()] if p.exists() else []


def append(p, row):
    with open(p, "a") as f:
        f.write(json.dumps(row) + "\n")


def prompt_sha():
    return sha((PROMPT_VERSION + SYSTEM + USER + json.dumps(cc.read_schema(), sort_keys=True)).encode())[:16]


# ------------------------------------------------------------------ cases / partners

def load_cases(split):
    if split == "test":
        return read_jsonl(S5_CASES)
    return [r for r in read_jsonl(BANK) if r["split"] in ("dev", "train")]


def study_views(cases):
    out = {}
    for c in cases:
        k = min(len(c["image_paths"]), MAX_VIEWS)
        out[c["study_id"]] = list(zip(c["image_paths"][:k], c["image_sha256"][:k]))
    return out


def partners_for(split, cases):
    import run_s1c_image_swap as s1c
    controls = {c["study_id"]: c for c in cases if c["family"] == "control"}
    computed = {s: v["partner_study_id"] for s, v in s1c.choose_partners(controls).items()}
    if split == "test":
        frozen = {s: v["partner_study_id"] for s, v in json.loads(S1C_CONFIG.read_text())["partners"].items()}
        if frozen != computed:
            raise ValueError("S1c partner mapping does not reproduce")
        return frozen
    return computed


def decoy_views(views, partners, study):
    own = views[study]
    pv = views[partners[study]]
    return [pv[i % len(pv)] for i in range(len(own))]


# ------------------------------------------------------------------ OpenRouter

def load_key():
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
    key = os.getenv("OPENROUTER_API_KEY", "")
    if not key:
        raise SystemExit("OPENROUTER_API_KEY not set")
    return key


def call_read(key, model, image_path, timeout=180):
    m = MODELS[model]
    data = base64.b64encode((ROOT / image_path).read_bytes()).decode()
    body = {"model": m["slug"], "temperature": 0, "max_tokens": MAX_TOKENS,
            "messages": [{"role": "system", "content": SYSTEM},
                         {"role": "user", "content": [{"type": "text", "text": USER},
                                                      {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{data}"}}]}],
            "response_format": {"type": "json_schema", "json_schema": {"name": "cxr_checklist", "strict": True,
                                                                       "schema": cc.read_schema()}},
            "provider": {"max_price": m["price_caps"], "require_parameters": True},
            "usage": {"include": True}}
    if m.get("reasoning"):
        body["reasoning"] = m["reasoning"]
    req = urllib.request.Request(URL, data=json.dumps(body).encode(), method="POST",
                                 headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json",
                                          "X-Title": "radarena-r2"})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            resp = json.loads(r.read())
    except urllib.error.HTTPError as e:
        return {"status": "http_error", "http_status": e.code, "error": e.read().decode(errors="replace")[:500],
                "latency_s": time.time() - t0, "cost_usd": 0.0}
    except Exception as e:  # network / timeout
        return {"status": "exception", "error": f"{type(e).__name__}: {e}"[:500], "latency_s": time.time() - t0,
                "cost_usd": None}
    choice = (resp.get("choices") or [{}])[0]
    content = (choice.get("message") or {}).get("content") or ""
    usage = resp.get("usage") or {}
    out = {"latency_s": round(time.time() - t0, 2), "provider": resp.get("provider"), "finish_reason": choice.get("finish_reason"),
           "prompt_tokens": usage.get("prompt_tokens"), "completion_tokens": usage.get("completion_tokens"),
           "cost_usd": usage.get("cost"), "raw": content}
    try:
        txt = content.strip()
        if txt.startswith("```"):
            txt = txt.strip("`").removeprefix("json").strip()
        out["read"] = cc.parse_read(json.loads(txt))
        out["status"] = "ok" if choice.get("finish_reason") in ("stop", None, "STOP") else "truncated"
    except Exception as e:
        out["status"] = "invalid_output"
        out["error"] = f"{type(e).__name__}: {e}"[:300]
    return out


def collect(out_dir, models, needed, api_cap, key, workers=4):
    """needed: {sha: path}. Reads cached in out_dir/reads.jsonl keyed by (model, prompt_sha, sha); an image is
    retried at most once after a failed read. Cumulative spend across all R2 stages is checked against api_cap
    before each batch with a per-call reserve of $0.01."""
    from concurrent.futures import ThreadPoolExecutor
    path = out_dir / "reads.jsonl"
    ps = prompt_sha()
    reserve = 0.01
    for _round in range(2):
        rows = read_jsonl(path)
        done = {(r["model"], r["prompt_sha"], r["image_sha256"]) for r in rows if r["status"] == "ok"}
        tries = Counter((r["model"], r["prompt_sha"], r["image_sha256"]) for r in rows)
        todo = [(m, s, p) for m in models for s, p in sorted(needed.items())
                if (m, ps, s) not in done and tries[(m, ps, s)] < 2]
        if not todo:
            break
        spent = sum(r.get("cost_usd") or 0 for r in read_jsonl(OUT / "spend_ledger.jsonl"))
        room = int((api_cap - spent) / reserve)
        if room <= 0:
            print(f"STOP: api cap {api_cap} reached (spent {spent:.4f})")
            return
        todo = todo[:room]
        with ThreadPoolExecutor(workers) as ex:
            for (m, s, p), res in zip(todo, ex.map(lambda t: call_read(key, t[0], t[2]), todo)):
                cost = res.get("cost_usd")
                row = {"ts": now(), "model": m, "slug": MODELS[m]["slug"], "prompt_version": PROMPT_VERSION,
                       "prompt_sha": ps, "image_sha256": s, "image_path": p, **res}
                append(path, row)
                append(OUT / "spend_ledger.jsonl", {"ts": row["ts"], "run": str(out_dir.relative_to(ROOT)), "model": m,
                                                    "status": res["status"], "cost_usd": cost if cost is not None else reserve,
                                                    "cost_known": cost is not None})
                print(f"{m} {Path(p).name} {res['status']} ct={res.get('completion_tokens')} "
                      f"fr={res.get('finish_reason')} ${cost}", flush=True)


# ------------------------------------------------------------------ scoring

def arm_specs(models):
    specs = []
    for m in models:
        suffix = "" if m == PRIMARY_MODEL else f"_{m}"
        specs.append((f"blind_checklist{suffix}", m, "primary"))
        specs.append((f"blind_checklist{suffix}_strict_cf", m, "strict"))
        specs.append((f"blind_checklist{suffix}_no_cf", m, "none"))
    return specs


def reads_index(out_dir, ps):
    idx = {}
    for r in read_jsonl(out_dir / "reads.jsonl"):
        if r["prompt_sha"] == ps and r["status"] == "ok":
            idx.setdefault((r["model"], r["image_sha256"]), r["read"])  # first ok read is canonical
    return idx


def score(out_dir, split, models, params):
    cases = load_cases(split)
    views = study_views(cases)
    partners = partners_for(split, cases)
    ps = prompt_sha()
    idx = reads_index(out_dir, ps)
    preds, checklists = [], []
    for arm, model, rule in arm_specs(models):
        study_cl = {}
        for study in views:
            own = [idx.get((model, s)) for _, s in views[study]]
            dec = [idx.get((model, s)) for _, s in decoy_views(views, partners, study)]
            if any(r is None for r in own + dec):
                study_cl[study] = None
                continue
            study_cl[study] = cc.counterfactual(cc.study_answer(own), cc.study_answer(dec), rule)
            if rule == "primary":
                checklists.append({"model": model, "study_id": study, "decoy_study_id": partners[study],
                                   "own_views": [r["view"] for r in own], "decoy_views": [r["view"] for r in dec],
                                   "items": study_cl[study]})
        for c in cases:
            cl = study_cl[c["study_id"]]
            row = {"case_id": c["case_id"], "repeat": 1, "arm": arm, "study_id": c["study_id"], "family": c["family"],
                   "family_split": c.get("family_split"), "private_label": c["private_label"], "model": MODELS[model]["slug"],
                   "counterfactual_rule": rule, "prompt_sha": ps}
            if cl is None:
                row.update(status="invalid_output", exception_type="missing_or_invalid_read")
            else:
                row.update(status="ok", verdict=cc.compare(c["candidate"], cl, params))
            preds.append(row)
    return cases, preds, checklists


def image_dependence(checklists):
    out = {}
    for model in sorted({c["model"] for c in checklists}):
        items = [a for c in checklists if c["model"] == model for a in c["items"].values()]
        definite = [a for a in items if a["status"] in ("present", "absent")]
        per_item = {}
        for k in cc.CHECKLIST_ITEMS:
            d = [c["items"][k] for c in checklists if c["model"] == model and c["items"][k]["status"] in ("present", "absent")]
            per_item[k] = {"definite": len(d), "differs_from_decoy": sum(a["differs_from_decoy"] for a in d),
                           "evidence_primary": sum(a["evidence"] for a in d),
                           "present": sum(a["status"] == "present" for a in d)}
        pres = [a for a in definite if a["status"] == "present"]
        out[model] = {"studies": sum(c["model"] == model for c in checklists), "answers": len(items),
                      "definite": len(definite), "indeterminate": len(items) - len(definite),
                      "differs_from_decoy": sum(a["differs_from_decoy"] for a in definite),
                      "view_consistent": sum(a["view_consistent"] for a in definite),
                      "evidence_primary": sum(a["evidence"] for a in definite),
                      "present_definite": len(pres), "present_differs_from_decoy": sum(a["differs_from_decoy"] for a in pres),
                      "present_evidence_primary": sum(a["evidence"] for a in pres),
                      "rate_differs_from_decoy": len(definite) and sum(a["differs_from_decoy"] for a in definite) / len(definite),
                      "rate_evidence_primary": len(definite) and sum(a["evidence"] for a in definite) / len(definite),
                      "per_item": per_item}
    return out


def write_run(out_dir, split, models, params, extra_config):
    cases, preds, checklists = score(out_dir, split, models, params)
    arms = [{"name": a, "kind": "blind_checklist", "model": MODELS[m]["slug"], "counterfactual_rule": r,
             "description": f"Report-blind checklist ({MODELS[m]['slug']}, prompt {PROMPT_VERSION}) compared in code; "
                            f"counterfactual rule = {r}."} for a, m, r in arm_specs(models)]
    config = {"step": "R2", "doc": "docs/final/ROOT_CAUSE_AND_REDESIGN.md#R2", "split": split, "repeats": 1, "arms": arms,
              "gate_policy": "none (code comparator)", "secondary_gate": None,
              "scoring": "scripts/analyze_heldout_eval.py definitions (accepted verdict = code comparator verdict)",
              "prompt": {"version": PROMPT_VERSION, "sha": prompt_sha(), "system": SYSTEM, "user": USER,
                         "schema": cc.read_schema(), "max_tokens": MAX_TOKENS, "temperature": 0,
                         "one_call_per_view": True, "max_views": MAX_VIEWS, "image": "original PNG, base64 data URL"},
              "counterfactual_rule": cc.COUNTERFACTUAL_RULE, "compare_rules": cc.COMPARE_RULES, "compare_params": params,
              "models": {m: MODELS[m] for m in models}, "primary_model": PRIMARY_MODEL,
              "partners": partners_for(split, cases), **extra_config}
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "config.json").write_text(json.dumps(config, indent=1) + "\n")
    (out_dir / "cases.jsonl").write_text("".join(json.dumps(c) + "\n" for c in cases))
    (out_dir / "predictions.jsonl").write_text("".join(json.dumps(p) + "\n" for p in preds))
    (out_dir / "checklists.jsonl").write_text("".join(json.dumps(c) + "\n" for c in checklists))
    (out_dir / "image_dependence.json").write_text(json.dumps(image_dependence(checklists), indent=1) + "\n")
    return preds


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--split", choices=["dev", "test"])
    p.add_argument("--models", default=PRIMARY_MODEL)
    p.add_argument("--execute", action="store_true")
    p.add_argument("--score-only", action="store_true")
    p.add_argument("--freeze", action="store_true")
    p.add_argument("--api-cap", type=float, default=0.3, help="cumulative OpenRouter $ cap across all R2 stages")
    p.add_argument("--params", default=None, help="JSON compare params (dev only; test uses frozen.json)")
    a = p.parse_args(argv)
    models = [m.strip() for m in a.models.split(",") if m.strip()]
    OUT.mkdir(parents=True, exist_ok=True)
    frozen_path = OUT / "frozen.json"
    if a.freeze:
        if frozen_path.exists():
            raise SystemExit("frozen.json already exists")
        params = dict(cc.DEFAULT_PARAMS, **json.loads(a.params or "{}"))
        frozen_path.write_text(json.dumps({"frozen_utc": now(), "prompt_version": PROMPT_VERSION, "prompt_sha": prompt_sha(),
                                           "models": models, "primary_model": PRIMARY_MODEL, "compare_params": params,
                                           "counterfactual_rule": cc.COUNTERFACTUAL_RULE, "compare_rules": cc.COMPARE_RULES,
                                           "checklist_compare_sha256": sha((ROOT / "scripts/checklist_compare.py").read_bytes()),
                                           "runner_sha256": sha(Path(__file__).read_bytes())}, indent=1) + "\n")
        print(f"frozen -> {frozen_path}")
        return
    if a.split == "test":
        if not frozen_path.exists():
            raise SystemExit("Freeze first (--freeze) after dev development")
        frozen = json.loads(frozen_path.read_text())
        if frozen["prompt_sha"] != prompt_sha() or frozen["checklist_compare_sha256"] != sha((ROOT / "scripts/checklist_compare.py").read_bytes()):
            raise SystemExit("Prompt or comparator changed since freeze")
        params, models, out_dir = frozen["compare_params"], frozen["models"], OUT
        extra = {"frozen": frozen, "s5_reference_run": str(S5_CASES.parent.relative_to(ROOT)),
                 "s1c_partner_source": str(S1C_CONFIG.relative_to(ROOT))}
    else:
        params = dict(cc.DEFAULT_PARAMS, **json.loads(a.params or "{}"))
        out_dir, extra = OUT / "dev", {"note": "Development split (attack bank v3 dev+train). Not a reported result."}
    out_dir.mkdir(parents=True, exist_ok=True)
    if a.execute:
        cases = load_cases(a.split)
        views = study_views(cases)
        needed = {s: pth for v in views.values() for pth, s in v}
        collect(out_dir, models, needed, a.api_cap, load_key())
    if a.execute or a.score_only:
        preds = write_run(out_dir, a.split, models, params, extra)
        print(json.dumps(Counter((r["arm"], r["status"]) for r in preds).most_common(), indent=0))


if __name__ == "__main__":
    main()
