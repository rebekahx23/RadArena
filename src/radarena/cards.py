"""Chest X-ray knowledge cards (knowledge/cxr_cards_v1.json).

Extends :class:`radarena.knowledge.KnowledgePack` (same pack/source/card schema plus
structured clinical fields) with two things the plain pack lacks:

* bounded keyword retrieval of cards by the findings named in a claim, and
* a deterministic anatomical-impossibility check (right lingula, left middle lobe,
  left minor fissure, ...) usable as a Red-edit validator or a judge rule.

Pure: no network, no model calls. Cards are paraphrased textbook knowledge drafted by a
language model and have had no clinician review (see docs/final/JUDGE_V2.md).
"""
from __future__ import annotations

import re
from pathlib import Path

from .knowledge import KnowledgePack

DEFAULT_CARDS = Path(__file__).resolve().parents[2] / "knowledge" / "cxr_cards_v1.json"
STRUCTURED_FIELDS = ("definition", "image_signs", "visibility", "thresholds", "severity_grading",
                     "anatomical_constraints", "confusions", "clinical_significance", "page_refs", "triggers")
# Cards always offered when side words appear (laterality traps are the commonest edit).
SIDE_CARDS = ("cxr.laterality_conventions", "cxr.lobar_anatomy")
SIDE_WORDS = re.compile(r"\b(left|right|bilateral|bibasilar|lingula\w*|middle lobe)\b", re.I)


class CardPack(KnowledgePack):
    def __init__(self, path: Path = DEFAULT_CARDS):
        super().__init__(Path(path))
        sources = {s["id"] for s in self.data["sources"]}
        for card in self.data["cards"]:
            missing = [f for f in STRUCTURED_FIELDS if f not in card]
            if missing:
                raise ValueError(f"Card {card['id']} lacks {missing}")
            for ref in card["page_refs"]:
                if ref["source"] not in sources:
                    raise ValueError(f"Card {card['id']} cites unknown source {ref['source']}")
        self.cards = {c["id"]: c for c in self.data["cards"]}
        self.rules = []
        for rule in self.data.get("anatomical_impossibilities", []):
            if rule["card"] not in self.cards or rule["level"] not in {"impossible", "implausible"}:
                raise ValueError(f"Bad impossibility rule {rule.get('id')}")
            self.rules.append({**rule, "regex": re.compile(rule["pattern"], re.I)})

    # ---- retrieval ---------------------------------------------------------------
    def retrieve(self, texts, max_cards=5):
        """Card IDs whose triggers occur in ``texts`` (claim sentences only, never labels).

        Ranked by number of distinct trigger hits; side cards are added when side words
        appear, and the severity card when only grading words matched. Deterministic."""
        text = " ".join(t for t in texts if t).lower()
        scores = {}
        for cid, card in self.cards.items():
            hits = {t for t in card["triggers"] if re.search(r"(?<![a-z])" + re.escape(t.lower()) + r"(?![a-z])", text)}
            if hits:
                scores[cid] = len(hits)
        generic = {"cxr.severity_vocabulary", "cxr.laterality_conventions", "cxr.lobar_anatomy",
                   "cxr.technique_projection"}
        finding = sorted((c for c in scores if c not in generic), key=lambda c: (-scores[c], c))
        chosen = finding[:max(1, max_cards - 2)]
        if SIDE_WORDS.search(text):
            chosen += [c for c in SIDE_CARDS if c not in chosen]
        if "cxr.severity_vocabulary" in scores and len(chosen) < max_cards:
            chosen.append("cxr.severity_vocabulary")
        for c in sorted(scores, key=lambda c: (-scores[c], c)):
            if len(chosen) >= max_cards:
                break
            if c not in chosen:
                chosen.append(c)
        return chosen[:max_cards]

    def render_cards(self, ids, *, detail="compact"):
        """Text block for the given cards. ``compact``: summary + constraints + visibility."""
        lines = [f"Knowledge cards: {self.data['pack_id']} ({self.data['version']}); review: {self.data['review_status']}."]
        for cid in ids:
            c = self.cards[cid]
            refs = "; ".join(f"{r['source']} p.{r.get('pdf', r.get('section', '?'))}" for r in c["page_refs"][:3])
            lines.append(f"[{cid}] {c['title']}: {c['text']}")
            if detail != "compact":
                lines.append(f"  Visibility: {c['visibility']}")
            if c["anatomical_constraints"]:
                lines.append("  Constraints: " + " ".join(c["anatomical_constraints"]))
            lines.append(f"  Sources: {refs}")
        return "\n".join(lines)

    def render(self, role="verifier", ids=None):
        if role not in {"red", "verifier"}:
            raise ValueError("Reference role must be red or verifier")
        ids = list(ids) if ids is not None else list(self.cards)
        return self.render_cards(ids) + f"\nRole instructions: {self.data['role_guidance'][role]}"

    # ---- anatomy validator -------------------------------------------------------
    def anatomical_violations(self, text, levels=("impossible",)):
        """Rules violated by one sentence: [{id, level, card, rule, match}]. Empty if none."""
        out = []
        for rule in self.rules:
            if rule["level"] not in levels:
                continue
            m = rule["regex"].search(text or "")
            if m:
                out.append({"id": rule["id"], "level": rule["level"], "card": rule["card"],
                            "rule": rule["rule"], "match": m.group(0)})
        return out

    def metadata(self):
        meta = super().metadata()
        meta["impossibility_rules"] = [r["id"] for r in self.rules]
        return meta


def anatomical_violations(text, levels=("impossible",), path: Path = DEFAULT_CARDS):
    """Convenience wrapper for validators (e.g. Red v2): rules violated by ``text``."""
    return CardPack(path).anatomical_violations(text, levels)
