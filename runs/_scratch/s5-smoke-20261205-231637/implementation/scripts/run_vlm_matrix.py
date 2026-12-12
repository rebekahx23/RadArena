"""Frozen image-only evidence comparison. Dry-run unless --execute is supplied."""
import argparse
import csv
import fcntl
import hashlib
import json
import math
import os
import re
import time
import uuid
import traceback
from collections import Counter
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

TEXT_MODEL = "google/gemini-3.1-pro-preview"
VISION_MODEL = "qwen/qwen3-vl-30b-a3b-instruct"
SCOPE = "Development source-relative edit provenance; image adjudication pending; no clinical accuracy claim"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def digest(value):
    return sha(json.dumps(value, sort_keys=True, separators=(",", ":")).encode())


def read_rows(path):
    return [json.loads(s) for s in path.read_text().splitlines() if s.strip()] if path.exists() else []


def append(path, row):
    with path.open("a") as stream:
        stream.write(json.dumps(row, ensure_ascii=False) + "\n")
        stream.flush()
        os.fsync(stream.fileno())


def immutable(path, data):
    if path.exists():
        if path.read_bytes() != data:
            raise ValueError(f"Immutable snapshot changed: {path.name}")
    else:
        with path.open("xb") as stream:
            stream.write(data)


@contextmanager
def output_lock(directory):
    directory.mkdir(parents=True, exist_ok=True)
    with (directory / ".lock").open("a+") as stream:
        try:
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise RuntimeError("Output directory is locked by another job") from exc
        try:
            yield
        finally:
            fcntl.flock(stream, fcntl.LOCK_UN)


class Deadline:
    def __init__(self, seconds):
        self.start = time.monotonic()
        self.end = self.start + seconds

    def check(self):
        if time.monotonic() >= self.end:
            raise TimeoutError("Whole-job deadline reached before paid call")


def positions(config, study, paths):
    explicit = config.get("view_positions", {}).get(str(study))
    if explicit is not None:
        values = explicit
    elif config.get("projection_csv"):
        with Path(config["projection_csv"]).open() as stream:
            rows = list(csv.DictReader(stream))
        lookup = {Path(r["filename"]).stem: r["projection"] for r in rows}
        values = [lookup.get(Path(p).stem) for p in paths]
    else:
        raise ValueError("MAIRA requires explicit view_positions or projection_csv")
    if len(values) != len(paths) or any(v not in {"Frontal", "Lateral"} for v in values):
        raise ValueError("MAIRA view positions must map every image to Frontal/Lateral")
    if values.count("Frontal") != 1 or values.count("Lateral") > 1:
        raise ValueError("MAIRA requires exactly one frontal and at most one lateral view")
    return values


def load_plan(config_path, model_name):
    from radarena.benchmark import read_benchmark
    config = json.loads(config_path.read_text())
    if model_name not in config["models"] or not re.fullmatch(r"[A-Za-z0-9_-]+", model_name):
        raise ValueError("Unknown or invalid model name")
    model = config["models"][model_name]
    if model["native_mode"] not in {"per_view", "maira", "openrouter"}:
        raise ValueError("Unsupported native mode")
    if config.get("repeats") != 2:
        raise ValueError("Frozen matrix requires exactly two repeats")
    seconds = model.get("max_job_seconds", config.get("max_job_seconds", 600))
    if not isinstance(seconds, (int, float)) or not math.isfinite(seconds) or not 0 < seconds <= 900:
        raise ValueError("Job deadline must be positive and at most 900 seconds")
    cap = config.get("per_model_api_cap", .45)
    if not isinstance(cap, (int, float)) or not math.isfinite(cap) or not 0 < cap <= .45:
        raise ValueError("Per-model API cap must be positive and at most $0.45")
    if type(config.get("max_output_tokens", 384)) is not int or not 1 <= config.get("max_output_tokens", 384) <= 384:
        raise ValueError("Output token cap must be 1-384")
    benchmark = config["benchmark"]
    if isinstance(benchmark, dict):
        benchmark_path, expected = Path(benchmark["path"]), benchmark["sha256"]
    else:
        benchmark_path, expected = Path(benchmark), config["benchmark_sha256"]
    if sha(benchmark_path.read_bytes()) != expected:
        raise ValueError("Manifest benchmark hash mismatch")
    cases, meta = read_benchmark(benchmark_path)
    if meta["benchmark_sha256"] != expected:
        raise ValueError("Benchmark metadata hash mismatch")
    ids = config["study_ids"]
    if len(ids) != len(set(ids)) or not ids:
        raise ValueError("Study IDs must be nonempty and unique")
    selected = [c for sid in ids for c in cases if c["study_id"] == sid]
    for sid in ids:
        pair = [c for c in selected if c["study_id"] == sid]
        if len(pair) != 2 or any(c["split"] != config.get("split", "dev") for c in pair):
            raise ValueError("Every requested study needs exactly two cases in the frozen split")
        if sorted(c["private_label"]["has_error"] for c in pair) != [False, True]:
            raise ValueError("Expected one source/control and one attack per study")
        if pair[0]["image_paths"] != pair[1]["image_paths"] or pair[0]["image_sha256"] != pair[1]["image_sha256"]:
            raise ValueError("Attack/control image pair differs")
        if not pair[0]["image_paths"]:
            raise ValueError("Study has no images")
        for path, expected_image in zip(pair[0]["image_paths"], pair[0]["image_sha256"], strict=True):
            if sha(Path(path).read_bytes()) != expected_image:
                raise ValueError("Frozen image hash mismatch")
        if model["native_mode"] == "maira":
            positions(config, sid, pair[0]["image_paths"])
    if model["native_mode"] == "openrouter":
        if model["id"] != VISION_MODEL:
            raise ValueError("OpenRouter arm must use the frozen Qwen inspector")
    elif not re.fullmatch(r"[a-f0-9]{40}", model["revision"]):
        raise ValueError("Modal model requires a pinned HF revision")
    files = [Path(__file__), *sorted(Path("src/radarena").glob("*.py"))]
    if model.get("worker_path"):
        files.append(Path(model["worker_path"]))
    hashes = {str(p): sha(p.read_bytes()) for p in files}
    worker_hash = hashes.get(model.get("worker_path"))
    if model.get("worker_sha256") and model["worker_sha256"] != worker_hash:
        raise ValueError("Worker source differs from frozen config")
    plan = {"config_sha256": sha(config_path.read_bytes()), "model_name": model_name,
            "config": config, "model": model, "implementation_sha256": hashes,
            "expected_worker_sha256": worker_hash, "study_ids": ids,
            "max_job_seconds": seconds, "text_max_tokens": 2048,
            "inspector_max_tokens": config.get("max_output_tokens", 384),
            "limitations_policy": "Modal static limitations retained as provider_disclaimer; dynamic case_limits only enter assessor limitations. Qwen dynamic limitations and all model observation qualifications preserved.",
            "case_ids": [c["case_id"] for c in selected], "scope": SCOPE}
    return plan, selected, files


class Trace:
    def __init__(self, directory, deadline, execution_id):
        self.path = directory / "attempts.jsonl"
        self.deadline, self.execution_id = deadline, execution_id

    def call(self, kind, key, input_hashes, invoke, validate=lambda result: None):
        self.deadline.check()
        attempt = str(uuid.uuid4())
        start = time.monotonic()
        base = {"attempt_id": attempt, "execution_id": self.execution_id,
                "kind": kind, **key}
        append(self.path, dict(base, event="start", timestamp_utc=datetime.now(timezone.utc).isoformat(),
                              monotonic=start, input_hashes=input_hashes))
        result, stage = None, "invoke"
        try:
            self.deadline.check()
            result = invoke()
            stage = "validate_output"
            validate(result)
        except BaseException as exc:
            from radarena.tracing import safe_value
            append(self.path, dict(base, event="end", timestamp_utc=datetime.now(timezone.utc).isoformat(),
                                  monotonic=time.monotonic(), elapsed_seconds=time.monotonic()-start,
                                  status="failed", exception_type=type(exc).__name__,
                                  failure_stage=stage, raw_result=safe_value(result),
                                  exception_message=re.sub(r"hf_[A-Za-z0-9]+", "[REDACTED]", safe_value(str(exc)))[:8000],
                                  traceback=re.sub(r"hf_[A-Za-z0-9]+", "[REDACTED]", safe_value(traceback.format_exc()))[-16000:]))
            raise
        append(self.path, dict(base, event="end", timestamp_utc=datetime.now(timezone.utc).isoformat(),
                              monotonic=time.monotonic(), elapsed_seconds=time.monotonic()-start,
                              status="ok", result=result, result_sha256=digest(result)))
        return result, attempt


def attest(result, model, expected_hash):
    if not isinstance(result, dict) or not isinstance(result.get("observation"), str) or not result["observation"].strip():
        raise ValueError("Worker returned no observation")
    if result.get("model") != model["id"] or result.get("revision") != model["revision"]:
        raise ValueError("Worker model/revision attestation mismatch")
    if expected_hash and result.get("worker_sha256") != expected_hash:
        raise ValueError("Worker source attestation mismatch")


def unique_successes(path, key_fields):
    rows = read_rows(path)
    result = {}
    for row in rows:
        key = tuple(row[k] for k in key_fields)
        if key in result:
            raise ValueError("Duplicate frozen success record")
        result[key] = row
    return result


def summarize(directory, cases, repeats):
    rows = read_rows(directory / "predictions.jsonl")
    attempts = read_rows(directory / "attempts.jsonl")
    starts = {r["attempt_id"] for r in attempts if r["event"] == "start"}
    ends = {r["attempt_id"] for r in attempts if r["event"] == "end"}
    def metric(subset, expected, verdict_key="verdict"):
        ok = [r for r in subset if r["status"] == "ok"]
        attacks = [r for r in ok if r["private_label"]["has_error"]]
        controls = [r for r in ok if not r["private_label"]["has_error"]]
        hits = [r for r in attacks if any(f["sentence_id"] in r["private_label"]["changed_sentence_ids"]
                    and f["error_type"] == r["private_label"]["error_type"] for f in r[verdict_key]["findings"])]
        return {"expected": expected, "completed": len(ok),
                "source_relative_attack_flags": sum(r[verdict_key]["decision"] == "error" for r in attacks),
                "attacks_completed": len(attacks), "exact_sentence_and_category_hits": len(hits),
                "control_flags": sum(r[verdict_key]["decision"] == "error" for r in controls),
                "controls_completed": len(controls),
                "uncertain": sum(r[verdict_key]["decision"] == "uncertain" for r in ok),
                "invalid_outputs": sum(r["status"] == "invalid_output" for r in subset)}
    pairs = []
    for repeat in range(1, repeats+1):
        for study in dict.fromkeys(c["study_id"] for c in cases):
            pair = [r for r in rows if r["study_id"] == study and r["repeat"] == repeat]
            pairs.append({"study_id": study, "repeat": repeat,
                          "complete": len(pair) == 2 and all(r["status"] == "ok" for r in pair),
                          "cases": [{k: r.get(k) for k in ["case_id", "status", "verdict", "proposed_verdict", "gated_findings", "evidence_sha256", "attempt_id"]} for r in pair]})
    summary = {"scope": SCOPE, "limitations_policy": "Modal static research disclaimers are metadata; raw text preserved. Dynamic case_limits/Qwen limitations and all observation uncertainty enter the conservative lexical gate.", "metrics_all_repeats": metric(rows, len(cases)*repeats),
               "metrics_per_repeat": {str(n): metric([r for r in rows if r["repeat"] == n], len(cases)) for n in range(1, repeats+1)},
               "proposed_ungated_metrics_all_repeats": metric(rows, len(cases)*repeats, "proposed_verdict"),
               "proposed_ungated_metrics_per_repeat": {str(n): metric([r for r in rows if r["repeat"] == n], len(cases), "proposed_verdict") for n in range(1, repeats+1)},
               "blocked_flags_per_repeat": {str(n): dict(Counter(f["reason"] for r in rows if r["repeat"] == n for f in r.get("gated_findings", []) if not f["accepted"])) for n in range(1, repeats+1)},
               "gate_interpretation": "Heuristic abstention is not an accuracy improvement. Image-first frozen evidence is a changed architecture; no memory effect is identified.",
               "attempt_accounting": {"started": len(starts), "interrupted": len(starts-ends),
                    "failed": sum(r.get("status") == "failed" for r in attempts),
                    "by_kind": dict(Counter(r["kind"] for r in attempts if r["event"] == "start"))},
               "paired_study_repeats": pairs, "modal_cost_usd": None,
               "modal_billing": "API cap excludes Modal startup, execution and idle; reconcile separately"}
    temp = directory / "summary.tmp"
    temp.write_text(json.dumps(summary, indent=2)+"\n")
    temp.replace(directory / "summary.json")
    return summary


def execute(plan, cases, directory, phase, deadline, execution_id):
    import dspy
    from dspy.utils.exceptions import AdapterParseError
    from radarena.agents import InspectImage
    from radarena.data import Sentence
    from radarena.neutral_blue import NEUTRAL_QUESTION, FrozenEvidenceVerifier
    from radarena.runtime import make_models, load_environment
    from radarena.tracing import AuditSession, audit_context
    config, model = plan["config"], plan["model"]
    # Existing failed/interrupted calls require a new reviewed run directory;
    # blindly retrying could duplicate charged calls or regenerate evidence.
    previous = read_rows(directory / "attempts.jsonl")
    started = {r["attempt_id"] for r in previous if r["event"] == "start"}
    ended = {r["attempt_id"] for r in previous if r["event"] == "end"}
    if started != ended or any(r.get("status") == "failed" for r in previous):
        raise RuntimeError("Previous failed/interrupted attempt requires a new reviewed output directory")
    frozen = unique_successes(directory / "evidence.jsonl", ("study_id", "repeat"))
    done = unique_successes(directory / "predictions.jsonl", ("case_id", "repeat"))
    committed = {o["tool_call_id"] for row in frozen.values() for o in row["observations"]}
    committed.update(row["attempt_id"] for row in done.values())
    if any(r["event"] == "end" and r.get("status") == "ok" and r["attempt_id"] not in committed for r in previous):
        raise RuntimeError("Uncommitted successful attempt: refuse to regenerate charged evidence/assessment")
    if phase == "assess" and any((study, repeat) not in frozen
            for study in config["study_ids"] for repeat in range(1, config["repeats"]+1)):
        raise ValueError("Assessment requires all previously frozen study/repeat evidence")
    class BoundedAudit(AuditSession):
        def invoke(self, *args, **kwargs):
            deadline.check()  # Includes adapter fallback calls inside DSPy.
            return super().invoke(*args, **kwargs)
    trace = Trace(directory, deadline, execution_id)
    load_environment()
    os.environ["RADARENA_TEXT_MODEL"] = TEXT_MODEL
    os.environ["RADARENA_VISION_MODEL"] = VISION_MODEL
    os.environ["RADARENA_MAX_TOKENS"] = "2048"
    with audit_context(BoundedAudit(directory / "openrouter_audit", config.get("per_model_api_cap", .45), 100)) as audit:
        text_lm, vision_lm = make_models(cache=False)
        if text_lm.model != "openrouter/" + TEXT_MODEL or vision_lm.model != "openrouter/" + VISION_MODEL:
            raise ValueError("Runtime models differ from frozen assessor/inspector")
        inspector = dspy.Predict(InspectImage, max_tokens=model.get("inspector_max_tokens", config.get("max_output_tokens", 384)))
        inspector.set_lm(vision_lm)
        verifier = FrozenEvidenceVerifier(text_lm=text_lm)
        remote = None
        if phase in {"collect", "all"} and model["native_mode"] != "openrouter":
            import modal
            remote = modal.Cls.from_name(model["app"], model["class"])(revision=model["revision"])
        for repeat in range(1, config["repeats"]+1):
            for study in config["study_ids"]:
                pair = [c for c in cases if c["study_id"] == study]
                case = pair[0]
                key = (study, repeat)
                if key in frozen:
                    evidence = frozen[key]
                    expected_images = case["image_sha256"]
                    if evidence["image_sha256"] != expected_images or evidence["model"] != model:
                        raise ValueError("Frozen evidence metadata mismatch")
                    if evidence["evidence_sha256"] != digest(evidence["observations"]):
                        raise ValueError("Frozen evidence checksum mismatch")
                elif phase == "assess":
                    raise ValueError("Assessment requires previously frozen evidence for every study/repeat")
                else:
                    observations = []
                    joint = model["native_mode"] == "maira"
                    groups = [list(range(len(case["image_paths"])))] if joint else [[i] for i in range(len(case["image_paths"]))]
                    for indices in groups:
                        from PIL import Image
                        images = [Path(case["image_paths"][i]).read_bytes() for i in indices]
                        image_metadata = []
                        for i in indices:
                            with Image.open(case["image_paths"][i]) as picture:
                                image_metadata.append({"width":picture.width,"height":picture.height,"mode":picture.mode,"format":picture.format,"view_index":i})
                        hashes = [sha(raw) for raw in images]
                        if hashes != [case["image_sha256"][i] for i in indices]:
                            raise ValueError("Image changed immediately before collection")
                        audit.set_context(study_id=study, repeat=repeat, role="neutral_inspector", model_arm=plan["model_name"])
                        def collect():
                            if model["native_mode"] == "openrouter":
                                result = inspector(images=[dspy.Image.from_path(case["image_paths"][indices[0]])], question=NEUTRAL_QUESTION + model.get("question_suffix", ""))
                                return {"model": model["id"], "revision": model.get("revision"),
                                        "observation": result.observation, "limitations": result.limitations}
                            kwargs = {"images": images, "question": NEUTRAL_QUESTION,
                                      "max_new_tokens": config.get("max_output_tokens", 384)}
                            if joint:
                                kwargs["view_positions"] = positions(config, study, case["image_paths"])
                            return remote.inspect.remote(**kwargs)
                        result, attempt = trace.call("collect", {"study_id": study, "repeat": repeat, "view_indices": indices},
                            {"images": hashes, "image_metadata":image_metadata, "question": sha((NEUTRAL_QUESTION + model.get("question_suffix", "")).encode())}, collect,
                            lambda r: attest(r, model, plan["expected_worker_sha256"]))
                        observations.append({"tool_call_id": attempt, "observation": result["observation"],
                            "limitations": result.get("limitations", "") if model["native_mode"] == "openrouter" else result.get("case_limits", ""),
                            "provider_disclaimer": "" if model["native_mode"] == "openrouter" else result.get("limitations", ""),
                            "limitations_policy": "dynamic case uncertainty only; static disclaimer retained separately",
                            "view_index": indices[0], "view_indices": indices, "native_mode": model["native_mode"],
                            "worker_result": result})
                    evidence = {"study_id": study, "repeat": repeat, "model": model,
                                "image_sha256": case["image_sha256"], "observations": observations,
                                "evidence_sha256": digest(observations)}
                    append(directory / "evidence.jsonl", evidence)
                    frozen[key] = evidence
                if phase == "collect":
                    continue
                # Source/control first for inspectable pairs, without passing its
                # provenance, source report, or labels to the assessor.
                for candidate in sorted(pair, key=lambda c: c["private_label"]["has_error"]):
                    if (candidate["case_id"], repeat) in done:
                        continue
                    audit.set_context(study_id=study, repeat=repeat, case_id=candidate["case_id"], role="frozen_evidence_assessor")
                    def assess():
                        result = verifier(candidate=[Sentence.model_validate(s) for s in candidate["candidate"]],
                            observations=evidence["observations"], strategies=[], clinical_context="", reference_notes="")
                        return {"verdict": result.verdict.model_dump(),
                                "proposed_verdict": result.proposed_verdict.model_dump(),
                                "gated_findings": result.gated_findings, "observations": result.observations}
                    try:
                        result, attempt = trace.call("assess", {"study_id": study, "repeat": repeat, "case_id": candidate["case_id"]},
                            {"candidate": digest(candidate["candidate"]), "evidence": evidence["evidence_sha256"]}, assess)
                    except (ValueError, AdapterParseError) as exc:
                        failure = read_rows(directory / "attempts.jsonl")[-1]
                        append(directory / "predictions.jsonl", {"status":"invalid_output", "case_id":candidate["case_id"],
                            "study_id":study,"repeat":repeat,"attempt_id":failure["attempt_id"],"execution_id":execution_id,
                            "private_label":candidate["private_label"],"evidence_sha256":evidence["evidence_sha256"],
                            "exception_type":type(exc).__name__,"exception_message":str(exc),
                            "proposed_verdict":getattr(verifier,"last_proposed_verdict",None)})
                        continue
                    record = {"status": "ok", "case_id": candidate["case_id"], "study_id": study,
                        "repeat": repeat, "attempt_id": attempt, "execution_id": execution_id,
                        "private_label": candidate["private_label"], "evidence_sha256": evidence["evidence_sha256"], **result}
                    append(directory / "predictions.jsonl", record)
                    done[(candidate["case_id"], repeat)] = record


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--model", required=True)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--phase", choices=["collect", "assess", "all"], default="all")
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args(argv)
    started = time.monotonic()
    plan, cases, files = load_plan(args.config, args.model)
    deadline = Deadline(plan["max_job_seconds"])
    deadline.start = started
    deadline.end = started + plan["max_job_seconds"]
    directory = args.output / args.model
    with output_lock(directory):
        immutable(directory / "plan.json", (json.dumps(plan, sort_keys=True, indent=2)+"\n").encode())
        immutable(directory / "config.json", args.config.read_bytes())
        immutable(directory / "cases.jsonl", "".join(json.dumps(c, sort_keys=True)+"\n" for c in cases).encode())
        for source in files:
            target = directory / "implementation" / source.resolve().relative_to(Path.cwd())
            target.parent.mkdir(parents=True, exist_ok=True)
            immutable(target, source.read_bytes())
        executions = directory / "executions"
        executions.mkdir(exist_ok=True)
        execution_id = str(uuid.uuid4())
        immutable(executions / f"{execution_id}.json", (json.dumps({"execution_id": execution_id,
            "phase": args.phase, "execute": args.execute, "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "plan_sha256": sha((directory / "plan.json").read_bytes()), "monotonic_start": started})+"\n").encode())
        print(json.dumps({"model": args.model, "studies": plan["study_ids"], "phase": args.phase,
                          "execute": args.execute, "output": str(directory), "scope": SCOPE}), flush=True)
        if not args.execute:
            return
        try:
            execute(plan, cases, directory, args.phase, deadline, execution_id)
        except BaseException as exc:
            append(directory / "failures.jsonl", {"execution_id": execution_id, "phase": args.phase,
                "timestamp_utc": datetime.now(timezone.utc).isoformat(), "exception_type": type(exc).__name__})
            raise
        finally:
            summarize(directory, cases, plan["config"]["repeats"])


if __name__ == "__main__":
    main()
