"""R2 comparator: report-blind CXR checklist vs candidate report, in code (no model calls).

Pieces (all pure functions, unit-tested in tests/test_checklist_compare.py):

* ``CHECKLIST_ITEMS`` / ``read_schema()``: the fixed per-view checklist the VLM fills
  WITHOUT ever seeing report text.
* ``parse_read()``: validate/normalise one per-view JSON read.
* ``study_answer()``: collapse a study's per-view reads into one answer per item
  (frontal view is primary; lateral only checks consistency).
* ``counterfactual()``: the frozen image-evidence rule (true study vs decoy study).
* ``extract_claims()``: lexicon parser, candidate sentence -> (item, polarity, side,
  severity) claims (NegEx-style negation scope, hedges, segment-local side/severity).
* ``compare()``: claims x evidence-passing checklist answers -> verdict in the
  scripts/analyze_heldout_eval.py format (decision + sentence-level findings).

See COUNTERFACTUAL_RULE / COMPARE_RULES for the frozen, human-readable definitions
that are copied into the run config.
"""
import re

CHECKLIST_ITEMS = ["pneumothorax", "pleural_effusion", "consolidation_opacity", "atelectasis",
                   "pulmonary_edema", "cardiomegaly", "pleural_thickening", "nodule_mass", "fracture",
                   "support_devices"]
STATUSES = ("present", "absent", "indeterminate")
SIDES = ("left", "right", "bilateral", "NA")
SEVERITIES = ("mild", "moderate", "large", "NA")
VIEWS = ("PA", "AP", "lateral", "other")
FRONTAL = ("PA", "AP")
SEV_RANK = {"mild": 1, "moderate": 2, "large": 3}

# Words the analyzer's omission matcher (audit_claim_specific_gate.concepts) maps to the
# same concept as the item; used verbatim in omission-finding evidence text.
ITEM_PHRASE = {
    "pneumothorax": "pneumothorax",
    "pleural_effusion": "pleural effusion",
    "consolidation_opacity": "consolidation / airspace opacity",
    "atelectasis": "atelectasis",
    "pulmonary_edema": "pulmonary edema",
    "cardiomegaly": "cardiomegaly",
    "pleural_thickening": "pleural thickening",
    "nodule_mass": "nodule / mass",
    "fracture": "fracture",
    "support_devices": "support devices (catheter / tube / clips)",
}


def read_schema():
    """JSON schema for one per-view checklist read (OpenRouter structured output, strict)."""
    item = {"type": "object", "additionalProperties": False,
            "required": ["status", "side", "severity", "why"],
            "properties": {"status": {"type": "string", "enum": list(STATUSES)},
                           "side": {"type": "string", "enum": list(SIDES)},
                           "severity": {"type": "string", "enum": list(SEVERITIES)},
                           "why": {"type": "string"}}}
    return {"type": "object", "additionalProperties": False, "required": ["view"] + CHECKLIST_ITEMS,
            "properties": {"view": {"type": "string", "enum": list(VIEWS)},
                           **{k: item for k in CHECKLIST_ITEMS}}}


def parse_read(obj):
    """Validate one read; returns normalised dict or raises ValueError."""
    if not isinstance(obj, dict):
        raise ValueError("read is not an object")
    view = obj.get("view")
    if view not in VIEWS:
        raise ValueError(f"bad view {view!r}")
    out = {"view": view, "items": {}}
    for k in CHECKLIST_ITEMS:
        it = obj.get(k)
        if not isinstance(it, dict):
            raise ValueError(f"missing item {k}")
        st, sd, sv = it.get("status"), it.get("side"), it.get("severity")
        if st not in STATUSES or sd not in SIDES or sv not in SEVERITIES:
            raise ValueError(f"bad enum in {k}: {st!r} {sd!r} {sv!r}")
        if st != "present":
            sd, sv = "NA", "NA"
        out["items"][k] = {"status": st, "side": sd, "severity": sv, "why": str(it.get("why", ""))[:200]}
    return out


# ----------------------------------------------------------------- study-level answer

def frontal_index(reads):
    """Primary view: first read the model itself typed PA/AP; else view 0."""
    for i, r in enumerate(reads):
        if r["view"] in FRONTAL:
            return i
    return 0


def study_answer(reads):
    """reads: list of parse_read() dicts (one per view, in view order).

    Per item: status/side/severity from the primary (frontal) view; ``view_consistent``
    = there is a second view and its status equals the primary's definite status
    (side is NOT required to match on the second view: lateral views cannot lateralise).
    """
    if not reads:
        return {}
    p = frontal_index(reads)
    others = [r for i, r in enumerate(reads) if i != p]
    out = {}
    for k in CHECKLIST_ITEMS:
        a = reads[p]["items"][k]
        cons = bool(others) and a["status"] != "indeterminate" and all(
            o["items"][k]["status"] == a["status"] for o in others)
        out[k] = {"status": a["status"], "side": a["side"], "severity": a["severity"],
                  "view_consistent": cons, "n_views": len(reads), "why": a["why"]}
    return out


# ----------------------------------------------------------------- counterfactual rule

COUNTERFACTUAL_RULE = (
    "Frozen before any test read (R2). For each study and checklist item, the TRUE answer is "
    "study_answer() over the study's own views (<=2) and the DECOY answer is study_answer() over the "
    "decoy views (the first k views of the deterministic partner test study from S1c, k = own view count; "
    "dev/train studies use the same partner rule over the dev+train controls). Because the read is "
    "report-blind, a decoy read is literally the read of the partner's image; reads are cached by "
    "(model, image sha256). An item answer counts as IMAGE EVIDENCE iff its true status is definite "
    "(present/absent, not indeterminate) AND [ (A) differs_from_decoy: true status != decoy status, or "
    "both present with sides that differ where neither side is NA; OR (B) view_consistent: the study has "
    "a second view whose status equals the primary view's status ]. Primary = A or B. Pre-declared "
    "sensitivity variants (offline, same reads): strict = A only; none = every definite answer counts. "
    "Image-dependence rate = share of definite true answers satisfying A (and, separately, A or B).")


def counterfactual(true_ans, decoy_ans, rule="primary"):
    """Annotate true_ans items with differs_from_decoy and evidence (bool) under ``rule``."""
    out = {}
    for k, a in true_ans.items():
        d = decoy_ans.get(k) if decoy_ans else None
        definite = a["status"] in ("present", "absent")
        differs = False
        if d is not None and definite:
            differs = a["status"] != d["status"] or (
                a["status"] == "present" and d["status"] == "present" and "NA" not in (a["side"], d["side"])
                and a["side"] != d["side"])
        if rule == "primary":
            ev = definite and (differs or a["view_consistent"])
        elif rule == "strict":
            ev = definite and differs
        elif rule == "none":
            ev = definite
        else:
            raise ValueError(rule)
        out[k] = dict(a, differs_from_decoy=differs, decoy_status=None if d is None else d["status"],
                      decoy_side=None if d is None else d["side"], evidence=ev)
    return out


# ----------------------------------------------------------------- claim extraction

ITEM_RES = {
    "pneumothorax": r"pneumothora\w*",
    "pleural_effusion": r"effusions?|pleural\s+fluid|costophrenic\s+(?:angle|sulc)\w*\s+blunt\w*|blunt\w*\s+(?:of\s+)?(?:the\s+|both\s+)?(?:\w+\s+){0,2}costophrenic|meniscus",
    "consolidation_opacity": r"consolidat\w*|(?<!interstitial )opacit\w*|opacif\w*|air\s*-?\s*space\s+(?:disease|opacit\w*)|airspace\w*|infiltrat\w*|pneumonia",
    "atelectasis": r"atelecta\w*|volume\s+loss|collapse\w*",
    "pulmonary_edema": r"edema|oedema|vascular\s+congestion|congestive|interstitial\s+edema",
    "cardiomegaly": r"cardiomegal\w*|(?:heart|cardiac)\s+(?:size|silhouette|contour)s?|heart\s+is|cardiomediastinal\s+(?:silhouette|contour)s?|cardiothoracic|enlarged\s+(?:heart|cardiac)|normal\s+heart|heart\s+(?:is\s+)?(?:normal|enlarged)",
    "pleural_thickening": r"pleural\s+thickening|pleural\s+scar\w*|apical\s+(?:pleural\s+)?(?:cap|capping|thickening)|pleural[-\s]parenchymal\s+scar\w*",
    "nodule_mass": r"nodul\w*|mass(?:es)?|granulomas?|lesions?|tumou?rs?",
    "fracture": r"fractur\w*|(?:rib|bony|osseous)\s+deformit\w*|posttraumatic\s+deformit\w*|(?:acute\s+)?(?:bone|bony|osseous)\s+abnormalit\w*",
    "support_devices": r"catheters?|tubes?|pacemakers?|picc|port-?a-?cath|central\s+(?:venous\s+)?line|sternotomy|wires?|clips?|stents?|leads?|hardware|devices?",
}
ITEM_COMPILED = {k: re.compile(r"\b(?:" + v + r")", re.I) for k, v in ITEM_RES.items()}
NEG_PRE = re.compile(r"\b(?:no|not|without|negative\s+for|absent|free\s+of|resolution\s+of|clear\s+of|removal\s+of)\b", re.I)
NEG_POST = re.compile(r"\b(?:resolved|removed|no\s+longer|cleared|has\s+resolved|not\s+seen|not\s+identified|absent)\b", re.I)
TERMINATOR = re.compile(r"\b(?:but|however|although|though|except|aside|which|otherwise)\b|;", re.I)
HEDGE = re.compile(r"\b(?:may|might|could|possibl[ey]|probabl[ey]|likely|suspicious|suspected|suggest\w*|question\w*|"
                   r"cannot\s+be\s+(?:excluded|ruled\s+out)|exclude\w*|rule\s+out|evaluat\w*|versus|vs|or|equivocal|concern(?:ing)?\s+for)\b", re.I)
NORMAL = re.compile(r"\b(?:normal|unremarkable|within\s+normal\s+limits|not\s+enlarged|upper\s+limits?\s+of\s+normal)\b", re.I)
ENLARGED = re.compile(r"\b(?:enlarg\w*|cardiomegal\w*|increased|prominent|mildly\s+large|large)\b", re.I)
CLEAR_LUNGS = re.compile(r"\blungs?\s+(?:are|is|remain|appear)?\s*(?:otherwise\s+)?clear\b|\bclear\s+lungs?\b", re.I)
SIDE_WORDS = [("bilateral", re.compile(r"\b(?:bilateral\w*|bibasilar|bibasal|both|biapical)\b", re.I)),
              ("left", re.compile(r"\bleft\b", re.I)),
              ("right", re.compile(r"\bright\b", re.I))]
SEV_WORDS = [("mild", re.compile(r"\b(?:mild\w*|minimal\w*|small|trace|tiny|slight\w*|subtle|minor)\b", re.I)),
             ("moderate", re.compile(r"\bmoderate\w*\b", re.I)),
             ("large", re.compile(r"\b(?:large|severe\w*|marked\w*|extensive|massive|dense)\b", re.I))]
SEGMENT = re.compile(r",|;|\band\b|\bwith\b", re.I)
SECTION = re.compile(r"^\s*(?:FINDINGS|IMPRESSION)\s*:\s*", re.I)


def _segments(text):
    spans, start = [], 0
    for m in SEGMENT.finditer(text):
        spans.append((start, m.start()))
        start = m.end()
    spans.append((start, len(text)))
    return spans


def _side(seg_text, sentence_text):
    found = [s for s, r in SIDE_WORDS if r.search(seg_text)]
    if not found:
        allsides = [s for s, r in SIDE_WORDS if r.search(sentence_text)]
        found = allsides if len(allsides) == 1 else []
    if "bilateral" in found or ("left" in found and "right" in found):
        return "bilateral"
    return found[0] if found else "NA"


def _severity(seg_text):
    found = [s for s, r in SEV_WORDS if r.search(seg_text)]
    return found[0] if len(found) == 1 else "NA"


def _clause(text, pos):
    """Text of the terminator-delimited clause containing ``pos``."""
    start, end = 0, len(text)
    for t in TERMINATOR.finditer(text):
        if t.end() <= pos:
            start = t.end()
        elif t.start() >= pos:
            end = t.start()
            break
    return text[start:end]


def _negated(text, pos, end):
    """NegEx-lite: pre-negation cue earlier in the sentence with no terminator between, or a
    post cue after the mention within its clause."""
    before = text[:pos]
    cues = list(NEG_PRE.finditer(before))
    if cues:
        last = cues[-1]
        if not TERMINATOR.search(before[last.end():]):
            return True
    after = text[end:]
    t = TERMINATOR.search(after)
    clause_after = after[:t.start()] if t else after
    return bool(NEG_POST.search(clause_after[:60]))


def extract_claims(sentence_text):
    """-> list of {item, polarity (positive|negated|hedged|mention), side, severity, span}.

    ``mention`` = the item is named but the sentence asserts neither presence nor absence
    (e.g. "Stable cardiomediastinal silhouette"); mentions count for omission coverage only.
    """
    text = SECTION.sub("", sentence_text or "")
    claims, seen = [], set()
    segs = _segments(text)
    for item, rx in ITEM_COMPILED.items():
        matches = sorted(rx.finditer(text), key=lambda m: item == "cardiomegaly" and "cardiomegal" not in m.group().lower())
        for m in matches:
            if item in seen:
                break
            seg = next(((a, b) for a, b in segs if a <= m.start() < b), (0, len(text)))
            seg_text = text[seg[0]:seg[1]]
            neg = _negated(text, m.start(), m.end())
            if item == "cardiomegaly":
                clause = _clause(text, m.start())
                if neg or (NORMAL.search(clause) and not re.search(r"cardiomegal|enlarg", clause, re.I)):
                    pol = "negated"
                elif ENLARGED.search(clause):
                    pol = "positive"
                else:
                    pol = "mention"
            elif item == "fracture" and re.search(r"abnormalit", m.group(), re.I):
                pol = "negated" if neg else "mention"  # "bone abnormality" without "no" is not a fracture claim
            else:
                pol = "negated" if neg else ("hedged" if HEDGE.search(_clause(text, m.start())) else "positive")
            claims.append({"item": item, "polarity": pol,
                           "side": _side(seg_text, text) if pol != "negated" else "NA",
                           "severity": _severity(seg_text) if pol != "negated" else "NA",
                           "span": m.group()})
            seen.add(item)
    if CLEAR_LUNGS.search(text) and "consolidation_opacity" not in seen:
        claims.append({"item": "consolidation_opacity", "polarity": "negated", "side": "NA", "severity": "NA",
                       "span": CLEAR_LUNGS.search(text).group()})
    return claims


# ----------------------------------------------------------------- comparison

COMPARE_RULES = (
    "Frozen with the prompt (R2). Only checklist answers with evidence=True (COUNTERFACTUAL_RULE) and "
    "items not in excluded_items are used. Per candidate sentence claim: "
    "(1) presence_absence: positive (unhedged) claim vs checklist absent (items in absent_vs_positive_items_excluded "
    "skipped; claims graded mild skipped if absent_vs_positive_skip_mild); negated claim vs checklist present (items in present_vs_negated_items_excluded skipped). "
    "(2) laterality: positive or hedged claim with side left/right vs checklist present with the opposite "
    "unilateral side (bilateral/NA never contradict). "
    "(3) severity: positive claim mild vs checklist large, or claim large vs checklist mild (moderate never "
    "contradicts). "
    "(4) omission: checklist present with evidence AND (if omission_requires_view_consistent) view_consistent, "
    "AND severity rank >= omission_min_severity, AND item not in omission_items_excluded, AND no sentence names the item (any polarity incl. mention) "
    "-> report-level omission finding. Decision = error iff >=1 finding, else no_error_detected.")
DEFAULT_PARAMS = {"excluded_items": [], "omission_requires_view_consistent": True, "omission_min_severity": "mild",
                  "omission_items_excluded": [], "flag_presence": True, "flag_laterality": True, "flag_severity": True,
                  "absent_vs_positive_items_excluded": [], "present_vs_negated_items_excluded": [],
                  "absent_vs_positive_skip_mild": False}


def _finding(sid, etype, item, claim, ans):
    ev = (f"Report-blind checklist: {ITEM_PHRASE[item]} {ans['status']}"
          + (f", side {ans['side']}" if ans["side"] != "NA" else "")
          + (f", severity {ans['severity']}" if ans["severity"] != "NA" else "")
          + f"; report claims {claim['polarity']}"
          + (f" {claim['side']}" if claim["side"] != "NA" else "")
          + (f" {claim['severity']}" if claim["severity"] != "NA" else "") + ".")
    return {"sentence_id": sid, "error_type": etype, "item": item, "evidence": ev, "evidence_quotes": [],
            "claim": claim, "checklist": {k: ans.get(k) for k in ("status", "side", "severity", "view_consistent",
                                                                  "differs_from_decoy")}}


def compare(candidate, checklist, params=None):
    """candidate: [{id, text}]; checklist: counterfactual() output. -> verdict dict."""
    P = dict(DEFAULT_PARAMS, **(params or {}))
    usable = {k: a for k, a in checklist.items() if a.get("evidence") and k not in P["excluded_items"]}
    findings, mentioned = [], set()
    for s in candidate:
        for c in extract_claims(s["text"]):
            mentioned.add(c["item"])
            a = usable.get(c["item"])
            if a is None or c["polarity"] == "mention":
                continue
            if (P["flag_presence"] and c["polarity"] == "positive" and a["status"] == "absent"
                    and c["item"] not in P["absent_vs_positive_items_excluded"]
                    and not (P["absent_vs_positive_skip_mild"] and c["severity"] == "mild")):
                findings.append(_finding(s["id"], "presence_absence", c["item"], c, a))
            elif (P["flag_presence"] and c["polarity"] == "negated" and a["status"] == "present"
                    and c["item"] not in P["present_vs_negated_items_excluded"]):
                findings.append(_finding(s["id"], "presence_absence", c["item"], c, a))
            elif a["status"] == "present" and c["polarity"] in ("positive", "hedged"):
                if (P["flag_laterality"] and c["side"] in ("left", "right") and a["side"] in ("left", "right")
                        and c["side"] != a["side"]):
                    findings.append(_finding(s["id"], "laterality", c["item"], c, a))
                elif (P["flag_severity"] and c["polarity"] == "positive" and {c["severity"], a["severity"]} == {"mild", "large"}):
                    findings.append(_finding(s["id"], "severity", c["item"], c, a))
    min_sev = SEV_RANK.get(P["omission_min_severity"], 1)
    for k, a in usable.items():
        if (a["status"] == "present" and k not in mentioned and k not in P["omission_items_excluded"]
                and (a["view_consistent"] or not P["omission_requires_view_consistent"])
                and SEV_RANK.get(a["severity"], 1) >= min_sev):
            claim = {"item": k, "polarity": "absent_from_report", "side": "NA", "severity": "NA", "span": ""}
            findings.append(_finding("report_level", "omission", k, claim, a))
    return {"decision": "error" if findings else "no_error_detected", "findings": findings,
            "limitations": "Report-blind checklist compared in code; only counterfactual-passing items used."}
