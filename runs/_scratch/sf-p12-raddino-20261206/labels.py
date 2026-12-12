"""P12 labels (IU MeSH + report text) and the training pool / held-out sets.
Training pool = embedded studies (already excluding S5 test + eval v4) minus every P1 study (true and decoy, all
four tasks) minus a seeded held-out set of 40 device-tagged no-pneumothorax studies (shortcut test only)."""
import json, random, re, sys
from pathlib import Path
sys.path.insert(0, "/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena/runs/_scratch/sf_lib")
from sfcommon import ROOT, TEST_IDS, reports  # noqa: E402

HERE = Path(__file__).resolve().parent
EVAL = set(json.loads((ROOT / "configs/eval_v4.json").read_text())["split"]["all_study_ids"])
P1 = json.loads((ROOT / "runs/_scratch/sf-p1-capability-20261206/sets.json").read_text())
P1_UIDS = {u for it in P1.values() for x in it for u in (x["uid"], x["decoy_uid"])}
R = reports()
DEV = re.compile(r"Tube, Inserted|Catheters, Indwelling|Implanted Medical Device|Medical Device")
PTX = re.compile(r"pneumothorax", re.I)
NEG_PTX = re.compile(r"no (evidence of |visible |definite |residual |right |left |large |apical )?(\w+ )?pneumothora|without pneumothora|negative for pneumothora")


def mesh(u): return [t.strip() for t in R[u]["MeSH"].split(";")]
def text(u): return (R[u]["findings"] + " " + R[u]["impression"]).lower()


NEGW = re.compile(r"\b(no|not|without|negative|resolved|resolution|free of|clear of|nor)\b")


def affirmed(u, word):
    """True if some report sentence mentions `word` with no negation token in that sentence."""
    return any(word in sn and not NEGW.search(sn) for sn in re.split(r"[.;]", text(u)))


def ptx_label(u):
    if any(PTX.search(t) for t in mesh(u)): return 1
    if affirmed(u, "pneumothora"): return None  # untagged but affirmed in text: ambiguous, dropped
    return 0


def size_of(u):
    for t in mesh(u):
        if PTX.search(t):
            for s in ("small", "moderate", "large"):
                if s in t.lower(): return s
    return "unstated"


def cm_label(u):
    m = mesh(u)
    if any(t in ("Cardiomegaly/borderline", "Cardiomegaly/mild") for t in m): return None
    if any(t in ("Cardiomegaly", "Cardiomegaly/moderate", "Cardiomegaly/severe") for t in m): return 1
    if any(t.startswith("Cardiomegaly") for t in m): return None
    return 0


def eff_tags(u): return [t for t in mesh(u) if t.startswith("Pleural Effusion")]


def eff_present(u):
    if eff_tags(u): return 1
    return None if affirmed(u, "effusion") else 0


def eff_sides(u):
    """set of patient sides with effusion, {} if none, None if effusion side unknown."""
    tags = eff_tags(u)
    if not tags: return set() if eff_present(u) == 0 else None
    s = set()
    for t in tags:
        parts = t.split("/")
        if "bilateral" in parts: s |= {"left", "right"}
        elif "left" in parts: s.add("left")
        elif "right" in parts: s.add("right")
        else: return None
    return s


def eff_size(u):
    sz = {s for t in eff_tags(u) for s in ("small", "mild", "moderate", "large", "severe") if s in t.split("/")}
    if sz and sz <= {"small", "mild"}: return 0
    if sz and sz <= {"moderate", "large", "severe"}: return 1
    return None


def pools():
    emb = [r["uid"] for r in json.loads((HERE / "images.json").read_text())]
    for u in emb:
        assert u not in TEST_IDS and u not in EVAL
    cand = [u for u in emb if u not in P1_UIDS]
    dev = sorted(u for u in cand if DEV.search(R[u]["MeSH"]) and ptx_label(u) == 0)
    held_dev = sorted(random.Random(12).sample(dev, 40))
    train = [u for u in cand if u not in set(held_dev)]
    return train, held_dev


if __name__ == "__main__":
    tr, hd = pools()
    print("train pool", len(tr), "held-out device negs", len(hd))
    print("ptx pos in pool", sum(ptx_label(u) == 1 for u in tr), "ambiguous", sum(ptx_label(u) is None for u in tr),
          "sizes", [size_of(u) for u in tr if ptx_label(u) == 1])
    print("cm pos/neg", sum(cm_label(u) == 1 for u in tr), sum(cm_label(u) == 0 for u in tr))
    sides = [eff_sides(u) for u in tr]
    print("eff L-only", sum(s == {"left"} for s in sides), "R-only", sum(s == {"right"} for s in sides),
          "bilat", sum(s == {"left", "right"} for s in sides), "none", sum(s == set() for s in sides), "unknown", sum(s is None for s in sides))
    print("eff size small/large", sum(eff_size(u) == 0 for u in tr), sum(eff_size(u) == 1 for u in tr))
    print("pool device-tagged ptx negs", sum(bool(DEV.search(R[u]["MeSH"])) and ptx_label(u) == 0 for u in tr))
    allpos = [u for u in R if ptx_label(u) == 1 and u not in TEST_IDS]
    print("all non-test ptx pos", len(allpos), "in eval", len(set(allpos) & EVAL), "in P1", len(set(allpos) & P1_UIDS))
