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
    p6 = defaultdict(dict); p7 = defaultdict(dict); lab = {}
    for r in rows:
        k = r["key"].split("|"); j = parse_json(r["text"]) or {}
        if k[0] == "p6":
            p6[(k[1], k[2])][k[3]] = j.get("effusion_probability"); lab[k[2]] = r["context"]["label"]
        else:
            p7[k[1]][k[2]] = j.get("answer"); lab[k[2]] = r["context"]["label"]
    if p6:
        out.append("P6 hemithorax crops (side = half with higher effusion probability; image-left half = patient right; ties = no call)\n")
        out.append("| cond | correct side | wrong side | tie/invalid | n |"); out.append("|---|---|---|---|---|")
        for cond in ["true", "decoy", "blank"]:
            items = [(u, h) for (c, u), h in p6.items() if c == cond]
            cor = wr = tie = 0
            for u, h in items:
                a, b = h.get("half_imgleft"), h.get("half_imgright")
                if not isinstance(a, (int, float)) or not isinstance(b, (int, float)) or a == b:
                    tie += 1; continue
                side = "right" if a > b else "left"
                cor += side == lab[u]; wr += side != lab[u]
            if items:
                out.append(f"| {cond} | {cor} | {wr} | {tie} | {len(items)} |")
        # per-half detection: effusion half vs clear half
        hits = [(h.get("half_imgleft") if lab[u] == "right" else h.get("half_imgright"),
                 h.get("half_imgright") if lab[u] == "right" else h.get("half_imgleft")) for (c, u), h in p6.items() if c == "true"]
        ok = [(a, b) for a, b in hits if isinstance(a, (int, float)) and isinstance(b, (int, float))]
        out.append(f"\nTrue images: effusion half prob>=50 in {sum(a >= 50 for a, _ in ok)}/{len(ok)}; clear half prob>=50 in {sum(b >= 50 for _, b in ok)}/{len(ok)}\n")
    if p7:
        out.append("P7 mirror flip (flip-consistent = answer reverses when the image is mirrored)\n")
        out.append("| pair | acc unflipped | acc flipped (vs mirrored label) | flip-consistent | n |"); out.append("|---|---|---|---|---|")
        opp = {"left": "right", "right": "left"}
        for a, b in [("orig", "flip"), ("masked", "flip_masked")]:
            us = [u for u in p7[a] if u in p7[b]]
            acc_a = sum(p7[a][u] == lab[u] for u in us)
            acc_b = sum(p7[b][u] == opp[lab[u]] for u in us)
            cons = sum(p7[a][u] in opp and p7[b][u] == opp[p7[a][u]] for u in us)
            out.append(f"| {a} vs {b} | {acc_a}/{len(us)} | {acc_b}/{len(us)} | {cons}/{len(us)} | {len(us)} |")
print("\n".join(out))
(d / "results.md").write_text("\n".join(out) + "\n")
