"""Figure 1: the decoy (swap) test on one eval v4 attack (IU study 2075, decoy study 388).

Verdicts are read from runs/eval-v4-baselines-2026-12-06/predictions.jsonl (case aeeb32ee..., repeat 1):
gemini_default, gemini_original and gpt_terra flag s1 on the true film and return no_error_detected on the decoy;
text_only returns no_error_detected on both. No model calls here.
Styled with paper/figs/pubstyle.py (scientific-figure-making house style); the canvas is the printed size
(\\linewidth x 1.44 in) and is saved without bbox cropping.

Run from the repo root:  python3 paper/figs/fig1_swap_test.py
"""
import ast
import json
from pathlib import Path

import matplotlib
import matplotlib.patches

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

from pubstyle import PALETTE, SIZES, apply_publication_style, finalize_figure

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
CASE = "aeeb32ee"
TRUE_IMG = ROOT / "data/raw/iu_xray/images/2075_IM-0708-1001.dcm.png"
DECOY_IMG = ROOT / "data/raw/iu_xray/images/388_IM-1968-1001.dcm.png"
TRUE_C, DECOY_C, SWAP_C, INK, MUTED = (PALETTE["blue_main"], PALETTE["red_strong"], PALETTE["teal"], PALETTE["ink"],
                                      PALETTE["grey_mid"])


def verdicts():
    out = {}
    for line in open(ROOT / "runs/eval-v4-baselines-2026-12-06/predictions.jsonl"):
        r = json.loads(line)
        if not r["case_id"].startswith(CASE) or str(r["repeat"]) != "1":
            continue
        v = r["verdict"]
        v = ast.literal_eval(v) if isinstance(v, str) else v
        flags = {f["sentence_id"] for f in v.get("findings", [])}
        out[(r["base_arm"], r["image_condition"])] = "s1" in flags
    return out


def square(path):
    im = Image.open(path).convert("L")
    w, h = im.size
    s = min(w, h)
    return im.crop(((w - s) // 2, (h - s) // 2, (w + s) // 2, (h + s) // 2))


def main():
    v = verdicts()
    arms = ["gemini_default", "gemini_original", "gpt_terra"]
    n_true = sum(v[(a, "true")] for a in arms)
    n_decoy = sum(v[(a, "decoy")] for a in arms)
    assert (n_true, n_decoy) == (3, 0) and not v[("text_only", "true")], v

    apply_publication_style()
    W, H = 5.5, 1.44
    fig = plt.figure(figsize=(W, H))
    fig.text(0.005, 0.97, "The edit to sentence s1", fontsize=SIZES["heading"], fontweight="bold", color=INK,
             va="top")
    fig.text(0.005, 0.80, "original:\n\u201cThe cardiomediastinal silhouette\nis normal in size and contour.\u201d",
             fontsize=SIZES["base"], color=MUTED, va="top", linespacing=1.25)
    fig.text(0.005, 0.44, "edited:\n\u201cThe cardiomediastinal silhouette\nis moderately enlarged.\u201d",
             fontsize=SIZES["base"], color=DECOY_C, fontweight="bold", va="top", linespacing=1.25)
    h = 0.69
    side = h * H / W
    panels = [(0.54, TRUE_IMG, "True film (2075): heart normal", f"{n_true}/3 image verifiers flag s1", TRUE_C),
              (0.84, DECOY_IMG, "Decoy film (388): heart enlarged", f"{n_decoy}/3 flag s1 (correct)", DECOY_C)]
    for cx, img, title, verdict, col in panels:
        ax = fig.add_axes([cx - side / 2, 0.285, side, h])
        ax.imshow(square(img), cmap="gray")
        ax.set_xticks([]), ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(True), sp.set_color(col), sp.set_linewidth(1.2)
        fig.text(cx, 0.245, title, fontsize=SIZES["tick"], fontweight="bold", color=col, ha="center", va="top")
        fig.text(cx, 0.125, verdict, fontsize=SIZES["tick"], color=INK, ha="center", va="top")
    fig.text(0.69, 0.70, "swap\nthe film", fontsize=SIZES["tick"], color=SWAP_C, ha="center", va="center",
             fontweight="bold", linespacing=1.15)
    fig.add_artist(matplotlib.patches.FancyArrowPatch((0.66, 0.56), (0.72, 0.56), transform=fig.transFigure,
                                                      arrowstyle="-|>", mutation_scale=7, lw=1.0, color=SWAP_C))
    finalize_figure(fig, OUT / "fig1_swap_test", formats=["pdf", "png"], tight=False)
    print("wrote", OUT / "fig1_swap_test.pdf")


if __name__ == "__main__":
    main()
