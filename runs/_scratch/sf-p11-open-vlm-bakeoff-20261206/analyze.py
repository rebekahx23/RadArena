"""P11 analysis: P1 / P7 / P4 metrics for each open model, Gemini 3 Flash reference on the same items.
usage: analyze.py  (reads <model>/rows_*.jsonl; writes summary.json and prints tables)

Scoring is the P1/P8 scoring: acc true; acc decoy scored against the TRUE label (an image reader should fall well below
50%); changed = answer differs true -> decoy; majority = largest single-answer share on true images. Unparsed answers
count as wrong. True accuracy uses every allowed subject; decoy and changed use pairs whose subject and decoy are
both allowed (not eval v4, not test).
"""
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path("/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena")
OUT = ROOT / "runs/_scratch/sf-p11-open-vlm-bakeoff-20261206"
sys.path.insert(0, str(ROOT / "runs/_scratch/sf_lib"))
TASKS = ["ptx", "eff_side", "cardiomegaly", "eff_size"]
OPTS = {"ptx": ("yes", "no"), "eff_side": ("left", "right"), "cardiomegaly": ("yes", "no"),
        "eff_size": ("small", "moderate_or_large")}
MODELS = ["qwen25vl32b", "lingshu32b", "qwen38_27b", "chexone", "chexone_full", "chexagent2"]
LABEL = {"qwen25vl32b": "Qwen2.5-VL-32B-Instruct", "lingshu32b": "Lingshu-32B", "qwen38_27b": "Qwen3.8-27B (non-thinking)",
         "chexone": "CheXOne (3B, 512x512)", "chexone_full": "CheXOne (3B, native px)", "chexagent2": "CheXagent-2-3b"}


def parse_json(text):
    if not text:
        return None
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        return None
    s = m.group(0)
    try:
        return json.loads(s)
    except Exception:  # noqa: BLE001
        depth = 0
        for i, ch in enumerate(s):
            depth += ch == "{"
            depth -= ch == "}"
            if depth == 0:
                try:
                    return json.loads(s[:i + 1])
                except Exception:  # noqa: BLE001
                    return None
    return None


def norm(task, text):
    """(answer or None, parsed_from_json bool)."""
    j = parse_json(text)
    if isinstance(j, dict):
        j = {str(k).strip().lower(): v for k, v in j.items()}
    val = j.get("answer") if isinstance(j, dict) and "answer" in j else None
    from_json = val is not None
    if val is None and text:
        mb = re.search(r"\\boxed\{([^}]*)\}", text)
        if mb:
            val = mb.group(1)
    s = str(val if val is not None else (text or "")).strip().lower()
    # CheXagent-2 sometimes answers with a grounding box for the finding instead of yes/no:
    # "<|ref|> pneumothorax <|/ref|> <|box|> (x1,y1),(x2,y2) <|/box|>" (coordinates 0-100, viewer frame).
    mbox = re.search(r"<\|box\|>\s*\((\d+),(\d+)\),\((\d+),(\d+)\)", s) if not from_json else None
    if mbox:
        if task in ("ptx", "cardiomegaly"):
            return "yes", False
        if task == "eff_side":
            cx = (int(mbox.group(1)) + int(mbox.group(3))) / 2
            return ("right" if cx < 50 else "left"), False   # viewer left = patient right (PA display)
    if task in ("ptx", "cardiomegaly"):
        if s in ("yes", "no"):
            return s, from_json
        if from_json:
            return ({"true": "yes", "false": "no"}.get(s), from_json)
        neg = r"\bno (evidence of |signs? of |visible |definite |obvious )?(a )?(pneumothorax|cardiomegaly)|not enlarged|normal (heart|cardiac) size|heart size is normal|within normal limits"
        pos = r"(there is|shows|demonstrates|evidence of) (a )?(small |large |moderate |right |left )*(pneumothorax|cardiomegaly)|heart (is |appears )?(mildly |moderately |markedly )?enlarged|enlarged (heart|cardiac)"
        if re.search(neg, s):
            return "no", False
        if re.search(pos, s):
            return "yes", False
        m = re.match(r"\W*(yes|no)\b", s)
        return (m.group(1) if m else None), False
    if task == "eff_side":
        if s in ("left", "right"):
            return s, from_json
        m = re.search(r"\b(left|right)(?:[- ]sided)?\s+(?:\w+\s+){0,2}(?:pleural\s+)?effusion|effusion\s+(?:is\s+)?(?:on|in|at)\s+the\s+(?:patient'?s\s+)?(left|right)", s)
        if m:
            return (m.group(1) or m.group(2)), from_json
        hits = [o for o in ("left", "right") if re.search(rf"\b{o}\b", s)]
        return (hits[0] if len(hits) == 1 else None), from_json
    if task == "eff_size":
        if s in ("small", "moderate_or_large"):
            return s, from_json
        if re.search(r"moderate|large", s) and not re.search(r"\bsmall\b", s):
            return "moderate_or_large", from_json
        if re.search(r"\bsmall\b", s) and not re.search(r"moderate|large", s):
            return "small", from_json
        return None, from_json
    if task == "ab":
        m = re.match(r"\W*(?:version\s+)?([ab])\b", s)
        return (m.group(1).upper() if m else None), from_json
    raise ValueError(task)


def load_rows(path):
    rows, info = {}, None
    if not Path(path).exists():
        return rows, info
    for line in Path(path).read_text().splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        if r.get("key") == "__processor__":
            info = r
            continue
        if r.get("error") and r["key"] in rows and not rows[r["key"]].get("error"):
            continue
        rows[r["key"]] = r
    return rows, info


def binom_p(k, n):
    """two-sided exact binomial p vs 0.5"""
    if n == 0:
        return None
    pk = [math.comb(n, i) / 2 ** n for i in range(n + 1)]
    return min(1.0, sum(p for p in pk if p <= pk[k] + 1e-12))


def p1_metrics(ans_true, ans_decoy, labels):
    """ans_*: uid -> answer; labels: uid -> label. True over ans_true keys, decoy/changed over the pairs."""
    ut = list(ans_true)
    ud = [u for u in ut if u in ans_decoy]
    acc_t = sum(ans_true[u] == labels[u] for u in ut)
    acc_t_pairs = sum(ans_true[u] == labels[u] for u in ud)
    acc_d = sum(ans_decoy[u] == labels[u] for u in ud)
    changed = sum(ans_true[u] != ans_decoy[u] for u in ud)
    answers = [ans_true[u] for u in ut]
    maj = max(Counter(answers).values()) if answers else 0
    by_class = {}
    for lab in sorted(set(labels[u] for u in ut)):
        us = [u for u in ut if labels[u] == lab]
        by_class[lab] = f"{sum(ans_true[u] == lab for u in us)}/{len(us)}"
    return {"n_true": len(ut), "acc_true": acc_t, "n_pairs": len(ud), "acc_true_pairs": acc_t_pairs,
            "acc_decoy": acc_d, "changed": changed, "majority": maj, "majority_answer": Counter(answers).most_common(1)[0][0] if answers else None,
            "p_vs_half": binom_p(acc_t, len(ut)), "by_class": by_class,
            "unparsed_true": sum(ans_true[u] is None for u in ut)}


def model_p1(key):
    rows = {}
    for f in sorted((OUT / key).glob("rows_*.jsonl")):
        r, _ = load_rows(f)
        rows.update(r)
    jobs = {}
    for f in sorted((OUT / key).glob("jobs_*.json")):
        for j in json.loads(f.read_text()):
            jobs[j["key"]] = j
    out = {}
    for task in TASKS:
        at, ad, lab = {}, {}, {}
        n_json = n_tot = n_trunc = n_err = 0
        for k, j in jobs.items():
            if j["probe"] != "p1" or j["task"] != task or j["cond"] == "blank":
                continue
            r = rows.get(k)
            if r is None:
                continue
            n_tot += 1
            n_err += bool(r.get("error"))
            n_trunc += bool(r.get("output_cap_reached"))
            a, fj = norm(task, r.get("text"))
            n_json += fj
            lab[j["uid"]] = j["label"]
            (at if j["cond"] == "true" else ad)[j["uid"]] = a
        if not at:
            continue
        m = p1_metrics(at, ad, lab)
        m.update(calls=n_tot, json_rate=round(n_json / max(1, n_tot), 3), truncated=n_trunc, errors=n_err)
        blanks = [norm(task, rows[k].get("text"))[0] for k, j in jobs.items()
                  if j["probe"] == "p1" and j["task"] == task and j["cond"] == "blank" and k in rows]
        m["blank_answers"] = blanks
        out[task] = m
    return out


def gemini_p1(subsets):
    """Gemini 3 Flash on the same subjects: P8 v1 (native, detail=original) for ptx/eff_side, P1 v0 otherwise."""
    res = {}
    src = {"v0": ROOT / "runs/_scratch/sf-p1-capability-20261206/rows-google__gemini-3-flash-preview.jsonl",
           "v1": ROOT / "runs/_scratch/sf-p8-resolution-20261206/v1_native_orig/rows-google__gemini-3-flash-preview.jsonl"}
    for var, path in src.items():
        rows, _ = load_rows(path)
        for task in TASKS:
            at, ad, lab = {}, {}, {}
            for k, r in rows.items():
                c = r["context"]
                if c.get("task") != task or c.get("cond") not in ("true", "decoy"):
                    continue
                uid = c["uid"]
                if uid not in subsets[task]["true"]:
                    continue
                if c["cond"] == "decoy" and uid not in subsets[task]["pairs"]:
                    continue
                lab[uid] = c["label"]
                (at if c["cond"] == "true" else ad)[uid] = norm(task, r.get("text"))[0]
            if at:
                res.setdefault(var, {})[task] = p1_metrics(at, ad, lab)
    return res


def subsets_from_jobs(key="qwen25vl32b"):
    jobs = json.loads((OUT / key / "jobs_phase1.json").read_text())
    s = {t: {"true": set(), "pairs": set()} for t in TASKS}
    for j in jobs:
        if j["probe"] == "p1" and j["cond"] in ("true", "decoy"):
            s[j["task"]]["true" if j["cond"] == "true" else "pairs"].add(j["uid"])
    return s


def p7_metrics(rows_by_kind):
    """rows_by_kind: kind -> uid -> (answer, label)."""
    out = {}
    o, f = rows_by_kind.get("orig", {}), rows_by_kind.get("flip", {})
    om, fm = rows_by_kind.get("masked", {}), rows_by_kind.get("flip_masked", {})
    opp = {"left": "right", "right": "left"}

    def flips(a, b):
        us = [u for u in a if u in b]
        return sum(1 for u in us if a[u][0] in opp and b[u][0] == opp[a[u][0]]), len(us)
    out["flip_raw"] = flips(o, f)
    out["flip_masked"] = flips(om, fm)
    out["acc_orig"] = (sum(a == l for a, l in o.values()), len(o))
    out["orig_answers"] = dict(Counter(a for a, _ in o.values()))
    return out


def model_p7(key):
    rows = {}
    for f in sorted((OUT / key).glob("rows_*.jsonl")):
        rows.update(load_rows(f)[0])
    jobs = [j for f in sorted((OUT / key).glob("jobs_*.json")) for j in json.loads(f.read_text()) if j["probe"] == "p7"]
    if not jobs or not any(j["key"] in rows for j in jobs):
        return None
    by = {}
    for j in jobs:
        if j["key"] in rows:
            by.setdefault(j["kind"], {})[j["uid"]] = (norm("eff_side", rows[j["key"]].get("text"))[0], j["label"])
    return p7_metrics(by)


def gemini_p7(uids):
    rows, _ = load_rows(ROOT / "runs/_scratch/sf-p6p7-crops-flip-20261206/rows-google__gemini-3-flash-preview.jsonl")
    by = {}
    for k, r in rows.items():
        c = r["context"]
        if c.get("probe") == "p7" and c["uid"] in uids:
            by.setdefault(c["kind"], {})[c["uid"]] = (norm("eff_side", r.get("text"))[0], c["label"])
    return p7_metrics(by)


def p4_metrics(ans):
    """ans: (cond, case) -> {order: answer}; case right if original picked in both orders."""
    out = {}
    for cond in ("text", "true", "decoy"):
        cases = {c for (cd, c) in ans if cd == cond}
        both = sum(1 for c in cases if ans[(cond, c)].get("orig_A") == "A" and ans[(cond, c)].get("orig_B") == "B")
        out[cond] = (both, len(cases))
    return out


def model_p4(key):
    rows = {}
    for f in sorted((OUT / key).glob("rows_*.jsonl")):
        rows.update(load_rows(f)[0])
    jobs = [j for f in sorted((OUT / key).glob("jobs_*.json")) for j in json.loads(f.read_text()) if j["probe"] == "p4"]
    if not jobs or not any(j["key"] in rows for j in jobs):
        return None, None
    ans, fam = {}, {}
    for j in jobs:
        if j["key"] in rows:
            ans.setdefault((j["cond"], j["case"]), {})[j["order"]] = norm("ab", rows[j["key"]].get("text"))[0]
            fam[j["case"]] = j["family"]
    return p4_metrics(ans), {c for (_, c) in ans}


def gemini_p4(cases):
    rows, _ = load_rows(ROOT / "runs/_scratch/sf-p4-contrastive-20261206/rows-google__gemini-3-flash-preview.jsonl")
    ans = {}
    for k, r in rows.items():
        c = r["context"]
        if c["case"] in cases and c["cond"] in ("text", "true", "decoy"):
            ans.setdefault((c["cond"], c["case"]), {})[c["order"]] = norm("ab", r.get("text"))[0]
    return p4_metrics(ans)


def main():
    subsets = subsets_from_jobs()
    summary = {"subsets": {t: {"n_true": len(v["true"]), "n_pairs": len(v["pairs"])} for t, v in subsets.items()},
               "gemini": gemini_p1(subsets), "models": {}}
    p7_uids = {j["uid"] for j in json.loads((OUT / "qwen25vl32b/jobs_phase1.json").read_text())
               if j["probe"] == "p1" and j["task"] == "eff_side" and j["cond"] == "true"}
    summary["gemini_p7"] = gemini_p7(p7_uids)
    for key in MODELS:
        if not (OUT / key).exists() or not list((OUT / key).glob("rows_*.jsonl")):
            continue
        m = {"p1": model_p1(key), "p7": model_p7(key)}
        p4, cases = model_p4(key)
        m["p4"] = p4
        if cases:
            summary["gemini_p4"] = gemini_p4(cases)
        summary["models"][key] = m
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1, default=list))
    g = summary["gemini"]
    print("| model | " + " | ".join(TASKS) + " |")
    for var in ("v1", "v0"):
        cells = []
        for t in TASKS:
            x = g.get(var, {}).get(t)
            cells.append(f"{x['acc_true']}/{x['n_true']} / {x['acc_decoy']}/{x['n_pairs']} chg {x['changed']} maj {x['majority']}" if x else "-")
        print(f"| gemini {var} | " + " | ".join(cells) + " |")
    for key, m in summary["models"].items():
        cells = []
        for t in TASKS:
            x = m["p1"].get(t)
            cells.append(f"{x['acc_true']}/{x['n_true']} / {x['acc_decoy']}/{x['n_pairs']} chg {x['changed']} maj {x['majority']}({x['majority_answer']}) unp {x['unparsed_true']} json {x['json_rate']}" if x else "-")
        print(f"| {key} | " + " | ".join(cells) + " |")
        if m["p7"]:
            print("   p7", m["p7"])
        if m["p4"]:
            print("   p4", m["p4"])
    print("gemini p7", summary["gemini_p7"])
    print("gemini p4", summary.get("gemini_p4"))


if __name__ == "__main__":
    main()
