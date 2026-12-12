"""P9: Gemini 3 Flash plain image (P1 rows) vs tool-augmented (this dir), same items, true vs decoy.
Also: how often the tool-augmented answer equals the tool's own answer shown in the prompt.
usage: python analyze_vlm.py -> vlm_results.md"""
import json
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
sys.path.insert(0, str(ROOT / "runs/_scratch/sf_lib"))
from sfcommon import parse_json  # noqa: E402

M = "google__gemini-3-flash-preview"
P1 = ROOT / "runs/_scratch/sf-p1-capability-20261206"
TA = json.loads((OUT / "tool_answers.json").read_text())
SHOWN_TOOL = {"cardiomegaly": "seg CTR>0.5 (lung-union width)", "eff_side": "XRV 'chex' lower-zone crops L vs R",
              "ptx": "XRV full 'chex' >0.5", "eff_side_lung": "XRV 'chex' whole-lung crops L vs R"}


def load(p):
    d = {}
    for l in p.read_text().splitlines():
        r = json.loads(l)
        k = r["key"].split("|")
        if len(k) == 3 and k[2] in ("true", "decoy"):
            d[(k[0], k[1], k[2])] = ((parse_json(r["text"]) or {}).get("answer"), r["context"]["label"])
    return d


plain, tool = load(P1 / f"rows-{M}.jsonl"), load(OUT / f"rows-{M}.jsonl")
lines = ["| task | arm | n | acc true | acc decoy (vs true label) | changed true->decoy | majority-answer rate | = shown tool answer (true / decoy) |",
         "|---|---|---|---|---|---|---|---|"]
for task in ("cardiomegaly", "eff_side", "eff_side_lung", "ptx"):
    base = "eff_side" if task == "eff_side_lung" else task
    uids = sorted({u for (t, u, c) in tool if t == task and (t, u, "decoy") in tool and (t, u, "true") in tool and (base, u, "true") in plain and (base, u, "decoy") in plain})
    ta = TA[f"{base}|{SHOWN_TOOL[task]}"]
    plain_t = {(task, u, c): plain[(base, u, c)] for u in uids for c in ("true", "decoy")}
    arms = (("image + seg tools (whole-hemithorax crops)", tool),) if task == "eff_side_lung" else (("plain image (P1)", plain_t), ("image + seg tools", tool))
    for arm, d in arms:
        t = [d[(task, u, "true")] for u in uids]
        dc = [d[(task, u, "decoy")] for u in uids]
        n = len(uids)
        acc = sum(a == l for a, l in t); dacc = sum(a == l for a, l in dc)
        ch = sum(x[0] != y[0] for x, y in zip(t, dc))
        ans = [a for a, _ in t]
        maj = max(ans.count(x) for x in set(ans))
        agree_t = sum(d[(task, u, "true")][0] == ta[u]["true"] for u in uids if u in ta)
        agree_d = sum(d[(task, u, "decoy")][0] == ta[u]["decoy"] for u in uids if u in ta)
        lines.append(f"| {task} | {arm} | {n} | {acc}/{n} | {dacc}/{n} | {ch}/{n} | {maj}/{n} | {agree_t}/{n} / {agree_d}/{n} |")
spend = json.loads((OUT / f"audit-{M}" / "budget.json").read_text())["accounted_cost_usd"]
lines.append(f"\nTool-augmented arm spend: ${spend:.3f} (audited, SegmentedAudit ledger in audit-{M}/). "
             f"Shown tool = {SHOWN_TOOL}.")
(OUT / "vlm_results.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
