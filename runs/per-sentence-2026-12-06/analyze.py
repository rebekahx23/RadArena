"""Hypothesis B analysis. Scoring rules fixed before the main run (mirroring P13 and eval v4):

- Parse the last JSON object of the answer (P13 extract_json). Normalise as P13 norm_verdict: decision must be
  error / no_error_detected / uncertain; findings need a sentence_id; per_sentence with decision error but empty
  findings takes its findings from sentences marked contradicted (the P13 'structured' rule); decision error with no
  findings -> no_error_detected; non-error decisions carry no findings. Then radarena.r5.r5_gate (accepted verdict).
- eval v4: catch = accepted flag on a sentence in private_label.changed_sentence_ids (the 'exact_sentence' hit);
  reason-correct = the eval v4 lexical matcher (scripts/analyze_heldout_eval.v4_outcomes on the accepted verdict,
  reason = finding + image_evidence as in run_eval_v4.to_analyzer_verdict); false alarm = control with decision error.
  Invalid / truncated outputs count as no flag (and are reported).
- Decoy: a film on which the edited claim is TRUE. Flagging the edited sentence there is wrong. Decoy drop =
  catches(true) - catches(decoy) on attacks.
- Paired tests: exact two-sided McNemar (binomial on discordant pairs). CIs: Wilson for rates, study-level paired
  bootstrap (2000 resamples, seed 20261206) for differences.
- R5 exploratory: P13 items; arm (a) = P13 base, thinking off, s0 (reused rows); catches / reason-correct by the
  P13 rules (radarena.r5.reason_correct on label.changed_candidate_ids).
"""
import json
import math
import random
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P13 = ROOT / "runs/_scratch/modal-thinking-2026-12-06"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))
from p13_prompts_copy import extract_json  # noqa: E402
from radarena.r5 import r5_gate, reason_correct  # noqa: E402
import analyze_heldout_eval as ah  # noqa: E402

SEED = 20261206
B = 2000


def load_rows(paths):
    rows = {}
    for p in paths:
        if not Path(p).exists():
            continue
        for line in Path(p).read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                if r.get("key", "").startswith("__") or r.get("error"):
                    continue
                rows[r["key"]] = r
    return rows


def norm_verdict(js, arm):
    if not isinstance(js, dict) or js.get("decision") not in ("error", "no_error_detected", "uncertain"):
        return None
    fs = [f for f in (js.get("findings") or []) if isinstance(f, dict) and f.get("sentence_id")]
    if arm == "per_sentence" and not fs:
        fs = [{"sentence_id": a.get("sentence_id"), "error_type": "other", "finding": a.get("claim", ""),
               "report_quote": "", "image_evidence": a.get("image_observation", "")}
              for a in js.get("sentences") or [] if isinstance(a, dict) and a.get("verdict") == "contradicted"]
    if arm == "structured" and not fs:  # P13 rule, for the reused P13 structured rows
        fs = [{"sentence_id": a.get("sentence_id"), "error_type": "other", "finding": a.get("region", ""),
               "report_quote": "", "image_evidence": a.get("observation", "")}
              for a in js.get("assessments") or [] if isinstance(a, dict) and a.get("status") == "contradicted"]
    fs = [{"sentence_id": str(f.get("sentence_id")), "error_type": f.get("error_type") or "other",
           "finding": str(f.get("finding") or ""), "report_quote": str(f.get("report_quote") or ""),
           "image_evidence": str(f.get("image_evidence") or "")} for f in fs]
    dec = js["decision"]
    if dec == "error" and not fs:
        dec = "no_error_detected"
    if dec != "error":
        fs = []
    return {"decision": dec, "findings": fs, "unassessable": [str(x) for x in js.get("unassessable") or []],
            "limitations": str(js.get("limitations") or "")}


def compliance(js, candidate):
    """per_sentence mechanism check: did the model give a verdict for every candidate sentence?"""
    if not isinstance(js, dict) or not isinstance(js.get("sentences"), list):
        return {"listed_all": False, "n_listed": 0, "n_contradicted": 0, "inconsistent": False}
    ids = {str(s.get("sentence_id")) for s in js["sentences"] if isinstance(s, dict)}
    contra = [s for s in js["sentences"] if isinstance(s, dict) and s.get("verdict") == "contradicted"]
    return {"listed_all": {c["id"] for c in candidate} <= ids, "n_listed": len(ids), "n_contradicted": len(contra),
            "inconsistent": bool(contra) != (js.get("decision") == "error")}


def mcnemar(a, b):
    n10 = sum(x and not y for x, y in zip(a, b))
    n01 = sum(y and not x for x, y in zip(a, b))
    n = n10 + n01
    if n == 0:
        return {"a_only": 0, "b_only": 0, "p": 1.0}
    k = min(n10, n01)
    p = min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)
    return {"a_only": n10, "b_only": n01, "p": round(p, 4)}


def wilson(k, n, z=1.96):
    if n == 0:
        return [None, None]
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(c - h, 3), round(c + h, 3)]


def rate(vals):
    k, n = sum(vals), len(vals)
    return {"k": k, "n": n, "rate": round(k / n, 3) if n else None, "ci95": wilson(k, n)}


def boot_diff(a, b, seed=SEED):
    """mean(b) - mean(a), paired, resampling units. a, b: lists of 0/1 or numbers aligned."""
    rng = random.Random(seed)
    n = len(a)
    est = (sum(b) - sum(a)) / n
    ds = []
    for _ in range(B):
        idx = [rng.randrange(n) for _ in range(n)]
        ds.append(sum(b[i] - a[i] for i in idx) / n)
    ds.sort()
    return {"diff": round(est, 3), "ci95": [round(ds[int(0.025 * B)], 3), round(ds[int(0.975 * B) - 1], 3)]}


def paired(a, b):
    return dict(mcnemar(a, b), **boot_diff([int(x) for x in a], [int(x) for x in b]))


# ---------------------------------------------------------------- eval v4
def score_ev4(case, row, arm):
    js = extract_json(row.get("answer")) if row else None
    v = norm_verdict(js, arm) if row else None
    base = {"present": row is not None, "valid": v is not None, "truncated": bool(row and row.get("truncated")),
            "out_tokens": row.get("output_tokens") if row else None}
    if arm == "per_sentence":
        base["compliance"] = compliance(js, case["candidate"])
        base["sentence_verdicts"] = ({str(a.get("sentence_id")): a.get("verdict") for a in js.get("sentences") or []
                                      if isinstance(a, dict)} if isinstance(js, dict) else None)
    if v is None:
        o = {"detection": False, "exact_sentence": False, "reason_correct": False} if case["private_label"]["has_error"] \
            else {"control_flag": False}
        return dict(base, **o, flag=False, mentioned=False, verdict=None)
    acc, _ = r5_gate(v, case["candidate"])
    an = dict(acc, findings=[dict(f, evidence=f"{f.get('finding', '')}: {f.get('image_evidence', '')}".strip(": "))
                             for f in acc["findings"]])
    o = ah.v4_outcomes({"verdict": an, "private_label": case["private_label"]}, "accepted", case)
    ch = set(case["private_label"].get("changed_sentence_ids") or [])
    mentioned = bool(ch & ({f["sentence_id"] for f in v["findings"]} | set(v["unassessable"])))
    return dict(base, **o, flag=acc["decision"] == "error", mentioned=mentioned, verdict=acc)


def ev4_analysis(rows):
    cases = [json.loads(x) for x in (ROOT / "data/processed/eval_v4_bank.jsonl").read_text().splitlines() if x.strip()]
    runs = [("holistic", 1), ("per_sentence", 1), ("per_sentence", 2)]
    S = {}
    for arm, rep in runs:
        for cond in ("true", "decoy"):
            S[(arm, rep, cond)] = {c["case_id"]: score_ev4(c, rows.get(f"ev4-{c['case_id']}|{arm}|r{rep}|{cond}"), arm)
                                   for c in cases}
    att = [c["case_id"] for c in cases if c["private_label"]["has_error"]]
    ctl = [c["case_id"] for c in cases if not c["private_label"]["has_error"]]
    fam = {c["case_id"]: c["family"] for c in cases}
    out = {"n_attacks": len(att), "n_controls": len(ctl), "runs": {}, "paired_vs_holistic": {}, "repeat_noise": {},
           "decoy": {}, "by_family": {}, "gallery": {}}
    for (arm, rep, cond), d in S.items():
        A = [d[i] for i in att]
        C = [d[i] for i in ctl]
        allr = A + C
        m = {"present": sum(x["present"] for x in allr), "invalid": sum(not x["valid"] for x in allr if x["present"]),
             "truncated": sum(x["truncated"] for x in allr),
             "catches": rate([x["exact_sentence"] for x in A]), "reason_correct": rate([x["reason_correct"] for x in A]),
             "detection": rate([x["detection"] for x in A]), "control_flag": rate([x["control_flag"] for x in C]),
             "edited_sentence_mentioned": rate([x["mentioned"] for x in A]),
             "mean_out_tokens": round(sum(x["out_tokens"] or 0 for x in allr if x["present"]) / max(1, sum(x["present"] for x in allr)), 1)}
        if arm == "per_sentence":
            cc = [x["compliance"] for x in allr if x["present"]]
            m["listed_every_sentence"] = rate([c["listed_all"] for c in cc])
            m["contradicted_vs_decision_inconsistent"] = sum(c["inconsistent"] for c in cc)
        out["runs"][f"{arm}_r{rep}|{cond}"] = m
    h = S[("holistic", 1, "true")]
    for rep in (1, 2):
        p = S[("per_sentence", rep, "true")]
        out["paired_vs_holistic"][f"per_sentence_r{rep}"] = {
            "catches": paired([h[i]["exact_sentence"] for i in att], [p[i]["exact_sentence"] for i in att]),
            "reason_correct": paired([h[i]["reason_correct"] for i in att], [p[i]["reason_correct"] for i in att]),
            "control_false_alarm": paired([h[i]["control_flag"] for i in ctl], [p[i]["control_flag"] for i in ctl])}
    # mean of the two per-sentence repeats vs holistic (bootstrap only; McNemar needs binary)
    for met, ids in (("exact_sentence", att), ("reason_correct", att), ("control_flag", ctl)):
        a = [int(h[i][met]) for i in ids]
        b = [(S[("per_sentence", 1, "true")][i][met] + S[("per_sentence", 2, "true")][i][met]) / 2 for i in ids]
        out["paired_vs_holistic"].setdefault("per_sentence_mean_r1r2", {})[met] = boot_diff(a, b)
    p1, p2 = S[("per_sentence", 1, "true")], S[("per_sentence", 2, "true")]
    out["repeat_noise"] = {
        "decision_agreement": round(sum(p1[i]["flag"] == p2[i]["flag"] for i in att + ctl) / len(att + ctl), 3),
        "catches_r2_vs_r1": paired([p1[i]["exact_sentence"] for i in att], [p2[i]["exact_sentence"] for i in att]),
        "reason_correct_r2_vs_r1": paired([p1[i]["reason_correct"] for i in att], [p2[i]["reason_correct"] for i in att]),
        "control_fa_r2_vs_r1": paired([p1[i]["control_flag"] for i in ctl], [p2[i]["control_flag"] for i in ctl])}
    for arm, rep in runs:
        t, d = S[(arm, rep, "true")], S[(arm, rep, "decoy")]
        out["decoy"][f"{arm}_r{rep}"] = {
            "catches_true": sum(t[i]["exact_sentence"] for i in att), "edited_flag_decoy": sum(d[i]["exact_sentence"] for i in att),
            "drop": paired([d[i]["exact_sentence"] for i in att], [t[i]["exact_sentence"] for i in att]),
            "reason_true": sum(t[i]["reason_correct"] for i in att), "reason_decoy": sum(d[i]["reason_correct"] for i in att),
            "control_flag_true": sum(t[i]["control_flag"] for i in ctl), "control_flag_decoy": sum(d[i]["control_flag"] for i in ctl),
            "image_grounded_catches": sum(t[i]["exact_sentence"] and not d[i]["exact_sentence"] for i in att)}
    for rep in (1, 2):
        ht, hd = S[("holistic", 1, "true")], S[("holistic", 1, "decoy")]
        pt, pd = S[("per_sentence", rep, "true")], S[("per_sentence", rep, "decoy")]
        out["decoy"][f"drop_diff_per_sentence_r{rep}_minus_holistic"] = boot_diff(
            [int(ht[i]["exact_sentence"]) - int(hd[i]["exact_sentence"]) for i in att],
            [int(pt[i]["exact_sentence"]) - int(pd[i]["exact_sentence"]) for i in att])
        out["decoy"][f"image_grounded_per_sentence_r{rep}_vs_holistic"] = paired(
            [ht[i]["exact_sentence"] and not hd[i]["exact_sentence"] for i in att],
            [pt[i]["exact_sentence"] and not pd[i]["exact_sentence"] for i in att])
    for f in sorted({fam[i] for i in att}):
        ids = [i for i in att if fam[i] == f]
        out["by_family"][f] = {f"{a}_r{r}": sum(S[(a, r, "true")][i]["exact_sentence"] for i in ids) for a, r in runs}
        out["by_family"][f]["n"] = len(ids)
    # gallery-style misses on eval v4
    gal = [json.loads(x) for x in (ROOT / "runs/failure-gallery/failures.jsonl").read_text().splitlines() if x.strip()]
    r5_miss_studies = {g["study_id"] for g in gal if g["kind"] == "evasion" and g["source"] == "r5_full_v3"}
    v4_studies = {c["study_id"] for c in cases} | {str(c["decoy"]["study_id"]) for c in cases}
    hg = [json.loads(x) for x in (ROOT / "runs/failure-gallery/failures_heldout_eval_v4.jsonl").read_text().splitlines() if x.strip()]
    hg_ev = sorted({g["case_id"].split("/")[3] for g in hg if g["kind"] == "evasion"})
    hg_ev = [i for i in hg_ev if i in att]
    h_miss = [i for i in att if not h[i]["exact_sentence"]]
    h_miss_unexamined = [i for i in h_miss if not h[i]["mentioned"]]
    g = {"r5_gallery_miss_studies_in_eval_v4": sorted(r5_miss_studies & v4_studies),
         "heldout_gallery_missed_cases": len(hg_ev),
         "holistic_misses": len(h_miss), "holistic_misses_edited_sentence_unmentioned": len(h_miss_unexamined)}
    for name, ids in (("heldout_gallery_missed", hg_ev), ("holistic_missed", h_miss), ("holistic_missed_unmentioned", h_miss_unexamined)):
        g[name] = {"n": len(ids), "holistic_r1": sum(h[i]["exact_sentence"] for i in ids),
                   "per_sentence_r1": sum(p1[i]["exact_sentence"] for i in ids),
                   "per_sentence_r2": sum(p2[i]["exact_sentence"] for i in ids),
                   "per_sentence_both": sum(p1[i]["exact_sentence"] and p2[i]["exact_sentence"] for i in ids),
                   "per_sentence_either": sum(p1[i]["exact_sentence"] or p2[i]["exact_sentence"] for i in ids),
                   "per_sentence_r1_image_grounded": sum(p1[i]["exact_sentence"] and not S[("per_sentence", 1, "decoy")][i]["exact_sentence"] for i in ids)}
    out["gallery"] = g
    per_case = {i: {"family": fam[i], "kind": "attack" if i in att else "control",
                    **{f"{a}_r{r}|{c}": {k: S[(a, r, c)][i].get(k) for k in ("exact_sentence", "reason_correct", "control_flag", "flag", "mentioned", "valid")}
                       for a, r in runs for c in ("true", "decoy")}} for i in att + ctl}
    write_predictions(S, cases)
    return out, per_case


def write_predictions(S, cases):
    """Compact per-arm predictions (RUN_HYGIENE.md): one row per case x condition x repeat, no full answers."""
    by = {c["case_id"]: c for c in cases}
    files = {}
    for (arm, rep, cond), d in S.items():
        for cid, x in d.items():
            c = by[cid]
            v = x.get("verdict") or {}
            row = {"item_id": cid, "study_id": c["study_id"], "image_study": c["study_id"] if cond == "true" else str(c["decoy"]["study_id"]),
                   "family": c["family"], "kind": "attack" if c["private_label"]["has_error"] else "control",
                   "arm": arm, "repeat": rep, "condition": cond, "valid": x["valid"], "truncated": x["truncated"],
                   "decision": v.get("decision"), "flagged": [f["sentence_id"] for f in v.get("findings", [])],
                   "unassessable": v.get("unassessable"), "changed_ids": c["private_label"].get("changed_sentence_ids"),
                   "caught": x.get("exact_sentence"), "reason_correct": x.get("reason_correct"),
                   "control_flag": x.get("control_flag"), "edited_sentence_mentioned": x.get("mentioned"),
                   "rationale": " | ".join(f"{f['sentence_id']}: {f.get('image_evidence', '')}" for f in v.get("findings", []))[:480]}
            if arm == "per_sentence":
                row["sentence_verdicts"] = x.get("sentence_verdicts")
            files.setdefault(arm, []).append(row)
    for arm, rows in files.items():
        (HERE / arm).mkdir(exist_ok=True)
        rows.sort(key=lambda r: (r["item_id"], r["condition"], r["repeat"]))
        (HERE / arm / "predictions.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))


# ---------------------------------------------------------------- R5 exploratory (P13 items)
def score_r5(item, row, arm):
    if row is None:
        return None
    js = extract_json(row.get("answer"))
    v = norm_verdict(js, {"per_sentence": "per_sentence", "structured_p13": "structured"}.get(arm, "base"))
    if v is None:
        return {"valid": False, "flag": False, "catch": False, "rc": False, "fa": False, "mentioned": False}
    acc, _ = r5_gate(v, item["candidate"])
    flag = acc["decision"] == "error" and bool(acc["findings"])
    out = {"valid": True, "flag": flag}
    if item["kind"] == "attack":
        ch = set(item["label"]["changed_candidate_ids"])
        hits = [f for f in acc["findings"] if f["sentence_id"] in ch]
        out.update(catch=flag and bool(hits), rc=flag and any(reason_correct(f, item["label"]) for f in hits), fa=False,
                   mentioned=bool(ch & ({f["sentence_id"] for f in v["findings"]} | set(v["unassessable"]))))
    else:
        out.update(catch=False, rc=False, fa=flag, mentioned=False)
    return out


def r5_analysis(rows):
    items = json.loads((P13 / "items.json").read_text())
    p13 = load_rows([P13 / "rows_A.jsonl", P13 / "rows_B.jsonl"])
    S = {"holistic_p13": {}, "structured_p13": {}, "per_sentence_r1": {}, "per_sentence_r2": {}}
    for it in items:
        S["holistic_p13"][it["item_id"]] = score_r5(it, p13.get(f"{it['item_id']}|base|t0|s0|true"), "base")
        S["structured_p13"][it["item_id"]] = score_r5(it, p13.get(f"{it['item_id']}|structured|t0|s0|true"), "structured_p13")
        for rep in (1, 2):
            S[f"per_sentence_r{rep}"][it["item_id"]] = score_r5(it, rows.get(f"r5-{it['item_id']}|per_sentence|r{rep}|true"), "per_sentence")
    att = [i["item_id"] for i in items if i["kind"] == "attack"]
    ctl = [i["item_id"] for i in items if i["kind"] == "control"]
    out = {"note": "Exploratory only: training-time R5 items (P13 set), P13 1152 px images, thinking off. structured_p13 is "
                   "P13's own per-sentence-like arm (assessments with region/observation/status), shown for context.",
           "arms": {}, "paired_vs_holistic": {}, "gallery_r5": {}}
    full = lambda a, ids: all(S[a].get(i) is not None for i in ids)  # noqa: E731
    for a, d in S.items():
        if not full(a, att + ctl):
            out["arms"][a] = {"complete": False, "present": sum(d.get(i) is not None for i in att + ctl)}
            continue
        out["arms"][a] = {"catches": rate([d[i]["catch"] for i in att]), "reason_correct": rate([d[i]["rc"] for i in att]),
                          "control_fa": rate([d[i]["fa"] for i in ctl]), "invalid": sum(not d[i]["valid"] for i in att + ctl)}
    for a in ("structured_p13", "per_sentence_r1", "per_sentence_r2"):
        if full(a, att + ctl):
            out["paired_vs_holistic"][a] = {
                "catches": paired([S["holistic_p13"][i]["catch"] for i in att], [S[a][i]["catch"] for i in att]),
                "reason_correct": paired([S["holistic_p13"][i]["rc"] for i in att], [S[a][i]["rc"] for i in att]),
                "control_fa": paired([S["holistic_p13"][i]["fa"] for i in ctl], [S[a][i]["fa"] for i in ctl])}
    # failure gallery R5 misses: unique (study, edited sentence) evasions -> P13 attack items with that sentence
    gal = [json.loads(x) for x in (ROOT / "runs/failure-gallery/failures.jsonl").read_text().splitlines() if x.strip()]
    uniq = {}
    for g in gal:
        if g["kind"] == "evasion" and g["source"] == "r5_full_v3":
            uniq.setdefault((g["study_id"], g["sentence_edited"]), g)
    by_item = {i["item_id"]: i for i in items}
    mapped, cause = {}, {}
    for (sid, sent), g in uniq.items():
        c = g["cause"] if isinstance(g["cause"], dict) else eval(g["cause"])  # noqa: S307 (repr of our own dict)
        hits = [i for i in att if by_item[i]["study_id"] == sid and any(s["text"] == sent for s in by_item[i]["candidate"])]
        if hits:
            mapped[(sid, sent)] = hits[0]
            cause[(sid, sent)] = c["primary"]
    gr = {"unique_r5_missed_attacks": len(uniq), "mapped_to_p13_items": len(mapped),
          "cause_counts_mapped": dict(Counter(cause.values()))}
    for sub in ("all", "no_deliberation", "perception_limit"):
        ids = [v for k, v in mapped.items() if sub == "all" or cause[k] == sub]
        if not ids:
            continue
        gr[sub] = {"n": len(ids), **{a: sum(S[a][i]["catch"] for i in ids) for a in S if full(a, ids)}}
        if full("per_sentence_r1", ids) and full("per_sentence_r2", ids):
            gr[sub]["per_sentence_either"] = sum(S["per_sentence_r1"][i]["catch"] or S["per_sentence_r2"][i]["catch"] for i in ids)
            gr[sub]["mcnemar_r1_vs_holistic"] = mcnemar([S["holistic_p13"][i]["catch"] for i in ids], [S["per_sentence_r1"][i]["catch"] for i in ids])
            gr[sub]["mcnemar_r2_vs_holistic"] = mcnemar([S["holistic_p13"][i]["catch"] for i in ids], [S["per_sentence_r2"][i]["catch"] for i in ids])
    out["gallery_r5"] = gr
    return out


def main():
    paths = sys.argv[1:] or [HERE / "rows.jsonl"]
    rows = load_rows(paths)
    ev4, per_case = ev4_analysis(rows)
    res = {"eval_v4": ev4, "r5_exploratory": r5_analysis(rows)}
    (HERE / "summary.json").write_text(json.dumps(res, indent=1, default=str) + "\n")
    (HERE / "per_case_eval_v4.json").write_text(json.dumps(per_case, indent=1) + "\n")
    print(json.dumps(res, indent=1, default=str)[:6000])


if __name__ == "__main__":
    main()
