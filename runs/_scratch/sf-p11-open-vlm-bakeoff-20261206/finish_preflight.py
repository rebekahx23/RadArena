"""Hand P11 preflight rows to scripts/vision_preflight.py (modal-ingest + evaluate) and write the Modal spend estimate.
usage: finish_preflight.py MODEL_KEY
Writes vision-preflight-2026-12-06/<target>/{modal_rows.jsonl, processor.json, modal_spend.json}, then the caller runs
`vision_preflight.py modal-ingest --target <target>`.
Expected full-resolution image tokens: Qwen smart_resize of the sent file at the model's native token size
(28 px for Qwen2.5-VL-family, 32 px for Qwen3.5-family), i.e. what the processor would give with no pixel cap.
"""
import json
import math
import statistics
import sys
from pathlib import Path

ROOT = Path("/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena")
OUT = ROOT / "runs/_scratch/sf-p11-open-vlm-bakeoff-20261206"
sys.path.insert(0, str(OUT))
sys.path.insert(0, str(ROOT / "scripts"))
import vision_preflight as vp  # noqa: E402
from build_jobs import PF_TARGET  # noqa: E402

RATE = {"A100-80GB": 2.69, "L4": 0.74, "H100": 4.29}          # $/h, `modal billing rates` 2026-12-06
GPU = {"qwen25vl32b": "A100-80GB", "lingshu32b": "A100-80GB", "qwen38_27b": "A100-80GB", "chexone": "L4",
       "chexone_full": "L4", "chexagent2": "L4"}
MEM = {"A100-80GB": 32, "L4": 16}
FACTOR = {"qwen38_27b": 32}


def smart_tokens(w, h, factor):
    hb, wb = max(factor, round(h / factor) * factor), max(factor, round(w / factor) * factor)
    return (hb // factor) * (wb // factor)


def spend(key):
    d = OUT / key
    total, parts = 0.0, []
    for s in sorted(d.glob("start_*")):
        phase = s.name.split("_", 1)[1]
        e = d / f"end_{phase}"
        if not e.exists():
            continue
        secs = int(e.read_text()) - int(s.read_text())
        g = GPU[key]
        usd = secs / 3600 * (RATE[g] + 4 * 0.0473 + MEM[g] * 0.008)
        total += usd
        parts.append({"phase": phase, "wall_seconds": secs, "usd_upper_bound": round(usd, 3)})
    return round(total, 3), parts


def main():
    key = sys.argv[1]
    target = PF_TARGET[key]
    tdir = vp.OUT_DIR / target
    rows, info = [], None
    for line in (OUT / key / "rows_phase1.jsonl").read_text().splitlines():
        r = json.loads(line)
        if r["key"] == "__processor__":
            info = r
        elif r["key"].startswith("pf|"):
            rows.append(dict(r, key=r["key"][3:]))
    last = {}
    for r in rows:
        if r["key"] not in last or not r.get("error"):
            last[r["key"]] = r
    (tdir / "modal_rows.jsonl").write_text("".join(json.dumps(r) + "\n" for r in last.values()))
    jobs = json.loads((tdir / "jobs.json").read_text())
    exp = []
    for j in jobs:
        if j["cond"] in ("true", "decoy", "repeat"):
            for p in j["images_local"]:
                (w, h), _, _ = vp.image_dims(p)
                exp.append(smart_tokens(w, h, FACTOR.get(key, 28)))
    info = dict(info or {}, kind="processor")
    if key.startswith("chexagent"):
        info["max_soft_tokens"] = None
    else:
        info["max_soft_tokens"] = int(statistics.median(exp))
        info["expected_basis"] = f"median native smart_resize tokens ({FACTOR.get(key, 28)} px per token) over the panel images"
    info.pop("key", None)
    (tdir / "processor.json").write_text(json.dumps(info, indent=1))
    usd, parts = spend(key)
    (tdir / "modal_spend.json").write_text(json.dumps({
        "estimated_usd": usd, "gpu": GPU[key], "runs": parts,
        "basis": "whole bake-off app wall time for this model (P1 + preflight in one run; preflight is 60 of 279 jobs) at "
                 "Modal list rates (GPU + 4 CPU + memory); upper bound", "stopped_verified": "see reports/open_vlm_bakeoff.json"}, indent=1))
    print(target, len(last), "rows; expected tokens", info.get("max_soft_tokens"), "spend", usd)


if __name__ == "__main__":
    main()
