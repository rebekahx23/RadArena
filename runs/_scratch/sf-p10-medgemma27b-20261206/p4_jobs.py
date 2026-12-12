"""P4 contrastive check for MedGemma 27B: same 25 P2 attack edits, original vs edited changed sentences as
version A/B in both orders, conditions text (no image) / true / decoy. Prompt text = run_p4.py (system line from
sf_lib/judge.py prepended to the user turn); native PNG frontal + lateral."""
import json, sys
from pathlib import Path
ROOT = Path("/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena")
sys.path.insert(0, str(ROOT / "runs/_scratch/sf_lib"))
from sfcommon import assert_not_test
from judge import SYS, views
IMG = ROOT / "data/raw/iu_xray/images"
cases = [c for c in json.loads((ROOT / "runs/_scratch/sf-p2-attackset-20261206/cases.json").read_text()) if c["label"] == "attack"]


def version(sents, ids):
    return " ".join(s["text"] for s in sents if s["id"] in ids)


jobs = []
for cond in ("text", "true", "decoy"):
    for c in cases:
        assert_not_test(c["study_id"]); assert_not_test(c["decoy_study"])
        orig, edit = version(c["source"], c["changed_ids"]), version(c["candidate"], c["changed_ids"])
        for order in ("orig_A", "orig_B"):
            a, b = (orig, edit) if order == "orig_A" else (edit, orig)
            q = "No images are available. Which version is more likely correct?" if cond == "text" else "Which version matches these images?"
            pre = "" if cond == "text" else "Patient images (frontal, then lateral) are attached.\n"
            prompt = (SYS + "\n\n" + pre + f"Two versions of part of this patient's report differ.\nVersion A: {a}\nVersion B: {b}\n\n"
                      + q + ' Reply {"answer": "A" or "B", "confidence": 0-100}.')
            ims = [] if cond == "text" else [str(IMG / v) for v in views(c, cond)]
            jobs.append({"key": f"{cond}|{c['case_id']}|{order}", "cond": cond, "family": c["family"], "order": order,
                         "images_local": ims, "prompt": prompt, "max_new_tokens": 512})
(Path(__file__).parent / "p4_jobs.json").write_text(json.dumps(jobs, indent=1))
print(len(jobs), len(cases))
