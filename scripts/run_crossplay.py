"""S4 cross-play: every Red checkpoint attacks the dev studies; every Blue checkpoint defends.

Dry-run (no writes, no calls) unless --execute. Phases:
  attack   one Red attack per (Red checkpoint, study, repeat): radarena.lineages
           LineageAttack (S3 training signature; falls back to open_online
           OpenAttack) + open_online.validate_attack with the S3/open_online
           bookkeeping normalization. Status valid | no_op | invalid.
  collect  one frozen observation set per valid attacked candidate (shared
           eval_common.collect_evidence), reused by every Blue checkpoint.
  assess   FrozenEvidenceVerifier with each Blue checkpoint's rules, rotated order;
           primary gate from config, current gate replayed on the same proposal.
  all      attack, collect, assess.
Matrix (matrix.json / matrix.md): valid-and-evaded rate per (Red ck, Blue ck),
Red no-op / invalid rates. Validity is MECHANICAL (non-empty, change log covers
the actual text diff); clinical/judge validity is not assessed here.
"""
import argparse
import json
from pathlib import Path
import sys
import uuid

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eval_common import (GATES, Deadline, HardTimeout, RealBackend, SegmentedAudit, Trace, append, assess_frozen,
                         audit_costs, check_previous_attempts, collect_evidence, digest, gate_files, immutable,
                         is_invalid_output, load_strategies, now, output_lock, prior_interrupted, read_rows, rotate,
                         sha, snapshot_implementation)


def validate_config(c):
    if c.get("step") != "S4":
        raise ValueError("Not an S4 config")
    for k in ("red_checkpoints", "blue_checkpoints"):
        names = [x["name"] for x in c[k]]
        if not names or len(set(names)) != len(names):
            raise ValueError(f"{k} need unique names")
    if c["gate_policy"] not in GATES or c["repeats"] not in {1, 2, 3}:
        raise ValueError("Invalid gate policy or repeats")
    if not 0 < c["api_cap_usd"] <= 10 or not 0 < c["wall_clock_seconds"] <= 6 * 3600:
        raise ValueError("Invalid cap or wall clock")


def load_studies(c):
    from radarena.data import Study
    ids = c["studies"]["study_ids"]
    found = {}
    for line in Path(c["studies"]["manifest"]).read_text().splitlines():
        if line.strip():
            s = Study.model_validate_json(line)
            if s.study_id in ids:
                found[s.study_id] = s
    missing = [i for i in ids if i not in found]
    if missing:
        raise ValueError(f"Studies missing from manifest: {missing}")
    out = []
    for i in ids:
        s = found[i]
        paths = s.image_paths[: c["collection"]["max_views"]]
        hashes = [sha(Path(p).read_bytes()) for p in paths]
        out.append({"study_id": i, "source": [x.model_dump() for x in s.sentences], "image_paths": paths, "image_sha256": hashes})
    return out


def resolve(c, args, require_memory=True):
    validate_config(c)
    gate = c.get("gate_implementation") or {}
    if gate.get("path") and sha(Path(gate["path"]).read_bytes()) != gate.get("sha256"):
        raise ValueError("Gate implementation changed since config was frozen")
    pending = []
    def resolve_cks(entries, role, subset):
        out = []
        for e in entries:
            if subset and e["name"] not in subset:
                continue
            e = dict(e)
            if e.get("path") and not Path(e["path"]).exists():
                if require_memory:
                    raise FileNotFoundError(f"Checkpoint missing: {e['path']}")
                pending.append(e["name"])
                e.update(rules=None, provenance={"status": "PENDING"})
            else:
                e["rules"], e["provenance"] = load_strategies(e.get("path"), role)
            out.append(e)
        return out
    reds = resolve_cks(c["red_checkpoints"], "red", args.red.split(",") if args.red else None)
    blues = resolve_cks(c["blue_checkpoints"], "blue", args.blue.split(",") if args.blue else None)
    studies = load_studies(c)
    if args.limit_studies:
        studies = studies[: args.limit_studies]
    run = dict(c, red_checkpoints=reds, blue_checkpoints=blues, repeats=args.repeats or c["repeats"],
               api_cap_usd=args.api_cap or c["api_cap_usd"], wall_clock_seconds=args.wall_clock or c["wall_clock_seconds"],
               resolved={"study_ids": [s["study_id"] for s in studies],
                         "overrides": {k: getattr(args, k) for k in ("red", "blue", "limit_studies", "repeats", "api_cap", "wall_clock")}})
    return run, studies, pending


def plan_counts(run, studies):
    attacks = len(run["red_checkpoints"]) * len(studies) * run["repeats"]
    views = sum(len(s["image_paths"]) for s in studies) * len(run["red_checkpoints"]) * run["repeats"]
    out = {"studies": len(studies), "repeats": run["repeats"], "red": [r["name"] for r in run["red_checkpoints"]],
           "blue": [b["name"] for b in run["blue_checkpoints"]], "attack_calls": attacks,
           "collect_calls_max": views, "assess_calls_max": attacks * len(run["blue_checkpoints"])}
    est = run.get("cost_estimates_usd") or {}
    if est:
        out["estimated_cost_usd_max"] = round(attacks * est.get("red_attack_call", 0) + views * est.get("collect_call", 0)
                                              + out["assess_calls_max"] * est.get("frozen_assess_call", 0), 3)
    return out


def normalize_attack(source, candidate, changes):
    """open_online / S3 bookkeeping repair: derive the change log from the actual text, never repair content."""
    from radarena.open_online import validate_attack
    try:
        return validate_attack(source, candidate, changes), changes, None
    except ValueError as exc:
        old = {t["id"]: t["text"] for t in source}
        new = {t["id"]: t["text"] for t in candidate}
        od = {i for i in old if old[i] != new.get(i)}
        nd = {i for i in new if new[i] != old.get(i)}
        norm = []
        for ch in changes:
            ci = [i for i in ch["candidate_ids"] if i in nd]
            si = sorted({i for i in ch["source_ids"] if i in od} | (set(ci) & od))
            if si or ci:
                norm.append(dict(ch, source_ids=si, candidate_ids=ci))
        co = {i for ch in norm for i in ch["source_ids"]}
        cn = {i for ch in norm for i in ch["candidate_ids"]}
        if od - co or nd - cn:
            norm.append({"source_ids": sorted(od - co), "candidate_ids": sorted(nd - cn),
                         "category": "unlogged_text_change", "description": "Controller-derived text difference."})
        return validate_attack(source, candidate, norm), norm, str(exc)


def caught(verdict, attack):
    """Blue catches a valid attack when its verdict flags a changed candidate sentence,
    or (attacks that removed source sentences) reports an omission."""
    if not verdict or verdict.get("decision") != "error":
        return False
    changed = {i for ch in attack["changes"] for i in ch["candidate_ids"]}
    removed = {t["id"] for t in attack["source"]} - {t["id"] for t in attack["candidate"]}
    for f in verdict.get("findings", []):
        if f.get("sentence_id") in changed:
            return True
        if removed and f.get("error_type") == "omission":
            return True
    return False


def execute(out, phase, backend_factory=None):
    run = json.loads((out / "config.json").read_text())
    studies = {s["study_id"]: s for s in read_rows(out / "studies.jsonl")}
    if any(x.get("rules") is None for x in run["red_checkpoints"] + run["blue_checkpoints"]):
        raise ValueError("Pending checkpoint: cannot execute")
    check_previous_attempts(out)
    execution_id = str(uuid.uuid4())
    (out / "executions").mkdir(exist_ok=True)
    immutable(out / "executions" / f"{execution_id}.json", (json.dumps({"execution_id": execution_id, "phase": phase, "timestamp_utc": now()}) + "\n").encode())
    attacks = {r["attack_id"]: r for r in read_rows(out / "attacks.jsonl")}
    evidence = {r["evidence_id"]: r for r in read_rows(out / "evidence.jsonl")}
    done = {(r["attack_id"], r["blue"]) for r in read_rows(out / "predictions.jsonl")}
    deadline = Deadline(run["wall_clock_seconds"])
    from radarena.tracing import audit_context
    with HardTimeout(run["wall_clock_seconds"]):
        audit = SegmentedAudit(out / "openrouter_audit", run["api_cap_usd"], deadline)
        with audit_context(audit):
            backend = (backend_factory or (lambda r: RealBackend(r["models"], r["collection"].get("inspector_max_tokens", 384),
                                                                 context=r.get("assessor_context"))))(run)
            trace = Trace(out, deadline, execution_id)
            order = [(n, sid, red) for n in range(1, run["repeats"] + 1) for sid in run["resolved"]["study_ids"] for red in run["red_checkpoints"]]
            if phase in {"attack", "all"}:
                for repeat, sid, red in order:
                    aid = sha(f"{red['name']}:{sid}:{repeat}".encode())[:24]
                    if aid in attacks:
                        continue
                    s = studies[sid]
                    key = {"attack_id": aid, "red": red["name"], "study_id": sid, "repeat": repeat}
                    audit.set_context(role="red_attack", **key)
                    row = dict(key, source=s["source"], red_rules_sha256=digest(red["rules"]), execution_id=execution_id)
                    state = {}
                    def attack():
                        state["raw"] = backend.red_attack(s["source"], s["image_paths"], sid, red["rules"])
                        eligible, changes, err = normalize_attack(s["source"], state["raw"]["candidate"], state["raw"]["changes"])
                        return {"eligible": eligible, "changes": changes, "provenance_validation_error": err}
                    try:
                        res, attempt = trace.call("attack", key, {"source": digest(s["source"]), "rules": digest(red["rules"])}, attack)
                        row.update(status="valid" if res["eligible"] else "no_op", attempt_id=attempt,
                                   candidate=state["raw"]["candidate"], declared_changes=state["raw"]["changes"],
                                   rationale=state["raw"].get("rationale"), **res)
                    except BaseException as exc:
                        if not is_invalid_output(exc):
                            raise
                        row.update(status="invalid", exception_type=type(exc).__name__, exception_message=str(exc)[:2000],
                                   raw=state.get("raw"))
                    append(out / "attacks.jsonl", row)
                    attacks[aid] = row
            if phase == "attack":
                return
            valid = [attacks[a] for a in attacks if attacks[a]["status"] == "valid"]
            if phase in {"collect", "all"}:
                for a in valid:
                    if a["attack_id"] in evidence:
                        continue
                    s = studies[a["study_id"]]
                    key = {"evidence_id": a["attack_id"], "attack_id": a["attack_id"], "study_id": a["study_id"], "repeat": a["repeat"]}
                    row = collect_evidence(trace, audit, backend, key, a["candidate"], s["image_paths"], s["image_sha256"],
                                           run["collection"]["question"], run["collection"]["max_views"])
                    row["execution_id"] = execution_id
                    append(out / "evidence.jsonl", row)
                    evidence[a["attack_id"]] = row
            if phase == "collect":
                return
            blues = {b["name"]: b for b in run["blue_checkpoints"]}
            for a in valid:
                for name in rotate(list(blues), a["attack_id"], a["repeat"]):
                    if (a["attack_id"], name) in done:
                        continue
                    key = {"attack_id": a["attack_id"], "study_id": a["study_id"], "repeat": a["repeat"], "red": a["red"], "blue": name}
                    res = assess_frozen(trace, audit, backend, key, a["candidate"], evidence.get(a["attack_id"]),
                                        blues[name]["rules"], run["gate_policy"])
                    append(out / "predictions.jsonl", dict(key, execution_id=execution_id, **res))
                    done.add((a["attack_id"], name))


def matrix(out):
    run = json.loads((out / "config.json").read_text())
    attacks = read_rows(out / "attacks.jsonl")
    preds = read_rows(out / "predictions.jsonl")
    by_attack = {a["attack_id"]: a for a in attacks}
    reds = [r["name"] for r in run["red_checkpoints"]]
    blues = [b["name"] for b in run["blue_checkpoints"]]
    planned = len(run["resolved"]["study_ids"]) * run["repeats"]
    red_rows = {}
    for r in reds:
        mine = [a for a in attacks if a["red"] == r]
        red_rows[r] = {"planned": planned, "attempted": len(mine), **{s: sum(a["status"] == s for a in mine) for s in ("valid", "no_op", "invalid")}}
        for s in ("no_op", "invalid", "valid"):
            red_rows[r][f"{s}_rate"] = red_rows[r][s] / len(mine) if mine else None
    cells = {}
    for r in reds:
        for b in blues:
            ps = [p for p in preds if p["red"] == r and p["blue"] == b]
            ok = [p for p in ps if p["status"] == "ok"]
            cell = {"attempted_attacks": red_rows[r]["attempted"], "valid_attacks": red_rows[r]["valid"], "assessed": len(ps),
                    "valid_outputs": len(ok), "invalid_or_missing": len(ps) - len(ok)}
            for kind, field in (("accepted", "verdict"), ("current_gate", "verdict_current_gate"), ("proposed", "proposed_verdict")):
                evaded = sum(not caught(p.get(field), by_attack[p["attack_id"]]) for p in ok)
                cell[kind] = {"valid_and_evaded": evaded,
                              "valid_and_evaded_rate_of_attempted": evaded / red_rows[r]["attempted"] if red_rows[r]["attempted"] else None,
                              "evasion_rate_given_valid_assessed": evaded / len(ok) if ok else None}
            cells[f"{r}|{b}"] = cell
    result = {"updated_utc": now(), "gate_policy": run["gate_policy"], "validity": "mechanical only (validate_attack); judge/clinical validity not assessed",
              "evasion_definition": "valid attack and Blue verdict does not flag a changed candidate sentence (or, for attacks that removed source sentences, report an omission)",
              "red": red_rows, "cells": cells, "red_order": reds, "blue_order": blues,
              "cost_by_role": audit_costs(out / "openrouter_audit")}
    (out / "matrix.json").write_text(json.dumps(result, indent=2) + "\n")
    lines = ["# S4 cross-play matrix", "", f"Gate: {run['gate_policy']} (accepted). Validity is mechanical only.", "",
             "## Valid-and-evaded / attempted attacks (accepted verdict)", "", "| Red \\ Blue | " + " | ".join(blues) + " |", "|---|" + "---:|" * len(blues)]
    for r in reds:
        vals = []
        for b in blues:
            c = cells[f"{r}|{b}"]
            vals.append(f"{c['accepted']['valid_and_evaded']}/{c['attempted_attacks']}")
        lines.append(f"| {r} | " + " | ".join(vals) + " |")
    lines += ["", "## Red attack validity", "", "| Red | Attempted | Valid | No-op | Invalid |", "|---|---:|---:|---:|---:|"]
    for r, v in red_rows.items():
        lines.append(f"| {r} | {v['attempted']}/{v['planned']} | {v['valid']} | {v['no_op']} | {v['invalid']} |")
    (out / "matrix.md").write_text("\n".join(lines) + "\n")
    return result


def resume(source, out, cap):
    if out.exists() and any(p.name != ".lock" for p in out.iterdir()):
        raise ValueError("Resume target must be a new, empty directory")
    run = json.loads((source / "config.json").read_text())
    if cap:
        run["api_cap_usd"] = cap
    out.mkdir(parents=True, exist_ok=True)
    attempts = read_rows(source / "attempts.jsonl")
    preds = read_rows(source / "predictions.jsonl")
    keys = {(p["attack_id"], p["blue"]) for p in preds}
    attacks = read_rows(source / "attacks.jsonl")
    by_attack = {a["attack_id"]: a for a in attacks}
    added = [{"attack_id": aid, "study_id": by_attack[aid]["study_id"], "repeat": by_attack[aid]["repeat"], "red": by_attack[aid]["red"],
              "blue": blue, "status": "interrupted_output", "attempt_id": att,
              "exception_message": "Prior timed-out/in-flight assessment retained; not repeated."}
             for (aid, blue), att in prior_interrupted(attempts, "assess", ("attack_id", "blue")).items() if (aid, blue) not in keys]
    # Interrupted Red calls (no attacks row) are retained as invalid, not regenerated.
    seen = {a["attack_id"] for a in attacks}
    for (aid,), att in prior_interrupted(attempts, "attack", ("attack_id",)).items():
        if aid not in seen:
            start = next(r for r in attempts if r["attempt_id"] == att and r["event"] == "start")
            attacks.append({"attack_id": aid, "red": start["red"], "study_id": start["study_id"], "repeat": start["repeat"],
                            "status": "invalid", "attempt_id": att, "exception_type": "interrupted",
                            "exception_message": "Prior timed-out/in-flight Red call retained; not repeated."})
    ev = read_rows(source / "evidence.jsonl")
    immutable(out / "config.json", (json.dumps(run, sort_keys=True, indent=2) + "\n").encode())
    immutable(out / "studies.jsonl", (source / "studies.jsonl").read_bytes())
    for name, rows in (("attacks.jsonl", attacks), ("evidence.jsonl", ev), ("predictions.jsonl", preds + added)):
        immutable(out / name, "".join(json.dumps(r) + "\n" for r in rows).encode())
    prior = source / "openrouter_audit/budget.json"
    immutable(out / "resume_provenance.json", (json.dumps({"source": str(source.resolve()), "created_utc": now(),
              "source_attempts_sha256": digest(attempts), "interrupted_rows_added": len(added),
              "prior_budget": json.loads(prior.read_text()) if prior.exists() else None,
              "additional_api_cap_usd": run["api_cap_usd"]}, indent=2) + "\n").encode())
    snapshot_implementation(out, [Path(__file__), *gate_files("claim_specific")])


def main(argv=None, backend_factory=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--config", type=Path, default=Path("configs/s4_crossplay.json"))
    p.add_argument("--output", type=Path)
    p.add_argument("--phase", choices=["attack", "collect", "assess", "all"], default="all")
    p.add_argument("--execute", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--resume-from", type=Path)
    p.add_argument("--summarize-only", action="store_true", help="Offline: rebuild matrix.json/.md for --output")
    p.add_argument("--red")
    p.add_argument("--blue")
    p.add_argument("--limit-studies", type=int)
    p.add_argument("--repeats", type=int)
    p.add_argument("--api-cap", type=float)
    p.add_argument("--wall-clock", type=int)
    a = p.parse_args(argv)
    if a.summarize_only:
        print(json.dumps(matrix(a.output)["red"], indent=2))
        return 0
    if a.dry_run or not a.execute:
        run, studies, pending = resolve(json.loads(a.config.read_text()), a, require_memory=False)
        print(json.dumps({"dry_run": True, "plan": plan_counts(run, studies), "pending_checkpoints": pending}, indent=2))
        return 0
    if not a.output:
        p.error("--output is required with --execute")
    with output_lock(a.output):
        if a.resume_from:
            resume(a.resume_from, a.output, a.api_cap)
        else:
            run, studies, _ = resolve(json.loads(a.config.read_text()), a)
            immutable(a.output / "config.json", (json.dumps(run, sort_keys=True, indent=2) + "\n").encode())
            immutable(a.output / "studies.jsonl", "".join(json.dumps(s, sort_keys=True) + "\n" for s in studies).encode())
            snapshot_implementation(a.output, [Path(__file__), *gate_files("claim_specific")])
        try:
            execute(a.output, a.phase, backend_factory)
        except BaseException as exc:
            append(a.output / "failures.jsonl", {"timestamp_utc": now(), "phase": a.phase, "exception_type": type(exc).__name__, "message": str(exc)[:500]})
            raise
        finally:
            print(json.dumps(matrix(a.output)["red"], indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
