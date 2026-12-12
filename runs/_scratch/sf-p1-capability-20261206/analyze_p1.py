import json, sys, glob
from math import comb
sys.path.insert(0, "/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena/runs/_scratch/sf_lib")
from sfcommon import parse_json, ROOT
OUT = ROOT / "runs/_scratch/sf-p1-capability-20261206"


def pval(k, n):  # two-sided binomial vs 0.5
    if n == 0:
        return 1.0
    tail = sum(comb(n, i) for i in range(0, n + 1) if abs(i - n / 2) >= abs(k - n / 2)) / 2 ** n
    return min(1.0, tail)


lines = ["| model | task | n | acc true | p vs 0.5 | acc decoy (vs true label) | answer changed true->decoy | majority-answer rate (true) | blank answers | spend |",
         "|---|---|---|---|---|---|---|---|---|---|"]
summary = {}
for f in sorted(OUT.glob("rows-*.jsonl")):
    rows = [json.loads(l) for l in f.read_text().splitlines()]
    model = rows[0]["model"]
    spend = json.loads((OUT / f"audit-{model.replace('/', '__')}" / "budget.json").read_text())["accounted_cost_usd"]
    by = {}
    for r in rows:
        task, uid, cond = r["key"].split("|")
        a = (parse_json(r["text"]) or {}).get("answer")
        by.setdefault(task, {}).setdefault(cond, {})[uid] = (a, r["context"]["label"])
    for task, c in by.items():
        t = c.get("true", {}); d = c.get("decoy", {})
        n = len(t)
        if n < 4:
            continue
        acc = sum(a == l for a, l in t.values())
        both = [u for u in t if u in d]
        dacc = sum(d[u][0] == d[u][1] for u in both)
        changed = sum(d[u][0] != t[u][0] for u in both)
        answers = [a for a, _ in t.values()]
        maj = max(answers.count(x) for x in set(answers))
        blank = [a for a, _ in c.get("blank", {}).values()]
        summary[(model, task)] = dict(n=n, acc=acc / n, decoy_acc=dacc / max(1, len(both)), changed=changed / max(1, len(both)))
        lines.append(f"| {model} | {task} | {n} | {acc}/{n} ({acc/n:.0%}) | {pval(acc, n):.3f} | {dacc}/{len(both)} ({dacc/max(1,len(both)):.0%}) | {changed}/{len(both)} | {maj}/{n} | {blank} | ${spend:.3f} |")
print("\n".join(lines))
(OUT / "results.md").write_text("\n".join(lines) + "\n")
