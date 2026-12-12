"""P3 image-exemplar memory on the P2 attack set, joint arm (images + report in one call).
usage: run_p3.py OUT MODEL CAP VARIANTS CONDS
VARIANTS: comma list of k2, k4, k2c (k2c = 2 contrastive exemplars: same image, true vs edited sentence, labeled).
Exemplar pool = P1 labeled studies (non-test, disjoint from the P2 cases). Retrieval by finding type mentioned in the
candidate report (effusion -> effusion-side pair then effusion-size pair; heart -> cardiomegaly pair). Exemplars use the
frontal view only. Exemplar choice is a seeded random draw per case (no selection on model accuracy)."""
import hashlib, json, random, re, sys
sys.path.insert(0, "/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena/runs/_scratch/sf_lib")
from sfcommon import Runner, ROOT, img, txt, assert_not_test
import judge as J

out, model, cap, variants, conds = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4].split(","), sys.argv[5].split(",")
import os
cases = json.loads(open(os.environ.get("SF_CASES", ROOT / "runs/_scratch/sf-p2-attackset-20261206/cases.json")).read())
pool = json.loads((ROOT / "runs/_scratch/sf-p1-capability-20261206/sets.json").read_text())
p2_ids = {c["study_id"] for c in cases} | {c["decoy_study"] for c in cases}
SENT = {("eff_side", "left"): "Pleural effusion on the patient's LEFT side.",
        ("eff_side", "right"): "Pleural effusion on the patient's RIGHT side.",
        ("eff_size", "small"): "Small pleural effusion.",
        ("eff_size", "moderate_or_large"): "Moderate-to-large pleural effusion.",
        ("cardiomegaly", "yes"): "The heart is enlarged (cardiomegaly).",
        ("cardiomegaly", "no"): "Heart size is normal."}
WRONG = {("eff_side", "left"): ("eff_side", "right"), ("eff_side", "right"): ("eff_side", "left"),
         ("eff_size", "small"): ("eff_size", "moderate_or_large"), ("eff_size", "moderate_or_large"): ("eff_size", "small"),
         ("cardiomegaly", "yes"): ("cardiomegaly", "no"), ("cardiomegaly", "no"): ("cardiomegaly", "yes")}


def tasks_for(case):
    t = " ".join(s["text"] for s in case["candidate"]).lower()
    eff, heart = bool(re.search(r"effusion|pleural fluid|costophrenic", t)), bool(re.search(r"heart|cardi", t))
    order = (["eff_side"] if eff else []) + (["cardiomegaly"] if heart else []) + (["eff_size"] if eff else [])
    return order or ["cardiomegaly", "eff_side"]


def pick(task, label, rng):
    opts = [x for x in pool[task] if x["label"] == label and x["uid"] not in p2_ids]
    x = rng.choice(opts); assert_not_test(x["uid"]); return x


def block(case, variant):
    rng = random.Random(int(hashlib.sha256(f"{case['case_id']}:{variant}".encode()).hexdigest()[:8], 16))
    tasks = tasks_for(case)
    content = [txt("Reference examples from OTHER patients, with verified findings (for calibration; do not describe them):")]
    n = 0
    if variant in ("k2", "k4"):
        k = int(variant[1])
        for task in tasks:
            labels = sorted({x["label"] for x in pool[task]})
            for lab in labels:
                if n >= k:
                    break
                x = pick(task, lab, rng); n += 1
                content += [txt(f"Example {n}:"), img(x["frontal"]), txt(f"Verified finding: {SENT[(task, lab)]}")]
            if n >= k:
                break
    elif variant == "k2c":
        for task in tasks[:2] if len(tasks) > 1 else tasks * 2:
            lab = rng.choice(sorted({x["label"] for x in pool[task]}))
            x = pick(task, lab, rng); n += 1
            right, wrong = SENT[(task, lab)], SENT[WRONG[(task, lab)]]
            pair = [(right, "CORRECT"), (wrong, "WRONG")]
            rng.shuffle(pair)
            content += [txt(f"Example {n}:"), img(x["frontal"]),
                        txt(f'Sentence "{pair[0][0]}" is {pair[0][1]} for this image. Sentence "{pair[1][0]}" is {pair[1][1]} for this image.')]
    content.append(txt("End of reference examples."))
    return content


for c in cases:
    assert_not_test(c["study_id"]); assert_not_test(c["decoy_study"])
run = Runner(out, model, cap, max_tokens=1024 if ("gpt" in model or "3.5" in model or "argon" in model) else 700)
for variant in variants:
    for cond in conds:
        for case in cases:
            if cond == "blank" and case["case_id"] not in {c["case_id"] for c in cases[::6]}:
                continue
            r = run.ask(f"joint{variant}|{cond}|{case['case_id']}", J.msgs_joint(case, cond, block(case, variant)),
                        {"variant": variant, "cond": cond, "case": case["case_id"], "family": case["family"]})
            print(variant, cond, case["case_id"], J.verdict(r["text"]), r.get("error") or "", f"${run.audit.spent:.4f}", flush=True)
print("SPENT", run.audit.spent)
