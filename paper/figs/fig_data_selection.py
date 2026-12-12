"""Figure: eval v5 image dependence by LoRA training-data arm.

Reads runs/data-selection-2026-12-06/work/rep/rep_analysis.json (computed on Modal CPU;
no model calls here). Dots = seeds; bar = mean with 95% t-CI across seeds; dashed line = base.
Styled with paper/figs/pubstyle.py (scientific-figure-making house style); figsize is the printed
size (0.45 \\linewidth).

Run from the repo root:  python3 paper/figs/fig_data_selection.py
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from pubstyle import ERR_KW, LW, PALETTE, SIZES, apply_publication_style, figsize, finalize_figure

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "runs" / "_scratch" / "adversary-vs-teacher" / "rep" / "rep_analysis.json"
OUT = Path(__file__).resolve().parent

d = json.loads(SRC.read_text())
arms = [a for a in ["visible", "matched", "random", "abstain", "teacher", "adversary"] if a in d["arms"]]
names = {"visible": "Visible", "matched": "Matched mix", "random": "Random", "abstain": "Visible + abstain",
         "teacher": "Teacher", "adversary": "Adversary"}
base = d["arms"]["base"]["eval_v5"]["image_dependence"]["mean"]

apply_publication_style()
fig, ax = plt.subplots(figsize=figsize(0.45, 1.75))
ax.axhline(base, color=PALETTE["grey_dark"], ls="--", lw=LW["ref"], zorder=1)
ax.text(len(arms) - 0.5, base + 0.12, "base (no LoRA)", ha="right", va="bottom", fontsize=SIZES["annot"],
        color=PALETTE["grey_dark"])
for i, a in enumerate(arms):
    s = d["arms"][a]["eval_v5"]["image_dependence"]
    m = s["mean"]; vals = s.get("values", [m])
    xs = [i + (j - (len(vals) - 1) / 2) * 0.07 for j in range(len(vals))]
    ax.scatter(xs, vals, s=7, color=PALETTE["grey_mid"], edgecolor="none", alpha=0.8, zorder=2)
    if s["n"] > 1 and s.get("ci95") and None not in s["ci95"]:
        lo, hi = s["ci95"]
        ax.errorbar(i + 0.22, m, yerr=[[m - lo], [hi - m]], fmt="o", ms=3.2, color=PALETTE["blue_main"],
                    mec="black", mew=0.4, zorder=3, **{**ERR_KW, "ecolor": PALETTE["blue_main"], "capsize": 1.5})
    else:
        ax.plot(i + 0.22, m, "o", ms=3.2, color=PALETTE["blue_main"], mec="black", mew=0.4, zorder=3)
    ax.text(i, -0.95, f"n={s['n']}", ha="center", va="top", fontsize=6, color=PALETTE["grey_dark"])
ax.set_xticks(range(len(arms)))
# staggered two-row tick labels so long names do not collide at 0.45 \linewidth
ax.set_xticklabels([("\n" if i % 2 else "") + names[a] for i, a in enumerate(arms)], fontsize=6.5,
                   linespacing=1.05)
ax.set_xlim(-0.5, len(arms) - 0.5)
top = max(max(d["arms"][a]["eval_v5"]["image_dependence"].get("values", [0]) + list(d["arms"][a]["eval_v5"]["image_dependence"].get("ci95") or [0])) for a in arms)
ax.set_ylim(-1.5, top + 0.5)
ax.set_ylabel("Image dependence on eval v5\n(true − decoy margin, nats)", fontsize=7)
finalize_figure(fig, OUT / "fig_data_selection", formats=["pdf", "png"], pad=0.2)
print("wrote", [str(OUT / f"fig_data_selection.{e}") for e in ("pdf", "png")])
