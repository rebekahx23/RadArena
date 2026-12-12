"""Summarize an existing VLM run without model calls or changing its artifacts."""
import argparse
from collections import Counter
import json
from pathlib import Path


def rows(path):
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


def analyze(root):
    result = {"run": str(root.resolve()), "models": {}}
    for directory in sorted(root.iterdir()):
        if not directory.is_dir() or not (directory / "plan.json").exists():
            continue
        predictions = rows(directory / "predictions.jsonl")
        attempts = rows(directory / "attempts.jsonl")
        errors = [r for r in predictions if r.get("status") != "ok"]
        failed = [r for r in attempts if r.get("status") == "failed"]
        result["models"][directory.name] = {
            "evidence_study_repeats": len(rows(directory / "evidence.jsonl")),
            "prediction_statuses": dict(Counter(r.get("status") for r in predictions)),
            "validation_errors": dict(Counter(r.get("exception_message", r.get("exception_type", "unknown")) for r in errors)),
            "failed_attempts": failed,
            "invalid_case_attempts": [{k: r.get(k) for k in ("case_id", "study_id", "repeat", "attempt_id", "exception_type", "exception_message")} for r in errors],
            "summary": json.loads((directory / "summary.json").read_text()) if (directory / "summary.json").exists() else None,
        }
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(analyze(args.run), indent=2) + "\n")
    print(args.output)
