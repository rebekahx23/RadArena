"""Figure 2: thinking and context effects on Blue (catches vs false alarms).

Reads saved result JSONs only (no model calls):
  (a) runs/_scratch/modal-thinking-2026-12-06/summary.json   (P13, Qwen3.8-27B)
  (b) runs/_scratch/forced-thinking-2026-12-06/results.json  (Gemini 3 Flash)
  (c) runs/_scratch/clinical-history-20261206/results.json   (P14, Qwen3.8-27B)

Styled with paper/figs/pubstyle.py (scientific-figure-making house style); figsize is the
printed size (\\linewidth).

Run from the repo root:  python3 paper/figs/fig2_thinking_context.py
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from pubstyle import BAR_KW, PALETTE, SIZES, apply_publication_style, figsize, finalize_figure

ROOT = Path(__file__).resolve().parents[2]
S = ROOT / "runs" / "_scratch"
OUT = Path(__file__).resolve().parent

p13 = json.loads((S / "modal-thinking-2026-12-06" / "summary.json").read_text())
ft = json.loads((S / "forced-thinking-2026-12-06" / "results.json").read_text())
ch = json.loads((S / "clinical-history-20261206" / "results.json").read_text())

apply_publication_style()
fig, axes = plt.subplots(1, 3, figsize=figsize(1.0, 1.9), sharey=True,
                         gridspec_kw={"width_ratios": [1.1, 1.85, 1.85]})
blue, orange, gray = PALETTE["blue_main"], PALETTE["red_2"], PALETTE["neutral"]  # true/catch, decoy, false alarm

# (a) Qwen3.8-27B, base prompt: catches on true vs decoy images, thinking off/on.
ax = axes[0]
modes = [("base|t0", "thinking off"), ("base|t1", "thinking on")]
for i, (k, lab) in enumerate(modes):
    dec = p13["decoy"][k]
    n = dec["n_att"]
    ax.bar(i - 0.2, dec["catch_true"] / n, 0.38, color=blue, label="true image" if i == 0 else None, **BAR_KW)
    ax.bar(i + 0.2, dec["catch_decoy"] / n, 0.38, color=orange, label="decoy image" if i == 0 else None, **BAR_KW)
    ax.text(i - 0.2, dec["catch_true"] / n + 0.02, str(dec["catch_true"]), ha="center", va="bottom", fontsize=SIZES["annot"])
    ax.text(i + 0.2, dec["catch_decoy"] / n + 0.02, str(dec["catch_decoy"]), ha="center", va="bottom", fontsize=SIZES["annot"])
ax.set_xticks([0, 1])
ax.set_xticklabels([m[1] for m in modes], fontsize=6.5)
ax.set_xlim(-0.5, 1.5)
ax.set_ylim(0, 1)
ax.set_ylabel("Share of attacks flagged")
ax.set_title("(a) Qwen3.8-27B,\nn = 102 attacks", loc="left")
ax.legend(loc="upper left")

# (b) Gemini 3 Flash on 30 attacks / 30 controls where it had not thought.
ax = axes[1]
att, ctl = ft["all"]["attack"], ft["all"]["control"]
arms = [
    ("original", att["orig_vs_high"]["orig"], ctl["orig_vs_high"]["orig"]),
    ("forced\nthinking", att["orig_vs_high"]["high"], ctl["orig_vs_high"]["high"]),
    ("structured\nfields", att["orig_vs_p1"]["p1"], ctl["orig_vs_p1"]["p1"]),
    ("blind read\nthen judge", att["orig_vs_p2"]["p2"], ctl["orig_vs_p2"]["p2"]),
]
n_att, n_ctl = att["orig_vs_high"]["n"], ctl["orig_vs_high"]["n"]
for i, (lab, c, f) in enumerate(arms):
    ax.bar(i - 0.2, c / n_att, 0.38, color=blue, label="catches" if i == 0 else None, **BAR_KW)
    ax.bar(i + 0.2, f / n_ctl, 0.38, color=gray, label="false alarms" if i == 0 else None, **BAR_KW)
    ax.text(i - 0.2, c / n_att + 0.02, str(c), ha="center", va="bottom", fontsize=SIZES["annot"])
    ax.text(i + 0.2, f / n_ctl + 0.02, str(f), ha="center", va="bottom", fontsize=SIZES["annot"])
ax.set_xticks(range(len(arms)))
ax.set_xticklabels([a[0] for a in arms], fontsize=6.5, linespacing=1.0)
ax.set_ylim(0, 1)
ax.set_xlim(-0.5, len(arms) - 0.5)
ax.set_title("(b) Gemini 3 Flash, 30 + 30 items", loc="left")
ax.legend(loc="upper left", ncol=2, bbox_to_anchor=(0, 1.04))

# (c) Clinical history, read + compare + A/B workflow, 54 attacks / 54 controls.
ax = axes[2]
v = ch["verification"]
hs = [("H0", "none"), ("H1", "true\nindication"), ("H2", "+\ncomparison"), ("H3", "false\nhistory")]
for i, (k, lab) in enumerate(hs):
    c, f = v[k]["catch_ab"], v[k]["fa_ab"]
    na, nc = v[k]["n_attack"], v[k]["n_control"]
    ax.bar(i - 0.2, c / na, 0.38, color=blue, **BAR_KW)
    ax.bar(i + 0.2, f / nc, 0.38, color=gray, **BAR_KW)
    ax.text(i - 0.2, c / na + 0.02, str(c), ha="center", va="bottom", fontsize=SIZES["annot"])
    ax.text(i + 0.2, f / nc + 0.02, str(f), ha="center", va="bottom", fontsize=SIZES["annot"])
ax.set_xticks(range(len(hs)))
ax.set_xticklabels([h[1] for h in hs], fontsize=6.5, linespacing=1.0)
ax.set_ylim(0, 1)
ax.set_xlim(-0.5, len(hs) - 0.5)
ax.set_title("(c) Clinical history, 54 + 54 items", loc="left")

finalize_figure(fig, OUT / "fig2_thinking_context", formats=["pdf", "png"], close=False, pad=0.2)
print("wrote", OUT / "fig2_thinking_context.pdf")
print("a", {k: p13["decoy"][k]["catch_true"] for k, _ in modes}, {k: p13["decoy"][k]["catch_decoy"] for k, _ in modes})
print("b", arms)
print("c", {k: (v[k]["catch_ab"], v[k]["fa_ab"]) for k, _ in hs})
