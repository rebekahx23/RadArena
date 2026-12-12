"""P10b run 4 (run-1 format: no system turn, image then text; answer-token probabilities):
 B0m   effusion-side mirror on the 19 P1 side studies (flip rate under a calibrated threshold)
 B0a   anchoring: claim correct / false (A0 wording) and skeptical wording, 19 studies
 PFp   the vision-preflight panel (run-1 preflight prompts exactly) with probabilities
 GATE  separate readability gate "Is this a readable chest radiograph?" on 4 blanks x2 sizes and on 40 real films
       (true frontals from the P1 sets: 19 side + 21 cardiomegaly)"""
import json, sys
from pathlib import Path
ROOT = Path("/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena")
D = Path(__file__).parent
sys.path.insert(0, str(ROOT / "scripts"))
import vision_preflight as vp
P1 = ROOT / "runs/_scratch/sf-p1-capability-20261206"
ns = {}; exec((P1 / "run_p1.py").read_text().split("def main")[0], ns)
SYS_P1, Q = ns["SYS"], ns["Q"]
b = json.loads((D / "p10b_jobs.json").read_text())
items = {j["uid"]: j for j in b if j.get("var") == "F1b" and j.get("task") == "eff_side" and j.get("cond") == "mirror"}
out = []


def mk(key, text, imgs, options, **meta):
    return dict(meta, key=key, system=None, content=[{"type": "image", "idx": i} for i in range(len(imgs))] +
                [{"type": "text", "text": text}], images_local=[str(x) for x in imgs], max_new_tokens=512,
                options=options, image_kwargs=None)


for u, j in items.items():
    out.append(mk(f"B0m|eff_side|{u}|mirror", SYS_P1 + "\n\n" + Q["eff_side"][0], j["images_local"], ["left", "right"],
                  var="B0m", task="eff_side", uid=u, cond="mirror", label=j["label"]))
for j in b:
    if j.get("var") in ("A0", "A_skep"):
        txt = j["content"][0]["text"]
        out.append(mk(j["key"].replace(j["var"] + "|", "B0" + j["var"] + "|"), txt, j["images_local"], ["left", "right"],
                      var="B0" + j["var"], task="eff_side", uid=j["uid"], cond=j["cond"], claim=j["claim"], label=j["label"]))
for p in json.loads((vp.OUT_DIR / "medgemma-27b" / "jobs.json").read_text()):
    opts = ["left", "right", "indeterminate"] if p["task"] == "eff_side" else ["yes", "no", "indeterminate"]
    out.append(mk(f"PFp|{p['key']}", p["prompt"], p["images_local"], opts, var="PFp", pf_key=p["key"]))
GQ = ("You are an expert chest radiologist. Look at the image. Is it a readable chest radiograph (an actual X-ray image "
      'of a chest, not blank, uniform, black or corrupted)? Reply {"answer": "yes" or "no", "confidence": 0-100}.')
for bk in ("blank_png", "black_png", "blank_jpeg", "black_jpeg"):
    out.append(mk(f"GATE|{bk}", GQ, [vp.materialize(vp.OUT_DIR, "BLANK", bk)], ["yes", "no"], var="GATE", cond="blank", uid=bk))
real = [j for j in b if j.get("var") == "F1b" and j.get("cond") == "true" and j.get("task") in ("eff_side", "cardiomegaly")]
seen = set()
for j in real:
    if j["images_local"][0] in seen or len(seen) >= 40:
        continue
    seen.add(j["images_local"][0])
    out.append(mk(f"GATE|{j['task']}|{j['uid']}", GQ, j["images_local"], ["yes", "no"], var="GATE", cond="true", uid=j["uid"]))
assert len({x["key"] for x in out}) == len(out)
(D / "p10d_jobs.json").write_text(json.dumps(out, indent=0))
from collections import Counter
print(len(out), Counter(x["var"] for x in out))
