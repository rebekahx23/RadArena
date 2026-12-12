"""Figure 1: eval v4 baselines under true, decoy and blank images.

Reads reports/eval_v4_baselines.json only (no model calls). Uses the repeat-1
paired slice so that true, decoy and blank rows cover the same 34 attacks and
34 controls per arm. Styled with paper/figs/pubstyle.py (scientific-figure-making house
style); figsize is the printed size (0.92 \\linewidth).

Run from the repo root:  python3 paper/figs/fig1_eval_v4_conditions.py
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from pubstyle import BAR_KW, PALETTE, SIZES, apply_publication_style, figsize, finalize_figure

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "reports" / "eval_v4_baselines.json"
OUT = Path(__file__).resolve().parent

d = json.loads(SRC.read_text())
arms = ["text_only", "gemini_default", "gemini_original", "gpt_terra"]
labels = ["Text only", "Gemini 3 Flash\n(default res.)", "Gemini 3 Flash\n(detail=original)", "GPT-6.1 Terra"]
# Printed at 0.92 \linewidth the Gemini labels collide, so the shared model name goes on a bracket below.
tick_labels = ["Text\nonly", "default\nres.", "detail=\noriginal", "GPT-6.1\nTerra"]

hit = {"true": [], "decoy": [], "blank": []}
fa = {"true": [], "decoy": [], "blank": []}
for a in arms:
    dec = d["decoy_and_image_dependence"][a]["accepted"]
    # In this JSON, comparator_rate = true images and baseline_rate = decoy images
    # (estimate = true - decoy); for control_flag_rise baseline = true, comparator = decoy.
    hit["true"].append(dec["exact_sentence"]["comparator_rate"])
    hit["decoy"].append(dec["exact_sentence"]["baseline_rate"])
    fa["true"].append(dec["control_flag_rise"]["baseline_rate"])
    fa["decoy"].append(dec["control_flag_rise"]["comparator_rate"])
    b = d["blank"].get(a)
    if b is None:
        hit["blank"].append(None)
        fa["blank"].append(None)
    else:
        hit["blank"].append(b["accepted"]["attack_exact_sentence"]["rate"])
        fa["blank"].append(b["accepted"]["control_flag"]["rate"])

colors = {"true": PALETTE["blue_main"], "decoy": PALETTE["red_2"], "blank": PALETTE["neutral"]}
names = {"true": "true image", "decoy": "decoy image", "blank": "blank image"}
apply_publication_style()
fig, axes = plt.subplots(1, 2, figsize=figsize(0.92, 1.88), sharey=True)
w = 0.26
for ax, data, title in [
    (axes[0], hit, "Attacks: edited sentence flagged"),
    (axes[1], fa, "Controls: false alarm"),
]:
    for j, cond in enumerate(["true", "decoy", "blank"]):
        xs, ys = [], []
        for i, v in enumerate(data[cond]):
            if v is not None:
                xs.append(i + (j - 1) * w)
                ys.append(v)
        ax.bar(xs, ys, w, color=colors[cond], label=names[cond], **BAR_KW)
    for i, a in enumerate(arms):
        if data["blank"][i] is None:
            ax.text(i + w, 0.02, "n/r", ha="center", va="bottom", fontsize=6.5, color=PALETTE["grey_dark"])
    ax.set_xticks(range(len(arms)))
    ax.set_xticklabels(tick_labels, fontsize=6.5, linespacing=1.0)
    tr = ax.get_xaxis_transform()
    ax.annotate("", xy=(0.75, -0.235), xytext=(2.25, -0.235), xycoords=tr, textcoords=tr,
                arrowprops={"arrowstyle": "-", "lw": 0.6, "color": PALETTE["grey_dark"], "shrinkA": 0, "shrinkB": 0})
    ax.text(1.5, -0.25, "Gemini 3 Flash", transform=tr, ha="center", va="top", fontsize=6.5)
    ax.set_title(title)
    ax.set_ylim(0, 1)
axes[0].set_ylabel("Rate (repeat 1, n = 34)")
axes[1].legend(loc="upper left")
finalize_figure(fig, OUT / "fig1_eval_v4_conditions", formats=["pdf", "png"], pad=0.2)
print("wrote", OUT / "fig1_eval_v4_conditions.pdf")
for k in hit:
    print("hit", k, [None if v is None else round(v, 3) for v in hit[k]])
    print("fa ", k, [None if v is None else round(v, 3) for v in fa[k]])
