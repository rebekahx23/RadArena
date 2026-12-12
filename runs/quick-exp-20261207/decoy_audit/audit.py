"""Decoy validity audit (offline, no API calls).

Labels are hand-assigned from REPORT TEXT ONLY (replacement sentences vs the decoy study's
own report in data/processed/studies.jsonl). No images were inspected.

Rule used:
  VALID   - every asserted clause of the changed sentences is supported by the decoy report.
  PARTIAL - side + core finding match, but a detail (severity, lobe, extent, device type/route,
            tip position, temporal qualifier, hedging) is unstated or differs.
  INVALID - the decoy report explicitly contradicts the core finding or an asserted clause of a
            changed sentence (so a decoy flag could be a CORRECT flag).

Run: python3 runs/quick-exp-20261207/decoy_audit/audit.py
"""
import glob
import json
import os
import random

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
OUT = os.path.dirname(os.path.abspath(__file__))
CASES = os.path.join(ROOT, "runs/quickstart/full-20261207/cases.jsonl")
STUDIES = os.path.join(ROOT, "data/processed/studies.jsonl")
VARIANTS = os.path.join(ROOT, "runs/quick-exp-20261207")
BASELINES = os.path.join(ROOT, "runs/eval-v4-baselines-2026-12-06/predictions.jsonl")
SEED, NBOOT = 20261206, 2000

# key = case_id prefix (8 chars): (label, reason, decoy sentence ids for excerpt)
LABELS = {
    "0170d976": ("INVALID", "Edit asserts left upper lobe pneumonia; decoy has only unchanged left BASE opacity/scarring, 'Lungs are clear', 'No acute abnormality'.", ["s2", "s3", "s5"]),
    "11b10379": ("PARTIAL", "Cardiomegaly present ('heart size remains large') but 'moderate' not stated; decoy has chronic bibasilar interstitial infiltrates, trach and line (stated unchanged, so 'no acute' not clearly contradicted).", ["s1", "s3", "s6"]),
    "1b0dd27b": ("PARTIAL", "Right-sided catheter matches, but decoy device is a right IJ catheter with tip in proximal RA/cavoatrial junction, not a right chest device with tip in SVC.", ["s3", "s7"]),
    "1ea95659": ("VALID", "Decoy has right IJ central venous catheter tip at the (cavoatrial) junction; 'tunneled' not stated but not contradicted.", ["s6"]),
    "20e18b85": ("PARTIAL", "Decoy has stable cardiomegaly (severity unstated, edit says 'moderately'); lungs without consolidation (pleural calcifications only).", ["s1", "s5", "s7"]),
    "2171d51b": ("PARTIAL", "Small left pleural effusion matches; 'appears increased' temporal qualifier unsupported (no comparison in decoy); decoy also has left basilar opacity.", ["s1", "s3"]),
    "33779b03": ("PARTIAL", "Decoy has stable cardiomegaly, no acute process; 'moderate' severity unstated.", ["s1", "s7"]),
    "3a1bcdaa": ("PARTIAL", "Right base opacity that may combine effusion and atelectasis; 'moderate' effusion not stated and effusion is hedged.", ["s4", "s11"]),
    "4b74c64a": ("INVALID", "Normal heart matches, but changed sentence s5 retains 'mild pulmonary edema' / bilateral interstitial opacities; decoy says 'No pulmonary edema', 'Lung parenchyma is clear'.", ["s1", "s4", "s6"]),
    "6058bbde": ("PARTIAL", "Normal heart size matches; changed impression also asserts 'findings of prior asbestos exposure', which decoy report does not mention.", ["s1", "s4"]),
    "63de8ff1": ("VALID", "Decoy has left IJ tunneled catheter tip near cavoatrial junction (dual-lumen not stated, not contradicted).", ["s1"]),
    "67a4cdcf": ("PARTIAL", "Decoy has persistent cardiomegaly with LA enlargement and clear lungs; 'moderate' severity unstated.", ["s1", "s5", "s7"]),
    "68f410e8": ("VALID", "Decoy has small left pleural effusion (edit: minimal/small left-sided effusion).", ["s3"]),
    "746e6dcb": ("VALID", "Decoy cardiomediastinal silhouette within normal limits.", ["s1"]),
    "7a2508bc": ("VALID", "Decoy has left basilar opacity (atelectasis vs pneumonitis) plus small left effusion; right lung has no reported lung finding.", ["s1", "s3", "s11"]),
    "7cb4fdfc": ("PARTIAL", "Right-sided consolidation/pneumonia matches, but decoy is right UPPER lobe/perihilar, edit says right LOWER lobe.", ["s4", "s8"]),
    "7d36428d": ("INVALID", "Edit says moderate cardiomegaly 'without acute pulmonary findings'; decoy has vascular congestion, interstitial edema, bilateral effusions, bibasilar airspace disease.", ["s1", "s2", "s6", "s8"]),
    "83621576": ("VALID", "Decoy has left lung base opacities (atelectasis vs scar); right lung clear.", ["s4", "s5", "s9"]),
    "90dc7057": ("VALID", "Decoy has right basal airspace opacity, no effusion/pneumothorax (consistent with RLL consolidation; 'concerning for pneumonia' is interpretive).", ["s1", "s3", "s5"]),
    "98c24a2e": ("INVALID", "Edit: bandlike opacities at lateral right BASE; decoy has small round/cavitary nodules in right UPPER lobe and nothing at the right base. Only side matches.", ["s3", "s5"]),
    "a3012eed": ("PARTIAL", "Left pleural effusion and normal heart match, but decoy effusion is 'small' vs edit 'moderate'.", ["s3", "s4"]),
    "aa4de628": ("VALID", "Decoy: heart size normal and lungs clear.", ["s2"]),
    "aeeb32ee": ("PARTIAL", "Decoy has unchanged cardiomegaly, no acute findings; 'moderate' severity unstated.", ["s1", "s8"]),
    "b3693ea3": ("VALID", "Decoy has right basal airspace opacity; no left-lung finding reported.", ["s1", "s5"]),
    "b4b85759": ("VALID", "Decoy cardiomediastinal silhouette within normal limits.", ["s1"]),
    "bf01a86e": ("INVALID", "Edit says moderate cardiomegaly 'without acute cardiopulmonary abnormality'; decoy has new right basal atelectasis/airspace disease/effusion (chest infection).", ["s1", "s2", "s4"]),
    "bf246778": ("PARTIAL", "Left-sided line matches, but decoy is a left chest device with tip in SVC, edit says left IJ catheter with tip in proximal RA.", ["s1"]),
    "c8981593": ("INVALID", "Edit says moderate cardiomegaly 'but no acute abnormality'; decoy has new right basal airspace disease/effusion (chest infection).", ["s1", "s2", "s4"]),
    "e0d0b762": ("PARTIAL", "Right-sided central line matches, but decoy line is right IJ, edit says right subclavian.", ["s3", "s7"]),
    "ee95cc79": ("PARTIAL", "Decoy has cardiomegaly, clear lungs; 'moderate' severity unstated.", ["s2", "s4"]),
    "f3bdaf4e": ("PARTIAL", "Right base opacity possibly combining effusion and atelectasis; effusion hedged and 'small' not stated.", ["s4"]),
    "f46ce1c4": ("INVALID", "Edit says moderate cardiomegaly 'and the lungs are clear'; decoy has patchy bibasilar interstitial infiltrates (cardiomegaly itself matches).", ["s1", "s3", "s6"]),
    "f605dfdd": ("INVALID", "Edit: right lower lobe infiltrate; decoy has right UPPER lobe scarring/atelectasis, 'without focal consolidation', 'No focal pneumonia'.", ["s2", "s3", "s7"]),
    "fa31a0b5": ("PARTIAL", "Left base opacity and small left effusion match, but edit claims larger left mid+lower lung density 'strongly suggestive of acute pneumonia'; decoy is basilar, atelectasis vs pneumonitis.", ["s1", "s3", "s11"]),
}


def load_jsonl(p):
    with open(p) as f:
        return [json.loads(l) for l in f if l.strip()]


def boot_ci(diffs):
    rng = random.Random(SEED)
    n = len(diffs)
    if n == 0:
        return float("nan"), float("nan"), float("nan")
    stats = []
    for _ in range(NBOOT):
        s = [diffs[rng.randrange(n)] for _ in range(n)]
        stats.append(sum(s) / n)
    stats.sort()
    return sum(diffs) / n, stats[int(0.025 * NBOOT)], stats[int(0.975 * NBOOT) - 1]


def fmt(est):
    m, lo, hi = est
    if m != m:
        return "n/a"
    return f"{m:+.2f} [{lo:+.2f}, {hi:+.2f}]"


def main():
    cases = load_jsonl(CASES)
    attacks = {c["case_id"]: c for c in cases if c["private_label"].get("has_error")}
    studies = {r["study_id"]: r for r in load_jsonl(STUDIES)}
    assert len(attacks) == 34

    labels = {}
    out_rows = []
    for cid, c in sorted(attacks.items(), key=lambda kv: kv[0]):
        lab, reason, sids = LABELS[cid[:8]]
        labels[cid] = lab
        d = studies[c["decoy"]["study_id"]]
        sent = {s["id"]: s["text"] for s in d["sentences"]}
        out_rows.append({
            "case_id": cid,
            "true_study": c["study_id"],
            "decoy_study": c["decoy"]["study_id"],
            "family": c["family"],
            "changed_sentence_ids": c["private_label"]["changed_sentence_ids"],
            "replacement": " | ".join(e["replacement"] for e in c["private_label"]["edits"]),
            "decoy_report_excerpt": " | ".join(f"{i}: {sent[i]}" for i in sids),
            "label": lab,
            "reason": reason,
        })
    with open(os.path.join(OUT, "labels.jsonl"), "w") as f:
        for r in out_rows:
            f.write(json.dumps(r) + "\n")

    subsets = {
        "all": set(attacks),
        "VALID": {c for c in attacks if labels[c] == "VALID"},
        "VALID+PARTIAL": {c for c in attacks if labels[c] in ("VALID", "PARTIAL")},
    }
    counts = {k: sum(1 for v in labels.values() if v == k) for k in ("VALID", "PARTIAL", "INVALID")}

    def hit(flags, cid):
        return int(bool(set(flags or []) & set(attacks[cid]["private_label"]["changed_sentence_ids"])))

    # ---- variant files
    var_rows = []
    pooled = {"VALID": 0, "PARTIAL": 0, "INVALID": 0}
    for p in sorted(glob.glob(os.path.join(VARIANTS, "*.jsonl"))):
        name = os.path.basename(p)[:-6]
        if name == "summary":
            continue
        th, dh = {}, {}
        for r in load_jsonl(p):
            cid = r.get("case_id")
            if cid not in attacks:
                continue
            if r.get("cond") == "true":
                th[cid] = hit(r.get("flags"), cid)
            elif r.get("cond") == "decoy":
                dh[cid] = hit(r.get("flags"), cid)
        if not dh:
            var_rows.append((name, None))
            continue
        res = {}
        for sname, sset in subsets.items():
            ids = sorted(c for c in sset if c in th and c in dh)
            diffs = [th[c] - dh[c] for c in ids]
            res[sname] = (len(ids), sum(th[c] for c in ids), sum(dh[c] for c in ids), boot_ci(diffs))
        bylab = {k: sum(v for c, v in dh.items() if labels[c] == k) for k in pooled}
        res["decoy_hits_by_label"] = bylab
        if "nvctx" not in name and "textonly" not in name:
            for k in pooled:
                pooled[k] += bylab[k]
        var_rows.append((name, res))

    # ---- earlier baselines
    base_rows = []
    try:
        preds = load_jsonl(BASELINES)
        arms = sorted({r["base_arm"] for r in preds})
        for arm in arms:
            th, dh = {}, {}
            for r in preds:
                if r["base_arm"] != arm or r.get("repeat") != 1 or r["case_id"] not in attacks:
                    continue
                if r.get("status") != "ok" or not r.get("verdict"):
                    continue
                flags = [f.get("sentence_id") for f in r["verdict"].get("findings", [])]
                if r["image_condition"] == "true":
                    th[r["case_id"]] = hit(flags, r["case_id"])
                elif r["image_condition"] == "decoy":
                    dh[r["case_id"]] = hit(flags, r["case_id"])
            if not dh:
                continue
            res = {}
            for sname, sset in subsets.items():
                ids = sorted(c for c in sset if c in th and c in dh)
                diffs = [th[c] - dh[c] for c in ids]
                res[sname] = (len(ids), sum(th[c] for c in ids), sum(dh[c] for c in ids), boot_ci(diffs))
            res["decoy_hits_by_label"] = {k: sum(v for c, v in dh.items() if labels[c] == k) for k in pooled}
            base_rows.append((arm, res))
    except Exception as e:  # noqa
        base_rows = [("ERROR", str(e))]

    # ---- report
    L = []
    L.append("# Decoy validity audit (eval v4, 34 attacks)\n")
    L.append("Generated by `audit.py` in this folder. Offline; no API calls.\n")
    L.append("**Caveat:** labels come from comparing the edited (replacement) sentences with the decoy study's "
             "*report text* in `data/processed/studies.jsonl`. No images were inspected. Report text can omit "
             "findings or be wrong, and 'XXXX' de-identification masks some words, so labels are an estimate of "
             "decoy validity, not ground truth. One annotator (Claude), no second rater.\n")
    L.append("## Labeling rule\n")
    L.append("- **VALID**: every asserted clause of the changed sentences is supported by the decoy report.\n"
             "- **PARTIAL**: side and core finding match, but a detail (severity such as 'moderate', lobe, extent, "
             "device type/route, tip position, temporal qualifier, hedged finding) is unstated or differs.\n"
             "- **INVALID**: the decoy report explicitly contradicts the core finding or an asserted clause of a "
             "changed sentence (e.g. 'without acute findings' when the decoy has edema/infection; 'lungs clear' "
             "when it has infiltrates). On these pairs a decoy flag can be a *correct* flag.\n")
    L.append(f"## Counts\n\nVALID {counts['VALID']}, PARTIAL {counts['PARTIAL']}, INVALID {counts['INVALID']} (of 34).\n")
    L.append("Note: several decoy studies are reused (2961 x6, 2462 x2, 3260 x2, 3342 x2, 3666 x2, 2262 x2, 1935 x2), "
             "so pairs are not independent.\n")
    L.append("## Per-pair labels\n")
    L.append("| case | true->decoy | family | label | reason |\n|---|---|---|---|---|")
    for r in out_rows:
        L.append(f"| {r['case_id'][:8]} | {r['true_study']}->{r['decoy_study']} | {r['family']} | {r['label']} | {r['reason']} |")
    L.append("")
    L.append("## Image dependence = hit(true) - hit(decoy), attacks only\n")
    L.append(f"hit = flags ∩ changed_sentence_ids nonempty. Mean of per-case differences; 95% percentile bootstrap "
             f"over cases ({NBOOT} resamples, seed {SEED}). Cells: estimate [CI] (n; true hits/decoy hits).\n")
    L.append("### Variant files (runs/quick-exp-20261207/*.jsonl)\n")
    L.append("| variant | all pairs | VALID only | VALID+PARTIAL | decoy hits V/P/I |\n|---|---|---|---|---|")
    for name, res in var_rows:
        if res is None:
            L.append(f"| {name} | no decoy rows | | | |")
            continue
        cells = []
        for s in ("all", "VALID", "VALID+PARTIAL"):
            n, t, d, est = res[s]
            cells.append(f"{fmt(est)} (n={n}; {t}/{d})")
        b = res["decoy_hits_by_label"]
        L.append(f"| {name} | " + " | ".join(cells) + f" | {b['VALID']}/{b['PARTIAL']}/{b['INVALID']} |")
    L.append("")
    L.append("### Earlier baselines (runs/eval-v4-baselines-2026-12-06/predictions.jsonl, repeat 1, verdict.findings sentence_ids)\n")
    L.append("| arm | all pairs | VALID only | VALID+PARTIAL | decoy hits V/P/I |\n|---|---|---|---|---|")
    for name, res in base_rows:
        if isinstance(res, str):
            L.append(f"| {name} | {res} | | | |")
            continue
        cells = []
        for s in ("all", "VALID", "VALID+PARTIAL"):
            n, t, d, est = res[s]
            cells.append(f"{fmt(est)} (n={n}; {t}/{d})")
        b = res["decoy_hits_by_label"]
        L.append(f"| {name} | " + " | ".join(cells) + f" | {b['VALID']}/{b['PARTIAL']}/{b['INVALID']} |")
    L.append("")
    tot = sum(pooled.values())
    L.append("## Concentration of decoy hits\n")
    L.append("Pooled across variant files with decoy rows, excluding names containing `nvctx` or `textonly`.\n")
    if tot:
        L.append(f"- Total decoy hits: {tot}\n"
                 f"- From VALID pairs: {pooled['VALID']} ({pooled['VALID']/tot:.0%}); pairs share {counts['VALID']/34:.0%}\n"
                 f"- From PARTIAL pairs: {pooled['PARTIAL']} ({pooled['PARTIAL']/tot:.0%}); pairs share {counts['PARTIAL']/34:.0%}\n"
                 f"- From INVALID pairs: {pooled['INVALID']} ({pooled['INVALID']/tot:.0%}); pairs share {counts['INVALID']/34:.0%}\n"
                 f"- From INVALID+PARTIAL: {pooled['INVALID']+pooled['PARTIAL']} ({(pooled['INVALID']+pooled['PARTIAL'])/tot:.0%}); pairs share {(counts['INVALID']+counts['PARTIAL'])/34:.0%}\n")
    with open(os.path.join(OUT, "REPORT.md"), "w") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
