"""Paired Blue image-tool pilot on frozen DEVELOPMENT cases; dry-run by default."""
import argparse
import hashlib
import json
import os
import time
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--benchmark", type=Path, default=Path("data/processed/synthetic_benchmark_v2.jsonl"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--limit-studies", type=int, default=1, choices=range(1, 4))
    parser.add_argument("--revision", help="Full HF commit SHA for google/medgemma-2-E4B-it")
    parser.add_argument("--blue-memory", type=Path)
    parser.add_argument("--general-model", default="google/gemini-3.1-pro-preview",
                        help="Audited OpenRouter text model for the shared general agent")
    parser.add_argument("--general-vision-model", default="qwen/qwen3-vl-30b-a3b-instruct",
                        help="Audited baseline image inspector; held independent of the planner")
    parser.add_argument("--max-openrouter-cost", type=float, default=.5)
    parser.add_argument("--execute", action="store_true", help="Make paid provider and Modal calls")
    parser.add_argument("--resume", action="store_true", help="Resume incomplete cases without rerunning successes")
    parser.add_argument("--amendment", type=Path, help="Required documented amendment if implementation or bounds changed")
    parser.add_argument("--max-modal-attempts", type=int, help="Override attempt cap for documented technical recovery")
    args = parser.parse_args()
    if not 0 < args.max_openrouter_cost <= 1:
        parser.error("OpenRouter cap must be positive and at most $1; it excludes Modal")
    if args.execute and not args.revision:
        parser.error("Execution requires --revision with a pinned HF commit SHA")
    from radarena.benchmark import read_benchmark
    from radarena.memory import load_memory
    from radarena.tracing import MODEL_BOUNDS
    if args.general_model not in MODEL_BOUNDS or args.general_vision_model not in MODEL_BOUNDS:
        parser.error("General model needs verified audit price/context bounds before live use")
    if MODEL_BOUNDS[args.general_vision_model].get("max_images", 1000) < 2:
        parser.error("Baseline inspector needs approval for image input")
    cases, meta = read_benchmark(args.benchmark)
    pool = [c for c in cases if c["split"] == "dev"]
    ids = sorted({c["study_id"] for c in pool})[:args.limit_studies]
    cases = [c for c in pool if c["study_id"] in ids]
    if len(ids) != args.limit_studies or len(cases) != 2 * len(ids):
        raise ValueError("Expected one fixed attack/control pair per development study")
    for case in cases:
        for path, expected in zip(case["image_paths"], case["image_sha256"], strict=True):
            if hashlib.sha256(Path(path).read_bytes()).hexdigest() != expected:
                raise ValueError("Frozen image hash mismatch")
    rules, memory = load_memory(args.blue_memory, "blue")
    modal_attempts = args.max_modal_attempts or len(cases) * 2
    if not 1 <= modal_attempts <= 12:
        parser.error("Modal attempt cap must be 1-12")
    if modal_attempts < len(cases) * 2:
        parser.error("Modal attempt cap must allow two checks for every selected candidate")
    plan = {"status": "planned", "split": "dev", "study_ids": ids,
            "case_ids": [c["case_id"] for c in cases], "benchmark_sha256": meta["benchmark_sha256"],
            "arms": ["general_image_tool", "medgemma2_image_tool"], "max_checks": 2,
            "memory": memory, "general_model": args.general_model,
            "general_vision_model": args.general_vision_model,
            "medgemma_model": "google/medgemma-2-E4B-it", "revision": args.revision,
            "max_modal_attempts": modal_attempts, "max_openrouter_cost_usd": args.max_openrouter_cost,
            "modal_cost_usd": None, "modal_cost_guard": "request count only; not a USD cap",
            "scope": "Development compatibility/quality pilot; no learned-memory or clinical accuracy claim",
            "implementation_sha256": {str(p): hashlib.sha256(p.read_bytes()).hexdigest()
                                      for p in [*Path("src/radarena").glob("*.py"), Path(__file__),
                                                Path("deploy/medgemma2_modal.py")]}}
    if args.execute:
        from radarena.runtime import load_environment, model_config
        load_environment()
        os.environ["RADARENA_TEXT_MODEL"] = args.general_model
        os.environ["RADARENA_VISION_MODEL"] = args.general_vision_model
        plan["models"] = model_config()
        # Validate the pin and optional dependency before making any provider call.
        from radarena.medgemma import ModalImageTool
        tool = ModalImageTool(args.revision, args.output / "modal_calls.jsonl", plan["max_modal_attempts"])
        import modal  # noqa: F401
    if args.resume:
        original = json.loads((args.output / "plan.json").read_text())
        flexible = {"implementation_sha256", "max_modal_attempts"}
        if {k:v for k,v in original.items() if k not in flexible} != {k:v for k,v in plan.items() if k not in flexible}:
            raise ValueError("Resume cannot change cases, models, memory, or OpenRouter budget")
        if any(original[k] != plan[k] for k in flexible):
            if not args.amendment or not args.amendment.is_file():
                raise ValueError("Implementation/attempt changes require a saved protocol amendment")
            plan["amendment_sha256"] = hashlib.sha256(args.amendment.read_bytes()).hexdigest()
            directory = args.output / "resume-plans"
            directory.mkdir(exist_ok=True)
            (directory / f"{len(list(directory.glob('*.json')))+1:03d}.json").write_text(json.dumps(plan,indent=2)+"\n")
    else:
        args.output.mkdir(parents=True, exist_ok=False)
        (args.output / "plan.json").write_text(json.dumps(plan, indent=2) + "\n")
    execution_id = f"resume-{len(list((args.output / 'resume-plans').glob('*.json'))):03d}" if args.resume else "initial"
    snapshot = args.output / (f"implementation-{execution_id}" if args.resume else "implementation-v1")
    snapshot.mkdir(exist_ok=True)
    for name in plan["implementation_sha256"]:
        source = Path(name)
        relative = source.resolve().relative_to(Path.cwd())
        target = snapshot / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(source.read_bytes())
    print(json.dumps(plan, indent=2))
    if not args.execute:
        print("Dry run complete: no model calls. Use a NEW output directory with --execute.")
        return
    import dspy
    from radarena.agents import BlueVerifier
    from radarena.data import Sentence
    from radarena.evaluate import metrics, read_records
    from radarena.runtime import make_models
    from radarena.tracing import AuditSession, audit_context
    rows = []
    done = {(r["case_id"],r["variant"]) for r in read_records(args.output / "predictions.jsonl") if r["status"] == "ok"}
    with audit_context(AuditSession(args.output / "openrouter_audit", args.max_openrouter_cost, 100)) as audit:
        text_lm, vision_lm = make_models()
        for case in cases:
            for arm in plan["arms"]:
                if (case["case_id"],arm) in done:
                    continue
                audit.set_context(case_id=case["case_id"], role="verifier", arm=arm)
                verifier = BlueVerifier(text_lm, vision_lm, max_checks=2,
                                        image_tool=tool if arm == "medgemma2_image_tool" else None)
                start = time.monotonic()
                offsets = [len(lm.history) for lm in (text_lm, vision_lm)]
                row = {"case_id": case["case_id"], "study_id": case["study_id"],
                       "variant": arm, "private_label": case["private_label"],
                       "status": "interrupted", "execution_id": execution_id,
                       "implementation_sha256": plan["implementation_sha256"]}
                try:
                    result = verifier(candidate=[Sentence.model_validate(s) for s in case["candidate"]],
                                      images=[dspy.Image.from_path(p) for p in case["image_paths"]],
                                      strategies=rules, reference_notes="", report_claims=[], clinical_context="")
                    row.update(status="ok", verdict=result.verdict.model_dump(), observations=result.observations)
                except Exception as exc:
                    row.update(status="failed", exception_type=type(exc).__name__)
                    raise
                finally:
                    row["elapsed_seconds"] = time.monotonic() - start
                    row["model_calls"] = [{"model": h.get("model"), "usage": h.get("usage"),
                                            "reported_cost": h.get("cost")}
                                           for lm, offset in zip((text_lm, vision_lm), offsets)
                                           for h in lm.history[offset:]]
                    rows.append(row)
                    with (args.output / "predictions.jsonl").open("a") as stream:
                        stream.write(json.dumps(row) + "\n")
    rows = read_records(args.output / "predictions.jsonl")
    all_attempts = [json.loads(s) for s in (args.output / "predictions.jsonl").read_text().splitlines() if s.strip()]
    summary = {"status": "completed", "scope": plan["scope"],
               "metric_scope": "Latest outcome per case/arm; all failed/interrupted attempts are counted separately below",
               "attempt_accounting": {"episode_attempts": len(all_attempts),
                                      "failed_episode_attempts": sum(r["status"] == "failed" for r in all_attempts),
                                      "interrupted_episode_attempts": sum(r["status"] == "interrupted" for r in all_attempts),
                                      "accepted_episode_outcomes": sum(r["status"] == "ok" for r in rows)},
               "metrics": {a: metrics([r for r in rows if r["variant"] == a], len(cases))
                           for a in plan["arms"]},
               "modal_cost_usd": None, "modal_billing": "Reconcile separately with Modal billing, including startup/idle"}
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main()
