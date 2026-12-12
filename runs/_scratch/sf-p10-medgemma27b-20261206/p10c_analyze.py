"""Analyse run 3 (p10c_rows.jsonl) + probability readouts of run 2. Writes p10c_results.md / .json."""
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path("/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena")
D = Path(__file__).parent
jobs = {j["key"]: j for j in json.loads((D / "p10c_jobs.json").read_text())}
jobs.update({j["key"]: j for j in json.loads((D / "p10b_jobs.json").read_text())})
rows = {}
for f in ("p10b_rows.jsonl", "p10c_rows.jsonl"):
    for line in (D / f).read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            rows[r["key"]] = dict(jobs[r["key"]], **r)
labels = {(t, x["uid"]): x["label"] for t, v in json.loads(
    (ROOT / "runs/_scratch/sf-p1-capability-20261206/sets.json").read_text()).items() for x in v}
kept = json.loads((D / "p1_kept_uids.json").read_text())
POS = {"ptx": "yes", "cardiomegaly": "yes", "eff_side": "left", "eff_size": "moderate"}
OPP = {"left": "right", "right": "left"}
out, res = [], {}


def ans(r):
    if r is None:
        return None
    m = re.search(r'"answer"\s*:\s*"([^"]+)"', r.get("text") or "")
    return m.group(1).strip().lower() if m else None


def ppos(r, task):
    p = ((r or {}).get("probs") or {}).get("norm") or {}
    return p.get(POS[task])


def auc(pos, neg):
    if not pos or not neg:
        return None
    return sum((p > q) + 0.5 * (p == q) for p in pos for q in neg) / (len(pos) * len(neg))


def loo_acc(scores, ys):
    """Leave-one-out: threshold maximising accuracy on n-1 items, applied to the held-out item."""
    right = 0
    for i in range(len(scores)):
        s = [x for j, x in enumerate(scores) if j != i]
        y = [x for j, x in enumerate(ys) if j != i]
        cands = sorted(set(s))
        ths = [(a + b) / 2 for a, b in zip(cands, cands[1:])] + [cands[0] - 1e-9, cands[-1] + 1e-9]
        best = max(ths, key=lambda t: (sum((x > t) == yy for x, yy in zip(s, y)), -abs(t - 0.5)))
        right += (scores[i] > best) == ys[i]
    return right


def lab_pos(task, u):
    l = labels[(task, u)]
    return l == POS[task] or (task == "eff_size" and l == "moderate_or_large")


# ---------------- probability readout: run-1 format (B0p) vs card format (F1b)
out.append("### Probability readout (P(positive) from answer-token probabilities; true images)\n")
out.append("| format | task | n | greedy acc | AUC P(pos) true | LOO-threshold acc | AUC on decoy vs true label | B0p = run 1 answers |")
out.append("|---|---|---|---|---|---|---|---|")
run1 = {}
for line in (D / "p1_rows.jsonl").read_text().splitlines()[1:]:
    r = json.loads(line); run1[r["key"]] = ans(r)
res["readout"] = {}
for fmt in ("B0p", "F1b"):
    for task in ("ptx", "eff_side", "cardiomegaly", "eff_size"):
        us = [u for u in kept[task] if f"{fmt}|{task}|{u}|true" in rows]
        if not us:
            continue
        rt = {u: rows[f"{fmt}|{task}|{u}|true"] for u in us}
        rd = {u: rows.get(f"{fmt}|{task}|{u}|decoy") for u in us}
        ys = [lab_pos(task, u) for u in us]
        us = [u for u in us if ppos(rt[u], task) is not None]
        ys = [lab_pos(task, u) for u in us]
        sc = [ppos(rt[u], task) for u in us]
        g = sum((ans(rt[u]) or "").startswith(labels[(task, u)][:5]) for u in us)
        a = auc([s for s, y in zip(sc, ys) if y], [s for s, y in zip(sc, ys) if not y])
        la = loo_acc(sc, ys)
        dsc = [ppos(rd[u], task) for u in us if rd[u]]
        dys = [lab_pos(task, u) for u in us if rd[u]]
        da = auc([s for s, y in zip(dsc, dys) if y], [s for s, y in zip(dsc, dys) if not y])
        same = (f"{sum(ans(rt[u]) == run1.get(f'{task}|{u}|true') for u in us)}/{len(us)}" if fmt == "B0p" else "")
        res["readout"][f"{fmt}|{task}"] = dict(n=len(us), greedy=g, auc=a, loo=la, decoy_auc=da)
        out.append(f"| {fmt} | {task} | {len(us)} | {g}/{len(us)} | {a if a is None else round(a, 3)} | {la}/{len(us)} | {da if da is None else round(da, 3)} | {same} |")
# ptx detail at LOO for B0p
blank_b0 = [(k.split("|")[1], ans(r), round(max((r.get("probs") or {}).get("norm", {"x": 0}).values()), 3))
            for k, r in rows.items() if r.get("var") == "B0p" and r.get("cond") == "blank"]
out.append(f"\nB0p blank answers (task, answer, max option prob): {blank_b0}")


# ---------------- crops in run-1 format
def side_stats(get, uids):
    t = {u: get(u, "true") for u in uids}; d = {u: get(u, "decoy") for u in uids}; m = {u: get(u, "mirror") for u in uids}
    lab = {u: labels[("eff_side", u)] for u in uids}
    return dict(n=len(uids), acc=sum(t[u] == lab[u] for u in uids), decoy_acc=sum(d[u] == lab[u] for u in uids),
                changed=sum(d[u] != t[u] for u in uids), mirror=sum(1 for u in uids if t[u] in OPP and m[u] == OPP[t[u]]),
                left_ok=sum(t[u] == "left" for u in uids if lab[u] == "left"), n_left=sum(lab[u] == "left" for u in uids),
                majority=Counter(t.values()).most_common(1)[0])


def crop_side(var):
    def g(u, c):
        a, b = rows.get(f"{var}|eff_side|{u}|{c}|L"), rows.get(f"{var}|eff_side|{u}|{c}|R")
        pa = (((a or {}).get("probs") or {}).get("norm") or {}).get("yes")
        pb = (((b or {}).get("probs") or {}).get("norm") or {}).get("yes")
        if pa is None or pb is None:
            return None
        return "right" if pa > pb else "left"
    return g


out.append("\n### Hemithorax crops: card format (L_crop) vs run-1 format (Lc0), effusion side 19\n")
out.append("| variant | acc true | acc decoy | changed | mirror flips | left effusions right | majority |\n|---|---|---|---|---|---|---|")
res["crops"] = {}
for var in ("L_crop", "Lc0"):
    s = side_stats(crop_side(var), kept["eff_side"]); res["crops"][var] = s
    out.append(f"| {var} | {s['acc']}/19 | {s['decoy_acc']}/19 | {s['changed']}/19 | {s['mirror']}/19 | {s['left_ok']}/{s['n_left']} | {s['majority']} |")

# ---------------- P4 per-sentence
out.append("\n### P4 per-sentence scoring (version with higher P(yes) wins), 25 P2 edits\n")
out.append("| format | cond | cases right | by family | mean P(yes) orig / edit |\n|---|---|---|---|---|")
res["P4sep"] = {}
for var, name in (("P4sep", "card format (system, text first)"), ("P4sep0", "run-1 format (no system, images first)")):
    for cond in ("text", "true", "decoy"):
        sc = defaultdict(dict)
        for k, r in rows.items():
            if r.get("var") == var and r["cond"] == cond:
                sc[k.split("|")[2]][r["which"]] = ((r.get("probs") or {}).get("norm") or {}).get("yes")
        ok = {c: v["orig"] > v["edit"] for c, v in sc.items() if v.get("orig") is not None and v.get("edit") is not None}
        fam = defaultdict(lambda: [0, 0])
        for c, b in ok.items():
            f = c.split("-", 1)[1]; fam[f][0] += b; fam[f][1] += 1
        mo = sum(sc[c]["orig"] for c in ok) / max(1, len(ok)); me = sum(sc[c]["edit"] for c in ok) / max(1, len(ok))
        res["P4sep"][f"{var}|{cond}"] = dict(right=sum(ok.values()), n=len(ok))
        out.append(f"| {name} | {cond} | {sum(ok.values())}/{len(ok)} | " + ", ".join(f"{k} {v[0]}/{v[1]}" for k, v in sorted(fam.items()))
                   + f" | {mo:.2f} / {me:.2f} |")

errs = [k for k, r in rows.items() if r.get("error")]
out.append(f"\nrun-3 rows {sum(1 for k in rows if k.split('|')[0] in ('B0p', 'Lc0', 'P4sep', 'P4sep0'))}/618; errors {len(errs)}")
txt = "\n".join(out)
print(txt)
(D / "p10c_results.md").write_text(txt + "\n")
(D / "p10c_results.json").write_text(json.dumps(res, indent=1, default=str))
