"""Figure: eval v5 image dependence and both-orders accuracy, Qwen3-VL-8B vs MedGemma 2 26B-A4B (base / LoRA).

Reads runs/medgemma2-lora-2026-12-06/out/analysis_full.json ("arm_cis", computed on Modal CPU by
scripts/mg2lora_analyze.py: per-arm means with 2,000-resample study-bootstrap 95% CIs over the 56 eval v5 attacks).
No model calls. Styled with paper/figs/pubstyle.py (scientific-figure-making house style); figsize is the printed
size (\\linewidth). Run from the repo root:  python3 paper/figs/fig_medgemma2.py
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

from pubstyle import BAR_KW, ERR_KW, PALETTE, SIZES, apply_publication_style, figsize, finalize_figure

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "runs/medgemma2-lora-2026-12-06/out/analysis_full.json"
OUT = Path(__file__).resolve().parent

d = json.loads(SRC.read_text())["arm_cis"]
arms = ["qwen_base", "qwen_m2", "mg_base", "mg_lora2000", "mg_lorafull"]
labels = ["Qwen base", "Qwen W3 LoRA", "MG2* base", "MG2* LoRA-2k", "MG2* LoRA-full"]
# neutral / red = Qwen comparators; blues = MedGemma 2 arms (alpha-style ablation: light blue_secondary -> blue_main)
_light = "#%02X%02X%02X" % tuple(round(255 - 0.4 * (255 - c)) for c in (0x37, 0x75, 0xBA))  # blue_secondary @ 40%
colors = [PALETTE["neutral"], PALETTE["red_2"], _light, PALETTE["blue_secondary"], PALETTE["blue_main"]]
arms = [a for a in arms if f"eval_v5|{a}" in d]
idx = {a: i for i, a in enumerate(["qwen_base", "qwen_m2", "mg_base", "mg_lora2000", "mg_lorafull"])}

apply_publication_style()
fig, axes = plt.subplots(1, 3, figsize=figsize(1.0, 1.8))
panels = [("image_dependence", "Image dependence (nats)\ntrue − decoy margin", None),
          ("true_both_2way", "True film: original picked\nin both orders", (0, 1)),
          ("decoy_both_2way", "Decoy film: edited picked\nin both orders", (0, 1))]
for ax, (m, title, ylim) in zip(axes, panels):
    for j, a in enumerate(arms):
        r = d[f"eval_v5|{a}"][m]
        lo, hi = r["ci95"]
        ax.bar(j, r["mean"], 0.72, color=colors[idx[a]], hatch="////" if a.startswith("mg") else None, **BAR_KW)
        ax.errorbar(j, r["mean"], yerr=[[r["mean"] - lo], [hi - r["mean"]]], fmt="none", **ERR_KW)
        txt = f"{r['mean']:.2f}" if m == "image_dependence" else f"{round(r['mean'] * r['n'])}/{r['n']}"
        ax.text(j, hi + (0.15 if m == "image_dependence" else 0.02), txt, ha="center", va="bottom", fontsize=6.5)
    # categories are identified by the shared legend (skill pattern: categorical bars without x tick labels)
    ax.set_xticks([])
    ax.set_xlim(-0.6, len(arms) - 0.4)
    ax.set_title(title)
    if ylim:
        ax.set_ylim(*ylim)
        ax.set_ylim(0, 1.08)
        ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    else:  # headroom so the value labels clear the panel title
        ax.set_ylim(0, max(d[f"eval_v5|{a}"][m]["ci95"][1] for a in arms) + 0.9)
handles = [Patch(facecolor=colors[idx[a]], hatch="////" if a.startswith("mg") else None, label=labels[idx[a]], **BAR_KW)
           for a in arms]
fig.legend(handles=handles, loc="upper center", ncol=len(arms), bbox_to_anchor=(0.5, 1.0), handlelength=1.6,
           columnspacing=1.2)
fig.text(0.5, 0.005, "Qwen = Qwen3-VL-8B; MG2 = MedGemma 2 26B-A4B. Eval v5, 56 held-out attacks; error bars: 95% "
         "study-bootstrap CIs.\n* possibly contaminated: IU X-ray/OpenI not listed on the MedGemma 2 model card but not "
         "ruled out (hatched bars).", ha="center", va="bottom", fontsize=6.5, linespacing=1.15, color=PALETTE["ink"])
fig.tight_layout(pad=0.2, rect=(0, 0.12, 1, 0.915))
finalize_figure(fig, OUT / "fig_medgemma2", formats=["pdf", "png"], tight=False)
print("wrote", [str(OUT / f"fig_medgemma2.{e}") for e in ("pdf", "png")])
