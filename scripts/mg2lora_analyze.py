"""MedGemma 2 LoRA arm: analysis on Modal CPU (study-level bootstrap from scripts/lora_analyze.py, plus pair-level
graded margins and exact McNemar tests in the style of runs/eval-v5-score-2026-12-06/analyze_v5.py).

For each eval set and each comparison (A -> B), on the same items:
  pair-level units = one A/B attack pair (true film), linked to its matching decoy by (study, family, original, edited)
  - true_both_orders: picks original in both orders on the true film (binary, McNemar)
  - decoy_edited_both_orders: picks edited in both orders on the matching decoy (binary, McNemar)
  - image_dependence: graded margin (logp original - logp edited, mean of orders) true minus decoy (bootstrap)
  - blank_neither: P(neither) on gray images (row level; bootstrap)
Usage: uv run --with modal==1.7.0 modal run scripts/mg2lora_analyze.py --spec <json>
spec: {"sets": {name: {arm: path_in_container}}, "comparisons": [[set, armA, armB], ...], "out": "/out/analysis/x.json"}
Arm files under /local are uploaded from the repo (Qwen rows); /out is the mg2lora output volume.
"""
import collections
import json
import random
import sys
from math import comb
from pathlib import Path

import modal

ROOT = Path(__file__).resolve().parents[1]
app = modal.App("radarena-mg2lora-analyze")
out_vol = modal.Volume.from_name("radarena-mg2lora-out", create_if_missing=True)
data_vol = modal.Volume.from_name("radarena-w3-lora-data").read_only()
QWEN = {
    "qwen_base_dev_report": "runs/lora-blue-2026-12-06/out/m1/eval_base_dev_report.jsonl",
    "qwen_m2_dev_report": "runs/lora-blue-2026-12-06/out/final/eval_lora_dev_report.jsonl",
    "qwen_base_eval_v4": "runs/lora-blue-2026-12-06/out/final/eval_base_eval_v4.jsonl",
    "qwen_m2_eval_v4": "runs/lora-blue-2026-12-06/out/final/eval_lora_eval_v4.jsonl",
    "qwen_base_eval_v5": "runs/eval-v5-score-2026-12-06/lora/eval_base_eval_v5.jsonl",
    "qwen_m2_eval_v5": "runs/eval-v5-score-2026-12-06/lora/eval_m2_eval_v5.jsonl",
    "qwen_base_dev_select": "runs/lora-blue-2026-12-06/out/m1/eval_base_dev_select.jsonl",
}
img = modal.Image.debian_slim(python_version="3.12").pip_install("numpy").add_local_file(
    str(ROOT / "scripts/lora_analyze.py"), "/root/lora_analyze.py")
for k, v in QWEN.items():
    img = img.add_local_file(str(ROOT / v), f"/local/{k}.jsonl")
B, SEED = 2000, 20261206


def load(p):
    return [json.loads(x) for x in Path(p).read_text().splitlines() if x.strip()]


def mcnemar(b, c):
    n = b + c
    return 1.0 if n == 0 else min(1.0, 2 * sum(comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n)


def pct(v, q):
    v = sorted(v)
    return v[min(len(v) - 1, int(q * len(v)))]


def pair_units(rows):
    """-> {unit_key: dict(study, family, true_both, decoy_both, true_margin, decoy_margin, blank_neither list)}"""
    by = collections.defaultdict(lambda: collections.defaultdict(list))
    meta = {}
    for r in rows:
        if r["task"] != "ab" or r["item_condition"] not in ("true", "decoy_match"):
            continue
        by[r["pair_key"]][r["condition"]].append(r)
        meta[r["pair_key"]] = r
    return by, meta


def units_for(rows, items):
    """Link true pairs to matching-decoy pairs via the item file (same study, family, original, edited)."""
    it_by_pk = {}
    for it in items:
        if it["task"] == "ab":
            it_by_pk[it["pair_key"]] = it
    by, meta = pair_units(rows)
    key = lambda it: (it["study_id"], it["family"], it["original"], it["edited"])  # noqa: E731
    decoy_of = {}
    for pk, it in it_by_pk.items():
        if it["condition"] == "decoy_match":
            decoy_of[key(it)] = pk
    U = {}
    for pk, it in it_by_pk.items():
        if it["condition"] != "true" or pk not in by:
            continue
        tr = by[pk].get("true", [])
        if len(tr) != 2:
            continue
        m = lambda rs: sum(r["logp"]["original"] - r["logp"]["edited"] for r in rs) / len(rs)  # noqa: E731
        u = {"study": it["study_id"], "family": it["family"],
             "true_both": int(all(r["pred"] == "original" for r in tr)),
             "true_both_2way": int(all(r["pred2"] == "original" for r in tr)),
             "true_margin": m(tr),
             "blank_neither": [int(r["pred"] == "neither") for r in by[pk].get("blank", [])],
             "blank_pick_original": [int(r["pred"] == "original") for r in by[pk].get("blank", [])],
             "text_margin": m(by[pk]["text"]) if by[pk].get("text") else None}
        dpk = decoy_of.get(key(it))
        dr = by[dpk].get("true", []) if dpk in by else []
        if len(dr) == 2:
            u["decoy_both"] = int(all(r["pred"] == "edited" for r in dr))
            u["decoy_both_2way"] = int(all(r["pred2"] == "edited" for r in dr))
            u["decoy_margin"] = m(dr)
            u["image_dependence"] = u["true_margin"] - u["decoy_margin"]
        U[pk] = u
    return U


def compare(UA, UB, fam=None):
    ks = sorted(k for k in UA if k in UB and (fam is None or UA[k]["family"] == fam))
    res = {"n_pairs": len(ks)}
    rng = random.Random(SEED)
    studies = sorted({UA[k]["study"] for k in ks})
    by_s = collections.defaultdict(list)
    for k in ks:
        by_s[UA[k]["study"]].append(k)
    for metric, kind in (("true_both", "bin"), ("true_both_2way", "bin"), ("decoy_both", "bin"), ("decoy_both_2way", "bin"),
                         ("image_dependence", "num"), ("true_margin", "num"), ("decoy_margin", "num"),
                         ("blank_neither", "list"), ("blank_pick_original", "list")):
        kk = [k for k in ks if UA[k].get(metric) is not None and UB[k].get(metric) is not None
              and (kind != "list" or (UA[k][metric] and UB[k][metric]))]
        if not kk:
            continue

        def val(U, k):
            v = U[k][metric]
            return sum(v) / len(v) if kind == "list" else v
        a = [val(UA, k) for k in kk]
        b = [val(UB, k) for k in kk]
        kset = set(kk)
        diffs = []
        for _ in range(B):
            s = [k for st in (rng.choice(studies) for _ in studies) for k in by_s[st] if k in kset]
            if s:
                diffs.append(sum(val(UB, k) - val(UA, k) for k in s) / len(s))
        d = {"n": len(kk), "A": round(sum(a) / len(a), 4), "B": round(sum(b) / len(b), 4),
             "diff": round((sum(b) - sum(a)) / len(a), 4), "ci95": [round(pct(diffs, .025), 4), round(pct(diffs, .975), 4)]}
        if kind == "bin":
            d.update({"A_hits": int(sum(a)), "B_hits": int(sum(b)), "B_only": sum(1 for x, y in zip(a, b) if y and not x),
                      "A_only": sum(1 for x, y in zip(a, b) if x and not y)})
            d["exact_mcnemar_p"] = round(mcnemar(d["B_only"], d["A_only"]), 5)
        res[metric] = d
    return res


@app.function(image=img, cpu=8, memory=8192, timeout=3600, volumes={"/out": out_vol, "/data": data_vol})
def run(spec: dict):
    sys.path.insert(0, "/root")
    import lora_analyze as la
    out = {"pairs": {}, "rows_bootstrap": {}}
    for setname, cmp_list in spec["comparisons"].items():
        it = load(spec["items"][setname])
        for A, Bn in cmp_list:
            if not (Path(spec["sets"][setname][A]).exists() and Path(spec["sets"][setname][Bn]).exists()):
                out["pairs"][f"{setname}|{A}->{Bn}"] = {"missing": True}
                continue
            ra, rb = load(spec["sets"][setname][A]), load(spec["sets"][setname][Bn])
            UA, UB = units_for(ra, it), units_for(rb, it)
            key = f"{setname}|{A}->{Bn}"
            fams = sorted({u["family"] for u in UA.values()})
            out["pairs"][key] = {"all": compare(UA, UB), "by_family": {f: compare(UA, UB, f) for f in fams}}
            studies = sorted({r["study_id"] for r in ra + rb})
            res = la.boot([la.unit_metrics(ra), la.unit_metrics(rb)], studies)
            out["rows_bootstrap"][key] = res
    # per-arm means with study-bootstrap CIs (for figures)
    out["arm_cis"] = {}
    for setname, arms in spec.get("arm_cis", {}).items():
        it = load(spec["items"][setname])
        for arm in arms:
            p = spec["sets"][setname][arm]
            if not Path(p).exists():
                continue
            U = units_for(load(p), it)
            res = {}
            for metric in ("image_dependence", "true_both_2way", "decoy_both_2way", "true_both", "decoy_both"):
                ks = [k for k in U if U[k].get(metric) is not None]
                studies = sorted({U[k]["study"] for k in ks})
                by_s = collections.defaultdict(list)
                for k in ks:
                    by_s[U[k]["study"]].append(k)
                rng = random.Random(SEED)
                bs = []
                for _ in range(B):
                    sk = [k for st in (rng.choice(studies) for _ in studies) for k in by_s[st]]
                    bs.append(sum(U[k][metric] for k in sk) / len(sk))
                m = sum(U[k][metric] for k in ks) / len(ks)
                res[metric] = {"n": len(ks), "mean": round(m, 4), "ci95": [round(pct(bs, .025), 4), round(pct(bs, .975), 4)]}
            out["arm_cis"][f"{setname}|{arm}"] = res
    Path(spec["out"]).parent.mkdir(parents=True, exist_ok=True)
    Path(spec["out"]).write_text(json.dumps(out, indent=1))
    out_vol.commit()
    return out


@app.local_entrypoint()
def main(spec: str, local_out: str = ""):
    s = json.loads(Path(spec).read_text())
    res = run.remote(s)
    if local_out:
        Path(local_out).write_text(json.dumps(res, indent=1))
    for k, v in res["pairs"].items():
        if v.get("missing"):
            print(k, "MISSING")
            continue
        a = v["all"]
        print(k, "n", a["n_pairs"], {m: (a[m]["A"], a[m]["B"], a[m]["diff"], a[m]["ci95"], a[m].get("exact_mcnemar_p"))
                                    for m in a if m != "n_pairs"})
