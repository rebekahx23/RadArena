"""Sentence scan: write compact predictions.jsonl and summary.json from analysis.json (no recomputation)."""
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "runs/sentence-scan-2026-12-06"


def main():
    a = json.loads((RUN / "analysis.json").read_text())
    rows = []
    for key, fl in a["flags"].items():
        mk, fam = key.split("|")
        for f in fl:
            rows.append({"case_id": f["case_id"], "set": f["set"], "model": mk, "method": a["selected"][key],
                         "attack": f["attack"], "family": f["family"], "flagged_sentence": f["flag"],
                         "min_score": f["min"], "caught_top1": f["top1"], "edited_best_rank": f["best_rank"]})
    (RUN / "predictions.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    keep = {}
    for k, v in a["per"].items():
        mk, me, se = k.split("|")
        if me in (a["selected"].get(f"{mk}|IA"), a["selected"].get(f"{mk}|CON")) or me.startswith("CONB") or \
                me in ("CON_sum", "CON_mean", "T_mean"):
            keep[k] = v
    summ = {"selected_on_dev": a["selected"], "per": keep, "paired": a["paired"], "per_family": a["per_family"],
            "reference_holistic_qwen38_27b_eval_v4": {"catches": "20/34", "control_flags": "5/34",
                                                     "source": "runs/per-sentence-2026-12-06/summary.json"}}
    (RUN / "summary.json").write_text(json.dumps(summ, indent=1))
    shutil.copy(RUN / "summary.json", ROOT / "reports/sentence_scan.json")
    print(len(rows), "prediction rows")


if __name__ == "__main__":
    main()
