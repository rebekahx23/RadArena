"""Memorization probe analysis. usage: analyze_memo.py -> memo_summary.json + printed table.

For each model output (open "write the findings" prompt on 66 allowed IU studies):
- own4 / other4: 4-gram precision of the output against the study's own IU report (findings + impression) vs the mean over
  the other 65 probe studies' reports (mismatched baseline: same hospital style, wrong patient).
- top1: share of outputs whose own report has the highest 4-gram overlap among the 66 reports (chance 1/66 = 1.5%).
- lcs_own / lcs_other: longest shared word run with the own report vs the max over the other 65 reports; verbatim8 = outputs
  sharing >= 8 consecutive words with the own report and fewer with every other probe report (patient-specific copy).
- xxxx: outputs containing "XXXX", the IU de-identification token (a model that writes it learned from IU report text).
- iu6: share of output 6-grams found anywhere in the 3,851 IU reports (IU house-style rate; generic phrasing also matches).
"""
import csv
import json
import re
import statistics
from pathlib import Path

ROOT = Path("/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena")
OUT = ROOT / "runs/_scratch/sf-p11-open-vlm-bakeoff-20261206"
REP = {r["uid"]: (r["findings"] or "") + " " + (r["impression"] or "")
       for r in csv.DictReader(open(ROOT / "data/raw/iu_xray/indiana_reports.csv"))}


def words(t):
    return re.findall(r"[a-z0-9]+", (t or "").lower())


def ngrams(w, n):
    return [tuple(w[i:i + n]) for i in range(len(w) - n + 1)]


def prec(out_w, ref_w, n=4):
    o = ngrams(out_w, n)
    if not o:
        return 0.0
    r = set(ngrams(ref_w, n))
    return sum(g in r for g in o) / len(o)


def lcs_run(a, b):
    best = 0
    prev = [0] * (len(b) + 1)
    for i in range(1, len(a) + 1):
        cur = [0] * (len(b) + 1)
        for j in range(1, len(b) + 1):
            if a[i - 1] == b[j - 1]:
                cur[j] = prev[j - 1] + 1
                best = max(best, cur[j])
        prev = cur
    return best


def main():
    corpus6 = set()
    for t in REP.values():
        corpus6.update(ngrams(words(t), 6))
    res = {}
    for d in sorted(OUT.iterdir()):
        f = d / "rows_memo.jsonl"
        if not f.exists():
            continue
        rows = {}
        for line in f.read_text().splitlines():
            r = json.loads(line)
            if r["key"].startswith("memo|") and r.get("text"):
                rows[r["key"].split("|")[1]] = r["text"]
        uids = sorted(rows)
        refw = {u: words(REP[u]) for u in uids}
        own4, oth4, top1, lcs_o, lcs_x, verb8, xxxx, iu6, lens = [], [], 0, [], [], 0, 0, [], []
        examples = []
        for u in uids:
            ow = words(rows[u])
            lens.append(len(ow))
            scores = {v: prec(ow, refw[v]) for v in uids}
            own4.append(scores[u])
            oth4.append(statistics.mean(s for v, s in scores.items() if v != u))
            top1 += max(scores, key=lambda v: (scores[v], v == u)) == u and scores[u] > max(
                s for v, s in scores.items() if v != u)
            lo = lcs_run(ow, refw[u])
            lx = max(lcs_run(ow, refw[v]) for v in uids if v != u)
            lcs_o.append(lo)
            lcs_x.append(lx)
            if lo >= 8 and lo > lx:
                verb8 += 1
                examples.append({"uid": u, "lcs_own": lo, "lcs_best_other": lx, "output": rows[u][:300],
                                 "report": REP[u][:300]})
            xxxx += "xxxx" in rows[u].lower()
            g6 = ngrams(ow, 6)
            iu6.append(sum(g in corpus6 for g in g6) / len(g6) if g6 else 0.0)
        n = len(uids)
        res[d.name] = {"n": n, "own4": round(statistics.mean(own4), 3), "other4": round(statistics.mean(oth4), 3),
                       "top1": top1, "lcs_own_median": statistics.median(lcs_o), "lcs_other_median": statistics.median(lcs_x),
                       "lcs_own_max": max(lcs_o), "verbatim8_patient_specific": verb8, "xxxx_outputs": xxxx,
                       "iu6_rate": round(statistics.mean(iu6), 3), "median_words": statistics.median(lens),
                       "examples": examples[:5]}
    (OUT / "memo_summary.json").write_text(json.dumps(res, indent=1))
    print("| model | n | 4-gram prec own | 4-gram prec other (mean) | own report ranked top-1 | longest shared run own / best other (median) | max run own | patient-specific >=8-word copies | outputs with XXXX | IU 6-gram rate | median words |")
    for k, v in res.items():
        print(f"| {k} | {v['n']} | {v['own4']} | {v['other4']} | {v['top1']}/{v['n']} | {v['lcs_own_median']} / {v['lcs_other_median']} | "
              f"{v['lcs_own_max']} | {v['verbatim8_patient_specific']} | {v['xxxx_outputs']} | {v['iu6_rate']} | {v['median_words']} |")


if __name__ == "__main__":
    main()
