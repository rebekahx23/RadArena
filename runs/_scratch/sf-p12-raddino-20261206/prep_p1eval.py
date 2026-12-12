"""P12: the 13 P1 eff_side/eff_size images that are eval-v4 studies were excluded from the embedding pack.
They are embedded separately for TEST-ONLY scoring (never in any training pool or CV), so P1 numbers stay
comparable with P1/P8/P9. usage: uv run --extra xrv python prep_p1eval.py PACKDIR"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.argv = sys.argv[:2]
import prep  # noqa: E402
from sfcommon import ROOT, TEST_IDS, frontal, projections  # noqa: E402
P = projections()
s = json.loads((ROOT / "runs/_scratch/sf-p1-capability-20261206/sets.json").read_text())
uids = sorted({u for it in s.values() for x in it for u in (x["uid"], x["decoy_uid"])} & prep.EVAL)
assert not set(uids) & TEST_IDS
rows = [prep.one((u, frontal(u, P))) for u in uids]
json.dump(rows, open(prep.OUT / "images_p1eval.json", "w"))
print(len(rows), uids)
