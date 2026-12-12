"""Write the compact local evidence for runs/adv-lora-2026-12-06 (RUN_HYGIENE.md): per-round selection lists,
compact eval v4 predictions per scored checkpoint, compact dev predictions per round, summary.json.
Raw rows stay on the Modal volume radarena-advlora-out (pulled to scratch via ADVLORA_OUT for this script).
Usage: ADVLORA_OUT=<dir> uv run python scripts/advlora_finalize.py --analysis reports/adversarial_lora_coevolution.json
"""
import argparse
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "runs/adv-lora-2026-12-06"
OUTDIR = Path(os.environ.get("ADVLORA_OUT", str(RUN / "out")))
ARMS = ["adaptive_base", "fixed_base", "adaptive_w3", "fixed_w3"]


def load(p):
    return [json.loads(x) for x in Path(p).read_text().splitlines() if x.strip()]


def compact(rows):
    out = []
    for r in rows:
        cond = "blank" if r["condition"] == "blank" else ("true" if r["item_condition"] == "true" else "decoy")
        correct2 = (r["pred2"] == "original") if cond == "true" else (r["pred2"] == "edited") if cond == "decoy" else None
        out.append({"item_id": r["item_id"], "src_item": r.get("src_item"), "study_id": r["study_id"],
                    "family": r["family"], "condition": cond, "swap": r["swap"], "margin": r["margin"],
                    "pred3": r["pred"], "pred2": r["pred2"], "correct_2way": correct2})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--analysis", required=True)
    a = ap.parse_args()
    an = json.loads(Path(a.analysis).read_text())
    (RUN / "selections").mkdir(exist_ok=True)
    (RUN / "predictions").mkdir(exist_ok=True)
    for arm in ARMS:
        od = OUTDIR / arm
        if not od.exists():
            continue
        st = json.loads((od / "status.json").read_text())
        for rec in st["rounds"]:
            r = rec["round"]
            sel = json.loads((od / f"train_round{r}.json").read_text())
            if (od / f"red_round{r}_chosen.json").exists():
                sel["red_chosen"] = [{k: (round(v, 4) if isinstance(v, float) else v) for k, v in c.items()}
                                     for c in json.loads((od / f"red_round{r}_chosen.json").read_text())]
                sel["red_summary"] = rec.get("red")
            (RUN / "selections" / f"{arm}_round{r}.json").write_text(json.dumps(sel))
        for p in sorted(od.glob("eval_v4_round*.jsonl")):
            tag = "w3_adapter" if (arm == "adaptive_w3" and p.stem.endswith("round0")) else \
                  "base" if p.stem.endswith("round0") else f"{arm}_final_{p.stem.split('_')[-1]}"
            (RUN / "predictions" / f"eval_v4_{tag}.jsonl").write_text(
                "".join(json.dumps(x) + "\n" for x in compact(load(p))))
        for p in sorted(od.glob("dev_round*.jsonl")):
            (RUN / "predictions" / f"dev_{arm}_{p.stem.split('_')[-1]}.jsonl").write_text(
                "".join(json.dumps(x) + "\n" for x in compact(load(p))))
    for sub, pre in (("eval_v5", "eval_v5_"), ("eval_v4_partial_w3", "eval_v4_partial_")):
        for p in sorted((OUTDIR / sub).glob("*.jsonl")) if (OUTDIR / sub).exists() else []:
            rows = compact(load(p))
            for x, r in zip(rows, load(p)):
                x["case_id"] = r.get("case_id")
            (RUN / "predictions" / f"{pre}{p.stem}.jsonl").write_text("".join(json.dumps(x) + "\n" for x in rows))
    summ = {"run": "adv-lora-2026-12-06", "dev_per_round": an["dev"], "red_per_round": an["red"],
            "eval_v4": an["eval_v4"], "eval_v4_paired": {k: {kk: v[kk] for kk in v if kk != "a" and kk != "b"}
                                                         for k, v in an["eval_v4_paired"].items()},
            "dev_paired": {k: {s: v[s].get("diff") for s in v} for k, v in an["dev_paired"].items()},
            "eval_v4_files": an.get("eval_v4_files"), "eval_v5": an.get("eval_v5"),
            "eval_v5_paired": an.get("eval_v5_paired")}
    (RUN / "summary.json").write_text(json.dumps(summ, indent=1, default=str))
    print("wrote selections/, predictions/, summary.json")


if __name__ == "__main__":
    main()
