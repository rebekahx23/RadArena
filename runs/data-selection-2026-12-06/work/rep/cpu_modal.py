"""Modal CPU runner for rep_analyze.py (app radarena-teacher-cpu)."""
import json
from pathlib import Path
import modal
HERE = Path(__file__).resolve().parent
app = modal.App("radarena-teacher-cpu")
img = (modal.Image.debian_slim(python_version="3.12").pip_install("numpy", "scipy")
       .add_local_file(HERE / "rep_analyze.py", "/root/rep_analyze.py").add_local_dir(HERE / "rows", "/root/rows"))
@app.function(image=img, cpu=2.0, memory=4096, timeout=900)
def run():
    import subprocess, sys
    p = subprocess.run([sys.executable, "/root/rep_analyze.py", "/root/rows", "/root/out.json"], capture_output=True, text=True)
    return {"rc": p.returncode, "stdout": p.stdout[-4000:], "stderr": p.stderr[-3000:],
            "out": Path("/root/out.json").read_text() if Path("/root/out.json").exists() else None}
@app.local_entrypoint()
def main():
    r = run.remote(); print(r["stdout"]); print(r["stderr"])
    if r["out"]: (HERE / "rep_analysis.json").write_text(r["out"])
