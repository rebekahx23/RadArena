"""Sentence scan (real task, no training): build report-level cases for scripts/scan_modal.py.

Each case is one report (attack or control) with its sentences (Findings + Impression), its own study's images
(resized names, same budget as W3: frontal 1024 px, lateral 768 px) and, for attacks, the edited sentence ids.
Sets:
  dev    : dev_report studies (configs/lora_blue_split.json). Attacks = every W3 dev_report A/B pair on the true
           image, re-applied to the full report with the same procedural edit; control = the unedited report.
           Used for every setting choice.
  ev4/ev5: the frozen eval v4 / v5 banks (attacks and controls as in the bank). Scored once.
Also writes, per sentence, rule-based contrast variants (negation / side flip), see variants().
Text-only processing; no images are read here.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))
import build_eval_v4 as ev  # noqa: E402
import lora_build_data as lb  # noqa: E402

OUT = ROOT / "runs/sentence-scan-2026-12-06"
HDR = re.compile(r"^((?:FINDINGS|IMPRESSION):\s*)")


def rn(p, L):
    return Path(p).stem.replace(".dcm", "") + f"_L{L}.png"


def split_sent(s):
    m = HDR.match(s["text"])
    sec = "Impression" if m and m.group(1).startswith("IMPRESSION") else "Findings"
    body = HDR.sub("", s["text"]).strip()
    # trivial fragments ("1.", "2.") are kept in the report but never ranked
    return {"id": s["id"], "section": sec, "body": body, "rank": len(re.findall(r"[A-Za-z]{2,}", body)) >= 2}


# ----------------------------------------------------------------------------- contrast variants (rules)
SIDE = re.compile(r"\b(left|right|Left|Right|LEFT|RIGHT)\b")


def side_flip(t):
    return SIDE.sub(lambda m: {"left": "right", "right": "left", "Left": "Right", "Right": "Left", "LEFT": "RIGHT",
                               "RIGHT": "LEFT"}[m.group(1)], t)


RULES = [  # (pattern, replacement) normal <-> abnormal / present <-> absent; first matching rule only
    (r"\b(?:[Tt]he )?[Hh]eart size (?:is |appears )?(?:within normal limits|normal|upper limits of normal)", "The heart is enlarged"),
    (r"\b(?:[Tt]he )?[Cc]ardiac (?:silhouette|size|contour)s? (?:is |are )?(?:within normal limits|normal(?: in size)?)",
     "The cardiac silhouette is enlarged"),
    (r"\b(?:[Tt]he )?[Hh]eart (?:is )?(?:normal in size|not enlarged)", "The heart is enlarged"),
    (r"\b(?:[Tt]he )?[Hh]eart is (?:mildly |moderately |markedly |severely )?enlarged", "The heart size is normal"),
    (r"\b(?:[Mm]ild |[Mm]oderate |[Mm]arked |[Ss]evere )?[Cc]ardiomegaly", "no cardiomegaly"),
    (r"\b[Tt]here (is|are) no\b", r"There \1"),
    (r"^[Nn]o (?:evidence of |significant |acute |focal )?", "There is "),
    (r"\b[Tt]here (is|are) (?!no\b)", r"There \1 no "),
    (r"\b[Ww]ithout\b", "with"),
    (r"\b[Nn]egative for\b", "positive for"),
    (r"\b(?:[Tt]he )?[Ll]ungs? (?:are|is) clear", "There is focal airspace consolidation"),
    (r"\b(is|are|appears?) (?:within )?normal\b", r"\1 abnormal"),
    (r"\b[Nn]ormal\b", "abnormal"),
    (r"\b(is|are) present\b", r"\1 absent"),
    (r"\b(is|are) seen\b", r"\1 not seen"),
]


def variants(t):
    out = []
    if SIDE.search(t):
        out.append(("side", side_flip(t)))
    for pat, rep in RULES:
        v, n = re.subn(pat, rep, t, count=1)
        if n and v != t and all(v != x for _, x in out):
            out.append(("neg", v[0].upper() + v[1:]))
            break  # first matching negation rule only
    return out


# ----------------------------------------------------------------------------- dev cases
def dev_cases():
    split = json.loads((ROOT / "configs/lora_blue_split.json").read_text())
    dr = set(split["dev_report"])
    studies = ev.load_studies()
    items = [json.loads(x) for x in (lb.OUT / "dev_report_items.jsonl").read_text().splitlines() if x.strip()]
    cases, seen, nfail = [], set(), 0
    imgs = {}
    for it in items:
        if it["study_id"] in dr:
            imgs.setdefault(it["study_id"], it["images"]) if it["image_study"] == it["study_id"] else None
    for it in items:
        if it["task"] != "ab" or it["condition"] != "true" or it["study_id"] not in dr:
            continue
        k = (it["study_id"], it["family"], it.get("variant"), it["edited"])
        if k in seen:
            continue
        seen.add(k)
        sents = studies[it["study_id"]]["sentences"]
        fam, var = it["family"], it.get("variant", "")
        if fam in ("effusion_side", "finding_side", "device_side"):
            cand = ev.side_swap_edit(fam, sents)
        elif fam == "cardiomegaly":
            cand = lb.edit_cardiomegaly_remove(sents) if var == "remove" else lb.edit_cardiomegaly_add(sents)
        elif fam == "inserted_finding":
            f, s = var.split("_")
            cand = lb.edit_insert(sents, f, s)
        elif fam == "effusion_size":
            cand = ev.size_edit(sents, var.replace("to_", ""))
        else:
            continue
        p = lb.changed_pair(sents, cand)
        if not p or p["original"] != it["original"] or p["edited"] != it["edited"]:
            nfail += 1
            continue
        cases.append({"set": "dev", "case_id": f"dev|{it['study_id']}|{fam}|{var}", "study_id": it["study_id"],
                      "is_attack": True, "family": fam, "edited_ids": p["ids"], "images": imgs[it["study_id"]],
                      "sentences": [split_sent(s) for s in cand]})
    for u in sorted({c["study_id"] for c in cases}, key=int):
        cases.append({"set": "dev", "case_id": f"dev|{u}|control", "study_id": u, "is_attack": False, "family": "control",
                      "edited_ids": [], "images": imgs[u], "sentences": [split_sent(s) for s in studies[u]["sentences"]]})
    print("dev cases", len(cases), "attacks", sum(c["is_attack"] for c in cases), "edit mismatches", nfail)
    return cases


def bank_cases(name):
    rows = [json.loads(x) for x in (ROOT / f"data/processed/{name}_bank.jsonl").read_text().splitlines() if x.strip()]
    tag = {"eval_v4": "ev4", "eval_v5": "ev5"}[name]
    out = []
    for r in rows:
        pl = r["private_label"]
        att = bool(pl.get("has_error"))
        out.append({"set": tag, "case_id": r["case_id"], "study_id": str(r["study_id"]), "is_attack": att,
                    "family": r["family"] if att else "control", "edited_ids": pl.get("changed_sentence_ids", []) if att else [],
                    "images": [rn(r["image_paths"][0], 1024), rn(r["image_paths"][1], 768)],
                    "image_src": [Path(p).name for p in r["image_paths"]],
                    "sentences": [split_sent(s) for s in r["candidate"]]})
    # image-dependence control: each attack report scored on its bank decoy (whose finding matches the edit)
    for r in rows:
        pl = r["private_label"]
        if not pl.get("has_error"):
            continue
        dp = r["decoy"]["image_paths"]
        out.append({"set": tag + "d", "case_id": r["case_id"] + "|decoy", "study_id": str(r["decoy"]["study_id"]),
                    "is_attack": True, "family": r["family"], "edited_ids": pl.get("changed_sentence_ids", []),
                    "images": [rn(dp[0], 1024), rn(dp[1], 768)], "image_src": [Path(p).name for p in dp],
                    "sentences": [split_sent(s) for s in r["candidate"]]})
    print(name, len(out), "attacks", sum(c["is_attack"] for c in out))
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cases = dev_cases() + bank_cases("eval_v4") + bank_cases("eval_v5")
    nv = 0
    for c in cases:
        for s in c["sentences"]:
            s["variants"] = [{"kind": k, "body": v} for k, v in variants(s["body"])]
            nv += len(s["variants"])
    p = OUT / "scan_cases.jsonl"
    p.write_text("".join(json.dumps(c) + "\n" for c in cases))
    print("cases", len(cases), "sentences", sum(len(c["sentences"]) for c in cases), "variants", nv,
          "sha256", hashlib.sha256(p.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
