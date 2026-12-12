"""Run analyze.py on Modal CPU (no GPU). Uploads only the small jsonl/json inputs; returns the outputs it writes.

  uv run --with modal==1.7.0 modal run runs/ab-probe-2026-12-06/analyze_modal.py
"""
from pathlib import Path

import modal

import modal as _m
D = Path(__file__).resolve().parent
ROOT = D.parents[1] if _m.is_local() else Path("/repo")
REL = ["runs/ab-probe-2026-12-06/analyze.py", "runs/ab-probe-2026-12-06/items.json",
       "runs/ab-probe-2026-12-06/jobs.json", "runs/ab-probe-2026-12-06/raw.jsonl",
       "runs/eval-v5-r5-2026-12-06/predictions.jsonl"]
img = modal.Image.debian_slim(python_version="3.12")
if modal.is_local():
    for r in REL:
        img = img.add_local_file(str(ROOT / r), f"/repo/{r}")
app = modal.App("radarena-ab-probe-analyze-2026-12-06")


@app.function(image=img, cpu=2, memory=2048, timeout=600)
def run() -> dict:
    import os
    import subprocess
    os.makedirs("/repo/reports", exist_ok=True)
    p = subprocess.run(["python", "/repo/runs/ab-probe-2026-12-06/analyze.py"], capture_output=True, text=True)
    out = {"stdout": p.stdout, "stderr": p.stderr[-3000:], "rc": p.returncode}
    for f in ["runs/ab-probe-2026-12-06/predictions.jsonl", "runs/ab-probe-2026-12-06/summary.json",
              "reports/ab_attention_vs_perception.json"]:
        if os.path.exists("/repo/" + f):
            out[f] = open("/repo/" + f).read()
    return out


@app.local_entrypoint()
def main():
    res = run.remote()
    print(res["stdout"])
    print(res["stderr"])
    for k, v in res.items():
        if k.endswith((".jsonl", ".json")):
            (ROOT / k).write_text(v)
            print("wrote", k)
