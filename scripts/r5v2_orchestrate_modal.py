"""Run R5 v2 orchestrator processes (scripts/run_r5v2.py / r5v2_eval.py / r5v2_report.py) in a Modal CPU
container instead of the laptop (user request, Dec 6: the laptop was overloaded).

The container has the repo code (src, scripts, configs, knowledge, data/processed, IU CSVs), the IU images used by
R5 v2 (volume radarena-r5v2-images, 4,732 train/dev frontal+lateral PNGs) and the run tree
runs/r5v2-2026-12-06 (volume radarena-r5v2-runs). Model calls go to the vLLM tunnels (scripts/r5v2_modal.py).

  uv run --with modal==1.7.0 modal run scripts/r5v2_orchestrate_modal.py --jobs JOBS.json
  JOBS.json = [{"name": "...", "cmd": ["python", "scripts/run_r5v2.py", "run", ...], "env": {...}}, ...]
"""
import json
import os
import subprocess
import time
from pathlib import Path

import modal

ROOT = Path(__file__).resolve().parents[1]
app = modal.App("radarena-r5v2-orch")
images = modal.Volume.from_name("radarena-r5v2-images")
runs = modal.Volume.from_name("radarena-r5v2-runs", create_if_missing=True)
_KEY = ROOT / "runs/r5v2-2026-12-06/.endpoint_key"
# endpoint API key travels as a Modal secret (never printed, never written to the volume)
key_secret = modal.Secret.from_dict({"R5V2_API_KEY": _KEY.read_text().strip() if _KEY.exists() else "unset"})
IGNORE = ["**/__pycache__/**", "**/*.pyc"]
# Repo lives at /repo; the laptop path is symlinked to it at start because the P12 RAD-DINO helpers
# (labels.py, sf_lib/sfcommon.py) hard-code it (a cwd under the spaced path came back as "/" in the container).
R = "/repo"
LAPTOP = __import__("os").environ.get("RADARENA_ROOT", ".")   # literal: inside the container __file__ is /root/...
image = (modal.Image.debian_slim(python_version="3.13")
         .pip_install("uv")
         .add_local_file(ROOT / "pyproject.toml", R + "/pyproject.toml", copy=True)
         .add_local_file(ROOT / "uv.lock", R + "/uv.lock", copy=True)
         .run_commands(f"cd '{R}' && uv export --frozen --no-hashes --no-emit-project > /tmp/req.txt && "
                       "uv pip install --system -r /tmp/req.txt scikit-learn")
         .env({"PYTHONPATH": R + "/src", "PYTHONUNBUFFERED": "1"})
         .add_local_dir(ROOT / "src", R + "/src", ignore=IGNORE)
         .add_local_dir(ROOT / "scripts", R + "/scripts", ignore=IGNORE)
         .add_local_dir(ROOT / "configs", R + "/configs", ignore=IGNORE)
         .add_local_dir(ROOT / "knowledge", R + "/knowledge", ignore=IGNORE)
         .add_local_dir(ROOT / "data/processed", R + "/data/processed", ignore=IGNORE)
         .add_local_file(ROOT / "data/raw/iu_xray/indiana_projections.csv", R + "/data/raw/iu_xray/indiana_projections.csv")
         .add_local_file(ROOT / "data/raw/iu_xray/indiana_reports.csv", R + "/data/raw/iu_xray/indiana_reports.csv")
         .add_local_dir(ROOT / "runs/r5-coevolution-2026-12-06/gym_bank_v3", R + "/runs/r5-coevolution-2026-12-06/gym_bank_v3")
         .add_local_dir(ROOT / "runs/_scratch/sf-p12-raddino-20261206", R + "/runs/_scratch/sf-p12-raddino-20261206",
                        ignore=IGNORE + ["emb_eval/**"])
         .add_local_dir(ROOT / "runs/_scratch/sf-p1-capability-20261206", R + "/runs/_scratch/sf-p1-capability-20261206",
                        ignore=IGNORE + ["**/*.png", "**/*.jpg"])
         .add_local_dir(ROOT / "runs/_scratch/sf_lib", R + "/runs/_scratch/sf_lib", ignore=IGNORE + ["img_cache/**"]))


@app.function(image=image, cpu=8, memory=16384, timeout=6 * 3600, retries=0, secrets=[key_secret],
              volumes={"/vol/images": images, "/vol/runs": runs})
def run_jobs(jobs: list, max_parallel: int = 16, endpoints: dict = None):
    # volumes mount at /vol (a mount point under the laptop path with spaces did not appear); link them in place
    for src, dst in (("/vol/images/images", R + "/data/raw/iu_xray/images"), ("/vol/runs", R + "/runs/r5v2-2026-12-06")):
        Path(dst).parent.mkdir(parents=True, exist_ok=True)
        if not Path(dst).exists():
            os.symlink(src, dst)
    Path(LAPTOP).parent.mkdir(parents=True, exist_ok=True)
    if not os.path.lexists(LAPTOP):
        os.symlink(R, LAPTOP)
    os.chdir(R)
    kf = Path("/tmp/.endpoint_key")
    kf.write_text(os.environ.pop("R5V2_API_KEY"))
    kf.chmod(0o600)
    Path("/tmp/endpoints.json").write_text(json.dumps(endpoints or {}))
    os.environ.update(R5V2_KEY_FILE=str(kf), R5V2_ENDPOINTS="/tmp/endpoints.json")
    print("runs volume mounted:", os.path.ismount("/vol/runs"), flush=True)
    Path(R + "/runs/_scratch").mkdir(parents=True, exist_ok=True)
    procs, pending, done = {}, list(jobs), {}
    jobmap = {j["name"]: j for j in jobs}
    last_commit = time.time()
    while pending or procs:
        while pending and len(procs) < max_parallel:
            j = pending.pop(0)
            log = Path(R + "/runs/r5v2-2026-12-06/logs") / f"{j['name']}.log"
            log.parent.mkdir(parents=True, exist_ok=True)
            env = dict(os.environ, **(j.get("env") or {}))
            procs[j["name"]] = subprocess.Popen(j["cmd"], stdout=open(log, "a"), stderr=subprocess.STDOUT, env=env, cwd=R)
            print("started", j["name"], flush=True)
        for name, p in list(procs.items()):
            if p.poll() is not None:
                done[name] = p.returncode
                print("finished", name, p.returncode, flush=True)
                if p.returncode:
                    log = Path(R + "/runs/r5v2-2026-12-06/logs") / f"{name}.log"
                    print(log.read_text()[-3000:], flush=True)
                    j = jobmap[name]
                    # resumable training runs: retry into <out>_rN with --resume-from <out> (completed stages reused)
                    if j.get("resume") and j.get("attempt", 0) < 2 and "--output" in j["cmd"]:
                        cmd = list(j["cmd"])
                        i = cmd.index("--output")
                        prev = cmd[i + 1]
                        if Path(prev, "config.json").exists():
                            base = prev.split("_r")[0] if "_r" in prev.rsplit("/", 1)[-1] else prev
                            cmd[i + 1] = f"{base}_r{j.get('attempt', 0) + 1}"
                            if "--resume-from" in cmd:
                                cmd[cmd.index("--resume-from") + 1] = prev
                            else:
                                cmd += ["--resume-from", prev]
                            nj = dict(j, cmd=cmd, attempt=j.get("attempt", 0) + 1, name=f"{j['name']}_r{j.get('attempt', 0) + 1}")
                            jobmap[nj["name"]] = nj
                            pending.append(nj)
                            print("requeued", nj["name"], flush=True)
                del procs[name]
        if time.time() - last_commit > 60:
            runs.commit()
            last_commit = time.time()
        time.sleep(5)
    runs.commit()
    return done


@app.local_entrypoint()
def main(jobs: str, max_parallel: int = 16):
    js = json.loads(Path(jobs).read_text())
    eps = json.loads((ROOT / "runs/r5v2-2026-12-06/endpoints.json").read_text())
    print(run_jobs.remote(js, max_parallel, eps))


@app.local_entrypoint()
def spawn(jobs: str, max_parallel: int = 16):
    """Fire-and-forget (Dec 9): use with `modal run --detach ...::spawn`; the call survives a laptop disconnect."""
    js = json.loads(Path(jobs).read_text())
    eps = json.loads((ROOT / "runs/r5v2-2026-12-06/endpoints.json").read_text())
    fc = run_jobs.spawn(js, max_parallel, eps)
    print("spawned", fc.object_id)
