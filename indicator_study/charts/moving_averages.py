"""Pictures for the moving-average lesson."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Rectangle

from indicator_study.charts._style import (
    BLUE,
    CLAY,
    INK,
    MUTED,
    ORANGE,
    PURPLE,
    TEAL,
    clean,
    finish,
    new_figure,
    set_ylabel,
)
from indicator_study.moving_averages import (
    alma_weights,
    compute_average,
    ema,
    ema_shape_weights,
    hull_ma,
    measured_ramp_lag,
    sma,
    sma_weights,
    triangular_weights,
    wma_weights,
)
from indicator_study.synthetic import synthetic_daily


def _L(lang: str, en: str, zh: str) -> str:
    return zh if lang == "zh" else en


def fig_ohlc_anatomy(path: Path, lang: str = "en") -> Path:
    """One made-up bar, with the four prices and volume named."""
    title = _L(lang, "A price bar is four prices, plus volume", "一根 K 线是四个价格，再加成交量")
    subtitle = _L(
        lang,
        "Every number on this picture was chosen so the labels have room. It is not a quote.",
        "图上的数字是为了把标签放得开而选的，不是行情。",
    )
    fig, axes = new_figure(title, subtitle, figsize=(11.2, 6.4), nrows=2, lang=lang, height_ratios=[3, 1])
    ax, vol = axes
    low, high, open_, close = 9, 12, 10, 11
    ax.plot([0, 0], [low, high], color=INK, lw=2.4, solid_capstyle="round", zorder=2)
    ax.plot([-0.18, 0], [open_, open_], color=BLUE, lw=3.2, solid_capstyle="butt", zorder=3)
    ax.plot([0, 0.18], [close, close], color=ORANGE, lw=3.2, solid_capstyle="butt", zorder=3)
    ax.scatter([0], [high], s=18, color=INK, zorder=4)
    ax.scatter([0], [low], s=18, color=INK, zorder=4)
    notes = [
        (high, 0.35, _L(lang, "High  12\nthe highest trade", "最高价  12\n这根里成交过的最高价")),
        (close, 0.55, _L(lang, "Close  11\nwhere the bar ended", "收盘价  11\n这根结束时的价格")),
        (open_, -0.85, _L(lang, "Open  10\nwhere the bar started", "开盘价  10\n这根开始时的价格")),
        (low, 0.35, _L(lang, "Low  9\nthe lowest trade", "最低价  9\n这根里成交过的最低价")),
    ]
    ha = {high: "left", close: "left", open_: "right", low: "left"}
    for y, x, text in notes:
        ax.annotate(
            text,
            xy=(0 if y != open_ else -0.18, y),
            xytext=(x, y),
            textcoords="data",
            ha=ha[y],
            va="center",
            fontsize=11,
            color=INK,
            arrowprops={"arrowstyle": "-", "color": MUTED, "lw": 0.8},
            annotation_clip=False,
        )
    ax.set_xlim(-1.7, 1.7)
    ax.set_ylim(8.2, 13.0)
    ax.set_xticks([])
    set_ylabel(ax, _L(lang, "price", "价格"), lang)
    clean(ax, grid="y")

    vol.bar([0], [1_000_000], width=0.35, color=BLUE, zorder=2)
    vol.set_xlim(-1.7, 1.7)
    vol.set_ylim(0, 1_600_000)
    vol.set_xticks([])
    vol.set_yticks([1_000_000])
    vol.set_yticklabels(["1,000,000"])
    vol.set_ylabel("")
    vol.annotate(
        _L(
            lang,
            "Volume: how much traded during the bar.\nThe number is invented.",
            "成交量：这根 K 线期间成交了多少。\n这个数字是编的。",
        ),
        xy=(0.2, 1_000_000),
        xytext=(0.45, 1_150_000),
        fontsize=11,
        color=INK,
        arrowprops={"arrowstyle": "->", "color": MUTED},
    )
    clean(vol, grid="y")
    return finish(fig, path, lang)


def fig_sma_window(path: Path, lang: str = "en") -> Path:
    """Show which bars go into one average, and where the dot is drawn."""
    price = pd.Series([4.0, 4.4, 4.1, 5.2, 4.6, 5.0, 6.1, 5.4, 5.9, 6.6, 6.2, 7.1])
    average = sma(price, 5)
    end = 6
    window = price.iloc[end - 4 : end + 1]
    value = float(average.iloc[end])
    title = _L(lang, "One average point is a window of closes", "均线上的一个点，来自一窗收盘价")
    subtitle = _L(
        lang,
        "Simple average of 5 closes. The filled dot is where this library draws it. The open dot is the middle of those same five bars. Placing the average on the newest bar is part of the lag.",
        "5 个收盘价的简单平均。实心点是本库画上去的位置，空心点是这五根的正中间。把平均数放在最新的一根上，就是滞后的一部分。",
    )
    fig, ax = new_figure(title, subtitle, figsize=(11.2, 6.4), lang=lang)
    ax.plot(price.index, price, color="#9aa5b1", lw=1.2, zorder=1)
    ax.scatter(price.index, price, s=36, color=INK, zorder=3)
    ax.plot(average.index, average, color=BLUE, lw=2.2, zorder=2, label=_L(lang, "5-bar simple average", "5 根简单平均"))
    ax.add_patch(
        Rectangle((end - 4 - 0.35, window.min() - 0.25), 4.7, window.max() - window.min() + 0.5, facecolor="#d6e2f5", edgecolor="none", zorder=0)
    )
    ax.scatter([end], [value], s=70, color=ORANGE, zorder=4)
    ax.scatter([4], [value], s=70, facecolors="none", edgecolors=TEAL, linewidths=2, zorder=4)
    ax.annotate(
        _L(lang, "these five closes\nare averaged", "这五个收盘价\n被加起来再除以 5"),
        xy=(end - 2, float(window.max())),
        xytext=(end - 2, 7.35),
        ha="center",
        fontsize=11,
        color=INK,
        arrowprops={"arrowstyle": "->", "color": BLUE},
    )
    ax.annotate(
        _L(lang, "drawn on the newest bar", "画在最新的那一根上"),
        xy=(end, value),
        xytext=(8.2, 4.55),
        fontsize=11,
        color=ORANGE,
        arrowprops={"arrowstyle": "->", "color": ORANGE},
    )
    ax.annotate(
        _L(lang, "middle of those five bars", "这五根的正中间"),
        xy=(4, value),
        xytext=(1.1, 6.55),
        fontsize=11,
        color=TEAL,
        arrowprops={"arrowstyle": "->", "color": TEAL},
    )
    ax.set_xlim(-0.4, 11.4)
    ax.set_ylim(3.0, 8.0)
    ax.set_xlabel(_L(lang, "bar number, oldest on the left", "K 线序号，左边更旧"))
    set_ylabel(ax, _L(lang, "price", "价格"), lang)
    ax.legend(frameon=False, loc="upper left")
    clean(ax)
    return finish(fig, path, lang)


def fig_weight_shapes(path: Path, lang: str = "en") -> Path:
    """Fixed weight shapes. EMA is the truncated shape, labeled as such."""
    period = 15
    panels = [
        (_L(lang, "Simple", "简单"), sma_weights(period), "flat"),
        (_L(lang, "Weighted", "加权"), wma_weights(period), "newest"),
        (_L(lang, "EMA shape", "EMA 的形状"), ema_shape_weights(period), "newest"),
        (_L(lang, "Triangular", "三角"), triangular_weights(period), "middle"),
        (_L(lang, "ALMA", "勒古"), alma_weights(period), "peak"),
    ]
    title = _L(lang, "Who gets a say inside the window?", "窗口里，谁更有分量？")
    subtitle = _L(
        lang,
        "Taller means that close pulls the average harder. Older bars are on the left.",
        "柱子越高，那个收盘价对平均数的拉力越大。左边是更旧的 K 线。",
    )
    fig, axes = new_figure(title, subtitle, figsize=(11.4, 7.0), nrows=2, ncols=3, lang=lang, hspace=0.48)
    flat_axes = list(axes.ravel())
    for ax, (name, weights, highlight) in zip(flat_axes, panels):
        colors = [BLUE] * len(weights)
        if highlight == "newest":
            colors[-1] = ORANGE
        elif highlight == "middle":
            colors[int(np.argmax(weights))] = ORANGE
        elif highlight == "peak":
            colors[int(np.argmax(weights))] = ORANGE
        ax.bar(np.arange(len(weights)), weights, color=colors, width=0.86)
        ax.set_title(name, loc="left", fontsize=12, color=INK)
        ax.set_xticks([0, len(weights) - 1])
        ax.set_xticklabels([_L(lang, "older", "更旧"), _L(lang, "newer", "更新")])
        ax.set_yticks([])
        clean(ax, grid="y")
    note = flat_axes[-1]
    note.axis("off")
    note.text(
        0.0,
        0.95,
        _L(
            lang,
            "Not on this picture\n\nKaufman and McGinley change speed as the price changes, so they have no single set of weights.\n\nThe EMA bars are only the shape of its memory, cut off after 15 bars and rescaled. A real EMA never quite forgets.",
            "这张图上没有的\n\n考夫曼和麦金利会跟着价格变速，所以没有一套固定的权重。\n\nEMA 的柱子只是记忆的形状，只保留 15 根并重新缩放。真正的 EMA 不会把更旧的价格完全忘掉。",
        ),
        va="top",
        ha="left",
        fontsize=11,
        color=INK,
        wrap=True,
        transform=note.transAxes,
    )
    return finish(fig, path, lang)


def fig_step_response(path: Path, lang: str = "en") -> Path:
    """A flat price that jumps once. Shows who arrives, and who overshoots."""
    jump = 40
    price = pd.Series(np.r_[np.zeros(jump), np.ones(120)])
    period = 20
    curves = [
        (_L(lang, "simple", "简单平均"), sma(price, period), BLUE, "-"),
        (_L(lang, "exponential", "指数平均"), ema(price, period), ORANGE, "-"),
        (_L(lang, "Hull", "赫尔"), hull_ma(price, period), CLAY, "-"),
    ]
    title = _L(lang, "After a jump, the averages do not arrive together", "价格跳一下之后，均线不是一起到达的")
    subtitle = _L(
        lang,
        "The price was 0, then became 1 and stayed there. Window length is 20.",
        "价格先是 0，然后变成 1 并停住。窗口长度是 20。",
    )
    fig, ax = new_figure(title, subtitle, figsize=(11.2, 6.4), lang=lang)
    view = slice(15, 110)
    ax.plot(price.index[view], price.iloc[view], color=INK, lw=2.4, label=_L(lang, "price", "价格"), zorder=3)
    for name, series, color, style in curves:
        ax.plot(series.index[view], series.iloc[view], color=color, lw=2.0, ls=style, label=name)
    ax.axvline(jump, color=MUTED, lw=0.8, ls=":")
    hull = hull_ma(price, period)
    peak = float(hull.iloc[jump:].max())
    peak_at = int(hull.iloc[jump:].idxmax())
    ax.annotate(
        _L(
            lang,
            f"Hull arrives sooner and overshoots to {peak:.2f}.\nLess lag is not free.",
            f"赫尔到得更早，并且冲到了 {peak:.2f}。\n少滞后不是没有代价。",
        ),
        xy=(peak_at, peak),
        xytext=(peak_at + 12, 1.22),
        fontsize=11,
        color=CLAY,
        arrowprops={"arrowstyle": "->", "color": CLAY},
    )
    ax.annotate(
        _L(lang, "the simple average needs\nthe whole window to arrive", "简单平均要走完\n整个窗口才到得了"),
        xy=(jump + period, 1.0),
        xytext=(jump + 28, 0.55),
        fontsize=11,
        color=BLUE,
        arrowprops={"arrowstyle": "->", "color": BLUE},
    )
    ax.set_ylim(-0.05, 1.45)
    ax.set_xlim(15, 110)
    ax.set_xlabel(_L(lang, "bar number", "K 线序号"))
    set_ylabel(ax, _L(lang, "value", "数值"), lang)
    ax.legend(frameon=False, loc="lower right")
    clean(ax)
    return finish(fig, path, lang)


def fig_ramp_lag(path: Path, lang: str = "en") -> Path:
    """Steady lag on a unit ramp. SMA and EMA should sit together."""
    period = 21
    length = 360
    price = pd.Series(np.arange(length, dtype=float))
    names = [
        ("sma", _L(lang, "simple", "简单平均"), BLUE, "-"),
        ("ema", _L(lang, "exponential", "指数平均"), ORANGE, "--"),
        ("wilder", _L(lang, "Wilder", "怀尔德"), PURPLE, "-"),
        ("dema", _L(lang, "DEMA", "DEMA"), TEAL, "-"),
    ]
    title = _L(lang, "On a straight ramp, you can measure the lag", "在一条直线上，滞后能量出来")
    subtitle = _L(
        lang,
        "Lab bench, not a market. Price goes up by 1 each bar, so the vertical gap is the lag in bars.",
        "这是实验台，不是市场。价格每根涨 1，所以垂直差距就是落后了多少根。",
    )
    fig, ax = new_figure(title, subtitle, figsize=(11.2, 6.5), lang=lang)
    left, right = 250, 330
    for key, label, color, style in names:
        series = compute_average(key, price, period)
        lag = measured_ramp_lag(key, period, length=length, tail=40)
        ax.plot(
            series.index[left:right],
            series.iloc[left:right],
            color=color,
            lw=2.0,
            ls=style,
            label=f"{label}  ({lag:.0f})",
        )
    ax.plot(
        price.index[left:right],
        price.iloc[left:right],
        color=INK,
        lw=1.4,
        ls=(0, (1, 2)),
        label=_L(lang, "price, under DEMA", "价格，和 DEMA 叠在一起"),
        zorder=4,
    )
    ax.annotate(
        _L(lang, "simple and exponential\nshare this gap", "简单平均和指数平均\n共用这一段差距"),
        xy=(300, 300 - 10),
        xytext=(262, 292),
        fontsize=11,
        color=BLUE,
        arrowprops={"arrowstyle": "->", "color": BLUE},
    )
    ax.annotate(
        _L(lang, "DEMA sits on the ramp", "DEMA 贴在直线上"),
        xy=(315, 315),
        xytext=(286, 324),
        fontsize=11,
        color=TEAL,
        arrowprops={"arrowstyle": "->", "color": TEAL},
    )
    ax.set_xlabel(_L(lang, "bar number", "K 线序号"))
    set_ylabel(ax, _L(lang, "value", "数值"), lang)
    ax.legend(frameon=False, title=_L(lang, "line  (bars behind)", "线（落后的根数）"), loc="upper left")
    clean(ax)
    return finish(fig, path, lang)


def fig_ma_overlay(path: Path, lang: str = "en") -> Path:
    """Three averages on the invented daily series, around the deliberate drop."""
    frame = synthetic_daily()
    close = frame["close"]
    period = 20
    title = _L(lang, "The same three lines on the practice series", "同样的三条线，画在练习数据上")
    subtitle = _L(
        lang,
        "Invented daily prices. The drop is exaggerated so you can see which line is late.",
        "编出来的日线。下跌被夸大了，这样才看得出哪条线更慢。",
    )
    fig, ax = new_figure(title, subtitle, figsize=(11.4, 6.5), lang=lang)
    x = frame["date"]
    ax.plot(x, close, color=INK, lw=1.5, label=_L(lang, "close", "收盘价"))
    ax.plot(x, sma(close, period), color=BLUE, lw=1.8, label=_L(lang, "simple 20", "简单 20"))
    ax.plot(x, ema(close, period), color=ORANGE, lw=1.8, label=_L(lang, "exponential 20", "指数 20"))
    ax.plot(x, hull_ma(close, period), color=CLAY, lw=1.8, label=_L(lang, "Hull 20", "赫尔 20"))
    change = close.to_numpy()[10:] - close.to_numpy()[:-10]
    worst = int(np.argmin(change)) + 10
    ax.annotate(
        _L(lang, "after the sharp turn,\nthe simple average is last", "急转弯之后，\n简单平均最后才跟上来"),
        xy=(x.iloc[worst], close.iloc[worst]),
        xytext=(x.iloc[min(worst + 25, len(x) - 1)], close.iloc[worst] + 12),
        fontsize=11,
        color=BLUE,
        arrowprops={"arrowstyle": "->", "color": BLUE},
    )
    set_ylabel(ax, _L(lang, "price", "价格"), lang)
    ax.set_ylim(float(close.min()) - 4, float(close.max()) + 10)
    ax.legend(frameon=False, loc="upper right")
    clean(ax)
    fig.autofmt_xdate()
    return finish(fig, path, lang)
