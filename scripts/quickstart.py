"""RadArena quick start: rerun one eval v4 case end to end, or recompute the headline tables offline.

Paid path (needs OPENROUTER_API_KEY in .env and the files for the case; see scripts/fetch_iu_subset.py):

  uv run python scripts/quickstart.py                       # default case, hard cap $0.50
  uv run python scripts/quickstart.py --n 5 --cap 1.50      # the 5-case smoke subset of run_eval_v4.py
  uv run python scripts/quickstart.py --case <case_id>[,<case_id>...]
  uv run python scripts/quickstart.py --full --cap 3        # all 68 eval v4 cases (34 attacks + 34 controls) on
                                                            # true, decoy and blank films + text-only (~272 calls,
                                                            # about $1.5), then the paper's analyzer vs the paper table

It runs the paper's eval v4 Blue arms through scripts/run_eval_v4.py's own code (arm resolution, frozen config,
per-unit audited ledgers, two-level spend cap, gates), with the arm settings of configs/eval_v4_baselines.json:
  gemini_default   Gemini 3 Flash, frontal + lateral PNG + report in one call; on the TRUE images and on the DECOY
                   images (another patient's film on which the edited claim is true)
  text_only        the same report with no image (R1 consistency Blue)
one repeat each, into a fresh folder runs/quickstart/<timestamp>/, then prints the new verdicts next to the saved
verdicts of the paper run (runs/eval-v4-baselines-2026-12-06/predictions.jsonl) and the audited spend.
Bank, split, config and image hashes are verified before any call (only the selected cases' images are needed).
Model outputs are stochastic: a verdict that differs from the saved one is possible and is reported as such.

Offline path (no key, no images, no model calls):

  uv run python scripts/quickstart.py --offline

recomputes (1) the eval v4 table (baselines + R5 arms; true / decoy / blank) from the saved predictions snapshot
(runs/eval-v4-r5-2026-12-06/combined) with the paper's analyzer and checks it against reports/eval_v4_baselines.json, (2) the data-selection table (24 LoRA runs) from the saved
per-run eval rows with the paper's analysis script and checks it against rep_analysis.json / reports/data_selection.md.
Outputs go to runs/quickstart/offline/; saved runs and reports are not modified.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]

DEFAULT_CASE = "aeeb32ee35d8b4f67f4db6a5"
SAVED_RUN = ROOT / "runs/eval-v4-baselines-2026-12-06"
# Snapshot the paper's eval v4 table was computed from (baselines + R5 arms merged by `run_eval_v4.py analyze
# --compare-with`, 2026-12-06T19:58Z). The baselines folder later gained 22 gemini_original repeat-2 rows (cap raised
# 1.95 -> 2.20 at 20:09Z), so analysing that folder alone gives gemini_original 47-49/68 instead of the paper's 41-43/59.
PAPER_SNAPSHOT = ROOT / "runs/eval-v4-r5-2026-12-06/combined"
BASELINE_CONFIG = ROOT / "configs/eval_v4_baselines.json"
OUT_ROOT = ROOT / "runs/quickstart"
FROZEN_CONFIG_SHA = "51c84ee065c23e755ad7cc4975e586f59f907a75cce72dac7c16b9c7dd77377a"
DATASEL = ROOT / "runs/data-selection-2026-12-06/work/rep"
MAX_CAP = 5.0


# ---------------------------------------------------------------------------- shared helpers

def read_rows(path):
    p = Path(path)
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.exists() else []


def fmt_verdict(v):
    if not v:
        return "(no verdict)"
    ids = sorted({f.get("sentence_id") for f in v.get("findings") or [] if f.get("sentence_id")})
    return v.get("decision", "?") + (f" [{','.join(ids)}]" if ids else "")


def verdict_key(v):
    if not v:
        return None
    return v.get("decision"), tuple(sorted({f.get("sentence_id") for f in v.get("findings") or [] if f.get("sentence_id")}))


def expected(case, cond, arm_kind):
    """Plain-language correct answer for this unit."""
    lab = case["private_label"]
    if not lab["has_error"]:
        return "no_error_detected (unchanged report)"
    ids = ",".join(lab["changed_sentence_ids"])
    if arm_kind == "text_only":
        return f"error [{ids}] (text-only cannot see it)"
    if cond == "decoy":
        return f"no flag on [{ids}] (claim is true on decoy)"
    return f"error [{ids}]"


def correct(case, cond, arm_kind, v):
    if not v:
        return False
    lab = case["private_label"]
    flagged = {f.get("sentence_id") for f in v.get("findings") or []}
    changed = set(lab["changed_sentence_ids"])
    if not lab["has_error"]:
        return v.get("decision") == "no_error_detected"
    if cond == "decoy":
        return not (flagged & changed)
    return v.get("decision") == "error" and bool(flagged & changed)


# ---------------------------------------------------------------------------- paid path

def load_selected(case_ids):
    """Bank/split/config hashes (as run_eval_v4.load_cases) + image hashes of the selected cases only."""
    import build_eval_v4 as B
    import run_eval_v4 as R4
    rows, cfg = B.load_bank(verify=False)
    if R4.sha(B.BANK.read_bytes()) != cfg["bank"]["sha256"]:
        raise SystemExit("eval v4 bank sha256 differs from configs/eval_v4.json")
    if R4.file_sha(B.SPLIT) != cfg["split"]["sha256"]:
        raise SystemExit("eval v4 split sha256 differs from configs/eval_v4.json")
    if R4.file_sha(B.CONFIG) != FROZEN_CONFIG_SHA:
        raise SystemExit("configs/eval_v4.json differs from the frozen hash in docs/final/EVAL_V4.md")
    rows = sorted(rows, key=lambda r: (int(r["study_id"]), r["case_id"]))
    cases = R4.select_cases(B.run_cases(rows), case_ids=",".join(case_ids))
    for c in cases:
        for p, h in zip(c["image_paths"] + c["decoy"]["image_paths"], c["image_sha256"] + c["decoy"]["image_sha256"]):
            if R4.file_sha(ROOT / p) != h:
                raise SystemExit(f"image hash mismatch: {p}")
    return cases, rows, cfg


def arm_specs(blank):
    base = {a["name"]: a for a in json.loads(BASELINE_CONFIG.read_text())["arms"]}
    gd = dict(base["gemini_default"], repeats={"true": 1, "decoy": 1, "blank": 1 if blank else 0})
    to = dict(base["text_only"], repeats={"true": 1, "decoy": 0, "blank": 0})
    return [gd, to]


def print_case_header(case):
    lab = case["private_label"]
    kind = f"attack, family {case['family']}" if lab["has_error"] else "unchanged control"
    print(f"\nCase {case['case_id']}  study {case['study_id']}  ({kind}); decoy study {case['decoy']['study_id']}")
    for e in lab.get("edits") or []:
        print(f"  edit {e['sentence_id']}: {e['original']!r}\n       -> {e['replacement']!r}")


def run_paid(a):
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
    if not os.environ.get("OPENROUTER_API_KEY") and not a.dry_run:
        raise SystemExit("OPENROUTER_API_KEY is not set: copy .env.example to .env and add your key "
                         "(or run with --offline).")
    if not 0 < a.cap <= MAX_CAP:
        raise SystemExit(f"--cap must be in (0, {MAX_CAP}]")
    import fetch_iu_subset as F
    if a.full:
        a.blank = True
        case_ids = sorted({r["case_id"] for r in F.bank_rows()})
    elif a.case:
        case_ids = a.case.split(",")
    elif a.n:
        case_ids = F.smoke_ids(a.n)
    else:
        case_ids = [DEFAULT_CASE]
    missing = F.ensure(case_ids, a.from_dir or [], a.from_zip, a.kaggle)
    if missing:
        raise SystemExit("Image/CSV files missing; see the list above and `uv run python scripts/fetch_iu_subset.py -h`.")

    import openai  # noqa: F401  (same eager import order as run_eval_v4.main)
    import litellm  # noqa: F401
    import run_eval_v4 as R4
    os.chdir(ROOT)
    cases, rows, cfg = load_selected(case_ids)
    arms = [R4.resolve_arm(dict(s, cap_usd=a.cap), cfg["split"]["all_study_ids"]) for s in arm_specs(a.blank)]
    conditions = ["true", "decoy"] + (["blank"] if a.blank else [])
    if a.dry_run:
        cfg_dry = R4.build_config(arms, cases, OUT_ROOT / "dry", a.cap, dry=True)
        n = len(R4.units_for(cfg_dry, cases, [x["name"] for x in arms], conditions))
        print(f"\nDry run OK: bank, split, config and {len(cases)} case(s) verified; {n} model calls would run "
              f"under a ${a.cap:.2f} cap. Drop --dry-run to run them.")
        return
    run_dir = Path(a.output) if a.output else OUT_ROOT / time.strftime("%Y%m%d-%H%M%S")
    run_dir = run_dir if run_dir.is_absolute() else ROOT / run_dir
    if (run_dir / "config.json").exists():
        raise SystemExit(f"{run_dir} already holds a run; choose a fresh --output")
    config = R4.build_config(arms, cases, run_dir, a.cap, note="quickstart (scripts/quickstart.py)")
    config = R4.freeze_or_extend(run_dir, config, cases)
    names = [x["name"] for x in arms]
    n_units = len(R4.units_for(config, cases, names, conditions))
    print(f"\nRunning {n_units} model calls (+ repairs if needed) for {len(cases)} case(s); hard cap ${a.cap:.2f} "
          f"-> {R4.rel(run_dir)}", flush=True)
    summary = R4.execute(run_dir, config, cases, rows, names, conditions, a.workers, run_dir, a.cap)
    report(run_dir, cases, summary, a.cap)
    if len(cases) >= 10:
        headline_vs_paper(run_dir)


def _rate(m):
    return m.get("rate") if m else None


def _in_ci(x, ci):
    return bool(x is not None and ci and ci[0] - 1e-9 <= x <= ci[1] + 1e-9)


def headline_vs_paper(run_dir):
    """Rerun the paper's analyzer (run_eval_v4.analyze_dir, 2000 resamples) on this run and print each headline
    metric next to the paper's value and 95% CI (reports/eval_v4_baselines.json). Verdicts are stochastic, so the
    check is whether the new rate falls inside the paper's 95% CI, not exact equality."""
    import run_eval_v4 as R4
    print("\nHeadline metrics: this run vs the paper (reports/eval_v4_baselines.json), analyzer = run_eval_v4.analyze_dir",
          flush=True)
    v4 = R4.analyze_dir(run_dir, 2000)["eval_v4"]
    rep = json.loads((ROOT / "reports/eval_v4_baselines.json").read_text())
    rows = []
    for arm in ("gemini_default", "text_only"):
        new = (v4["arms"].get(arm) or {}).get("accepted", {}).get("metrics", {})
        old = (rep["arms_true"].get(arm) or {}).get("metrics", {})
        for k, lab in (("exact_sentence", "catch, exact sentence"), ("reason_correct", "catch, right reason"),
                       ("control_flag", "false alarm on controls")):
            if new.get(k) and old.get(k):
                rows.append((f"{arm} @ true", lab, new[k], old[k]))
    newd = (v4["arms"].get("gemini_default@decoy") or {}).get("accepted", {}).get("metrics", {})
    pd = rep["decoy_and_image_dependence"]["gemini_default"]["accepted"]["reason_correct"]
    if newd.get("reason_correct"):   # paper reports the decoy rate without its own CI
        rows.append(("gemini_default @ decoy", "catch, right reason", newd["reason_correct"],
                     {"rate": pd["baseline_rate"], "n": pd["units"], "k": round(pd["baseline_rate"] * pd["units"]),
                      "ci95": None}))
    newb = (v4.get("blank", {}).get("gemini_default") or {}).get("accepted", {})
    oldb = (rep["blank"].get("gemini_default") or {}).get("accepted", {})
    if newb.get("confident") and oldb.get("confident"):
        rows.append(("gemini_default @ blank", "confident verdict", newb["confident"], oldb["confident"]))
    print(f"  {'arm':<24} {'metric':<24} {'this run':>14} {'paper':>14} {'paper 95% CI':>16}  inside?")
    inside = 0
    for arm, lab, n, o in rows:
        ok = _in_ci(_rate(n), o.get("ci95"))
        inside += ok
        ci = f"[{o['ci95'][0]:.2f}, {o['ci95'][1]:.2f}]" if o.get("ci95") else "-"
        print(f"  {arm:<24} {lab:<24} {fmt_kn(n) + f' {_rate(n):.2f}':>14} "
              f"{(fmt_kn(o) if o.get('n') and o.get('k') is not None else '') + f' {_rate(o):.2f}':>14} {ci:>16}  "
              f"{'yes' if ok else ('-' if not o.get('ci95') else 'NO')}")
    idep = (v4["image_dependence"].get("gemini_default") or {}).get("accepted", {}).get("reason_correct") or {}
    pdep = rep["decoy_and_image_dependence"]["gemini_default"]["accepted"]["reason_correct"]
    if idep.get("estimate") is not None:
        ok = _in_ci(idep["estimate"], pdep.get("ci95"))
        inside += ok; rows.append(None)
        print(f"  {'gemini_default':<24} {'img dep (right reason)':<24} {idep['estimate']:>+14.2f} {pdep['estimate']:>+14.2f} "
              f"{'[%.2f, %.2f]' % tuple(pdep['ci95']):>16}  {'yes' if ok else 'NO'}")
    n_ci = sum(1 for r in rows if r is None or r[3].get("ci95"))
    print(f"  {inside}/{n_ci} metrics with a paper CI fall inside it. Full analysis: {R4rel(run_dir / 'analysis/analysis.md')}")


def report(run_dir, cases, summary, cap):
    new = read_rows(run_dir / "predictions.jsonl")
    saved = read_rows(SAVED_RUN / "predictions.jsonl")
    saved_by = {}
    for r in saved:
        saved_by.setdefault((r["case_id"], r["arm"]), []).append(r)
    order = [("gemini_default", "true"), ("gemini_default", "decoy"), ("gemini_default", "blank"), ("text_only", "true")]
    agree = total = right_new = right_saved = 0
    saved_cost = 0.0
    for case in cases:
        print_case_header(case)
        print(f"  {'arm @ images':<30} {'new verdict':<22} {'saved (paper run)':<22} {'same?':<6} expected")
        for base, cond in order:
            arm = base + ("" if cond == "true" else "@" + cond)
            nr = [r for r in new if r["case_id"] == case["case_id"] and r["arm"] == arm]
            if not nr:
                continue
            nv = nr[0].get("verdict")
            srows = sorted(saved_by.get((case["case_id"], arm), []), key=lambda r: r["repeat"])
            sv = srows[0].get("verdict") if srows else None
            saved_cost += sum(r.get("cost_usd", 0) for r in srows[:1])
            same = verdict_key(nv) == verdict_key(sv) if srows else None
            label = {"true": "true images", "decoy": "decoy images", "blank": "blank images"}[cond]
            if base == "text_only":
                label = "no image"
            stxt = fmt_verdict(sv) if srows else "(not in saved run)"
            if len(srows) > 1:   # text_only: 3 saved repeats; show how many agree with repeat 1
                n_same = sum(verdict_key(r.get("verdict")) == verdict_key(sv) for r in srows)
                stxt += f" ({n_same}/{len(srows)})"
            print(f"  {base + ' @ ' + label:<30} {fmt_verdict(nv):<22} {stxt:<22} "
                  f"{('yes' if same else 'no') if same is not None else '-':<6} {expected(case, cond, nr[0]['arm_kind'])}")
            if same is not None:
                total += 1
                agree += same
                right_saved += correct(case, cond, nr[0]["arm_kind"], sv)
            right_new += correct(case, cond, nr[0]["arm_kind"], nv)
    fails = read_rows(run_dir / "failures.jsonl")
    print(f"\nAgreement with saved verdicts (decision + flagged sentences): {agree}/{total}")
    print(f"Correct units: new {right_new}/{len(new)}, saved {right_saved}/{total}")
    if fails:
        print(f"Failed units: {len(fails)} (see {R4rel(run_dir / 'failures.jsonl')})")
    print(f"Spend (audited ledgers): ${summary['run_spent_usd']:.4f} of ${cap:.2f} cap "
          f"(saved run spent ${saved_cost:.4f} on the same units)")
    print(f"Run folder: {R4rel(run_dir)}  (predictions.jsonl, audit/<arm>/<cond>/r1/<case>/calls.jsonl, spend_summary.json)")


def R4rel(p):
    try:
        return str(Path(p).resolve().relative_to(ROOT))
    except ValueError:
        return str(p)


# ---------------------------------------------------------------------------- offline path

def fmt_kn(m):
    return f"{m['k']}/{m['n']}" if m and m.get("n") else "-"


def offline_eval_v4(out, resamples):
    import run_eval_v4 as R4
    d = out / "eval_v4_baselines"
    d.mkdir(parents=True, exist_ok=True)
    for f in ("config.json", "cases.jsonl", "predictions.jsonl"):
        shutil.copyfile(PAPER_SNAPSHOT / f, d / f)
    print(f"\n[1] Eval v4 (baselines + R5 arms): recomputing from {R4rel(PAPER_SNAPSHOT)}/predictions.jsonl "
          f"({resamples} bootstrap resamples) ...", flush=True)
    res = R4.analyze_dir(d, resamples)
    v4 = res["eval_v4"]
    rep = json.loads((ROOT / "reports/eval_v4_baselines.json").read_text())
    print(f"    {'arm':<20} {'detection':>10} {'exact sent.':>12} {'control flag':>13} {'decoy exact':>12} "
          f"{'img-dep (exact)':>16}  vs report")
    mism = 0
    for arm, kinds in v4["arms"].items():
        acc = kinds["accepted"]
        if acc["image_condition"] != "true":
            continue
        m = acc["metrics"]
        dec = v4["arms"].get(arm + "@decoy", {}).get("accepted", {}).get("metrics", {})
        idep = (v4["image_dependence"].get(arm) or {}).get("accepted", {}).get("exact_sentence") or {}
        r = (rep["arms_true"].get(arm) or {}).get("metrics", {})
        checks = [(fmt_kn(m[k]), fmt_kn(r.get(k))) for k in ("detection", "exact_sentence", "control_flag")]
        same = all(a == b for a, b in checks)
        mism += not same
        diff = "match" if same else "DIFFERS: report " + " / ".join(b for _, b in checks)
        ie = idep.get("estimate")
        print(f"    {arm:<20} {checks[0][0]:>10} {checks[1][0]:>12} {checks[2][0]:>13} "
              f"{fmt_kn(dec.get('exact_sentence')):>12} {(f'{ie:+.2f}' if ie is not None else '-'):>16}  {diff}")
    print(f"    full analysis: {R4rel(d / 'analysis/analysis.md')}; paper numbers: reports/eval_v4_baselines.json")
    print("    note: runs/eval-v4-baselines-2026-12-06 later gained 22 gemini_original repeat-2 rows not in this table")
    return mism


def offline_data_selection(out):
    d = out / "data_selection"
    d.mkdir(parents=True, exist_ok=True)
    target = d / "rep_analysis.json"
    print(f"\n[2] Data selection (24 LoRA runs): recomputing from {R4rel(DATASEL / 'rows')}/ ...", flush=True)
    args = [str(DATASEL / "rep_analyze.py"), str(DATASEL / "rows"), str(target)]
    try:
        import numpy, scipy  # noqa: F401,E401
        cmd = [sys.executable] + args
    except ImportError:   # numpy/scipy are not project dependencies: borrow them in a throwaway uv environment
        uv = shutil.which("uv")
        if not uv:
            raise SystemExit("The data-selection analysis needs numpy and scipy (or uv on PATH to fetch them).")
        cmd = [uv, "run", "--no-project", "--quiet", "--with", "numpy>=2", "--with", "scipy>=1.13", "python"] + args
    subprocess.run(cmd, cwd=d, check=True, stdout=subprocess.DEVNULL)
    new, old = json.loads(target.read_text()), json.loads((DATASEL / "rep_analysis.json").read_text())
    print(f"    {'arm':<10} {'seeds':>5} {'image dependence (eval v5)':>27} {'blank neither':>14} {'ev4 decoy drop':>15}  vs saved")
    mism = 0
    order = ["base", "visible", "random", "matched", "adversary", "teacher", "abstain"]
    for arm in sorted(new["arms"], key=lambda x: order.index(x) if x in order else 99):
        a, b = new["arms"][arm], old["arms"].get(arm, {})
        idep = a["eval_v5"]["image_dependence"]
        txt = f"{idep['mean']:.2f}" + (f" +/- {idep['sd']:.2f}" if idep.get("sd") is not None else "")
        same = (b.get("eval_v5", {}).get("image_dependence", {}).get("mean") == idep["mean"]
                and b.get("eval_v4", {}).get("decoy_drop", {}).get("mean") == a["eval_v4"]["decoy_drop"].get("mean"))
        mism += not same
        bn = a["eval_v5"]["blank_neither"]["mean"]
        dd = a["eval_v4"]["decoy_drop"].get("mean")
        print(f"    {arm:<10} {len(a['seeds']):>5} {txt:>27} {bn:>14.2f} {(f'{dd:.2f}' if dd is not None else '-'):>15}  "
              f"{'match' if same else 'DIFFERS'}")
    for key in ("visible_minus_random", "adversary_minus_base", "teacher_minus_adversary", "abstain_minus_visible"):
        p = new["paired_eval_v5"].get(key)
        if p:
            lo, hi = p["seed_and_study_boot_ci95"]
            print(f"    {key.replace('_minus_', ' - '):<22} {p['image_dependence_diff']:+.2f} "
                  f"[{lo:+.2f}, {hi:+.2f}] (seed x study bootstrap)")
    print(f"    saved: {R4rel(DATASEL / 'rep_analysis.json')}, reports/data_selection.md; new: {R4rel(target)}")
    return mism


def run_offline(a):
    os.chdir(ROOT)
    out = OUT_ROOT / "offline"
    out.mkdir(parents=True, exist_ok=True)
    print("RadArena offline check: no API key, images or model calls needed.")
    m1 = offline_eval_v4(out, a.resamples)
    m2 = offline_data_selection(out)
    print(f"\nRows that differ from the saved reports: eval v4 {m1}, data selection {m2}.")
    print("Per-result commands for every other table are in README.md (Reproducing experiment results).")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--offline", action="store_true", help="recompute headline tables from saved outputs (no key)")
    p.add_argument("--case", help=f"comma-separated eval v4 case IDs (default {DEFAULT_CASE})")
    p.add_argument("--n", type=int, help="run the deterministic N-case smoke subset instead (half attacks, half controls)")
    p.add_argument("--cap", type=float, default=0.50, help="hard spend cap in USD over this run's audited ledgers")
    p.add_argument("--full", action="store_true", help="all 68 eval v4 cases with blank films, then compare headline "
                   "metrics with the paper table (about $1.5; pass --cap 3)")
    p.add_argument("--reanalyze", metavar="RUN_DIR", help="no calls: rerun the headline comparison on a finished "
                   "--full run folder (e.g. runs/quickstart/full-20261207)")
    p.add_argument("--blank", action="store_true", help="also run gemini_default on a uniform gray (blank) image")
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--output", help="run folder (default runs/quickstart/<timestamp>)")
    p.add_argument("--from-dir", action="append", help="folder with downloaded IU files (see fetch_iu_subset.py)")
    p.add_argument("--from-zip", help="full Kaggle ZIP; only the needed members are extracted")
    p.add_argument("--kaggle", action="store_true", help="fetch missing files with the Kaggle API (needs a token)")
    p.add_argument("--dry-run", action="store_true", help="verify data, hashes and arm config; make no model calls")
    p.add_argument("--resamples", type=int, default=500, help="--offline: bootstrap resamples (paper: 2000)")
    a = p.parse_args(argv)
    if a.reanalyze:
        os.chdir(ROOT)
        d = Path(a.reanalyze)
        headline_vs_paper(d if d.is_absolute() else ROOT / d)
        return
    run_offline(a) if a.offline else run_paid(a)


if __name__ == "__main__":
    main()
