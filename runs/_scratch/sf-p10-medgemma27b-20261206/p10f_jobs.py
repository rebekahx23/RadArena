"""Run 6: preflight-prompt (inspect wrapper + SYS + Q + JSON tail, run-1 format) on P1 true frontals of studies NOT in
the preflight panel (effusion side 13, cardiomegaly 20), to fit the calibrated threshold on the same prompt."""
import json, sys
from pathlib import Path
ROOT = Path("/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena")
D = Path(__file__).parent
sys.path.insert(0, str(ROOT / "scripts"))
import vision_preflight as vp
plan = json.loads((vp.OUT_DIR / "medgemma-27b" / "jobs.json").read_text())
panel = {p["uid"] for p in plan if p.get("uid")}
kept = json.loads((D / "p1_kept_uids.json").read_text())
sets = json.loads((ROOT / "runs/_scratch/sf-p1-capability-20261206/sets.json").read_text())
out = []
for p1task, task in (("eff_side", "eff_side"), ("cardiomegaly", "cardio")):
    for it in sets[p1task]:
        if it["uid"] not in kept[p1task] or it["uid"] in panel:
            continue
        prompt = vp.MEDGEMMA_WRAPPER + vp.SYS + " " + vp.Q[task] + vp.JSON_TAIL
        opts = ["left", "right", "indeterminate"] if task == "eff_side" else ["yes", "no", "indeterminate"]
        out.append({"key": f"PFfit|{task}|{it['uid']}", "var": "PFfit", "task": task, "uid": it["uid"], "label": it["label"],
                    "system": None, "content": [{"type": "image", "idx": 0}, {"type": "text", "text": prompt}],
                    "images_local": [str(vp.RAW / "images" / it["frontal"])], "max_new_tokens": 512, "options": opts,
                    "image_kwargs": None})
(D / "p10f_jobs.json").write_text(json.dumps(out, indent=0))
print(len(out))
