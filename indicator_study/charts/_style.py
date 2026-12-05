"""Shared look for the lesson charts.

Colors name the parts of a picture. They are not buy colors or sell colors.
"""

from __future__ import annotations

import textwrap
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib import font_manager

INK = "#1f2933"
MUTED = "#52606d"
GRID = "#e6eaee"
BLUE = "#1d4e89"
ORANGE = "#c44900"
TEAL = "#0f7b6c"
PURPLE = "#6b4c9a"
CLAY = "#bc6c25"
PAPER = "#fbfcfd"

STAGE_COLORS = {
    "unresolved": "#e4e7eb",
    "basing": "#d6e2f5",
    "advancing": "#d5eddf",
    "topping": "#f8e8c8",
    "declining": "#f6d5d0",
}
WAVE_COLORS = {"up": "#2a6f97", "down": "#bc6c25"}

WQY = "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc"

FOOTER = {
    "en": "Study chart. Not a trading signal, and not a promise of returns.",
    "zh": "学习用图。不是买卖信号，也不承诺收益。",
}


def figures_dir() -> Path:
    return Path(__file__).resolve().parents[2] / "notes" / "figures"


def use_language(lang: str) -> None:
    if lang not in {"en", "zh"}:
        raise ValueError("lang must be 'en' or 'zh'")
    if lang == "zh":
        font_manager.fontManager.addfont(WQY)
        family = font_manager.FontProperties(fname=WQY).get_name()
        plt.rcParams["font.family"] = "sans-serif"
        plt.rcParams["font.sans-serif"] = [family, "DejaVu Sans"]
    else:
        plt.rcParams["font.family"] = "sans-serif"
        plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False
    plt.rcParams["figure.facecolor"] = PAPER
    plt.rcParams["axes.facecolor"] = PAPER
    plt.rcParams["savefig.facecolor"] = PAPER
    plt.rcParams["text.color"] = INK
    plt.rcParams["axes.labelcolor"] = INK
    plt.rcParams["xtick.color"] = MUTED
    plt.rcParams["ytick.color"] = MUTED
    plt.rcParams["axes.edgecolor"] = "#9aa5b1"


def clean(ax, grid: str = "y") -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(True, axis=grid, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def _wrap(text: str, lang: str) -> tuple[str, int]:
    width = 34 if lang == "zh" else 96
    lines = textwrap.wrap(text, width=width) or [""]
    return "\n".join(lines), len(lines)


def new_figure(
    title: str,
    subtitle: str,
    figsize=(11.2, 6.6),
    nrows: int = 1,
    ncols: int = 1,
    lang: str = "en",
    sharex: bool = False,
    height_ratios=None,
    hspace: float = 0.28,
):
    """Leave a real band for the title so it never sits on the data."""
    use_language(lang)
    fig = plt.figure(figsize=figsize, facecolor=PAPER)
    wrapped, nlines = _wrap(subtitle, lang)
    fig.text(0.07, 0.975, title, fontsize=15, color=INK, ha="left", va="top")
    fig.text(0.07, 0.928, wrapped, fontsize=10, color=MUTED, ha="left", va="top")
    top = 0.90 - 0.034 * nlines
    gridspec_kw = {
        "top": max(0.62, top),
        "bottom": 0.14,
        "left": 0.10 if lang == "zh" else 0.08,
        "right": 0.97,
        "hspace": hspace,
        "wspace": 0.16,
    }
    if height_ratios is not None:
        gridspec_kw["height_ratios"] = height_ratios
    axes = fig.add_gridspec(nrows, ncols, **gridspec_kw).subplots(sharex=sharex)
    return fig, axes


def set_ylabel(ax, text: str, lang: str) -> None:
    """Keep Chinese axis names upright. Rotated characters are hard to read."""
    if lang == "zh":
        ax.set_ylabel(text, rotation=0, ha="right", va="center", labelpad=22)
    else:
        ax.set_ylabel(text)


def finish(fig, path: Path, lang: str) -> Path:
    fig.text(0.07, 0.02, FOOTER[lang], fontsize=8.5, color="#7b8794", ha="left", va="bottom")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=140)
    plt.close(fig)
    return path


def localized_name(stem: str, lang: str) -> str:
    return f"{stem}.{lang}.png"
