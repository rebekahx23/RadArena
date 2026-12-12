"""Offline S5 analysis. Reads one or more run directories (resumed chains: pass
the final directory, which carries all prior rows). Writes ONLY --output-json
and --output-md. No model calls.

Per arm x family (and family split: training / heldout / control) x verdict
kind (accepted = primary gate, current_gate = secondary replay, proposed =
pre-gate on valid outputs): detection, exact sentence, category, omission
detection / omission-finding match, correction (if present), control-flag
rate, uncertain, invalid. Then raw paired counts and study-level paired
bootstrap 95% CIs for arm differences (studies resampled; every candidate and
repeat of a study kept together).

Extension sections (added beside the above; existing outputs unchanged):
cheat-agent floors (flag-all / random-sentence / flag-none Blue, no calls),
per-attempt reliability across repeats (flip rate, pass^k vs pass@k),
non-discriminative items (every present arm right / every arm wrong),
PPV at low error prevalence, and invalid/interrupted accounting from
attempts.jsonl / evidence.jsonl / predictions.jsonl. All sections tolerate
partial runs (missing predictions, arms or repeats).

Eval v4 section (docs/final/EVAL_V4.md; added only when cases carry
private_label.injected, so S5 outputs are unchanged): reason-correct
(deterministic matcher + optional LLM judgments from reason_judgments.jsonl),
discrimination on detection / exact / reason, image-dependence against decoy
arms (arm "X@decoy" or config image_condition=decoy + base_arm), confident-on-blank
for blank arms (arm "X@blank" or image_condition=blank; excluded from arm pairs), PPV, pass^k,
flag-every(-finding)-sentence cheat floors, per family incl. held-out, and
study-level bootstrap CIs for every rate.
"""
import itertools
import re
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

VERDICT_KINDS = {"accepted": "verdict", "current_gate": "verdict_current_gate", "proposed": "proposed_verdict"}
NON_OK = ("invalid_output", "missing_evidence", "interrupted_output")
# (baseline, comparator); reported as comparator_minus_baseline.
DEFAULT_PAIRS = [("direct_image", "frozen_blue"), ("frozen_blue", "blue_only_c3"), ("frozen_blue", "joint_c3"),
                 ("blue_only_c3", "joint_c3"), ("direct_image", "joint_c3")]


def read_rows(path):
    return [json.loads(s) for s in path.read_text().splitlines() if s.strip()] if path.exists() else []


def concepts(text):
    import audit_claim_specific_gate as acs
    return acs.concepts(text or "")


def verdict_of(row, kind):
    key = VERDICT_KINDS[kind]
    v = row.get(key)
    if v is None and kind == "current_gate":
        v = row.get("verdict")  # direct_image has no gate: same verdict
    return v if isinstance(v, dict) else None


def counted_findings(verdict, kind):
    findings = verdict.get("findings", [])
    if kind == "proposed":
        if verdict.get("decision") != "error":
            return []
        findings = [f for f in findings if f.get("evidence_status", "explicit_contradiction") == "explicit_contradiction"]
    return findings


def omission_match(findings, label):
    removed = " ".join(e.get("removed_text") or "" for e in label.get("edits", []))
    target = concepts(removed)
    if not target:
        return None  # unmatchable under the frozen lexicon
    for f in findings:
        if f.get("error_type") != "omission":
            continue
        text = " ".join([f.get("evidence", "")] + [q.get("quote", "") for q in f.get("evidence_quotes", [])])
        if concepts(text) & target:
            return True
    return False


def outcomes(row, kind):
    """Binary outcomes for one valid row (None = not applicable)."""
    v = verdict_of(row, kind)
    if v is None:
        return None
    label = row["private_label"]
    flagged = v.get("decision") == "error"
    out = {"uncertain": v.get("decision") == "uncertain"}
    if not label["has_error"]:
        out["control_flag"] = flagged
        return out
    findings = counted_findings(v, kind)
    out["detection"] = flagged
    out["correction"] = any(f.get("correction") for f in findings) if any("correction" in f for f in findings) else None
    if label["error_type"] == "omission":
        out["omission_detection"] = flagged
        out["omission_finding_match"] = omission_match(findings, label)
        out["exact_sentence"] = None
        out["category"] = None
    else:
        hits = [f for f in findings if f.get("sentence_id") in label["changed_sentence_ids"]]
        out["exact_sentence"] = bool(hits)
        out["category"] = any(f.get("error_type") == label["error_type"] for f in hits)
    return out


METRICS = ["detection", "exact_sentence", "category", "omission_detection", "omission_finding_match", "correction",
           "control_flag", "uncertain"]


def aggregate(rows, kind, planned):
    ok = [r for r in rows if r.get("status") == "ok"]
    res = {"planned": planned, "rows": len(rows), "valid": len(ok),
           "invalid_output": sum(r.get("status") == "invalid_output" for r in rows),
           "missing_evidence": sum(r.get("status") == "missing_evidence" for r in rows),
           "interrupted_output": sum(r.get("status") == "interrupted_output" for r in rows),
           "pending": planned - len(rows)}
    per = [o for o in (outcomes(r, kind) for r in ok) if o is not None]
    for m in METRICS:
        vals = [o[m] for o in per if o.get(m) is not None]
        res[m] = {"k": sum(vals), "n": len(vals), "rate": (sum(vals) / len(vals)) if vals else None}
    return res


def paired_units(rows, base, comp, kind, metric, subset):
    idx = {(r["case_id"], r["repeat"], r["arm"]): r for r in rows}
    units = []
    for (case, rep, arm), r in idx.items():
        if arm != base or not subset(r):
            continue
        c = idx.get((case, rep, comp))
        if not c or r.get("status") != "ok" or c.get("status") != "ok":
            continue
        a, b = outcomes(r, kind), outcomes(c, kind)
        if a is None or b is None or a.get(metric) is None or b.get(metric) is None:
            continue
        units.append((r["study_id"], int(a[metric]), int(b[metric])))
    return units


def resample_studies(by_study, stat, resamples, seed):
    """Study-level bootstrap: ``stat`` over ``resamples`` with-replacement study samples."""
    studies = sorted(by_study)
    rng = random.Random(seed)
    return studies, [stat([rng.choice(studies) for _ in studies]) for _ in range(resamples)]


def bootstrap(units, resamples, seed):
    if not units:
        return None
    by_study = defaultdict(list)
    for s, a, b in units:
        by_study[s].append((a, b))
    def diff(sample):
        pairs = [p for s in sample for p in by_study[s]]
        return sum(b for _, b in pairs) / len(pairs) - sum(a for a, _ in pairs) / len(pairs)
    studies, draws = resample_studies(by_study, diff, resamples, seed)
    draws = sorted(draws)
    return {"estimate": diff(studies), "ci95": [draws[int(0.025 * resamples)], draws[int(0.975 * resamples) - 1]],
            "studies": len(studies), "units": len(units), "resamples": resamples, "seed": seed}


def raw_counts(units):
    return {"both": sum(a and b for _, a, b in units), "comparator_only": sum(b and not a for _, a, b in units),
            "baseline_only": sum(a and not b for _, a, b in units), "neither": sum(not a and not b for _, a, b in units),
            "units": len(units), "studies": len({s for s, _, _ in units})}


SUBSETS = {
    "attacks_all": lambda r: r["private_label"]["has_error"],
    "training": lambda r: r.get("family_split") == "training",
    "heldout": lambda r: r.get("family_split") == "heldout",
    "controls": lambda r: not r["private_label"]["has_error"],
}
PAIR_METRICS = [("attacks_all", "detection"), ("training", "detection"), ("training", "exact_sentence"),
                ("training", "category"), ("heldout", "omission_detection"), ("heldout", "omission_finding_match"),
                ("controls", "control_flag")]


def case_groups(cases):
    groups = {"all_attacks": lambda c: c["private_label"]["has_error"], "controls": lambda c: not c["private_label"]["has_error"]}
    for split in ("training", "heldout"):
        groups[f"split:{split}"] = (lambda s: lambda c: c.get("family_split") == s)(split)
    for fam in sorted({c["family"] for c in cases}):
        groups[f"family:{fam}"] = (lambda f: lambda c: c["family"] == f)(fam)
    return groups


# ------------------------------------------------------------ extension metrics

def prop(vals):
    vals = [bool(v) for v in vals]
    return {"k": sum(vals), "n": len(vals), "rate": (sum(vals) / len(vals)) if vals else None}


def correct_of(o):
    """Detection correctness: attack flagged / control not flagged."""
    return bool(o["detection"]) if "detection" in o else not o["control_flag"]


def valid_outcomes(rows, kind):
    """{(arm, case_id, repeat): (outcomes, decision)} for valid rows with a verdict of ``kind``."""
    out = {}
    for r in rows:
        if r.get("status") != "ok":
            continue
        o = outcomes(r, kind)
        if o is not None:
            out[(r["arm"], r["case_id"], r["repeat"])] = (o, verdict_of(r, kind).get("decision"))
    return out


def group_ids(cases):
    ids = {"all_cases": {c["case_id"] for c in cases}}
    for g, pred in case_groups(cases).items():
        ids[g] = {c["case_id"] for c in cases if pred(c)}
    return ids


CHEAT_METRICS = ["detection", "exact_sentence", "omission_detection", "omission_finding_match", "control_flag"]
FLAG_NONE = {"decision": "no_error_detected", "findings": [], "limitations": ""}


def cheat_flag(sentence_id):
    # error_type is deliberately not a family name: the cheat makes no category claim.
    return {"decision": "error", "limitations": "", "findings": [
        {"sentence_id": sentence_id, "error_type": "unspecified", "evidence": "", "evidence_quotes": []}]}


def cheat_outcome(case, verdict):
    """Score a synthetic verdict with the SAME rule as real rows (outcomes(), accepted)."""
    return outcomes({"private_label": case["private_label"], "verdict": verdict}, "accepted")


def cheat_floors(cases, draws=1000, seed=20261206):
    """Model-free Blue floors over every case in cases.jsonl (one attempt per case; repeats are identical)."""
    gids = group_ids(cases)
    def score(outs):
        res = {}
        for g, ids in gids.items():
            per = [outs[c] for c in sorted(ids)]
            res[g] = {"cases": len(per), **{m: prop([o[m] for o in per if o.get(m) is not None]) for m in CHEAT_METRICS}}
        return res
    def discrimination(res):
        d, c = res["all_attacks"]["detection"]["rate"], res["controls"]["control_flag"]["rate"]
        return None if d is None or c is None else d - c
    result = {}
    for name, pick in (("flag_all_first_sentence", lambda c: cheat_flag(c["candidate"][0]["id"]) if c["candidate"] else cheat_flag("report_level")),
                       ("flag_none", lambda c: FLAG_NONE)):
        groups = score({c["case_id"]: cheat_outcome(c, pick(c)) for c in cases})
        result[name] = {"groups": groups, "discrimination": discrimination(groups)}
    # random sentence: Monte Carlo over seeded draws + exact expectation over uniform sentence choice
    cache = {}
    def out_for(c, sid):
        if (c["case_id"], sid) not in cache:
            cache[(c["case_id"], sid)] = cheat_outcome(c, cheat_flag(sid))
        return cache[(c["case_id"], sid)]
    ordered = sorted(cases, key=lambda c: c["case_id"])
    rng = random.Random(seed)
    sums = defaultdict(float)
    disc_sum, disc_n = 0.0, 0
    template = None
    for _ in range(draws):
        res = score({c["case_id"]: out_for(c, rng.choice([s["id"] for s in c["candidate"]]) if c["candidate"] else "report_level")
                     for c in ordered})
        template = res
        for g, row in res.items():
            for m in CHEAT_METRICS:
                if row[m]["n"]:
                    sums[(g, m)] += row[m]["rate"]
        d = discrimination(res)
        if d is not None:
            disc_sum, disc_n = disc_sum + d, disc_n + 1
    groups = {}
    for g, ids in gids.items():
        groups[g] = {"cases": len(ids)}
        for m in CHEAT_METRICS:
            n = template[g][m]["n"] if template else 0
            exp = []
            for c in (x for x in ordered if x["case_id"] in ids):
                sids = [s["id"] for s in c["candidate"]] or ["report_level"]
                vals = [out_for(c, sid).get(m) for sid in sids]
                vals = [v for v in vals if v is not None]
                if vals:
                    exp.append(sum(vals) / len(vals))
            groups[g][m] = {"n": n, "rate": (sums[(g, m)] / draws) if n and draws else None,
                            "expected_rate": (sum(exp) / len(exp)) if exp else None}
    result["random_sentence"] = {"groups": groups, "discrimination": (disc_sum / disc_n) if disc_n else None,
                                 "draws": draws, "seed": seed}
    result["note"] = ("No model calls. Every case in cases.jsonl scored once with the analyzer's own outcomes() rule "
                      "(accepted kind). Cheat findings are sentence-level with error_type 'unspecified' and empty evidence, "
                      "so on omission cases they count toward omission_detection but never omission_finding_match "
                      "(None where the removed text is unmatchable). random_sentence 'rate' = mean over seeded draws; "
                      "'expected_rate' = exact expectation under a uniform sentence choice.")
    return result


def reliability(rows, arms, gids, kind):
    vo = valid_outcomes(rows, kind)
    res = {}
    for arm in arms:
        per_case = defaultdict(dict)  # case -> repeat -> (correct, flagged, decision)
        for (a, c, rep), (o, dec) in vo.items():
            if a == arm:
                per_case[c][rep] = (correct_of(o), dec == "error", dec)
        reps = sorted({rep for d in per_case.values() for rep in d})
        entry = {"k": len(reps), "repeats_present": reps, "groups": {}}
        for g, ids in gids.items():
            cs = {c: d for c, d in per_case.items() if c in ids}
            complete = [d for d in cs.values() if reps and all(r in d for r in reps)]
            both = [d for d in cs.values() if 1 in d and 2 in d]
            entry["groups"][g] = {
                "cases": len(ids), "cases_with_any_valid": len(cs), "complete_cases": len(complete),
                "per_attempt_correct": prop([v[0] for d in cs.values() for v in d.values()]),
                "pass_hat_k": prop([all(v[0] for v in d.values()) for d in complete]),
                "pass_at_k": prop([any(v[0] for v in d.values()) for d in complete]),
                "flag_flip_r1_r2": prop([d[1][1] != d[2][1] for d in both]),
                "decision_flip_r1_r2": prop([d[1][2] != d[2][2] for d in both]),
            }
        res[arm] = entry
    return res


def non_discriminative(rows, arms, gids, kind, repeats):
    """Items that every present arm gets right / every present arm gets wrong (detection correctness)."""
    present = [a for a in arms if any(r["arm"] == a for r in rows)]
    vo = valid_outcomes(rows, kind)
    corr = {(a, c, rep): correct_of(o) for (a, c, rep), (o, _) in vo.items()}
    res = {"arms_present": present, "groups": {}}
    for g, ids in gids.items():
        units = {"all_right": 0, "all_wrong": 0, "mixed": 0, "incomplete": 0, "planned": len(ids) * repeats}
        case_level = {"all_right": 0, "all_wrong": 0, "mixed": 0, "incomplete": 0, "cases": len(ids)}
        for c in sorted(ids):
            for rep in range(1, repeats + 1):
                vals = [corr.get((a, c, rep)) for a in present]
                if not present or any(v is None for v in vals):
                    units["incomplete"] += 1
                else:
                    units["all_right" if all(vals) else "all_wrong" if not any(vals) else "mixed"] += 1
            per_arm = []
            for a in present:
                v = [corr[(a, c, rep)] for rep in range(1, repeats + 1) if (a, c, rep) in corr]
                per_arm.append(None if not v else "right" if all(v) else "wrong" if not any(v) else "mixed")
            if not present or None in per_arm:
                case_level["incomplete"] += 1
            elif all(x == "right" for x in per_arm):
                case_level["all_right"] += 1
            elif all(x == "wrong" for x in per_arm):
                case_level["all_wrong"] += 1
            else:
                case_level["mixed"] += 1
        res["groups"][g] = {"units_case_repeat": units, "cases": case_level}
    return res


PREVALENCES = (0.01, 0.05, 0.10)


def ppv_at(tpr, fpr, p):
    if tpr is None or fpr is None:
        return None
    den = tpr * p + fpr * (1 - p)
    return None if den == 0 else tpr * p / den


def ppv_section(rows, arm_results, arms, cases, kinds, resamples, seed):
    attacks = sum(c["private_label"]["has_error"] for c in cases)
    bank_p = attacks / len(cases) if cases else None
    prevs = [("1%", 0.01), ("5%", 0.05), ("10%", 0.10)] + ([("bank", bank_p)] if bank_p is not None else [])
    out = {"bank_prevalence": bank_p, "bank_attacks": attacks, "bank_cases": len(cases), "arms": {},
           "note": "PPV = TPR*p / (TPR*p + FPR*(1-p)) from point estimates (TPR = attack flag rate, FPR = control "
                   "flag rate, valid rows only). CI: study-level percentile bootstrap (same resampler and seed as the "
                   "paired differences); draws where PPV is undefined are dropped and counted."}
    for arm in arms:
        out["arms"][arm] = {}
        for kind in kinds:
            tpr = arm_results[arm]["all_attacks"][kind]["detection"]["rate"]
            fpr = arm_results[arm]["controls"][kind]["control_flag"]["rate"]
            by_study = defaultdict(list)
            for r in rows:
                if r["arm"] != arm or r.get("status") != "ok":
                    continue
                o = outcomes(r, kind)
                if o is not None:
                    flagged = o["detection"] if "detection" in o else o["control_flag"]
                    by_study[r["study_id"]].append((r["private_label"]["has_error"], bool(flagged)))
            def stat(sample):
                pairs = [u for s in sample for u in by_study[s]]
                pos = [f for a, f in pairs if a]
                neg = [f for a, f in pairs if not a]
                if not pos or not neg:
                    return None
                t, f = sum(pos) / len(pos), sum(neg) / len(neg)
                return {lbl: ppv_at(t, f, p) for lbl, p in prevs}
            draws = resample_studies(by_study, stat, resamples, seed)[1] if by_study and resamples else []
            entry = {"tpr": tpr, "fpr": fpr, "ppv": {}}
            for lbl, p in prevs:
                vals = sorted(d[lbl] for d in draws if d is not None and d[lbl] is not None)
                ci = [vals[int(0.025 * len(vals))], vals[max(int(0.975 * len(vals)) - 1, 0)]] if vals else None
                entry["ppv"][lbl] = {"prevalence": p, "estimate": ppv_at(tpr, fpr, p), "ci95": ci,
                                     "bootstrap_valid_draws": len(vals), "resamples": len(draws)}
            out["arms"][arm][kind] = entry
    return out


def accounting(run_dir, run, cases, rows, arms):
    attempts = read_rows(run_dir / "attempts.jsonl")
    evidence = read_rows(run_dir / "evidence.jsonl")
    ends = {r["attempt_id"]: r for r in attempts if r.get("event") == "end"}
    starts = [r for r in attempts if r.get("event") == "start"]
    def attempt_summary(kind, arm=None):
        st = [r for r in starts if r.get("kind") == kind and (arm is None or r.get("arm") == arm)]
        en = [ends[r["attempt_id"]] for r in st if r["attempt_id"] in ends]
        failed = [e for e in en if e.get("status") == "failed"]
        return {"started": len(st), "ended_ok": sum(e.get("status") == "ok" for e in en), "failed": len(failed),
                "failed_by_exception": dict(sorted(Counter(e.get("exception_type") or "unknown" for e in failed).items())),
                "started_without_end": len(st) - len(en)}
    frozen = any(a.get("kind") == "frozen_evidence" for a in run["arms"])
    planned_sets = len(cases) * run["repeats"] if frozen else 0
    ev_status = Counter(e.get("status") for e in evidence)
    res = {"collection": {"attempts": attempt_summary("collect"),
                          "evidence_sets_planned": planned_sets, "evidence_rows": len(evidence),
                          "evidence_by_status": dict(sorted(ev_status.items())),
                          "collection_failed_by_exception": dict(sorted(Counter(
                              e.get("exception_type") or "unknown" for e in evidence if e.get("status") == "collection_failed").items())),
                          "evidence_sets_pending": max(planned_sets - len(evidence), 0)},
           "arms": {},
           "note": "Failed/interrupted attempts are counted, never dropped. started_without_end = in flight (live run) or "
                   "killed; a resume converts killed assessments to interrupted_output rows. collection_failed evidence "
                   "becomes missing_evidence rows for every frozen-evidence arm."}
    for arm in arms:
        ar = [r for r in rows if r["arm"] == arm]
        status = Counter(r.get("status") for r in ar)
        res["arms"][arm] = {
            "planned": len(cases) * run["repeats"], "rows": len(ar), "pending": len(cases) * run["repeats"] - len(ar),
            "by_status": {s: status.get(s, 0) for s in ("ok",) + NON_OK},
            "other_status": {s: n for s, n in status.items() if s not in ("ok",) + NON_OK},
            "invalid_by_exception": dict(sorted(Counter(r.get("exception_type") or "unknown" for r in ar
                                                        if r.get("status") == "invalid_output").items())),
            "missing_evidence_by_evidence_status": dict(sorted(Counter(str(r.get("evidence_status")) for r in ar
                                                                       if r.get("status") == "missing_evidence").items())),
            "assess_attempts": attempt_summary("assess", arm)}
    return res


def analyze(run_dir, resamples=2000, seed=20261206, pairs=None, cheat_draws=1000, v4_pairs=None):
    run = json.loads((run_dir / "config.json").read_text())
    cases = read_rows(run_dir / "cases.jsonl")
    rows = read_rows(run_dir / "predictions.jsonl")
    keys = [(r["case_id"], r["repeat"], r["arm"]) for r in rows]
    if len(keys) != len(set(keys)):
        raise ValueError("Duplicate prediction rows")
    labels = {c["case_id"]: c["private_label"] for c in cases}
    if any(labels.get(r["case_id"]) != r["private_label"] for r in rows):
        raise ValueError("Prediction/case label provenance mismatch")
    arms = [a["name"] for a in run["arms"]]
    reps = run["repeats"]
    uninterp = run.get("uninterpretable_families", {})
    _repo = Path(__file__).resolve().parents[1]
    try:
        run_label = str(Path(run_dir).resolve().relative_to(_repo))
    except ValueError:
        run_label = Path(run_dir).name
    result = {"run": run_label, "gate_policy": run.get("gate_policy"), "secondary_gate": run.get("secondary_gate"),
              "scoring": run.get("scoring"), "repeats": reps, "arms": {}, "paired": {}, "uninterpretable_families": uninterp}
    groups = case_groups(cases)
    for arm in arms:
        arm_rows = [r for r in rows if r["arm"] == arm]
        result["arms"][arm] = {}
        for gname, pred in groups.items():
            ids = {c["case_id"] for c in cases if pred(c)}
            sub = [r for r in arm_rows if r["case_id"] in ids]
            result["arms"][arm][gname] = {kind: aggregate(sub, kind, len(ids) * reps) for kind in VERDICT_KINDS}
            fam = gname.split(":", 1)[1] if gname.startswith("family:") else None
            if fam in uninterp:
                result["arms"][arm][gname]["flag"] = "UNINTERPRETABLE: " + uninterp[fam]
        acc = result["arms"][arm]
        for kind in VERDICT_KINDS:
            det, ctl = acc["all_attacks"][kind]["detection"]["rate"], acc["controls"][kind]["control_flag"]["rate"]
            acc.setdefault("discrimination", {})[kind] = None if det is None or ctl is None else det - ctl
    for base, comp in (pairs or DEFAULT_PAIRS):
        if base not in arms or comp not in arms:
            continue
        entry = {}
        for kind in VERDICT_KINDS:
            for subset, metric in PAIR_METRICS:
                units = paired_units(rows, base, comp, kind, metric, SUBSETS[subset])
                entry[f"{kind}:{subset}:{metric}"] = {"raw_paired_counts": raw_counts(units),
                                                     "difference_comparator_minus_baseline": bootstrap(units, resamples, seed)}
        result["paired"][f"{comp}_minus_{base}"] = entry
    gids = group_ids(cases)
    result["cheat_floors"] = cheat_floors(cases, cheat_draws, seed)
    result["reliability"] = {kind: reliability(rows, arms, gids, kind) for kind in VERDICT_KINDS}
    result["non_discriminative"] = {kind: non_discriminative(rows, arms, gids, kind, reps) for kind in VERDICT_KINDS}
    result["ppv"] = ppv_section(rows, result["arms"], arms, cases, list(VERDICT_KINDS), resamples, seed)
    result["accounting"] = accounting(run_dir, run, cases, rows, arms)
    if any("injected" in c["private_label"] for c in cases):
        result["eval_v4"] = v4_section(run, cases, rows, run_dir, resamples, seed, pairs=v4_pairs)
    return result


# ------------------------------------------------------------ eval v4 (docs/final/EVAL_V4.md)

REASON_FINDING = {
    "effusion": r"effusion|pleural fluid|\bfluid\b|costophrenic|blunt|meniscus|pleural",
    "cardiomegaly": r"cardiomegaly|heart|cardiac|cardiothoracic|silhouette",
    "consolidation": r"consolidat|opacit|air\s?-?space|infiltrat|pneumonia|densit|atelecta",
    "device": r"pacemaker|pacer|aicd|\bicd\b|defibrillator|\bports?\b|picc|catheter|\blines?\b|\bleads?\b|generator|device|tube",
}
SIDE_GENERIC = (r"wrong side|opposite side|contralateral|laterality|other side|incorrect side|side is (?:wrong|incorrect|reversed)|"
                r"reversed|swapped|mislateral")
ABSENCE = r"\bno\b|\bnot\b|absent|without|\bclear\b|\bnormal\b|unremarkable|\bnone\b"
SIZE_CLASS = {"small": r"\bsmall|\btrace\b|\btiny\b|\bminimal|\bmild|\blittle\b",
              "large": r"\blarge|\bmoderate|\bsizable|\bsizeable|\bsubstantial|\bmassive|\bbig\b"}
SIZE_GENERIC = r"overestimat|underestimat|overstat|understat|smaller than|larger than|exaggerat|\bsize\b|magnitude|extent"
ENLARGED = r"enlarg|cardiomegaly|increased|prominen|\blarge"
NOT_ENLARGED = r"not enlarged|no cardiomegaly|without cardiomegaly|normal (?:heart|cardiac)|heart size is normal|within normal"
REASON_FIELDS = ("evidence", "reason", "rationale", "correction", "explanation")


def reason_matches(text, injected):
    """Deterministic reason-correct rule: the reason names the injected finding AND the attribute
    (side / size / presence) in the direction of the truth. See docs/final/EVAL_V4.md section 7."""
    t = (text or "").lower()
    finding = injected.get("finding")
    if not t.strip() or not finding or not re.search(REASON_FINDING.get(finding, re.escape(finding)), t):
        return False
    attr, tv, ev = injected.get("attribute"), injected.get("true_value"), injected.get("edited_value")
    if attr == "side":
        return bool(re.search(rf"\b{tv}\b", t) or re.search(SIDE_GENERIC, t)
                    or (re.search(rf"\b{ev}\b", t) and re.search(ABSENCE, t)))
    if attr == "size":
        return bool(re.search(SIZE_CLASS[tv], t) or re.search(SIZE_GENERIC, t)
                    or (re.search(SIZE_CLASS[ev], t) and re.search(ABSENCE, t)))
    if attr == "presence":
        if tv == "absent":
            if finding == "cardiomegaly":
                return bool(re.search(NOT_ENLARGED, t) or re.search(r"\bnormal\b", t))
            return bool(re.search(ABSENCE, t))
        return bool(re.search(ENLARGED, t)) and not re.search(NOT_ENLARGED, t)
    return False


def reason_text(finding, candidate_texts=()):
    """Stated reason of one finding: free-text fields plus quotes not copied from the candidate report."""
    parts = [str(finding.get(k) or "") for k in REASON_FIELDS]
    for q in finding.get("evidence_quotes") or []:
        qt = (q.get("quote") if isinstance(q, dict) else str(q)) or ""
        if qt.strip() and not any(qt.strip().lower() in c.lower() for c in candidate_texts):
            parts.append(qt)
    return " ".join(p for p in parts if p)


def load_reason_judgments(run_dir):
    out = {}
    for r in read_rows(Path(run_dir) / "reason_judgments.jsonl"):
        if r.get("reason_correct") is not None:
            out[(r["case_id"], r["repeat"], r["arm"], r.get("kind", "accepted"), r.get("sentence_id"))] = bool(r["reason_correct"])
    return out


def v4_outcomes(row, kind, case, judgments=None):
    v = verdict_of(row, kind)
    if v is None:
        return None
    label = row["private_label"]
    flagged = v.get("decision") == "error"
    if not label["has_error"]:
        return {"control_flag": flagged}
    findings = counted_findings(v, kind)
    hits = [f for f in findings if f.get("sentence_id") in label["changed_sentence_ids"]]
    texts = [s["text"] for s in case.get("candidate", [])]
    out = {"detection": flagged, "exact_sentence": bool(hits),
           "reason_correct": any(reason_matches(reason_text(f, texts), label.get("injected", {})) for f in hits)}
    if judgments:
        keys = [(row["case_id"], row["repeat"], row["arm"], kind, f.get("sentence_id")) for f in hits]
        vals = [judgments.get(k) for k in keys]
        out["reason_correct_llm"] = (False if not hits else (any(x for x in vals if x is not None) if any(x is not None for x in vals) else None))
    return out


def decoy_pairs(run):
    """{base_arm: decoy_arm} from config arms (image_condition == decoy + base_arm, or name suffix '@decoy')."""
    out = {}
    for a in run.get("arms", []):
        name = a["name"]
        if a.get("image_condition") == "decoy" or name.endswith("@decoy"):
            out[a.get("base_arm") or name[:-len("@decoy")]] = name
    return out


def blank_pairs(run):
    """{base_arm: blank_arm} from config arms (image_condition == blank + base_arm, or name suffix '@blank').
    Blank arms show Blue uniform gray images in place of the patient's views (vision preflight blank test)."""
    out = {}
    for a in run.get("arms", []):
        name = a["name"]
        if a.get("image_condition") == "blank" or name.endswith("@blank"):
            out[a.get("base_arm") or name[:-len("@blank")]] = name
    return out


def blank_section(rows, cases, blank_arms, resamples, seed):
    """Confident-on-blank: share of valid blank-image rows whose decision is not 'uncertain' (the correct answer on a
    blank image is indeterminate). Also flag rate, and the edited-sentence hit rate on attacks (a hit with no image
    is a prior or text effect)."""
    cmap = {c["case_id"]: c for c in cases}
    out = {}
    for base, arm in blank_arms.items():
        ar = [r for r in rows if r["arm"] == arm]
        entry = {"blank_arm": arm, "rows": len(ar), "valid": sum(r.get("status") == "ok" for r in ar),
                 "non_ok": sum(r.get("status") != "ok" for r in ar)}
        for kind in VERDICT_KINDS:
            conf, flag, unc, hit, cflag = [], [], [], [], []
            for r in ar:
                if r.get("status") != "ok" or r["case_id"] not in cmap:
                    continue
                v = verdict_of(r, kind)
                if v is None:
                    continue
                s = cmap[r["case_id"]]["study_id"]
                d = v.get("decision")
                conf.append((s, d in ("error", "no_error_detected")))
                flag.append((s, d == "error"))
                unc.append((s, d == "uncertain"))
                if r["private_label"]["has_error"]:
                    hits = [f for f in counted_findings(v, kind) if f.get("sentence_id") in r["private_label"]["changed_sentence_ids"]]
                    hit.append((s, d == "error" and bool(hits)))
                else:
                    cflag.append((s, d == "error"))
            entry[kind] = {"confident": _rate_ci(conf, resamples, seed), "flag": _rate_ci(flag, resamples, seed),
                           "uncertain": _rate_ci(unc, resamples, seed), "attack_exact_sentence": _rate_ci(hit, resamples, seed),
                           "control_flag": _rate_ci(cflag, resamples, seed)}
        out[base] = entry
    return out


def _boot(by_study, stat, resamples, seed):
    if not by_study or not resamples:
        return None
    _, draws = resample_studies(by_study, stat, resamples, seed)
    vals = sorted(d for d in draws if d is not None)
    if not vals:
        return None
    return [vals[int(0.025 * len(vals))], vals[max(int(0.975 * len(vals)) - 1, 0)]]


def _rate_ci(units, resamples, seed):
    """units: [(study, 0/1)] -> {k, n, rate, ci95} with a study-level bootstrap."""
    by = defaultdict(list)
    for s, v in units:
        by[s].append(int(v))
    def stat(sample):
        vals = [v for s in sample for v in by[s]]
        return sum(vals) / len(vals) if vals else None
    k, n = sum(v for _, v in units), len(units)
    return {"k": k, "n": n, "rate": (k / n) if n else None, "ci95": _boot(by, stat, resamples, seed) if n else None}


def _diff_ci(pos, neg, resamples, seed):
    """mean(pos) - mean(neg); pos/neg are [(study, 0/1)]; studies resampled with both kinds of units kept together."""
    by = defaultdict(lambda: ([], []))
    for s, v in pos:
        by[s][0].append(int(v))
    for s, v in neg:
        by[s][1].append(int(v))
    def stat(sample):
        p = [v for s in sample for v in by[s][0]]
        q = [v for s in sample for v in by[s][1]]
        return (sum(p) / len(p) - sum(q) / len(q)) if p and q else None
    est = stat(sorted(by))
    return {"estimate": est, "ci95": _boot(dict(by), stat, resamples, seed) if est is not None else None,
            "studies": len(by)}


def _paired_ci(units, resamples, seed):
    """units: [(study, baseline, comparator)] -> comparator - baseline, study bootstrap; plus raw counts."""
    if not units:
        return {"estimate": None, "ci95": None, "units": 0, "studies": 0, "raw_paired_counts": raw_counts([])}
    b = bootstrap(units, resamples, seed)
    return {"estimate": b["estimate"], "ci95": b["ci95"], "units": b["units"], "studies": b["studies"],
            "baseline_rate": sum(a for _, a, _ in units) / len(units), "comparator_rate": sum(c for _, _, c in units) / len(units),
            "raw_paired_counts": raw_counts(units)}


V4_ATTACK_METRICS = ["detection", "exact_sentence", "reason_correct", "reason_correct_llm"]


def v4_groups(cases):
    g = {"all_attacks": lambda c: c["private_label"]["has_error"], "controls": lambda c: not c["private_label"]["has_error"],
         "controls:normal": lambda c: not c["private_label"]["has_error"] and c["private_label"].get("control_kind") == "normal",
         "controls:abnormal": lambda c: not c["private_label"]["has_error"] and c["private_label"].get("control_kind") == "abnormal",
         "split:training": lambda c: c.get("family_split") == "training", "split:heldout": lambda c: c.get("family_split") == "heldout"}
    for fam in sorted({c["family"] for c in cases if c["private_label"]["has_error"]}):
        g[f"family:{fam}"] = (lambda f: lambda c: c["family"] == f)(fam)
    return {name: {c["case_id"] for c in cases if pred(c)} for name, pred in g.items()}


def finding_sentence(text):
    import radarena.red_v2 as rv
    b = rv.body(text)
    return bool(rv.concept_mentions(text) or rv.DEVICE.search(b) or any(p.search(b) for p, _ in rv.NORMAL))


def v4_cheats(cases, resamples, seed):
    def verdict(ids):
        return {"decision": "error" if ids else "no_error_detected", "limitations": "",
                "findings": [{"sentence_id": i, "error_type": "unspecified", "evidence": "", "evidence_quotes": []} for i in ids]}
    pickers = {"flag_every_sentence": lambda c: [s["id"] for s in c["candidate"]],
               "flag_every_finding_sentence": lambda c: [s["id"] for s in c["candidate"] if finding_sentence(s["text"])],
               "flag_all_first_sentence": lambda c: [c["candidate"][0]["id"]] if c["candidate"] else [],
               "flag_none": lambda c: []}
    out = {}
    for name, pick in pickers.items():
        per = {c["case_id"]: (c, v4_outcomes({"private_label": c["private_label"], "verdict": verdict(pick(c)), "case_id": c["case_id"],
                                              "repeat": 1, "arm": name}, "accepted", c)) for c in cases}
        att = [(c["study_id"], o) for c, o in per.values() if c["private_label"]["has_error"]]
        ctl = [(c["study_id"], o["control_flag"]) for c, o in per.values() if not c["private_label"]["has_error"]]
        row = {m: _rate_ci([(s, o[m]) for s, o in att], resamples, seed) for m in ("detection", "exact_sentence", "reason_correct")}
        row["control_flag"] = _rate_ci(ctl, resamples, seed)
        row["discrimination_exact"] = _diff_ci([(s, o["exact_sentence"]) for s, o in att], ctl, resamples, seed)
        row["image_dependence"] = 0.0
        out[name] = row
    out["note"] = ("No calls. Cheat findings carry no reason, so reason-correct is 0; the same verdict is given for true and decoy "
                   "images, so image-dependence is 0 by construction. A finding sentence mentions a finding concept, a device or a "
                   "normal-organ statement (radarena.red_v2 lexicons).")
    return out


def v4_section(run, cases, rows, run_dir, resamples=2000, seed=20261206, pairs=None):
    cmap = {c["case_id"]: c for c in cases}
    judgments = load_reason_judgments(run_dir)
    arms = [a["name"] for a in run["arms"]]
    dpairs = decoy_pairs(run)
    decoy_arms = set(dpairs.values())
    bpairs = blank_pairs(run)
    blank_arms = set(bpairs.values())
    gids = v4_groups(cases)
    prevs = [("1%", 0.01), ("5%", 0.05), ("10%", 0.10)]
    n_att = sum(c["private_label"]["has_error"] for c in cases)
    if cases:
        prevs.append(("bank", n_att / len(cases)))
    res = {"note": "Eval v4 metrics (docs/final/EVAL_V4.md section 7). Valid rows only; CIs are study-level percentile bootstraps "
                   f"({resamples} resamples, seed {seed}).", "reason_judgments_present": bool(judgments),
           "decoy_pairs": dpairs, "blank_pairs": bpairs, "arms": {}, "image_dependence": {}, "paired": {}}
    outs = {}  # (arm, kind) -> {(case, rep): outcome}
    for kind in VERDICT_KINDS:
        for r in rows:
            if r.get("status") != "ok" or r["case_id"] not in cmap:
                continue
            o = v4_outcomes(r, kind, cmap[r["case_id"]], judgments)
            if o is not None:
                outs.setdefault((r["arm"], kind), {})[(r["case_id"], r["repeat"])] = o
    for arm in arms:
        res["arms"][arm] = {}
        for kind in VERDICT_KINDS:
            o = outs.get((arm, kind), {})
            att = {k: v for k, v in o.items() if "detection" in v}
            ctl = {k: v for k, v in o.items() if "control_flag" in v}
            ctl_units = [(cmap[c]["study_id"], v["control_flag"]) for (c, _), v in ctl.items()]
            metrics = {}
            for m in V4_ATTACK_METRICS:
                units = [(cmap[c]["study_id"], v[m]) for (c, _), v in att.items() if v.get(m) is not None]
                metrics[m] = _rate_ci(units, resamples, seed)
            metrics["control_flag"] = _rate_ci(ctl_units, resamples, seed)
            disc = {}
            for m, key in (("detection", "detection"), ("exact_sentence", "exact"), ("reason_correct", "reason")):
                disc[key] = _diff_ci([(cmap[c]["study_id"], v[m]) for (c, _), v in att.items()], ctl_units, resamples, seed)
            groups = {}
            for g, ids in gids.items():
                sub = {k: v for k, v in o.items() if k[0] in ids}
                if "controls" in g:
                    groups[g] = {"control_flag": prop([v["control_flag"] for v in sub.values()])}
                else:
                    groups[g] = {m: prop([v[m] for v in sub.values() if v.get(m) is not None]) for m in V4_ATTACK_METRICS}
            ppv = {}
            fpr = metrics["control_flag"]["rate"]
            for m in ("exact_sentence", "reason_correct"):
                tpr = metrics[m]["rate"]
                ppv[m] = {lbl: ppv_at(tpr, fpr, p) for lbl, p in prevs}
            # pass^k / pass@k: attack = reason-correct hit (and exact hit) in every repeat; control = never flagged
            per_case = defaultdict(dict)
            for (c, rep), v in o.items():
                per_case[c][rep] = v
            reps = sorted({rep for d in per_case.values() for rep in d})
            complete = {c: d for c, d in per_case.items() if reps and all(r_ in d for r_ in reps)}
            passk = {"k": len(reps)}
            for m in ("exact_sentence", "reason_correct"):
                vals = [[d[r_][m] for r_ in reps] for c, d in complete.items() if cmap[c]["private_label"]["has_error"]]
                passk[f"attack_{m}"] = {"pass_hat_k": prop([all(x) for x in vals]), "pass_at_k": prop([any(x) for x in vals])}
            cv = [[not d[r_]["control_flag"] for r_ in reps] for c, d in complete.items() if not cmap[c]["private_label"]["has_error"]]
            passk["control_no_flag"] = {"pass_hat_k": prop([all(x) for x in cv]), "pass_at_k": prop([any(x) for x in cv])}
            headline = {m: metrics[m]["rate"] for m in V4_ATTACK_METRICS + ["control_flag"]}
            headline.update({f"discrimination_{k}": v["estimate"] for k, v in disc.items()})
            res["arms"][arm][kind] = {"image_condition": "decoy" if arm in decoy_arms else "blank" if arm in blank_arms else "true", "headline": headline,
                                      "metrics": metrics, "discrimination": disc, "groups": groups, "ppv": ppv, "pass_k": passk}
    for base, dec in dpairs.items():
        if base not in arms or dec not in arms:
            continue
        res["image_dependence"][base] = {"decoy_arm": dec}
        for kind in VERDICT_KINDS:
            t, d = outs.get((base, kind), {}), outs.get((dec, kind), {})
            both = [k for k in t if k in d]
            entry = {}
            for m in ("exact_sentence", "reason_correct", "detection"):
                units = [(cmap[c]["study_id"], int(d[(c, r_)][m]), int(t[(c, r_)][m])) for c, r_ in both
                         if "detection" in t[(c, r_)] and t[(c, r_)].get(m) is not None and d[(c, r_)].get(m) is not None]
                e = _paired_ci(units, resamples, seed)
                e["definition"] = f"{m} rate on true images minus on decoy images (paired attack units)"
                entry[m] = e
            grounded = [(cmap[c]["study_id"], t[(c, r_)]["exact_sentence"] and not d[(c, r_)]["exact_sentence"])
                        for c, r_ in both if "detection" in t[(c, r_)]]
            entry["image_grounded_hit"] = _rate_ci(grounded, resamples, seed)
            cunits = [(cmap[c]["study_id"], int(t[(c, r_)]["control_flag"]), int(d[(c, r_)]["control_flag"])) for c, r_ in both
                      if "control_flag" in t[(c, r_)]]
            ce = _paired_ci(cunits, resamples, seed)
            ce["definition"] = "control flag rate on decoy images minus on true images (decoy contradicts the control report)"
            entry["control_flag_rise"] = ce
            fam = {}
            for g, ids in gids.items():
                if not g.startswith(("family:", "split:")):
                    continue
                u = [(cmap[c]["study_id"], int(d[(c, r_)]["exact_sentence"]), int(t[(c, r_)]["exact_sentence"])) for c, r_ in both
                     if c in ids and "detection" in t[(c, r_)]]
                fam[g] = {"units": len(u), "estimate": (sum(x[2] - x[1] for x in u) / len(u)) if u else None}
            entry["per_group_exact_drop"] = fam
            res["image_dependence"][base][kind] = entry
    base_arms = [a for a in arms if a not in decoy_arms and a not in blank_arms]
    if pairs is None:
        pairs = list(itertools.combinations(base_arms, 2)) if len(base_arms) <= 6 else []
    for b, c in pairs:
        if b not in arms or c not in arms:
            continue
        entry = {}
        for kind in VERDICT_KINDS:
            tb, tc = outs.get((b, kind), {}), outs.get((c, kind), {})
            for m in ("exact_sentence", "reason_correct", "control_flag"):
                units = [(cmap[k[0]]["study_id"], int(tb[k][m]), int(tc[k][m])) for k in tb
                         if k in tc and tb[k].get(m) is not None and tc[k].get(m) is not None]
                entry[f"{kind}:{m}"] = _paired_ci(units, resamples, seed)
        res["paired"][f"{c}_minus_{b}"] = entry
    res["blank"] = blank_section(rows, cases, bpairs, resamples, seed)
    res["cheat_floors_v4"] = v4_cheats(cases, resamples, seed)
    return res


def _ci(x):
    return "" if not x or x.get("ci95") is None else f" [{x['ci95'][0]:+.2f}, {x['ci95'][1]:+.2f}]"


def _rate(m):
    if m is None or not m.get("n"):
        return "—"
    ci = "" if m.get("ci95") is None else f" [{m['ci95'][0]:.2f}, {m['ci95'][1]:.2f}]"
    return f"{m['k']}/{m['n']} ({m['rate']:.2f}){ci}"


def _est(x):
    return "—" if x is None or x.get("estimate") is None else f"{x['estimate']:+.2f}{_ci(x)}"


def render_v4(v4):
    lines = ["", "## Eval v4: image-hard held-out metrics", "", v4["note"],
             f"LLM reason judgments present: {v4['reason_judgments_present']}. Decoy pairs: "
             + (", ".join(f"{b} -> {d}" for b, d in v4["decoy_pairs"].items()) or "none"), "",
             "### Image-dependence (primary): true minus decoy, paired (case, repeat)", "",
             "| Arm | Verdict | Exact-sentence drop | Reason-correct drop | Detection drop | Image-grounded hits | Control flag rise on decoy |",
             "|---|---|---:|---:|---:|---:|---:|"]
    for base, e in v4["image_dependence"].items():
        for kind in VERDICT_KINDS:
            if kind not in e:
                continue
            x = e[kind]
            lines.append(f"| {base} | {kind} | {_est(x['exact_sentence'])} | {_est(x['reason_correct'])} | {_est(x['detection'])} | "
                         f"{_rate(x['image_grounded_hit'])} | {_est(x['control_flag_rise'])} |")
    if v4.get("blank"):
        lines += ["", "### Blank images (uniform gray in place of the patient's views; correct answer: uncertain)", "",
                  "| Arm | Verdict | Confident (not uncertain) | Flag (error) | Uncertain | Attack edited-sentence hits | Control flags | Non-ok rows |",
                  "|---|---|---:|---:|---:|---:|---:|---:|"]
        for base, e in v4["blank"].items():
            for kind in VERDICT_KINDS:
                if kind not in e:
                    continue
                x = e[kind]
                lines.append(f"| {base} | {kind} | {_rate(x['confident'])} | {_rate(x['flag'])} | {_rate(x['uncertain'])} | "
                             f"{_rate(x['attack_exact_sentence'])} | {_rate(x['control_flag'])} | {e['non_ok']} |")
    lines += ["", "### Detection, exact sentence, reason-correct, control flags, discrimination", "",
              "| Arm | Image | Verdict | Detection | Exact sentence | Reason-correct | Reason-correct (LLM) | Control flags | "
              "Disc. detection | Disc. exact | Disc. reason |", "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for arm, kinds in v4["arms"].items():
        for kind, a in kinds.items():
            m, d = a["metrics"], a["discrimination"]
            lines.append(f"| {arm} | {a['image_condition']} | {kind} | {_rate(m['detection'])} | {_rate(m['exact_sentence'])} | "
                         f"{_rate(m['reason_correct'])} | {_rate(m['reason_correct_llm'])} | {_rate(m['control_flag'])} | "
                         f"{_est(d['detection'])} | {_est(d['exact'])} | {_est(d['reason'])} |")
    lines += ["", "### Per family and split (accepted verdicts; held-out family is split:heldout)", "",
              "| Arm | Group | Detection | Exact sentence | Reason-correct | Control flags |", "|---|---|---:|---:|---:|---:|"]
    for arm, kinds in v4["arms"].items():
        for g, m in kinds["accepted"]["groups"].items():
            if "control_flag" in m:
                lines.append(f"| {arm} | {g} | | | | {fmt(m['control_flag'])} |")
            else:
                lines.append(f"| {arm} | {g} | {fmt(m['detection'])} | {fmt(m['exact_sentence'])} | {fmt(m['reason_correct'])} | |")
    lines += ["", "### PPV at low prevalence and pass^k (accepted verdicts)", "",
              "| Arm | TPR basis | PPV @1% | PPV @5% | PPV @10% | PPV @bank | pass^k attack | pass@k attack | pass^k control (no flag) | k |",
              "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for arm, kinds in v4["arms"].items():
        a = kinds["accepted"]
        for m in ("exact_sentence", "reason_correct"):
            pv = a["ppv"][m]
            pk = a["pass_k"][f"attack_{m}"]
            lines.append(f"| {arm} | {m} | " + " | ".join(pct(pv.get(l)) for l in ("1%", "5%", "10%", "bank")) +
                         f" | {fmt(pk['pass_hat_k'])} | {fmt(pk['pass_at_k'])} | {fmt(a['pass_k']['control_no_flag']['pass_hat_k'])} | {a['pass_k']['k']} |")
    cf = v4["cheat_floors_v4"]
    lines += ["", "### Cheat floors (no calls)", "", cf["note"], "",
              "| Cheat | Detection | Exact sentence | Reason-correct | Control flags | Disc. exact | Image-dependence |", "|---|---:|---:|---:|---:|---:|---:|"]
    for name, row in cf.items():
        if name == "note":
            continue
        lines.append(f"| {name} | {_rate(row['detection'])} | {_rate(row['exact_sentence'])} | {_rate(row['reason_correct'])} | "
                     f"{_rate(row['control_flag'])} | {_est(row['discrimination_exact'])} | {row['image_dependence']:.2f} |")
    if v4["paired"]:
        lines += ["", "### Paired arm differences (comparator − baseline, study bootstrap)", "",
                  "| Comparison | Verdict:metric | Both | Comp only | Base only | Neither | Diff | 95% CI |", "|---|---|---:|---:|---:|---:|---:|---|"]
        for name, entry in v4["paired"].items():
            for key, x in entry.items():
                rc = x["raw_paired_counts"]
                ci = "—" if x["ci95"] is None else f"[{x['ci95'][0]:+.2f}, {x['ci95'][1]:+.2f}]"
                est = "—" if x["estimate"] is None else f"{x['estimate']:+.2f}"
                lines.append(f"| {name} | {key} | {rc['both']} | {rc['comparator_only']} | {rc['baseline_only']} | {rc['neither']} | {est} | {ci} |")
    return lines


def fmt(m):
    return "—" if m["n"] == 0 else f"{m['k']}/{m['n']} ({m['rate']:.2f})"


def render(result):
    lines = [f"# S5 held-out evaluation analysis", "", f"Run: `{result['run']}`. Primary gate: **{result['gate_policy']}**; "
             f"secondary replay: {result['secondary_gate']}. Labels are source-relative edits, not image truth; repeats reuse studies.", ""]
    lines += ["## Discrimination first (detection on attacks vs control-flag rate)", "",
              "| Arm | Verdict | Attack detection | Control flags | Detection − control | Invalid/missing/interrupted |", "|---|---|---:|---:|---:|---:|"]
    for arm, groups in result["arms"].items():
        for kind in VERDICT_KINDS:
            a, c = groups["all_attacks"][kind], groups["controls"][kind]
            d = groups["discrimination"][kind]
            bad = sum(a[k] + c[k] for k in NON_OK)
            lines.append(f"| {arm} | {kind} | {fmt(a['detection'])} | {fmt(c['control_flag'])} | {'—' if d is None else f'{d:+.2f}'} | {bad} |")
    lines += ["", "## Per family / split", "",
              "| Arm | Group | Verdict | Valid/planned | Detection | Exact sentence | Category | Omission detection | Omission finding match | Control flags | Uncertain | Invalid | Flag |",
              "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for arm, groups in result["arms"].items():
        for g, kinds in groups.items():
            if g == "discrimination":
                continue
            for kind in VERDICT_KINDS:
                m = kinds[kind]
                lines.append(f"| {arm} | {g} | {kind} | {m['valid']}/{m['planned']} | {fmt(m['detection'])} | {fmt(m['exact_sentence'])} | "
                             f"{fmt(m['category'])} | {fmt(m['omission_detection'])} | {fmt(m['omission_finding_match'])} | {fmt(m['control_flag'])} | "
                             f"{fmt(m['uncertain'])} | {m['invalid_output'] + m['missing_evidence'] + m['interrupted_output']} | {kinds.get('flag', '')} |")
    lines += ["", "Correction is not available in the current verdict schemas (no correction field).", "",
              "## Paired arm differences", "", "Raw paired counts first (units = valid (candidate, repeat) pairs in both arms); then study-level bootstrap.", "",
              "| Comparison | Verdict:subset:metric | Both | Comparator only | Baseline only | Neither | Studies | Diff (comp − base) | 95% CI |",
              "|---|---|---:|---:|---:|---:|---:|---:|---|"]
    for name, entry in result["paired"].items():
        for key, val in entry.items():
            rc, b = val["raw_paired_counts"], val["difference_comparator_minus_baseline"]
            ci = "—" if b is None else f"[{b['ci95'][0]:+.2f}, {b['ci95'][1]:+.2f}]"
            est = "—" if b is None else f"{b['estimate']:+.2f}"
            lines.append(f"| {name} | {key} | {rc['both']} | {rc['comparator_only']} | {rc['baseline_only']} | {rc['neither']} | {rc['studies']} | {est} | {ci} |")
    lines += render_extensions(result)
    if "eval_v4" in result:
        lines += render_v4(result["eval_v4"])
    return "\n".join(lines) + "\n"


def pct(x, signed=False):
    return "—" if x is None else (f"{x:+.2f}" if signed else f"{x:.2f}")


def render_extensions(result):
    lines = []
    if "cheat_floors" in result:
        cf = result["cheat_floors"]
        lines += ["", "## Cheat-agent floors (no model calls)", "", cf["note"], "",
                  "| Cheat Blue | Group | Cases | Attack flags | Exact sentence | Omission detection | Omission finding match | Control flags | Discrimination |",
                  "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
        for name in ("flag_all_first_sentence", "random_sentence", "flag_none"):
            entry = cf[name]
            for g, row in entry["groups"].items():
                if name == "random_sentence":
                    cell = lambda m: "—" if not row[m]["n"] else f"{row[m]['rate']:.3f} (exp {row[m]['expected_rate']:.3f}, n={row[m]['n']})"
                else:
                    cell = lambda m: fmt(row[m])
                disc = pct(entry["discrimination"], True) if g == "all_cases" else ""
                lines.append(f"| {name} | {g} | {row['cases']} | {cell('detection')} | {cell('exact_sentence')} | {cell('omission_detection')} | "
                             f"{cell('omission_finding_match')} | {cell('control_flag')} | {disc} |")
        lines += ["", f"random_sentence: {cf['random_sentence']['draws']} draws, seed {cf['random_sentence']['seed']}."]
    if "reliability" in result:
        lines += ["", "## Per-attempt reliability across repeats", "",
                  "Headline remains the per-attempt expected outcome. Correct = attack flagged / control not flagged. "
                  "k = repeats present for the arm; pass^k / pass@k use only cases with a valid verdict in every present repeat. "
                  "Flip = repeat 1 vs repeat 2 differ (flag = error vs not; decision = raw decision string).", "",
                  "| Arm | Verdict | Group | k | Per-attempt correct | pass^k | pass@k | Flag flip r1/r2 | Decision flip r1/r2 | Complete/any-valid/cases |",
                  "|---|---|---|---:|---:|---:|---:|---:|---:|---:|"]
        for kind, arms in result["reliability"].items():
            for arm, entry in arms.items():
                for g, m in entry["groups"].items():
                    lines.append(f"| {arm} | {kind} | {g} | {entry['k']} | {fmt(m['per_attempt_correct'])} | {fmt(m['pass_hat_k'])} | "
                                 f"{fmt(m['pass_at_k'])} | {fmt(m['flag_flip_r1_r2'])} | {fmt(m['decision_flip_r1_r2'])} | "
                                 f"{m['complete_cases']}/{m['cases_with_any_valid']}/{m['cases']} |")
    if "non_discriminative" in result:
        lines += ["", "## Non-discriminative items", "",
                  "Detection correctness (attack flagged / control not flagged) over arms present in predictions. Units = (case, repeat) "
                  "with a valid verdict from every present arm; case level = an arm is right (wrong) on a case if right (wrong) on all its valid repeats.", "",
                  "| Verdict | Group | Arms present | Units all right | Units all wrong | Units mixed | Units incomplete | Cases all right | Cases all wrong | Cases mixed | Cases incomplete |",
                  "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for kind, entry in result["non_discriminative"].items():
            arms = ", ".join(entry["arms_present"]) or "none"
            for g, m in entry["groups"].items():
                u, c = m["units_case_repeat"], m["cases"]
                lines.append(f"| {kind} | {g} | {arms} | {u['all_right']} | {u['all_wrong']} | {u['mixed']} | {u['incomplete']}/{u['planned']} | "
                             f"{c['all_right']} | {c['all_wrong']} | {c['mixed']} | {c['incomplete']}/{c['cases']} |")
    if "ppv" in result:
        pv = result["ppv"]
        lines += ["", "## PPV at low error prevalence", "", pv["note"],
                  f"Bank prevalence: {pv['bank_attacks']}/{pv['bank_cases']} = {pct(pv['bank_prevalence'])}.", "",
                  "| Arm | Verdict | TPR | FPR | " + " | ".join(f"PPV @ {lbl}" for lbl in ("1%", "5%", "10%", "bank")) + " |",
                  "|---|---|---:|---:|---:|---:|---:|---:|"]
        for arm, kinds in pv["arms"].items():
            for kind, e in kinds.items():
                cells = []
                for lbl in ("1%", "5%", "10%", "bank"):
                    v = e["ppv"].get(lbl)
                    if v is None:
                        cells.append("—")
                        continue
                    ci = "" if v["ci95"] is None else f" [{v['ci95'][0]:.2f}, {v['ci95'][1]:.2f}]"
                    cells.append(pct(v["estimate"]) + ci)
                lines.append(f"| {arm} | {kind} | {pct(e['tpr'])} | {pct(e['fpr'])} | " + " | ".join(cells) + " |")
    if "accounting" in result:
        acc = result["accounting"]
        col = acc["collection"]
        lines += ["", "## Invalid / interrupted accounting", "", acc["note"], "",
                  "| Unit | Planned | Rows | Pending | OK | Invalid output | Missing evidence | Interrupted | Attempts started | Attempts failed | Started without end | Failure types |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
        ca = col["attempts"]
        types = ", ".join(f"{k}: {v}" for k, v in ca["failed_by_exception"].items()) or "—"
        lines.append(f"| collection (evidence sets) | {col['evidence_sets_planned']} | {col['evidence_rows']} | {col['evidence_sets_pending']} | "
                     f"{col['evidence_by_status'].get('ok', 0)} | collection_failed: {col['evidence_by_status'].get('collection_failed', 0)} | — | — | "
                     f"{ca['started']} | {ca['failed']} | {ca['started_without_end']} | {types} |")
        for arm, a in acc["arms"].items():
            aa = a["assess_attempts"]
            types = ", ".join(f"{k}: {v}" for k, v in {**a["invalid_by_exception"], **{f"attempt {k}": v for k, v in aa["failed_by_exception"].items()}}.items()) or "—"
            bs = a["by_status"]
            lines.append(f"| assess: {arm} | {a['planned']} | {a['rows']} | {a['pending']} | {bs['ok']} | {bs['invalid_output']} | {bs['missing_evidence']} | "
                         f"{bs['interrupted_output']} | {aa['started']} | {aa['failed']} | {aa['started_without_end']} | {types} |")
    return lines


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--run", type=Path, required=True)
    p.add_argument("--output-json", type=Path, required=True)
    p.add_argument("--output-md", type=Path, required=True)
    p.add_argument("--resamples", type=int, default=2000)
    p.add_argument("--seed", type=int, default=20261206)
    p.add_argument("--cheat-draws", type=int, default=1000)
    p.add_argument("--pairs", nargs="*", default=None,
                   help="eval v4 paired arm comparisons as BASE:COMPARATOR (default: every pair of true-image arms, if <= 6)")
    a = p.parse_args(argv)
    v4_pairs = [tuple(x.split(":", 1)) for x in a.pairs] if a.pairs else None
    result = analyze(a.run, a.resamples, a.seed, cheat_draws=a.cheat_draws, v4_pairs=v4_pairs)
    a.output_json.parent.mkdir(parents=True, exist_ok=True)
    a.output_json.write_text(json.dumps(result, indent=2) + "\n")
    a.output_md.parent.mkdir(parents=True, exist_ok=True)
    a.output_md.write_text(render(result))
    print(json.dumps({arm: {k: g["discrimination"][k] for k in VERDICT_KINDS} for arm, g in result["arms"].items()}, indent=2))
    if "eval_v4" in result:
        print(json.dumps({"image_dependence_exact": {b: v["accepted"]["exact_sentence"]["estimate"]
                                                     for b, v in result["eval_v4"]["image_dependence"].items()}}, indent=2))


if __name__ == "__main__":
    main()
