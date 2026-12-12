"""P9b analysis: pneumothorax AUCs for resnet50-res512-all vs DenseNet all/chex; tube shortcut check; P1 set true vs decoy.
usage: python analyze_ptx_resnet.py -> ptx_resnet_results.md"""
import json
from pathlib import Path
OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
rows = [json.loads(l) for l in (OUT / "ptx_resnet_rows.jsonl").read_text().splitlines()]
P1I = json.loads((OUT / "ptx_resnet_p1imgs.json").read_text())
p1 = json.loads((ROOT / "runs/_scratch/sf-p1-capability-20261206/sets.json").read_text())["ptx"]
M = ["resnet50-res512-all", "densenet-all", "densenet-chex"]
def auc(pos, neg):
    return sum((p > n) + 0.5 * (p == n) for p in pos for n in neg) / (len(pos) * len(neg)) if pos and neg else float("nan")
def g(f):
    return [r for r in rows if f(r)]
pos = g(lambda r: r["group"] == "pos"); nn = g(lambda r: r["group"] == "neg_norm"); nd = g(lambda r: r["group"] == "neg_dev")
pos_clean = [r for r in pos if not r["text_negated_ptx"]]
small = [r for r in pos_clean if r["size"] == "small"]; big = [r for r in pos_clean if r["size"] in ("moderate", "large")]
ndt = [r for r in nd if r["chest_tube_text"]]
L = [f"Sets (non-test, frontal): pos = {len(pos)} IU studies tagged Pneumothorax/Hydropneumothorax ({len(pos)-len(pos_clean)} whose report text negates it; "
     f"{len(pos_clean)} clean: {len(small)} small, {len(big)} moderate/large, rest unstated); neg_norm = {len(nn)} normal 'no pneumothorax'; "
     f"neg_dev = {len(nd)} device-tagged studies without pneumothorax ({len(ndt)} with chest tube/drain in the text).", "",
     "| comparison | n pos / n neg | " + " | ".join(f"AUC {m}" for m in M) + " |", "|---|---|" + "---|" * len(M)]
comps = [("all pos vs normal neg", pos, nn), ("clean pos vs normal neg", pos_clean, nn), ("small pos vs normal neg", small, nn),
         ("moderate/large pos vs normal neg", big, nn), ("clean pos vs device neg (shortcut check)", pos_clean, nd),
         ("device neg vs normal neg (should be 0.5 if no device shortcut)", nd, nn),
         ("chest-tube neg vs normal neg", ndt, nn)]
for name, a, b in comps:
    L.append(f"| {name} | {len(a)} / {len(b)} | " + " | ".join(f"{auc([r['probs'][m] for r in a], [r['probs'][m] for r in b]):.2f}" for m in M) + " |")
L += ["", "Mean predicted P(pneumothorax) by group:", "", "| group | n | " + " | ".join(M) + " |", "|---|---|" + "---|" * len(M)]
for name, a in (("pos clean", pos_clean), ("pos with device tag", [r for r in pos_clean if r["device_mesh"]]),
                ("pos without device tag", [r for r in pos_clean if not r["device_mesh"]]), ("neg normal", nn), ("neg device", nd), ("neg chest tube", ndt)):
    L.append(f"| {name} | {len(a)} | " + " | ".join(f"{sum(r['probs'][m] for r in a)/max(1,len(a)):.3f}" for m in M) + " |")
# P1 set true vs decoy, threshold 0.5
L += ["", "P1 pneumothorax set (true vs opposite-label decoy, threshold 0.5 = XRV calibrated operating point):", "",
      "| model | n | acc true | acc decoy (vs true label) | changed | majority-answer rate | AUC true |", "|---|---|---|---|---|---|---|"]
for m in M:
    t = [(("yes" if P1I[x["frontal"]][m] > 0.5 else "no"), ("yes" if P1I[x["decoy_frontal"]][m] > 0.5 else "no"), x["label"], P1I[x["frontal"]][m]) for x in p1]
    n = len(t); ans = [a for a, *_ in t]
    L.append(f"| {m} | {n} | {sum(a == l for a, _, l, _ in t)}/{n} | {sum(d == l for _, d, l, _ in t)}/{n} | {sum(a != d for a, d, *_ in t)}/{n} | "
             f"{max(ans.count(v) for v in set(ans))}/{n} | {auc([s for *_, l, s in t if l == 'yes'], [s for *_, l, s in t if l == 'no']):.2f} |")
L.append("\nCaveats: n is small (AUC on ~20 positives has a 95% CI of roughly +/-0.1 or wider); resnet50-res512-all and densenet 'all' were trained "
         "on data including OpenI (= IU X-ray, these images), so their numbers are leakage-inflated upper bounds; 'chex' has no OpenI. Labels are report-derived.")
neg_list = [r["uid"] for r in pos if r["text_negated_ptx"]]
L.append(f"Text-negated tagged positives (excluded from 'clean'): {neg_list}")
(OUT / "ptx_resnet_results.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
# paired true-vs-decoy order: for each P1 item, is the label-consistent image scored higher? (threshold-free decoy test)
L += ["", "Threshold-free decoy test on P1 set: share of items where the true image's score is on the label side of its decoy's "
      "(positive item: true > decoy; negative item: true < decoy). 0.5 = no image signal.", ""]
for m in M:
    k = sum((P1I[x["frontal"]][m] > P1I[x["decoy_frontal"]][m]) == (x["label"] == "yes") for x in p1)
    L.append(f"- {m}: {k}/{len(p1)}")
(OUT / "ptx_resnet_results.md").write_text("\n".join(L) + "\n")
print("\n".join(L[-4:]))
