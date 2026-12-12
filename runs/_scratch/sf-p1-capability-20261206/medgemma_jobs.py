import json, sys, importlib.util
sys.path.insert(0, "/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena/runs/_scratch/sf_lib")
from sfcommon import prepared, assert_not_test, ROOT
OUT = ROOT / "runs/_scratch/sf-p1-capability-20261206"
src = (OUT / "run_p1.py").read_text().split("def main")[0]
ns = {}; exec(src, ns)
SYS, Q = ns["SYS"], ns["Q"]
sets = json.loads((OUT / "sets.json").read_text())
jobs = []
for task, items in sets.items():
    q = Q[task][0]
    for cond in ["true", "decoy", "blank"]:
        todo = items if cond != "blank" else items[:2]
        for i, it in enumerate(todo):
            assert_not_test(it["uid"]); assert_not_test(it["decoy_uid"])
            fn = {"true": it["frontal"], "decoy": it["decoy_frontal"], "blank": "BLANK"}[cond]
            key = f"{task}|{it['uid']}|{cond}" if cond != "blank" else f"{task}|blank{i}|blank"
            jobs.append({"key": key, "images": [str(prepared(fn))], "prompt": SYS + "\n\n" + q, "label": it["label"]})
(OUT / "medgemma_jobs.json").write_text(json.dumps(jobs))
print(len(jobs))
