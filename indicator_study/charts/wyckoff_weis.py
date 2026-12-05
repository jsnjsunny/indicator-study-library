"""Pictures for the Wyckoff laws and the Weis wave."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyBboxPatch

from indicator_study.charts._style import (
    BLUE,
    INK,
    MUTED,
    ORANGE,
    TEAL,
    WAVE_COLORS,
    clean,
    finish,
    new_figure,
    set_ylabel,
)
from indicator_study.synthetic import synthetic_daily
from indicator_study.teaching_series import WEIS_TOY_CLOSE, WEIS_TOY_REVERSAL, WEIS_TOY_VOLUME
from indicator_study.weis_wave import weis_waves
from indicator_study.wyckoff import bar_effort_and_result


def _L(lang: str, en: str, zh: str) -> str:
    return zh if lang == "zh" else en


def fig_wyckoff_sketch(path: Path, lang: str = "en") -> Path:
    """Four phases as a classroom cycle. Not a detector."""
    title = _L(lang, "Wyckoff's campaign, as four ways of speaking", "威科夫讲一段行情，常用这四种说法")
    subtitle = _L(
        lang,
        "A classroom sketch. This library does not stamp these names onto a chart for you.",
        "这是课堂示意图。本库不会替你把这些名字盖到图上。",
    )
    fig, ax = new_figure(title, subtitle, figsize=(11.6, 6.2), lang=lang)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8)
    ax.axis("off")
    cards = [
        (0.4, _L(lang, "Accumulation", "吸筹"), _L(lang, "a sideways range\nafter a decline", "下跌之后的\n一段横盘"), "#d6e2f5"),
        (3.3, _L(lang, "Markup", "上涨"), _L(lang, "the advance that\nleaves the range", "离开区间之后\n的上涨"), "#d5eddf"),
        (6.2, _L(lang, "Distribution", "派发"), _L(lang, "a sideways range\nafter an advance", "上涨之后的\n一段横盘"), "#f8e8c8"),
        (9.1, _L(lang, "Markdown", "下跌"), _L(lang, "the decline that\nleaves the range", "离开区间之后\n的下跌"), "#f6d5d0"),
    ]
    for x, name, body, color in cards:
        ax.add_patch(
            FancyBboxPatch(
                (x, 3.3),
                2.4,
                2.8,
                boxstyle="round,pad=0.08,rounding_size=0.15",
                facecolor=color,
                edgecolor="none",
            )
        )
        ax.text(x + 1.2, 5.45, name, ha="center", va="center", fontsize=13, color=INK)
        ax.text(x + 1.2, 4.35, body, ha="center", va="center", fontsize=10, color=MUTED)
    for x in (2.8, 5.7, 8.6):
        ax.annotate("", xy=(x + 0.45, 4.7), xytext=(x, 4.7), arrowprops={"arrowstyle": "->", "color": INK, "lw": 1.2})
    ax.annotate(
        "",
        xy=(1.6, 2.45),
        xytext=(10.3, 2.45),
        arrowprops={"arrowstyle": "->", "color": MUTED, "lw": 1.4},
    )
    ax.text(
        6.0,
        1.35,
        _L(lang, "a campaign can come around again", "一轮走完，还可能再来一轮"),
        ha="center",
        fontsize=11,
        color=MUTED,
    )
    ax.text(
        6.0,
        0.55,
        _L(
            lang,
            "Springs, upthrusts, and the other named events are later teaching words. They are not computed here.",
            "弹簧、上冲失败，以及其他有名字的事件，是后来的教学用语。这里不计算它们。",
        ),
        ha="center",
        fontsize=10,
        color=INK,
    )
    return finish(fig, path, lang)


def fig_effort_cartoon(path: Path, lang: str = "en") -> Path:
    """Two invented contrasts. Volume is a block. Price progress is an arrow."""
    title = _L(lang, "Effort and result are different measurements", "努力和结果是两种不同的度量")
    subtitle = _L(
        lang,
        "Volume is the block. The arrow is how far price traveled. They do not share units. Nothing here is a signal.",
        "方块是成交量。箭头是价格走出的距离。它们不是同一个单位。这里没有信号。",
    )
    fig, axes = new_figure(title, subtitle, figsize=(11.2, 6.2), ncols=2, lang=lang)
    stories = [
        (
            _L(lang, "A lot of volume, a short move", "成交量很大，价格没走多远"),
            0.82,
            0.28,
            WAVE_COLORS["down"],
        ),
        (
            _L(lang, "Less volume, a longer move", "成交量较小，价格走得更远"),
            0.34,
            0.82,
            WAVE_COLORS["up"],
        ),
    ]
    for ax, (caption, volume_height, arrow_len, color) in zip(axes, stories):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis("off")
        ax.add_patch(plt.Rectangle((1.0, 1.4), 2.2, 6.2 * volume_height, facecolor=color, alpha=0.85, edgecolor="none"))
        ax.text(2.1, 0.7, _L(lang, "volume", "成交量"), ha="center", fontsize=11, color=INK)
        start = 4.6
        ax.annotate(
            "",
            xy=(start + 4.4 * arrow_len, 1.4 + 6.2 * volume_height / 2),
            xytext=(start, 1.4 + 6.2 * volume_height / 2),
            arrowprops={"arrowstyle": "->", "color": INK, "lw": 1.8},
        )
        ax.text(start, 0.7, _L(lang, "price move", "价格走出的距离"), ha="left", fontsize=11, color=INK)
        ax.set_title(caption, loc="left", fontsize=12, color=INK)
    return finish(fig, path, lang)


def fig_reversal_rule(path: Path, lang: str = "en") -> Path:
    """The toy's first turn, with the threshold drawn from the extreme close."""
    close = pd.Series(WEIS_TOY_CLOSE, dtype=float)
    result = weis_waves(close, WEIS_TOY_VOLUME, WEIS_TOY_REVERSAL)
    first = result.waves.iloc[0]
    extreme = float(first["end_close"])
    up_to = int(first["end_iloc"])
    line = extreme - WEIS_TOY_REVERSAL
    title = _L(lang, "A wave turns from its extreme close, not from yesterday", "一段波从它最极端的收盘价往回量，不是从昨天量")
    subtitle = _L(
        lang,
        "Reversal distance is 2. A close at 15 is not enough. A close at 13 is enough. The high is marked afterward.",
        "转折距离是 2。收盘价 15 还不够。收盘价 13 才够。高点是事后才标出来的。",
    )
    fig, ax = new_figure(title, subtitle, figsize=(11.2, 6.4), lang=lang)
    for wave in result.waves.itertuples(index=False):
        if wave.start_iloc > 5:
            continue
        stop = min(wave.end_iloc, 5)
        xs = list(range(wave.start_iloc, stop + 1))
        ax.plot(xs, close.iloc[wave.start_iloc : stop + 1], color=WAVE_COLORS[wave.direction], lw=2.4, marker="o", zorder=2)
    ax.axhline(extreme, color=WAVE_COLORS["up"], lw=1.0, ls="--")
    ax.axhline(line, color=ORANGE, lw=1.0, ls="--")
    ax.annotate(
        _L(lang, f"highest close {extreme:.0f}", f"最高收盘价 {extreme:.0f}"),
        xy=(up_to, extreme),
        xytext=(0.3, 17.3),
        color=WAVE_COLORS["up"],
        fontsize=11,
        arrowprops={"arrowstyle": "->", "color": WAVE_COLORS["up"]},
    )
    ax.annotate(
        _L(lang, "15 is not a turn yet", "15 还没有转折"),
        xy=(4, 15),
        xytext=(6.15, 16.4),
        fontsize=11,
        color=MUTED,
        arrowprops={"arrowstyle": "->", "color": MUTED},
    )
    ax.annotate(
        _L(lang, "13 completes the turn", "13 完成转折"),
        xy=(5, 13),
        xytext=(6.15, 11.6),
        fontsize=11,
        color=ORANGE,
        arrowprops={"arrowstyle": "->", "color": ORANGE},
    )
    ax.set_xlim(-0.3, 9.2)
    ax.set_ylim(9.2, 18.2)
    ax.set_xlabel(_L(lang, "bar number", "K 线序号"))
    ax.set_ylabel(_L(lang, "close", "收盘价"))
    clean(ax)
    return finish(fig, path, lang)


def fig_effort_handmade(path: Path, lang: str = "en") -> Path:
    """The same toy, now with the function's own reading written on the waves."""
    close = pd.Series(WEIS_TOY_CLOSE, dtype=float)
    result = weis_waves(close, WEIS_TOY_VOLUME, WEIS_TOY_REVERSAL)
    title = _L(lang, "The second up wave spent more volume to travel less", "第二段向上的波，用了更多成交量，却走得更近")
    subtitle = _L(
        lang,
        "Made-up numbers, run through the wave function. The reading compares each finished wave with the previous one in the same direction.",
        "这些数字是编的，再交给波段函数。比较的是同一方向上、已经走完的前一段。",
    )
    fig, axes = new_figure(title, subtitle, figsize=(11.2, 7.0), nrows=2, lang=lang, height_ratios=[1.4, 1], sharex=True)
    ax, lower = axes
    ax.plot(close.index, close, color=INK, lw=1.2, marker="o", ms=4)
    for wave in result.waves.itertuples(index=False):
        color = WAVE_COLORS[wave.direction]
        xs = range(wave.start_iloc, wave.end_iloc + 1)
        ax.plot(list(xs), close.iloc[wave.start_iloc : wave.end_iloc + 1], color=color, lw=2.6)
        width = max(wave.end_iloc - wave.start_iloc, 0.8)
        lower.bar(
            wave.start_iloc + (wave.end_iloc - wave.start_iloc) / 2,
            wave.volume,
            width=width,
            color=color,
            align="center",
        )
    second = result.waves.iloc[2]
    ax.annotate(
        second.reading_zh if lang == "zh" else second.reading_en,
        xy=(second.end_iloc, second.end_close),
        xytext=(6.5, 17.2),
        fontsize=11,
        color=WAVE_COLORS["up"],
        arrowprops={"arrowstyle": "->", "color": WAVE_COLORS["up"]},
    )
    ax.set_ylabel(_L(lang, "close", "收盘价"))
    clean(ax)
    lower.set_ylabel(_L(lang, "wave volume", "这一段的成交量"))
    lower.set_xlabel(_L(lang, "bar number. Each block is one whole wave, not one bar.", "K 线序号。每一块是一整段波，不是一根 K 线。"))
    clean(lower)
    return finish(fig, path, lang)


def _shade_price_waves(ax, dates, close, bars) -> None:
    start = 0
    ids = bars["wave_id"].to_numpy()
    directions = bars["direction"].to_numpy()
    for i in range(1, len(ids) + 1):
        if i == len(ids) or ids[i] != ids[start]:
            direction = directions[start]
            if ids[start] and direction in WAVE_COLORS:
                ax.plot(
                    dates[start:i],
                    close[start:i],
                    color=WAVE_COLORS[direction],
                    lw=2.0,
                )
            start = i


def fig_weis_chart(path: Path, lang: str = "en") -> Path:
    """Waves on the invented daily series. Five percent is a display choice."""
    frame = synthetic_daily()
    result = weis_waves(frame["close"], frame["volume"], 0.05, mode="percent")
    title = _L(lang, "Wave volume on the practice series", "练习数据上的波段成交量")
    subtitle = _L(
        lang,
        "A turn needs a 5% move back from the extreme close. 5% is so the picture stays readable, not a setting from Weis.",
        "从极端收盘价往回走 5% 才算转折。5% 是为了让这张图好读，不是韦斯规定的参数。",
    )
    fig, axes = new_figure(title, subtitle, figsize=(11.6, 7.2), nrows=2, lang=lang, height_ratios=[1.35, 1], sharex=True)
    ax, lower = axes
    ax.plot(frame["date"], frame["close"], color="#d9e2ec", lw=1.2)
    _shade_price_waves(ax, frame["date"], frame["close"], result.bars)
    low = float(frame["close"].min())
    high = float(frame["close"].max())
    ax.set_ylim(low - 3, high + 8)
    set_ylabel(ax, _L(lang, "close", "收盘价"), lang)
    clean(ax)
    for wave in result.waves.itertuples(index=False):
        left = frame["date"].iloc[wave.start_iloc]
        right = frame["date"].iloc[wave.end_iloc]
        center = left + (right - left) / 2
        lower.bar(
            center,
            wave.volume / 1_000_000,
            width=max((right - left).days, 3),
            color=WAVE_COLORS[wave.direction],
            align="center",
        )
    lower.set_ylabel(_L(lang, "wave volume, millions", "波段成交量，百万"))
    clean(lower)
    fig.autofmt_xdate()
    return finish(fig, path, lang)


def fig_bar_effort(path: Path, lang: str = "en") -> Path:
    """Spread and volume on the same clock, around the sharp drop."""
    frame = synthetic_daily()
    pair = bar_effort_and_result(frame["high"], frame["low"], frame["volume"])
    close = frame["close"].to_numpy()
    worst = int(np.argmin(close[10:] - close[:-10])) + 10
    left = max(0, worst - 15)
    right = min(len(frame), worst + 20)
    view = frame.iloc[left:right]
    viewed = pair.iloc[left:right]
    title = _L(lang, "On a single bar, effort is volume and result is the high-low spread", "在一根 K 线上，努力是成交量，结果是最高价到最低价的距离")
    subtitle = _L(
        lang,
        "A short window around the sharp drop in the practice series. Tall bars are not instructions.",
        "取练习数据里急跌附近的一小段。柱子高并不表示该做什么。",
    )
    fig, axes = new_figure(title, subtitle, figsize=(11.4, 6.8), nrows=2, lang=lang, sharex=True)
    ax, lower = axes
    ax.bar(view["date"], viewed["spread"], color=TEAL, width=1.2)
    ax.set_ylabel(_L(lang, "high minus low", "最高价减最低价"))
    clean(ax)
    lower.bar(view["date"], viewed["volume"] / 1_000_000, color=BLUE, width=1.2)
    lower.set_ylabel(_L(lang, "volume, millions", "成交量，百万"))
    clean(lower)
    fig.autofmt_xdate()
    return finish(fig, path, lang)
