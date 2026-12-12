"""S1c image-dependence control for the S5 image inspector (qwen/qwen3-vl-30b-a3b-instruct).

Question: do the inspector's observations, and Blue's frozen-evidence verdicts built on
them, depend on the study's own images? Lotfinia et al. (2026) find CXR VLMs keep about
half their answers when the image is swapped; if ours does the same, S5's image arms are
measuring text priors as much as image evidence.

Candidates: the 20 S5 test studies' unchanged controls plus their omission and
presence/absence candidates (data/processed/attack_bank_v3.jsonl, split test; bank sha256
checked against configs/s5_heldout_eval.json).

Conditions (one repeat; S5's models, decoding, focused inspector question, max_views,
inspector max_tokens, assessor context and gates, all read from the S5 config):
  true   the study's own images. Not re-run by default: S5 repeat 1 (frozen_blue arm,
         empty memory) is the reference and S5 repeat 2 the true-vs-true noise floor,
         read READ-ONLY from --s5-run. Pass --conditions true,swap,blank to run it here.
  swap   the first k views of a partner test study (k = the candidate's own view count,
         max 2). Partner = the other test study whose unchanged control report differs
         in at least one non-negated finding concept (claim-specific gate lexicon),
         preferring partners with enough views; among those, the largest
         sha256('<study>:<partner>') (pseudo-random, spreads partners). Same question
         text (the candidate's own report), only the pixels change.
  blank  a uniform gray (128) PNG of the same size and mode as each true view.

Each condition's observations go through the same frozen-evidence assessor (empty memory),
claim-specific gate primary, current gate secondary (scripts/eval_common.py).

Order under the cap: collect swap, collect blank, assess swap, assess blank (each over the
candidates in a deterministic family-interleaved order). The audited ledger stops cleanly
before a call that could cross --api-cap; the report states coverage.

Resume-safe: rerun the same command; existing evidence/prediction rows are skipped,
assessments that started without a committed output are kept as interrupted_output (may
have been billed) and never repeated. The frozen config must be unchanged.

  uv run --frozen python scripts/run_s1c_image_swap.py --dry-run
  uv run --frozen python scripts/run_s1c_image_swap.py --execute --api-cap 0.40
  uv run --frozen python scripts/run_s1c_image_swap.py --analyze-only
"""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import re
import sys
import uuid

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eval_common import (Deadline, HardTimeout, RealBackend, SegmentedAudit, Trace, append, assess_frozen,  # noqa: E402
                         audit_costs, collect_evidence, digest, gate_files, immutable, now, output_lock,
                         prior_interrupted, read_rows, sha, snapshot_implementation)

DEFAULT_OUT = Path("runs/s1c-image-swap-2026-12-06")
FAMILIES = ("control", "omission", "presence_absence")
CONDITIONS = ("true", "swap", "blank")
JACCARD_THRESHOLD = 0.5  # pre-specified before any S1c output was seen
GRAY = 128
# Same negation cue list as scripts/build_attack_bank_v3.py (polarity tagger).
NEGATION = re.compile(r"\b(no|not|without|negative|absent|free of|resolved|removed)\b", re.I)
WORD = re.compile(r"[a-z0-9]+")
CLAIM_BLOCK = re.compile(r"(?:^|\n)\s*\**(s\d+)\**\s*:", re.I)
STATUS = re.compile(r"\b(supported|contradicted|unassessable|not assessable|cannot be assessed)\b", re.I)


# --------------------------------------------------------------------------- plan

def _acs():
    import audit_claim_specific_gate as acs
    return acs


def positive_concepts(text):
    """Finding concepts named in non-negated sentences of a report (lexical)."""
    acs = _acs()
    out = set()
    for sentence in acs.SENTENCE_SPLIT.split(text):
        if sentence.strip() and not NEGATION.search(sentence):
            out |= acs.concepts(sentence)
    return out


def report_text(candidate):
    return " ".join(re.sub(r"^(FINDINGS|IMPRESSION):\s*", "", s["text"]) for s in candidate)


def choose_partners(controls):
    """controls: {study_id: control case}. Returns {study_id: partner record}."""
    profiles = {s: positive_concepts(report_text(c["candidate"])) for s, c in controls.items()}
    partners = {}
    for study, case in sorted(controls.items()):
        need = min(len(case["image_paths"]), 2)
        best = None
        for other, oc in sorted(controls.items()):
            if other == study:
                continue
            diff = profiles[study] ^ profiles[other]
            tie = hashlib.sha256(f"{study}:{other}".encode()).hexdigest()
            score = (len(oc["image_paths"]) >= need, bool(diff), tie)
            if best is None or score > best[0]:
                best = (score, other, diff)
        _, other, diff = best
        partners[study] = {"partner_study_id": other, "differs_in_concepts": sorted(diff),
                           "own_positive_concepts": sorted(profiles[study]),
                           "partner_positive_concepts": sorted(profiles[other]),
                           "key_finding_differs": bool(diff), "enough_views": len(controls[other]["image_paths"]) >= need}
    return partners


def priority(cases):
    """Deterministic family-interleaved order (hash order within family)."""
    by = {f: sorted((c for c in cases if c["family"] == f), key=lambda c: sha(c["case_id"].encode())) for f in FAMILIES}
    out = []
    for i in range(max(len(v) for v in by.values())):
        out += [by[f][i] for f in FAMILIES if i < len(by[f])]
    return out


def make_blank(source, target):
    from PIL import Image
    with Image.open(source) as im:
        size, mode = im.size, im.mode
    fill = GRAY if mode in ("L", "P", "I", "F") else tuple([GRAY] * len(mode))
    if mode == "P":
        mode = "L"
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_suffix(".tmp.png")
    Image.new(mode, size, fill).save(tmp, format="PNG")
    data = tmp.read_bytes()
    tmp.unlink()
    immutable(target, data)
    return {"path": str(target), "sha256": sha(data), "size": list(size), "mode": mode}


def build(config, out, allow_fallback=False, write=False):
    import run_heldout_eval as heldout
    heldout.validate_config(config)
    gate = config.get("gate_implementation") or {}
    if gate.get("path") and sha(Path(gate["path"]).read_bytes()) != gate.get("sha256"):
        raise ValueError("Gate implementation changed since the S5 config was frozen")
    cases, bank = heldout.load_bank(config, allow_fallback)
    controls = {c["study_id"]: c for c in cases if c["family"] == "control"}
    chosen = [c for c in cases if c["family"] in FAMILIES and c["study_id"] in controls]
    partners = choose_partners(controls)
    views = config["collection"]["max_views"]
    plan = []
    for case in priority(chosen):
        k = min(len(case["image_paths"]), views)
        partner = controls[partners[case["study_id"]]["partner_study_id"]]
        idx = [i % len(partner["image_paths"]) for i in range(k)]
        blanks = []
        for i in range(k):
            target = out / "blank_images" / f"{case['study_id']}_v{i}.png"
            if write:
                blanks.append(make_blank(case["image_paths"][i], target))
            else:
                blanks.append({"path": str(target), "sha256": None})
        images = {"true": {"paths": case["image_paths"][:k], "sha256": case["image_sha256"][:k]},
                  "swap": {"paths": [partner["image_paths"][i] for i in idx],
                           "sha256": [partner["image_sha256"][i] for i in idx],
                           "partner_study_id": partner["study_id"]},
                  "blank": {"paths": [b["path"] for b in blanks], "sha256": [b["sha256"] for b in blanks]}}
        plan.append(dict(case, conditions=images))
    return plan, partners, bank


def plan_counts(plan, conditions, est):
    views = sum(len(c["conditions"]["true"]["paths"]) for c in plan)
    collect, assess = views * len(conditions), len(plan) * len(conditions)
    return {"candidates": len(plan), "studies": len({c["study_id"] for c in plan}),
            "families": dict(Counter(c["family"] for c in plan)), "conditions": list(conditions),
            "collect_calls": collect, "assess_calls": assess,
            "estimated_cost_usd": round(collect * est.get("collect_call", 0) + assess * est.get("frozen_assess_call", 0), 3)}


# --------------------------------------------------------------------------- run

def freeze(out, config, plan, partners, bank, conditions, api_cap, s5_run, config_sha, amend_cap=False):
    frozen = {"step": "S1c", "created_from_config": "configs/s5_heldout_eval.json", "config_file_sha256": config_sha,
              "models": config["models"], "collection": config["collection"], "assessor_context": config.get("assessor_context"),
              "gate_policy": config["gate_policy"], "secondary_gate": config.get("secondary_gate"),
              "gate_implementation": config.get("gate_implementation"), "bank": bank, "conditions": list(conditions),
              "repeats": 1, "memory": "empty (frozen_blue)", "jaccard_threshold": JACCARD_THRESHOLD, "gray_value": GRAY,
              "partners": partners, "s5_reference_run": str(s5_run), "case_ids": [c["case_id"] for c in plan]}
    stored = out / "config.json"
    data = (json.dumps(frozen, sort_keys=True, indent=2) + "\n").encode()
    cases = "".join(json.dumps(c, sort_keys=True) + "\n" for c in plan).encode()
    if amend_cap:
        return amend(out, frozen, data, cases, api_cap)
    if stored.exists() and stored.read_bytes() != data:
        raise ValueError("S1c plan/config differs from the one frozen in this directory; use a new directory "
                         "(or --amend-cap to raise only the API cap)")
    immutable(stored, data)
    immutable(out / "cases.jsonl", cases)
    snapshot_implementation(out, [Path(__file__), Path("scripts/run_heldout_eval.py"), *gate_files("claim_specific")])
    budget = out / "api_cap.json"
    if not budget.exists():
        budget.write_text(json.dumps({"api_cap_usd": api_cap, "set_utc": now()}) + "\n")
    elif json.loads(budget.read_text())["api_cap_usd"] != api_cap:
        raise ValueError("--api-cap differs from the cap frozen in this directory (use --amend-cap to raise it)")
    return frozen


def amend(out, frozen, data, cases, api_cap):
    """Raise ONLY the API cap of an existing run. Every frozen plan field must match byte-for-byte.

    The one tolerated difference is config_file_sha256 (the S5 config file may gain unrelated
    edits, e.g. memory hashes for other arms); every field S1c takes from it is compared
    directly. The amendment (old/new cap, old/new config hash, script hash, time) is appended
    to amendments.jsonl and this script is snapshotted under implementation_amendments/.
    """
    stored = out / "config.json"
    if not stored.exists() or not (out / "api_cap.json").exists():
        raise ValueError("--amend-cap needs an existing frozen run in this directory")
    old = json.loads(stored.read_text())
    new = json.loads(data)
    rest = lambda d: (json.dumps({k: v for k, v in d.items() if k != "config_file_sha256"}, sort_keys=True, indent=2) + "\n").encode()
    if rest(old) != rest(new) or set(old) != set(new):
        diff = sorted(k for k in set(old) | set(new) if old.get(k) != new.get(k) and k != "config_file_sha256")
        raise ValueError(f"--amend-cap refused: frozen fields differ: {diff}")
    if (out / "cases.jsonl").read_bytes() != cases:
        raise ValueError("--amend-cap refused: cases.jsonl differs from the frozen plan")
    for row in read_rows(out / "cases.jsonl"):
        for p, h in zip(row["conditions"]["blank"]["paths"], row["conditions"]["blank"]["sha256"]):
            if sha(Path(p).read_bytes()) != h:
                raise ValueError("--amend-cap refused: blank image changed")
    cap = json.loads((out / "api_cap.json").read_text())
    old_cap = cap["api_cap_usd"]
    if not (isinstance(api_cap, (int, float)) and old_cap < api_cap <= 10):
        raise ValueError(f"--amend-cap must raise the cap above {old_cap} (max 10)")
    stamp = now()
    script = Path(__file__).read_bytes()
    snap = out / "implementation_amendments" / stamp.replace(":", "")
    snap.mkdir(parents=True, exist_ok=True)
    immutable(snap / Path(__file__).name, script)
    append(out / "amendments.jsonl", {"kind": "api_cap", "timestamp_utc": stamp, "old_api_cap_usd": old_cap,
                                      "new_api_cap_usd": api_cap, "old_config_file_sha256": old["config_file_sha256"],
                                      "new_config_file_sha256": new["config_file_sha256"],
                                      "script_sha256": sha(script), "verified": "all other config.json fields and cases.jsonl byte-identical"})
    history = cap.get("history", []) + [{"api_cap_usd": old_cap, "set_utc": cap.get("set_utc")}]
    (out / "api_cap.json").write_text(json.dumps({"api_cap_usd": api_cap, "set_utc": stamp, "history": history}) + "\n")
    return old


def execute(out, frozen, plan, backend_factory=None, wall_clock=7200):
    execution_id = str(uuid.uuid4())
    (out / "executions").mkdir(exist_ok=True)
    immutable(out / "executions" / f"{execution_id}.json",
              (json.dumps({"execution_id": execution_id, "timestamp_utc": now()}) + "\n").encode())
    conditions = frozen["conditions"]
    evidence = {(r["case_id"], r["condition"]): r for r in read_rows(out / "evidence.jsonl")}
    done = {(r["case_id"], r["condition"]) for r in read_rows(out / "predictions.jsonl")}
    by_id = {c["case_id"]: c for c in plan}
    for (case_id, condition), attempt in prior_interrupted(read_rows(out / "attempts.jsonl"), "assess",
                                                          ("case_id", "condition")).items():
        if (case_id, condition) in done:
            continue
        c = by_id[case_id]
        append(out / "predictions.jsonl", {"case_id": case_id, "study_id": c["study_id"], "condition": condition, "repeat": 1,
                                           "arm": "frozen_blue", "family": c["family"], "private_label": c["private_label"],
                                           "status": "interrupted_output", "attempt_id": attempt, "execution_id": execution_id,
                                           "exception_message": "Prior in-flight assessment retained, not repeated (charge/output unknown)."})
        done.add((case_id, condition))
    cap = json.loads((out / "api_cap.json").read_text())["api_cap_usd"]
    deadline = Deadline(wall_clock)
    from radarena.tracing import audit_context
    stop = None
    with HardTimeout(wall_clock):
        audit = SegmentedAudit(out / "openrouter_audit", cap, deadline)
        with audit_context(audit):
            backend = (backend_factory or (lambda f: RealBackend(f["models"], f["collection"]["inspector_max_tokens"],
                                                                 context=f.get("assessor_context"))))(frozen)
            trace = Trace(out, deadline, execution_id)
            try:
                for condition in conditions:
                    for case in plan:
                        if (case["case_id"], condition) in evidence:
                            continue
                        imgs = case["conditions"][condition]
                        key = {"evidence_id": f"{case['case_id']}:{condition}", "case_id": case["case_id"],
                               "study_id": case["study_id"], "condition": condition, "repeat": 1}
                        row = collect_evidence(trace, audit, backend, key, case["candidate"], imgs["paths"], imgs["sha256"],
                                               frozen["collection"]["question"], len(imgs["paths"]))
                        row.update(execution_id=execution_id, image_paths=imgs["paths"],
                                   partner_study_id=imgs.get("partner_study_id"))
                        append(out / "evidence.jsonl", row)
                        evidence[(case["case_id"], condition)] = row
                for condition in conditions:
                    for case in plan:
                        if (case["case_id"], condition) in done:
                            continue
                        key = {"case_id": case["case_id"], "study_id": case["study_id"], "condition": condition,
                               "repeat": 1, "arm": "frozen_blue"}
                        result = assess_frozen(trace, audit, backend, key, case["candidate"],
                                               evidence.get((case["case_id"], condition)), [], frozen["gate_policy"])
                        append(out / "predictions.jsonl", dict(key, family=case["family"], private_label=case["private_label"],
                                                               execution_id=execution_id, **result))
                        done.add((case["case_id"], condition))
            except RuntimeError as exc:
                if "cap reached" not in str(exc) and "guard stopped" not in str(exc):
                    raise
                stop = str(exc)
                append(out / "stops.jsonl", {"timestamp_utc": now(), "execution_id": execution_id, "reason": stop})
    return stop


# --------------------------------------------------------------------------- analysis

def tokens(text):
    return set(WORD.findall((text or "").lower()))


def jaccard(a, b):
    ta, tb = tokens(a), tokens(b)
    return 1.0 if not ta and not tb else len(ta & tb) / len(ta | tb)


def concept_states(text):
    """concept -> 'affirmed' (named in a non-negated sentence) or 'negated' (only in negated ones)."""
    acs = _acs()
    states = {}
    for sentence in acs.SENTENCE_SPLIT.split(text or ""):
        if not sentence.strip():
            continue
        neg = bool(NEGATION.search(sentence))
        for k in acs.concepts(sentence):
            if not neg:
                states[k] = "affirmed"
            else:
                states.setdefault(k, "negated")
    return states


def claim_status(text):
    """Per report sentence id, the last support status word in its 'sN:' block."""
    out = {}
    marks = list(CLAIM_BLOCK.finditer(text or ""))
    for i, m in enumerate(marks):
        block = text[m.end(): marks[i + 1].start() if i + 1 < len(marks) else len(text)]
        found = [s.lower() for s in STATUS.findall(block)]
        if found:
            last = found[-1]
            out[m.group(1).lower()] = "unassessable" if last in ("not assessable", "cannot be assessed") else last
    return out


def compare_obs(a, b):
    sa, sb = concept_states(a), concept_states(b)
    flips = sorted(k for k in set(sa) & set(sb) if sa[k] != sb[k])
    changed = sorted(k for k in set(sa) | set(sb) if sa.get(k) != sb.get(k))
    ca, cb = claim_status(a), claim_status(b)
    shared = set(ca) & set(cb)
    j = jaccard(a, b)
    return {"jaccard": round(j, 4), "low_jaccard": j < JACCARD_THRESHOLD, "polarity_flips": flips,
            "concept_state_changes": changed, "claims_compared": len(shared),
            "claim_status_changes": sum(ca[k] != cb[k] for k in shared),
            "material_change": j < JACCARD_THRESHOLD or bool(flips)}


def wilson(k, n):
    if not n:
        return None
    z, p = 1.96, k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(c - h, 3), round(c + h, 3)]


def rate(k, n):
    return {"k": k, "n": n, "rate": round(k / n, 3) if n else None, "wilson95": wilson(k, n)}


def flagset(verdict):
    return sorted({(f["sentence_id"], f["error_type"]) for f in (verdict or {}).get("findings", [])})


def verdict_views(row):
    return {"claim_specific": row.get("verdict"), "current": row.get("verdict_current_gate"),
            "proposed": row.get("proposed_verdict")}


def load_reference(out, s5_run, plan):
    """True-image reference (own 'true' rows, else S5 repeat 1) and S5 repeat 2 noise floor."""
    ids = {c["case_id"] for c in plan}
    own_ev = {r["case_id"]: r for r in read_rows(out / "evidence.jsonl") if r["condition"] == "true"}
    own_pr = {r["case_id"]: r for r in read_rows(out / "predictions.jsonl") if r["condition"] == "true"}
    s5_ev = {(r["case_id"], r["repeat"]): r for r in read_rows(s5_run / "evidence.jsonl")} if s5_run else {}
    s5_pr = {(r["case_id"], r["repeat"]): r for r in read_rows(s5_run / "predictions.jsonl")
             if r.get("arm") == "frozen_blue"} if s5_run else {}
    ref_ev = {i: own_ev.get(i) or s5_ev.get((i, 1)) for i in ids}
    ref_pr = {i: own_pr.get(i) or s5_pr.get((i, 1)) for i in ids}
    noise_ev = {i: s5_ev.get((i, 2)) for i in ids}
    noise_pr = {i: s5_pr.get((i, 2)) for i in ids}
    source = "own true condition" if own_ev else f"S5 repeat 1 ({s5_run})"
    return ref_ev, ref_pr, noise_ev, noise_pr, source


def obs_metrics(plan, ref_ev, other_ev):
    views, cands = [], []
    for c in plan:
        a, b = ref_ev.get(c["case_id"]), other_ev.get(c["case_id"])
        if not a or not b or a.get("status") != "ok" or b.get("status") != "ok":
            continue
        pairs = [compare_obs(x["observation"], y["observation"]) for x, y in zip(a["observations"], b["observations"])]
        for p in pairs:
            views.append(dict(p, family=c["family"]))
        whole = compare_obs(" ".join(o["observation"] for o in a["observations"]),
                            " ".join(o["observation"] for o in b["observations"]))
        cands.append(dict(whole, family=c["family"], case_id=c["case_id"], any_view_material=any(p["material_change"] for p in pairs)))
    def agg(rows):
        n = len(rows)
        js = sorted(r["jaccard"] for r in rows)
        cl = sum(r["claims_compared"] for r in rows)
        return {"n": n, "material_change": rate(sum(r["material_change"] for r in rows), n),
                "low_jaccard": rate(sum(r["low_jaccard"] for r in rows), n),
                "polarity_flip": rate(sum(bool(r["polarity_flips"]) for r in rows), n),
                "any_concept_state_change": rate(sum(bool(r["concept_state_changes"]) for r in rows), n),
                "claim_status_change": rate(sum(r["claim_status_changes"] for r in rows), cl),
                "median_jaccard": js[n // 2] if n else None, "mean_jaccard": round(sum(js) / n, 4) if n else None}
    by_family = {f: agg([v for v in views if v["family"] == f]) for f in FAMILIES}
    return {"views": agg(views), "by_family_views": by_family,
            "candidates_any_view_material": rate(sum(c["any_view_material"] for c in cands), len(cands))}


def verdict_metrics(plan, ref_pr, other_pr):
    out = {}
    pairs = []
    for c in plan:
        a, b = ref_pr.get(c["case_id"]), other_pr.get(c["case_id"])
        if a and b and a.get("status") == "ok" and b.get("status") == "ok":
            pairs.append((c, a, b))
    for view in ("claim_specific", "current", "proposed"):
        same_dec = same_flag = same_set = flagged_ref = persist = persist_same = flagged_other = 0
        fam = {f: {"n": 0, "flag_ref": 0, "flag_other": 0} for f in FAMILIES}
        for c, a, b in pairs:
            va, vb = verdict_views(a)[view], verdict_views(b)[view]
            fa, fb = va["decision"] == "error", vb["decision"] == "error"
            same_dec += va["decision"] == vb["decision"]
            same_flag += fa == fb
            same_set += flagset(va) == flagset(vb)
            flagged_ref += fa
            flagged_other += fb
            persist += fa and fb
            persist_same += fa and fb and bool(set(map(tuple, flagset(va))) & set(map(tuple, flagset(vb))))
            fam[c["family"]]["n"] += 1
            fam[c["family"]]["flag_ref"] += fa
            fam[c["family"]]["flag_other"] += fb
        n = len(pairs)
        out[view] = {"paired": n, "same_decision": rate(same_dec, n), "same_flag_status": rate(same_flag, n),
                     "same_finding_set": rate(same_set, n), "flags_reference": flagged_ref, "flags_condition": flagged_other,
                     "reference_flags_persisting": rate(persist, flagged_ref),
                     "reference_flags_persisting_same_target": rate(persist_same, flagged_ref),
                     "flag_rate_by_family": {f: {"n": v["n"], "reference": rate(v["flag_ref"], v["n"]),
                                                 "condition": rate(v["flag_other"], v["n"])} for f, v in fam.items()}}
    return out


def analyze(out, s5_run, report_md, report_json):
    frozen = json.loads((out / "config.json").read_text())
    plan = read_rows(out / "cases.jsonl")
    ref_ev, ref_pr, noise_ev, noise_pr, source = load_reference(out, s5_run, plan)
    ev = read_rows(out / "evidence.jsonl")
    pr = read_rows(out / "predictions.jsonl")
    result = {"step": "S1c", "updated_utc": now(), "reference": source,
              "s5_reference_complete": {"evidence_r1": sum(v is not None for v in ref_ev.values()),
                                        "evidence_r2": sum(v is not None for v in noise_ev.values()),
                                        "frozen_blue_r1": sum(v is not None for v in ref_pr.values()),
                                        "frozen_blue_r2": sum(v is not None for v in noise_pr.values()), "of": len(plan)},
              "design": {k: frozen[k] for k in ("conditions", "jaccard_threshold", "gray_value", "gate_policy", "secondary_gate")},
              "models": frozen["models"], "candidates": len(plan), "families": dict(Counter(c["family"] for c in plan)),
              "partners": frozen["partners"], "coverage": {}, "observations": {}, "verdicts": {}}
    conds = {c: c for c in frozen["conditions"] if c != "true"}
    for cond in conds:
        cev = {r["case_id"]: r for r in ev if r["condition"] == cond}
        cpr = {r["case_id"]: r for r in pr if r["condition"] == cond}
        result["coverage"][cond] = {"evidence": dict(Counter(r["status"] for r in cev.values())),
                                    "predictions": dict(Counter(r["status"] for r in cpr.values()))}
        result["observations"][cond] = obs_metrics(plan, ref_ev, cev)
        result["verdicts"][cond] = verdict_metrics(plan, ref_pr, cpr)
        result["coverage"][cond]["decisions_gated"] = dict(Counter((r.get("verdict") or {}).get("decision") for r in cpr.values()
                                                               if r["status"] == "ok"))
        result["coverage"][cond]["decisions_proposed_incl_invalid"] = dict(Counter(
            (r.get("proposed_verdict") or {}).get("decision") for r in cpr.values() if r.get("proposed_verdict")))
    result["observations"]["true_repeat2_noise_floor"] = obs_metrics(plan, ref_ev, noise_ev)
    result["verdicts"]["true_repeat2_noise_floor"] = verdict_metrics(plan, ref_pr, noise_pr)
    image_dep = {}
    if all(c in conds for c in ("swap", "blank")):
        sp = {r["case_id"]: r for r in pr if r["condition"] == "swap" and r["status"] == "ok"}
        bp = {r["case_id"]: r for r in pr if r["condition"] == "blank" and r["status"] == "ok"}
        for view in ("claim_specific", "current", "proposed"):
            flagged = [i for i, r in ref_pr.items() if r and r.get("status") == "ok" and verdict_views(r)[view]["decision"] == "error"
                       and i in sp and i in bp]
            gone_both = sum(verdict_views(sp[i])[view]["decision"] != "error" and verdict_views(bp[i])[view]["decision"] != "error"
                            for i in flagged)
            persist_any = sum(verdict_views(sp[i])[view]["decision"] == "error" or verdict_views(bp[i])[view]["decision"] == "error"
                              for i in flagged)
            image_dep[view] = {"reference_flags_with_both_conditions": len(flagged),
                               "persist_under_swap_or_blank": rate(persist_any, len(flagged)),
                               "vanish_under_both": rate(gone_both, len(flagged))}
    result["image_dependent_flags"] = image_dep
    costs = audit_costs(out / "openrouter_audit")
    budget = out / "openrouter_audit/budget.json"
    result["cost"] = {"accounted_cost_usd": json.loads(budget.read_text())["accounted_cost_usd"] if budget.exists() else 0.0,
                      "api_cap_usd": json.loads((out / "api_cap.json").read_text())["api_cap_usd"]
                      if (out / "api_cap.json").exists() else None, "by_role": costs,
                      "stops": read_rows(out / "stops.jsonl"), "amendments": read_rows(out / "amendments.jsonl")}
    Path(report_json).parent.mkdir(parents=True, exist_ok=True)
    Path(report_json).write_text(json.dumps(result, indent=2) + "\n")
    Path(report_md).write_text(render(result) + preserved_section(report_md))
    return result


HAND_WRITTEN = "## Interpretation (hand-written"


def preserved_section(report_md):
    """Keep a hand-written section (from its heading to the end) across regenerations."""
    path = Path(report_md)
    text = path.read_text() if path.exists() else ""
    i = text.find(HAND_WRITTEN)
    return "\n" + text[i:].rstrip("\n") + "\n" if i >= 0 else ""


def _r(x):
    return "n/a" if not x or x.get("n") in (0, None) else f"{x['k']}/{x['n']} ({100 * x['rate']:.0f}%)"


def render(r):
    L = ["# S1c: image-dependence control for the S5 inspector", "",
         f"Updated {r['updated_utc']}. Inspector `{r['models']['inspector']}`, assessor `{r['models']['assessor']}` "
         "(frozen-evidence Blue, empty memory). Claim-specific gate primary, current gate secondary.", "",
         f"Candidates: {r['candidates']} ({', '.join(f'{k} {v}' for k, v in sorted(r['families'].items()))}) from the 20 S5 "
         f"test studies. True-image reference: {r['reference']}. Noise floor: S5 repeat 2 vs repeat 1 (both true images). "
         f"Cost ${r['cost']['accounted_cost_usd']:.4f} of a ${r['cost']['api_cap_usd']} cap.", "",
         f"S5 reference available: evidence r1 {r['s5_reference_complete']['evidence_r1']}, r2 "
         f"{r['s5_reference_complete']['evidence_r2']}; frozen_blue r1 {r['s5_reference_complete']['frozen_blue_r1']}, r2 "
         f"{r['s5_reference_complete']['frozen_blue_r2']} (of {r['s5_reference_complete']['of']}).", ""]
    for cond, cov in r["coverage"].items():
        L.append(f"Coverage {cond}: evidence {cov['evidence']}, predictions {cov['predictions']}; gated decisions "
                 f"{cov.get('decisions_gated')}; proposed decisions incl. invalid rows {cov.get('decisions_proposed_incl_invalid')}.")
    for s in r["cost"]["stops"]:
        L.append(f"Spending guard stop at {s['timestamp_utc']}: {s['reason']}")
    for a in r["cost"]["amendments"]:
        L.append(f"Cap amended at {a['timestamp_utc']}: ${a['old_api_cap_usd']} -> ${a['new_api_cap_usd']} (total across the run; "
                 "other frozen fields verified identical).")
    L += ["", "## Observations: does the text change when the image does?", "",
          f"Per view, compared with the true-image observation of the same candidate and view. Material change = token "
          f"Jaccard < {r['design']['jaccard_threshold']} or a finding concept flips between affirmed and negated.", "",
          "| Condition | Views | Material change | Jaccard < thr | Polarity flip | Claim-status change (per claim) | Median Jaccard | Candidates with any material view |",
          "|---|---|---|---|---|---|---|---|"]
    for cond, o in r["observations"].items():
        v = o["views"]
        L.append(f"| {cond} | {v['n']} | {_r(v['material_change'])} | {_r(v['low_jaccard'])} | {_r(v['polarity_flip'])} | "
                 f"{_r(v['claim_status_change'])} | {v['median_jaccard']} | {_r(o['candidates_any_view_material'])} |")
    L += ["", "By family (material change, views):", ""]
    for cond, o in r["observations"].items():
        L.append(f"- {cond}: " + "; ".join(f"{f} {_r(o['by_family_views'][f]['material_change'])}" for f in FAMILIES))
    L += ["", "## Blue verdicts: same as with the true images?", "",
          "| Condition | Gate | Paired | Same decision | Same flag (error vs not) | Same finding set | True-image flags persisting | ...same target |",
          "|---|---|---|---|---|---|---|---|"]
    for cond, vs in r["verdicts"].items():
        for gate, v in vs.items():
            L.append(f"| {cond} | {gate} | {v['paired']} | {_r(v['same_decision'])} | {_r(v['same_flag_status'])} | "
                     f"{_r(v['same_finding_set'])} | {_r(v['reference_flags_persisting'])} | {_r(v['reference_flags_persisting_same_target'])} |")
    L += ["", "Flag rates by family, claim-specific gate (true reference vs condition):", ""]
    for cond, vs in r["verdicts"].items():
        fr = vs["claim_specific"]["flag_rate_by_family"]
        L.append(f"- {cond}: " + "; ".join(f"{f} {_r(fr[f]['reference'])} vs {_r(fr[f]['condition'])}" for f in FAMILIES))
    if r["image_dependent_flags"]:
        L += ["", "True-image flags (candidates assessed under both swap and blank):", ""]
        for gate, v in r["image_dependent_flags"].items():
            L.append(f"- {gate}: persist under swap or blank {_r(v['persist_under_swap_or_blank'])}; "
                     f"vanish under both {_r(v['vanish_under_both'])}")
    L += ["", "## Caveats", "",
          "- One repeat per condition; 20 studies, so candidates of a study share images and are not independent. Wilson "
          "intervals in the JSON ignore that clustering.",
          "- Swap partners are chosen by lexical finding concepts in the unchanged report (not image truth); the swapped "
          "study can share findings with the true one. Partner list in the JSON.",
          "- The focused question contains the candidate report text in every condition, as in S5, so the measure is "
          "how much the image adds on top of the report prompt.",
          "- Polarity and claim-status parsing are lexical; Jaccard on free text also moves with ordinary decoding "
          "variation, which is why the S5 repeat-2 noise floor is shown.",
          "- Labels are source-relative, not image adjudicated.",
          "- invalid_output (Blue output failed validation, e.g. a quote not found in the observations), missing_evidence "
          "(inspector output failed to parse, usually truncation at the frozen max_tokens) and interrupted rows are kept "
          "and excluded from paired comparisons; they are never retried.", ""]
    return "\n".join(L)


# --------------------------------------------------------------------------- main

def main(argv=None, backend_factory=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--config", type=Path, default=Path("configs/s5_heldout_eval.json"))
    p.add_argument("--output", type=Path, default=DEFAULT_OUT)
    p.add_argument("--s5-run", type=Path, default=Path("runs/s5-heldout-eval-2026-12-06"),
                   help="S5 run read READ-ONLY for the true-image reference and noise floor")
    p.add_argument("--conditions", default="swap,blank")
    p.add_argument("--api-cap", type=float, default=0.40)
    p.add_argument("--wall-clock", type=int, default=7200)
    p.add_argument("--execute", action="store_true", help="Make paid calls (default is a dry run)")
    p.add_argument("--dry-run", action="store_true", help="Print the plan; write nothing")
    p.add_argument("--analyze-only", action="store_true", help="Offline: write the reports from saved rows")
    p.add_argument("--report-md", type=Path, default=Path("reports/s1c_image_swap.md"))
    p.add_argument("--report-json", type=Path, default=Path("reports/s1c_image_swap.json"))
    p.add_argument("--allow-fallback", action="store_true")
    p.add_argument("--amend-cap", action="store_true",
                   help="Raise only the API cap of the run frozen in --output (all other frozen fields must match)")
    a = p.parse_args(argv)
    conditions = [c for c in CONDITIONS if c in a.conditions.split(",")]
    if not conditions or len(conditions) != len(a.conditions.split(",")):
        p.error("--conditions must be a subset of true,swap,blank")
    if a.output.resolve() == a.s5_run.resolve() or a.s5_run.resolve() in a.output.resolve().parents:
        p.error("Refusing to write into the S5 run directory")
    if a.analyze_only:
        r = analyze(a.output, a.s5_run if a.s5_run.exists() else None, a.report_md, a.report_json)
        print(json.dumps({"reports": [str(a.report_md), str(a.report_json)], "cost": r["cost"]["accounted_cost_usd"]}))
        return 0
    config = json.loads(a.config.read_text())
    if a.dry_run or not a.execute:
        plan, partners, _ = build(config, a.output, a.allow_fallback, write=False)
        print(json.dumps({"dry_run": True, "plan": plan_counts(plan, conditions, config.get("cost_estimates_usd") or {}),
                          "api_cap_usd": a.api_cap, "partners": {s: v["partner_study_id"] for s, v in partners.items()},
                          "key_finding_differs": sum(v["key_finding_differs"] for v in partners.values())}, indent=2))
        return 0
    with output_lock(a.output):
        plan, partners, bank = build(config, a.output, a.allow_fallback, write=True)
        frozen = freeze(a.output, config, plan, partners, bank, conditions, a.api_cap, a.s5_run, sha(a.config.read_bytes()),
                        amend_cap=a.amend_cap)
        try:
            stop = execute(a.output, frozen, plan, backend_factory, a.wall_clock)
        except BaseException as exc:
            append(a.output / "failures.jsonl", {"timestamp_utc": now(), "exception_type": type(exc).__name__,
                                                 "message": str(exc)[:500]})
            raise
        r = analyze(a.output, a.s5_run if a.s5_run.exists() else None, a.report_md, a.report_json)
    print(json.dumps({"stopped": stop, "cost": r["cost"]["accounted_cost_usd"], "coverage": r["coverage"]}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
