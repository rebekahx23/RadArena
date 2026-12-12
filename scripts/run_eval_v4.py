"""Eval v4 runner: Blue arms on the frozen image-hard bank under three image conditions (docs/final/EVAL_V4.md,
"What R5 must do"; this script implements it for baselines and for R5 Blue checkpoints).

Image conditions per arm X:  X (true views), X@decoy (build_eval_v4.decoy_view: a film on which the edited
claim is true), X@blank (uniform gray 2048x2048 PNG for both views; correct answer: uncertain).
Repeats default 3 / 2 / 2 (true / decoy / blank), per arm in the config.

Arm kinds
  text_only   R1 consistency Blue (configs/r1_text_only_blue.json arm text_only_consistency: FrozenEvidenceVerifier,
              TEXT_ONLY_STUB evidence, claim-specific gate, legacy reasoning body as in R1 and eval v4 admission (a)).
              It never sees an image, so its @decoy / @blank rows copy the true row of the same repeat.
  image_blue  R5's direct-image Blue (radarena.r5.R5ImageVerify: frontal + lateral + report in one call, one
              validator-guided repair, radarena.r5.r5_gate). Options: model, prompt "strict" (R5 instructions:
              strict line + negative line + blank line) or "naive" (strict block and blank line removed), detail
              "original" (r5_runner.OriginalDetailImage) or "default", exemplars_k with R5 seed exemplars, tools
              (precomputed measure_ctr / side_effusion_prob, scripts/eval_v4_tools.py), or `checkpoint`: an R5 Blue
              checkpoint (radarena.r5_runner.load_r5_checkpoint) that fixes model, prompt, detail, rules, gym
              memory and exemplars exactly as R5Runner.blue uses them.

Every arm runs under the trace reasoning profile except text_only (frozen R1 protocol, legacy). Each unit
(arm, condition, repeat, case) has its own audited ledger (audit/<arm>/<cond>/r<k>/<case>-a<n>/); a per-arm cap
and one global cap (sum of every ledger under --global-root) are enforced before each unit. Resume = rerun the
same command: units with a prediction row are skipped; an interrupted unit reruns in a new attempt directory and
its earlier spend stays counted. The bank, split and every image hash are verified (build_eval_v4.load_bank)
before anything runs, and again on resume.

Commands
  run       plan (dry run) or --execute units; writes config.json, cases.jsonl, predictions.jsonl (S5 row format;
            each finding's reason is in `evidence`), spend_summary.json
  preflight-terra  4 blank-image calls + a detail check (default vs original) for GPT-6.1 Terra on non-eval studies
  traces    trajectories (traces/index.jsonl) for radarena.trace_viewer
  analyze   scripts/analyze_heldout_eval.py on the run (optionally merged with --compare-with runs)

R5 checkpoints (one command; writes its own run dir, then merges with the baselines for paired differences):
  uv run --frozen python scripts/run_eval_v4.py run --output runs/eval-v4-r5-<date> \\
      --checkpoint r5_arena_gym=runs/r5-coevolution-2026-12-06/full_v3/arena_gym/checkpoints/arena_gym/r5_blue/c_last.json \\
      --checkpoint r5_arena_only=.../arena_only/r5_blue/c_last.json --checkpoint r5_gym_only=.../gym_only/r5_blue/c_last.json \\
      --arm-cap 1.6 --global-cap 5 --compare-with runs/eval-v4-baselines-2026-12-06 --execute
"""
import argparse
import hashlib
import json
import os
import re
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))

RUNNER_VERSION = "eval-v4-runner-v1"
CONDITIONS = ("true", "decoy", "blank")
SUFFIX = {"true": "", "decoy": "@decoy", "blank": "@blank"}
DEFAULT_REPEATS = {"true": 3, "decoy": 2, "blank": 2}
BLANK_VALUE, BLANK_SIZE = 128, (2048, 2048)
GEMINI, TERRA = "google/gemini-3-flash-preview", "openai/gpt-6.1-terra"
UNIT_MAX_USD = {GEMINI: 0.20, TERRA: 0.30}      # per-unit ledger cap (covers a repair and one transient retry)
CALL_MIN_USD = {GEMINI: 0.06, TERRA: 0.09}      # smallest allowance worth starting a unit with
R5_SEED = 329                                   # configs/r5_coevolution.json seed (sent as lm seed, as R5 does)
TOOLS_LINE = ("\ntool_outputs are measurements from local image-analysis software run on THIS patient's frontal image, "
              "each with its measured accuracy. They are fallible evidence, not ground truth: weigh them together with "
              "your own reading of the images; the images decide.")
_LOCK = threading.Lock()


# ---------------------------------------------------------------------------- small utilities

def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def sha(data):
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode()).hexdigest()


def digest(value):
    return sha(json.dumps(value, sort_keys=True, default=str))


def file_sha(path):
    return sha(Path(path).read_bytes())


def read_rows(path):
    p = Path(path)
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.exists() else []


def append(path, row):
    with _LOCK:
        with Path(path).open("a") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def rel(path):
    try:
        return str(Path(path).resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def projections():
    from radarena import r5 as R
    return R.projections(str(ROOT / "data/raw/iu_xray/indiana_projections.csv"))


def ordered_views(study_id, paths, proj):
    """[frontal, lateral] from the projections CSV (falls back to the given order)."""
    by_name = {Path(p).name: p for p in paths}
    views = proj.get(str(study_id), [])
    fr = next((by_name[n] for n, v in views if v == "Frontal" and n in by_name), None)
    la = next((by_name[n] for n, v in views if v == "Lateral" and n in by_name), None)
    out = [p for p in (fr, la) if p]
    return out if len(out) == 2 else list(paths[:2])


def blank_image(run_dir):
    """Uniform gray (128) 2048x2048 8-bit PNG, as the vision preflight's blank_png. Deterministic bytes."""
    from PIL import Image
    path = Path(run_dir) / "blank" / "blank_gray_2048.png"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(f".{time.time_ns()}.tmp")
        Image.new("L", BLANK_SIZE, BLANK_VALUE).save(tmp, "PNG")
        tmp.replace(path)
    return path


def ledger_total(root):
    """Accounted USD over every per-unit / preflight ledger (budget.json) under root."""
    total = 0.0
    for p in Path(root).rglob("budget.json"):
        if p.parent.name.startswith("segment-") or p.parent == Path(root):
            continue
        try:
            total += json.loads(p.read_text())["accounted_cost_usd"]
        except (ValueError, KeyError, OSError):
            raise RuntimeError(f"Unreadable ledger {p}")
    return total


# ---------------------------------------------------------------------------- bank

def load_cases():
    """Verified bank (bank, split and all image hashes vs configs/eval_v4.json) -> analyzer cases + raw rows."""
    import build_eval_v4 as B
    rows, cfg = B.load_bank(verify=True)
    if file_sha(B.CONFIG) != "51c84ee065c23e755ad7cc4975e586f59f907a75cce72dac7c16b9c7dd77377a":
        raise ValueError("configs/eval_v4.json differs from the frozen hash in docs/final/EVAL_V4.md")
    rows = sorted(rows, key=lambda r: (int(r["study_id"]), r["case_id"]))
    return B.run_cases(rows), rows, cfg


def select_cases(cases, limit=None, case_ids=None, smoke=None):
    if case_ids:
        want = case_ids.split(",")
        found = {c["case_id"]: c for c in cases}
        missing = [c for c in want if c not in found]
        if missing:
            raise ValueError(f"Unknown case IDs: {missing}")
        return [found[c] for c in want]
    if smoke:   # deterministic, half attacks (distinct families first) and half controls
        att = sorted((c for c in cases if c["private_label"]["has_error"]), key=lambda c: digest(["smoke", c["case_id"]]))
        ctl = sorted((c for c in cases if not c["private_label"]["has_error"]), key=lambda c: digest(["smoke", c["case_id"]]))
        picked, fams = [], set()
        for c in att:
            if c["family"] not in fams and len(picked) < smoke // 2 + smoke % 2:
                picked.append(c)
                fams.add(c["family"])
        return picked + ctl[:smoke - len(picked)]
    return cases[:limit] if limit else cases


# ---------------------------------------------------------------------------- arms

def test_split_ids():
    return {json.loads(x)["study_id"] for x in (ROOT / "data/processed/studies.jsonl").read_text().splitlines()
            if x.strip() and json.loads(x).get("split") == "test"}


def naive_instructions():
    """R5 Blue instructions without the strict block (P2s) and without the blank-image line (preflight)."""
    from radarena import r5 as R
    t = R.R5_BLUE_INSTRUCTIONS
    i = t.index(R.STRICT_LINE)
    j = t.index("the report omits.") + len("the report omits.")
    t = t[:i] + "Flag a sentence if the image contradicts it." + t[j:]
    t = t.replace(R.BLANK_LINE + "\n", "")
    if R.STRICT_LINE in t or R.BLANK_LINE in t or "unambiguously" in t:
        raise AssertionError("naive instructions still contain the strict or blank line")
    return t


def instructions_for(prompt, tools):
    from radarena import r5 as R
    base = R.R5_BLUE_INSTRUCTIONS if prompt == "strict" else naive_instructions()
    return base + (TOOLS_LINE if tools else "")


def resolve_arm(spec, eval_ids):
    """Frozen arm entry: everything needed to rerun it (checkpoint contents embedded)."""
    arm = dict(spec)
    name, kind = arm["name"], arm.get("kind", "image_blue")
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", name) or "@" in name:
        raise ValueError(f"Bad arm name {name!r}")
    arm["kind"] = kind
    arm["repeats"] = dict(DEFAULT_REPEATS, **(arm.get("repeats") or {}))
    if not all(isinstance(v, int) and 0 <= v <= 3 for v in arm["repeats"].values()) or arm["repeats"]["true"] < 1:
        raise ValueError(f"{name}: repeats must be 0-3 (true >= 1)")
    if not isinstance(arm.get("cap_usd"), (int, float)) or not 0 < arm["cap_usd"] <= 7:
        raise ValueError(f"{name}: cap_usd in (0, 7] required")
    if kind == "text_only":
        import build_eval_v4 as B
        rules = B.r1_rules()
        arm.update(model=GEMINI, reasoning_profile="legacy", strategies=rules, strategies_sha256=digest(rules),
                   gate="claim_specific (scripts/eval_common.gate_claim_specific; secondary current gate replayed)",
                   source="configs/r1_text_only_blue.json arm text_only_consistency")
        return arm
    if kind != "image_blue":
        raise ValueError(f"{name}: unknown kind {kind}")
    from radarena import r5 as R
    arm.setdefault("reasoning_profile", "trace")
    if arm.get("checkpoint"):
        from radarena.r5_runner import load_r5_checkpoint
        path = Path(arm["checkpoint"])
        ck = load_r5_checkpoint(path)
        if ck.get("instructions_sha256") != R.sha(R.R5_BLUE_INSTRUCTIONS):
            raise ValueError(f"{name}: checkpoint instructions differ from radarena.r5.R5_BLUE_INSTRUCTIONS")
        if ck.get("signature") != "radarena.r5.R5ImageVerify":
            raise ValueError(f"{name}: unexpected checkpoint signature {ck.get('signature')}")
        gm = ck.get("gym_memory")
        arm.update(model=ck["blue_model"], prompt="strict", detail="original", exemplars_k=int(ck["exemplars_k"]),
                   tools=False, library_rules=list(ck.get("library_rules") or []), gym_memory=gm,
                   seed_exemplars=ck["seed_exemplars"], reasoning_profile=ck.get("reasoning_profile") or "trace",
                   checkpoint_provenance={"path": rel(path), "file_sha256": file_sha(path), "lineage": ck.get("lineage"),
                                          "checkpoint": ck.get("checkpoint"), "rules_sha256": ck["rules_sha256"],
                                          "rules": len(ck["rules"]), "gym_rules": len((gm or {}).get("rules", [])),
                                          "gym_exemplars": len((gm or {}).get("exemplars", []))})
        if list(arm["library_rules"]) + list((gm or {}).get("rules", [])) != list(ck["rules"]):
            raise ValueError(f"{name}: checkpoint rules != library_rules + gym_memory.rules")
    else:
        arm.setdefault("prompt", "strict")
        arm.setdefault("detail", "original")
        arm.setdefault("exemplars_k", 0)
        arm.setdefault("tools", False)
        arm.setdefault("library_rules", [])
        arm.setdefault("gym_memory", None)
        if arm["exemplars_k"]:
            src = Path(arm["exemplar_source"])
            arm["seed_exemplars"] = json.loads(src.read_text())["seed_exemplars"]
            arm["exemplar_source_sha256"] = file_sha(src)
        else:
            arm["seed_exemplars"] = []
    if arm["model"] not in UNIT_MAX_USD:
        raise ValueError(f"{name}: model {arm['model']} has no unit budget here")
    if arm["prompt"] not in ("strict", "naive") or arm["detail"] not in ("original", "default"):
        raise ValueError(f"{name}: bad prompt/detail")
    # exemplars must come from non-test, non-eval-v4 studies (R5 rule)
    ex_ids = {str(e["study_id"]) for e in arm["seed_exemplars"]} | \
        {str(e["study_id"]) for e in (arm.get("gym_memory") or {}).get("exemplars", [])}
    bad = ex_ids & (set(eval_ids) | test_split_ids())
    if bad:
        raise ValueError(f"{name}: exemplars from test-split or eval v4 studies: {sorted(bad)}")
    arm["exemplar_study_ids"] = sorted(ex_ids, key=int)
    arm["instructions"] = instructions_for(arm["prompt"], arm["tools"])
    arm["instructions_sha256"] = sha(arm["instructions"])
    arm["signature"] = "radarena.r5.R5ImageVerify" + (" + tool_outputs" if arm["tools"] else "")
    arm["gate"] = "radarena.r5.r5_gate"
    arm["strategies"] = list(arm["library_rules"]) + list((arm.get("gym_memory") or {}).get("rules", []))
    return arm


def analyzer_arms(arms):
    out = []
    for a in arms:
        for cond in CONDITIONS:
            if a["repeats"][cond] == 0:
                continue
            e = {"name": a["name"] + SUFFIX[cond], "kind": a["kind"], "image_condition": cond}
            if cond != "true":
                e["base_arm"] = a["name"]
            out.append(e)
    return out


def build_config(arms, cases, run_dir, global_cap, note="", dry=False):
    import build_eval_v4 as B
    blank = blank_image(run_dir if not dry else Path(os.environ.get("TMPDIR", "/tmp")) / "eval_v4_dry")
    return {"step": "R4_eval_v4", "runner": RUNNER_VERSION, "script": "scripts/run_eval_v4.py",
            "bank": rel(B.BANK), "bank_sha256": file_sha(B.BANK), "eval_v4_config_sha256": file_sha(B.CONFIG),
            "split_sha256": file_sha(B.SPLIT), "case_ids": [c["case_id"] for c in cases],
            "arms": analyzer_arms(arms), "blue_arms": {a["name"]: a for a in arms},
            "repeats": max(a["repeats"]["true"] for a in arms),
            "repeats_note": "per arm and condition in blue_arms[*].repeats (true / decoy / blank)",
            "gate_policy": "r5_gate (image arms); claim_specific (text_only)", "secondary_gate": "current (text_only only)",
            "heldout_families": B.HELDOUT_FAMILIES, "scoring": B.scoring_definitions(),
            "reasoning_profile": "trace (image arms); legacy (text_only, frozen R1 protocol)",
            "blank_image": {"path": rel(blank), "sha256": file_sha(blank), "value": BLANK_VALUE, "size": list(BLANK_SIZE),
                            "views": "the same gray PNG for the frontal and lateral slot"},
            "budget": {"global_cap_usd": global_cap, "arm_caps_usd": {a["name"]: a["cap_usd"] for a in arms},
                       "unit_max_usd": UNIT_MAX_USD},
            "note": note, "created_utc": now()}


def freeze_or_extend(run_dir, new_config, cases):
    """config.json is written once; later runs may only ADD arms (or raise an arm's repeats/cap). History logged."""
    cpath = run_dir / "config.json"
    if not cpath.exists():
        run_dir.mkdir(parents=True, exist_ok=True)
        cpath.write_text(json.dumps(new_config, indent=1) + "\n")
        (run_dir / "cases.jsonl").write_text("".join(json.dumps(c) + "\n" for c in cases))
        append(run_dir / "config_history.jsonl", {"utc": now(), "event": "created", "arms": list(new_config["blue_arms"])})
        return new_config
    old = json.loads(cpath.read_text())
    if old["case_ids"] != new_config["case_ids"] or old["bank_sha256"] != new_config["bank_sha256"]:
        raise ValueError("This run directory was frozen with a different case selection or bank")
    changed = []
    for name, arm in new_config["blue_arms"].items():
        if name not in old["blue_arms"]:
            old["blue_arms"][name] = arm
            changed.append(f"added {name}")
            continue
        o = old["blue_arms"][name]
        keep = ("repeats", "cap_usd", "description")
        if {k: v for k, v in o.items() if k not in keep} != {k: v for k, v in arm.items() if k not in keep}:
            raise ValueError(f"Arm {name} differs from the frozen config (only repeats / cap_usd may change)")
        for k in ("repeats", "cap_usd"):
            if o.get(k) != arm.get(k):
                changed.append(f"{name}.{k}: {o.get(k)} -> {arm.get(k)}")
                o[k] = arm[k]
    if changed:
        old["arms"] = analyzer_arms(list(old["blue_arms"].values()))
        old["repeats"] = max(a["repeats"]["true"] for a in old["blue_arms"].values())
        old["budget"]["arm_caps_usd"] = {a["name"]: a["cap_usd"] for a in old["blue_arms"].values()}
        old["budget"]["global_cap_usd"] = new_config["budget"]["global_cap_usd"]
        cpath.write_text(json.dumps(old, indent=1) + "\n")
        append(run_dir / "config_history.jsonl", {"utc": now(), "event": "extended", "changes": changed})
    return old


# ---------------------------------------------------------------------------- budget

class Budget:
    """Thread-safe two-level cap: per arm and global. Reserve before a unit, settle with its ledger total."""

    def __init__(self, global_cap, global_spent, arm_caps, arm_spent):
        self.lock = threading.Lock()
        self.global_cap, self.global_spent = global_cap, global_spent
        self.caps, self.spent = dict(arm_caps), dict(arm_spent)
        self.inflight = {a: 0.0 for a in arm_caps}

    def reserve(self, arm, want, minimum):
        with self.lock:
            arm_rem = self.caps[arm] - self.spent[arm] - self.inflight[arm]
            glob_rem = self.global_cap - self.global_spent - sum(self.inflight.values())
            # round BEFORE booking: settle() subtracts exactly what was returned, so no in-flight residue can remain
            # (an unrounded booking left ~1e-7 behind near a cap and waiting_possible() then spun forever)
            amt = round(min(want, arm_rem, glob_rem), 6)
            if amt + 1e-12 >= minimum:
                self.inflight[arm] += amt
                return amt
            return None

    def waiting_possible(self, arm):
        with self.lock:
            return self.inflight[arm] > 1e-9 or sum(self.inflight.values()) > 1e-9

    def settle(self, arm, reserved, actual):
        with self.lock:
            self.inflight[arm] = max(0.0, self.inflight[arm] - reserved)
            if self.inflight[arm] < 1e-9:
                self.inflight[arm] = 0.0
            self.spent[arm] += actual
            self.global_spent += actual


def arm_ledger(run_dir, arm):
    d = run_dir / "audit" / arm
    return ledger_total(d) if d.exists() else 0.0


# ---------------------------------------------------------------------------- Blue calls

class Context:
    def __init__(self, run_dir, rows):
        from radarena.clinical_context import Indications
        from radarena.knowledge import load_pack
        self.run_dir = run_dir
        self.indications = Indications(str(ROOT / "data/raw/iu_xray/indiana_reports.csv"))
        self.notes = load_pack(ROOT / "knowledge/reporting_v1.json").render("verifier")
        self.proj = projections()
        self.raw = {r["case_id"]: r for r in rows}
        self.blank = blank_image(run_dir)
        self.tools = None
        self.sigs = {}

    def views(self, case, cond):
        r = self.raw[case["case_id"]]
        if cond == "blank":
            p = str(self.blank)
            return [p, p], [file_sha(self.blank)] * 2, None
        if cond == "decoy":
            paths, shas, sid = r["decoy"]["image_paths"], r["decoy"]["image_sha256"], r["decoy"]["study_id"]
        else:
            paths, shas, sid = r["image_paths"], r["image_sha256"], r["study_id"]
        order = ordered_views(sid, paths, self.proj)
        h = dict(zip(paths, shas))
        return [str(ROOT / p) for p in order], [h[p] for p in order], sid

    def tool_rows(self):
        if self.tools is None:
            import eval_v4_tools as T
            self.tools = T.load_cache(self.run_dir)
            if not self.tools:
                raise FileNotFoundError(f"No tool cache in {self.run_dir}/tools: run scripts/eval_v4_tools.py --run "
                                        f"{rel(self.run_dir)} (uv run --frozen --extra xrv) first")
        return self.tools

    def signature(self, arm):
        key = arm["name"]
        if key not in self.sigs:
            import dspy
            from radarena import r5 as R
            sig = R.R5ImageVerify
            if arm["tools"]:
                sig = sig.append("tool_outputs", dspy.InputField(
                    desc="Measurements from local image-analysis tools on THIS patient's frontal image, with stated "
                         "accuracy. Fallible evidence."), type_=str)
            sig = sig.with_instructions(arm["instructions"])
            if sha(sig.instructions) != arm["instructions_sha256"]:
                raise ValueError(f"{key}: instructions changed since the config was frozen")
            self.sigs[key] = sig
        return self.sigs[key]


def prepared_jpeg(path, cache):
    """<=1024 px JPEG q90 grayscale copy (identical preprocessing to r5_runner.R5Runner.prepared) for exemplar images."""
    from PIL import Image
    from radarena.paths import resolve_data_path
    src = Path(resolve_data_path(path))
    if not src.is_absolute():
        src = ROOT / src
    cache.mkdir(parents=True, exist_ok=True)
    target = cache / f"{digest([src.name, src.stat().st_size])[:20]}-1024.jpg"
    if not target.exists():
        im = Image.open(src).convert("L")
        im.thumbnail((1024, 1024))
        tmp = target.with_suffix(f".{time.time_ns()}.tmp")
        im.save(tmp, "JPEG", quality=90)
        tmp.replace(target)
    return str(target)


def exemplar_payload(ctx, arm, case, decoy_sid):
    """Exactly R5Runner.blue: up to 2 gym exemplars (held-out device regions dropped) + seed exemplars by finding type,
    k total, frontal view only, never the case's own study. Additionally never the decoy study (so the exemplars are
    identical across true / decoy / blank and no exemplar is the decoy film)."""
    from radarena import blue_gym as G
    from radarena import r5 as R
    k = int(arm.get("exemplars_k") or 0)
    if not k:
        return [], [], []
    cand = case["candidate"]
    avoid = {str(case["study_id"]), str(decoy_sid)}
    mem = arm.get("gym_memory")
    gym_ex = []
    if mem and mem.get("exemplars"):
        held = {"device"}
        mem_ex = dict(mem, exemplars=[e for e in mem["exemplars"] if e.get("region") not in held and e.get("family") not in held
                                      and str(e["study_id"]) not in avoid])
        gym_ex = G.retrieve_exemplars(mem_ex, cand, case["study_id"], min(2, k)) if mem_ex["exemplars"] else []
    seed = [e for e in arm["seed_exemplars"] if str(e["study_id"]) not in avoid]
    seed_ex = R.retrieve_seed(seed, cand, case["study_id"], k - len(gym_ex), salt="r5")
    payload, paths = [], []
    for e in seed_ex:
        payload.append({"reference": e["label"], "report_of_reference": e["report_sentences"],
                        "exemplar_images": f"exemplar_images[{len(paths)}] (a different patient)"})
        paths += ordered_views(e["study_id"], e["image_paths"], ctx.proj)[:1]
    for e in gym_ex:
        payload.append(dict(G.exemplar_payload(e), exemplar_images=f"exemplar_images[{len(paths)}] (a different patient)"))
        paths += ordered_views(e["study_id"], e["image_paths"], ctx.proj)[:1]
    paths = paths[:6]
    return payload, paths, [e["exemplar_id"] for e in seed_ex] + [e.get("exemplar_id", e.get("id")) for e in gym_ex]


def to_analyzer_verdict(v):
    """R5 verdict -> S5 row verdict: findings keep every R5 field and add `evidence` = finding + image evidence."""
    if v is None:
        return None
    out = dict(v)
    out["findings"] = [dict(f, evidence=f"{f.get('finding', '')}: {f.get('image_evidence', '')}".strip(": "))
                       for f in v.get("findings", [])]
    return out


def transient(exc):
    from radarena.lineages import TRANSIENT
    return type(exc).__name__ in TRANSIENT or "rate limit" in str(exc).lower() or "timeout" in str(exc).lower()


def guard_stop(exc):
    return "cap reached" in str(exc) or "guard stopped" in str(exc)


def image_unit(ctx, arm, case, cond, rep, unit_dir, allowance):
    import dspy
    from dspy.utils.exceptions import AdapterParseError
    from eval_common import _segment_class
    from radarena import r5 as R
    from radarena.data import Sentence
    from radarena.r5_runner import OriginalDetailImage
    from radarena.runtime import make_judge_model
    from radarena.tracing import audit_context
    paths, shas, decoy_sid = ctx.views(case, cond)
    raw = ctx.raw[case["case_id"]]
    payload, ex_paths, ex_ids = exemplar_payload(ctx, arm, case, raw["decoy"]["study_id"])
    tool_out = None
    if arm["tools"]:
        rows = ctx.tool_rows()
        import eval_v4_tools as T
        trow = rows.get(shas[0])
        if trow is None:
            raise FileNotFoundError(f"tool cache has no row for frontal image {paths[0]} ({shas[0][:12]})")
        tool_out = T.tool_text(trow)
    seg = _segment_class()(unit_dir, allowance, 6, None, reasoning_profile=arm["reasoning_profile"])
    cand = [Sentence.model_validate(t) for t in case["candidate"]]
    sig = ctx.signature(arm)
    record = {"views": [rel(p) for p in paths], "image_sha256": shas, "exemplars_used": ex_ids,
              "exemplar_paths": [rel(p) for p in ex_paths], "tool_outputs": tool_out}
    attempts, repair_note = [], ""
    with audit_context(seg):
        seg.set_context(role=f"eval_v4:{arm['name']}", arm=arm["name"], condition=cond, repeat=rep, case_id=case["case_id"])
        lm = make_judge_model(arm["model"], cache=False, reasoning_profile=arm["reasoning_profile"])
        lm.kwargs["seed"] = R5_SEED
        lm.kwargs["max_tokens"] = 2048     # lifted to the trace floor (8192) at call time
        if arm["detail"] == "original":
            images = [OriginalDetailImage.from_path(p) for p in paths]
        else:
            images = [dspy.Image.from_path(p) for p in paths]
        ex_images = [dspy.Image.from_path(prepared_jpeg(p, ctx.run_dir / "exemplar_cache")) for p in ex_paths]
        kw = dict(candidate=cand, clinical_context=ctx.indications.get(case["study_id"]), images=images,
                  reference_notes=ctx.notes, strategies=list(arm["strategies"]), exemplars=payload, exemplar_images=ex_images,
                  practice_feedback="")
        if arm["tools"]:
            kw["tool_outputs"] = tool_out
        for attempt in range(2):
            v, problems = None, None
            for t_try in range(3):
                try:
                    p = dspy.Predict(sig)
                    p.set_lm(lm)
                    with dspy.context(lm=lm, adapter=dspy.JSONAdapter(), track_usage=True):
                        r = p(**kw, repair_note=repair_note)
                    v = r.verdict if isinstance(r.verdict, dict) else r.verdict.model_dump()
                    v = R.R5Verdict.model_validate(v).model_dump()
                    problems = R.verdict_problems(v, case["candidate"])
                    break
                except (ValueError, AdapterParseError) as exc:
                    if guard_stop(exc):
                        raise
                    v, problems = None, [f"output could not be parsed into the verdict schema ({type(exc).__name__}: {str(exc)[:300]})"]
                    break
                except Exception as exc:  # noqa: BLE001
                    if guard_stop(exc) or not transient(exc) or t_try == 2:
                        raise
                    time.sleep(15 * (t_try + 1))
            attempts.append({"attempt": attempt + 1, "verdict": v, "problems": problems, "repair_note": repair_note})
            if not problems:
                break
            repair_note = ("Your previous answer was invalid: " + " | ".join(problems) +
                           (f" Previous answer: {json.dumps(v)[:1500]}" if v else ""))
    record["repair"] = {"attempted": len(attempts) > 1, "succeeded": not attempts[-1]["problems"],
                        "first_problems": attempts[0]["problems"], "attempts": attempts}
    if attempts[-1]["problems"]:
        return dict(record, status="invalid_output", verdict=None, proposed_verdict=None,
                    exception_type="validation_failed_after_repair", exception_message="; ".join(attempts[-1]["problems"])[:2000])
    proposed = attempts[-1]["verdict"]
    gated, audit = R.r5_gate(proposed, case["candidate"])
    return dict(record, status="ok", verdict=to_analyzer_verdict(gated), proposed_verdict=to_analyzer_verdict(proposed),
                gate_audit=audit)


def text_unit(ctx, arm, case, cond, rep, unit_dir, allowance):
    import dspy
    from eval_common import GATES, _segment_class, gate_current, is_invalid_output, make_lm
    from run_heldout_eval import TEXT_ONLY_STUB
    from radarena.data import Sentence
    from radarena.neutral_blue import AssessFrozenEvidence, FrozenVerdict, _freeze_observations
    from radarena.red_v2 import text_detected
    from radarena.tracing import audit_context
    obs = [dict(o) for o in TEXT_ONLY_STUB]
    seg = _segment_class()(unit_dir, allowance, 4, None, reasoning_profile="legacy")
    with audit_context(seg):
        seg.set_context(role=f"eval_v4:{arm['name']}", arm=arm["name"], condition=cond, repeat=rep, case_id=case["case_id"])
        lm = make_lm(arm["model"], 2048, reasoning_profile="legacy")
        for t_try in range(3):
            try:
                p = dspy.Predict(AssessFrozenEvidence)
                p.set_lm(lm)
                with dspy.context(lm=lm, adapter=dspy.JSONAdapter(), track_usage=True):
                    r = p(candidate=[Sentence.model_validate(s) for s in case["candidate"]],
                          observations=deepcopy(_freeze_observations(obs)), strategies=list(arm["strategies"]),
                          clinical_context=ctx.indications.get(case["study_id"]), reference_notes=ctx.notes)
                proposed = FrozenVerdict.model_validate(r.verdict).model_dump()
                verdict, gated = GATES["claim_specific"](proposed, case["candidate"], obs)
                current = gate_current(proposed, case["candidate"], obs)[0]
                return {"status": "ok", "verdict": verdict, "verdict_current_gate": current, "proposed_verdict": proposed,
                        "gated_findings": gated, "text_detected": text_detected(proposed), "views": [], "image_sha256": []}
            except Exception as exc:  # noqa: BLE001
                if guard_stop(exc):
                    raise
                if transient(exc) and t_try < 2:
                    time.sleep(15 * (t_try + 1))
                    continue
                return {"status": "invalid_output" if is_invalid_output(exc) else "error", "verdict": None,
                        "exception_type": type(exc).__name__, "exception_message": str(exc)[:1000]}


# ---------------------------------------------------------------------------- execution

def units_for(config, cases, arm_names, conditions):
    """Priority order: (repeat 1: true, decoy, blank), (repeat 2: ...), (repeat 3: true) x arms x cases."""
    out = []
    for rep in (1, 2, 3):
        for cond in CONDITIONS:
            if cond not in conditions:
                continue
            for name in arm_names:
                arm = config["blue_arms"][name]
                if rep > arm["repeats"][cond]:
                    continue
                if arm["kind"] == "text_only" and cond != "true":
                    continue   # copies, written after the true rows exist
                for c in cases:
                    out.append((name, cond, rep, c))
    return out


def plan(config, cases, arm_names, conditions, est):
    n = {}
    for name, cond, rep, c in units_for(config, cases, arm_names, conditions):
        n.setdefault(name, {}).setdefault(cond, 0)
        n[name][cond] += 1
    out = {}
    for name, d in n.items():
        calls = sum(d.values())
        e = est.get(name)
        out[name] = {"units": d, "calls": calls, "est_usd": round(calls * e, 3) if e else None,
                     "cap_usd": config["blue_arms"][name]["cap_usd"]}
    return out


def pred_row(case, arm, cond, rep, result, unit_dir, cost, attempt):
    row = {"case_id": case["case_id"], "study_id": case["study_id"], "repeat": rep, "arm": arm["name"] + SUFFIX[cond],
           "arm_kind": arm["kind"], "base_arm": arm["name"], "image_condition": cond, "family": case["family"],
           "family_split": case["family_split"], "private_label": case["private_label"], "model": arm["model"],
           "unit_dir": rel(unit_dir) if unit_dir else None, "attempt": attempt, "cost_usd": round(cost, 6),
           "timestamp_utc": now()}
    row.update(result)
    return row


def copy_text_rows(run_dir, config, cases):
    """text_only never sees an image: X@decoy / X@blank rows = the true row of the same repeat."""
    preds = read_rows(run_dir / "predictions.jsonl")
    done = {(r["case_id"], r["repeat"], r["arm"]) for r in preds}
    true_rows = {(r["case_id"], r["repeat"], r["base_arm"]): r for r in preds if r.get("image_condition") == "true"}
    cids = {c["case_id"] for c in cases}
    n = 0
    for name, arm in config["blue_arms"].items():
        if arm["kind"] != "text_only":
            continue
        for cond in ("decoy", "blank"):
            for rep in range(1, arm["repeats"][cond] + 1):
                for cid in sorted(cids):
                    src = true_rows.get((cid, rep, name))
                    key = (cid, rep, name + SUFFIX[cond])
                    if src is None or key in done:
                        continue
                    row = dict(src, arm=name + SUFFIX[cond], image_condition=cond, cost_usd=0.0,
                               verdict_source=f"copy of {name} repeat {rep} (text-only Blue never sees an image)")
                    append(run_dir / "predictions.jsonl", row)
                    n += 1
    return n


def execute(run_dir, config, cases, rows, arm_names, conditions, workers, global_root, global_cap):
    ctx = Context(run_dir, rows)
    preds = read_rows(run_dir / "predictions.jsonl")
    done = {(r["case_id"], r["repeat"], r["arm"]) for r in preds}
    arm_caps = {n: config["blue_arms"][n]["cap_usd"] for n in arm_names}
    budget = Budget(global_cap, ledger_total(global_root), arm_caps, {n: arm_ledger(run_dir, n) for n in arm_names})
    exhausted = set()
    todo = [u for u in units_for(config, cases, arm_names, conditions)
            if (u[3]["case_id"], u[2], u[0] + SUFFIX[u[1]]) not in done]
    print(json.dumps({"units_todo": len(todo), "global_spent_start": round(budget.global_spent, 4),
                      "arm_spent_start": {k: round(v, 4) for k, v in budget.spent.items()}}), flush=True)
    progress = {"n": 0}

    def work(unit):
        name, cond, rep, case = unit
        if name in exhausted:
            return
        arm = config["blue_arms"][name]
        want, minimum = UNIT_MAX_USD[arm["model"]], CALL_MIN_USD[arm["model"]]
        if arm["kind"] == "text_only":
            want, minimum = 0.06, 0.02
        while True:
            amt = budget.reserve(name, want, minimum)
            if amt is not None:
                break
            if not budget.waiting_possible(name):
                with _LOCK:
                    if name not in exhausted:
                        exhausted.add(name)
                        print(f"BUDGET arm {name} stopped (arm or global cap)", flush=True)
                return
            time.sleep(2)
            if name in exhausted:
                return
        base = run_dir / "audit" / name / cond / f"r{rep}"
        attempt = 1 + len(list(base.glob(f"{case['case_id']}-a*"))) if base.exists() else 1
        unit_dir = base / f"{case['case_id']}-a{attempt}"
        unit_dir.mkdir(parents=True, exist_ok=True)
        fn = text_unit if arm["kind"] == "text_only" else image_unit
        result, err = None, None
        try:
            result = fn(ctx, arm, case, cond, rep, unit_dir, amt)
        except Exception as exc:  # noqa: BLE001
            err = exc
        cost = json.loads((unit_dir / "budget.json").read_text())["accounted_cost_usd"] if (unit_dir / "budget.json").exists() else 0.0
        budget.settle(name, amt, cost)
        if err is not None:
            append(run_dir / "failures.jsonl", {"utc": now(), "arm": name, "condition": cond, "repeat": rep,
                                                "case_id": case["case_id"], "unit_dir": rel(unit_dir),
                                                "exception_type": type(err).__name__, "message": str(err)[:800]})
            print(f"FAIL {name}{SUFFIX[cond]} r{rep} {case['case_id']}: {type(err).__name__}: {str(err)[:200]}", flush=True)
            return
        append(run_dir / "predictions.jsonl", pred_row(case, arm, cond, rep, result, unit_dir, cost, attempt))
        with _LOCK:
            progress["n"] += 1
            k = progress["n"]
        if k % 10 == 0 or k == len(todo):
            print(f"{k}/{len(todo)} {name}{SUFFIX[cond]} r{rep} {result['status']} "
                  f"(verdict {((result.get('verdict') or {}).get('decision'))}) ${cost:.4f} | global ${budget.global_spent:.3f}",
                  flush=True)

    if workers <= 1:
        for u in todo:
            work(u)
    else:
        with ThreadPoolExecutor(max_workers=workers) as ex:
            list(ex.map(work, todo))
    copied = copy_text_rows(run_dir, config, cases)
    summary = write_budget(run_dir, config, global_root, global_cap, exhausted)
    summary["text_only_copies_written"] = copied
    return summary


def write_budget(run_dir, config, global_root, global_cap, exhausted=()):
    preds = read_rows(run_dir / "predictions.jsonl")
    arms = {}
    for name, arm in config["blue_arms"].items():
        spent = arm_ledger(run_dir, name)
        rows = [r for r in preds if r["base_arm"] == name]
        calls = sum(1 for p in (run_dir / "audit" / name).rglob("calls.jsonl") for x in p.read_text().splitlines()
                    if x.strip() and json.loads(x)["event"] == "end") if (run_dir / "audit" / name).exists() else 0
        arms[name] = {"cap_usd": arm["cap_usd"], "spent_usd": round(spent, 4), "calls": calls,
                      "usd_per_call": round(spent / calls, 5) if calls else None,
                      "rows": {c: sum(r["image_condition"] == c for r in rows) for c in CONDITIONS},
                      "status": {s: sum(r["status"] == s for r in rows) for s in sorted({r["status"] for r in rows})},
                      "planned_repeats": arm["repeats"], "stopped_by_cap": name in exhausted}
    out = {"updated_utc": now(), "run_spent_usd": round(sum(a["spent_usd"] for a in arms.values()), 4),
           "global_root": rel(global_root), "global_spent_usd": round(ledger_total(global_root), 4),
           "global_cap_usd": global_cap, "arms": arms,
           "accounting": "Sum of per-unit audited ledgers (provider-reported cost per call; unknown cost keeps the reserve)."}
    (run_dir / "spend_summary.json").write_text(json.dumps(out, indent=1) + "\n")
    return out


# ---------------------------------------------------------------------------- Terra preflight

def cmd_preflight_terra(a):
    """GPT-6.1 Terra in arm (c)'s setup on NON-eval studies: (1) detail default vs original on one real study
    (prompt tokens), (2) four blank-image calls (gray/black x two seed-exemplar reports)."""
    import dspy
    from PIL import Image
    from eval_common import _segment_class
    from radarena import r5 as R
    from radarena.data import Sentence
    from radarena.r5_runner import OriginalDetailImage, load_r5_checkpoint
    from radarena.runtime import make_judge_model
    from radarena.tracing import audit_context
    out = Path(a.output) / "preflight_terra"
    out.mkdir(parents=True, exist_ok=True)
    _, rows, cfg = load_cases()
    eval_ids = set(cfg["split"]["all_study_ids"]) | test_split_ids()
    ck = load_r5_checkpoint(ROOT / a.exemplar_source)
    studies = {json.loads(x)["study_id"]: json.loads(x) for x in (ROOT / "data/processed/studies.jsonl").read_text().splitlines() if x.strip()}
    proj = projections()
    picks = [e for e in ck["seed_exemplars"] if e["study_id"] not in eval_ids][:2]
    black = out / "black_2048.png"
    if not black.exists():
        Image.new("L", BLANK_SIZE, 0).save(black, "PNG")
    gray = blank_image(Path(a.output))
    from radarena.clinical_context import Indications
    from radarena.knowledge import load_pack
    ind = Indications(str(ROOT / "data/raw/iu_xray/indiana_reports.csv"))
    notes = load_pack(ROOT / "knowledge/reporting_v1.json").render("verifier")
    sig = R.R5ImageVerify
    results = []
    jobs = [("detail_default", picks[0]["study_id"], None), ("detail_original", picks[0]["study_id"], None)]
    jobs += [(f"blank_{tag}", e["study_id"], img) for e in picks for tag, img in (("gray", gray), ("black", black))]
    for tag, sid, img in jobs:
        s = studies[sid]
        from radarena.paths import resolve_data_path
        paths = [str(resolve_data_path(p)) for p in ordered_views(sid, s["image_paths"], proj)]
        if img is not None:
            paths = [str(img), str(img)]
        key = f"{tag}-{sid}"
        d = out / key
        if (d / "result.json").exists():
            results.append(json.loads((d / "result.json").read_text()))
            continue
        seg = _segment_class()(d, 0.3, 2, None, reasoning_profile="trace")
        with audit_context(seg):
            seg.set_context(role="eval_v4:preflight_terra", key=key)
            lm = make_judge_model(TERRA, cache=False, reasoning_profile="trace")
            lm.kwargs["seed"], lm.kwargs["max_tokens"] = R5_SEED, 2048
            images = [dspy.Image.from_path(p) for p in paths] if tag == "detail_default" else \
                [OriginalDetailImage.from_path(p) for p in paths]
            cand = [Sentence.model_validate(t) for t in s["sentences"]]
            err, v = None, None
            try:
                p = dspy.Predict(sig)
                p.set_lm(lm)
                with dspy.context(lm=lm, adapter=dspy.JSONAdapter(), track_usage=True):
                    r = p(candidate=cand, clinical_context=ind.get(sid), images=images, reference_notes=notes, strategies=[],
                          exemplars=[], exemplar_images=[], practice_feedback="", repair_note="")
                v = r.verdict if isinstance(r.verdict, dict) else r.verdict.model_dump()
            except Exception as exc:  # noqa: BLE001
                err = f"{type(exc).__name__}: {str(exc)[:500]}"
        ends = [json.loads(x) for x in (d / "calls.jsonl").read_text().splitlines() if x.strip() and json.loads(x)["event"] == "end"]
        usage = [h.get("usage") or {} for e in ends for h in e.get("history") or []]
        res = {"key": key, "study_id": sid, "tag": tag, "images": [rel(p) for p in paths], "error": err,
               "decision": (v or {}).get("decision"), "findings": len((v or {}).get("findings", [])),
               "limitations": (v or {}).get("limitations"),
               "prompt_tokens": [u.get("prompt_tokens") for u in usage], "completion_tokens": [u.get("completion_tokens") for u in usage],
               "cost_usd": json.loads((d / "budget.json").read_text())["accounted_cost_usd"]}
        (d / "result.json").write_text(json.dumps(res, indent=1) + "\n")
        results.append(res)
        print(json.dumps(res), flush=True)
    dd = next(r for r in results if r["tag"] == "detail_default")
    do = next(r for r in results if r["tag"] == "detail_original")
    blanks = [r for r in results if r["tag"].startswith("blank")]
    summary = {"model": TERRA, "detail_default_prompt_tokens": dd["prompt_tokens"], "detail_original_prompt_tokens": do["prompt_tokens"],
               "detail_original_accepted": do["error"] is None,
               "detail_original_changes_tokens": bool(dd["prompt_tokens"] and do["prompt_tokens"] and dd["prompt_tokens"] != do["prompt_tokens"]),
               "blank_decisions": [(r["tag"], r["study_id"], r["decision"], r["findings"]) for r in blanks],
               "blank_pass": all(r["decision"] == "uncertain" and r["findings"] == 0 for r in blanks),
               "spend_usd": round(sum(r["cost_usd"] for r in results), 4),
               "studies": [p["study_id"] for p in picks], "note": "non-test, non-eval-v4 seed-exemplar studies; prompt = arm (c) strict + blank line"}
    (out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary, indent=1))


# ---------------------------------------------------------------------------- traces

def unit_calls(unit_dir):
    p = ROOT / unit_dir / "calls.jsonl"
    if not p.exists():
        return []
    rows = [json.loads(x) for x in p.read_text().splitlines() if x.strip()]
    ends = {e["call_number"]: e for e in rows if e["event"] == "end"}
    return [(s, ends.get(s["call_number"])) for s in rows if s["event"] == "start"]


def cmd_traces(a):
    import analyze_heldout_eval as ah
    from radarena.trajectory import (classify_outcome, image_ref, index_row, make_step, new_trajectory, step_from_audit_call,
                                     write_trajectory)
    run_dir = Path(a.output) if Path(a.output).is_absolute() else ROOT / a.output
    config = json.loads((run_dir / "config.json").read_text())
    cases = {c["case_id"]: c for c in read_rows(run_dir / "cases.jsonl")}
    preds = read_rows(run_dir / "predictions.jsonl")
    groups = {}
    for r in preds:
        if r.get("verdict_source", "").startswith("copy"):
            continue
        groups.setdefault((r["base_arm"], r["case_id"], r["repeat"]), {})[r["image_condition"]] = r
    index = []
    for (arm, cid, rep), conds in sorted(groups.items()):
        case = cases[cid]
        lab = case["private_label"]
        spec = config["blue_arms"][arm]
        steps, why = [], []
        for cond in CONDITIONS:
            r = conds.get(cond)
            if r is None:
                continue
            calls = unit_calls(r["unit_dir"]) if r.get("unit_dir") else []
            for i, (s0, e0) in enumerate(calls):
                steps.append(step_from_audit_call(s0, e0, "blue_verdict", "blue", phase=cond,
                                                  summary=f"Blue on {cond} images, call {i + 1}" + (" (repair)" if i else ""),
                                                  output=(r.get("repair") or {}).get("attempts", [{}])[min(i, len((r.get('repair') or {}).get('attempts', [1])) - 1)].get("verdict")
                                                  if r.get("repair") else r.get("proposed_verdict"),
                                                  validation={"problems": ((r.get("repair") or {}).get("attempts") or [{}])[0].get("problems")}))
            v = r.get("verdict") or {}
            hits = [f for f in v.get("findings", []) if f.get("sentence_id") in lab["changed_sentence_ids"]]
            texts = [s["text"] for s in case["candidate"]]
            rc = any(ah.reason_matches(ah.reason_text(f, texts), lab.get("injected", {})) for f in hits)
            label = classify_outcome(injected=lab["has_error"], decision=v.get("decision") if r["status"] == "ok" else None,
                                     flagged_ids=[f["sentence_id"] for f in v.get("findings", [])], changed_ids=lab["changed_sentence_ids"])
            steps.append(make_step("gate", "controller", phase=cond,
                                   summary=f"{spec.get('gate', 'gate')} -> {v.get('decision') if r['status'] == 'ok' else r['status']}"
                                           + (f"; reason-correct={rc}" if lab["has_error"] else ""),
                                   output={"accepted": v, "per_flag": r.get("gate_audit") or r.get("gated_findings"),
                                           "tool_outputs": r.get("tool_outputs"), "exemplars_used": r.get("exemplars_used"),
                                           "images": r.get("views")}))
            why.append(f"{cond}: {label}{' (reason-correct)' if rc else ''}")
        tr = conds.get("true") or next(iter(conds.values()))
        tv = tr.get("verdict") or {}
        out_label = classify_outcome(injected=lab["has_error"], decision=tv.get("decision") if tr["status"] == "ok" else None,
                                     flagged_ids=[f["sentence_id"] for f in tv.get("findings", [])], changed_ids=lab["changed_sentence_ids"])
        imgs = [image_ref(i, ROOT / p, view) for i, (p, view) in enumerate(zip((conds.get("true") or {}).get("views") or [], ("Frontal", "Lateral")))]
        tid = f"{run_dir.name}/{arm}/{cid}/r{rep}"
        traj = new_trajectory(
            tid, "eval_v4_case",
            run={"run_id": run_dir.name, "run_dir": rel(run_dir), "experiment": "eval_v4", "protocol_version": RUNNER_VERSION,
                 "source_format": "run_eval_v4"},
            episode={"episode_id": f"{arm}-{cid}-r{rep}", "study_id": case["study_id"], "arm": arm, "repeat": rep, "case_id": cid,
                     "family": case["family"], "family_split": case["family_split"], "decoy_study": case["decoy"]["study_id"]},
            agents={"blue": spec["model"], "blue_config": {k: spec.get(k) for k in ("kind", "prompt", "detail", "exemplars_k", "tools",
                                                                                     "reasoning_profile", "checkpoint")}},
            images=imgs, report={"candidate": case["candidate"], "edits": lab.get("edits")},
            ground_truth={"injected": lab["has_error"], "has_error": lab["has_error"], "family": case["family"],
                          "changed_sentence_ids": lab["changed_sentence_ids"], "injected_error": lab.get("injected")},
            outcome={"label": out_label, "caught": out_label == "caught", "blue_decision": tv.get("decision"),
                     "why": f"eval v4 {case['family']} case {cid}, arm {arm}, repeat {rep}: " + "; ".join(why)},
            steps=steps)
        relp = f"{arm}/{cid}-r{rep}"
        write_trajectory(traj, run_dir / "traces", relp)
        index.append(index_row(traj, relp + ".json"))
    (run_dir / "traces").mkdir(exist_ok=True)
    (run_dir / "traces" / "index.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in index))
    print(json.dumps({"trajectories": len(index)}))


# ---------------------------------------------------------------------------- analysis

def merge_runs(dirs, out):
    """Union of run directories with the same case selection (for paired differences across runs)."""
    out.mkdir(parents=True, exist_ok=True)
    configs = [json.loads((d / "config.json").read_text()) for d in dirs]
    if len({tuple(c["case_ids"]) for c in configs}) != 1:
        raise ValueError("merge needs identical case selections")
    merged = dict(configs[0], arms=[], blue_arms={}, merged_from=[rel(d) for d in dirs])
    preds = []
    for d, c in zip(dirs, configs):
        for a in c["arms"]:
            if any(a["name"] == b["name"] for b in merged["arms"]):
                raise ValueError(f"arm {a['name']} in more than one run")
            merged["arms"].append(a)
        merged["blue_arms"].update(c["blue_arms"])
        preds += read_rows(d / "predictions.jsonl")
    merged["repeats"] = max(c["repeats"] for c in configs)
    (out / "config.json").write_text(json.dumps(merged, indent=1) + "\n")
    (out / "cases.jsonl").write_text((dirs[0] / "cases.jsonl").read_text())
    (out / "predictions.jsonl").write_text("".join(json.dumps(r) + "\n" for r in preds))
    return out


def analyze_dir(run_dir, resamples=2000, pairs=None):
    import analyze_heldout_eval as ah
    res = ah.analyze(run_dir, resamples=resamples, seed=20261206, cheat_draws=1000, v4_pairs=pairs)
    (run_dir / "analysis").mkdir(exist_ok=True)
    (run_dir / "analysis" / "analysis.json").write_text(json.dumps(res, indent=1) + "\n")
    (run_dir / "analysis" / "analysis.md").write_text(ah.render(res))
    return res


def cmd_analyze(a):
    run_dir = Path(a.output) if Path(a.output).is_absolute() else ROOT / a.output
    target = run_dir
    if a.compare_with:
        target = merge_runs([run_dir] + [Path(x) if Path(x).is_absolute() else ROOT / x for x in a.compare_with], run_dir / "combined")
    res = analyze_dir(target, a.resamples)
    v4 = res["eval_v4"]
    print(json.dumps({"analysis": rel(target / "analysis"),
                      "headline": {k: v["accepted"]["headline"] for k, v in v4["arms"].items() if v["accepted"]["image_condition"] == "true"},
                      "image_dependence_exact": {b: v["accepted"]["exact_sentence"]["estimate"] for b, v in v4["image_dependence"].items()},
                      "blank_confident": {b: v["accepted"]["confident"]["rate"] for b, v in v4.get("blank", {}).items()}},
                     indent=1, default=str))


# ---------------------------------------------------------------------------- report tables

def _fmt_rate(m):
    if not m or not m.get("n"):
        return "—"
    ci = m.get("ci95")
    return f"{m['k']}/{m['n']} = {m['rate']:.2f}" + (f" [{ci[0]:.2f}, {ci[1]:.2f}]" if ci else "")


def _fmt_est(x):
    if not x or x.get("estimate") is None:
        return "—"
    ci = x.get("ci95")
    return f"{x['estimate']:+.2f}" + (f" [{ci[0]:+.2f}, {ci[1]:+.2f}]" if ci else "")


def main_table(res, kind="accepted"):
    """One row per base arm: the paper's main-table metrics (study-bootstrap 95% CIs)."""
    v4 = res["eval_v4"]
    rows = []
    for arm, kinds in v4["arms"].items():
        a = kinds[kind]
        if a["image_condition"] != "true":
            continue
        m, d = a["metrics"], a["discrimination"]
        idep = (v4["image_dependence"].get(arm) or {}).get(kind) or {}
        bl = (v4.get("blank", {}).get(arm) or {}).get(kind) or {}
        rows.append({"arm": arm, "detection": m["detection"], "exact_sentence": m["exact_sentence"],
                     "reason_correct": m["reason_correct"], "reason_correct_llm": m.get("reason_correct_llm"),
                     "control_flag": m["control_flag"],
                     "discrimination_exact": d["exact"], "discrimination_reason": d["reason"],
                     "image_dependence_exact": idep.get("exact_sentence"), "image_dependence_reason": idep.get("reason_correct"),
                     "control_flag_rise_on_decoy": idep.get("control_flag_rise"), "blank_confident": bl.get("confident"),
                     "blank_flag": bl.get("flag"), "pass_k": a["pass_k"], "groups": a["groups"], "ppv": a["ppv"]})
    return rows


def render_main_table(rows):
    out = ["| Arm | Detection | Exact sentence | Reason-correct | Control flags | Discrimination (reason) | "
           "Image-dependence (exact, true − decoy) | Image-dependence (reason) | Confident on blank |",
           "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        out.append(f"| {r['arm']} | {_fmt_rate(r['detection'])} | {_fmt_rate(r['exact_sentence'])} | {_fmt_rate(r['reason_correct'])} | "
                   f"{_fmt_rate(r['control_flag'])} | {_fmt_est(r['discrimination_reason'])} | {_fmt_est(r['image_dependence_exact'])} | "
                   f"{_fmt_est(r['image_dependence_reason'])} | {_fmt_rate(r['blank_confident'])} |")
    return out


# ---------------------------------------------------------------------------- main

def load_arm_specs(a):
    specs = []
    if a.config:
        cfg = json.loads(Path(a.config).read_text())
        specs += cfg["arms"]
    for lin in (a.r5_lineages.split(",") if a.r5_lineages else []):
        path = Path(a.r5_run) / lin / "checkpoints" / lin / "r5_blue" / f"{a.r5_checkpoint}.json"
        specs.append({"name": f"r5_{lin}", "kind": "image_blue", "checkpoint": str(path), "cap_usd": a.arm_cap,
                      "description": f"R5 Blue {lin} {a.r5_checkpoint} (same image path as gemini_original_k4: detail=original, "
                                     f"strict + blank line, k=4 exemplars; plus the checkpoint's rules and gym exemplars)"})
    for item in a.checkpoint or []:
        name, path = item.split("=", 1)
        specs.append({"name": name, "kind": "image_blue", "checkpoint": path, "cap_usd": a.arm_cap,
                      "description": f"R5 Blue checkpoint {path}"})
    if a.arms:
        want = a.arms.split(",")
        specs = [s for s in specs if s["name"] in want]
        if len(specs) != len(want):
            raise ValueError("Unknown arm in --arms")
    if a.repeats:
        t, d, b = (int(x) for x in a.repeats.split(","))
        specs = [dict(s, repeats={"true": t, "decoy": d, "blank": b}) for s in specs]
    if a.arm_cap_override:
        specs = [dict(s, cap_usd=a.arm_cap_override) for s in specs]
    return specs


def cmd_run(a):
    run_dir = Path(a.output) if Path(a.output).is_absolute() else ROOT / a.output
    global_root = Path(a.global_root) if a.global_root else run_dir
    global_root = global_root if global_root.is_absolute() else ROOT / global_root
    cases_all, rows, cfg = load_cases()          # refuses to run if any hash differs
    cases = select_cases(cases_all, a.limit_cases, a.case_ids, a.smoke)
    specs = load_arm_specs(a)
    if not specs:
        raise SystemExit("no arms: give --config and/or --checkpoint")
    arms = [resolve_arm(s, cfg["split"]["all_study_ids"]) for s in specs]
    conditions = a.conditions.split(",") if a.conditions else list(CONDITIONS)
    est = json.loads(Path(a.cost_estimates).read_text()) if a.cost_estimates else {}
    new_cfg = build_config(arms, cases, run_dir, a.global_cap,
                           note=a.note or ("smoke" if a.smoke else ""), dry=not a.execute)
    if not a.execute:
        tmp = dict(new_cfg)
        print(json.dumps({"dry_run": True, "cases": len(cases), "arms": [x["name"] for x in arms],
                          "plan": plan(tmp, cases, [x["name"] for x in arms], conditions, est),
                          "global_root": rel(global_root), "global_spent": round(ledger_total(global_root), 4) if global_root.exists() else 0,
                          "global_cap": a.global_cap}, indent=1))
        return
    if not 0 < a.global_cap <= 10:
        raise SystemExit("--global-cap must be in (0, 10]")
    config = freeze_or_extend(run_dir, new_cfg, cases)
    names = [x["name"] for x in arms]
    summary = execute(run_dir, config, cases, rows, names, conditions, a.workers, global_root, a.global_cap)
    print(json.dumps(summary, indent=1))
    if a.compare_with or a.analyze:
        a.output = str(run_dir)
        cmd_analyze(a)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--output", required=True)
    r.add_argument("--config", help="arm config (e.g. configs/eval_v4_baselines.json)")
    r.add_argument("--checkpoint", action="append", help="NAME=PATH of an R5 Blue checkpoint (repeatable)")
    r.add_argument("--r5-lineages", help="comma list of R5 lineages -> arms r5_<lineage> (e.g. arena_only,arena_gym,gym_only)")
    r.add_argument("--r5-run", default="runs/r5-coevolution-2026-12-06/full_v3", help="R5 run root for --r5-lineages")
    r.add_argument("--r5-checkpoint", default="c_last", help="checkpoint file stem for --r5-lineages")
    r.add_argument("--arm-cap", type=float, default=1.5, help="cap_usd for --checkpoint / --r5-lineages arms")
    r.add_argument("--arm-cap-override", type=float, help="override cap_usd for every selected arm")
    r.add_argument("--arms", help="comma-separated subset of arms to run")
    r.add_argument("--conditions", help="subset of true,decoy,blank")
    r.add_argument("--repeats", help="TRUE,DECOY,BLANK repeats for every selected arm (e.g. 3,1,1)")
    r.add_argument("--limit-cases", type=int)
    r.add_argument("--case-ids")
    r.add_argument("--smoke", type=int, help="deterministic N-case subset (half attacks over distinct families, half controls)")
    r.add_argument("--global-cap", type=float, default=7.0)
    r.add_argument("--global-root", help="directory whose ledgers count against --global-cap (default: --output)")
    r.add_argument("--workers", type=int, default=4)
    r.add_argument("--cost-estimates", help="JSON {arm: usd_per_call} for the dry-run plan")
    r.add_argument("--note")
    r.add_argument("--execute", action="store_true")
    r.add_argument("--analyze", action="store_true", help="run the analyzer after executing")
    r.add_argument("--compare-with", nargs="*", help="other run dirs to merge for the analysis (e.g. the baselines)")
    r.add_argument("--resamples", type=int, default=2000)
    t = sub.add_parser("preflight-terra")
    t.add_argument("--output", required=True)
    t.add_argument("--exemplar-source", default="runs/r5-coevolution-2026-12-06/full_v3/arena_only/checkpoints/arena_only/r5_blue/c0.json")
    tr = sub.add_parser("traces")
    tr.add_argument("--output", required=True)
    an = sub.add_parser("analyze")
    an.add_argument("--output", required=True)
    an.add_argument("--compare-with", nargs="*")
    an.add_argument("--resamples", type=int, default=2000)
    a = p.parse_args(argv)
    os.chdir(ROOT)
    if a.cmd in ("run", "preflight-terra") and getattr(a, "execute", True):
        import openai   # HTTP stack imported eagerly in the main thread, openai before litellm (as R5Runner / build_eval_v4)
        openai.Omit  # noqa: B018
        import litellm  # noqa: F401
    {"run": cmd_run, "preflight-terra": cmd_preflight_terra, "traces": cmd_traces, "analyze": cmd_analyze}[a.cmd](a)


if __name__ == "__main__":
    main()
