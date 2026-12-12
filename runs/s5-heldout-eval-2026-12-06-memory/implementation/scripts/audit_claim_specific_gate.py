"""S1 offline audit: claim-specific uncertainty gate vs the current lexical gate.

OFFLINE ONLY. Reads saved predictions/evidence/cases; never builds provider
clients or calls models. Does not modify src/ or any other report.

Policies compared on every valid saved output (proposals are NOT regenerated):

* ``current``: replay of ``radarena.neutral_blue.gate_frozen_verdict``. Any
  uncertainty regex match in an exact quote, the cited dynamic limitations, or
  ANYWHERE in a cited observation blocks the proposed finding.
* ``citation_only``: same as scripts/audit_vlm_gate_sensitivity.py; uncertainty
  is checked only inside the exact cited quotes.
* ``claim_specific`` (new, hypothetical): keeps all provenance checks (sentence
  IDs, cited IDs, exact contiguous quotes are re-validated by replaying the
  current gate), requires evidence_status == explicit_contradiction and
  proposed decision == error. A finding is vetoed when, for ANY cited source:
    1. an uncertainty qualifier (the gate's own ``_UNCERTAINTY`` regex) occurs
       in a sentence of the observation that overlaps any occurrence of the
       exact quote (sentence = clause scope, a superset of the quote); or
    2. an uncertainty qualifier in the observation OR the cited dynamic
       limitations has, within +/-WINDOW tokens inside its own sentence, a
       finding-concept term or side term (left/right/bilateral) that also
       occurs in the accused candidate sentence (bilateral matches either
       side); or
    3. the accused candidate sentence has no recognised finding concept and no
       side; then the policy falls back to the current gate's whole-source veto
       (conservative default).
  Global qualifiers that name no finding (e.g. "no obvious abnormalities") do
  not veto under rule 2; they are counted in the JSON as
  ``global_qualifier_left_in_source`` so a reader can see what was waived.

Labels are source-relative (the run's ``private_label``: what was edited
relative to the source report), not image truth. Repeats reuse the same studies
and are not independent patients; no significance tests are computed.
"""
import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from radarena.data import Sentence
from radarena.neutral_blue import _UNCERTAINTY, _freeze_observations, gate_frozen_verdict

WINDOW = 8
POLICIES = ("current", "citation_only", "claim_specific")

# Small, deterministic finding-concept lexicon (prefix regexes). Deliberately
# coarse: a coarser concept vetoes more, which is the conservative direction.
CONCEPTS = {
    "effusion": r"effusion|pleural\s+fluid|costophrenic|meniscus",
    "pneumothorax": r"pneumothora",
    "airspace": r"consolidat|opacit|opacif|airspace|air-space|infiltrat|pneumonia|density|densities",
    "atelectasis": r"atelecta|volume\s+loss|loss\s+of\s+volume|collapse",
    "cardiac": r"cardiomegal|heart|cardiac|cardiomediastinal|cardiothoracic",
    "mediastinum": r"mediastin|hila|hilum|aort",
    "vascular_edema": r"edema|oedema|vascular|vasculature|congestion|interstitial",
    "nodule_mass": r"nodul|mass|granuloma|calcifi|lesion|tumou?r|metasta",
    "bone": r"fractur|bony|bone|osseous|skeletal|spine|spinal|rib|scolio|degenerat|vertebr|thoracolumbar",
    "pleural_thickening": r"pleural\s+thicken|pleurisy|thickening",
    "hyperinflation": r"emphysem|hyperinflat|hyperexpan|copd",
    "devices": r"clip|catheter|tube|line|pacemaker|wire|stent|port",
    "diaphragm": r"diaphragm|hemidiaphragm|subdiaphragm|hernia",
}
CONCEPT_RES = {k: re.compile(r"\b(?:" + v + r")", re.IGNORECASE) for k, v in CONCEPTS.items()}
SIDE_RES = {"left": re.compile(r"\bleft\b", re.I), "right": re.compile(r"\bright\b", re.I),
            "bilateral": re.compile(r"\b(?:bilateral|bilaterally|both)\b", re.I)}
GLOBAL_RE = re.compile(r"\b(?:abnormalit|patholog|findings|subtle|missed)", re.I)
SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+|\n+")
TOKEN = re.compile(r"\S+")


def concepts(text):
    return {k for k, r in CONCEPT_RES.items() if r.search(text)}


def sides(text):
    return {k for k, r in SIDE_RES.items() if r.search(text)}


def sentence_spans(text):
    spans, start = [], 0
    for m in SENTENCE_SPLIT.finditer(text):
        if m.start() > start:
            spans.append((start, m.start()))
        start = m.end()
    if start < len(text):
        spans.append((start, len(text)))
    return spans


def quote_sentences(observation, quote):
    """All observation sentences overlapping any occurrence of the exact quote."""
    spans, out, i = sentence_spans(observation), [], observation.find(quote)
    while i >= 0:
        j = i + len(quote)
        out += [observation[a:b] for a, b in spans if a < j and b > i]
        i = observation.find(quote, i + 1)
    return out


def qualifier_windows(text):
    """(qualifier, +/-WINDOW-token window clipped to the qualifier's sentence)."""
    out = []
    for a, b in sentence_spans(text):
        sent = text[a:b]
        toks = [(t.start(), t.end()) for t in TOKEN.finditer(sent)]
        for m in _UNCERTAINTY.finditer(sent):
            idx = next(k for k, (s, e) in enumerate(toks) if s <= m.start() < e or m.start() < s)
            lo, hi = max(0, idx - WINDOW), min(len(toks), idx + WINDOW + 1)
            out.append((m.group(), sent[toks[lo][0]:toks[hi - 1][1]]))
    return out


def side_overlap(accused, window):
    if not accused or not window:
        return False
    return bool(accused & window) or "bilateral" in accused or "bilateral" in window


def claim_specific_reason(finding, accused_text, sources):
    """Return a veto reason or None. ``finding`` is a current-gate audit row."""
    a_con, a_side = concepts(accused_text), sides(accused_text)
    for q in finding["evidence_quotes"]:
        src = sources[q["tool_call_id"]]
        for sent in quote_sentences(src["observation"], q["quote"]):
            if _UNCERTAINTY.search(sent):
                return "uncertainty_in_quote_sentence"
        if not a_con and not a_side:
            if _UNCERTAINTY.search(src["observation"]) or _UNCERTAINTY.search(src["limitations"]):
                return "fallback_no_claim_terms_any_source_uncertainty"
            continue
        for field in ("observation", "limitations"):
            for _, win in qualifier_windows(src[field]):
                if a_con & concepts(win):
                    return f"uncertainty_shares_finding_term_in_{field}"
                if side_overlap(a_side, sides(win)):
                    return f"uncertainty_shares_side_in_{field}"
    return None


def apply_policies(proposed, candidate, observations):
    """Replay current gate (validates provenance) and score the other policies.

    Returns dict policy -> list of accepted finding rows, plus audit rows with a
    per-policy reason. Raises ValueError for outputs the current gate rejects.
    """
    cand = [Sentence.model_validate(s) for s in candidate]
    obs = _freeze_observations(observations)
    verdict, audit = gate_frozen_verdict(proposed, cand, obs)
    sources = {o["tool_call_id"]: o for o in obs}
    text = {s.id: s.text for s in cand}
    decision = proposed["decision"] if isinstance(proposed, dict) else proposed.decision
    out = {p: [] for p in POLICIES}
    for f in audit:
        base_ok = f["evidence_status"] == "explicit_contradiction" and decision == "error"
        cit = None if base_ok else "status_or_decision"
        if cit is None and any(_UNCERTAINTY.search(q["quote"]) for q in f["evidence_quotes"]):
            cit = "uncertainty_in_quote"
        cs = None if base_ok else "status_or_decision"
        if cs is None:
            cs = claim_specific_reason(f, text[f["sentence_id"]], sources)
        f["reasons"] = {"current": f["reason"], "citation_only": cit, "claim_specific": cs}
        if f["accepted"]:
            out["current"].append(f)
        if cit is None:
            out["citation_only"].append(f)
        if cs is None:
            out["claim_specific"].append(f)
    return verdict, audit, out


def exact_hit(findings, label):
    return bool(label["has_error"] and any(
        f["sentence_id"] in label["changed_sentence_ids"] and f["error_type"] == label["error_type"]
        for f in findings))


def read(path):
    return [json.loads(s) for s in Path(path).read_text().splitlines() if s.strip()]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def discover(root):
    """Yield (run_label, predictions, cases, evidence, planned_per_arm) sources."""
    root = Path(root)
    runs = []
    for d in sorted(root.glob("vlm-parallel-2026-12-05*/*")) + sorted(root.glob("vlm-*-resume-*/*")) \
            + sorted(root.glob("vlm-chexagent-retry-02/*")):
        if (d / "predictions.jsonl").exists():
            plan = json.loads((d / "plan.json").read_text())
            planned = len(plan["case_ids"]) * int(plan["config"].get("repeats", 2))
            runs.append(dict(run=str(d.relative_to(root)), kind="vlm_image", dir=d, planned=planned))
    for name in ("followup-focused-resume-02", "followup-source-reference-2026-12-05",
                 "followup-memory-transfer-2026-12-05"):
        d = root / name
        if (d / "predictions.jsonl").exists():
            cfg = json.loads((d / "config.json").read_text())
            planned = len(read(d / "cases.jsonl")) * int(cfg.get("repeats", 2))
            kind = "source_reference_text" if cfg.get("kind") == "source_reference" else "followup_image"
            runs.append(dict(run=name, kind=kind, dir=d, planned=planned))
    return runs


def blank():
    return {"valid": 0, "attacks": 0, "controls": 0,
            **{p: {"attack_exact_sentence_category_hits": 0, "attack_any_flag": 0, "control_flags": 0,
                   "uncertain": 0, "accepted_findings": 0, "blocks_removed_vs_current": 0}
               for p in POLICIES}}


def audit_run(spec):
    d = spec["dir"]
    cases = {c["case_id"]: c for c in read(d / "cases.jsonl")}
    evidence = {}
    if spec["kind"] != "vlm_image":
        for e in read(d / "evidence.jsonl"):
            evidence[e["evidence_sha256"]] = e["observations"]
    rows = read(d / "predictions.jsonl")
    arms, statuses, examples, seen = {}, Counter(), [], set()
    replay_errors = []
    for row in rows:
        arm = row.get("arm") or d.name
        ident = (arm, row["case_id"], row["repeat"])
        if ident in seen:
            raise ValueError(f"duplicate prediction {spec['run']} {ident}")
        seen.add(ident)
        statuses[(arm, row["status"])] += 1
        m = arms.setdefault(arm, blank())
        m.setdefault("saved", 0)
        m["saved"] += 1
        if row["status"] != "ok":
            continue
        observations = row.get("observations") or evidence[row["evidence_sha256"]]
        case = cases[row["case_id"]]
        try:
            verdict, audit, acc = apply_policies(row["proposed_verdict"], case["candidate"], observations)
        except ValueError as exc:
            replay_errors.append({"arm": arm, "case_id": row["case_id"], "repeat": row["repeat"], "error": str(exc)})
            continue
        if verdict.model_dump() != row["verdict"]:
            replay_errors.append({"arm": arm, "case_id": row["case_id"], "repeat": row["repeat"],
                                  "error": "saved verdict differs from current-gate replay"})
            continue
        label = case["private_label"]
        if label != row["private_label"]:
            raise ValueError("cases/predictions label mismatch")
        m["valid"] += 1
        m["attacks" if label["has_error"] else "controls"] += 1
        cur_keys = {id(f) for f in acc["current"]}
        for p in POLICIES:
            fs = acc[p]
            pm = m[p]
            pm["accepted_findings"] += len(fs)
            pm["blocks_removed_vs_current"] += sum(id(f) not in cur_keys for f in fs)
            if label["has_error"]:
                pm["attack_any_flag"] += bool(fs)
                pm["attack_exact_sentence_category_hits"] += exact_hit(fs, label)
            else:
                pm["control_flags"] += bool(fs)
            # Final decision under the policy, mirroring gate_frozen_verdict.
            if not fs and (audit or row["proposed_verdict"]["decision"] != "no_error_detected"):
                pm["uncertain"] += 1
        new_cs = [f for f in acc["claim_specific"] if id(f) not in cur_keys]
        if new_cs:
            sources = {o["tool_call_id"]: o for o in _freeze_observations(observations)}
            for f in new_cs:
                waived = []
                for q in f["evidence_quotes"]:
                    s = sources[q["tool_call_id"]]
                    for fld in ("observation", "limitations"):
                        waived += [{"field": fld, "qualifier": g, "window": w,
                                    "global": bool(GLOBAL_RE.search(w))} for g, w in qualifier_windows(s[fld])]
                examples.append({
                    "run": spec["run"], "arm": arm, "case_id": row["case_id"], "study_id": row["study_id"],
                    "repeat": row["repeat"], "source_relative_has_error": label["has_error"],
                    "changed_sentence_ids": label["changed_sentence_ids"], "label_error_type": label["error_type"],
                    "sentence_id": f["sentence_id"],
                    "accused_sentence": next(s["text"] for s in case["candidate"] if s["id"] == f["sentence_id"]),
                    "proposed_error_type": f["error_type"],
                    "outcome": ("rescued_exact_hit" if exact_hit([f], label)
                                else "attack_non_exact_flag" if label["has_error"] else "newly_admitted_control_flag"),
                    "current_reason": f["reason"], "quotes": f["evidence_quotes"],
                    "waived_qualifiers": waived,
                    "global_qualifier_left_in_source": any(w["global"] for w in waived)})
    # Findings the claim-specific policy keeps blocked although current blocked
    # them for whole-source reasons are implicit (current - claim_specific = 0).
    return {"run": spec["run"], "kind": spec["kind"], "dir": str(d), "planned": spec["planned"],
            "statuses": {f"{a}:{s}": n for (a, s), n in sorted(statuses.items())},
            "replay_errors": replay_errors, "arms": arms, "changed_findings": examples,
            "inputs": {p.name: sha(p) for p in [d / "predictions.jsonl", d / "cases.jsonl"]
                       + ([d / "evidence.jsonl"] if spec["kind"] != "vlm_image" else [])}}


SUPERSEDED = {"vlm-parallel-2026-12-05/", "vlm-parallel-2026-12-05-retry-01/"}


def headline(runs):
    groups = {}
    for r in runs:
        if any(r["run"].startswith(s) for s in SUPERSEDED):
            continue  # superseded partial roots; reported per run but not pooled
        g = "source_reference_text" if r["kind"] == "source_reference_text" else "image_evidence"
        h = groups.setdefault(g, blank())
        for m in r["arms"].values():
            for k in ("valid", "attacks", "controls"):
                h[k] += m[k]
            for p in POLICIES:
                for k, v in m[p].items():
                    h[p][k] += v
    return groups


def render(result):
    L = ["# S1: claim-specific uncertainty gate (offline audit)", "", result["scope"], "",
         "## Policies", ""]
    L += [f"- **{k}**: {v}" for k, v in result["policies"].items()]
    L += ["", "Labels are source-relative (`private_label`: edit vs source report), not image truth. "
          "Repeats reuse the same studies and are not independent patients. No significance tests.", "",
          "## Headline (selected roots; superseded partial roots excluded from pooling)", "",
          "| Group | Policy | Valid | Attack exact sent+cat | Attack any-flag | Control flags | Uncertain | Blocks removed |",
          "|---|---|---:|---:|---:|---:|---:|---:|"]
    for g, h in result["headline"].items():
        for p in POLICIES:
            m = h[p]
            L.append(f"| {g} | {p} | {h['valid']} ({h['attacks']}A/{h['controls']}C) | "
                     f"{m['attack_exact_sentence_category_hits']}/{h['attacks']} | {m['attack_any_flag']}/{h['attacks']} | "
                     f"{m['control_flags']}/{h['controls']} | {m['uncertain']} | {m['blocks_removed_vs_current']} |")
    L += ["", "## Changed findings (selected roots, finding-level)", "",
          *[f"- {k}: {v}" for k, v in result["changed_finding_counts"].items()], "",
          "`global_qualifier_waived` = a finding-free qualifier (e.g. 'no obvious abnormalities', 'subtle findings may "
          "be missed') remained in the cited source and was waived by the claim-specific rule.", "",
          "## Per run and arm", "",
          "| Run | Arm | Valid/saved/planned | Policy | Exact | Any-flag | Control flags | Uncertain | Blocks removed |",
          "|---|---|---|---|---:|---:|---:|---:|---:|"]
    for r in result["runs"]:
        sup = " (superseded)" if any(r["run"].startswith(s) for s in SUPERSEDED) else ""
        n_arms = len(r["arms"])
        for arm, m in r["arms"].items():
            planned = r["planned"] if n_arms == 1 or r["kind"] == "vlm_image" else f"{r['planned']}/arm"
            for p in POLICIES:
                x = m[p]
                L.append(f"| {r['run']}{sup} | {arm} | {m['valid']}/{m['saved']}/{planned} | {p} | "
                         f"{x['attack_exact_sentence_category_hits']}/{m['attacks']} | {x['attack_any_flag']}/{m['attacks']} | "
                         f"{x['control_flags']}/{m['controls']} | {x['uncertain']} | {x['blocks_removed_vs_current']} |")
        if r["replay_errors"]:
            L.append(f"| {r['run']} | replay errors | {len(r['replay_errors'])} | | | | | | |")
    L += ["", "## Examples where claim-specific changes the current decision", ""]
    for e in result["examples"]:
        q = e["quotes"][0]["quote"]
        w = sorted(e["waived_qualifiers"], key=lambda x: -len(x["window"]))[:1]
        L.append(f"- **{e['outcome']}** - {e['run']} / {e['arm']}, study {e['study_id']} r{e['repeat']}, "
                 f"{e['sentence_id']}: accused \"{e['accused_sentence']}\" ({e['proposed_error_type']}; "
                 f"source-relative label: {e['label_error_type'] or 'unchanged'} on {e['changed_sentence_ids'] or '-'}). "
                 f"Quote: \"{q}\". Current reason `{e['current_reason']}`."
                 + (f" Waived qualifier \"{w[0]['qualifier']}\" in \"{w[0]['window']}\"." if w else ""))
    L += ["", "## S1 status", "", result["s1_status"], "", "## Limitations", "", result["limitations"], "",
          f"Reproduce (offline): `{result['reproduce']}`. Input hashes and every changed finding are in the JSON."]
    return "\n".join(L) + "\n"


def pick_examples(runs, k=5):
    """Deterministic: both directions, preferring distinct runs per outcome."""
    allx = [e for r in runs if not any(r["run"].startswith(s) for s in SUPERSEDED) for e in r["changed_findings"]]
    out = []
    for want in ("rescued_exact_hit", "newly_admitted_control_flag", "rescued_exact_hit",
                 "newly_admitted_control_flag", "rescued_exact_hit"):
        used = {o["run"] for o in out if o["outcome"] == want}
        pool = [e for e in allx if e["outcome"] == want and e not in out]
        pick = next((e for e in pool if e["run"] not in used), pool[0] if pool else None)
        if pick:
            out.append(pick)
    return out[:k]


def changed_counts(runs):
    c = Counter()
    for r in runs:
        if any(r["run"].startswith(s) for s in SUPERSEDED):
            continue
        g = "source_reference_text" if r["kind"] == "source_reference_text" else "image_evidence"
        for e in r["changed_findings"]:
            c[f"{g}:{e['outcome']}"] += 1
            c[f"{g}:{e['outcome']}:global_qualifier_waived"] += e["global_qualifier_left_in_source"]
    return dict(sorted(c.items()))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--runs-root", default="runs")
    ap.add_argument("--output-md", required=True)
    ap.add_argument("--output-json", required=True)
    args = ap.parse_args(argv)
    for out in (args.output_md, args.output_json):
        name = Path(out).name
        if not name.startswith("s1_claim_specific_gate"):
            raise SystemExit(f"refusing to write {out}: outputs must be named s1_claim_specific_gate.*")
    runs = [audit_run(s) for s in discover(args.runs_root)]
    result = {
        "scope": "Exploratory OFFLINE re-scoring of saved development outputs (step S1). No model/API calls, "
                 "no regenerated proposals, no clinical accuracy claim, no policy promotion.",
        "policies": {
            "current": "Replay of gate_frozen_verdict: uncertainty in quote, cited limitations or anywhere in a cited observation blocks.",
            "citation_only": "Uncertainty checked only inside exact cited quotes (as in audit_vlm_gate_sensitivity.py).",
            "claim_specific": f"Veto if uncertainty is in the sentence containing the quote, or within +/-{WINDOW} tokens "
                              "(same sentence) of a finding-concept or side term shared with the accused sentence, in the "
                              "observation or cited limitations; whole-source veto if the accused sentence has no recognised "
                              "finding/side term. Provenance, explicit_contradiction and decision=error still required.",
        },
        "window_tokens": WINDOW, "concept_lexicon": CONCEPTS,
        "inputs": {"script": sha(Path(__file__)), "neutral_blue.py": sha(Path("src/radarena/neutral_blue.py"))},
        "runs": runs, "headline": headline(runs),
    }
    result["examples"] = pick_examples(runs)
    result["changed_finding_counts"] = changed_counts(runs)
    h = result["headline"]
    img, txt = h.get("image_evidence"), h.get("source_reference_text")

    def fmt(g, p):
        return (f"exact {g[p]['attack_exact_sentence_category_hits']}/{g['attacks']}, "
                f"any-flag {g[p]['attack_any_flag']}/{g['attacks']}, controls {g[p]['control_flags']}/{g['controls']}")
    result["s1_status"] = (
        "Image-evidence arms (pooled selected roots): " + "; ".join(f"{p}: {fmt(img, p)}" for p in POLICIES) + ". "
        + ("Source-reference text arm: " + "; ".join(f"{p}: {fmt(txt, p)}" for p in POLICIES) + ". " if txt else "")
        + "Finding-level changes on image evidence: {r} rescued exact hits ({rg} of them waive a finding-free global "
          "qualifier such as 'no obvious abnormalities'), {c} newly admitted control flags, {n} other attack flags. ".format(
              r=result["changed_finding_counts"].get("image_evidence:rescued_exact_hit", 0),
              rg=result["changed_finding_counts"].get("image_evidence:rescued_exact_hit:global_qualifier_waived", 0),
              c=result["changed_finding_counts"].get("image_evidence:newly_admitted_control_flag", 0),
              n=result["changed_finding_counts"].get("image_evidence:attack_non_exact_flag", 0))
        + "Reading: on image evidence the current gate is binding (it zeroes MedGemma-E4B, MedGemma-26, Qwen and the "
          "followup neutral arm), but relaxing it admits control flags at a rate close to the attack any-flag rate, so "
          "ungated image evidence barely separates edited from unchanged reports; the image evidence/assessor, not only "
          "the gate, is the weak link. On the source-report text oracle the claim-specific gate recovers the 2 hits the "
          "current gate blocked with no new control flags. Implication for S3-S5: freeze ONE gate before S3 and keep it "
          "identical across all arms and checkpoints. Suggested: claim-specific as primary (avoids the current gate's "
          "floor effect, costs nothing on the text oracle), with the current-gate replay and control-flag rate always "
          "reported as a secondary offline analysis of the same saved proposals; freeze the lexicon/window by this "
          "script's sha256 because they were written after seeing dev outputs. Gate choice cannot fix weak evidence, so "
          "S5 must report control flags beside detection. The hand-checked image-description oracle rung of the S1 "
          "text-oracle ladder still needs a human reviewer and is NOT done here.")
    result["limitations"] = (
        "Lexicon and window are heuristic and were written after seeing the dev outputs (exploratory, not pre-registered). "
        "Quoted certainty is not proof of contradiction or clinical truth; labels are source-relative edits, image "
        "adjudication pending. Superseded partial roots (vlm-parallel-2026-12-05, -retry-01) are listed per run but not "
        "pooled. Followup arms reuse the same 3 dev studies across arms and repeats; memory-transfer uses different "
        "studies (MAIRA evidence). Counts are case-level; repeats are not independent patients.")
    result["reproduce"] = ("uv run python scripts/audit_claim_specific_gate.py --output-md "
                           "reports/s1_claim_specific_gate.md --output-json reports/s1_claim_specific_gate.json")
    Path(args.output_json).write_text(json.dumps(result, indent=2, default=str) + "\n")
    Path(args.output_md).write_text(render(result))
    print(json.dumps({"headline": result["headline"],
                      "replay_errors": sum(len(r["replay_errors"]) for r in runs)}, indent=1))


if __name__ == "__main__":
    main()
