"""Pictures for the stage-analysis lesson."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.patches import Patch

from indicator_study.charts._style import (
    BLUE,
    INK,
    MUTED,
    STAGE_COLORS,
    clean,
    finish,
    new_figure,
    set_ylabel,
)
from indicator_study.synthetic import synthetic_weekly
from indicator_study.teaching_series import (
    STAGE_TOY_CLOSE,
    STAGE_TOY_FLAT_THRESHOLD,
    STAGE_TOY_SLOPE_LOOKBACK,
    STAGE_TOY_WINDOW,
)
from indicator_study.weinstein import STAGE_TEXT, weinstein_stages


def _L(lang: str, en: str, zh: str) -> str:
    return zh if lang == "zh" else en


def _stage_name(code: int, lang: str) -> str:
    en, zh = STAGE_TEXT[int(code)]
    return zh if lang == "zh" else en


def _shade_runs(ax, x, labels, colors) -> None:
    x = list(x)
    labels = [("" if pd.isna(label) else str(label)) for label in labels]
    start = 0
    for i in range(1, len(labels) + 1):
        if i == len(labels) or labels[i] != labels[start]:
            color = colors.get(labels[start])
            if color is not None:
                left = x[start]
                if i < len(x):
                    right = x[i]
                elif len(x) >= 2:
                    right = x[-1] + (x[-1] - x[-2])
                else:
                    right = x[-1] + 1
                ax.axvspan(left, right, color=color, lw=0, zorder=0)
            start = i


def fig_stage_sketch(path: Path, lang: str = "en") -> Path:
    """A hand-drawn path. Not a calculation."""
    title = _L(lang, "The four stages, drawn as a tidy story", "四个阶段，画成一个整齐的故事")
    subtitle = _L(
        lang,
        "This sketch is not calculated. Real charts, and the next two pictures, are less tidy.",
        "这张是示意图，不是算出来的。真实的图，以及后面两张图，都没有这么整齐。",
    )
    fig, ax = new_figure(title, subtitle, figsize=(11.4, 6.5), lang=lang)
    xs = np.array([0, 12, 24, 36, 48, 60, 72, 84, 96, 108, 120])
    price = np.array([90, 70, 52, 46, 48, 62, 84, 100, 104, 86, 62])
    average = np.array([98, 88, 74, 60, 50, 52, 66, 82, 96, 100, 86])
    bands = [
        (0, 30, "declining"),
        (30, 52, "basing"),
        (52, 86, "advancing"),
        (86, 104, "topping"),
        (104, 120, "declining"),
    ]
    for left, right, name in bands:
        ax.axvspan(left, right, color=STAGE_COLORS[name], lw=0, zorder=0)
    ax.plot(xs, average, color=BLUE, lw=2.4, label=_L(lang, "a flattening and rising average", "会走平、也会抬头的均线"))
    ax.plot(xs, price, color=INK, lw=2.4, label=_L(lang, "price", "价格"))
    captions = {
        "en": {"declining": "4  declining", "basing": "1  basing", "advancing": "2  advancing", "topping": "3  topping"},
        "zh": {"declining": "4  下跌", "basing": "1  筑底", "advancing": "2  上涨", "topping": "3  筑顶"},
    }[lang]
    for name, x in (("declining", 15), ("basing", 41), ("advancing", 68), ("topping", 94)):
        ax.text(x, 120, captions[name], ha="center", va="center", fontsize=11, color=INK)
    ax.text(112, 108, captions["declining"], ha="center", va="center", fontsize=11, color=INK)
    ax.set_ylim(38, 132)
    ax.set_xlim(0, 120)
    ax.set_xticks([])
    set_ylabel(ax, _L(lang, "price, no units on purpose", "价格"), lang)
    ax.legend(frameon=False, loc="lower right")
    clean(ax, grid="y")
    return finish(fig, path, lang)


def fig_stage_toy(path: Path, lang: str = "en") -> Path:
    """The 18-bar example a reader can recompute."""
    close = pd.Series(STAGE_TOY_CLOSE, dtype=float)
    frame = weinstein_stages(
        close,
        window=STAGE_TOY_WINDOW,
        slope_lookback=STAGE_TOY_SLOPE_LOOKBACK,
        flat_threshold=STAGE_TOY_FLAT_THRESHOLD,
    )
    title = _L(lang, "Eighteen made-up closes, labeled by the rules", "十八个编出来的收盘价，按规则上色")
    subtitle = _L(
        lang,
        "Window 3, slope over 1 bar, flat cutoff 5%. Small on purpose, so you can redo it.",
        "窗口 3，斜率看 1 根，走平的界限是 5%。故意做小，方便你自己重算。",
    )
    fig, ax = new_figure(title, subtitle, figsize=(11.4, 6.4), lang=lang)
    labels = frame["stage_en"].tolist()
    _shade_runs(ax, close.index.to_list(), labels, STAGE_COLORS)
    ax.plot(close.index, close, color=INK, lw=2.0, marker="o", label=_L(lang, "close", "收盘价"))
    ax.plot(frame.index, frame["average"], color=BLUE, lw=2.0, label=_L(lang, "3-bar average", "3 根平均"))
    callouts = {
        3: _L(lang, "declining", "下跌"),
        6: _L(lang, "still basing", "仍是筑底"),
        9: _L(lang, "advancing", "上涨"),
        14: _L(lang, "topping", "筑顶"),
        16: _L(lang, "declining again", "再次下跌"),
    }
    offsets = {3: (1.2, 11.6), 6: (5.2, 10.6), 9: (8.3, 12.6), 14: (13.2, 9.4), 16: (15.2, 7.2)}
    for idx, text in callouts.items():
        ax.annotate(
            text,
            xy=(idx, close.iloc[idx]),
            xytext=offsets[idx],
            fontsize=10,
            color=INK,
            arrowprops={"arrowstyle": "->", "color": MUTED},
        )
    handles = [
        Patch(facecolor=STAGE_COLORS[name], edgecolor="none", label=_stage_name(code, lang))
        for code, name in ((4, "declining"), (1, "basing"), (2, "advancing"), (3, "topping"))
    ]
    ax.legend(handles=handles, frameon=False, loc="upper right")
    ax.set_xlim(-0.4, 18.2)
    ax.set_ylim(5.5, 15.2)
    ax.set_xlabel(_L(lang, "bar number", "K 线序号"))
    set_ylabel(ax, _L(lang, "price", "价格"), lang)
    clean(ax)
    return finish(fig, path, lang)


def fig_stage_chart(path: Path, lang: str = "en") -> Path:
    """The encoding on the invented weekly series. Flickers are left visible."""
    frame = synthetic_weekly()
    stages = weinstein_stages(frame["close"])
    joined = frame.join(stages)
    title = _L(lang, "The same rules on a weekly practice series", "同一套规则，用在周线练习数据上")
    subtitle = _L(
        lang,
        "30-week average, 5-week slope, 1% cutoff. Colors are names, not instructions. Short flickers are the cutoff twitching.",
        "30 周均线，5 周斜率，1% 的界限。颜色只是名字，不是指令。很短的色块是界限在抖动。",
    )
    fig, ax = new_figure(title, subtitle, figsize=(11.6, 6.6), lang=lang)
    labels = joined["stage_en"].tolist()
    _shade_runs(ax, joined["date"], labels, STAGE_COLORS)
    ax.plot(joined["date"], joined["close"], color=INK, lw=1.5, label=_L(lang, "weekly close", "周收盘价"))
    ax.plot(joined["date"], joined["average"], color=BLUE, lw=2.0, label=_L(lang, "30-week average", "30 周平均"))
    low = float(joined["close"].min())
    high = float(joined["close"].max())
    ax.set_ylim(low - 4, high + 14)
    names = [("warmup" if pd.isna(value) else str(value)) for value in labels]
    start = 0
    for i in range(1, len(names) + 1):
        if i == len(names) or names[i] != names[start]:
            length = i - start
            name = names[start]
            if name in STAGE_COLORS and length >= 15:
                mid = start + length // 2
                text = name if lang == "en" else _stage_name(_code(name), lang)
                ax.text(
                    joined["date"].iloc[mid],
                    0.90,
                    text,
                    transform=ax.get_xaxis_transform(),
                    ha="center",
                    va="top",
                    fontsize=11,
                    color=INK,
                    clip_on=True,
                )
            start = i
    ax.legend(frameon=False, loc="lower right")
    set_ylabel(ax, _L(lang, "price", "价格"), lang)
    clean(ax)
    fig.autofmt_xdate()
    return finish(fig, path, lang)


def _code(name: str) -> int:
    for code, (en, _zh) in STAGE_TEXT.items():
        if en == name:
            return code
    raise KeyError(name)
