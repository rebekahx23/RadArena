"""P1: image-only forced choice. usage: run_p1.py MODEL CAP [TASKS] [N_PER_CLASS]
Conditions: true frontal image, decoy (opposite-label patient's frontal), blank gray (2 calls/task)."""
import json, sys
sys.path.insert(0, "/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena/runs/_scratch/sf_lib")
from sfcommon import Runner, img, txt, parse_json, assert_not_test, ROOT

OUT = ROOT / "runs/_scratch/sf-p1-capability-20261206"
SYS = ("You are an expert chest radiologist. You will see one frontal chest radiograph. Answer only from the image. "
       "Standard radiographic display: the patient's right side appears on the viewer's left. "
       "Reply with JSON only.")
Q = {
    "ptx": ('Is there a pneumothorax? Reply {"answer": "yes" or "no", "confidence": 0-100}.', ["yes", "no"]),
    "eff_side": ('This patient has a pleural effusion on exactly one side. Which side, the patient\'s left or right? '
                 'Reply {"answer": "left" or "right", "confidence": 0-100}.', ["left", "right"]),
    "cardiomegaly": ('Is the heart enlarged (cardiomegaly)? Reply {"answer": "yes" or "no", "confidence": 0-100}.', ["yes", "no"]),
    "eff_size": ('This patient has a pleural effusion. Is the largest effusion small, or moderate-to-large? '
                 'Reply {"answer": "small" or "moderate_or_large", "confidence": 0-100}.', ["small", "moderate_or_large"]),
}


def main():
    model, cap = sys.argv[1], float(sys.argv[2])
    tasks = sys.argv[3].split(",") if len(sys.argv) > 3 and sys.argv[3] != "all" else list(Q)
    nper = int(sys.argv[4]) if len(sys.argv) > 4 else 99
    conds = sys.argv[5].split(",") if len(sys.argv) > 5 else ["true", "decoy", "blank"]
    sets = json.loads((OUT / "sets.json").read_text())
    run = Runner(OUT, model, cap, max_tokens=1024 if "gpt" in model or "3.5" in model or "argon" in model else 256)
    for task in tasks:
        q, opts = Q[task]
        items = sets[task]
        labels = sorted({x["label"] for x in items})
        picked = [x for l in labels for x in [y for y in items if y["label"] == l][:nper]]
        for cond in conds:
            todo = picked if cond != "blank" else picked[:2]
            for it in todo:
                assert_not_test(it["uid"]); assert_not_test(it["decoy_uid"])
                fn = {"true": it["frontal"], "decoy": it["decoy_frontal"], "blank": "BLANK"}[cond]
                key = f"{task}|{it['uid']}|{cond}" if cond != "blank" else f"{task}|blank{todo.index(it)}|blank"
                row = run.ask(key, [{"role": "system", "content": SYS},
                                    {"role": "user", "content": [img(fn), txt(q)]}],
                              {"task": task, "uid": it["uid"], "cond": cond, "label": it["label"]})
                j = parse_json(row["text"]) or {}
                print(model, key, it["label"], j.get("answer"), row.get("error") or "", f"${run.audit.spent:.4f}", flush=True)
    print("SPENT", model, run.audit.spent)


main()
