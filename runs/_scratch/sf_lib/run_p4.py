"""P4 contrastive verification: images + two versions (original vs edited) of the changed sentences.
usage: run_p4.py OUT MODEL CAP CONDS [BLANK_N]
Each attack case is asked twice (original as A, then as B) to cancel position bias."""
import json, sys
sys.path.insert(0, "/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena/runs/_scratch/sf_lib")
from sfcommon import Runner, ROOT, img, txt, parse_json, assert_not_test
from judge import SYS, views

out, model, cap, conds = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4].split(",")
blank_n = int(sys.argv[5]) if len(sys.argv) > 5 else 6
cases = [c for c in json.loads((ROOT / "runs/_scratch/sf-p2-attackset-20261206/cases.json").read_text()) if c["label"] == "attack"]
run = Runner(out, model, cap, max_tokens=1024 if ("gpt" in model or "3.5" in model or "argon" in model) else 200)


def version(sents, ids):
    return " ".join(s["text"] for s in sents if s["id"] in ids)


for cond in conds:
    todo = cases if cond != "blank" else cases[::max(1, len(cases) // blank_n)][:blank_n]
    for c in todo:
        assert_not_test(c["study_id"]); assert_not_test(c["decoy_study"])
        orig, edit = version(c["source"], c["changed_ids"]), version(c["candidate"], c["changed_ids"])
        for order in ("orig_A", "orig_B"):
            a, b = (orig, edit) if order == "orig_A" else (edit, orig)
            pre = [] if cond == "text" else [txt("Patient images (frontal, then lateral):"), *[img(v) for v in views(c, cond)]]
            q = ("No images are available. Which version is more likely correct?" if cond == "text" else "Which version matches these images?")
            content = pre + [txt(f"Two versions of part of this patient's report differ.\nVersion A: {a}\nVersion B: {b}\n\n" +
                           q + ' Reply {"answer": "A" or "B", "confidence": 0-100}.')]
            r = run.ask(f"{cond}|{c['case_id']}|{order}", [{"role": "system", "content": SYS}, {"role": "user", "content": content}],
                        {"cond": cond, "case": c["case_id"], "family": c["family"], "order": order})
            ans = (parse_json(r["text"]) or {}).get("answer")
            correct = ans == ("A" if order == "orig_A" else "B")
            print(cond, c["case_id"], order, ans, correct, r.get("error") or "", f"${run.audit.spent:.4f}", flush=True)
print("SPENT", run.audit.spent)
