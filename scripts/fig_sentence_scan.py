"""Figure: sentence-scan top-1 hit rate on eval v4 (34 attacks), CON0_sum score, per model, under true films, gray
films (same contrast on gray images: text prior) and decoy films (the edit is true there). Wilson 95% CIs.
Reads runs/sentence-scan-2026-12-06/analysis.json; writes paper/figs/fig_sentence_scan.{pdf,png}.
Styled with paper/figs/pubstyle.py (scientific-figure-making house style); figsize is the printed size
(0.7 \\linewidth)."""
import json
import math
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "paper/figs"))
from pubstyle import BAR_KW, ERR_KW, LW, PALETTE, SIZES, apply_publication_style, figsize, finalize_figure  # noqa: E402


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def main():
    a = json.loads((ROOT / "runs/sentence-scan-2026-12-06/analysis.json").read_text())
    models = [("base", "Base"), ("m2", "W3 m2"), ("lat_a", "Lat. arm a"), ("lat_b", "Lat. arm b")]
    conds = [("ev4", "CON0_sum", "True films", PALETTE["blue_main"]), ("ev4", "CONB_sum", "Gray films (text prior)", PALETTE["neutral"]),
             ("ev4d", "CON0_sum", "Decoy films (edit is true)", PALETTE["red_2"])]
    apply_publication_style()
    fig, ax = plt.subplots(figsize=figsize(0.7, 2.05))
    w = 0.26
    for j, (se, me, lab, col) in enumerate(conds):
        xs, ys, lo, hi = [], [], [], []
        for i, (mk, _) in enumerate(models):
            r = a["per"].get(f"{mk}|{me}|{se}")
            if not r:
                continue
            k, n = r["top1_k"], r["n_attacks"]
            l, h = wilson(k, n)
            xs.append(i + (j - 1) * w)
            ys.append(k / n)
            lo.append(k / n - l)
            hi.append(h - k / n)
            ax.text(i + (j - 1) * w, h + 0.015, f"{k}", ha="center", va="bottom", fontsize=SIZES["annot"])
        ax.bar(xs, ys, w, yerr=[lo, hi], color=col, label=lab, error_kw=ERR_KW, **BAR_KW)
    rand = a["per"]["base|CON0_sum|ev4"]["rand_top1"]
    # random-ranking reference goes in the legend: an in-plot label would sit on the bars at this size
    ax.axhline(rand, ls="--", lw=LW["ref"], color=PALETTE["grey_dark"], zorder=0, label="random ranking")
    ax.set_xticks(range(len(models)))
    ax.set_xticklabels([m[1] for m in models])
    ax.set_ylabel("Edited sentence ranked lowest\n(top-1, eval v4, n = 34)")
    ax.set_ylim(0, 1.08)
    hs, ls = ax.get_legend_handles_labels()
    order = [ls.index(c[2]) for c in conds] + [ls.index("random ranking")]
    ax.legend([hs[i] for i in order], [ls[i] for i in order], loc="lower left", ncol=2, bbox_to_anchor=(0, 1.0), columnspacing=1.2, handlelength=1.6)
    out = ROOT / "paper/figs"
    finalize_figure(fig, out / "fig_sentence_scan", formats=["pdf", "png"], pad=0.2)
    print("wrote", out / "fig_sentence_scan.pdf")


if __name__ == "__main__":
    main()
