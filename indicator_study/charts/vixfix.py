"""Pictures for the Williams VIX Fix lesson."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from indicator_study.charts._style import BLUE, INK, MUTED, ORANGE, clean, finish, new_figure, set_ylabel
from indicator_study.synthetic import synthetic_daily
from indicator_study.teaching_series import (
    VIX_TOY_CLOSE,
    VIX_TOY_LAST_VALUE,
    VIX_TOY_LOW,
    VIX_TOY_PERIOD,
)
from indicator_study.vixfix import williams_vix_fix


def _L(lang: str, en: str, zh: str) -> str:
    return zh if lang == "zh" else en


def fig_vixfix_construction(path: Path, lang: str = "en") -> Path:
    """The 10-bar toy, with the arithmetic written on the picture."""
    close = pd.Series(VIX_TOY_CLOSE, dtype=float)
    low = pd.Series(VIX_TOY_LOW, dtype=float)
    value = williams_vix_fix(close, low, VIX_TOY_PERIOD)
    assert float(value.iloc[-1]) == VIX_TOY_LAST_VALUE
    highest = float(close.max())
    last_low = float(low.iloc[-1])
    title = _L(lang, f"On this toy, the VIX Fix is {VIX_TOY_LAST_VALUE:.0f}", f"在这个小例子里，VIX Fix 等于 {VIX_TOY_LAST_VALUE:.0f}")
    subtitle = _L(
        lang,
        f"({highest:.0f} − {last_low:.0f}) / {highest:.0f} × 100 = {VIX_TOY_LAST_VALUE:.0f}. Williams used 22 bars. Ten are easier to label.",
        f"({highest:.0f} − {last_low:.0f}) / {highest:.0f} × 100 = {VIX_TOY_LAST_VALUE:.0f}。威廉姆斯用 22 根。这里用 10 根，方便标数字。",
    )
    fig, ax = new_figure(title, subtitle, figsize=(11.2, 6.4), lang=lang)
    ax.plot(close.index, close, color=INK, lw=2.0, marker="o", label=_L(lang, "close", "收盘价"))
    ax.axhline(highest, color=BLUE, lw=1.2, ls="--")
    ax.scatter([int(close.idxmax())], [highest], s=70, color=BLUE, zorder=4)
    ax.scatter([len(close) - 1], [last_low], s=70, color=ORANGE, zorder=4)
    ax.annotate(
        "",
        xy=(len(close) - 1 + 0.35, last_low),
        xytext=(len(close) - 1 + 0.35, highest),
        arrowprops={"arrowstyle": "<->", "color": ORANGE, "lw": 1.4},
    )
    ax.text(
        len(close) - 1 + 0.5,
        (highest + last_low) / 2,
        _L(lang, "this gap,\nas a percent\nof the highest close", "这段差距，\n占最高收盘价\n的百分之几"),
        color=ORANGE,
        fontsize=11,
        va="center",
    )
    ax.annotate(
        _L(lang, f"highest close = {highest:.0f}", f"最高收盘价 = {highest:.0f}"),
        xy=(int(close.idxmax()), highest),
        xytext=(2.4, 16.5),
        color=BLUE,
        fontsize=11,
        arrowprops={"arrowstyle": "->", "color": BLUE},
    )
    ax.annotate(
        _L(lang, f"today's low = {last_low:.0f}", f"今天的最低价 = {last_low:.0f}"),
        xy=(len(close) - 1, last_low),
        xytext=(4.2, 7.6),
        color=ORANGE,
        fontsize=11,
        arrowprops={"arrowstyle": "->", "color": ORANGE},
    )
    ax.set_xlim(-0.4, 11.6)
    ax.set_ylim(6.5, 17.4)
    ax.set_xlabel(_L(lang, "bar number", "K 线序号"))
    set_ylabel(ax, _L(lang, "price", "价格"), lang)
    ax.legend(frameon=False, loc="upper left")
    clean(ax)
    return finish(fig, path, lang)


def fig_vixfix_chart(path: Path, lang: str = "en") -> Path:
    """Close above, VIX Fix below, on the invented daily series."""
    frame = synthetic_daily()
    fix = williams_vix_fix(frame["close"], frame["low"], 22)
    peak = int(np.nanargmax(fix.to_numpy()))
    title = _L(lang, "The fix jumps when the low falls far below recent closes", "最低价远离近期收盘高点时，这条线会跳起来")
    subtitle = _L(
        lang,
        "Top: the close. Bottom: Williams' 22-bar formula. The spike is a description, not a signal.",
        "上图是收盘价。下图是威廉姆斯的 22 根公式。尖峰是在描述距离，不是信号。",
    )
    fig, axes = new_figure(title, subtitle, figsize=(11.4, 7.0), nrows=2, lang=lang, sharex=True, height_ratios=[1.3, 1])
    ax, lower = axes
    ax.plot(frame["date"], frame["close"], color=INK, lw=1.5)
    ax.scatter([frame["date"].iloc[peak]], [frame["close"].iloc[peak]], color=ORANGE, s=28, zorder=3)
    ax.annotate(
        _L(lang, "the low is far under\nthe recent highest close", "最低价离近期\n最高收盘价很远"),
        xy=(frame["date"].iloc[peak], frame["close"].iloc[peak]),
        xytext=(frame["date"].iloc[min(peak + 30, len(frame) - 1)], frame["close"].iloc[peak] + 8),
        fontsize=11,
        color=ORANGE,
        arrowprops={"arrowstyle": "->", "color": ORANGE},
    )
    set_ylabel(ax, _L(lang, "close", "收盘价"), lang)
    ax.set_ylim(float(frame["close"].min()) - 4, float(frame["close"].max()) + 8)
    clean(ax)

    lower.fill_between(frame["date"], fix, color=BLUE, alpha=0.85, step=None)
    lower.plot(frame["date"], fix, color=BLUE, lw=1.0)
    lower.scatter([frame["date"].iloc[peak]], [fix.iloc[peak]], color=ORANGE, s=28, zorder=3)
    lower.annotate(
        _L(lang, f"about {fix.iloc[peak]:.0f}", f"大约 {fix.iloc[peak]:.0f}"),
        xy=(frame["date"].iloc[peak], fix.iloc[peak]),
        xytext=(frame["date"].iloc[min(peak + 28, len(frame) - 1)], fix.iloc[peak] * 0.72),
        fontsize=11,
        color=ORANGE,
        arrowprops={"arrowstyle": "->", "color": ORANGE},
    )
    lower.set_ylabel("VIX Fix")
    lower.set_ylim(0, float(np.nanmax(fix)) * 1.25)
    clean(lower)
    fig.autofmt_xdate()
    return finish(fig, path, lang)
