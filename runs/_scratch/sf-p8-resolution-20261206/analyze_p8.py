"""P8 analysis: per (model, variant, task): acc true, acc decoy (vs true label), changed true->decoy, majority-answer
rate (true), prompt tokens/call, cost/case (true call). Baseline v0 = P1 rows (<=1024 JPEG, same question)."""
import json, sys
from math import comb
from pathlib import Path
sys.path.insert(0, "/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena/runs/_scratch/sf_lib")
from sfcommon import parse_json, ROOT

OUT = ROOT / "runs/_scratch/sf-p8-resolution-20261206"
P1 = ROOT / "runs/_scratch/sf-p1-capability-20261206"


def pval(k, n):
    if n == 0:
        return 1.0
    return min(1.0, sum(comb(n, i) for i in range(n + 1) if abs(i - n / 2) >= abs(k - n / 2)) / 2 ** n)


def usage(audit_dir):
    u = {}
    for f in sorted(Path(audit_dir).glob("segment-*/calls.jsonl")):
        for line in f.read_text().splitlines():
            r = json.loads(line)
            if r.get("event") == "end" and r.get("history"):
                h = r["history"][-1]
                u[r["context"]["key"]] = (h["usage"].get("prompt_tokens") or 0, h["usage"].get("completion_tokens") or 0,
                                          r.get("accounted_cost_usd") or 0.0)
    return u


def table(sources):
    lines = ["| model | variant | task | n | acc true | p vs 0.5 | acc decoy (vs true label) | changed true->decoy | majority-answer rate | prompt tok/call | cost/case (true+decoy) | spend |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for model, variant, rows_path, audit_dir, keyfn in sources:
        if not rows_path.exists():
            continue
        rows = [json.loads(l) for l in rows_path.read_text().splitlines()]
        u = usage(audit_dir)
        by = {}
        for r in rows:
            parsed = keyfn(r["key"])
            if not parsed:
                continue
            task, uid, cond = parsed
            if task not in ("ptx", "eff_side"):
                continue
            a = (parse_json(r["text"]) or {}).get("answer")
            by.setdefault(task, {}).setdefault(cond, {})[uid] = (a, r["context"]["label"], u.get(r["key"]))
        spend = json.loads((Path(audit_dir) / "budget.json").read_text())["accounted_cost_usd"]
        for task in ("ptx", "eff_side"):
            c = by.get(task)
            if not c:
                continue
            t, d = c.get("true", {}), c.get("decoy", {})
            n = len(t)
            acc = sum(a == l for a, l, _ in t.values())
            both = [x for x in t if x in d]
            dacc = sum(d[x][0] == d[x][1] for x in both)
            ch = sum(d[x][0] != t[x][0] for x in both)
            ans = [a for a, _, _ in t.values()]
            maj = max(ans.count(x) for x in set(ans))
            us = [v[2] for v in list(t.values()) + list(d.values()) if v[2]]
            ptok = sum(x[0] for x in us) / max(1, len(us))
            cost = sum(x[2] for x in us) / max(1, len(us)) * 2
            lines.append(f"| {model.split('/')[-1]} | {variant} | {task} | {n} | {acc}/{n} | {pval(acc, n):.3f} | {dacc}/{len(both)} | "
                         f"{ch}/{len(both)} | {maj}/{n} | {ptok:.0f} | ${cost:.4f} | ${spend:.3f} |")
    return "\n".join(lines)


def p1key(k):
    task, uid, cond = k.split("|")
    return (task, uid, cond) if cond in ("true", "decoy") else None


def p8key(k):
    v, task, uid, cond = k.split("|")
    return task, uid, cond


src = []
for model in ("google/gemini-3-flash-preview", "google/gemini-3.5-flash"):
    safe = model.replace("/", "__")
    src.append((model, "v0_p1_jpeg1024", P1 / f"rows-{safe}.jsonl", P1 / f"audit-{safe}", p1key))
    for v in ("v1_native_orig", "v1r_repeat", "v2_crops", "v3_crops_clahe", "v4_tiles"):
        src.append((model, v, OUT / v / f"rows-{safe}.jsonl", OUT / v / f"audit-{safe}", p8key))
txt = table(src)
print(txt)
(OUT / "results.md").write_text(txt + "\n")
