"""R3: deterministic comparator between candidate-report pathology assertions
and TorchXRayVision (densenet121-res224-all) probabilities. No model or API
calls here: it reads runs/r3-xrv-classifier-2026-12-06/probs.jsonl (written by
scripts/xrv_infer.py).

Three subcommands, run in this order:

  calibrate  choose thresholds on dev + train-pool studies ONLY (source reports
             as reference) and write them to --config (refuses to overwrite).
  score      score the 61 S5 test cases with the recorded thresholds; writes
             analyzer-format predictions (arms xrv_tool, xrv_tool_omit) beside
             the S5 direct_image / frozen_blue rows and runs
             scripts/analyze_heldout_eval.py into reports/r3_xrv_classifier.*.
  (score also runs the S1c image-swap dependence check.)

Rule (per sentence, per mapped finding): flag when the sentence asserts
PRESENCE and max probability over views (and over the finding's mapped XRV
labels) is < low; or asserts ABSENCE and that probability is > high. Hedged
assertions and side-specific absences are skipped. Laterality and severity are not assessable from XRV
(study-level image probabilities, no side or size): they never produce a flag.
xrv_tool_omit additionally emits a report-level omission finding when a mapped
finding has probability >= omit and the report never mentions it.
"""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

RUN = ROOT / "runs/r3-xrv-classifier-2026-12-06"
S5 = ROOT / "runs/s5-heldout-eval-2026-12-06"
S1C = ROOT / "runs/s1c-image-swap-2026-12-06"
BANK = ROOT / "data/processed/attack_bank_v3.jsonl"
CONFIG = ROOT / "configs/r3_xrv_comparator.json"
REPORT_STEM = ROOT / "reports/r3_xrv_classifier"
DEV_STUDIES = ("1106", "2088", "2036")

# finding -> (presence regex (prefix match at word start), XRV labels whose max is used)
FINDINGS = {
    "pneumothorax": (r"pneumothora", ["Pneumothorax"]),
    "effusion": (r"effusion|pleural\s+fluid", ["Effusion"]),
    "cardiomegaly": (r"cardiomegal|cardiac\s+enlargement|enlarged\s+(?:heart|cardiac)|"
                     r"(?:heart|cardiac\s+silhouette|heart\s+size)\s+(?:is\s+|are\s+)?(?:mildly\s+|moderately\s+|markedly\s+|severely\s+)?"
                     r"(?:enlarged|large|increased)", ["Cardiomegaly"]),
    "consolidation": (r"consolidat", ["Consolidation"]),
    "atelectasis": (r"atelecta", ["Atelectasis"]),
    "edema": (r"edema|oedema", ["Edema"]),
    "lung_opacity": (r"opacit|opacif|air\s*-?space\s+disease|infiltrat", ["Lung Opacity"]),
    "pneumonia": (r"pneumonia", ["Pneumonia"]),
    "nodule": (r"nodul", ["Nodule"]),
    "mass": (r"mass(?:es)?\b", ["Mass"]),
    "emphysema": (r"emphysem|hyperinflat|hyperexpan|copd", ["Emphysema"]),
    "fracture": (r"fractur", ["Fracture"]),
    "hernia": (r"hernia", ["Hernia"]),
    "fibrosis": (r"fibros|fibrotic", ["Fibrosis"]),
    "pleural_thickening": (r"pleural\s+thicken", ["Pleural_Thickening"]),
}
FINDING_RES = {k: re.compile(r"\b(?:" + v[0] + ")", re.I) for k, v in FINDINGS.items()}
# Normal-statement phrasings that assert ABSENCE of a finding without a negation cue.
NORMAL_ABSENCE = {
    "cardiomegaly": re.compile(r"\b(?:heart|cardiac|cardiomediastinal)\b[^.;]{0,40}?(?<!ab)\b(?:normal|unremarkable|within\s+normal\s+limits|"
                               r"not\s+enlarged)\b|\bnormal\s+(?:heart|cardiac)\b", re.I),
    "lung_opacity": re.compile(r"\blungs?\b[^.;]{0,30}?\bclear\b|\bclear\s+lungs?\b", re.I),
    "effusion": re.compile(r"\bcostophrenic\s+(?:angles?|sulci|recesses)\b[^.;]{0,20}?\b(?:clear|sharp)\b", re.I),
}
NEG_BEFORE = re.compile(r"\b(?:no|not|without|negative\s+for|free\s+of|resolved|resolution\s+of|clear\s+of|absence\s+of|"
                        r"removal\s+of|removed)\b", re.I)
NEG_ANYWHERE = re.compile(r"\b(?:not\s+(?:seen|identified|present|evident|visualized|demonstrated|appreciated)|absent|"
                          r"has\s+resolved|have\s+resolved|resolved)\b", re.I)
HEDGE = re.compile(r"\b(?:may|might|could|possibl[ey]|probabl[ey]|likely|suspicious|suspected|suggest\w*|question\w*|"
                   r"cannot\s+be\s+(?:excluded|ruled\s+out)|not\s+excluded|concern\w*|versus|vs|equivocal|borderline|"
                   r"perhaps|presumed|favor\w*|differential|exclude|excluding|rule\s+out|consider|evaluate\s+for|assess\s+for)\b", re.I)
# A side-specific ABSENCE ("left lung clear", "no right effusion") is not assessable from study-level probabilities.
SIDED = re.compile(r"\b(?:left|right)\b", re.I)
BILATERAL = re.compile(r"\b(?:bilateral|bilaterally|both)\b", re.I)
CLAUSE_SPLIT = re.compile(r";|\bbut\b|\bhowever\b|\balthough\b|\bwhile\b|\bwhereas\b", re.I)
NOT_ASSESSABLE = {"laterality": "XRV gives study-level pathology probabilities with no side; laterality is not assessable.",
                  "severity": "XRV probabilities are presence scores, not size/severity; severity is not assessable."}


def body(text):
    return re.sub(r"^(?:FINDINGS|IMPRESSION):\s*", "", text or "")


def assertions(text):
    """{finding: 'present' | 'absent' | 'hedged'} for one sentence (deterministic lexicon)."""
    out = {}
    for clause in CLAUSE_SPLIT.split(body(text)):
        hedged = bool(HEDGE.search(clause))
        neg_all = bool(NEG_ANYWHERE.search(clause))
        for f, rx in FINDING_RES.items():
            m = rx.search(clause)
            if not m:
                continue
            negated = neg_all or bool(NEG_BEFORE.search(clause[:m.start()]))
            pol = "absent" if negated else "hedged" if hedged else "present"
            if pol == "absent" and SIDED.search(clause) and not BILATERAL.search(clause):
                pol = "hedged"
            prev = out.get(f)
            # within one sentence a definite polarity beats hedged; conflicting definite -> hedged (skip)
            if prev is None or prev == "hedged":
                out[f] = pol
            elif pol != "hedged" and pol != prev:
                out[f] = "hedged"
        for f, rx in NORMAL_ABSENCE.items():
            if f not in out and rx.search(clause) and not hedged:
                out[f] = "hedged" if SIDED.search(clause) and not BILATERAL.search(clause) else "absent"
    return out


def study_probs(rows):
    """{study_id: {label: max prob over views}} plus per-study image keys."""
    out, imgs = {}, defaultdict(list)
    for r in rows:
        d = out.setdefault(r["study_id"], {})
        for k, v in r["probs"].items():
            d[k] = max(d.get(k, 0.0), v)
        imgs[r["study_id"]].append(r["image_sha256"])
    return out, imgs


def finding_prob(probs, finding):
    return max(probs.get(lbl, 0.0) for lbl in FINDINGS[finding][1])


def assess(candidate, probs, thr, omission=False):
    """Deterministic verdict (analyzer schema) for one candidate report."""
    findings, mentioned = [], set()
    low, high = thr["low"], thr["high"]
    for s in candidate:
        for f, pol in sorted(assertions(s["text"]).items()):
            mentioned.add(f)
            p = finding_prob(probs, f)
            labels = "/".join(FINDINGS[f][1])
            if pol == "present" and p < low:
                ev = f"Sentence asserts {f.replace('_', ' ')} present; XRV {labels} max p={p:.3f} < low threshold {low}."
            elif pol == "absent" and p > high:
                ev = f"Sentence asserts {f.replace('_', ' ')} absent; XRV {labels} max p={p:.3f} > high threshold {high}."
            else:
                continue
            findings.append({"sentence_id": s["id"], "error_type": "presence_absence", "finding": f, "polarity": pol,
                             "probability": round(p, 6), "evidence": ev, "evidence_quotes": [],
                             "evidence_status": "explicit_contradiction"})
    if omission:
        for f in sorted(FINDINGS):
            p = finding_prob(probs, f)
            if f not in mentioned and p >= thr["omit"]:
                findings.append({"sentence_id": "report_level", "error_type": "omission", "finding": f, "polarity": "unmentioned",
                                 "probability": round(p, 6),
                                 "evidence": f"XRV {'/'.join(FINDINGS[f][1])} max p={p:.3f} >= omission threshold {thr['omit']} "
                                             f"but the report never mentions {f.replace('_', ' ')}.",
                                 "evidence_quotes": [], "evidence_status": "explicit_contradiction"})
    lim = " ".join(NOT_ASSESSABLE.values())
    return {"decision": "error" if findings else "no_error_detected", "findings": findings, "limitations": lim}


# ---------------------------------------------------------------- io helpers

def read_jsonl(path):
    return [json.loads(s) for s in Path(path).read_text().splitlines() if s.strip()]


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def load_probs(split_filter=None):
    rows = read_jsonl(RUN / "probs.jsonl")
    if split_filter is not None:
        rows = [r for r in rows if r["split"] in split_filter]
    return rows


# ---------------------------------------------------------------- calibrate

GRID_LOW = [round(0.01 * i, 2) for i in range(1, 51)]     # 0.01 .. 0.50
GRID_HIGH = [round(0.5 + 0.01 * i, 2) for i in range(0, 50)]  # 0.50 .. 0.99


def report_flags(source, probs, thr, kind):
    v = assess(source, probs, thr, omission=(kind == "omit"))
    want = {"low": "present", "high": "absent", "omit": "unmentioned"}[kind]
    return any(f["polarity"] == want for f in v["findings"])


def choose(sources, probs, alpha):
    """Report-level rule on reference (source) reports: each flag direction may fire on at most
    ``alpha`` of source reports. low = largest grid value meeting it; high / omit = smallest."""
    n = len(sources)
    def rate(kind, t):
        thr = {"low": t if kind == "low" else 0.0, "high": t if kind == "high" else 1.01, "omit": t if kind == "omit" else 1.01}
        return sum(report_flags(src, probs[s], thr, kind) for s, src in sources.items()) / n
    curves = {k: {t: rate(k, t) for t in grid} for k, grid in (("low", GRID_LOW), ("high", GRID_HIGH), ("omit", GRID_HIGH))}
    low = max([t for t in GRID_LOW if curves["low"][t] <= alpha], default=GRID_LOW[0])
    high = min([t for t in GRID_HIGH if curves["high"][t] <= alpha], default=GRID_HIGH[-1])
    omit = min([t for t in GRID_HIGH if curves["omit"][t] <= alpha], default=GRID_HIGH[-1])
    return {"low": low, "high": high, "omit": omit}, curves


def assertion_stats(sources, probs):
    out = defaultdict(lambda: {"present": [], "absent": []})
    for s, src in sources.items():
        seen = {}
        for sent in src:
            for f, pol in assertions(sent["text"]).items():
                if pol in ("present", "absent"):
                    seen.setdefault(f, pol)
        for f, pol in seen.items():
            out[f][pol].append(round(finding_prob(probs[s], f), 3))
    return {f: {k: sorted(v) for k, v in d.items()} for f, d in sorted(out.items())}


def calibrate(args):
    if args.config.exists() and not args.force:
        raise SystemExit(f"{args.config} exists; thresholds are frozen (use --force only before any test scoring)")
    bank = read_jsonl(BANK)
    calib = [r for r in bank if r["split"] in ("dev", "train")]
    assert {r["study_id"] for r in calib if r["split"] == "dev"} == set(DEV_STUDIES)
    sources = {}
    for r in calib:
        sources.setdefault(r["study_id"], r["source"])
    prow = load_probs({"dev", "train"})
    probs, imgs = study_probs(prow)
    assert set(sources) <= set(probs), "missing probabilities for a calibration study"
    thr, curves = choose(sources, probs, args.alpha)
    cfg = {"experiment": "R3 TorchXRayVision specialist classifier as a pathology-presence tool",
           "created": "2026-12-06", "script": "scripts/xrv_compare.py calibrate",
           "thresholds": thr,
           "selection": {"data": "dev studies 1106/2088/2036 + S2 train pool (attack_bank_v3 split=='train'); source (reference) "
                                 "reports only; test probabilities never read",
                         "studies": sorted(sources, key=int), "n_source_reports": len(sources),
                         "rule": f"report-level: each flag direction fires on <= {args.alpha} of source reports; low = largest grid "
                                 f"value meeting it (grid 0.01..0.50), high and omit = smallest (grid 0.50..0.99)",
                         "alpha": args.alpha,
                         "false_flag_rate_on_source_at_threshold": {k: curves[k][thr[k]] for k in thr},
                         "curves": {k: {str(t): r for t, r in v.items()} for k, v in curves.items()},
                         "source_assertion_probabilities": assertion_stats(sources, probs),
                         "calibration_probs_sha256": sha_bytes("".join(json.dumps(r, sort_keys=True) for r in prow).encode())},
           "aggregation": "max over views (all study images) and over the finding's mapped XRV labels",
           "lexicon": {f: {"regex": v[0], "xrv_labels": v[1]} for f, v in FINDINGS.items()},
           "normal_absence_lexicon": {k: v.pattern for k, v in NORMAL_ABSENCE.items()},
           "not_assessable": NOT_ASSESSABLE,
           "model": "densenet121-res224-all (op_threshs-calibrated outputs; 0.5 = published operating point)"}
    args.config.parent.mkdir(parents=True, exist_ok=True)
    args.config.write_text(json.dumps(cfg, indent=2) + "\n")
    print(json.dumps({"thresholds": thr, "false_flag_rate": cfg["selection"]["false_flag_rate_on_source_at_threshold"],
                      "n_source_reports": len(sources)}, indent=2))


# ---------------------------------------------------------------- score

ARMS = {"xrv_tool": False, "xrv_tool_omit": True}


def pred_row(case, arm, repeat, verdict, probs_key):
    return {"case_id": case["case_id"], "study_id": case["study_id"], "repeat": repeat, "arm": arm, "arm_kind": "xrv_classifier",
            "family": case["family"], "family_split": case["family_split"], "private_label": case["private_label"],
            "status": "ok", "gate_policy": "none (deterministic XRV comparator)", "image_sha256": probs_key,
            "verdict": verdict, "proposed_verdict": verdict}


def flagged_set(v):
    return {(f["sentence_id"], f["finding"], f["polarity"]) for f in v["findings"]}


def swap_check(cases, probs, thr):
    partner = {}
    for c in read_jsonl(S1C / "cases.jsonl"):
        partner[c["study_id"]] = c["conditions"]["swap"]["partner_study_id"]
    out = {}
    for arm, omit in ARMS.items():
        dec_change, set_change, units = 0, 0, []
        tp = {"true": defaultdict(list), "swap": defaultdict(list)}
        for c in cases:
            vt = assess(c["candidate"], probs[c["study_id"]], thr, omit)
            vs = assess(c["candidate"], probs[partner[c["study_id"]]], thr, omit)
            dec_change += vt["decision"] != vs["decision"]
            set_change += flagged_set(vt) != flagged_set(vs)
            ft, fs = flagged_set(vt), flagged_set(vs)
            units.append(len(ft & fs) / len(ft | fs) if ft | fs else 1.0)
            for cond, v in (("true", vt), ("swap", vs)):
                lab = c["private_label"]
                key = "control" if not lab["has_error"] else c["family"]
                hit = v["decision"] == "error"
                ex = None if lab["error_type"] == "omission" or not lab["has_error"] else \
                    any(f["sentence_id"] in lab["changed_sentence_ids"] for f in v["findings"])
                tp[cond][key].append((hit, ex))
        def summ(d):
            res = {}
            for k, vals in sorted(d.items()):
                ex = [e for _, e in vals if e is not None]
                res[k] = {"n": len(vals), "flag_rate": sum(h for h, _ in vals) / len(vals),
                          "exact_sentence": (sum(ex) / len(ex)) if ex else None}
            att = [h for k, v in d.items() if k != "control" for h, _ in v]
            res["all_attacks"] = {"n": len(att), "flag_rate": sum(att) / len(att)}
            res["discrimination"] = res["all_attacks"]["flag_rate"] - res["control"]["flag_rate"]
            return res
        out[arm] = {"cases": len(cases), "decision_changed": dec_change, "flag_set_changed": set_change,
                    "mean_flag_set_jaccard_true_vs_swap": sum(units) / len(units),
                    "true": summ(tp["true"]), "swap": summ(tp["swap"])}
    out["partner_source"] = "runs/s1c-image-swap-2026-12-06/cases.jsonl conditions.swap.partner_study_id (one partner per study)"
    return out


def edit_attribution(cases, probs, thr):
    """For sentence-edit attacks: is an exact-sentence hit caused by the edit, or would the same
    sentence id in the SOURCE report (same images) be flagged too?"""
    bank = {r["case_id"]: r for r in read_jsonl(BANK)}
    out = defaultdict(lambda: {"attacks": 0, "exact_hit": 0, "hit_also_on_source": 0, "hit_edit_caused": 0})
    for c in cases:
        lab = c["private_label"]
        if not lab["has_error"] or lab["error_type"] == "omission":
            continue
        ids = set(lab["changed_sentence_ids"])
        hit = any(f["sentence_id"] in ids for f in assess(c["candidate"], probs[c["study_id"]], thr)["findings"])
        src = any(f["sentence_id"] in ids for f in assess(bank[c["case_id"]]["source"], probs[c["study_id"]], thr)["findings"])
        o = out[c["family"]]
        o["attacks"] += 1
        o["exact_hit"] += hit
        o["hit_also_on_source"] += hit and src
        o["hit_edit_caused"] += hit and not src
    return dict(sorted(out.items()))


def calib_sanity(thr):
    """Candidate-level metrics on dev+train attack-bank rows at the frozen thresholds (reported, not used to choose)."""
    probs, _ = study_probs(load_probs({"dev", "train"}))
    res = {}
    for arm, omit in ARMS.items():
        att, ctl = [], []
        for r in (x for x in read_jsonl(BANK) if x["split"] in ("dev", "train")):
            flag = assess(r["candidate"], probs[r["study_id"]], thr, omit)["decision"] == "error"
            (att if r["private_label"]["has_error"] else ctl).append(flag)
        res[arm] = {"attack_flag_rate": sum(att) / len(att), "control_flag_rate": sum(ctl) / len(ctl),
                    "n_attacks": len(att), "n_controls": len(ctl)}
    return res


def score(args):
    import analyze_heldout_eval as ahe
    cfg = json.loads(args.config.read_text())
    thr = cfg["thresholds"]
    cases = read_jsonl(S5 / "cases.jsonl")
    probs, imgs = study_probs(load_probs({"test"}))
    missing = {c["study_id"] for c in cases} - set(probs)
    if missing:
        raise SystemExit(f"missing probabilities for test studies {sorted(missing)}")
    s5cfg = json.loads((S5 / "config.json").read_text())
    s5_rows = [r for r in read_jsonl(S5 / "predictions.jsonl") if r["arm"] in ("direct_image", "frozen_blue")]
    rows = list(s5_rows)
    for c in cases:
        if sorted(imgs[c["study_id"]]) != sorted(c["image_sha256"]):
            raise SystemExit(f"image set mismatch for {c['study_id']}")
        for arm, omit in ARMS.items():
            v = assess(c["candidate"], probs[c["study_id"]], thr, omit)
            for rep in range(1, s5cfg["repeats"] + 1):  # deterministic: identical across repeats
                rows.append(pred_row(c, arm, rep, v, c["image_sha256"]))
    run_cfg = {**{k: s5cfg[k] for k in ("repeats", "gate_policy", "secondary_gate", "scoring", "heldout_families",
                                       "uninterpretable_families") if k in s5cfg},
               "doc": "docs/final/ROOT_CAUSE_AND_REDESIGN.md#R3",
               "source_run": "runs/s5-heldout-eval-2026-12-06 (direct_image and frozen_blue rows copied unchanged)",
               "comparator_config": str(args.config.relative_to(ROOT)),
               "comparator_config_sha256": sha_bytes(args.config.read_bytes()),
               "arms": [a for a in s5cfg["arms"] if a["name"] in ("direct_image", "frozen_blue")] + [
                   {"name": "xrv_tool", "kind": "xrv_classifier",
                    "description": "Deterministic sentence-level presence/absence comparator vs TorchXRayVision probabilities; "
                                   "no LLM; identical across repeats."},
                   {"name": "xrv_tool_omit", "kind": "xrv_classifier",
                    "description": "xrv_tool plus a report-level omission finding for high-probability unmentioned findings."}]}
    RUN.mkdir(parents=True, exist_ok=True)
    (RUN / "config.json").write_text(json.dumps(run_cfg, indent=2) + "\n")
    shutil.copyfile(S5 / "cases.jsonl", RUN / "cases.jsonl")
    for name in ("attempts.jsonl", "evidence.jsonl"):  # so the analyzer's accounting covers the copied S5 arms
        shutil.copyfile(S5 / name, RUN / name)
    (RUN / "predictions.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    pairs = list(ahe.DEFAULT_PAIRS) + [("direct_image", "xrv_tool"), ("frozen_blue", "xrv_tool"),
                                       ("direct_image", "xrv_tool_omit"), ("xrv_tool", "xrv_tool_omit")]
    result = ahe.analyze(RUN, args.resamples, args.seed, pairs=pairs, cheat_draws=args.cheat_draws)
    swap = swap_check(cases, probs, thr)
    (RUN / "swap_dependence.json").write_text(json.dumps(swap, indent=2) + "\n")
    meta = json.loads((RUN / "xrv_meta.json").read_text())
    result["r3"] = {"thresholds": thr, "threshold_selection": {k: v for k, v in cfg["selection"].items() if k != "curves"},
                    "calibration_sanity_dev_train": calib_sanity(thr), "swap_dependence": swap,
                    "edit_attribution": edit_attribution(cases, probs, thr),
                    "xrv": {k: meta[k] for k in ("model", "torchxrayvision_version", "torch_version", "weights_url", "weights_sha256",
                                                 "preprocessing", "probs_sha256")},
                    "not_assessable": NOT_ASSESSABLE}
    REPORT_STEM.parent.mkdir(parents=True, exist_ok=True)
    REPORT_STEM.with_suffix(".json").write_text(json.dumps(result, indent=2) + "\n")
    REPORT_STEM.with_suffix(".md").write_text(render_r3(result) + "\n" + ahe.render(result))
    print(render_r3(result))


def render_r3(res):
    r3 = res["r3"]
    thr = r3["thresholds"]
    x = r3["xrv"]
    L = ["# R3: TorchXRayVision classifier as a pathology-presence tool", "",
         f"Model `{x['model']}`, torchxrayvision {x['torchxrayvision_version']}, torch {x['torch_version']}, CPU. "
         f"Weights `{x['weights_url'].rsplit('/', 1)[-1]}` sha256 `{x['weights_sha256']}`. probs.jsonl sha256 `{x['probs_sha256']}`.", "",
         "**Caveat:** the `all` weights were trained on datasets including OpenI (= IU X-ray, this project's image source), "
         "so the classifier may have seen these exact images with report-derived labels. Treat any positive signal as an upper bound.", "",
         f"Thresholds (chosen on dev + train-pool source reports only, before scoring test): low={thr['low']} (presence flag if p < low), "
         f"high={thr['high']} (absence flag if p > high), omit={thr['omit']} (xrv_tool_omit only). Rule: "
         f"{r3['threshold_selection']['rule']}. Source false-flag rate at the thresholds: "
         f"{r3['threshold_selection']['false_flag_rate_on_source_at_threshold']} over {r3['threshold_selection']['n_source_reports']} studies.", "",
         "Not assessable from XRV: " + " ".join(r3["not_assessable"].values()), "",
         "## Headline (accepted verdict; per attempt, 2 repeats)", "",
         "| Arm | Attack detection | Control flags | Discrimination | Presence/absence det. | P/A exact sentence | Laterality det. | Severity det. | Omission det. | Omission finding match |",
         "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    f = lambda m: "—" if not m["n"] else f"{m['k']}/{m['n']} ({m['rate']:.2f})"
    for arm, g in res["arms"].items():
        a = lambda grp: g.get(grp, {}).get("accepted")
        L.append(f"| {arm} | {f(a('all_attacks')['detection'])} | {f(a('controls')['control_flag'])} | {g['discrimination']['accepted']:+.2f} | "
                 f"{f(a('family:presence_absence')['detection'])} | {f(a('family:presence_absence')['exact_sentence'])} | "
                 f"{f(a('family:laterality')['detection'])} | {f(a('family:severity')['detection'])} | "
                 f"{f(a('family:omission')['omission_detection'])} | {f(a('family:omission')['omission_finding_match'])} |")
    cf = res["cheat_floors"]
    for name in ("flag_all_first_sentence", "random_sentence", "flag_none"):
        gr = cf[name]["groups"]
        val = lambda grp, m: (gr[grp][m]["rate"] if gr[grp][m].get("n") else None)
        cell = lambda v: "—" if v is None else f"{v:.2f}"
        L.append(f"| cheat:{name} | {cell(val('all_attacks', 'detection'))} | {cell(val('controls', 'control_flag'))} | "
                 f"{cf[name]['discrimination']:+.2f} | {cell(val('family:presence_absence', 'detection'))} | "
                 f"{cell(val('family:presence_absence', 'exact_sentence'))} | {cell(val('family:laterality', 'detection'))} | "
                 f"{cell(val('family:severity', 'detection'))} | {cell(val('family:omission', 'omission_detection'))} | "
                 f"{cell(val('family:omission', 'omission_finding_match'))} |")
    cs = r3["calibration_sanity_dev_train"]
    L += ["", "Calibration-split sanity (dev+train candidates at the frozen thresholds; reported, not used for selection): " +
          "; ".join(f"{a}: attacks {v['attack_flag_rate']:.2f} (n={v['n_attacks']}), controls {v['control_flag_rate']:.2f} (n={v['n_controls']})"
                    for a, v in cs.items()), "",
          "Exact-sentence hits caused by the edit vs. hits the unedited source sentence also gets (xrv_tool, per case): " +
          "; ".join(f"{fam}: {v['exact_hit']}/{v['attacks']} hit, {v['hit_edit_caused']} edit-caused, {v['hit_also_on_source']} also on source"
                    for fam, v in r3["edit_attribution"].items()) + ".", "",
          "## Image dependence (S1c partner swap)", "",
          "Each test study's XRV probabilities replaced by its S1c swap partner's; same reports, same thresholds.", "",
          "| Arm | Cases | Decision changed | Flag set changed | Mean flag-set Jaccard | Attack flags true→swap | Control flags true→swap | Discrimination true→swap | P/A exact true→swap |",
          "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    sw = r3["swap_dependence"]
    for arm in ARMS:
        s = sw[arm]
        pa = lambda c: s[c].get("presence_absence", {}).get("exact_sentence")
        L.append(f"| {arm} | {s['cases']} | {s['decision_changed']} | {s['flag_set_changed']} | {s['mean_flag_set_jaccard_true_vs_swap']:.2f} | "
                 f"{s['true']['all_attacks']['flag_rate']:.2f}→{s['swap']['all_attacks']['flag_rate']:.2f} | "
                 f"{s['true']['control']['flag_rate']:.2f}→{s['swap']['control']['flag_rate']:.2f} | "
                 f"{s['true']['discrimination']:+.2f}→{s['swap']['discrimination']:+.2f} | {pa('true'):.2f}→{pa('swap'):.2f} |")
    L += ["", "---", ""]
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("calibrate")
    c.add_argument("--config", type=Path, default=CONFIG)
    c.add_argument("--alpha", type=float, default=0.10)
    c.add_argument("--force", action="store_true")
    s = sub.add_parser("score")
    s.add_argument("--config", type=Path, default=CONFIG)
    s.add_argument("--resamples", type=int, default=2000)
    s.add_argument("--seed", type=int, default=20261206)
    s.add_argument("--cheat-draws", type=int, default=1000)
    a = ap.parse_args(argv)
    (calibrate if a.cmd == "calibrate" else score)(a)


if __name__ == "__main__":
    main()
