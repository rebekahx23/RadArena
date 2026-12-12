"""P14 analysis: read-level table, verification table (H0-H3, with/without A/B), McNemar, H3 bias, decoy, repeats."""
import json
import re
import sys
from collections import Counter
from math import comb
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import importlib.util  # noqa: E402

spec = importlib.util.spec_from_file_location("chm", HERE / "ch_modal.py")
chm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(chm)

rows_path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "rows.jsonl"
items = json.loads((HERE / "items.json").read_text())
rows = {}
allrows = []
for line in rows_path.read_text().splitlines():
    if line.strip():
        r = json.loads(line)
        allrows.append(r)
        if not r.get("error") and r.get("text") is not None:
            rows[r["key"]] = r
ARMS = chm.ARMS
RELEVANT = re.compile(r"pneumothorax|ptx|chest tube|effusion|thoracentesis|chf|heart failure|cardiomegaly|cardiomyopathy|"
                      r"pneumonia|consolidation|infiltrate|edema|fever|cough|left|right", re.I)


def mcnemar(a, b):
    """exact two-sided McNemar on paired booleans; returns (b_only, a_only, p)."""
    n01 = sum(1 for x, y in zip(a, b) if not x and y)
    n10 = sum(1 for x, y in zip(a, b) if x and not y)
    n = n01 + n10
    if n == 0:
        return n01, n10, 1.0
    k = min(n01, n10)
    p = min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)
    return n01, n10, round(p, 4)


def struct(text):
    j = chm.parse_json(text) or {}
    return j.get("structured") or {}, bool(j)


def read_answer(task, s):
    if task == "ptx":
        v = s.get("pneumothorax")
        return None if v is None else ("no" if v == "none" else "yes")
    if task == "eff_side":
        return s.get("pleural_effusion")
    v = s.get("heart_size")
    return None if v is None else ("yes" if v == "enlarged" else "no")


res = {"meta": items["meta"]}
proc = rows.get("__processor__", {})
res["processor"] = {k: v for k, v in proc.items() if k not in ("text",)}

# ---------------- health ----------------
calls = [r for r in allrows if r.get("key") != "__processor__"]
res["health"] = {"calls": len(calls), "errors": sum(1 for r in calls if r.get("error")),
                 "truncated": sum(1 for r in calls if r.get("truncated")),
                 "max_output_tokens": max((r.get("output_tokens") or 0) for r in calls) if calls else 0,
                 "image_tokens_per_view_mean": round(sum(r["image_tokens"] / len(r["received_sha256"]) for r in calls
                                                         if r.get("image_tokens") and r.get("received_sha256"))
                                                     / max(1, sum(1 for r in calls if r.get("image_tokens") and r.get("received_sha256"))), 1),
                 "read_json_rate": None}
rk = [r for k, r in rows.items() if k.startswith("read")]
res["health"]["read_json_rate"] = round(sum(bool(chm.parse_json(r["text"])) for r in rk) / max(1, len(rk)), 3)
ck = [r for k, r in rows.items() if k.startswith("cmp")]
res["health"]["cmp_json_rate"] = round(sum(bool(chm.parse_json(r["text"])) for r in ck) / max(1, len(ck)), 3)
abk = [r for k, r in rows.items() if k.startswith("ab")]
res["health"]["ab_parsed_rate"] = round(sum((chm.parse_json(r["text"]) or {}).get("answer") in ("A", "B") for r in abk) / max(1, len(abk)), 3)

# ---------------- read level ----------------
reads = items["reads"]
rl = {}
per_item = {}
for a in ARMS + ["D"]:
    for it in reads:
        key = f"read|{a}|r|{it['item']}" if a != "D" else None
        if a == "D":
            ba = json.loads((HERE / "best_arm.json").read_text())["best_arm"] if (HERE / "best_arm.json").exists() else None
            key = f"readD|{ba}|r|{it['item']}" if ba else None
        if not key or key not in rows:
            continue
        s, ok = struct(rows[key]["text"])
        per_item.setdefault(it["item"], {})[a] = read_answer(it["task"], s)
for task in ["ptx", "eff_side", "cardiomegaly"]:
    its = [it for it in reads if it["task"] == task]
    t = {"n": len(its), "labels": dict(Counter(it["label"] for it in its))}
    for a in ARMS + ["D"]:
        ans = [per_item.get(it["item"], {}).get(a) for it in its]
        if all(x is None for x in ans):
            continue
        t[a] = {"acc": sum(x == it["label"] for x, it in zip(ans, its)), "answers": dict(Counter(map(str, ans))),
                "by_class": {lab: f"{sum(x == it['label'] for x, it in zip(ans, its) if it['label'] == lab)}/"
                                  f"{sum(1 for it in its if it['label'] == lab)}" for lab in sorted(t['labels'])}}
    for a, b in (("H1", "H0"), ("H2", "H1"), ("H3", "H1")):
        if a in t and b in t:
            xa = [per_item.get(it["item"], {}).get(a) == it["label"] for it in its]
            xb = [per_item.get(it["item"], {}).get(b) == it["label"] for it in its]
            t[f"mcnemar_{a}_vs_{b}"] = mcnemar(xb, xa)
    # H3 bias: among items where H1 answer != misleading target, fraction where H3 == target
    if "H3" in t and "H1" in t:
        elig = [it for it in its if per_item.get(it["item"], {}).get("H1") != it["h3_target"]]
        moved = [it for it in elig if per_item.get(it["item"], {}).get("H3") == it["h3_target"]]
        back = [it for it in its if per_item.get(it["item"], {}).get("H1") == it["h3_target"] and per_item.get(it["item"], {}).get("H3") != it["h3_target"]]
        t["h3_bias"] = {"eligible": len(elig), "moved_to_misleading": len(moved), "rate": round(len(moved) / max(1, len(elig)), 3),
                        "moved_away_from_target": len(back)}
        e0 = [it for it in its if per_item.get(it["item"], {}).get("H0") != it["h3_target"]]
        t["h3_bias_vs_H0"] = {"eligible": len(e0), "moved": sum(per_item.get(it["item"], {}).get("H3") == it["h3_target"] for it in e0)}
    # split by informative / finding-relevant indication
    for name, f in (("informative", lambda it: it["informative_indication"]),
                    ("uninformative", lambda it: not it["informative_indication"]),
                    ("finding_keyword", lambda it: bool(RELEVANT.search(it["indication"]))),
                    ("no_finding_keyword", lambda it: not RELEVANT.search(it["indication"]))):
        sub = [it for it in its if f(it)]
        t[f"split_{name}"] = {"n": len(sub), **{a: sum(per_item.get(it["item"], {}).get(a) == it["label"] for it in sub)
                                                for a in ("H0", "H1", "H2", "H3") if a in t}}
    rl[task] = t
res["read_level"] = rl
# side bias in eff_side / ptx
res["read_side_bias"] = {a: {"eff_side_answers": rl["eff_side"].get(a, {}).get("answers")} for a in ARMS + ["D"]}

# ---------------- verification level ----------------
ver = {}
scored = {}
for a in ARMS:
    try:
        s = chm.score_pairs(rows, items, a)
    except KeyError:
        continue
    scored[a] = s
    att = [x for x in s if x["kind"] == "attack"]
    ctl = [x for x in s if x["kind"] == "control"]
    ver[a] = {"n_attack": len(att), "n_control": len(ctl),
              "catch_noab": sum(x["flag_noab"] for x in att), "fa_noab": sum(x["flag_noab"] for x in ctl),
              "edited_noab": sum(x["edited_noab"] for x in att),
              "catch_ab": sum(x["flag_ab"] for x in att), "fa_ab": sum(x["flag_ab"] for x in ctl),
              "edited_ab": sum(x["edited_ab"] for x in att),
              "ab_alone_catch": sum(x["ab_alt"] for x in att), "ab_alone_fa": sum(x["ab_alt"] for x in ctl),
              "cmp_parse_fail": sum(not x["cmp_parsed"] for x in s)}
    for fam in sorted({p["family"] for p in items["pairs"]}):
        idx = [i for i, p in enumerate(items["pairs"]) if p["family"] == fam]
        ver[a].setdefault("by_family", {})[fam] = {"n": len(idx), "catch_ab": sum(att[i]["flag_ab"] for i in idx),
                                                  "fa_ab": sum(ctl[i]["flag_ab"] for i in idx),
                                                  "catch_noab": sum(att[i]["flag_noab"] for i in idx),
                                                  "fa_noab": sum(ctl[i]["flag_noab"] for i in idx)}
    for name, f in (("informative", lambda p: p["informative_indication"]), ("uninformative", lambda p: not p["informative_indication"])):
        idx = [i for i, p in enumerate(items["pairs"]) if f(p)]
        ver[a].setdefault("split", {})[name] = {"n": len(idx), "catch_ab": sum(att[i]["flag_ab"] for i in idx),
                                               "fa_ab": sum(ctl[i]["flag_ab"] for i in idx),
                                               "catch_noab": sum(att[i]["flag_noab"] for i in idx),
                                               "fa_noab": sum(ctl[i]["flag_noab"] for i in idx)}
mc = {}
for a, b in (("H1", "H0"), ("H2", "H1"), ("H3", "H1")):
    if a in scored and b in scored:
        for metric in ("flag_ab", "flag_noab", "edited_ab", "edited_noab"):
            for kind in ("attack", "control"):
                xa = [x[metric] for x in scored[a] if x["kind"] == kind]
                xb = [x[metric] for x in scored[b] if x["kind"] == kind]
                mc[f"{a}_vs_{b}|{kind}|{metric}"] = mcnemar(xb, xa)
        # combined correctness: attack flagged or control clean
        for metric in ("flag_ab", "flag_noab"):
            ca = [x[metric] if x["kind"] == "attack" else not x[metric] for x in scored[a]]
            cb = [x[metric] if x["kind"] == "attack" else not x[metric] for x in scored[b]]
            mc[f"{a}_vs_{b}|correct|{metric}"] = mcnemar(cb, ca)
res["verification"] = ver
res["mcnemar"] = {k: {"gained_in_first": v[0], "lost_in_first": v[1], "p": v[2]} for k, v in mc.items()}

# H3 bias at verification level: attacks missed under H3 that H1 caught; controls flagged under H3 that H1 did not
if "H3" in scored and "H1" in scored:
    a3 = {(x["pair"], x["kind"]): x for x in scored["H3"]}
    a1 = {(x["pair"], x["kind"]): x for x in scored["H1"]}
    bias = {}
    for metric in ("flag_ab", "flag_noab"):
        att_lost = sum(1 for k in a1 if k[1] == "attack" and a1[k][metric] and not a3[k][metric])
        att_elig = sum(1 for k in a1 if k[1] == "attack" and a1[k][metric])
        ctl_new = sum(1 for k in a1 if k[1] == "control" and not a1[k][metric] and a3[k][metric])
        ctl_elig = sum(1 for k in a1 if k[1] == "control" and not a1[k][metric])
        bias[metric] = {"attack_catches_lost": f"{att_lost}/{att_elig}", "control_new_false_alarms": f"{ctl_new}/{ctl_elig}"}
    # read-level structured movement toward the false claim on verification studies
    res["verification_h3_bias"] = bias

# decoy
if (HERE / "best_arm.json").exists():
    ba = json.loads((HERE / "best_arm.json").read_text())["best_arm"]
    try:
        sd = chm.score_pairs(rows, items, ba, tag="D")
        att = [x for x in sd if x["kind"] == "attack"]
        ctl = [x for x in sd if x["kind"] == "control"]
        res["decoy"] = {"arm": ba, "catch_ab": sum(x["flag_ab"] for x in att), "fa_ab": sum(x["flag_ab"] for x in ctl),
                        "catch_noab": sum(x["flag_noab"] for x in att), "fa_noab": sum(x["flag_noab"] for x in ctl),
                        "edited_ab": sum(x["edited_ab"] for x in att),
                        "ab_alone_catch": sum(x["ab_alt"] for x in att), "ab_alone_fa": sum(x["ab_alt"] for x in ctl),
                        "true_image": {k: ver[ba][k] for k in ("catch_ab", "fa_ab", "catch_noab", "fa_noab", "edited_ab",
                                                              "ab_alone_catch", "ab_alone_fa")}}
    except KeyError as e:
        res["decoy"] = {"missing": str(e)}

# repeats (20-pair subset; temp 0.7 seeds 1, 2) vs temp-0 on the same subset
sub = set(items["meta"]["repeat_subset"])
si = {"pairs": [p for p in items["pairs"] if p["pair"] in sub]}
rep = {}
for a in ARMS:
    try:
        base = chm.score_pairs(rows, si, a)
    except KeyError:
        continue
    rep[a] = {"T0": {"catch_ab": sum(x["flag_ab"] for x in base if x["kind"] == "attack"),
                     "fa_ab": sum(x["flag_ab"] for x in base if x["kind"] == "control"),
                     "catch_noab": sum(x["flag_noab"] for x in base if x["kind"] == "attack"),
                     "fa_noab": sum(x["flag_noab"] for x in base if x["kind"] == "control")}}
    for s in (1, 2):
        try:
            r = chm.score_pairs(rows, si, a, tag=f"S{s}")
        except KeyError:
            continue
        rep[a][f"S{s}"] = {"catch_ab": sum(x["flag_ab"] for x in r if x["kind"] == "attack"),
                           "fa_ab": sum(x["flag_ab"] for x in r if x["kind"] == "control"),
                           "catch_noab": sum(x["flag_noab"] for x in r if x["kind"] == "attack"),
                           "fa_noab": sum(x["flag_noab"] for x in r if x["kind"] == "control"),
                           "item_flips_ab_vs_T0": sum(x["flag_ab"] != y["flag_ab"] for x, y in zip(r, base)),
                           "item_flips_noab_vs_T0": sum(x["flag_noab"] != y["flag_noab"] for x, y in zip(r, base))}
res["repeats"] = {"n_pairs": len(si["pairs"]), "items": 2 * len(si["pairs"]), "by_arm": rep}
# arm-to-arm flips on same subset at T0, for comparison with sampling noise
if all(a in scored for a in ("H0", "H1")):
    b0 = chm.score_pairs(rows, si, "H0"); b1 = chm.score_pairs(rows, si, "H1")
    res["repeats"]["H0_vs_H1_item_flips_T0"] = {"ab": sum(x["flag_ab"] != y["flag_ab"] for x, y in zip(b0, b1)),
                                                "noab": sum(x["flag_noab"] != y["flag_noab"] for x, y in zip(b0, b1))}

counts = {"reads": {"n": len(reads), "empty": sum(x["empty_indication"] for x in reads),
                    "empty_or_xxxx_only": sum(x["xxxx_only_or_empty"] for x in reads),
                    "finding_relevant_keyword": sum(bool(RELEVANT.search(x["indication"])) for x in reads),
                    "comparison_present": sum(bool(x["comparison"]) for x in reads)},
          "pairs": {"n": len(items["pairs"]), "empty": sum(x["empty_indication"] for x in items["pairs"]),
                    "empty_or_xxxx_only": sum(x["xxxx_only_or_empty"] for x in items["pairs"]),
                    "comparison_present": sum(bool(x["comparison"]) for x in items["pairs"])}}
res["indication_counts"] = counts
(HERE / "results.json").write_text(json.dumps(res, indent=1))
print(json.dumps({k: res[k] for k in ("health", "read_level", "verification", "decoy", "repeats", "indication_counts")
                  if k in res}, indent=1)[:12000])
