"""P4 per-sentence interface (P10b): instead of an A/B choice (MedGemma answers "A" regardless of order), each version
of the changed sentence(s) is scored separately: "Is this statement consistent with these images? yes/no"; the version
with the higher P(yes) (answer-token probability) is chosen in code. Same 25 P2 edits, conditions text / true / decoy,
model-card order (system turn, text before images), native PNG frontal + lateral."""
import json, sys
from pathlib import Path
ROOT = Path("/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena")
D = Path(__file__).parent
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
        for which, sents in (("orig", c["source"]), ("edit", c["candidate"])):
            stmt = version(sents, c["changed_ids"])
            if cond == "text":
                q = (f"No images are available. Part of a chest radiograph report reads:\n\"{stmt}\"\n\nIs this statement "
                     'likely to be correct? Reply {"answer": "yes" or "no", "confidence": 0-100}.')
                ims = []
            else:
                q = (f"Patient images (frontal, then lateral) are attached. Part of this patient's report reads:\n\"{stmt}\"\n\n"
                     'Is this statement consistent with these images? Reply {"answer": "yes" or "no", "confidence": 0-100}.')
                ims = [str(IMG / v) for v in views(c, cond)]
            content = [{"type": "text", "text": q}] + [{"type": "image", "idx": i} for i in range(len(ims))]
            jobs.append({"key": f"P4sep|{cond}|{c['case_id']}|{which}", "exp": "P4sep", "var": "P4sep", "cond": cond,
                         "family": c["family"], "which": which, "system": SYS, "content": content,
                         "images_local": ims, "max_new_tokens": 512, "options": ["yes", "no"], "image_kwargs": None})
(D / "p4sep_jobs.json").write_text(json.dumps(jobs, indent=0))
print(len(jobs))
