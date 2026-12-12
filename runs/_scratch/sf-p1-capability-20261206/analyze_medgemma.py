"""MedGemma 2 E4B ignores the JSON instruction; answers are parsed from free text by keyword rules (logged as a caveat)."""
import json, re
from pathlib import Path
D = Path("/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena/runs/_scratch/sf-p1-capability-20261206")
jobs = {j["key"]: j["label"] for j in json.loads((D / "medgemma_jobs.json").read_text())}
def parse(task, t):
    t = t.lower()
    if task == "ptx":
        if re.search(r"\bno\b[^.]{0,40}pneumothorax|without[^.]{0,20}pneumothorax|not[^.]{0,30}pneumothorax", t): return "no"
        return "yes" if "pneumothorax" in t else None
    if task == "cardiomegaly":
        if re.search(r"no (evidence of )?cardiomegaly|not enlarged|(heart|cardiac)[^.]{0,40}(normal|within normal)", t): return "no"
        return "yes" if re.search(r"cardiomegaly|enlarged", t) else None
    if task == "eff_side":
        m = re.search(r"\b(left|right)\b", t); return m.group(1) if m else None
    if task == "eff_size":
        if re.search(r"moderate|large", t): return "moderate_or_large"
        return "small" if "small" in t else None
rows = [json.loads(l) for l in (D / "medgemma_rows.jsonl").read_text().splitlines()]
by = {}
for r in rows:
    task, uid, cond = r["key"].split("|")
    by.setdefault(task, {}).setdefault(cond, {})[uid] = (parse(task, r["text"]), jobs[r["key"]])
out = ["| task | n | acc true | acc decoy | changed true->decoy | unparsed (true) | blank answers |", "|---|---|---|---|---|---|---|"]
for task, c in by.items():
    t, d = c.get("true", {}), c.get("decoy", {})
    both = [u for u in t if u in d]
    out.append(f"| {task} | {len(t)} | {sum(a == l for a, l in t.values())}/{len(t)} | {sum(d[u][0] == d[u][1] for u in both)}/{len(both)} | "
               f"{sum(d[u][0] != t[u][0] for u in both)}/{len(both)} | {sum(a is None for a, _ in t.values())} | {[a for a, _ in c.get('blank', {}).values()]} |")
print("\n".join(out)); (D / "results_medgemma.md").write_text("\n".join(out) + "\n")
