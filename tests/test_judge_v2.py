import json

from radarena import judge_v2 as J
from radarena.cards import CardPack, anatomical_violations


def test_card_pack_loads_and_cites_known_sources():
    pack = CardPack()
    assert len(pack.cards) >= 15
    sources = {s["id"] for s in pack.data["sources"]}
    for card in pack.cards.values():
        assert card["page_refs"] and {r["source"] for r in card["page_refs"]} <= sources
        assert len(card["text"]) < 1000
    for s in pack.data["sources"]:
        assert s.get("licence")


def test_retrieval_by_finding_and_side_cards():
    pack = CardPack()
    ids = pack.retrieve(["FINDINGS: Small left pleural effusion.", "FINDINGS: Small right pleural effusion."])
    assert ids[0] == "cxr.pleural_effusion"
    assert "cxr.laterality_conventions" in ids and "cxr.lobar_anatomy" in ids
    assert len(ids) <= 5
    assert pack.retrieve(["Heart size is normal."])[0] == "cxr.cardiomegaly"


def test_anatomical_impossibility_rules():
    bad = ["Mild right lingular platelike atelectasis.", "Opacity in the left middle lobe.",
           "Elevation of the left minor fissure.", "Bilateral right pleural effusion."]
    good = ["Mild left lingular platelike atelectasis.", "Right middle lobe opacity.",
            "Elevation of the minor fissure.", "Bilateral pleural effusions.", "Left lower lobe infiltrate."]
    for t in bad:
        assert anatomical_violations(t), t
    for t in good:
        assert not anatomical_violations(t), t
    pack = CardPack()
    assert pack.anatomical_violations("Right middle lobe opacity obscures the left heart border.",
                                      levels=("implausible",))


ITEM = {"item_id": "x", "kind": "edit", "report": [{"id": "s1", "text": "[disputed]"}],
        "target_sentence_id": "s1", "statements": {"a": "Small left pleural effusion.", "b": "Small right pleural effusion."},
        "roles": {"a": "source", "b": "candidate"}, "image_paths": [], "indication": ""}


def vote(**kw):
    base = {"supported": "1", "meaningful_difference": "yes", "severity": "major", "visible": "yes",
            "anatomically_impossible": [], "confidence": 80, "abstain": False,
            "card_ids": ["cxr.pleural_effusion"], "reason": "r"}
    base.update(kw)
    return json.dumps(base)


def test_parse_vote_requires_valid_citation():
    v = J.parse_vote(vote(), ["cxr.pleural_effusion"])
    assert not v["abstain"] and v["errors"] == []
    v = J.parse_vote(vote(card_ids=[]), ["cxr.pleural_effusion"])
    assert v["abstain"] and "no citation" in v["errors"]
    v = J.parse_vote(vote(card_ids=["made.up"]), ["cxr.pleural_effusion"])
    assert v["abstain"]
    assert J.parse_vote("not json", [])["abstain"]
    v = J.parse_vote(vote(card_ids=["rubric", "R2"]), [])
    assert not v["abstain"]


def test_order_mapping_and_decisions():
    # order ab: statement 1 = source; ba: statement 1 = candidate
    v_ab = J.parse_vote(vote(supported="1"), ["cxr.pleural_effusion"])
    v_ba = J.parse_vote(vote(supported="2"), ["cxr.pleural_effusion"])
    d_ab, d_ba = J.decide(ITEM, v_ab, "ab"), J.decide(ITEM, v_ba, "ba")
    assert d_ab["primary"] == d_ba["primary"] == "yes"
    assert J.combine_orders(d_ab, d_ba)["primary"] == "yes"
    flipped = J.decide(ITEM, J.parse_vote(vote(supported="1"), ["cxr.pleural_effusion"]), "ba")
    assert flipped["primary"] == "no" and flipped["source_wrong"] == "yes"
    assert J.combine_orders(d_ab, flipped)["primary"] == "abstain"
    para = J.decide(ITEM, J.parse_vote(vote(supported="both", meaningful_difference="no"), ["cxr.pleural_effusion"]), "ab")
    assert para["primary"] == "no"
    imp = J.decide(ITEM, J.parse_vote(vote(supported="cannot_tell", anatomically_impossible=["2"]), ["cxr.pleural_effusion"]), "ab")
    assert imp["primary"] == "yes"


def test_aggregate_plurality_and_ties():
    lab, det = J.aggregate({"a": {"primary": "yes"}, "b": {"primary": "yes"}, "c": {"primary": "no"}})
    assert lab == "yes" and det["disagreement"]
    assert J.aggregate({"a": {"primary": "yes"}, "b": {"primary": "no"}})[0] == "abstain"
    assert J.aggregate({"a": {"primary": "abstain"}})[0] == "abstain"
    assert J.aggregate({"a": {"primary": "yes"}, "b": {"primary": "no"}, "c": {"primary": "no"}}, exclude=("c",))[0] == "abstain"


def test_text_only_messages_have_no_images():
    msgs = J.build_messages(ITEM, "ab", vision=False)
    assert isinstance(msgs[1]["content"], str) and "NO images" in msgs[1]["content"]
    assert "Small left pleural effusion." in msgs[1]["content"]
