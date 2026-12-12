"""Eval v5: a larger image-hard held-out bank built with the eval v4 protocol (docs/final/EVAL_V5.md).

Thin wrapper around scripts/build_eval_v4.py (not forked): the same split rules, edit families, consistency lint,
admission order (a) R1 text-only Blue misses -> (b) GPT-6.1 Terra picks the original in both orders on the true
images -> (c) Terra does NOT pick the original in both orders on a decoy that matches the edit, controls rule and
freeze. Differences (all recorded in configs/eval_v5.json):
  - new paths (runs/eval-v5-build-2026-12-06, data/processed/eval_v5_*, configs/eval_v5.json);
  - every eval v4 file is scanned as "used elsewhere", so all 84 eval v4 studies are excluded, plus explicit
    exclusions: configs/arena_v3_splits.json (train, dev_frozen, excluded), configs/lora_blue_split.json
    (train/dev lists), the S5 test 20 (as v4);
  - larger targets; no Gemini secondary checker (saves ~40% of admission cost; Terra was the only admitting
    checker in v4 too);
  - version string / seed changed so candidate and case ids never collide with v4.
Subcommands as build_eval_v4: split, edits, admit, freeze (+ check-overlap). Paid steps need --execute and run inside
one audited OpenRouter ledger (eval_common.SegmentedAudit) with --cap.
"""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))
import build_eval_v4 as ev  # noqa: E402

ev.SEED = 20261207
ev.VERSION = "eval-v5-v1"
ev.WORK = ROOT / "runs/eval-v5-build-2026-12-06"
ev.SPLIT = ROOT / "data/processed/eval_v5_split.json"
ev.EXCL = ROOT / "data/processed/eval_v5_exclusions.json"
ev.BANK = ROOT / "data/processed/eval_v5_bank.jsonl"
ev.CONFIG = ROOT / "configs/eval_v5.json"
ev.OWN = ("data/processed/eval_v5_", "configs/eval_v5.json", "docs/final/EVAL_V5.md", "scripts/build_eval_v5.py",
          "runs/eval-v5-", "reports/eval_power")
# Targets: as large as the remaining unused test-split capacity allows (eval v4 exclusions log, role_capacity),
# scarce families may fall back to unused train/dev studies (logged per case, as in v4).
ev.TARGETS = {"effusion_side": 6, "effusion_size": 0, "cardiomegaly_remove": 18, "finding_side": 30,
              "device_side": 10, "normal_source": 50, "normal_reserve": 10}
ev.MODELS = dict(ev.MODELS, secondary_checker=None)

EXTRA_EXCLUSION_FILES = {
    "configs/arena_v3_splits.json": ("train", "dev_frozen", "reserved_none"),
    "configs/lora_blue_split.json": ("dev_select", "dev_report", "train", "train_pool"),
}

def _parallel_scan(root=ev.ROOT, dirs=ev.SCAN_DIRS, own=None, max_bytes=80_000_000, workers=64):
    """Same rules as build_eval_v4.scan_used_ids, but file reads run in a thread pool (the repo is iCloud-synced and
    evicted files take ~1 s each to read sequentially). Result cached in WORK/used_scan.json."""
    import os
    import re as _re
    from collections import defaultdict
    from concurrent.futures import ThreadPoolExecutor
    own = ev.OWN if own is None else own
    root = Path(root)
    hits = defaultdict(set)
    todo = []
    for top in dirs:
        base = root / top
        if not base.exists():
            continue
        for dp, _, files in os.walk(base):
            for name in files:
                p = Path(dp) / name
                r = p.relative_to(root).as_posix()
                if r == "data/processed/studies.jsonl" or any(r.startswith(o) for o in own):
                    continue
                bucket = ev._bucket(Path(r).parts)
                for rx in ev.NAME_RX:
                    for m in rx.finditer(name):
                        hits[m.group(1)].add(bucket)
                if p.suffix in ev.SCAN_EXT:
                    todo.append((p, bucket))

    def read(job):
        p, bucket = job
        try:
            if p.stat().st_size > max_bytes:
                return bucket, None
            return bucket, p.read_text(errors="ignore")
        except OSError:
            return bucket, None
    n = 0
    with ThreadPoolExecutor(workers) as pool:
        for bucket, text in pool.map(read, todo):
            n += 1
            if n % 2000 == 0:
                print(f"scan {n}/{len(todo)}", flush=True)
            if not text:
                continue
            for rx in ev.ID_RX:
                for m in rx.finditer(text):
                    hits[m.group(1)].add(bucket)
            for m in ev.LIST_RX.finditer(text):
                for x in _re.findall(r'"(\d{1,4})"', m.group(2)):
                    hits[x].add(bucket)
    return {k: sorted(v) for k, v in hits.items()}


def _scan(*a, **k):
    cache = ev.WORK / "used_scan.json"
    if cache.exists():
        return json.loads(cache.read_text())["used"]
    used = _parallel_scan()
    cache.parent.mkdir(parents=True, exist_ok=True)
    import time as _t
    cache.write_text(json.dumps({"scanned_utc": _t.strftime("%Y-%m-%dT%H:%M:%SZ", _t.gmtime()), "used": used}))
    return used


# Feature caches that touch (almost) every IU study without training any Blue on them. A study referenced ONLY here
# stays eligible (first v5 split attempt with them counted had 0 eligible test-split studies; see EVAL_V5.md):
#  - runs/_scratch/sf-p12-raddino-20261206: P12 RAD-DINO embeddings of 3,587 films + linear probes fit on MeSH labels
#    (a probe, later reused only as R5 v2's Red-side admission check, never as a Blue or Blue training signal);
#  - runs/arena-v3/scores: arena v3 per-study tool features (RAD-DINO/XRV scores, no labels). Arena v3 tool heads are
#    refit on the arena train split only (radarena.arena_v3.scorer.fit_tool_heads); arena items are train/dev only.
FEATURE_CACHE_BUCKETS = {"runs/_scratch/sf-p12-raddino-20261206", "runs/arena-v3/scores"}


def scan_used_ids(*a, **k):
    used = {s: set(v) - FEATURE_CACHE_BUCKETS for s, v in _scan(*a, **k).items()}
    used = {s: v for s, v in used.items() if v}
    for f, keys in EXTRA_EXCLUSION_FILES.items():
        d = json.loads((ROOT / f).read_text())
        lists = [(key, d.get(key)) for key in keys]
        if f.endswith("arena_v3_splits.json"):
            lists += [(f"excluded.{k2}", v) for k2, v in (d.get("excluded") or {}).items()]
        for key, ids in lists:
            if isinstance(ids, list):
                for s in ids:
                    used.setdefault(str(s), set()).add(f"{f}:{key}")
    return {s: sorted(v) for s, v in used.items()}


ev.scan_used_ids = scan_used_ids


def cmd_admit(args):
    """build_eval_v4.cmd_admit with the admitting checker (Terra) only."""
    rows = ev.read_rows(ev.WORK / "candidates.jsonl")
    if args.limit:
        rows = rows[:args.limit]
    caller = ev.Caller(ev.WORK / "openrouter_audit", args.cap, dry_run=not args.execute)
    prev = {r["cand_id"]: r for r in ev.read_rows(ev.WORK / "admission.jsonl")}
    out = []
    try:
        for r in rows:
            if r["status"] != "consistent":
                out.append({"cand_id": r["cand_id"], "family": r["family"], "study_id": r["study_id"], "admitted": False,
                            "reason": r.get("reject_reason"), "stage": "consistency"})
                continue
            if not r.get("decoy"):  # same outcome as v4's rule (c) "no_matching_decoy", decided before any paid call
                out.append({"cand_id": r["cand_id"], "family": r["family"], "study_id": r["study_id"], "admitted": False,
                            "reason": "no_matching_decoy", "stage": "admission", "checks": {}})
                continue
            ids = r["changed_ids"]
            original, edited = ev.version_text(r["source"], ids), ev.version_text(r["candidate"], ids)
            tb = caller.text_blue(f"text_blue|{r['cand_id']}", r["candidate"], r["study_id"])
            rec = {"cand_id": r["cand_id"], "family": r["family"], "study_id": r["study_id"], "stage": "admission",
                   "text_blue": {k: tb.get(k) for k in ("status", "text_detected", "exception_type")}, "checks": {}}
            if tb.get("status") == "ok" and not tb["text_detected"]:
                images = [r["frontal"], r["lateral"]]
                decoy = [r["decoy"]["frontal"], r["decoy"]["lateral"]] if r.get("decoy") else None
                checker = ev.MODELS["admission_checker"]
                t = ev.contrastive(caller, checker, r["cand_id"], "true", images, original, edited)
                d = ev.contrastive(caller, checker, r["cand_id"], "decoy", decoy, original, edited) if (decoy and t["both_original"]) else None
                ok, why = ev.admission_decision(tb, t, d)
                rec["checks"]["admission"] = {"model": checker, "true": t, "decoy": d, "would_admit": ok, "reason": why}
            primary = rec["checks"].get("admission")
            ok, why = ev.admission_decision(tb, primary and primary["true"], primary and primary["decoy"])
            if tb.get("status") == "dry_run":
                ok, why = False, "pending_dry_run"
            rec.update(admitted=ok, reason=why)
            out.append(rec)
            print(r["cand_id"], r["family"], ok, why, f"${caller.spent:.4f}", flush=True)
    except Exception as exc:  # cap reached: keep what we have, unfinished candidates stay out of the bank
        if "cap reached" not in str(exc) and "guard stopped" not in str(exc):
            raise
        print("STOPPED BY CAP:", str(exc)[:200], flush=True)
        done = {x["cand_id"] for x in out}
        for r in rows:
            if r["cand_id"] not in done:
                out.append({"cand_id": r["cand_id"], "family": r["family"], "study_id": r["study_id"], "admitted": False,
                            "reason": "not_checked_cap", "stage": "admission"})
    (ev.WORK / "admission.jsonl").write_text("".join(json.dumps(x) + "\n" for x in out))
    summary = ev.admission_summary(out)
    (ev.WORK / "admission_summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary, indent=1))


ev.cmd_admit = cmd_admit

_freeze = ev.cmd_freeze


def cmd_freeze(args):
    """v4 freeze, then relabel v4 strings to v5 and re-hash, all before anything reads the bank."""
    _freeze(args)
    rows = [json.loads(x) for x in ev.BANK.read_text().splitlines() if x.strip()]
    for r in rows:
        r["split"] = "eval_v5"
    ev.BANK.write_text("".join(json.dumps(c, sort_keys=True) + "\n" for c in rows))
    cfg = json.loads(ev.CONFIG.read_text())
    cfg.update(step="eval_v5", version=ev.VERSION, doc="docs/final/EVAL_V5.md")
    cfg["scope"] = ("Eval v5: larger image-hard held-out bank, eval v4 protocol, disjoint from eval v4 and from every "
                    "study referenced in the repo at split time. Source-relative labels (IU MeSH + report). Admission "
                    "conditional on GPT-6.1 Terra (circularity).")
    cfg["bank"]["sha256"] = ev.file_sha(ev.BANK)
    cfg["admission"]["secondary_checker"] = None
    cfg["admission"]["circularity"] = ("Admission uses GPT-6.1 Terra only (no secondary checker in v5, to save cost). "
                                       "Every Blue score is conditional on 'verifiable by Terra'.")
    cfg["heldout_enforcement"] = "As eval v4: device_side and effusion_size are held-out families."
    cfg["heldout_amendment"] = "None (device_side held out by design, as in eval v4)."
    cfg["generator"] = {"path": "scripts/build_eval_v5.py", "sha256": ev.file_sha(Path(__file__)),
                        "base": "scripts/build_eval_v4.py", "base_sha256": ev.file_sha(ROOT / "scripts/build_eval_v4.py")}
    cfg["extra_exclusions"] = {f: list(k) for f, k in EXTRA_EXCLUSION_FILES.items()}
    cfg["family_counts"] = dict(Counter(r["family"] for r in rows))
    ev.CONFIG.write_text(json.dumps(cfg, indent=1) + "\n")
    print(json.dumps({"bank_sha256": cfg["bank"]["sha256"], "config_sha256": ev.file_sha(ev.CONFIG),
                      "family_counts": cfg["family_counts"]}, indent=1))


ev.cmd_freeze = cmd_freeze


if __name__ == "__main__":
    ev.main()
