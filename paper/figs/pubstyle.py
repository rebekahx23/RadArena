"""Shared publication style for the RadArena report figures.

Implements the API of the "scientific-figure-making" skill (PALETTE, DEFAULT_COLORS, FigureStyle,
apply_publication_style, create_subplots, finalize_figure, annotate_bars) with sizes scaled for small printed
figures: every script sets figsize to its printed size (TEXT_WIDTH x the \\includegraphics width fraction), so
font sizes here are the sizes in print. The skill's 16/24 pt hierarchy (big canvases) is scaled down to
7-8.5 pt, and line widths are scaled by the same factor.

Pure styling: nothing here reads or changes data.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

TEXT_WIDTH = 5.5  # inches, LaTeX \linewidth of the report

PALETTE = {
    "blue_main": "#0F4D92",
    "blue_secondary": "#3775BA",
    "green_1": "#DDF3DE", "green_2": "#AADCA9", "green_3": "#8BCF8B",
    "red_1": "#F6CFCB", "red_2": "#E9A6A1", "red_strong": "#B64342",
    "neutral": "#CFCECE", "highlight": "#FFD700",
    "teal": "#42949E", "violet": "#9A4D8E",
    # neutral support greys (design-theory section 3)
    "grey_mid": "#767676", "grey_dark": "#4D4D4D", "ink": "#272727",
}

DEFAULT_COLORS = [PALETTE[k] for k in ("blue_main", "green_3", "red_strong", "teal", "violet", "neutral")]

# Font hierarchy in printed points (skill: ticks/annotations < base/labels < titles).
SIZES = {"annot": 7.0, "tick": 7.0, "base": 7.5, "label": 7.5, "title": 8.0, "heading": 8.5}
# Line widths in points, scaled from the skill's compact preset (axes 2, bars 1.5, lines 2-3 at 16 pt).
LW = {"axes": 0.8, "bar_edge": 0.6, "line": 1.2, "errorbar": 0.8, "ref": 0.8}
BAR_KW = {"edgecolor": "black", "linewidth": LW["bar_edge"]}
ERR_KW = {"elinewidth": LW["errorbar"], "capthick": LW["errorbar"], "capsize": 2.0, "ecolor": "black"}


@dataclass(frozen=True)
class FigureStyle:
    font_size: float = SIZES["base"]
    axes_linewidth: float = LW["axes"]
    use_tex: bool = False
    font_family: tuple[str, ...] = ("Arial", "Helvetica", "DejaVu Sans", "sans-serif")


def apply_publication_style(style: FigureStyle | None = None) -> FigureStyle:
    """Set rcParams: top/right spines off, frameless legends, sans fallback stack, vector-friendly export."""
    s = style or FigureStyle()
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": list(s.font_family),
        "font.size": s.font_size,
        "axes.titlesize": SIZES["title"],
        "axes.labelsize": SIZES["label"],
        "xtick.labelsize": SIZES["tick"],
        "ytick.labelsize": SIZES["tick"],
        "legend.fontsize": SIZES["tick"],
        "axes.linewidth": s.axes_linewidth,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "black",
        "axes.labelcolor": "black",
        "axes.titlepad": 3.0,
        "axes.labelpad": 2.0,
        "xtick.major.width": s.axes_linewidth,
        "ytick.major.width": s.axes_linewidth,
        "xtick.major.size": 2.5,
        "ytick.major.size": 2.5,
        "xtick.major.pad": 2.0,
        "ytick.major.pad": 2.0,
        "lines.linewidth": LW["line"],
        "legend.frameon": False,
        "legend.handlelength": 1.2,
        "legend.handletextpad": 0.4,
        "legend.columnspacing": 1.0,
        "legend.borderaxespad": 0.2,
        "hatch.linewidth": 0.5,
        "text.usetex": s.use_tex,
        "svg.fonttype": "none",
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "savefig.dpi": 300,
        "figure.dpi": 100,
    })
    return s


def figsize(fraction: float, height: float) -> tuple[float, float]:
    """Printed size: width = TEXT_WIDTH * the \\includegraphics width fraction."""
    return (TEXT_WIDTH * fraction, height)


def create_subplots(nrows=1, ncols=1, figsize=None, **kwargs):
    fig, axes = plt.subplots(nrows, ncols, figsize=figsize, squeeze=False, **kwargs)
    return fig, axes.ravel()


def annotate_bars(ax, bars, fmt="{:.2f}", fontsize=None, padding=1.5, labels=None):
    """Text above each bar of a BarContainer (labels overrides fmt)."""
    texts = labels if labels is not None else [fmt.format(b.get_height()) for b in bars]
    for b, t in zip(bars, texts):
        ax.annotate(t, (b.get_x() + b.get_width() / 2, b.get_height()), xytext=(0, padding),
                    textcoords="offset points", ha="center", va="bottom", fontsize=fontsize or SIZES["annot"])


_FORMATS = {"pdf", "svg", "eps", "png", "jpg", "jpeg", "tif", "tiff"}


def finalize_figure(fig, out_path, formats=None, dpi=300, close=True, pad=0.3, tight=True, **kwargs):
    """tight_layout (unless tight=False) and save to each format. Returns the saved Paths.

    No bbox_inches='tight' by default, so the saved page is exactly figsize (= printed size)."""
    out = Path(out_path)
    if formats is None:
        formats = [out.suffix.lstrip(".")] if out.suffix else ["pdf", "png"]
    bad = set(formats) - _FORMATS
    if bad:
        raise ValueError(f"unsupported formats: {bad}")
    stem = out.with_suffix("") if out.suffix.lstrip(".") in _FORMATS else out
    stem.parent.mkdir(parents=True, exist_ok=True)
    if tight:
        fig.tight_layout(pad=pad)
    paths = []
    for ext in formats:
        p = stem.parent / f"{stem.name}.{ext}"
        fig.savefig(p, dpi=dpi, facecolor="white", **kwargs)
        paths.append(p)
    if close:
        plt.close(fig)
    return paths


__all__ = ["TEXT_WIDTH", "PALETTE", "DEFAULT_COLORS", "SIZES", "LW", "BAR_KW", "ERR_KW", "FigureStyle",
           "apply_publication_style", "figsize", "create_subplots", "annotate_bars", "finalize_figure", "np"]
