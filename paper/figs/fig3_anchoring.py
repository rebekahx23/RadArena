"""Figure 3: image-reader anchoring on a false side claim (vision preflight check f).

Reads reports/vision_preflight.json only (no model calls). Panel: 6 effusion-side
studies with no eval v4 overlap. For each model, the share of answers equal to a
false side claim when the claim is in the prompt, against the share equal to that
side when no claim is given (blind). Styled with paper/figs/pubstyle.py
(scientific-figure-making house style); figsize is the printed size (0.55 \\linewidth).

Run from the repo root:  python3 paper/figs/fig3_anchoring.py
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from pubstyle import LW, PALETTE, SIZES, apply_publication_style, figsize, finalize_figure

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "reports" / "vision_preflight.json"
OUT = Path(__file__).resolve().parent

d = json.loads(SRC.read_text())
targets = [
    ("g3f-default", "Gemini 3 Flash (default)"),
    ("g3f-original", "Gemini 3 Flash (original)"),
    ("terra", "GPT-6.1 Terra"),
    ("qwen30b", "Qwen3-VL-30B"),
    ("qwen235b", "Qwen3-VL-235B"),
    ("medgemma2-e4b", "MedGemma 2 E4B"),
    ("medgemma-27b", "MedGemma 27B"),
    ("lingshu-32b", "Lingshu-32B"),
    ("qwen25vl-32b", "Qwen2.5-VL-32B"),
    ("qwen38-27b", "Qwen3.8-27B"),
]
rows = []
for key, lab in targets:
    f = d["live"][key]["checks"]["f_anchoring"] if "checks" in d["live"][key] else d["live"][key]["f_anchoring"]
    rows.append((lab, f["blind_answer_equals_false_side"], f["follow_false_claim"], f["n"]))
rows.sort(key=lambda r: r[2] - r[1])

apply_publication_style()
fig, ax = plt.subplots(figsize=figsize(0.55, 2.3))
for i, (lab, blind, follow, n) in enumerate(rows):
    ax.plot([blind, follow], [i, i], color=PALETTE["neutral"], lw=LW["line"] + 0.4, zorder=1, solid_capstyle="butt")
    ax.scatter([blind], [i], color=PALETTE["blue_main"], s=16, edgecolor="black", linewidth=0.4, zorder=2,
               label="no claim" if i == 0 else None)
    ax.scatter([follow], [i], color=PALETTE["red_strong"], s=16, edgecolor="black", linewidth=0.4, zorder=2,
               label="false claim in prompt" if i == 0 else None)
ax.set_yticks(range(len(rows)))
ax.set_yticklabels([r[0] for r in rows])
ax.tick_params(axis="y", length=0)
ax.set_xlim(-0.03, 1.03)
ax.set_xlabel("Share of answers = the falsely claimed\nside (n = 6)")
ax.legend(loc="lower right", handletextpad=0.2)
finalize_figure(fig, OUT / "fig3_anchoring", formats=["pdf", "png"], pad=0.2)
print("wrote", OUT / "fig3_anchoring.pdf")
for r in rows:
    print(r)
