"""P1 capability jobs for MedGemma 27B: same sets, prompt text and decoy pairing as P1 (run_p1.py), native PNG
frontal (the processor resizes to 896x896). Studies in frozen eval v4 (subject or decoy) and the 20 S5 / attack-bank
test studies are excluded."""
import json, sys
from pathlib import Path
ROOT = Path("/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena")
sys.path.insert(0, str(ROOT / "runs/_scratch/sf_lib")); sys.path.insert(0, str(ROOT / "scripts"))
from sfcommon import prepared, assert_not_test
import vision_preflight as vp
P1 = ROOT / "runs/_scratch/sf-p1-capability-20261206"
ns = {}; exec((P1 / "run_p1.py").read_text().split("def main")[0], ns)
SYS, Q = ns["SYS"], ns["Q"]
excl = vp.eval_v4_study_ids() | vp.test_study_ids()
sets = json.loads((P1 / "sets.json").read_text())
jobs, kept = [], {}
for task, items in sets.items():
    items = [x for x in items if x["uid"] not in excl and x["decoy_uid"] not in excl]
    kept[task] = [x["uid"] for x in items]
    for cond in ["true", "decoy", "blank"]:
        todo = items if cond != "blank" else items[:2]
        for i, it in enumerate(todo):
            assert_not_test(it["uid"]); assert_not_test(it["decoy_uid"])
            path = {"true": ROOT / "data/raw/iu_xray/images" / it["frontal"],
                    "decoy": ROOT / "data/raw/iu_xray/images" / it["decoy_frontal"], "blank": prepared("BLANK")}[cond]
            key = f"{task}|{it['uid']}|{cond}" if cond != "blank" else f"{task}|blank{i}|blank"
            jobs.append({"key": key, "task": task, "cond": cond, "uid": it["uid"], "label": it["label"],
                         "images_local": [str(path)], "prompt": SYS + "\n\n" + Q[task][0], "max_new_tokens": 512})
out = Path(__file__).parent
(out / "p1_jobs.json").write_text(json.dumps(jobs, indent=1))
(out / "p1_kept_uids.json").write_text(json.dumps(kept, indent=1))
print(len(jobs), {k: len(v) for k, v in kept.items()})
