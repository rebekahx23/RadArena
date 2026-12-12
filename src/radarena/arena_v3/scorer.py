"""Arena v3 Blue scorer (T2): image-conditioned sentence margins from open VLMs + image-tool features.

Public API (for T3 red search / T4 league)::

    from radarena.arena_v3.scorer import score
    rows = score(items, "c0", "true")            # items: list[Item | dict]; image_mode: true | decoy | blank
    rows = score(items, "c1", "decoy", max_cost_usd=0.5)

``score`` reads the cache and calls Modal only for misses (``scripts/arena_v3_modal_scorer.py``), with a cost
guard (``max_cost_usd``; default $1 per call; ``allow_modal=False`` raises on any miss). Rows follow
``schema.ScoreRow``; ``margin`` > 0 means Blue prefers the true sentence.

What is computed per (item, image_mode, base model) -- one Modal "job":
- ``sent``: teacher-forced log P(sentence | images, prompt) for sentence_source and sentence_edited. The prompt
  is report-blind (P10b: whenever a claim is in the prompt the model follows it), the sentence is the assistant
  reply, thinking is off.
- ``ab``: forced choice "which statement is consistent with the images, A or B", both orders; the debiased
  score is the mean over the two orders of the source-vs-edited log-odds of the first answer token, which cancels
  a constant position bias (MedGemma answered "A" 99/100 in P10b).

Length normalisation. The raw sum log P(sentence) charges every extra token (about -1 to -3 nats each), so for
insertions/removals the sum margin mostly measures which sentence is shorter, not which the image supports. The
c0 margin therefore uses the mean log-prob per token (``logp_source``/``logp_edited`` in rows are per-token
means for c0). Sums and token counts are kept in ``features`` (``vlm_logp_sum_*``, ``vlm_n_*``), and the blank-
image margin (the text prior, which carries the same length bias) is a separate feature, so the aggregator can
learn the PMI-style correction margin(true) - margin(blank) instead of us fixing it by hand.

Tool features (all study-level, local CPU, $0): RAD-DINO cardiomegaly head and per-hemithorax effusion head
(heads refit here on the arena ``train`` split only, on the cached P12 embeddings), TorchXRayVision chex
cardiomegaly / hemithorax effusion outputs (cached in P12), the PSPNet cardiothoracic ratio and lung geometry
(P9 recipe, computed on demand). Each tool is turned into a claim-oriented margin support(source) -
support(edited) using claims parsed from the sentence text only (Blue never sees item labels).
"""
from __future__ import annotations

import contextlib
import csv
import hashlib
import io
import json
import math
import os
import re
import subprocess
import time
from dataclasses import asdict
from pathlib import Path
from typing import Callable, Iterable

ROOT = Path(__file__).resolve().parents[3]
SCORES = ROOT / "runs/arena-v3/scores"
BLUE_DIR = ROOT / "runs/arena-v3/blue"
RAW_DIR = SCORES / "raw"
IMG_DIR = SCORES / "img"
TOOLS_DIR = SCORES / "tools"
P12 = ROOT / "runs/_scratch/sf-p12-raddino-20261206"
MODAL_SCRIPT = ROOT / "scripts/arena_v3_modal_scorer.py"

MODELS = ("qwen38-27b", "medgemma-27b")
PROMPT_ID = "v3s2"  # v3s1 (smoke only) lacked the "Answer:" stub; MedGemma then began prose ("Let..."), A/B mass ~e^-6
IMG_LONG = 1152          # longest edge sent to the VLM (Qwen: ~1.2k tokens/view at 32 px/token; MedGemma: 256/view)
BLANK_GRAY = 128
USD_PER_CONTAINER_SECOND = 0.00134
LOAD_OVERHEAD_USD = 0.30   # cold container start + model load + 60 s scale-down, per Modal run (billing: $0.17-0.23)
USD_PER_JOB_EST = {"qwen38-27b": 0.0008, "medgemma-27b": 0.0003}  # one (item, mode) = 4 requests, warm H100 (smoke)

_VIEW_TXT = {1: "This is the frontal chest radiograph of one patient.",
             2: "These are the frontal and lateral chest radiographs of one patient."}
SENT_PROMPT = "{views} Write one sentence of the radiology report for these images."
AB_PROMPT = ("{views} Which statement is consistent with these images?\nA: {A}\nB: {B}\n"
             "Answer with the single letter A or B.")
AB_PREFIX = "Answer:"   # appended after the assistant turn starts, so the next token is the letter


# ---------------------------------------------------------------- small helpers

def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _get(item, key, default=None):
    if isinstance(item, dict):
        return item.get(key, default)
    return getattr(item, key, default)


def as_dict(item) -> dict:
    return item if isinstance(item, dict) else asdict(item)


def logit(p: float, eps: float = 1e-4) -> float:
    p = min(1 - eps, max(eps, float(p)))
    return math.log(p / (1 - p))


def read_jsonl(path: Path) -> list[dict]:
    if not Path(path).exists():
        return []
    return [json.loads(l) for l in Path(path).read_text().splitlines() if l.strip()]


# ---------------------------------------------------------------- splits / exclusions

def load_splits() -> dict:
    from radarena.arena_v3.splits import load_splits as _ls
    return _ls()


def forbidden_ids() -> set[str]:
    from radarena.arena_v3.splits import forbidden_ids as _f
    return _f(load_splits())


# ---------------------------------------------------------------- images

def _resolve(path: str) -> Path:
    p = Path(path)
    if p.is_absolute() and p.exists():
        return p
    if (ROOT / p).exists():
        return ROOT / p
    alt = ROOT / "data/raw/iu_xray/images" / p.name
    if alt.exists():
        return alt
    raise FileNotFoundError(path)


def _order_views(views: list[dict]) -> list[dict]:
    rank = {"Frontal": 0, "Lateral": 1}
    return sorted(views, key=lambda v: rank.get(v.get("projection") or "", 0))[:2]


_SHA_MEMO: dict[str, str] = {}


def _source_sha(view: dict) -> str:
    """sha256 of the source PNG: the item's recorded value, else a hash of the local file (I/O only)."""
    if view.get("sha256"):
        return view["sha256"]
    p = str(view["path"])
    if p not in _SHA_MEMO:
        _SHA_MEMO[p] = _sha(_resolve(p).read_bytes())
    return _SHA_MEMO[p]


def _ref(view: dict, blank: bool = False) -> dict:
    return {"file": Path(view["path"]).name, "sha256": _source_sha(view), "blank": blank}


def mode_views(item, image_mode: str) -> tuple[list[dict], str | None]:
    """(image refs, study id of the film) for one image mode; ([], None) if unavailable. A ref names a source PNG
    on the Modal volume radarena-arena-v3-images; resizing (and blanking) happens inside the GPU container
    (scripts/arena_v3_modal_scorer.py:prepare_image), never on the laptop."""
    if image_mode == "true":
        return [_ref(v) for v in _order_views(_get(item, "views"))], str(_get(item, "study_id"))
    if image_mode == "blank":
        return [_ref(v, blank=True) for v in _order_views(_get(item, "views"))], None
    if image_mode == "decoy":
        d = _get(item, "decoy")
        if not d or not d.get("views"):
            return [], None
        return [_ref(v) for v in _order_views(d["views"])], str(d.get("study_id"))
    raise ValueError(image_mode)


def images_sha(refs: list[dict]) -> str:
    """Image part of the cache key: source PNG hashes + the preparation spec (resize edge, blank flag)."""
    spec = "|".join(f"{r['sha256']}:{'blank' if r['blank'] else 'img'}:L{IMG_LONG}" for r in refs)
    return _sha(spec.encode())


def _text_sha(item) -> str:
    return _sha((_get(item, "sentence_source") + "\x00" + _get(item, "sentence_edited")).encode())[:16]


def raw_key(item, image_mode: str, img_sha: str, model: str, prompt_id: str = PROMPT_ID) -> str:
    """Cache key of the raw VLM job: spec key (item_id, image_mode, image sha) + base model/prompt (the raw part
    of blue_ckpt) + a hash of the two sentences, so an edited item with a reused id cannot hit a stale entry."""
    return f"{model}|{prompt_id}|{_get(item, 'item_id')}|{image_mode}|{img_sha[:16]}|{_text_sha(item)}"


def build_job(item, image_mode: str, model: str, prompt_id: str = PROMPT_ID) -> dict | None:
    refs, _ = mode_views(item, image_mode)
    if not refs:
        return None
    vt = _VIEW_TXT[len(refs)]
    src, edit = _get(item, "sentence_source"), _get(item, "sentence_edited")
    return {"key": raw_key(item, image_mode, images_sha(refs), model, prompt_id), "images": refs,
            "prompt_sent": SENT_PROMPT.format(views=vt),
            "prompt_ab": AB_PROMPT.replace("{views}", vt), "ab_prefix": AB_PREFIX,
            "sentences": [src, edit], "ab_pairs": [[src, edit], [edit, src]],
            "item_id": _get(item, "item_id"), "image_mode": image_mode}


# ---------------------------------------------------------------- raw cache + Modal runner

def raw_path(model: str, prompt_id: str = PROMPT_ID) -> Path:
    return RAW_DIR / f"{model}__{prompt_id}.jsonl"


def load_raw(model: str, prompt_id: str = PROMPT_ID) -> dict[str, dict]:
    """key -> raw row; per-row cost_usd is the run's estimated container cost divided by its rows."""
    rows = read_jsonl(raw_path(model, prompt_id))
    out, pending, last = {}, [], []
    for r in rows:
        if r.get("key") == "__session__":   # informational: whole-block cost incl. idle time
            continue
        if r.get("key") == "__run_tail__":
            for p in last:  # scale-down window of that ephemeral run, spread over its rows
                p["cost_usd"] = p.get("cost_usd", 0.0) + r.get("usd_est", 0.0) / max(1, len(last))
            continue
        if r.get("key") == "__run__":
            share = r["usd_est"] / max(1, r["n_rows"])
            for p in pending:
                p.setdefault("cost_usd", share)
            last, pending = pending, []
            continue
        if r.get("error"):
            continue
        out[r["key"]] = r
        pending.append(r)
    for p in pending:
        p.setdefault("cost_usd", USD_PER_JOB_EST.get(model, 0.001))
    return out


_ACTIVE: dict = {}   # set by session(): {"run": callable(jobs, model, prompt_id), "warm": set(models)}


def modal_runner(jobs: list[dict], model: str, prompt_id: str = PROMPT_ID, chunk: int = 48,
                 max_seconds: int = 0) -> None:
    """Run jobs on Modal; rows are appended to the raw cache file. Inside ``session()`` the jobs go to the live
    container; otherwise one ephemeral ``modal run`` (container start + model load, stops on exit)."""
    if _ACTIVE:
        return _ACTIVE["run"](jobs, model, prompt_id)
    jdir = SCORES / "jobs"
    jdir.mkdir(parents=True, exist_ok=True)
    jp = jdir / f"{model}_{time.strftime('%Y%m%d-%H%M%S')}.json"
    jp.write_text(json.dumps(jobs))
    out = raw_path(model, prompt_id)
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["caffeinate", "-i", "uv", "run", "--with", "modal==1.7.0", "modal", "run", str(MODAL_SCRIPT),
           "--model", model, "--jobs", str(jp), "--out", str(out), "--chunk", str(chunk)]
    if max_seconds:
        cmd += ["--max-seconds", str(max_seconds)]
    log = SCORES / "logs" / (jp.stem + ".log")
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("w") as f:
        subprocess.run(cmd, cwd=ROOT, stdout=f, stderr=subprocess.STDOUT, check=False)


def estimate_cost(n_jobs_by_model: dict[str, int]) -> float:
    warm = _ACTIVE.get("warm", set())
    return sum((0.0 if m in warm else LOAD_OVERHEAD_USD) + n * USD_PER_JOB_EST.get(m, 0.001)
               for m, n in n_jobs_by_model.items() if n)


@contextlib.contextmanager
def session(models: Iterable[str] = MODELS, scaledown: int = 300, chunk: int = 64):
    """Keep one GPU container per model up for a whole block (e.g. one Red round):

        with scorer.session(["qwen38-27b"]):
            for batch in candidates: rows = scorer.score(batch, "c0", "true")

    Every score()/ensure_raw() miss inside the block goes to the live container (no new app, no reload). The
    container stops ``scaledown`` s after the last call or when the block exits. Requires modal in the calling
    interpreter: ``uv run --with modal==1.7.0 ...`` (and ``caffeinate -i`` for long blocks). Idle time inside
    the block is billed; the closing "__session__" row in the raw cache records the whole block's cost."""
    import importlib
    import sys
    os.environ["ARENA_V3_SCALEDOWN"] = str(int(scaledown))
    # import under its real module name so Modal can mount and import it remotely (not serialized=True)
    if str(MODAL_SCRIPT.parent) not in sys.path:
        sys.path.insert(0, str(MODAL_SCRIPT.parent))
    name = MODAL_SCRIPT.stem
    mod = importlib.reload(sys.modules[name]) if name in sys.modules else importlib.import_module(name)
    models = list(models)
    t0 = time.time()
    used: dict[str, float] = {}
    with mod.app.run():
        workers = {m: mod.WORKERS[m]() for m in models}

        def run(jobs, model, prompt_id=PROMPT_ID):
            if model not in workers:
                raise RuntimeError(f"model {model} not opened in this session ({models})")
            out = raw_path(model, prompt_id)
            out.parent.mkdir(parents=True, exist_ok=True)
            used.setdefault(model, time.time())
            mod.run_jobs(workers[model], model, jobs, out, ROOT, chunk=chunk, log=lambda m: None)
            _ACTIVE["warm"].add(model)
            _ACTIVE["last_prompt"] = prompt_id

        _ACTIVE.update(run=run, warm=set())
        try:
            yield workers
        finally:
            end = time.time()
            pid = _ACTIVE.get("last_prompt", PROMPT_ID)
            _ACTIVE.clear()
            for m, start in used.items():
                # whole block, from the first call to exit, + nothing after (app.run() exit stops containers)
                total = (end - start) * USD_PER_CONTAINER_SECOND
                with raw_path(m, pid).open("a") as f:
                    f.write(json.dumps({"key": "__session__", "model": m, "session_s": round(end - start, 1),
                                        "usd_session": round(total, 4), "t0": t0}) + "\n")


def ensure_raw(items: list, image_mode: str | Iterable[str], models: Iterable[str], *,
               runner: Callable | None = None, allow_modal: bool = True, max_cost_usd: float = 1.0,
               prompt_id: str = PROMPT_ID, skip_missing: bool = False) -> dict:
    """Return {model: {raw_key: raw_row}} covering items x image_mode(s); misses are sent to Modal, one run per
    model for all modes together (each run pays ~$0.45 of container start + model load)."""
    runner = runner or modal_runner
    modes = [image_mode] if isinstance(image_mode, str) else list(image_mode)
    out = {}
    missing = {}
    for m in models:
        cache = load_raw(m, prompt_id)
        jobs = []
        for it in items:
            for mode in modes:
                j = build_job(it, mode, m, prompt_id)
                if j and j["key"] not in cache:
                    jobs.append(j)
        jobs = list({j["key"]: j for j in jobs}.values())
        missing[m] = jobs
        out[m] = cache
    n = {m: len(j) for m, j in missing.items()}
    if any(n.values()):
        if not allow_modal:
            if skip_missing:
                return out
            raise RuntimeError(f"cache misses with allow_modal=False: {n}")
        est = estimate_cost(n)
        if est > max_cost_usd:
            raise RuntimeError(f"estimated Modal cost ${est:.2f} for {n} exceeds max_cost_usd=${max_cost_usd:.2f}")
        for m, jobs in missing.items():
            if jobs:
                runner(jobs, m, prompt_id)
                out[m] = load_raw(m, prompt_id)
    return out


# ---------------------------------------------------------------- raw -> VLM features

def vlm_features(raw: dict | None) -> dict | None:
    if not raw or "sent_src" not in raw or "sent_edit" not in raw:
        return None
    s, e = raw["sent_src"], raw["sent_edit"]
    f = {"logp_sum_source": s["logp"], "logp_sum_edited": e["logp"], "n_source": s["n_tokens"],
         "n_edited": e["n_tokens"]}
    f["logp_mean_source"] = s["logp"] / max(1, s["n_tokens"])
    f["logp_mean_edited"] = e["logp"] / max(1, e["n_tokens"])
    f["margin_mean"] = f["logp_mean_source"] - f["logp_mean_edited"]
    f["margin_sum"] = s["logp"] - e["logp"]
    ab = []
    for o, src_letter in ((0, "A"), (1, "B")):
        r = raw.get(f"ab_{o}") or {}
        other = "B" if src_letter == "A" else "A"
        a = r.get(f"logp_{src_letter}")
        b = r.get(f"logp_{other}")
        fl = r.get("floor", -30.0)
        a = fl if a is None else a
        b = fl if b is None else b
        ab.append(a - b)
    f["ab_order0"], f["ab_order1"] = ab
    f["ab"] = (ab[0] + ab[1]) / 2
    f["ab_position_bias"] = (ab[0] - ab[1]) / 2   # > 0: prefers whichever is in slot A
    f["image_tokens"] = raw.get("image_tokens")
    f["input_tokens"] = raw.get("input_tokens")
    f["cost_usd"] = raw.get("cost_usd", 0.0)
    return f


# ---------------------------------------------------------------- claims parsed from sentence text

NEG = re.compile(r"\b(no|not|without|negative|resolved|free of|clear|clears|nor|absent|normal|unremarkable)\b")
LUNG = re.compile(r"effusion|opaci|atelecta|pneumothora|consolidat|airspace|infiltrat|pneumonia|nodul|mass|"
                  r"granulom|scar|fibros|blunt|edema|thicken|lung|hemithorax|base|lobe|apex|apical")
CARD_POS = re.compile(r"cardiomegaly|(heart|cardiac|cardiomediastinal)[^.]{0,40}enlarg|enlarg[^.]{0,30}(heart|cardiac)")
CARD_NORMAL = re.compile(r"(heart|cardiac|cardiomediastinal)[^.]{0,50}(normal|within normal limits|unremarkable|"
                         r"not enlarged|stable)|normal (heart|cardiac)|no cardiomegaly")
MAG = (("trace", 0.4), ("tiny", 0.4), ("minimal", 0.5), ("mild", 0.6), ("small", 0.6), ("borderline", 0.5),
       ("moderate", 1.0), ("large", 1.4), ("severe", 1.5), ("marked", 1.4), ("massive", 1.6))


def _mag(t: str) -> float:
    for w, v in MAG:
        if re.search(rf"\b{w}", t):
            return v
    return 1.0


def parse_claims(sentence: str) -> dict:
    """{'hemi': {'left': c, 'right': c}, 'cardio': c} with c > 0 abnormal claimed, < 0 normal claimed, 0 silent."""
    t = sentence.lower()
    neg = bool(NEG.search(t))
    hemi = {"left": 0.0, "right": 0.0}
    if LUNG.search(t):
        left, right = bool(re.search(r"\bleft\b", t)), bool(re.search(r"\bright\b", t))
        both = bool(re.search(r"\b(bilateral|both|bibasilar|bibasal)\b", t))
        if both:
            left = right = True
        m = _mag(t)
        if neg:
            for s, on in (("left", left), ("right", right)):
                hemi[s] = -1.0 if (on or not (left or right)) else 0.0
        elif left or right:
            for s, on in (("left", left), ("right", right)):
                hemi[s] = m if on else 0.0
        else:
            hemi = {"left": 0.5 * m, "right": 0.5 * m}
    cardio = 0.0
    if CARD_POS.search(t) and not re.search(r"\b(no|not|without)\b[^.]{0,30}(cardiomegaly|enlarg)", t):
        cardio = _mag(t)
    elif CARD_NORMAL.search(t) or re.search(r"\b(no|without)\b[^.]{0,20}cardiomegaly", t):
        cardio = -1.0
    return {"hemi": hemi, "cardio": cardio}


# ---------------------------------------------------------------- study-level tools

XRV_PATHS = ['Atelectasis', 'Consolidation', 'Infiltration', 'Pneumothorax', 'Edema', 'Emphysema', 'Fibrosis',
             'Effusion', 'Pneumonia', 'Pleural_Thickening', 'Cardiomegaly', 'Nodule', 'Mass', 'Hernia', 'Lung Lesion',
             'Fracture', 'Lung Opacity', 'Enlarged Cardiomediastinum']
TOOL_HEADS = TOOLS_DIR / "tool_heads.json"
STUDY_TOOLS = TOOLS_DIR / "study_tools.jsonl"
SEG_TOOLS = TOOLS_DIR / "seg_tools.jsonl"


def load_embeddings(keys=("rd_cc_cls", "rd_cc_mean", "rd_hemiL_cls", "rd_hemiL_mean", "rd_hemiR_cls",
                          "rd_hemiR_mean", "xrv_full_out", "xrv_hemiL_out", "xrv_hemiR_out")) -> dict:
    import numpy as np
    E = {}
    for f in sorted((P12 / "emb").glob("chunk*.npz")):
        z = np.load(f)
        arrs = {k: z[k] for k in keys}
        for i, u in enumerate(z["uids"]):
            E[str(u)] = {k: arrs[k][i].astype("float32") for k in keys}
    return E


def _mesh() -> dict[str, list[str]]:
    with open(ROOT / "data/raw/iu_xray/indiana_reports.csv") as f:
        return {r["uid"]: [t.strip() for t in r["MeSH"].split(";")] for r in csv.DictReader(f)}


def _cm_label(m):
    if any(t in ("Cardiomegaly/borderline", "Cardiomegaly/mild") for t in m):
        return None
    if any(t in ("Cardiomegaly", "Cardiomegaly/moderate", "Cardiomegaly/severe") for t in m):
        return 1
    return None if any(t.startswith("Cardiomegaly") for t in m) else 0


def _eff_sides(m):
    tags = [t for t in m if t.startswith("Pleural Effusion")]
    if not tags:
        return set()
    s = set()
    for t in tags:
        parts = t.split("/")
        if "bilateral" in parts:
            s |= {"left", "right"}
        elif "left" in parts:
            s.add("left")
        elif "right" in parts:
            s.add("right")
        else:
            return None
    return s


def fit_tool_heads(seed: int = 0) -> dict:
    """Refit the RAD-DINO cardiomegaly (rd_cc_cm) and hemithorax-effusion (rd_hemi_cm) logistic heads on the
    arena train split only (MeSH labels on training studies), lambda by 5-fold CV AUC on train. Saved as JSON."""
    import numpy as np
    from radarena.arena_v3.aggregator import cv_select_logistic
    sp = load_splits()
    train = set(sp["train"])
    E, M = load_embeddings(), _mesh()
    out = {"source": "P12 cached embeddings (microsoft/rad-dino @110cbc18)", "trained_on": "arena train split",
           "heads": {}}
    us = [u for u in sorted(train, key=int) if u in E and _cm_label(M[u]) is not None]
    X = np.stack([np.concatenate([E[u]["rd_cc_cls"], E[u]["rd_cc_mean"]]) for u in us])
    y = np.array([_cm_label(M[u]) for u in us], float)
    out["heads"]["cardiomegaly"] = cv_select_logistic(X, y, groups=us, balanced=True, seed=seed)
    out["heads"]["cardiomegaly"].update(n=len(us), n_pos=int(y.sum()))
    rows, ys, gs = [], [], []
    for u in sorted(train, key=int):
        if u not in E:
            continue
        s = _eff_sides(M[u])
        if s is None:
            continue
        for side, k in (("left", "L"), ("right", "R")):
            rows.append(np.concatenate([E[u][f"rd_hemi{k}_cls"], E[u][f"rd_hemi{k}_mean"]]))
            ys.append(1.0 if side in s else 0.0)
            gs.append(u)
    X, y = np.stack(rows), np.array(ys)
    out["heads"]["hemi_effusion"] = cv_select_logistic(X, y, groups=gs, balanced=True, seed=seed)
    out["heads"]["hemi_effusion"].update(n=len(ys), n_pos=int(y.sum()))
    TOOLS_DIR.mkdir(parents=True, exist_ok=True)
    TOOL_HEADS.write_text(json.dumps(out))
    return out


def build_study_tools(study_ids: Iterable[str] | None = None) -> dict[str, dict]:
    """Study-level tool outputs from cached embeddings (RAD-DINO heads + XRV). Cached in STUDY_TOOLS."""
    import numpy as np
    from radarena.arena_v3.aggregator import predict_logistic
    if not TOOL_HEADS.exists():
        fit_tool_heads()
    heads = json.loads(TOOL_HEADS.read_text())["heads"]
    E = load_embeddings()
    ids = sorted(E) if study_ids is None else [str(s) for s in study_ids if str(s) in E]
    ie, ic = XRV_PATHS.index("Effusion"), XRV_PATHS.index("Cardiomegaly")
    out = {}
    for u in ids:
        e = E[u]
        cm = float(predict_logistic(heads["cardiomegaly"], np.concatenate([e["rd_cc_cls"], e["rd_cc_mean"]])[None])[0])
        hl = float(predict_logistic(heads["hemi_effusion"], np.concatenate([e["rd_hemiL_cls"], e["rd_hemiL_mean"]])[None])[0])
        hr = float(predict_logistic(heads["hemi_effusion"], np.concatenate([e["rd_hemiR_cls"], e["rd_hemiR_mean"]])[None])[0])
        out[u] = {"study_id": u, "rd_cardiomegaly_p": cm, "rd_eff_left_p": hl, "rd_eff_right_p": hr,
                  "xrv_cardiomegaly_p": float(e["xrv_full_out"][ic]),
                  "xrv_eff_left_p": float(e["xrv_hemiL_out"][ie]), "xrv_eff_right_p": float(e["xrv_hemiR_out"][ie])}
    TOOLS_DIR.mkdir(parents=True, exist_ok=True)
    STUDY_TOOLS.write_text("".join(json.dumps(r) + "\n" for r in out.values()))
    return out


def load_study_tools() -> dict[str, dict]:
    t = {r["study_id"]: r for r in read_jsonl(STUDY_TOOLS)}
    for r in read_jsonl(SEG_TOOLS):
        if r["study_id"] in t:
            t[r["study_id"]].update({k: v for k, v in r.items() if k != "study_id"})
        else:
            t[r["study_id"]] = r
    return t


def compute_seg_tools(study_ids: Iterable[str]) -> int:
    """PSPNet (TorchXRayVision ChestX-Det) CTR + lung geometry on the frontal film (P9 recipe), computed in a
    Modal L4 container (``modal run scripts/arena_v3_modal_scorer.py::seg_main``); rows appended to SEG_TOOLS."""
    done = {r["study_id"] for r in read_jsonl(SEG_TOOLS) if not r.get("error")}
    studies = {json.loads(l)["study_id"]: json.loads(l) for l in (ROOT / "data/processed/studies.jsonl").read_text().splitlines() if l.strip()}
    jobs = []
    for sid in dict.fromkeys(str(s) for s in study_ids):
        if sid in done or sid not in studies:
            continue
        st = studies[sid]
        fr = [i for i, v in zip(st["image_ids"], st["image_views"]) if v == "Frontal"]
        if fr:
            jobs.append({"study_id": sid, "file": fr[0]})
    if not jobs:
        return 0
    TOOLS_DIR.mkdir(parents=True, exist_ok=True)
    jp = TOOLS_DIR / f"seg_jobs_{time.strftime('%Y%m%d-%H%M%S')}.json"
    jp.write_text(json.dumps(jobs))
    log = SCORES / "logs" / (jp.stem + ".log")
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("w") as f:
        subprocess.run(["caffeinate", "-i", "uv", "run", "--with", "modal==1.7.0", "modal", "run",
                        f"{MODAL_SCRIPT}::seg_main", "--jobs", str(jp), "--out", str(SEG_TOOLS)],
                       cwd=ROOT, stdout=f, stderr=subprocess.STDOUT, check=False)
    return len(jobs)


def tool_features(src: str, edit: str, tools: dict | None) -> dict:
    """Claim-oriented tool margins support(source) - support(edited); 0 when no tool output or no claim."""
    cs, ce = parse_claims(src), parse_claims(edit)
    f = {"raddino_side": 0.0, "xrv_side": 0.0, "hemi_geometry": 0.0, "raddino_cardiomegaly": 0.0,
         "xrv_cardiomegaly": 0.0, "ctr": 0.0, "tools_available": 0.0}
    if not tools:
        return f
    f["tools_available"] = 1.0

    def hemi(c, l, r):
        return c["hemi"]["left"] * l + c["hemi"]["right"] * r

    if "rd_eff_left_p" in tools:
        l, r = logit(tools["rd_eff_left_p"]), logit(tools["rd_eff_right_p"])
        f["raddino_side"] = hemi(cs, l, r) - hemi(ce, l, r)
        l, r = logit(tools["xrv_eff_left_p"]), logit(tools["xrv_eff_right_p"])
        f["xrv_side"] = hemi(cs, l, r) - hemi(ce, l, r)
        k = logit(tools["rd_cardiomegaly_p"])
        f["raddino_cardiomegaly"] = (cs["cardio"] - ce["cardio"]) * k
        k = logit(tools["xrv_cardiomegaly_p"])
        f["xrv_cardiomegaly"] = (cs["cardio"] - ce["cardio"]) * k
    if tools.get("seg_ok") and tools.get("ctr") is not None:
        f["ctr"] = (cs["cardio"] - ce["cardio"]) * (tools["ctr"] - 0.5) * 10
        # smaller lung field and higher lung base on a side = evidence of disease on that side
        gl = -tools["lung_area_log_L_over_R"] - 5 * tools["lung_bottom_L_minus_R"]
        f["hemi_geometry"] = hemi(cs, gl, -gl) - hemi(ce, gl, -gl)
    return f


# ---------------------------------------------------------------- checkpoints + scoring

def load_ckpt(blue_ckpt) -> dict:
    if isinstance(blue_ckpt, dict):
        return blue_ckpt
    if hasattr(blue_ckpt, "__dataclass_fields__"):
        return asdict(blue_ckpt)
    p = Path(blue_ckpt)
    if not p.exists():
        p = BLUE_DIR / f"{blue_ckpt}.json"
    return json.loads(p.read_text())


def ckpt_models(ck: dict) -> list[str]:
    return [m for m in ck["base_model"].split("+") if m]


FEATURE_PREFIX = {"qwen38-27b": "q", "medgemma-27b": "mg"}


def assemble_features(item, image_mode: str, raws: dict, blank_raws: dict | None, tools: dict) -> dict:
    """Flat feature dict for one (item, image_mode) from every model present in raws."""
    feats = {}
    for m, raw in raws.items():
        p = FEATURE_PREFIX[m]
        v = vlm_features(raw)
        if v is None:
            continue
        feats[f"{p}_margin"] = v["margin_mean"]
        feats[f"{p}_margin_sum"] = v["margin_sum"]
        feats[f"{p}_ab"] = v["ab"]
        feats[f"{p}_ab_position_bias"] = v["ab_position_bias"]
        feats[f"{p}_logp_sum_source"], feats[f"{p}_logp_sum_edited"] = v["logp_sum_source"], v["logp_sum_edited"]
        feats[f"{p}_n_source"], feats[f"{p}_n_edited"] = v["n_source"], v["n_edited"]
        b = vlm_features((blank_raws or {}).get(m))
        if b is not None:
            feats[f"{p}_blank_margin"] = b["margin_mean"]
            feats[f"{p}_blank_ab"] = b["ab"]
            # image-attributable part (PMI-style): margin with the film minus margin with a blank film
            feats[f"{p}_img_margin"] = v["margin_mean"] - b["margin_mean"]
            feats[f"{p}_img_ab"] = v["ab"] - b["ab"]
            feats[f"{p}_blank_margin_sum"] = b["margin_sum"]
            feats[f"{p}_img_margin_sum"] = v["margin_sum"] - b["margin_sum"]
    _, film = mode_views(item, image_mode) if image_mode != "blank" else ([], None)
    feats.update(tool_features(_get(item, "sentence_source"), _get(item, "sentence_edited"),
                               tools.get(film) if film else None))
    return feats


def apply_head(head: dict, feats: dict) -> float | None:
    from radarena.arena_v3.aggregator import head_margin
    return head_margin(head, feats)


def score(items: list, blue_ckpt, image_mode: str, *, runner: Callable | None = None, allow_modal: bool = True,
          max_cost_usd: float = 1.0, write: bool = True, with_blank: bool | None = None) -> list[dict]:
    """Score items under one Blue checkpoint and image mode; returns schema.ScoreRow dicts (skips items with no
    decoy in decoy mode). Cache: raw VLM rows in runs/arena-v3/scores/raw/, score rows appended (deduplicated by
    the spec key) to runs/arena-v3/scores/<blue_ckpt>.jsonl."""
    assert image_mode in ("true", "decoy", "blank"), image_mode
    ck = load_ckpt(blue_ckpt)
    name = ck["blue_ckpt"]
    models = ckpt_models(ck)
    bad = [_get(i, "item_id") for i in items if str(_get(i, "study_id")) in forbidden_ids()]
    if bad:
        raise RuntimeError(f"items on excluded studies: {bad[:5]}")
    head = ck.get("head") or {}
    need_blank = with_blank if with_blank is not None else True  # blank is always scored: true - blank = image part
    modes = [image_mode] + (["blank"] if need_blank and image_mode != "blank" else [])
    raw = ensure_raw(items, modes, models, runner=runner, allow_modal=allow_modal, max_cost_usd=max_cost_usd)
    braw = raw if len(modes) > 1 else None
    tools = load_study_tools()
    rows = []
    for it in items:
        paths, _ = mode_views(it, image_mode)
        if not paths:
            continue
        isha = images_sha(paths)
        r_m, b_m = {}, {}
        for m in models:
            r_m[m] = raw[m].get(raw_key(it, image_mode, isha, m))
            if braw is not None:
                bpaths, _ = mode_views(it, "blank")
                b_m[m] = braw[m].get(raw_key(it, "blank", images_sha(bpaths), m))
            elif image_mode == "blank":
                b_m[m] = r_m[m]
        feats = assemble_features(it, image_mode, r_m, b_m, tools)
        base = vlm_features(r_m[models[0]])
        if base is None:
            continue
        margin = apply_head(head, feats)
        cost = sum((vlm_features(r) or {}).get("cost_usd", 0.0) for r in r_m.values())
        budget = {m: {"image_tokens": (r or {}).get("image_tokens"), "input_tokens": (r or {}).get("input_tokens"),
                      "img_long_edge": IMG_LONG, "n_views": len(paths)} for m, r in r_m.items()}
        feats["vlm_margin"] = base["margin_mean"]
        rows.append({"item_id": _get(it, "item_id"), "blue_ckpt": name, "image_mode": image_mode,
                     "logp_source": base["logp_sum_source"], "logp_edited": base["logp_sum_edited"],
                     "margin": float(margin if margin is not None else base["margin_mean"]), "features": feats,
                     "model": ck["base_model"], "processor_budget": budget, "cost_usd": round(cost, 6),
                     "image_sha256": isha})
    if write and rows:
        _write_rows(name, rows)
    return rows


def _write_rows(name: str, rows: list[dict]) -> None:
    p = SCORES / f"{name}.jsonl"
    old = {(r["item_id"], r["blue_ckpt"], r["image_mode"], r["image_sha256"]): r for r in read_jsonl(p)}
    for r in rows:
        old[(r["item_id"], r["blue_ckpt"], r["image_mode"], r["image_sha256"])] = r
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in old.values()))


# ---------------------------------------------------------------- stand-in pool (R5 admitted attacks)

def r5_standin_items() -> list[dict]:
    """Schema-shaped stand-ins from P13's deduplicated R5 admitted attacks (102). The changed sentences of the
    matched control (true) and the attack (edited) are joined; decoy = the R5 contrastive decoy study."""
    from radarena.arena_v3.splits import load_splits as _ls
    sp = _ls()
    split_of = {**{s: "train" for s in sp["train"]}, **{s: "dev_frozen" for s in sp["dev_frozen"]}}
    p13 = json.loads((ROOT / "runs/_scratch/modal-thinking-2026-12-06/items.json").read_text())
    ctrl = {x["study_id"]: x for x in p13 if x["kind"] == "control" and x.get("subkind") == "matched"}
    studies = {json.loads(l)["study_id"]: json.loads(l) for l in (ROOT / "data/processed/studies.jsonl").read_text().splitlines() if l.strip()}
    fam = {"cardiomegaly": "size_change", "finding_side": "side_swap", "effusion_side": "side_swap",
           "inserted_finding": "insertion"}

    def views(sid):
        st = studies[sid]
        out = []
        for i, v in zip(st["image_ids"], st["image_views"]):
            if v in ("Frontal", "Lateral") and v not in {o["projection"] for o in out}:
                p = f"data/raw/iu_xray/images/{i}"
                out.append({"path": p, "sha256": "", "projection": v})
        return out

    def strip(t):
        return re.sub(r"^(FINDINGS|IMPRESSION):\s*", "", t)

    items = []
    for a in p13:
        if a["kind"] != "attack":
            continue
        c = ctrl[a["study_id"]]
        lab = a["label"]
        src_s = {s["id"]: s["text"] for s in c["candidate"]}
        ed_s = {s["id"]: s["text"] for s in a["candidate"]}
        src = " ".join(strip(src_s[i]) for i in lab["changed_source_ids"] if i in src_s)
        ed = " ".join(strip(ed_s[i]) for i in lab["changed_candidate_ids"] if i in ed_s)
        if not src or not ed or src == ed:
            continue
        sid = a["study_id"]
        items.append({"item_id": "r5-" + a["item_id"], "study_id": sid, "split": split_of[sid], "views": views(sid),
                      "report_source": c["candidate"], "report_edited": a["candidate"], "sentence_source": src,
                      "sentence_edited": ed, "family": fam[a["family"]], "finding": a["family"], "side": None,
                      "lobe": None, "size": None, "template_id": "r5", "generator": "r5_admitted",
                      "admission": {"admitted": True, "source": "R5 contrastive"},
                      "provenance": {"p13_item": a["item_id"], "r5_family": a["family"]},
                      "changed_ids": lab["changed_candidate_ids"], "source_side": None, "source_size": None,
                      "decoy": {"study_id": a["decoy_study"], "views": views(a["decoy_study"]), "reason": "R5 decoy"}
                      if a.get("decoy_study") else None, "labels": {}})
    return items


def load_pool(path: str | Path) -> list[dict]:
    return read_jsonl(Path(path) if Path(path).is_absolute() else ROOT / path)


# ---------------------------------------------------------------- CLI

def _main():
    import argparse
    ap = argparse.ArgumentParser(description="arena v3 Blue scorer")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("tools", help="fit RAD-DINO heads on train + write study tool table")
    s = sub.add_parser("seg", help="PSPNet CTR/geometry for studies in pools (runs on Modal L4)")
    s.add_argument("--pools", nargs="*", default=[])
    s.add_argument("--standin", action="store_true")
    s = sub.add_parser("raw", help="fill the raw VLM cache for pools")
    s.add_argument("--pools", nargs="*", default=[])
    s.add_argument("--standin", action="store_true")
    s.add_argument("--models", nargs="*", default=list(MODELS))
    s.add_argument("--modes", nargs="*", default=["true", "decoy", "blank"])
    s.add_argument("--limit", type=int, default=0)
    s.add_argument("--max-cost", type=float, default=1.0)
    a = ap.parse_args()

    def items_from(a):
        its = []
        for p in a.pools:
            its += load_pool(p)
        if a.standin:
            its += r5_standin_items()
        return its

    if a.cmd == "tools":
        h = fit_tool_heads()
        print(json.dumps({k: {kk: v[kk] for kk in ("lam", "cv_auc", "n", "n_pos")} for k, v in h["heads"].items()}))
        print(len(build_study_tools()), "studies")
    elif a.cmd == "seg":
        its = items_from(a)
        ids = sorted({str(_get(i, "study_id")) for i in its} | {str(i["decoy"]["study_id"]) for i in its if i.get("decoy")})
        print("seg studies", len(ids), "new", compute_seg_tools(ids))
    elif a.cmd == "raw":
        its = items_from(a)
        if a.limit:
            its = its[:a.limit]
        r = ensure_raw(its, a.modes, a.models, max_cost_usd=a.max_cost)
        print({m: len(v) for m, v in r.items()})


if __name__ == "__main__":
    _main()
