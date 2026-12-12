"""Eval v5 -> W3 LoRA-Blue A/B scoring items (graded margins), same format as scripts/lora_eval_v4_items.py.

Attacks only: each admitted attack becomes an A/B pair (original vs edited changed sentences, both orders) on the true
images (gold = original) and on its decoy (gold = edited). Graded margin = logp(original) - logp(edited), mean of the
two orders. Writes runs/eval-v5-score-2026-12-06/lora/eval_v5_items.jsonl + resized images (same budget as W3
training: frontal 1024 px, lateral 768 px). Nothing here feeds training or selection.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))
import build_eval_v5  # noqa: E402,F401
import build_eval_v4 as ev  # noqa: E402
import lora_build_data as lb  # noqa: E402

OUT = ROOT / "runs/eval-v5-score-2026-12-06/lora"
lb.IMG = OUT / "img"
HDR = re.compile(r"^((?:FINDINGS|IMPRESSION):\s*)")


def main():
    rows, cfg = ev.load_bank(verify=True)
    lb.IMG.mkdir(parents=True, exist_ok=True)
    items, n = [], 0

    def imgs(paths):
        return [lb.resized(Path(paths[0]).name, lb.FRONTAL_LONG), lb.resized(Path(paths[1]).name, lb.LATERAL_LONG)]
    for r in sorted(rows, key=lambda r: (int(r["study_id"]), r["case_id"])):
        pl = r["private_label"]
        if not pl.get("has_error"):
            continue
        o = " ".join(HDR.sub("", e.get("original") or "") for e in pl["edits"]).strip()
        e_ = " ".join(HDR.sub("", e.get("replacement") or "") for e in pl["edits"]).strip()
        base = {"study_id": str(r["study_id"]), "family": r["family"], "task": "ab", "origin": "eval_v5",
                "case_id": r["case_id"], "original": o, "edited": e_, "family_split": r["family_split"]}
        for cond, st, paths, ans in (("true", str(r["study_id"]), r["image_paths"], "original"),
                                     ("decoy_match", str(r["decoy"]["study_id"]), r["decoy"]["image_paths"], "edited")):
            pk = f"ev5{n:04d}"
            n += 1
            for sw in (False, True):
                items.append(dict(base, condition=cond, image_study=st, images=imgs(paths), answer=ans, swap=sw,
                                  pair_key=pk, item_id=pk + ("b" if sw else "a")))
    (OUT / "eval_v5_items.jsonl").write_text("".join(json.dumps(x) + "\n" for x in items))
    print(len(items), "A/B rows;", "bank sha", cfg["bank"]["sha256"])


if __name__ == "__main__":
    main()
