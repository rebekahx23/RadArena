"""Pneumothorax device-shortcut check (P9b groups). usage: analyze_ptxs.py
"yes" rate on tagged pneumothorax (pos), normal no-pneumothorax (neg_norm) and device-tagged no-pneumothorax (neg_dev)."""
import json
import sys
from pathlib import Path

OUT = Path("/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena/runs/_scratch/sf-p11-open-vlm-bakeoff-20261206")
sys.path.insert(0, str(OUT))
from analyze import load_rows, norm  # noqa: E402

res = {}
for d in sorted(OUT.iterdir()):
    if not (d / "rows_ptxshort.jsonl").exists():
        continue
    rows, _ = load_rows(d / "rows_ptxshort.jsonl")
    g = {}
    for k, r in rows.items():
        if not k.startswith("ptxs|"):
            continue
        grp = k.split("|")[1]
        a = norm("ptx", r.get("text"))[0]
        g.setdefault(grp, []).append(a)
    res[d.name] = {grp: {"yes": sum(a == "yes" for a in v), "n": len(v), "unparsed": sum(a is None for a in v)}
                   for grp, v in g.items()}
(OUT / "ptxs_summary.json").write_text(json.dumps(res, indent=1))
for k, v in res.items():
    print(k, {grp: f"{x['yes']}/{x['n']} yes (unparsed {x['unparsed']})" for grp, x in v.items()})
