"""P10b run 3: follow-ups after run 2.
 B0p   = run-1 format exactly (no system turn, image then text, P1 prompt) with answer-token probabilities, P1 4 tasks
         true/decoy + 2 blanks per task (204) -> AUC and leave-one-out thresholds for the run-1 format
 Lc0   = hemithorax crops (lower zone, native) in run-1 format (no system, image first), true/decoy/mirror (114)
 P4sep = per-sentence P4 ("consistent with these images? yes/no", version with higher P(yes) wins), card format
         (system turn, text first) and run-1 format (no system, images first) (300)"""
import json
from pathlib import Path
D = Path(__file__).parent
out = []
for j in json.loads((D / "p1_jobs.json").read_text()):
    out.append({"key": f"B0p|{j['key']}", "exp": "B0p", "var": "B0p", "task": j["task"], "cond": j["cond"], "uid": j["uid"],
                "label": j["label"], "system": None, "content": [{"type": "image", "idx": 0}, {"type": "text", "text": j["prompt"]}],
                "images_local": j["images_local"], "max_new_tokens": 512,
                "options": {"ptx": ["yes", "no"], "eff_side": ["left", "right"], "cardiomegaly": ["yes", "no"],
                            "eff_size": ["small", "moderate"]}[j["task"]], "image_kwargs": None})
for j in json.loads((D / "p10b_jobs.json").read_text()):
    if j.get("var") == "L_crop":
        k = dict(j, key=j["key"].replace("L_crop|", "Lc0|"), var="Lc0", system=None,
                 content=[c for c in j["content"] if c["type"] == "image"] + [c for c in j["content"] if c["type"] == "text"])
        out.append(k)
for j in json.loads((D / "p4sep_jobs.json").read_text()):
    out.append(j)
    out.append(dict(j, key=j["key"].replace("P4sep|", "P4sep0|"), var="P4sep0", system=None,
                    content=[c for c in j["content"] if c["type"] == "image"] +
                            [{"type": "text", "text": j["system"] + "\n\n" + j["content"][0]["text"]}]))
import random
random.Random(1).shuffle(out)
assert len({x["key"] for x in out}) == len(out)
(D / "p10c_jobs.json").write_text(json.dumps(out, indent=0))
from collections import Counter
print(len(out), Counter(x["var"] for x in out))
