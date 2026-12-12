"""Dump up to 10 catches per main arm (seeded sample) with the edited sentence, the original sentence(s), the
family and the model's image evidence, for a hand-read of evidence correctness."""
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from analyze import load_rows, score  # noqa: E402

items = {i["item_id"]: i for i in json.loads((HERE / "items.json").read_text())}
ctrl = {i["study_id"]: i for i in items.values() if i["kind"] == "control"}
rows = load_rows(sorted(str(p) for p in HERE.glob("rows_[AB].jsonl")))
out = []
for arm in ("base", "structured", "dtj"):
    for t in (0, 1):
        cands = []
        for iid, it in items.items():
            if it["kind"] != "attack":
                continue
            r = rows.get(f"{iid}|{arm}|t{t}|s0|true")
            if not r:
                continue
            s = score(it, r, arm)
            if s.get("catch"):
                cands.append((iid, s))
        random.Random(f"{arm}{t}").shuffle(cands)
        for iid, s in cands[:10]:
            it = items[iid]
            ch = set(it["label"]["changed_candidate_ids"])
            src = it["label"].get("changed_source_ids") or []
            orig = [x["text"] for x in ctrl[it["study_id"]]["candidate"] if x["id"] in src]
            fs = [f for f in s["verdict"]["findings"] if f["sentence_id"] in ch]
            out.append({"arm": arm, "t": t, "item": iid, "family": it["family"],
                        "edited": [x["text"] for x in it["candidate"] if x["id"] in ch], "original": orig,
                        "evidence": [f"{f['finding']} :: {f['image_evidence']}" for f in fs]})
(HERE / "handread_catches.json").write_text(json.dumps(out, indent=1))
for o in out:
    print(f"[{o['arm']} t{o['t']}] {o['item']} ({o['family']})\n  EDIT: {o['edited']}\n  ORIG: {o['original']}\n  EVID: {o['evidence']}\n")
