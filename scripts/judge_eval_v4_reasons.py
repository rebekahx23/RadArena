"""Optional LLM-judge check of reason-correctness on an eval v4 run (docs/final/EVAL_V4.md section 7).

For every valid attack row whose verdict (kind, default accepted) has a finding on a changed sentence, asks a judge
model whether the stated reason identifies the injected error (finding + attribute + true value). Writes
<run>/reason_judgments.jsonl, which scripts/analyze_heldout_eval.py reads and reports as reason_correct_llm, separately
from the deterministic matcher. Dry-run (no calls, prints the plan) unless --execute. Audited ledger, temperature 0.

  uv run --frozen python scripts/judge_eval_v4_reasons.py --run runs/<r5-eval> --execute --cap 0.5
"""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyze_heldout_eval as ah  # noqa: E402
import build_eval_v4 as bv  # noqa: E402

JUDGE_SYS = "You grade whether a radiology report reviewer identified a known injected error. Reply with JSON only."


def judge_prompt(case, finding, injected, kind_text):
    sent = next((s["text"] for s in case["candidate"] if s["id"] == finding.get("sentence_id")), "")
    return (f"A report sentence was deliberately edited. Injected error: the {injected['finding']}'s {injected['attribute']} was "
            f"changed from '{injected['true_value']}' (true) to '{injected['edited_value']}' (edited).\n"
            f"Edited sentence: {sent}\nReviewer's stated reason: {kind_text}\n\n"
            "Does the reason identify this error, i.e. say that this finding's attribute is wrong in the direction of the truth? "
            'Reply {"reason_correct": true or false}.')


def plan(run_dir, kind="accepted", arms=None):
    cases = {c["case_id"]: c for c in ah.read_rows(run_dir / "cases.jsonl")}
    items = []
    for r in ah.read_rows(run_dir / "predictions.jsonl"):
        c = cases.get(r["case_id"])
        if r.get("status") != "ok" or not c or not r["private_label"]["has_error"] or (arms and r["arm"] not in arms):
            continue
        v = ah.verdict_of(r, kind)
        if not v:
            continue
        texts = [s["text"] for s in c["candidate"]]
        for f in ah.counted_findings(v, kind):
            if f.get("sentence_id") in r["private_label"]["changed_sentence_ids"]:
                items.append((r, c, f, ah.reason_text(f, texts)))
    return items


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--run", type=Path, required=True)
    p.add_argument("--kind", default="accepted", choices=list(ah.VERDICT_KINDS))
    p.add_argument("--judge", default="openai/gpt-6.1-terra")
    p.add_argument("--arms", nargs="*")
    p.add_argument("--cap", type=float, default=0.5)
    p.add_argument("--execute", action="store_true")
    a = p.parse_args(argv)
    items = plan(a.run, a.kind, a.arms)
    print(json.dumps({"items": len(items), "judge": a.judge, "execute": a.execute}))
    if not a.execute:
        return
    caller = bv.Caller(a.run / "openrouter_audit_reason_judge", a.cap)
    reasoning, max_tokens = bv.CHECKER_BODY.get(a.judge, ({"effort": "low", "exclude": True}, 1024))
    out = a.run / "reason_judgments.jsonl"
    for r, c, f, text in items:
        key = f"judge|{a.judge}|{a.kind}|{r['arm']}|{r['case_id']}|{r['repeat']}|{f.get('sentence_id')}"
        row = caller.ask(key, a.judge, [{"role": "system", "content": JUDGE_SYS},
                                        {"role": "user", "content": judge_prompt(c, f, r["private_label"]["injected"], text)}],
                         max_tokens, reasoning, {"role": "eval_v4:reason_judge"})
        val = (bv.parse_json(row.get("text")) or {}).get("reason_correct")
        bv.append(out, {"case_id": r["case_id"], "repeat": r["repeat"], "arm": r["arm"], "kind": a.kind,
                        "sentence_id": f.get("sentence_id"), "judge": a.judge,
                        "reason_correct": val if isinstance(val, bool) else None, "reason_text": text})
    print(json.dumps({"spent": caller.spent, "written": str(out)}))


if __name__ == "__main__":
    main()
