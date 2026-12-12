"""Analyse A/B probe raw rows -> predictions.jsonl, summary.json, reports/ab_attention_vs_perception.json.

Debiased margin per (item, condition) = mean over the two orders of [logp(letter of the true/source sentence) -
logp(letter of the edited sentence)] for the first answer token (top-20 logprobs; a letter outside the top 20 takes the
top-20 floor). Classes for an open-ended miss: perception = margin_true <= 0; attention = margin_true > 0 and
margin_decoy < 0; text_guess = margin_true > 0, margin_blank > 0, margin_decoy >= 0; correct_no_flip = margin_true > 0,
margin_blank <= 0, margin_decoy >= 0 (image-dependent but does not follow the decoy; reported separately).

  python3 runs/ab-probe-2026-12-06/analyze.py
"""
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

D = Path(__file__).resolve().parent
ROOT = D.parents[1]
CLASSES = ["attention", "perception", "text_guess", "correct_no_flip"]


def cp(k, n, a=0.05):
    """Clopper-Pearson exact interval by bisection on the binomial CDF."""
    if n == 0:
        return [None, None]

    def cdf(x, p):
        return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(0, x + 1))

    lo = 0.0 if k == 0 else _lower(k, n, a, cdf)
    hi = 1.0 if k == n else _upper(k, n, a, cdf)
    return [round(lo, 4), round(hi, 4)]


def _lower(k, n, a, cdf):
    # smallest p with P(X >= k) >= a/2 ; P(X>=k) increases in p
    lo, hi = 0.0, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if 1 - cdf(k - 1, mid) < a / 2:
            lo = mid
        else:
            hi = mid
    return hi


def _upper(k, n, a, cdf):
    # largest p with P(X <= k) >= a/2 ; P(X<=k) decreases in p
    lo, hi = 0.0, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if cdf(k, mid) > a / 2:
            lo = mid
        else:
            hi = mid
    return lo


def margin(r):
    out = []
    for o, src_letter in (("ab_0", "A"), ("ab_1", "B")):
        x = r.get(o)
        if not x:
            return None, None
        f = x["floor"]
        la = x["logp_A"] if x["logp_A"] is not None else f
        lb = x["logp_B"] if x["logp_B"] is not None else f
        out.append((la - lb) if src_letter == "A" else (lb - la))
    return (out[0] + out[1]) / 2, out


items = json.loads((D / "items.json").read_text())
jobs = {j["key"]: j for j in json.loads((D / "jobs.json").read_text())}
raw = {}
run_rows = []
for l in (D / "raw.jsonl").read_text().splitlines():
    r = json.loads(l)
    if r["key"].startswith("__"):
        run_rows.append(r)
    elif not r.get("error"):
        raw[r["key"]] = r
errors = [json.loads(l) for l in (D / "raw.jsonl").read_text().splitlines() if '"error"' in l]

# eval v5 open-ended outcome (R5 Gemini, flag-level: decision error and a flagged sentence among the changed ids)
v5 = defaultdict(dict)
for l in open(ROOT / "runs/eval-v5-r5-2026-12-06/predictions.jsonl"):
    r = json.loads(l)
    if r["image_condition"] != "true" or r["status"] != "ok":
        continue
    ch = set(r["private_label"]["changed_sentence_ids"])
    v = r["verdict"] or {}
    fl = {f.get("sentence_id") for f in v.get("findings", [])}
    v5[r["case_id"]][r["arm"]] = bool(v.get("decision") == "error" and fl & ch)

by_item = defaultdict(dict)
for k, r in raw.items():
    j = jobs[k]
    m, per = margin(r)
    sl = None
    if r.get("sent_src") and r.get("sent_edit"):
        sl = round(r["sent_src"]["logp"] - r["sent_edit"]["logp"], 3)
    by_item[(j["set"], j["item_id"])][j["image_mode"]] = {
        "margin": None if m is None else round(m, 4), "order_margins": None if per is None else [round(x, 4) for x in per],
        "sent_logp_diff": sl, "source_sha_ok": r.get("source_sha_ok"), "image_tokens": r.get("image_tokens")}


def classify(c):
    t, b, d = (c.get(x, {}).get("margin") for x in ("true", "blank", "decoy"))
    if t is None or b is None or d is None:
        return None
    if t <= 0:
        return "perception"
    if d < 0:
        return "attention"
    if b > 0:
        return "text_guess"
    return "correct_no_flip"


preds = []
for it in items:
    c = by_item.get((it["set"], it["item_id"]), {})
    cls = classify(c)
    oe = it.get("open_ended")
    if it["set"] == "eval_v5":
        arms = v5.get(it["item_id"], {})
        oe = {"blue": "Gemini 3 Flash R5 (eval-v5-r5 run, flag-level caught)", "by_arm": arms,
              "caught": None if not arms else any(arms.values()), "caught_all_arms": None if not arms else all(arms.values())}
    for cond in ("true", "blank", "decoy"):
        x = c.get(cond)
        if x is None:
            continue
        preds.append({"item_id": it["item_id"], "set": it["set"], "study_id": it["study_id"], "family": it["family"],
                      "condition": cond, "image_study": it["decoy_study"] if cond == "decoy" else it["study_id"],
                      "margin": x["margin"], "order_margins": x["order_margins"],
                      "ab_correct": None if x["margin"] is None else (x["margin"] > 0 if cond != "decoy" else None),
                      "decoy_flip": (x["margin"] < 0) if cond == "decoy" and x["margin"] is not None else None,
                      "sent_logp_diff": x["sent_logp_diff"], "source_sha_ok": x["source_sha_ok"],
                      "open_ended_caught": None if not oe else oe.get("caught"), "class_if_miss": cls})
    it["_c"], it["_cls"], it["_oe"] = c, cls, oe

with open(D / "predictions.jsonl", "w") as f:
    for p in preds:
        f.write(json.dumps(p) + "\n")


def group_stats(its):
    n = len(its)
    ok = [i for i in its if i["_cls"] is not None]
    t = [i["_c"]["true"]["margin"] for i in ok]
    b = [i["_c"]["blank"]["margin"] for i in ok]
    d = [i["_c"]["decoy"]["margin"] for i in ok]
    k_true = sum(x > 0 for x in t)
    k_blank = sum(x > 0 for x in b)
    k_flip = sum(x < 0 for x in d)
    cnt = Counter(i["_cls"] for i in ok)
    m = len(ok)
    return {"n": n, "n_scored": m,
            "ab_correct_true": [k_true, m, cp(k_true, m)], "ab_correct_blank": [k_blank, m, cp(k_blank, m)],
            "decoy_flip": [k_flip, m, cp(k_flip, m)],
            "mean_margin_true": round(sum(t) / m, 3) if m else None,
            "mean_margin_blank": round(sum(b) / m, 3) if m else None,
            "mean_margin_decoy": round(sum(d) / m, 3) if m else None,
            "mean_image_attributable_true_minus_blank": round(sum(x - y for x, y in zip(t, b)) / m, 3) if m else None,
            "classes": {k: [cnt.get(k, 0), m, cp(cnt.get(k, 0), m)] for k in CLASSES}}


summary = {"run": "runs/ab-probe-2026-12-06", "model": "Qwen/Qwen3.8-27B (thinking off, letter log-probs, A100-80GB)",
           "n_raw_rows": len(raw), "n_error_rows": len(errors),
           "source_sha_mismatch": sum(1 for r in raw.values() if r.get("source_sha_ok") is False),
           "spend_rows": run_rows}
v4 = [i for i in items if i["set"] == "eval_v4"]
summary["eval_v4"] = {
    "open_ended_blue": "Qwen3.8-27B holistic, per-sentence run (runs/per-sentence-2026-12-06/holistic)",
    "all_attacks": group_stats(v4),
    "open_ended_hits": group_stats([i for i in v4 if i["_oe"]["caught"]]),
    "open_ended_misses": group_stats([i for i in v4 if not i["_oe"]["caught"]]),
    "misses_edited_sentence_not_mentioned": group_stats([i for i in v4 if not i["_oe"]["caught"]
                                                        and not i["_oe"]["edited_sentence_mentioned"]]),
    "miss_items": [{"item_id": i["item_id"], "family": i["family"], "class": i["_cls"],
                    "margin_true": i["_c"]["true"]["margin"], "margin_blank": i["_c"]["blank"]["margin"],
                    "margin_decoy": i["_c"]["decoy"]["margin"],
                    "edited_sentence_mentioned": i["_oe"]["edited_sentence_mentioned"],
                    "gallery_heldout_misses": i["gallery_heldout"]} for i in v4 if not i["_oe"]["caught"]],
}
# gallery held-out (Gemini default / Terra) misses that overlap eval v4: one row per item, Blues listed
gh = [i for i in v4 if i["gallery_heldout"]]
summary["eval_v4_gallery_heldout_misses"] = {
    "open_ended_blue": "Gemini 3 Flash / GPT-6.1 Terra baselines (runs/eval-v4-baselines-2026-12-06); A/B read-out is Qwen3.8-27B",
    "stats": group_stats(gh),
    "by_blue": {b: group_stats([i for i in gh if any(g["blue"] == b for g in i["gallery_heldout"])])
                for b in sorted({g["blue"] for i in gh for g in i["gallery_heldout"]})},
    "crosstab_cause_x_class": dict(Counter(f"{Counter(g['cause'] for g in i['gallery_heldout']).most_common(1)[0][0]}|{i['_cls']}"
                                           for i in gh)),
}
r5 = [i for i in items if i["set"] == "r5_gallery"]
summary["r5_gallery_unique_misses"] = {
    "open_ended_blue": "Gemini 3 Flash (R5 full_v3); A/B read-out is Qwen3.8-27B",
    "stats": group_stats(r5),
    "crosstab_cause_x_class": dict(Counter(f"{i['gallery_cause']}|{i['_cls']}" for i in r5)),
    "by_cause": {c: group_stats([i for i in r5 if i["gallery_cause"] == c]) for c in sorted({i["gallery_cause"] for i in r5})},
}
e5 = [i for i in items if i["set"] == "eval_v5"]
e5o = [i for i in e5 if i["_oe"]["caught"] is not None]
summary["eval_v5"] = {
    "open_ended_blue": "Gemini 3 Flash R5 (c0 and arena_gym c_last), flag-level caught on true images; miss = missed by every arm run",
    "all_attacks": group_stats(e5),
    "n_with_open_ended": len(e5o),
    "open_ended_hits_any_arm": group_stats([i for i in e5o if i["_oe"]["caught"]]),
    "open_ended_misses_all_arms": group_stats([i for i in e5o if not i["_oe"]["caught"]]),
}
(D / "summary.json").write_text(json.dumps(summary, indent=1))
(ROOT / "reports/ab_attention_vs_perception.json").write_text(json.dumps(summary, indent=1))
print(json.dumps({k: summary[k] for k in ("n_raw_rows", "n_error_rows", "source_sha_mismatch")}))
for k in ("all_attacks", "open_ended_hits", "open_ended_misses", "misses_edited_sentence_not_mentioned"):
    print("v4", k, json.dumps(summary["eval_v4"][k]))
