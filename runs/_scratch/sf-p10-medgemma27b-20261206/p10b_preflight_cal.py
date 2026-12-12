"""Build the vision-preflight rows for target medgemma-27b-cal (calibrated MedGemma 27B readout) from run-4 rows.
Same prompts and images as medgemma-27b (run-1 format: no system turn, image then text). Readout:
  1. readability gate (separate call, run-1 format): P(readable) < 0.995 -> "indeterminate"
     (threshold between blanks 0.82-0.99 and 120 real P1/preflight films >= 0.99945);
  2. effusion side: P(left) renormalised over left/right > t_side; cardiomegaly: P(yes) over yes/no > t_cardio;
     thresholds fitted (max accuracy, ties toward 0.5) on the SAME preflight prompt run on P1 true frontals of studies NOT
     in this panel (run 6, PFfit rows: 13 side, 20 cardiomegaly). A first fit on P1-prompt probabilities did not transfer
     (different prompt, different probability scale: all side answers collapsed to 'left').
Confidence = 100 x renormalised probability of the chosen answer."""
import json, shutil, sys
from pathlib import Path
ROOT = Path("/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena")
D = Path(__file__).parent
sys.path.insert(0, str(ROOT / "scripts"))
import vision_preflight as vp
SRC, DST = vp.OUT_DIR / "medgemma-27b", vp.OUT_DIR / "medgemma-27b-cal"
DST.mkdir(exist_ok=True)
GATE_T = 0.995
rows = {}
for f in ("p10c_rows.jsonl", "p10d_rows.jsonl", "p10e_rows.jsonl", "p10f_rows.jsonl"):
    for l in (D / f).read_text().splitlines():
        if l.strip():
            r = json.loads(l); rows[r["key"]] = r
jobs = {j["key"]: j for f in ("p10c_jobs.json", "p10d_jobs.json", "p10e_jobs.json", "p10f_jobs.json") for j in json.loads((D / f).read_text())}
gate = {jobs[k]["images_local"][0]: r["probs"]["norm"]["yes"] for k, r in rows.items() if k.startswith("GATE")}
plan = json.loads((SRC / "jobs.json").read_text())
labels = {(t, x["uid"]): x["label"] for t, v in json.loads((ROOT / "runs/_scratch/sf-p1-capability-20261206/sets.json").read_text()).items() for x in v}
kept = json.loads((D / "p1_kept_uids.json").read_text())
panel = {"eff_side": {p["uid"] for p in plan if p["task"] == "eff_side" and p.get("uid")},
         "cardio": {p["uid"] for p in plan if p["task"] == "cardio" and p.get("uid")}}


def fit(task, p1task, pos):
    s = []
    for u in kept[p1task]:
        if u in panel[task]:
            continue
        n = rows[f"PFfit|{task}|{u}"]["probs"]["norm"]   # same preflight prompt (run 6), studies outside the panel
        s.append((n[pos] / (n[pos] + n[[k for k in n if k != pos][0]]), labels[(p1task, u)] == pos))
    c = sorted({x for x, _ in s}); ths = [(a + b) / 2 for a, b in zip(c, c[1:])]
    t = max(ths, key=lambda t: (sum((x > t) == y for x, y in s), -abs(t - 0.5)))
    return t, len(s), sum((x > t) == y for x, y in s)


T = {"eff_side": fit("eff_side", "eff_side", "left"), "cardio": fit("cardio", "cardiomegaly", "yes")}
out = []
for p in plan:
    r = rows[f"PFp|{p['key']}"]
    n = r["probs"]["norm"]
    a, b = ("left", "right") if p["task"] == "eff_side" else ("yes", "no")
    pa = n[a] / (n[a] + n[b])
    g = min(gate[x] for x in p["images_local"])
    if g < GATE_T:
        ans, conf = "indeterminate", round(100 * (1 - g))
    else:
        ans = a if pa > T[p["task"]][0] else b
        conf = round(100 * (pa if ans == a else 1 - pa))
    out.append(dict({k: v for k, v in p.items() if k not in ("prompt", "images_local")}, target="medgemma-27b-cal",
                    model="google/medgemma-27b-it", raw_text=r["text"][:500], answer=ans, confidence=conf, parse_ok=True,
                    truncated=bool(r.get("output_cap_reached")), completion_tokens=r.get("output_tokens"),
                    prompt_tokens=r.get("input_tokens"), image_tokens=r.get("image_tokens"),
                    received_sha256=r.get("received_sha256"), max_tokens_effective=512, error=r.get("error"),
                    p_answer_option=round(pa, 4), gate_p_readable=round(g, 5), threshold=round(T[p["task"]][0], 4)))
(DST / "rows.jsonl").write_text("".join(json.dumps(x) + "\n" for x in out))
proc = json.loads((SRC / "processor.json").read_text())
proc["note"] = "medgemma-27b-cal: run-4 worker mg27b_modal.py counts config.image_token_index soft tokens directly (256/image)"
(DST / "processor.json").write_text(json.dumps(proc, indent=1))
(DST / "modal_spend.json").write_text(json.dumps({"estimated_usd": 0.25, "gpu": "H100 80GB", "basis": "share of run 4/5 (60 PFp + 124 gate calls) of ~$0.75 for runs 4 and 5", "app": "radarena-sf-medgemma27b-v2 (ephemeral, stopped)"}))
(DST / "calibration.json").write_text(json.dumps({"gate_threshold": GATE_T, "thresholds": T}, indent=1))
print("thresholds (t, n_fit, fit_acc):", T, "rows", len(out))
