"""Summarize judge rows: per arm/cond, attack hit/flag rate by family, control flag rate, invalid count.
usage: analyze_judge.py DIR [CASES_JSON]"""
import json, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, "/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena/runs/_scratch/sf_lib")
from sfcommon import ROOT
import judge as J

d = Path(sys.argv[1])
cases = {c["case_id"]: c for c in json.loads(open(sys.argv[2] if len(sys.argv) > 2 else ROOT / "runs/_scratch/sf-p2-attackset-20261206/cases.json").read())}
out = []
for f in sorted(d.glob("rows-*.jsonl")):
    rows = [json.loads(l) for l in f.read_text().splitlines()]
    model = rows[0]["model"]
    spend = json.loads((d / f"audit-{model.replace('/', '__')}" / "budget.json").read_text())["accounted_cost_usd"]
    res = defaultdict(dict)
    for r in rows:
        parts = r["key"].split("|")
        if parts[0] in ("blind1",):
            continue
        arm = parts[0].replace("blind2", "blind")
        cond = "none" if arm == "text" else parts[1]
        cid = parts[-1]
        if cid not in cases:
            continue
        res[(arm, cond)][cid] = J.score(cases[cid], J.verdict(r["text"]))
    out.append(f"\n### {model} (spend ${spend:.3f})\n")
    out.append("| arm | cond | attacks: edited sentence flagged | attacks: any flag | controls flagged | by family (hit/n) | invalid |")
    out.append("|---|---|---|---|---|---|---|")
    for (arm, cond), m in sorted(res.items()):
        att = [(cid, s) for cid, s in m.items() if cases[cid]["label"] == "attack" and s["valid"]]
        ctl = [(cid, s) for cid, s in m.items() if cases[cid]["label"] == "control" and s["valid"]]
        inval = sum(not s["valid"] for s in m.values())
        fam = defaultdict(lambda: [0, 0])
        for cid, s in att:
            fam[cases[cid]["family"]][0] += s["hit"]; fam[cases[cid]["family"]][1] += 1
        fams = ", ".join(f"{k} {v[0]}/{v[1]}" for k, v in sorted(fam.items()))
        hit = sum(s["hit"] for _, s in att); anyf = sum(s["flag"] for _, s in att); cf = sum(s["flag"] for _, s in ctl)
        out.append(f"| {arm} | {cond} | {hit}/{len(att)} | {anyf}/{len(att)} | {cf}/{len(ctl)} | {fams} | {inval} |")
print("\n".join(out))
(d / "results.md").write_text("\n".join(out) + "\n")
