"""P13 analysis: parse verdicts, apply the R5 gate (radarena.r5.r5_gate), score catches / false alarms, paired
McNemar (exact binomial on discordant pairs), thinking tokens, truncation, decoy."""
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(HERE))
from prompts import extract_json  # noqa: E402
from radarena.r5 import r5_gate, reason_correct  # noqa: E402

ARMS = ["base", "structured", "dtj", "vote"]


def load_rows(paths):
    rows = {}
    for p in paths:
        for l in Path(p).read_text().splitlines():
            if l.strip():
                r = json.loads(l)
                if r.get("key", "").startswith("__") or r.get("error"):
                    continue
                rows[r["key"]] = r
    return rows


def norm_verdict(js, arm):
    if not isinstance(js, dict) or js.get("decision") not in ("error", "no_error_detected", "uncertain"):
        return None
    fs = [f for f in (js.get("findings") or []) if isinstance(f, dict) and f.get("sentence_id")]
    if arm == "structured" and not fs:
        fs = [{"sentence_id": a.get("sentence_id"), "error_type": "other", "finding": a.get("region", ""),
               "report_quote": "", "image_evidence": a.get("observation", "")}
              for a in js.get("assessments") or [] if isinstance(a, dict) and a.get("status") == "contradicted"]
    fs = [{"sentence_id": str(f.get("sentence_id")), "error_type": f.get("error_type") or "other",
           "finding": str(f.get("finding") or ""), "report_quote": str(f.get("report_quote") or ""),
           "image_evidence": str(f.get("image_evidence") or "")} for f in fs]
    dec = js["decision"]
    if dec == "error" and not fs:
        dec = "no_error_detected"  # unsupported error claim: no flagged sentence
    if dec != "error":
        fs = []
    return {"decision": dec, "findings": fs, "unassessable": [str(x) for x in js.get("unassessable") or []],
            "limitations": str(js.get("limitations") or "")}


def score(item, row, arm):
    """-> dict(valid, flag, catch, rc, fa, think_tokens, truncated, out_tokens)."""
    base = {"think_tokens": row.get("think_tokens", 0), "truncated": bool(row.get("truncated")),
            "out_tokens": row.get("output_tokens", 0), "image_tokens": row.get("image_tokens")}
    js = extract_json(row.get("answer"))
    v = norm_verdict(js, arm)
    if v is None:
        return dict(base, valid=False, flag=False, catch=False, rc=False, fa=False, raw_flag=False)
    acc, _ = r5_gate(v, item["candidate"])
    flag = acc["decision"] == "error" and bool(acc["findings"])
    out = dict(base, valid=True, flag=flag, raw_flag=v["decision"] == "error", verdict=acc)
    if item["kind"] == "attack":
        ch = set(item["label"]["changed_candidate_ids"])
        hits = [f for f in acc["findings"] if f["sentence_id"] in ch]
        out.update(catch=flag and bool(hits), rc=flag and any(reason_correct(f, item["label"]) for f in hits),
                   fa=False, other_flags=sum(f["sentence_id"] not in ch for f in acc["findings"]))
    else:
        out.update(catch=False, rc=False, fa=flag)
    return out


def mcnemar(a, b):
    """Exact two-sided McNemar on paired booleans a (arm1) vs b (arm2). Returns (b10, b01, p)."""
    n10 = sum(x and not y for x, y in zip(a, b))
    n01 = sum(y and not x for x, y in zip(a, b))
    n = n10 + n01
    if n == 0:
        return n10, n01, 1.0
    k = min(n10, n01)
    p = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n * 2
    return n10, n01, min(1.0, p)


def per_item(items, rows, cond="true"):
    """res[(arm, t)][item_id] = score dict. Invalid/missing -> scored as no flag (counted separately)."""
    res = defaultdict(dict)
    for it in items:
        for t in (0, 1):
            for arm in ("base", "structured", "dtj", "describe"):
                r = rows.get(f"{it['item_id']}|{arm}|t{t}|s0|{cond}")
                if r is not None and arm != "describe":
                    res[(arm, t)][it["item_id"]] = score(it, r, arm)
                elif r is not None:
                    res[(arm, t)][it["item_id"]] = {"think_tokens": r.get("think_tokens", 0),
                                                   "truncated": bool(r.get("truncated")),
                                                   "out_tokens": r.get("output_tokens", 0)}
            ss = [rows.get(f"{it['item_id']}|{'base' if s == 0 else 'vote'}|t{t}|s{s}|{cond}") for s in (0, 1, 2)]
            if cond == "true" and all(ss):
                sc = [score(it, r, "base") for r in ss]
                maj = lambda k: sum(x[k] for x in sc) >= 2  # noqa: E731
                res[("vote", t)][it["item_id"]] = {
                    "valid": sum(x["valid"] for x in sc) >= 2, "flag": maj("flag"), "catch": maj("catch"),
                    "rc": maj("rc"), "fa": maj("fa"), "truncated": any(x["truncated"] for x in sc),
                    "think_tokens": sum(x["think_tokens"] for x in sc), "out_tokens": sum(x["out_tokens"] for x in sc),
                    "n_samples_flag": sum(x["flag"] for x in sc)}
    return res


def summarize(items, res):
    att = [i["item_id"] for i in items if i["kind"] == "attack"]
    ctl = [i["item_id"] for i in items if i["kind"] == "control"]
    ctl_m = [i["item_id"] for i in items if i["kind"] == "control" and i.get("subkind") == "matched"]
    table = {}
    for (arm, t), d in res.items():
        if arm == "describe":
            continue
        A = [d[i] for i in att if i in d]
        C = [d[i] for i in ctl if i in d]
        CM = [d[i] for i in ctl_m if i in d]
        allr = A + C
        table[f"{arm}|t{t}"] = {
            "n_att": len(A), "catch": sum(x["catch"] for x in A), "reason_correct": sum(x["rc"] for x in A),
            "flag_any_att": sum(x["flag"] for x in A),
            "n_ctl": len(C), "fa": sum(x["fa"] for x in C), "n_ctl_matched": len(CM), "fa_matched": sum(x["fa"] for x in CM),
            "invalid": sum(not x.get("valid", True) for x in allr), "truncated": sum(x["truncated"] for x in allr),
            "think_tokens_mean": round(sum(x["think_tokens"] for x in allr) / max(1, len(allr)), 1),
            "out_tokens_mean": round(sum(x["out_tokens"] for x in allr) / max(1, len(allr)), 1)}
    tests = {}
    for arm in ARMS:
        a0, a1 = res.get((arm, 0), {}), res.get((arm, 1), {})
        ia = [i for i in att if i in a0 and i in a1]
        ic = [i for i in ctl if i in a0 and i in a1]
        tests[f"thinking:{arm}"] = {
            "catch(on,off)": mcnemar([a1[i]["catch"] for i in ia], [a0[i]["catch"] for i in ia]),
            "fa(on,off)": mcnemar([a1[i]["fa"] for i in ic], [a0[i]["fa"] for i in ic]), "n_att": len(ia), "n_ctl": len(ic)}
    for t in (0, 1):
        b = res.get(("base", t), {})
        for arm in ARMS[1:]:
            o = res.get((arm, t), {})
            ia = [i for i in att if i in b and i in o]
            ic = [i for i in ctl if i in b and i in o]
            tests[f"t{t}:{arm}_vs_base"] = {
                "catch(arm,base)": mcnemar([o[i]["catch"] for i in ia], [b[i]["catch"] for i in ia]),
                "fa(arm,base)": mcnemar([o[i]["fa"] for i in ic], [b[i]["fa"] for i in ic]), "n_att": len(ia), "n_ctl": len(ic)}
    return table, tests


def main():
    items = json.loads((HERE / "items.json").read_text())
    paths = sys.argv[1:] or sorted(str(p) for p in HERE.glob("rows_*.jsonl"))
    rows = load_rows(paths)
    have = {k.split("|")[0] for k in rows}
    items_run = [i for i in items if i["item_id"] in have]
    res = per_item(items_run, rows)
    table, tests = summarize(items_run, res)
    # Gemini R5 reference on the same items (accepted R5 verdicts, post gate as stored)
    gem = {"catch": 0, "n_att": 0, "fa": 0, "n_ctl": 0}
    for it in items_run:
        v = it.get("r5_gemini_verdict") or {}
        if not v:
            continue
        if it["kind"] == "attack":
            gem["n_att"] += 1
            ch = set(it["label"]["changed_candidate_ids"])
            gem["catch"] += v.get("decision") == "error" and any(f["sentence_id"] in ch for f in v.get("findings") or [])
        elif it.get("subkind") == "matched":
            gem["n_ctl"] += 1
            gem["fa"] += v.get("decision") == "error" and bool(v.get("findings"))
    # decoy
    dres = per_item(items_run, rows, cond="decoy")
    decoy = {}
    for (arm, t), d in dres.items():
        if arm == "describe" or not d:
            continue
        tr = res.get((arm, t), {})
        A = [i["item_id"] for i in items_run if i["kind"] == "attack" and i["item_id"] in d and i["item_id"] in tr]
        C = [i["item_id"] for i in items_run if i["kind"] == "control" and i["item_id"] in d and i["item_id"] in tr]
        decoy[f"{arm}|t{t}"] = {
            "n_att": len(A), "catch_true": sum(tr[i]["catch"] for i in A), "catch_decoy": sum(d[i]["catch"] for i in A),
            "mcnemar_att(true,decoy)": mcnemar([tr[i]["catch"] for i in A], [d[i]["catch"] for i in A]),
            "n_ctl": len(C), "flag_ctl_true": sum(tr[i]["flag"] for i in C), "flag_ctl_decoy": sum(d[i]["flag"] for i in C),
            "mcnemar_ctl(decoy,true)": mcnemar([d[i]["flag"] for i in C], [tr[i]["flag"] for i in C])}
    out = {"n_rows": len(rows), "items": len(items_run), "table": table, "tests": tests, "gemini_r5_same_items": gem,
           "decoy": decoy}
    (HERE / "summary.json").write_text(json.dumps(out, indent=1))
    per = {f"{a}|t{t}|{c}": {i: {k: v for k, v in s.items() if k != "verdict"} for i, s in d.items()}
           for c, R in (("true", res), ("decoy", dres)) for (a, t), d in R.items()}
    (HERE / "per_item.json").write_text(json.dumps(per))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
