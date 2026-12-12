"""Collect P11 results into reports/open_vlm_bakeoff.json (numbers) and print the markdown tables used in the report.
usage: make_report.py  (after analyze.py, finish_preflight.py + vision_preflight.py modal-ingest for each target)"""
import json
import sys
from pathlib import Path

ROOT = Path("/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena")
OUT = ROOT / "runs/_scratch/sf-p11-open-vlm-bakeoff-20261206"
sys.path.insert(0, str(OUT))
sys.path.insert(0, str(ROOT / "scripts"))
import vision_preflight as vp  # noqa: E402
from analyze import LABEL, TASKS  # noqa: E402
from build_jobs import PF_TARGET  # noqa: E402
from finish_preflight import spend  # noqa: E402

S = json.loads((OUT / "summary.json").read_text())
TN = {"ptx": "pneumothorax", "eff_side": "effusion side", "cardiomegaly": "cardiomegaly", "eff_size": "effusion size"}


def cell(x):
    if not x:
        return "–"
    return (f"{x['acc_true']}/{x['n_true']} / {x['acc_decoy']}/{x['n_pairs']} · chg {x['changed']}/{x['n_pairs']} · "
            f"maj {x['majority']}/{x['n_true']}")


def main():
    out = {"summary": S, "preflight": {}, "spend": {}}
    rows = []
    g = S["gemini"]
    ref = {t: (g["v1"].get(t) if t in g.get("v1", {}) else g["v0"].get(t)) for t in TASKS}
    rows.append(("Gemini 3 Flash (reference: detail=original for ptx/side, 1024 px for cardio/size)",
                 [cell(ref[t]) for t in TASKS], "see P1/P8/preflight", "OpenRouter, not rerun"))
    for key, m in S["models"].items():
        tgt = PF_TARGET.get(key)
        pf = None
        if tgt and (vp.OUT_DIR / tgt / "rows.jsonl").exists():
            pf = vp.evaluate_saved(tgt)
            out["preflight"][key] = pf
        usd, parts = spend(key)
        out["spend"][key] = {"usd_upper_bound": usd, "runs": parts}
        pfs = (f"{pf['overall']} (" + ", ".join(f"{c.split('_')[0]} {pf[c]['status']}" for c in vp.CHECKS) + ")") if pf else "not run"
        rows.append((LABEL[key], [cell(m["p1"].get(t)) for t in TASKS], pfs, f"${usd:.2f}"))
    out["gemini_reference"] = ref
    for name in ("memo_summary.json", "ptxs_summary.json"):
        if (OUT / name).exists():
            out[name.replace(".json", "")] = json.loads((OUT / name).read_text())
    bill = Path("/private/tmp/claude-501/s/679387430325/scratchpad/bill.json")
    if bill.exists():
        b = {}
        for r in json.loads(bill.read_text()):
            if "bakeoff" in str(r.get("description", "")):
                b[r["description"]] = round(b.get(r["description"], 0) + float(r["cost"]), 4)
        out["modal_billing_report"] = {"by_app": b, "total_usd": round(sum(b.values()), 3),
                                       "source": "modal billing report --for today --resolution h (2026-12-06 11:00 UTC bucket)"}
    (ROOT / "reports/open_vlm_bakeoff.json").write_text(json.dumps(out, indent=1, default=str))
    print("| model | " + " | ".join(TN[t] for t in TASKS) + " | preflight overall | Modal cost |")
    print("|---|" + "---|" * (len(TASKS) + 2))
    for name, cells, pfs, cost in rows:
        print(f"| {name} | " + " | ".join(cells) + f" | {pfs} | {cost} |")
    print("total modal", round(sum(v["usd_upper_bound"] for v in out["spend"].values()), 2))


if __name__ == "__main__":
    main()
