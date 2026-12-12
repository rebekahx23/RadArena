"""Run judge arms on a case file. usage:
run_judge.py OUT_DIR MODEL CAP ARMS CONDS [CASES_JSON] [LIMIT_CONTROLS_FOR_BLANK]
ARMS: comma list of text,joint,blind. CONDS: comma list of true,decoy,blank (text arm ignores conds).
Blank is run on at most N cases per family (default 3) to save cost."""
import json, sys
sys.path.insert(0, "/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena/runs/_scratch/sf_lib")
from sfcommon import Runner, ROOT, assert_not_test
import judge as J

out, model, cap, arms, conds = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4].split(","), sys.argv[5].split(",")
cases_path = sys.argv[6] if len(sys.argv) > 6 else str(ROOT / "runs/_scratch/sf-p2-attackset-20261206/cases.json")
blank_per_family = int(sys.argv[7]) if len(sys.argv) > 7 else 3
cases = json.loads(open(cases_path).read())
run = Runner(out, model, cap, max_tokens=1024 if ("gpt" in model or "3.5" in model or "argon" in model) else 700)
seen = {}
for case in cases:
    assert_not_test(case["study_id"]); assert_not_test(case["decoy_study"])
for arm in arms:
    for cond in (["none"] if arm == "text" else conds):
        for case in cases:
            if cond == "blank":
                k = (arm, case["family"]); seen[k] = seen.get(k, 0) + 1
                if seen[k] > blank_per_family:
                    continue
            ctx = {"arm": arm, "cond": cond, "case": case["case_id"], "family": case["family"]}
            if arm == "text":
                r = run.ask(f"text|{case['case_id']}", J.msgs_text(case), ctx)
            elif arm == "joint":
                r = run.ask(f"joint|{cond}|{case['case_id']}", J.msgs_joint(case, cond), ctx)
            elif arm == "blind":
                d = run.ask(f"blind1|{cond}|{case['case_id']}", J.msgs_describe(case, cond), ctx)
                r = run.ask(f"blind2|{cond}|{case['case_id']}", J.msgs_blind_second(case, cond, d["text"]), ctx)
            v = J.verdict(r["text"])
            print(arm, cond, case["case_id"], v, r.get("error") or "", f"${run.audit.spent:.4f}", flush=True)
print("SPENT", run.audit.spent)
