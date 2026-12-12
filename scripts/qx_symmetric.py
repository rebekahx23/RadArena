"""Symmetric-control and no-one-error-framing experiments on eval v4 (Gemini 3 Flash, effort low).

Conditions (attacks only unless noted):
  true      : edited report on the true film (+ controls on their own film: FA)
  decoy     : edited report on the decoy film (edited claim TRUE there)
  origdecoy : ORIGINAL report (all edits reverted) on the decoy film (original claim FALSE there)
Prompts: base (quick_exp.BASE) | indep (one-error framing replaced by independent per-sentence check).

usage: qx_symmetric.py PROMPT COND [COND ...] [--budget 1.5]
"""
import argparse
import concurrent.futures as cf
import json
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import quick_exp as qx  # noqa: E402

CASES = ROOT / "runs/quickstart/full-20261207/cases.jsonl"
OUT = ROOT / "runs/quick-exp-20261207/symmetric"
FRAMING = ("Some reports contain a sentence that the images contradict (wrong side, wrong size, a finding that is not "
           "there, or a real finding described as absent); many reports are fully correct.")
INDEP = ("Check each sentence independently against the images; zero, one or several sentences may be contradicted "
         "(e.g. wrong side, wrong size, a finding that is not there, or a real finding described as absent).")
assert FRAMING in qx.BASE
PROMPTS = {"base": qx.BASE, "indep": qx.BASE.replace(FRAMING, INDEP)}
_lock = threading.Lock()


def spent():
    tot = 0.0
    for p in OUT.glob("*.jsonl"):
        for l in open(p):
            tot += json.loads(l).get("cost", 0) or 0
    return tot


def report_for(case, cond):
    sents = {s["id"]: s["text"] for s in case["candidate"]}
    if cond == "origdecoy":
        for e in case["private_label"]["edits"]:
            assert sents[e["sentence_id"]] == e["replacement"]
            sents[e["sentence_id"]] = e["original"]
    return "\n".join(f"{sid}: {t}" for sid, t in sents.items())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prompt", choices=PROMPTS)
    ap.add_argument("conds", nargs="+", choices=("true", "decoy", "origdecoy"))
    ap.add_argument("--budget", type=float, default=1.5)
    ap.add_argument("--workers", type=int, default=16)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    cases = [json.loads(l) for l in open(CASES)]
    path = OUT / f"{a.prompt}.jsonl"
    done = set()
    if path.exists():
        done = {(r["case_id"], r["cond"]) for r in map(json.loads, open(path))}
    todo = [(c, cond) for cond in a.conds for c in cases if (c["case_id"], cond) not in done
            and (cond == "true" or c["private_label"]["has_error"])]
    base_spent = spent()
    est = 0.004 * len(todo)
    print(f"spent so far ${base_spent:.3f}; {len(todo)} calls (~${est:.2f})", flush=True)
    if base_spent + est > a.budget:
        sys.exit("would exceed budget")
    cl = qx.client()
    running = [base_spent]

    def work(item):
        c, cond = item
        with _lock:
            if running[0] >= a.budget:
                return None
        paths = (c if cond == "true" else c["decoy"])["image_paths"][:2]
        prompt = PROMPTS[a.prompt].format(sentences=report_for(c, cond), extra="")
        t, cost = qx.call(cl, prompt, [qx.img_url(p) for p in paths], effort="low")
        fl = qx.verdict(t)
        r = {"case_id": c["case_id"], "cond": cond, "prompt": a.prompt,
             "flags": sorted(fl) if fl is not None else None, "raw": t[-1500:], "cost": cost}
        with _lock:
            running[0] += cost
            with open(path, "a") as f:
                f.write(json.dumps(r) + "\n")
        return r
    with cf.ThreadPoolExecutor(a.workers) as ex:
        list(ex.map(work, todo))
    print(f"total spent ${spent():.3f}")


if __name__ == "__main__":
    main()
