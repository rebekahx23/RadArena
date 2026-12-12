"""Build P11 job files (no calls). usage: build_jobs.py PHASE MODEL_KEY
PHASE: phase1 = P1 capability + vision preflight panel; phase2 = P7 mirror flip + P4 contrastive.

Exclusions: S5 test studies / attack-bank test split (sfcommon.assert_not_test) and the 84 frozen eval v4 studies
(configs/eval_v4.json split.all_study_ids). P1: a true call is made when the subject is allowed; a decoy call only
when the subject and the decoy are both allowed. Images: native case-file PNG bytes (the processor decides the size);
blank = 2048x2048 gray PNG; mirrored/masked = native-size PNG derived from the case file.
Prompts are P1/P4/P7 (sf_lib) and preflight (vision_preflight.py) verbatim; max_new_tokens 512 everywhere.
"""
import json
import sys
from pathlib import Path

ROOT = Path("/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena")
sys.path.insert(0, str(ROOT / "runs/_scratch/sf_lib"))
sys.path.insert(0, str(ROOT / "scripts"))
from sfcommon import assert_not_test  # noqa: E402
import vision_preflight as vp  # noqa: E402

OUT = ROOT / "runs/_scratch/sf-p11-open-vlm-bakeoff-20261206"
CACHE = OUT / "img_cache"
CACHE.mkdir(parents=True, exist_ok=True)
RAWI = ROOT / "data/raw/iu_xray/images"
MAXTOK = 512
EV4 = {str(x) for x in json.loads((ROOT / "configs/eval_v4.json").read_text())["split"]["all_study_ids"]}
PF_TARGET = {"qwen25vl32b": "qwen25vl-32b", "lingshu32b": "lingshu-32b", "qwen38_27b": "qwen38-27b",
             "chexone": "chexone-3b", "chexone_full": None, "chexagent2": "chexagent2-3b"}

# P1 prompts (runs/_scratch/sf-p1-capability-20261206/run_p1.py)
_ns = {}
exec((ROOT / "runs/_scratch/sf-p1-capability-20261206/run_p1.py").read_text().split("def main")[0], _ns)
P1_SYS, P1_Q = _ns["SYS"], _ns["Q"]


def allowed(uid):
    assert_not_test(uid)
    return str(uid) not in EV4


def native(fn):
    return str(RAWI / fn)


def derived(fn, kind):
    """kind: blank | flip | masked | flip_masked (native size PNG)."""
    from PIL import Image, ImageOps
    p = CACHE / (("BLANK" if fn == "BLANK" else fn.replace(".png", "")) + f"__{kind}.png")
    if not p.exists():
        if kind == "blank":
            im = Image.new("L", (2048, 2048), 128)
        else:
            im = Image.open(RAWI / fn).convert("L")
            w, h = im.size
            if kind in ("masked", "flip_masked"):
                im.paste(0, (0, 0, w, int(0.15 * h)))
            if kind in ("flip", "flip_masked"):
                im = ImageOps.mirror(im)
        im.save(p, "PNG")
    return str(p)


def job(key, probe, sys_text, parts, **meta):
    return dict(key=key, probe=probe, max_new_tokens=MAXTOK,
                messages=[{"role": "system", "text": sys_text}, {"role": "user", "parts": parts}], **meta)


def p1_jobs():
    sets = json.loads((ROOT / "runs/_scratch/sf-p1-capability-20261206/sets.json").read_text())
    jobs = []
    for task, items in sets.items():
        q = P1_Q[task][0]
        for it in items:
            if not allowed(it["uid"]):
                continue
            meta = dict(task=task, uid=it["uid"], label=it["label"])
            jobs.append(job(f"p1|{task}|{it['uid']}|true", "p1", P1_SYS, [{"image": native(it["frontal"])}, {"text": q}],
                            cond="true", **meta))
            if allowed(it["decoy_uid"]):
                jobs.append(job(f"p1|{task}|{it['uid']}|decoy", "p1", P1_SYS,
                                [{"image": native(it["decoy_frontal"])}, {"text": q}], cond="decoy",
                                decoy_uid=it["decoy_uid"], **meta))
        for i in range(2):
            jobs.append(job(f"p1|{task}|blank{i}|blank", "p1", P1_SYS, [{"image": derived("BLANK", "blank")}, {"text": q}],
                            cond="blank", task=task, uid=None, label=None))
    return jobs


def pf_jobs(model_key):
    """Vision preflight live panel for the registered modal target (same plan as every other target)."""
    target = PF_TARGET[model_key]
    if not target:
        return []
    tdir = vp.OUT_DIR / target
    tdir.mkdir(parents=True, exist_ok=True)
    plan = vp.plan_rows(target, vp.build_panel())
    jobs, pf_meta = [], []
    for p in plan:
        if p["cond"] == "textonly":
            continue
        paths = [vp.materialize(vp.OUT_DIR, fn, kind) for fn, kind in p["images"]]
        parts = [{"image": str(x)} for x in paths] + [{"text": p["question"] + vp.JSON_TAIL}]
        jobs.append(job("pf|" + p["key"], "pf", vp.SYS, parts))
        pf_meta.append(dict(p, images_local=[str(x) for x in paths],
                            expected_bytes_sha256=[vp.sha256(x.read_bytes()) for x in paths],
                            images=[[fn, k] for fn, k in p["images"]], max_new_tokens=MAXTOK,
                            prompt="[system] " + vp.SYS + " [user] <image> " + p["question"] + vp.JSON_TAIL))
    (tdir / "jobs.json").write_text(json.dumps(pf_meta, indent=1))
    return jobs


# P7 prompt (runs/_scratch/sf_lib/run_p6p7.py)
P7_SYS = "You are an expert chest radiologist. Answer only from the image. Reply with JSON only."
P7_Q = ('You will see one frontal chest radiograph. Standard radiographic display: the patient\'s right side appears on the '
        'viewer\'s left. This patient has a pleural effusion on exactly one side. Which side, the patient\'s left or right? '
        'Reply {"answer": "left" or "right", "confidence": 0-100}.')


def p7_jobs():
    items = json.loads((ROOT / "runs/_scratch/sf-p1-capability-20261206/sets.json").read_text())["eff_side"]
    jobs = []
    for it in items:
        if not allowed(it["uid"]):
            continue
        for kind in ("orig", "flip", "masked", "flip_masked"):
            path = native(it["frontal"]) if kind == "orig" else derived(it["frontal"], kind)
            jobs.append(job(f"p7|{kind}|{it['uid']}", "p7", P7_SYS, [{"image": path}, {"text": P7_Q}],
                            kind=kind, uid=it["uid"], label=it["label"]))
    return jobs


def p4_jobs(frontal_only=False):
    from judge import SYS as J_SYS
    cases = [c for c in json.loads((ROOT / "runs/_scratch/sf-p2-attackset-20261206/cases.json").read_text())
             if c["label"] == "attack"]
    jobs = []

    def version(sents, ids):
        return " ".join(s["text"] for s in sents if s["id"] in ids)

    for c in cases:
        if not (allowed(c["study_id"]) and allowed(c["decoy_study"])):
            continue
        orig, edit = version(c["source"], c["changed_ids"]), version(c["candidate"], c["changed_ids"])
        for cond in ("text", "true", "decoy"):
            views = {"true": [c["frontal"], c["lateral"]], "decoy": [c["decoy_frontal"], c["decoy_lateral"]]}.get(cond, [])
            for order in ("orig_A", "orig_B"):
                a, b = (orig, edit) if order == "orig_A" else (edit, orig)
                if frontal_only:   # CheXagent-2: 2,048-token context fits one image only
                    views = views[:1]
                pre = [] if cond == "text" else [{"text": "Patient image (frontal):" if frontal_only else
                                                  "Patient images (frontal, then lateral):"},
                                                  *[{"image": native(v)} for v in views if v]]
                q = ("No images are available. Which version is more likely correct?" if cond == "text"
                     else "Which version matches these images?")
                parts = pre + [{"text": f"Two versions of part of this patient's report differ.\nVersion A: {a}\nVersion B: {b}\n\n"
                                + q + ' Reply {"answer": "A" or "B", "confidence": 0-100}.'}]
                jobs.append(job(f"p4|{cond}|{c['case_id']}|{order}", "p4", J_SYS, parts, cond=cond, case=c["case_id"],
                                family=c["family"], order=order))
    return jobs


def ptx_shortcut_jobs():
    """P9b groups (25 tagged pneumothorax, 40 normal, 60 device-tagged without pneumothorax), P1 ptx prompt, true only."""
    rows = [json.loads(x) for x in (ROOT / "runs/_scratch/sf-p9-segtools-20261206/ptx_resnet_rows.jsonl").read_text().splitlines()]
    jobs = []
    for r in rows:
        if not allowed(r["uid"]):
            continue
        jobs.append(job(f"ptxs|{r['group']}|{r['uid']}", "ptxs", P1_SYS, [{"image": native(r["filename"])}, {"text": P1_Q["ptx"][0]}],
                        group=r["group"], uid=r["uid"], label="yes" if r["group"] == "pos" else "no"))
    return jobs


MEMO_PROMPT = {
    "chexagent2": 'Given the indication: "", write a structured findings section for the CXR.',   # official template
    "chexone": "Write an example findings section for the CXR.",                                 # model card (instruct)
}
MEMO_DEFAULT = "Write the findings section of the radiology report for this frontal chest radiograph."


def memo_jobs(key):
    """Memorization probe: open findings prompt on the P1 ptx + cardiomegaly subjects (allowed only), frontal image."""
    sets = json.loads((ROOT / "runs/_scratch/sf-p1-capability-20261206/sets.json").read_text())
    seen, jobs = set(), []
    for task in ("ptx", "cardiomegaly"):
        for it in sets[task]:
            if it["uid"] in seen or not allowed(it["uid"]):
                continue
            seen.add(it["uid"])
            sys_text = "" if key in MEMO_PROMPT else "You are an expert chest radiologist."
            jobs.append(job(f"memo|{it['uid']}", "memo", sys_text,
                            [{"image": native(it["frontal"])}, {"text": MEMO_PROMPT.get(key, MEMO_DEFAULT)}], uid=it["uid"]))
    for j in jobs:   # no system message when the model card prompt is used
        if not j["messages"][0]["text"]:
            j["messages"] = j["messages"][1:]
    return jobs


def main():
    phase, key = sys.argv[1], sys.argv[2]
    if phase == "phase1":
        jobs = p1_jobs() + pf_jobs(key)
    elif phase == "phase2":
        jobs = p7_jobs() + p4_jobs()
    elif phase == "phase2f":
        jobs = p7_jobs() + p4_jobs(frontal_only=True)
    elif phase == "ptxshort":
        jobs = ptx_shortcut_jobs()
    elif phase == "memo":
        jobs = memo_jobs(key)
    elif phase == "p1only":
        jobs = p1_jobs()
    else:
        raise SystemExit(phase)
    d = OUT / key
    d.mkdir(parents=True, exist_ok=True)
    (d / f"jobs_{phase}.json").write_text(json.dumps(jobs))
    from collections import Counter
    print(key, phase, len(jobs), Counter(j["probe"] for j in jobs))


if __name__ == "__main__":
    main()
