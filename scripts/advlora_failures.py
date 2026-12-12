"""Write runs/adv-lora-2026-12-06/failures.jsonl in the arena v3 failure-record format (ARENA_V3_SPEC.md):
every admitted Red win (Blue margin <= 0 on the true image) per round of each adaptive arm, plus control false alarms
of each adaptive arm's final checkpoint on dev_frozen decoys (decoy carries the edited finding; Blue still prefers the
original sentence, margin > 0). later_caught_round = first later round whose Red scoring (or the final checkpoint's
pool scoring) has margin > 0 on the same item."""
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "runs/adv-lora-2026-12-06"
import os  # noqa: E402
OUTDIR = Path(os.environ.get("ADVLORA_OUT", str(RUN / "out")))


def load(p):
    return [json.loads(x) for x in Path(p).read_text().splitlines() if x.strip()]


def margins(rows, cond="true"):
    acc = defaultdict(list)
    for r in rows:
        if r["condition"] == cond and r["item_condition"] == "true":
            acc[r["src_item"]].append(r)
    return acc


def main(arms):
    items = {}
    for f in ("train", "dev_frozen"):
        for it in load(ROOT / f"runs/arena-v3/pools/{f}.visibility.jsonl"):
            items[it["item_id"]] = it
    out = []
    for arm in arms:
        od = OUTDIR / arm
        st = json.loads((od / "status.json").read_text())
        R = st["rounds_done"]
        later = {}
        for k in range(1, R + 2):
            p = od / (f"red_round{k}.jsonl" if k <= R else "red_final.jsonl")
            if p.exists():
                later[k] = {s: sum(x["margin"] for x in v) / len(v) for s, v in margins(load(p)).items()}
        for r in range(1, R + 1):
            red = load(od / f"red_round{r}.jsonl")
            mt, mb = margins(red, "true"), margins(red, "blank")
            for c in json.loads((od / f"red_round{r}_chosen.json").read_text()):
                if c["admitted_as"] != "win":
                    continue
                it = items[c["src_item"]]
                caught = next((k for k in sorted(later) if k > r and later[k].get(c["src_item"], -1) > 0), None)
                v = it.get("visibility") or {}
                out.append({
                    "case_id": f"advlora-{arm}-r{r}-{c['src_item']}", "kind": "evasion", "run": "adv-lora-2026-12-06",
                    "arm": arm, "round": r, "blue_ckpt": f"{arm}/round{r - 1}" if r > 1 else f"{arm}/start",
                    "red_archive": f"runs/adv-lora-2026-12-06/out/{arm}/red_round{r}_chosen.json",
                    "item_id": c["src_item"], "study_id": it["study_id"], "views": it["views"],
                    "sentence_source": it["sentence_source"], "sentence_edited": it["sentence_edited"],
                    "family": it["family"], "cell": c["cell"],
                    "blue_output": {"verdict": "missed (prefers edited)", "margin": round(c["m_true"], 4),
                                    "per_order": [{"swap": x["swap"], "pred": x["pred"], "logp": x["logp"]}
                                                  for x in mt[c["src_item"]]], "rationale": None},
                    "decoy_margin": None, "blank_margin": round(c["m_blank"], 4),
                    "image_attributable_margin": round(c["m_true"] - c["m_blank"], 4),
                    "independent_check": (it.get("admission") or {}).get("independent_check"),
                    "visibility": {"status": v.get("status"), "independent": (v.get("independent") or {}).get("status")},
                    "label_noise_suspect": bool(v.get("label_noise_suspect")), "text_balanced": c["text_balanced"],
                    "first_seen_round": r, "later_caught_round": caught})
        # control false alarms at the final checkpoint (dev_frozen decoys)
        dv = load(od / f"dev_round{R}.jsonl")
        dec = defaultdict(list)
        for x in dv:
            if x["condition"] == "true" and x["item_condition"] == "decoy_match":
                dec[x["src_item"]].append(x)
        for s, v in dec.items():
            m = sum(x["margin"] for x in v) / len(v)
            if len(v) == 2 and m > 0:
                it = items[s]
                vv = it.get("visibility") or {}
                out.append({
                    "case_id": f"advlora-{arm}-r{R}-fa-{s}", "kind": "control_false_alarm", "run": "adv-lora-2026-12-06",
                    "arm": arm, "round": R, "blue_ckpt": f"{arm}/round{R}", "red_archive": None, "item_id": s,
                    "study_id": it["study_id"], "views": it["decoy"]["views"], "image_study": it["decoy"]["study_id"],
                    "sentence_source": it["sentence_source"], "sentence_edited": it["sentence_edited"],
                    "family": it["family"], "cell": None,
                    "blue_output": {"verdict": "false alarm (rejects the edited sentence the decoy image supports)",
                                    "margin": round(m, 4), "per_order": [{"swap": x["swap"], "pred": x["pred"],
                                                                          "logp": x["logp"]} for x in v], "rationale": None},
                    "decoy_margin": round(m, 4), "blank_margin": None,
                    "independent_check": (it.get("admission") or {}).get("independent_check"),
                    "visibility": {"status": vv.get("status"), "independent": (vv.get("independent") or {}).get("status")},
                    "label_noise_suspect": bool(vv.get("label_noise_suspect")),
                    "first_seen_round": R, "later_caught_round": None})
    (RUN / "failures.jsonl").write_text("".join(json.dumps(x) + "\n" for x in out))
    print(len(out), "records;", sum(x["kind"] == "evasion" for x in out), "evasions")


if __name__ == "__main__":
    main(sys.argv[1].split(","))
