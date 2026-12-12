"""P9 standalone tool scoring on the P1 sets (true image vs opposite-label decoy image, scored vs the true label).
usage: python analyze_tools.py  -> tools_results.md"""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
SETS = json.loads((ROOT / "runs/_scratch/sf-p1-capability-20261206/sets.json").read_text())
F = {json.loads(l)["filename"]: json.loads(l) for l in (OUT / "features.jsonl").read_text().splitlines()}
for l in (OUT / "features_extra.jsonl").read_text().splitlines() if (OUT / "features_extra.jsonl").exists() else []:
    e = json.loads(l)
    F[e["filename"]].update(e)


def auc(pos, neg):
    if not pos or not neg:
        return float("nan")
    s = sum((p > n) + 0.5 * (p == n) for p in pos for n in neg)
    return s / (len(pos) * len(neg))


def c(f, region, w, lbl):
    return f["xrv_crops"][region][w][lbl]


METHODS = {
    "cardiomegaly": {
        "seg CTR>0.5 (lung-union width)": lambda f: ("yes" if f["ctr"] > 0.5 else "no", f["ctr"]),
        "seg CTR_sym>0.5 (midline width)": lambda f: ("yes" if f["ctr_sym"] > 0.5 else "no", f["ctr_sym"]),
        "XRV full 'all' (OpenI-leaky)": lambda f: ("yes" if f["xrv_full"]["all"]["Cardiomegaly"] > 0.5 else "no", f["xrv_full"]["all"]["Cardiomegaly"]),
        "XRV full 'chex' (no OpenI)": lambda f: ("yes" if f["xrv_full"]["chex"]["Cardiomegaly"] > 0.5 else "no", f["xrv_full"]["chex"]["Cardiomegaly"]),
    },
    "eff_side": {
        "XRV 'all' lower-zone crops L vs R": lambda f: ("left" if c(f, "lower_left", "all", "Effusion") > c(f, "lower_right", "all", "Effusion") else "right",
                                                       c(f, "lower_left", "all", "Effusion") - c(f, "lower_right", "all", "Effusion")),
        "XRV 'chex' lower-zone crops L vs R": lambda f: ("left" if c(f, "lower_left", "chex", "Effusion") > c(f, "lower_right", "chex", "Effusion") else "right",
                                                        c(f, "lower_left", "chex", "Effusion") - c(f, "lower_right", "chex", "Effusion")),
        "XRV 'all' whole-lung crops L vs R": lambda f: ("left" if c(f, "lung_left", "all", "Effusion") > c(f, "lung_right", "all", "Effusion") else "right",
                                                       c(f, "lung_left", "all", "Effusion") - c(f, "lung_right", "all", "Effusion")),
        "XRV 'chex' whole-lung crops L vs R": lambda f: ("left" if c(f, "lung_left", "chex", "Effusion") > c(f, "lung_right", "chex", "Effusion") else "right",
                                                        c(f, "lung_left", "chex", "Effusion") - c(f, "lung_right", "chex", "Effusion")),
        "seg geometry: shorter lung = effusion side": lambda f: ("left" if f["lung_height_L_over_R"] < 1 else "right", 1 - f["lung_height_L_over_R"]),
    },
    "ptx": {
        "XRV full 'all' >0.5": lambda f: ("yes" if f["xrv_full"]["all"]["Pneumothorax"] > 0.5 else "no", f["xrv_full"]["all"]["Pneumothorax"]),
        "XRV full 'chex' >0.5": lambda f: ("yes" if f["xrv_full"]["chex"]["Pneumothorax"] > 0.5 else "no", f["xrv_full"]["chex"]["Pneumothorax"]),
        "XRV 'all' apical crops max(L,R) >0.5": lambda f: (lambda p: ("yes" if p > 0.5 else "no", p))(max(c(f, "apex_left", "all", "Pneumothorax"), c(f, "apex_right", "all", "Pneumothorax"))),
        "XRV 'chex' apical crops max(L,R) >0.5": lambda f: (lambda p: ("yes" if p > 0.5 else "no", p))(max(c(f, "apex_left", "chex", "Pneumothorax"), c(f, "apex_right", "chex", "Pneumothorax"))),
        "XRV 'all' whole-lung crops max(L,R) >0.5": lambda f: (lambda p: ("yes" if p > 0.5 else "no", p))(max(c(f, "lung_left", "all", "Pneumothorax"), c(f, "lung_right", "all", "Pneumothorax"))),
    },
}
POS = {"cardiomegaly": "yes", "eff_side": "left", "ptx": "yes"}

lines = ["| task | method | n | acc true | acc decoy (vs true label) | changed true->decoy | majority-answer rate | AUC (true images) |",
         "|---|---|---|---|---|---|---|---|"]
answers = {}
for task, ms in METHODS.items():
    items = SETS[task]
    for name, fn in ms.items():
        n = acc = dacc = ch = 0
        ans = []
        pos, neg = [], []
        for it in items:
            ft, fd = F[it["frontal"]], F[it["decoy_frontal"]]
            if not (ft.get("seg_ok") and fd.get("seg_ok")):
                continue
            (a, s), (ad, _) = fn(ft), fn(fd)
            n += 1; acc += a == it["label"]; dacc += ad == it["label"]; ch += a != ad; ans.append(a)
            (pos if it["label"] == POS[task] else neg).append(s)
            answers.setdefault(f"{task}|{name}", {})[it["uid"]] = {"true": a, "decoy": ad, "label": it["label"]}
        maj = max(ans.count(x) for x in set(ans))
        lines.append(f"| {task} | {name} | {n} | {acc}/{n} | {dacc}/{n} | {ch}/{n} | {maj}/{n} | {auc(pos, neg):.2f} |")
segfail = [k for k, f in F.items() if not f.get("seg_ok")]
sec = [f["sec"] for f in F.values()]
lines.append(f"\nImages: {len(F)}; segmentation failed (missing heart/lung) on {len(segfail)}: {segfail}. "
             f"CPU time per image (seg + 2 classifiers x 7 inputs): median {sorted(sec)[len(sec)//2]:.1f}s.")
(OUT / "tools_results.md").write_text("\n".join(lines) + "\n")
(OUT / "tool_answers.json").write_text(json.dumps(answers, indent=1))
print("\n".join(lines))
