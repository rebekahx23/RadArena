"""Dump 10 H1 with-A/B catches (seeded, spread over families) for hand-reading evidence correctness."""
import json, random, re, sys
from pathlib import Path
HERE = Path(__file__).parent
rows = {}
for l in open(sys.argv[1] if len(sys.argv) > 1 else HERE / "rows.jsonl"):
    r = json.loads(l)
    if r.get("text"):
        rows[r["key"]] = r
items = json.loads((HERE / "items.json").read_text())
def pj(t):
    t = re.sub(r"^```(?:json)?|```$", "", (t or "").strip(), flags=re.M)
    try: return json.loads(t[t.find("{"):t.rfind("}") + 1])
    except Exception: return {}
caught = []
for p in items["pairs"]:
    c = pj(rows[f"cmp|H1|att|{p['pair']}"]["text"])
    a = pj(rows[f"ab|H1|{p['pair']}|origA"]["text"]); b = pj(rows[f"ab|H1|{p['pair']}|origB"]["text"])
    if c.get("disagreements") and a.get("answer") == "A" and b.get("answer") == "B":
        caught.append((p, c, a, b))
rng = random.Random(14)
byfam = {}
for x in caught: byfam.setdefault(x[0]["family"], []).append(x)
pick = []
while len(pick) < 10 and any(byfam.values()):
    for f in sorted(byfam):
        if byfam[f] and len(pick) < 10:
            pick.append(byfam[f].pop(rng.randrange(len(byfam[f]))))
out = []
for p, c, a, b in pick:
    rd = pj(rows[f"read|H1|v|{p['uid']}"]["text"])
    d = [x for x in c["disagreements"] if x.get("sentence_id") in p["changed_candidate_ids"]]
    out.append({"pair": p["pair"], "family": p["family"], "original": p["original_text"], "edited": p["edited_text"],
                "read_structured": rd.get("structured"), "read_heart": rd.get("heart"), "read_pleura": rd.get("pleura"),
                "read_lungs": rd.get("lungs"), "cmp_on_edit": d, "ab_reason_origA": a.get("reason"), "ab_reason_origB": b.get("reason")})
(HERE / "handread_10.json").write_text(json.dumps(out, indent=1))
print(len(caught), "caught;", [o["pair"] for o in out])
