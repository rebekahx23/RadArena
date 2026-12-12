"""Pull MG2 eval rows + select.json from radarena-mg2lora-out (to scratch), write compact predictions/ and summary.json.
Light stats only (the bootstrap ran on Modal CPU). Usage: python3 build_summary.py SCRATCH_DIR"""
import json
import subprocess
import sys
from pathlib import Path

RUN = Path(__file__).resolve().parent
ROOT = RUN.parents[1]
S = Path(sys.argv[1])
S.mkdir(parents=True, exist_ok=True)
TAGS = ["base_dev_select", "lr3e-4_half", "lr3e-4_full", "base_eval_v5", "lora_eval_v5", "base_eval_v4", "lora_eval_v4",
        "base_dev_report", "lora_dev_report"]


def get(remote, local):
    r = subprocess.run(["uv", "run", "--project", str(ROOT), "--with", "modal==1.7.0", "modal", "volume", "get", "--force",
                        "radarena-mg2lora-out", remote, str(local)], capture_output=True, text=True)
    return r.returncode == 0 and Path(local).exists()


summary = {"model": "google/medgemma-2-26B-A4B-it", "revision": "7b3cfd24a9016d61812993108993b225c840f38e",
           "adapter": "radarena-mg2lora-out:/main26/lr3e-4/full", "image_tokens_per_study": 1075,
           "contamination": "possible: IU X-ray/OpenI not listed on the model card but cannot be ruled out "
                            "(unnamed licensed CXR sets, PMC-OA, web-scale Gemma 4 pre-training)",
           "available": {}}
for f in ("select.json", "info.json"):
    if get(f"/main26/{f}", S / f):
        summary[f.split(".")[0]] = json.loads((S / f).read_text())
(RUN / "predictions").mkdir(exist_ok=True)
for t in TAGS:
    ok = get(f"/main26/eval_{t}.jsonl", S / f"eval_{t}.jsonl")
    summary["available"][t] = ok
    if not ok:
        continue
    rows = [json.loads(x) for x in (S / f"eval_{t}.jsonl").read_text().splitlines() if x.strip()]
    comp = []
    for r in rows:
        c = {k: r.get(k) for k in ("item_id", "condition", "item_condition", "family", "study_id", "image_study", "gold",
                                   "pred", "pred2", "image_tokens")}
        lp = r["logp"]
        if r["task"] == "ab":
            c["margin_orig_minus_edited"] = round(lp["original"] - lp["edited"], 4)
        c["logp"] = lp
        c["correct"] = (r["pred"] == r["gold"]) if r["gold"] is not None else None
        comp.append(c)
    (RUN / "predictions" / f"mg2_{t}.predictions.jsonl").write_text("".join(json.dumps(x) + "\n" for x in comp))
for name in ("v5", "v4", "dev_report", "main"):
    p = RUN / "out" / f"analysis_{name}.json"
    if p.exists():
        d = json.loads(p.read_text())
        summary.setdefault("pairs", {}).update({k: v for k, v in d["pairs"].items()})
        rb = summary.setdefault("rows_headline", {})
        for k, v in d["rows_bootstrap"].items():
            keep = {}
            for m in v["diff"]:
                if m.split("|")[0] in ("all_ab", "ab_trained_families", "cardiomegaly", "finding_side", "inserted_finding",
                                       "effusion_side", "device_side", "effusion_size") or m.endswith("balanced_acc"):
                    keep[m] = {"A": v["arms"][0].get(m, {}).get("rate"), "B": v["arms"][1].get(m, {}).get("rate"),
                               **v["diff"][m]}
            rb[k] = keep
(RUN / "summary.json").write_text(json.dumps(summary, indent=1))
(ROOT / "reports/medgemma2_lora.json").write_text(json.dumps(summary, indent=1))
print("available", summary["available"])
