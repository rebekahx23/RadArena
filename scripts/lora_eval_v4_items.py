"""W3: convert the frozen eval v4 bank into LoRA-Blue scoring items (run once, for the final model only).

- 34 attacks -> A/B items: the changed sentences, original vs edited, both orders; on the true images (gold =
  original) and on the bank's decoy (whose finding matches the edit: gold = edited). Controls text / blank /
  mirror are added at scoring time on the true images.
- All 68 case studies -> report-blind questions where the eval v4 truth rules (label_study) define a label.
Images are resized with the same budget as training (frontal 1024 px, lateral 768 px longest edge).
Writes runs/lora-blue-2026-12-06/eval_v4_items.jsonl and images into runs/lora-blue-2026-12-06/img.
Eval v4 is test-only: nothing here feeds training or selection.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))
import build_eval_v4 as ev  # noqa: E402
import lora_build_data as lb  # noqa: E402

HDR = re.compile(r"^((?:FINDINGS|IMPRESSION):\s*)")
FAM = {"effusion_side": "effusion_side", "finding_side": "finding_side", "device_side": "device_side",
       "cardiomegaly": "cardiomegaly", "inserted_finding": "inserted_finding"}


def main():
    bank = [json.loads(x) for x in (ROOT / "data/processed/eval_v4_bank.jsonl").read_text().splitlines() if x.strip()]
    reports = ev.load_reports()
    items = []

    def imgs(paths):
        fr, la = Path(paths[0]).name, Path(paths[1]).name
        return [lb.resized(fr, lb.FRONTAL_LONG), lb.resized(la, lb.LATERAL_LONG)]
    lb.IMG.mkdir(parents=True, exist_ok=True)
    n = 0
    for r in bank:
        sid = str(r["study_id"])
        pl = r["private_label"]
        if pl.get("has_error"):
            eds = pl["edits"]
            o = " ".join(HDR.sub("", e.get("original") or "") for e in eds).strip()
            e_ = " ".join(HDR.sub("", e.get("replacement") or "") for e in eds).strip()
            fam = FAM[r["family"]]
            base = {"study_id": sid, "family": fam, "task": "ab", "origin": "eval_v4", "case_id": r["case_id"],
                    "original": o, "edited": e_, "family_split": r["family_split"]}
            for cond, st, paths, ans in (("true", sid, r["image_paths"], "original"),
                                         ("decoy_match", str(r["decoy"]["study_id"]), r["decoy"]["image_paths"], "edited")):
                pk = f"ev4{n:04d}"
                n += 1
                for sw in (False, True):
                    items.append(dict(base, condition=cond, image_study=st, images=imgs(paths), answer=ans, swap=sw,
                                      pair_key=pk, item_id=pk + ("b" if sw else "a")))
        lab = lb.labels_for(reports[sid], r["source"])
        for k, v in lab["q"].items():
            items.append({"study_id": sid, "family": f"blind_{k}", "task": "blind", "question": k, "condition": "true",
                          "image_study": sid, "images": imgs(r["image_paths"]), "answer": v, "origin": "eval_v4",
                          "case_id": r["case_id"], "swap": False, "item_id": f"ev4b{len(items):05d}"})
    out = lb.OUT / "eval_v4_items.jsonl"
    out.write_text("".join(json.dumps(x) + "\n" for x in items))
    print(len(items), "items;", sum(x["task"] == "ab" for x in items), "A/B rows")


if __name__ == "__main__":
    main()
