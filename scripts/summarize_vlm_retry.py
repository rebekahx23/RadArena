"""Combine the explicitly selected retry arms; no calls or outcome selection."""
import json
from pathlib import Path
from analyze_vlm_failures import analyze


SELECTED = {
    "maira": "runs/vlm-parallel-2026-12-05-retry-01",
    "lingshu": "runs/vlm-assess-resume-02",
    "medgemma_e4b": "runs/vlm-assess-resume-02",
    "qwen": "runs/vlm-assess-resume-02",
    "medgemma26": "runs/vlm-medgemma26-assess-resume-02",
    "chexagent": "runs/vlm-chexagent-retry-02",
}


def main():
    combined = {"scope": "Six development studies, two repeats, no learning; clinical adjudication pending", "models": {}}
    lines = ["# VLM retry results", "", combined["scope"], "",
             "The selected roots follow runtime repairs and budget-guard resumes, not quality-based selection. Invalid outputs remain in the denominator. Repeats reuse six patients and are not twelve independent patients.", "",
             "| Image model | Valid / planned | Exact edited sentence + category hits / 12 attacks | Unchanged reports flagged / 12 | Uncertain | Invalid |",
             "|---|---:|---:|---:|---:|---:|"]
    for model, root in SELECTED.items():
        directory = Path(root) / model
        diagnostic = analyze(Path(root))["models"].get(model, {})
        combined["models"][model] = {"directory": str(directory.resolve()), **diagnostic}
        summary = diagnostic.get("summary")
        if not summary:
            lines.append(f"| {model} | pending | pending | pending | pending | pending |")
            continue
        m = summary["metrics_all_repeats"]
        lines.append(f"| {model} | {m['completed']}/{m['expected']} | {m['exact_sentence_and_category_hits']} | {m['control_flags']} | {m['uncertain']} | {m['invalid_outputs']} |")
    lines += ["", "Counts show the accepted heuristic-gated verdicts. Ungated proposals and per-repeat results are preserved in the JSON and each model's summary. A low flag count due to abstention is not evidence of improved accuracy. Unchanged-report flags require clinical review; source reports may contain errors.", "", "This probe changes the architecture to report-blind image observations and a shared frozen-evidence assessor. It does not establish memory transfer or co-evolution. No clinical model ranking is justified by this sample.", "", "See docs/final/VLM_DEBUGGING.md for technical amendments and trace locations."]
    Path("reports/vlm_retry_results.json").write_text(json.dumps(combined, indent=2) + "\n")
    Path("reports/vlm_retry_results.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
