"""Run 5: readability gate (same GQ prompt, run-1 format) on every unique real image used in P1 (true + decoy, 4 tasks),
the P1 side mirrors and the vision-preflight panel, to measure false rejections at a P(readable) threshold."""
import json
from pathlib import Path
D = Path(__file__).parent
g = json.loads((D / "p10d_jobs.json").read_text())
gq = next(j for j in g if j["var"] == "GATE")["content"][-1]["text"]
done = {j["images_local"][0] for j in g if j["var"] == "GATE"}
imgs = []
for j in json.loads((D / "p1_jobs.json").read_text()):
    if j["cond"] != "blank":
        imgs += j["images_local"]
for j in json.loads((D / "p10b_jobs.json").read_text()):
    if j.get("var") == "F1b" and j.get("cond") == "mirror":
        imgs += j["images_local"]
import sys; sys.path.insert(0, "/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena/scripts")
import vision_preflight as vp
for p in json.loads((vp.OUT_DIR / "medgemma-27b" / "jobs.json").read_text()):
    imgs += p["images_local"]
out, seen = [], set(done)
for p in imgs:
    if p in seen:
        continue
    seen.add(p)
    out.append({"key": f"GATE2|{Path(p).name}", "var": "GATE2", "system": None,
                "content": [{"type": "image", "idx": 0}, {"type": "text", "text": gq}], "images_local": [p],
                "max_new_tokens": 64, "options": ["yes", "no"], "image_kwargs": None,
                "blank": "BLANK" in Path(p).name})
(D / "p10e_jobs.json").write_text(json.dumps(out, indent=0))
print(len(out), sum(j["blank"] for j in out))
