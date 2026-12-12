import json, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, "/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena/runs/_scratch/sf_lib")
from sfcommon import parse_json

d = Path(sys.argv[1])
out = []
for f in sorted(d.glob("rows-*.jsonl")):
    rows = [json.loads(l) for l in f.read_text().splitlines()]
    model = rows[0]["model"]
    spend = json.loads((d / f"audit-{model.replace('/', '__')}" / "budget.json").read_text())["accounted_cost_usd"]
    out.append(f"\n### {model} (spend ${spend:.3f})\n")
    out.append("| cond | correct (per question) | both orders correct (per case) | answers 'A' share | by family (both-correct/n) |")
    out.append("|---|---|---|---|---|")
    by = defaultdict(lambda: defaultdict(dict))
    for r in rows:
        cond, cid, order = r["key"].split("|")
        a = (parse_json(r["text"]) or {}).get("answer")
        by[cond][cid][order] = (a, a == ("A" if order == "orig_A" else "B"))
    for cond in ["text", "true", "decoy", "blank"]:
        if cond not in by:
            continue
        m = by[cond]
        q = [v for c in m.values() for v in c.values()]
        corr = sum(x[1] for x in q)
        both = {cid: all(x[1] for x in c.values()) and len(c) == 2 for cid, c in m.items()}
        fam = defaultdict(lambda: [0, 0])
        for cid, b in both.items():
            k = cid.split("-", 1)[1]; fam[k][0] += b; fam[k][1] += 1
        ashare = sum(x[0] == "A" for x in q)
        out.append(f"| {cond} | {corr}/{len(q)} | {sum(both.values())}/{len(both)} | {ashare}/{len(q)} | " + ", ".join(f"{k} {v[0]}/{v[1]}" for k, v in sorted(fam.items())) + " |")
print("\n".join(out))
(d / "results.md").write_text("\n".join(out) + "\n")
