"""Write reports/rexgradient_baselines.json (v1 and v2 side by side) from the aggregate stage logs.

  python scripts/rexgradient_report.py
Reads runs/rexgradient-2026-12-06/stages.jsonl (v1) and runs/rexgradient-v2-2026-12-06/stages.jsonl (v2): aggregates
returned by scripts/rexgradient_bank_modal.py. No Modal calls, no report text. The markdown is written by hand.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(run):
    p = ROOT / "runs" / run / "stages.jsonl"
    if not p.exists():
        return None
    rows = [json.loads(l) for l in open(p)]
    latest = {}
    for r in rows:
        latest[r["stage"]] = r
    spent = 0.0
    for r in rows:
        res = r["result"] if isinstance(r["result"], dict) else {}
        spent += res.get("usd", 0) or 0
    return {"stages": {k: v["result"] for k, v in latest.items()}, "modal_gpu_usd_accounted": round(spent, 2)}


out = {
    "dataset": "ReXGradient-160K (rajpurkarlab/ReXGradient-160K @ b9277dd9), official public test split",
    "scope": "image-hard banks (held-out test sets, never tuned on) + self-hosted baselines",
    "reads": {
        "v1": {"cap_bytes": 30_000_000_000, "bytes_read": 30_000_179_014, "complete_test_studies": 701},
        "v2": {"cap_bytes": 77_481_378_911, "archive_bytes": 154_962_757_822, "bytes_read": 77_485_573_214,
               "members_scanned": 135_553, "new_images": 1_964, "complete_test_studies": 1_683,
               "approval": "user: 'Then just do like 50% read. That should be fine.' (risk accepted by the user)"},
    },
    "v1": load("rexgradient-2026-12-06"),
    "v2": load("rexgradient-v2-2026-12-06"),
    "modal_usd_note": "GPU stages: container wall time + 60 s at list price (A100/H100 fallback billed at the H100 "
                      "rate); CPU stages and the archive streams add < $0.3 per phase",
}
(ROOT / "reports/rexgradient_baselines.json").write_text(json.dumps(out, indent=1))
print(json.dumps({k: (v or {}).get("modal_gpu_usd_accounted") for k, v in out.items() if k in ("v1", "v2")}))
