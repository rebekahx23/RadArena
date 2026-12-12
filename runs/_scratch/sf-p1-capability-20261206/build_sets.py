"""Build P1 labeled sets from IU MeSH tags + report text. Excludes S5 test studies."""
import json, random, re, sys
sys.path.insert(0, "/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena/runs/_scratch/sf_lib")
from sfcommon import reports, projections, frontal, TEST_IDS, ROOT
rng = random.Random(329)
R = reports(); P = projections()
def mesh(r): return [t.strip() for t in r["MeSH"].split(";")]
def text(r): return (r["findings"] + " " + r["impression"]).lower()
ok = lambda u: u not in TEST_IDS and frontal(u, P)
sets = {}
# (a) pneumothorax present vs explicitly absent
pos = [u for u, r in R.items() if ok(u) and any(t.startswith("Pneumothorax") for t in mesh(r))
       and re.search(r"pneumothora", text(r)) and not re.search(r"no (evidence of |visible |definite )?(\w+ )?pneumothora|without pneumothora|resolved", text(r))]
neg_pool = [u for u, r in R.items() if ok(u) and r["MeSH"].strip() == "normal" and re.search(r"no (evidence of )?pneumothora", text(r))]
neg = rng.sample(neg_pool, len(pos))
sets["ptx"] = [{"uid": u, "label": "yes"} for u in pos] + [{"uid": u, "label": "no"} for u in neg]
# (b) effusion left vs right, single side stated
def eff_side(r):
    tags = [t for t in mesh(r) if t.startswith("Pleural Effusion")]
    sides = {s for t in tags for s in ("left", "right", "bilateral") if s in t.split("/")}
    tx = text(r)
    if sides == {"left"} and "right pleural effusion" not in tx and "bilateral" not in tx and "right effusion" not in tx: return "left"
    if sides == {"right"} and "left pleural effusion" not in tx and "bilateral" not in tx and "left effusion" not in tx: return "right"
L = [u for u, r in R.items() if ok(u) and eff_side(r) == "left"]
Rt = [u for u, r in R.items() if ok(u) and eff_side(r) == "right"]
n = min(len(L), len(Rt), 15)
sets["eff_side"] = [{"uid": u, "label": "left"} for u in rng.sample(L, n)] + [{"uid": u, "label": "right"} for u in rng.sample(Rt, n)]
# (c) cardiomegaly (moderate/severe or unqualified, excluding borderline/mild) vs normal
cm = [u for u, r in R.items() if ok(u) and any(t in ("Cardiomegaly", "Cardiomegaly/moderate", "Cardiomegaly/severe") for t in mesh(r))
      and not any(t in ("Cardiomegaly/borderline", "Cardiomegaly/mild") for t in mesh(r)) and re.search(r"cardiomegaly|enlarged|heart size is (mildly )?(increased|enlarged)", text(r))]
cm_mods = [u for u in cm if any(t in ("Cardiomegaly/moderate", "Cardiomegaly/severe") for t in mesh(R[u]))]
cm_pick = cm_mods + rng.sample([u for u in cm if u not in cm_mods], 15 - min(15, len(cm_mods))) if len(cm_mods) < 15 else rng.sample(cm_mods, 15)
normal = [u for u, r in R.items() if ok(u) and r["MeSH"].strip() == "normal" and re.search(r"heart size (is )?normal|normal heart size|cardiac silhouette (and mediastinum size )?(are|is) within normal|normal cardiomediastinal", text(r))]
sets["cardiomegaly"] = [{"uid": u, "label": "yes"} for u in cm_pick] + [{"uid": u, "label": "no"} for u in rng.sample(normal, 15)]
# (d) effusion size: small vs moderate/large
def size(r):
    tags = [t for t in mesh(r) if t.startswith("Pleural Effusion")]
    sz = {s for t in tags for s in ("small", "mild", "moderate", "large", "severe") if s in t.split("/")}
    if sz and sz <= {"small", "mild"}: return "small"
    if sz and sz <= {"moderate", "large", "severe"}: return "large"
S = [u for u, r in R.items() if ok(u) and size(r) == "small"]
Lg = [u for u, r in R.items() if ok(u) and size(r) == "large"]
n = min(len(S), len(Lg), 15)
sets["eff_size"] = [{"uid": u, "label": "small"} for u in rng.sample(S, n)] + [{"uid": u, "label": "moderate_or_large"} for u in rng.sample(Lg, n)]
# decoys: frontal image from an opposite-label study in the same task (fixed, seeded)
for task, items in sets.items():
    for it in items:
        opp = [x["uid"] for x in items if x["label"] != it["label"]]
        it["decoy_uid"] = rng.choice(opp)
        it["frontal"] = frontal(it["uid"], P)
        it["decoy_frontal"] = frontal(it["decoy_uid"], P)
        assert it["uid"] not in TEST_IDS and it["decoy_uid"] not in TEST_IDS
        it["mesh"] = R[it["uid"]]["MeSH"]
    print(task, len(items), {l: sum(x["label"] == l for x in items) for l in {x["label"] for x in items}})
json.dump(sets, open(ROOT / "runs/_scratch/sf-p1-capability-20261206/sets.json", "w"), indent=1)
