"""S5 held-out four-arm evaluation (direct_image, frozen_blue, blue_only_c3, joint_c3).

Dry-run (no writes, no calls) unless --execute. Phases:
  collect  one frozen image-observation set per candidate per repeat (one
           inspector call per view), hashed, reused by every frozen-evidence arm.
  assess   per (repeat, candidate) the arms run in a deterministic rotated order.
  all      collect then assess.
Invalid and interrupted outputs are retained as rows, never silently retried.
Retries go into a NEW directory with --resume-from (resume_provenance.json).
Spending: one audited global cap (--api-cap, default config) plus a wall clock.

Arm kinds: direct_image, frozen_evidence, and (R1, opt-in) text_only: the same
frozen-evidence assessor prompt and gate, empty memory, but NO image evidence --
its observations are the single TEXT_ONLY_STUB below, so it never needs collection.
Optional inline "strategies" (frozen in config) use the memory slot, e.g. a text-consistency rule.
The claim-specific gate checks quote provenance and vetoes uncertainty only; a flag
quoting the (content-free) stub can still pass it, so report proposed AND accepted.

Example:
  uv run --frozen python scripts/run_heldout_eval.py --config configs/s5_heldout_eval.json \
      --output runs/s5-heldout-eval-<date> --phase all --execute
"""
import argparse
import json
from pathlib import Path
import sys
import uuid

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eval_common import (GATES, Deadline, HardTimeout, RealBackend, SegmentedAudit, Trace, append, assess_direct,
                         assess_frozen, audit_costs, check_previous_attempts, collect_evidence, digest, gate_files,
                         immutable, load_strategies, now, output_lock, prior_interrupted, read_rows, rotate, sha,
                         snapshot_implementation)

ARM_KINDS = {"direct_image", "frozen_evidence", "text_only"}
# R1 text-only Blue: the one observation every text_only assessment receives.
# (The frozen-evidence assessor requires a nonempty observation list.)
TEXT_ONLY_STUB = [{"tool_call_id": "no_image_evidence",
                   "observation": "No image evidence is available for this study. No image was inspected.",
                   "limitations": "Text-only assessment: there is no image observation to quote or compare against."}]


def text_only_evidence():
    """Deterministic stub evidence row for text_only arms (no image, no calls)."""
    obs = [dict(o) for o in TEXT_ONLY_STUB]
    return {"status": "ok", "observations": obs, "evidence_sha256": digest(obs), "text_only": True}


def validate_config(config):
    if config.get("step") != "S5":
        raise ValueError("Not an S5 config")
    names = [a["name"] for a in config["arms"]]
    if not names or len(names) != len(set(names)) or any(a["kind"] not in ARM_KINDS for a in config["arms"]):
        raise ValueError("Arms need unique names and kinds in " + str(sorted(ARM_KINDS)))
    if any(a.get("assessor_model") and a["kind"] != "frozen_evidence" for a in config["arms"]):
        raise ValueError("assessor_model override is supported only for frozen_evidence arms")
    for a in config["arms"]:
        if a["kind"] == "text_only" and (a.get("memory") or not isinstance(a.get("strategies", []), list)
                                         or not all(isinstance(x, str) for x in a.get("strategies", []))):
            raise ValueError("text_only arms take no memory checkpoint; optional inline strategies must be a list of strings")
    if config["gate_policy"] not in GATES:
        raise ValueError("Unknown gate policy")
    if config["repeats"] not in {1, 2, 3}:
        raise ValueError("repeats must be 1-3")
    if not 0 < config["api_cap_usd"] <= 10 or not 0 < config["wall_clock_seconds"] <= 6 * 3600:
        raise ValueError("Invalid cap or wall clock")
    col = config["collection"]
    if col["scope"] not in {"candidate", "study"} or col["question"] not in {"focused", "neutral"}:
        raise ValueError("Invalid collection policy")
    if col["scope"] == "study" and col["question"] != "neutral":
        raise ValueError("Study-scoped evidence must use the report-blind neutral question")


def family_split(case, config):
    label = case["private_label"]
    if not label["has_error"]:
        return "control"
    return "heldout" if label["error_type"] in config["heldout_families"] else "training"


def load_bank(config, allow_fallback=False):
    from radarena.paths import resolve_data_path
    bank = config["attack_bank"]
    path = Path(bank["path"])
    used_fallback = False
    if not path.exists():
        if not (allow_fallback and bank.get("fallback_path")):
            raise FileNotFoundError(f"Attack bank missing: {path}")
        path, used_fallback = Path(bank["fallback_path"]), True
    raw = path.read_bytes()
    if not used_fallback and bank.get("sha256") and sha(raw) != bank["sha256"]:
        raise ValueError("Attack bank sha256 differs from frozen config")
    rows = [json.loads(x) for x in raw.decode().splitlines() if x.strip()]
    split = bank.get("split")
    cases = []
    for r in rows:
        if split and not used_fallback and r.get("split") != split:
            continue
        label = r["private_label"]
        if not {"has_error", "error_type", "changed_sentence_ids"} <= set(label):
            raise ValueError("Bank row lacks private_label fields")
        case = {k: r[k] for k in ("case_id", "study_id", "candidate", "image_sha256", "private_label")}
        case["split"] = r.get("split")
        case["image_paths"] = [str(resolve_data_path(p)) for p in r["image_paths"]]
        case["family"] = r.get("family") or (label["error_type"] if label["has_error"] else "control")
        case["family_split"] = family_split(case, config)
        cases.append(case)
    if len({c["case_id"] for c in cases}) != len(cases):
        raise ValueError("Duplicate case IDs in bank")
    cases.sort(key=lambda c: (c["study_id"], c["case_id"]))
    return cases, {"path": str(path), "sha256": sha(raw), "fallback": used_fallback, "split": split}


def select(cases, limit=None, case_ids=None):
    if case_ids:
        wanted = list(dict.fromkeys(case_ids))
        found = {c["case_id"]: c for c in cases}
        missing = [c for c in wanted if c not in found]
        if missing:
            raise ValueError(f"Unknown case IDs: {missing}")
        cases = [found[c] for c in wanted]
    return cases[:limit] if limit else cases


def resolve_memory(arm):
    """Embed one frozen-evidence arm's rules, or mark it PENDING if its checkpoint is absent."""
    entry = dict(arm)
    path = arm.get("memory")
    if path and not Path(path).exists():
        entry.update(strategies=None, memory_provenance={"status": "PENDING", "path": path})
        return entry
    rules, prov = load_strategies(path, "blue")
    if arm.get("memory_sha256") and prov.get("file_sha256") != arm["memory_sha256"]:
        raise ValueError(f"Memory checkpoint for {arm['name']} differs from frozen config")
    entry.update(strategies=rules, memory_provenance=prov)
    return entry


def selected_arms(run, arms_arg):
    names = [a["name"] for a in run["arms"]]
    if not arms_arg:
        return names
    chosen = arms_arg.split(",")
    if any(n not in names for n in chosen):
        raise ValueError("Unknown arm in --arms")
    return [n for n in names if n in chosen]


def resolve(config, args, require_memory=False, config_file_sha256=None):
    """Resolved, frozen run config (memory rules embedded; nothing re-read later).

    ALL configured arms are frozen. Arms whose checkpoint does not exist yet are
    PENDING: they cannot execute here and are filled by a later --resume-from.
    --arms only selects which arms execute (runtime filter, not frozen)."""
    validate_config(config)
    cases, bank = load_bank(config, args.allow_fallback)
    cases = select(cases, args.limit_cases, args.case_ids.split(",") if args.case_ids else None)
    arms = config["arms"]
    selected_arms(config, args.arms)
    gate = config.get("gate_implementation") or {}
    if gate.get("path") and sha(Path(gate["path"]).read_bytes()) != gate.get("sha256"):
        raise ValueError("Gate implementation changed since config was frozen")
    resolved_arms, pending = [], []
    for arm in arms:
        entry = resolve_memory(arm) if arm["kind"] == "frozen_evidence" else dict(arm)
        if arm["kind"] == "text_only":
            rules = list(arm.get("strategies", []))
            entry.update(strategies=rules, memory_provenance={"condition": "inline" if rules else "empty", "role": "blue",
                                                              "rules_sha256": digest(rules)})
        if entry.get("memory_provenance", {}).get("status") == "PENDING":
            if require_memory:
                raise FileNotFoundError(f"Memory checkpoint missing for {arm['name']}: {arm['memory']}")
            pending.append(arm["name"])
        resolved_arms.append(entry)
    for case in cases:
        for p, h in zip(case["image_paths"], case["image_sha256"], strict=True):
            if not Path(p).exists() or sha(Path(p).read_bytes()) != h:
                raise ValueError(f"Image missing or changed for case {case['case_id']}")
    run = dict(config, arms=resolved_arms, repeats=args.repeats or config["repeats"],
               api_cap_usd=args.api_cap or config["api_cap_usd"],
               total_api_cap_usd=args.api_cap or config["api_cap_usd"],
               wall_clock_seconds=args.wall_clock or config["wall_clock_seconds"],
               resolved={"bank": bank, "case_ids": [c["case_id"] for c in cases], "config_file_sha256": config_file_sha256,
                         "overrides": {k: getattr(args, k) for k in ("limit_cases", "case_ids", "repeats", "api_cap", "wall_clock", "allow_fallback")}})
    return run, cases, pending


def plan_counts(run, cases):
    views = min(run["collection"]["max_views"], 2)
    frozen = any(a["kind"] == "frozen_evidence" for a in run["arms"])
    units = cases if run["collection"]["scope"] == "candidate" else list({c["study_id"]: c for c in cases}.values())
    collect = run["repeats"] * sum(min(len(c["image_paths"]), views) for c in units) if frozen else 0
    per_arm = len(cases) * run["repeats"]
    out = {"cases": len(cases), "studies": len({c["study_id"] for c in cases}), "repeats": run["repeats"],
           "arms": [a["name"] for a in run["arms"]], "collect_calls": collect,
           "assess_calls": per_arm * len(run["arms"]),
           "families": {f: sum(c["family"] == f for c in cases) for f in sorted({c["family"] for c in cases})}}
    est = run.get("cost_estimates_usd") or {}
    if est:
        direct = sum(a["kind"] == "direct_image" for a in run["arms"]) * per_arm
        out["estimated_cost_usd"] = round(collect * est.get("collect_call", 0) + direct * est.get("direct_image_call", 0)
                                          + (out["assess_calls"] - direct) * est.get("frozen_assess_call", 0), 3)
    return out


def evidence_id(run, case):
    return case["case_id"] if run["collection"]["scope"] == "candidate" else f"study:{case['study_id']}"


def freeze(run, cases, out):
    extra = [Path(__file__), *gate_files(run["gate_policy"]), *gate_files("claim_specific")]
    immutable(out / "config.json", (json.dumps(run, sort_keys=True, indent=2) + "\n").encode())
    immutable(out / "cases.jsonl", "".join(json.dumps(c, sort_keys=True) + "\n" for c in cases).encode())
    snapshot_implementation(out, extra)


def execute(out, phase, backend_factory=None, execution_id=None, arms_arg=None):
    run = json.loads((out / "config.json").read_text())
    cases = read_rows(out / "cases.jsonl")
    chosen = selected_arms(run, arms_arg)
    all_frozen = any(a["kind"] == "frozen_evidence" for a in run["arms"])
    arms = [a for a in run["arms"] if a["name"] in chosen]
    if phase != "collect" and any(a["kind"] == "frozen_evidence" and a.get("strategies") is None for a in arms):
        raise ValueError("Pending memory checkpoint for a selected arm: select other arms or resume once it exists")
    check_previous_attempts(out)
    execution_id = execution_id or str(uuid.uuid4())
    (out / "executions").mkdir(exist_ok=True)
    immutable(out / "executions" / f"{execution_id}.json",
              (json.dumps({"execution_id": execution_id, "phase": phase, "arms": chosen, "timestamp_utc": now()}) + "\n").encode())
    evidence = {}
    for r in read_rows(out / "evidence.jsonl"):
        key = (r["evidence_id"], r["repeat"])
        if key in evidence:
            raise ValueError("Duplicate evidence row")
        evidence[key] = r
    done = set()
    for r in read_rows(out / "predictions.jsonl"):
        key = (r["case_id"], r["repeat"], r["arm"])
        if key in done:
            raise ValueError("Duplicate prediction row")
        done.add(key)
    frozen_arms = any(a["kind"] == "frozen_evidence" for a in arms)
    collect_needed = all_frozen  # evidence is shared by every frozen arm, selected or not
    # Optional per-arm assessor-model override (secondary comparison arms): such arms
    # execute alone, with one text client, and only over already-frozen evidence.
    overrides = sorted({a["assessor_model"] for a in arms if a.get("assessor_model")})
    backend_run = run
    if overrides:
        if len(overrides) > 1 or any(not a.get("assessor_model") for a in arms):
            raise ValueError("Arms with an assessor_model override must execute alone (select them with --arms)")
        missing_ev = [c["case_id"] for c in cases for n in range(1, run["repeats"] + 1) if (evidence_id(run, c), n) not in evidence]
        if missing_ev:
            raise ValueError("assessor_model override arms reuse frozen evidence only; evidence is missing")
        backend_run = dict(run, models=dict(run["models"], assessor=overrides[0], direct_image=overrides[0], red=overrides[0]))
    deadline = Deadline(run["wall_clock_seconds"])
    from radarena.tracing import audit_context
    with HardTimeout(run["wall_clock_seconds"]):
        audit = SegmentedAudit(out / "openrouter_audit", run["api_cap_usd"], deadline)
        with audit_context(audit):
            backend = (backend_factory or (lambda r: RealBackend(r["models"], r["collection"].get("inspector_max_tokens", 384), context=r.get("assessor_context"))))(backend_run)
            trace = Trace(out, deadline, execution_id)
            if phase in {"collect", "all"} and collect_needed:
                for repeat in range(1, run["repeats"] + 1):
                    for case in cases:
                        eid = evidence_id(run, case)
                        if (eid, repeat) in evidence:
                            continue
                        key = {"evidence_id": eid, "case_id": case["case_id"], "study_id": case["study_id"], "repeat": repeat}
                        row = collect_evidence(trace, audit, backend, key, case["candidate"], case["image_paths"],
                                               case["image_sha256"], run["collection"]["question"], run["collection"]["max_views"])
                        row["execution_id"] = execution_id
                        append(out / "evidence.jsonl", row)
                        evidence[(eid, repeat)] = row
            if phase == "collect":
                return
            if frozen_arms:
                missing = [(evidence_id(run, c), n) for c in cases for n in range(1, run["repeats"] + 1)
                           if (evidence_id(run, c), n) not in evidence]
                if missing:
                    raise ValueError(f"Assessment requires collected evidence first; missing {len(missing)} sets")
            by_name = {a["name"]: a for a in arms}
            for repeat in range(1, run["repeats"] + 1):
                for case in cases:
                    for name in rotate(list(by_name), case["case_id"], repeat):
                        if (case["case_id"], repeat, name) in done:
                            continue
                        arm = by_name[name]
                        key = {"case_id": case["case_id"], "study_id": case["study_id"], "repeat": repeat, "arm": name}
                        if arm["kind"] == "direct_image":
                            result = assess_direct(trace, audit, backend, key, case["candidate"], case["image_paths"], case["image_sha256"])
                        elif arm["kind"] == "text_only":
                            result = assess_frozen(trace, audit, backend, key, case["candidate"], text_only_evidence(),
                                                   arm.get("strategies") or [], run["gate_policy"], role="assess:text_only")
                        else:
                            result = assess_frozen(trace, audit, backend, key, case["candidate"],
                                                   evidence.get((evidence_id(run, case), repeat)), arm["strategies"], run["gate_policy"])
                        row = dict(key, arm_kind=arm["kind"], family=case["family"], family_split=case["family_split"],
                                   private_label=case["private_label"], execution_id=execution_id, **result)
                        if arm.get("assessor_model"):
                            row["assessor_model"] = arm["assessor_model"]
                        append(out / "predictions.jsonl", row)
                        done.add((case["case_id"], repeat, name))


def summarize(out):
    if not (out / "config.json").exists():
        return None
    run = json.loads((out / "config.json").read_text())
    rows = read_rows(out / "predictions.jsonl")
    ev = read_rows(out / "evidence.jsonl")
    attempts = read_rows(out / "attempts.jsonl")
    cases = read_rows(out / "cases.jsonl")
    expected = len(cases) * run["repeats"]
    costs = audit_costs(out / "openrouter_audit")
    budget = json.loads((out / "openrouter_audit/budget.json").read_text()) if (out / "openrouter_audit/budget.json").exists() else {}
    summary = {"updated_utc": now(), "gate_policy": run["gate_policy"],
               "evidence": {"rows": len(ev), "status": {s: sum(r["status"] == s for r in ev) for s in {r["status"] for r in ev}}},
               "arms": {a["name"]: {"expected": expected, **{s: sum(r["arm"] == a["name"] and r["status"] == s for r in rows)
                                                             for s in ("ok", "invalid_output", "missing_evidence", "interrupted_output")}}
                        for a in run["arms"]},
               "attempts": {"started": sum(r["event"] == "start" for r in attempts),
                            "failed": sum(r.get("status") == "failed" for r in attempts)},
               "cost_by_role": costs, "accounted_cost_usd": budget.get("accounted_cost_usd"),
               "analysis": "Run scripts/analyze_heldout_eval.py for metrics; this file is bookkeeping only."}
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    return summary


def ledger_spent(directory):
    """Cumulative audited spend of a run directory and its whole resume chain."""
    budget = directory / "openrouter_audit/budget.json"
    own = json.loads(budget.read_text())["accounted_cost_usd"] if budget.exists() else 0.0
    prov = directory / "resume_provenance.json"
    prior = json.loads(prov.read_text()).get("cumulative_prior_cost_usd", 0.0) if prov.exists() else 0.0
    return own + prior


def resume(source, out, cap, config_path=None, repeats=None):
    """Seed a NEW directory from a prior run; keep invalid/interrupted rows."""
    if out.exists() and any(p.name != ".lock" for p in out.iterdir()):
        raise ValueError("Resume target must be a new, empty directory")
    run = json.loads((source / "config.json").read_text())
    # One ledger cap across the whole chain: remaining = frozen total - all prior spend.
    cfg = json.loads(config_path.read_text()) if config_path else {}
    # Runs frozen before total_api_cap_usd existed fall back to the config's total cap.
    total = run.get("total_api_cap_usd") or cfg.get("api_cap_usd") or run["api_cap_usd"]
    run["total_api_cap_usd"] = total
    cumulative = ledger_spent(source)
    remaining = total - cumulative
    if cap and cap > remaining + 1e-12:
        raise ValueError(f"--api-cap {cap} exceeds remaining chain budget {remaining:.4f}")
    run["api_cap_usd"] = cap or remaining
    # Optional: execute only repeats 1..N of the frozen run (prior rows of later repeats are kept).
    source_repeats = run["repeats"]
    if repeats is not None:
        if not 1 <= repeats <= source_repeats:
            raise ValueError(f"--repeats {repeats} must be within the frozen run's 1..{source_repeats}")
        run["repeats"] = repeats
    if run["api_cap_usd"] <= 0:
        raise ValueError("No budget remains in this run chain")
    # Fill PENDING memory arms whose checkpoints now exist (rules frozen here, once).
    current = {a["name"]: a for a in cfg.get("arms", [])}
    filled, added_arms = [], []
    # Arms in the config but absent from the frozen run (runs frozen with an arm
    # subset) are appended; evidence, cases and existing rows stay unchanged.
    for name, arm in current.items():
        if name not in {a["name"] for a in run["arms"]}:
            entry = resolve_memory(arm) if arm["kind"] == "frozen_evidence" else dict(arm)
            if entry.get("memory_provenance", {}).get("status") == "PENDING":
                raise FileNotFoundError(f"Cannot add {name}: checkpoint missing at {arm['memory']}")
            run["arms"].append(entry)
            added_arms.append(name)
    for i, arm in enumerate(run["arms"]):
        if arm.get("memory_provenance", {}).get("status") != "PENDING" or not Path(arm["memory"]).exists():
            continue
        base = {k: v for k, v in arm.items() if k not in ("strategies", "memory_provenance")}
        if current.get(arm["name"], {}).get("memory") not in (None, arm["memory"]):
            raise ValueError(f"Config moved the checkpoint path for {arm['name']}; frozen path is {arm['memory']}")
        if current.get(arm["name"], {}).get("memory_sha256"):
            base["memory_sha256"] = current[arm["name"]]["memory_sha256"]
        run["arms"][i] = resolve_memory(base)
        filled.append({"arm": arm["name"], **run["arms"][i]["memory_provenance"]})
    out.mkdir(parents=True, exist_ok=True)
    attempts = read_rows(source / "attempts.jsonl")
    preds = read_rows(source / "predictions.jsonl")
    keys = {(r["case_id"], r["repeat"], r["arm"]) for r in preds}
    cases = {c["case_id"]: c for c in read_rows(source / "cases.jsonl")}
    added = []
    for (case_id, repeat, arm), attempt in prior_interrupted(attempts, "assess", ("case_id", "repeat", "arm")).items():
        if (case_id, repeat, arm) in keys:
            continue
        c = cases[case_id]
        added.append({"case_id": case_id, "study_id": c["study_id"], "repeat": repeat, "arm": arm,
                      "arm_kind": next(a["kind"] for a in run["arms"] if a["name"] == arm),
                      "family": c["family"], "family_split": c["family_split"], "private_label": c["private_label"],
                      "status": "interrupted_output", "attempt_id": attempt,
                      "exception_message": "Prior timed-out/in-flight assessment retained; not repeated because charge/output is unknown."})
    ev = read_rows(source / "evidence.jsonl")
    prior_budget = json.loads((source / "openrouter_audit/budget.json").read_text()) if (source / "openrouter_audit/budget.json").exists() else None
    immutable(out / "config.json", (json.dumps(run, sort_keys=True, indent=2) + "\n").encode())
    immutable(out / "cases.jsonl", (source / "cases.jsonl").read_bytes())
    immutable(out / "evidence.jsonl", "".join(json.dumps(r) + "\n" for r in ev).encode())
    immutable(out / "predictions.jsonl", "".join(json.dumps(r) + "\n" for r in preds + added).encode())
    uncommitted = sorted({r["attempt_id"] for r in attempts if r.get("kind") == "collect" and r["event"] == "start"}
                         - {o["tool_call_id"] for e in ev for o in e.get("observations", [])})
    immutable(out / "resume_provenance.json", (json.dumps({
        "source": str(source.resolve()), "created_utc": now(),
        "source_predictions_sha256": digest(preds), "source_evidence_sha256": digest(ev),
        "source_attempts_sha256": digest(attempts), "interrupted_rows_added": len(added),
        "uncommitted_collection_attempts_possibly_billed": uncommitted,
        "additional_api_cap_usd": run["api_cap_usd"], "prior_budget": prior_budget,
        "total_api_cap_usd": total, "cumulative_prior_cost_usd": cumulative, "filled_pending_arms": filled, "added_arms": added_arms,
        "repeats_executed": run["repeats"], "source_repeats": source_repeats,
        "accounting": "Prior spend stays in the source ledger; this directory's ledger covers new calls only. "
                      "Invalid outputs and collection_failed evidence are retained and not retried."}, indent=2) + "\n").encode())
    snapshot_implementation(out, [Path(__file__), *gate_files("claim_specific")])
    return run


def main(argv=None, backend_factory=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--config", type=Path, default=Path("configs/s5_heldout_eval.json"))
    p.add_argument("--output", type=Path)
    p.add_argument("--phase", choices=["collect", "assess", "all"], default="all")
    p.add_argument("--execute", action="store_true", help="Make paid calls (default is a dry run)")
    p.add_argument("--dry-run", action="store_true", help="Explicit dry run: print the plan, write nothing")
    p.add_argument("--resume-from", type=Path, help="Prior run directory; --output must be new")
    p.add_argument("--arms", help="Comma-separated arms to EXECUTE (default all; all arms are frozen, absent checkpoints PENDING)")
    p.add_argument("--limit-cases", type=int)
    p.add_argument("--case-ids")
    p.add_argument("--repeats", type=int)
    p.add_argument("--api-cap", type=float)
    p.add_argument("--wall-clock", type=int)
    p.add_argument("--allow-fallback", action="store_true", help="Use attack_bank.fallback_path if the bank is missing")
    a = p.parse_args(argv)
    if a.dry_run or not a.execute:
        config = json.loads(a.config.read_text())
        run, cases, pending = resolve(config, a, require_memory=False)
        print(json.dumps({"dry_run": True, "plan": plan_counts(run, cases), "pending_memory_arms": pending,
                          "gate_policy": run["gate_policy"], "api_cap_usd": run["api_cap_usd"]}, indent=2))
        return 0
    if not a.output:
        p.error("--output is required with --execute")
    if a.resume_from:
        with output_lock(a.output):
            resume(a.resume_from, a.output, a.api_cap, a.config, a.repeats)
    elif (a.output / "config.json").exists():
        # Same-directory continuation (e.g. collect then assess): config must be unchanged.
        stored = json.loads((a.output / "config.json").read_text())["resolved"]
        if stored.get("config_file_sha256") != sha(a.config.read_bytes()):
            raise ValueError("Config file differs from the one frozen in this directory")
        if stored["overrides"] != {k: getattr(a, k) for k in stored["overrides"]}:
            raise ValueError("Selection overrides differ from the frozen run")
    else:
        config = json.loads(a.config.read_text())
        run, cases, _ = resolve(config, a, config_file_sha256=sha(a.config.read_bytes()))
        with output_lock(a.output):
            freeze(run, cases, a.output)
    with output_lock(a.output):
        try:
            execute(a.output, a.phase, backend_factory, arms_arg=a.arms)
        except BaseException as exc:
            append(a.output / "failures.jsonl", {"timestamp_utc": now(), "phase": a.phase,
                                                 "exception_type": type(exc).__name__, "message": str(exc)[:500]})
            raise
        finally:
            print(json.dumps(summarize(a.output), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
