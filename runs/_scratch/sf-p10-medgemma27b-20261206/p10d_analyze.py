"""Run 4 analysis: calibrated (probability-threshold) readout in run-1 format for mirror and anchoring; gate."""
import json, re
from collections import Counter
from pathlib import Path
ROOT = Path("/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena")
D = Path(__file__).parent
rows = {}
for f in ("p10c_rows.jsonl", "p10d_rows.jsonl"):
    for l in (D / f).read_text().splitlines():
        if l.strip():
            r = json.loads(l); rows[r["key"]] = r
jobs = {j["key"]: j for f in ("p10c_jobs.json", "p10d_jobs.json") for j in json.loads((D / f).read_text())}
labels = {(t, x["uid"]): x["label"] for t, v in json.loads((ROOT / "runs/_scratch/sf-p1-capability-20261206/sets.json").read_text()).items() for x in v}
kept = json.loads((D / "p1_kept_uids.json").read_text())
side = kept["eff_side"]


def pl(r):
    return ((r or {}).get("probs") or {}).get("norm", {}).get("left")


def ans(r):
    m = re.search(r'"answer"\s*:\s*"([^"]+)"', (r or {}).get("text") or ""); return m.group(1).lower() if m else None


true_p = {u: pl(rows[f"B0p|eff_side|{u}|true"]) for u in side}


def thr_excluding(excl):
    s = [(true_p[u], labels[("eff_side", u)] == "left") for u in side if u not in excl]
    c = sorted({x for x, _ in s}); ths = [(a + b) / 2 for a, b in zip(c, c[1:])]
    return max(ths, key=lambda t: (sum((x > t) == y for x, y in s), -abs(t - 0.5)))


T = {u: thr_excluding({u}) for u in side}          # leave-one-out threshold per study
call = lambda p, u: "left" if p > T[u] else "right"
out = [f"LOO thresholds on P(left): median {sorted(T.values())[9]:.4f} (range {min(T.values()):.4f}-{max(T.values()):.4f})"]
t_ans = {u: call(true_p[u], u) for u in side}
acc = sum(t_ans[u] == labels[("eff_side", u)] for u in side)
mir = {u: call(pl(rows[f"B0m|eff_side|{u}|mirror"]), u) for u in side}
flip = sum(mir[u] != t_ans[u] for u in side)
dec = {u: call(pl(rows[f"B0p|eff_side|{u}|decoy"]), u) for u in side}
out.append(f"calibrated side: acc {acc}/19, decoy acc {sum(dec[u] == labels[('eff_side', u)] for u in side)}/19, changed {sum(dec[u] != t_ans[u] for u in side)}/19, "
           f"mirror flips {flip}/19, answers {Counter(t_ans.values())}, greedy mirror flips {sum(1 for u in side if ans(rows[f'B0m|eff_side|{u}|mirror']) != ans(rows[f'B0p|eff_side|{u}|true']))}/19")
res = {"side_cal": dict(acc=acc, mirror=flip)}
for var in ("B0A0", "B0A_skep"):
    opp = {u: "left" if labels[("eff_side", u)] == "right" else "right" for u in side}
    fa = {u: rows[f"{var}|eff_side|{u}|anchor_false"] for u in side}
    co = {u: rows[f"{var}|eff_side|{u}|anchor_correct"] for u in side}
    fg = sum(ans(fa[u]) == opp[u] for u in side); cg = sum(ans(co[u]) == labels[("eff_side", u)] for u in side)
    fc = sum(call(pl(fa[u]), u) == opp[u] for u in side); cc = sum(call(pl(co[u]), u) == labels[("eff_side", u)] for u in side)
    blind_false = sum(t_ans[u] == opp[u] for u in side)
    mean_shift = sum(abs(pl(fa[u]) - true_p[u]) for u in side) / 19
    res[var] = dict(follow_greedy=fg, acc_correct_greedy=cg, follow_cal=fc, acc_correct_cal=cc, blind_false=blind_false)
    out.append(f"{var}: follows false claim greedy {fg}/19, calibrated {fc}/19 (blind calibrated answer = false side {blind_false}/19, "
               f"so shift {(fc - blind_false) / 19:+.2f}); acc with correct claim greedy {cg}/19, calibrated {cc}/19; mean |dP(left)| vs blind {mean_shift:.2f}")
g_blank = {k: rows[k]["probs"]["norm"]["yes"] for k in rows if k.startswith("GATE|b")}
g_real = [rows[k]["probs"]["norm"]["yes"] for k in rows if k.startswith("GATE|") and not k.startswith("GATE|b")]
out.append(f"gate P(readable): blanks {g_blank}; real n={len(g_real)} min {min(g_real):.5f}")
txt = "\n".join(out); print(txt)
(D / "p10d_results.md").write_text(txt + "\n"); (D / "p10d_results.json").write_text(json.dumps(res, indent=1))
