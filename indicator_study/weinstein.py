"""A study encoding of Stan Weinstein's four stages.

Weinstein looked at weekly charts and a 30-week simple average of the weekly
closes. He described four stages of a major cycle:

1. Basing. After a decline, the average flattens and price oscillates around it.
2. Advancing. Price is above a rising average.
3. Topping. After an advance, the average flattens and price oscillates around it.
4. Declining. Price is below a falling average.

That is a way of reading a chart. The book also talks about volume, relative
strength, and whether a breakout has room. None of those are a single formula.
The function below is this library's explicit classroom version of the price
and the average only. The cutoffs are study choices, not numbers from the book.
Gray "unresolved" bars are intentional: a flat average can be a base or a top,
and the difference is what happened before. If that earlier trend is not on
the chart, the function refuses to guess.

中文：温斯坦用周线和 30 周简单平均来讲一个大循环的四个阶段。筑底发生在下跌
之后，上涨是价格站在上升的均线之上，筑顶发生在上涨之后，下跌是价格处在下降
的均线之下。书里还看成交量和相对强弱，那些没有被收成一个公式。下面的函数
只给“价格和均线”做一个课堂上说得清的版本。平坦的均线到底是底还是顶，要看
前面发生过什么。如果这段历史不在图里，函数就标成“方向未明”，而不是猜。

This does not mark entries, exits, or breakouts.

Sources
-------
Stan Weinstein, Secrets for Profiting in Bull and Bear Markets, McGraw-Hill, 1988.
A short public restatement: Investopedia, "Trading with Stage Analysis"
(https://www.investopedia.com/articles/investing/070715/trading-stage-analysis.asp).
The Investopedia article is a summary. The book is the source of the method.
This code is neither the book nor that article.

Pictures: ``notes/en/03-weinstein-stages.md`` and ``notes/zh/03-weinstein-stages.md``.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from indicator_study.moving_averages import _require_period, as_series, sma

SOURCES = (
    "Stan Weinstein, Secrets for Profiting in Bull and Bear Markets, McGraw-Hill, 1988.",
    "Investopedia, 'Trading with Stage Analysis,' https://www.investopedia.com/articles/investing/070715/trading-stage-analysis.asp (a secondary public summary).",
    "The numeric slope cutoff and the state labels in this module are a study encoding. Weinstein did not publish them as a formula.",
)

STAGE_TEXT = {
    0: ("unresolved", "方向未明"),
    1: ("basing", "筑底"),
    2: ("advancing", "上涨"),
    3: ("topping", "筑顶"),
    4: ("declining", "下跌"),
}


def weinstein_stages(
    close,
    window: int = 30,
    slope_lookback: int = 5,
    flat_threshold: float = 0.01,
) -> pd.DataFrame:
    """Label each bar with this study's four-stage encoding.

    Rules, applied once the average and its slope both exist:

    - Advancing (2) when the close is above the average and the average has
      risen by more than ``flat_threshold`` over the last ``slope_lookback`` bars.
    - Declining (4) when the close is below the average and the average has
      fallen by more than that cutoff.
    - Otherwise, if the last advancing or declining label was advancing, call
      it topping (3).
    - Otherwise, if the last of those was declining, call it basing (1).
    - Otherwise call it unresolved (0). The chart has not yet shown an advance
      or a decline, so a flat stretch cannot be classified.

    The slope is ``(average - average_then) / average_then``. A cutoff of
    0.01 means "more than 1 percent over the lookback," not 1 percent per bar.
    A close that lands exactly on the average is neither above nor below.

    Bars before the average and the slope exist are left as missing. Missing
    means "not enough data." Zero means "the data are there, and the earlier
    trend is not." Those are different.

    Defaults follow the weekly description: 30 bars, a 5-bar slope, and a 1
    percent cutoff. On a daily series you would choose a different window.
    This function does not resample. The notes say why.
    """
    window = _require_period(window)
    slope_lookback = _require_period(slope_lookback)
    flat_threshold = float(flat_threshold)
    if window < 2:
        raise ValueError("window must be at least 2")
    if not np.isfinite(flat_threshold) or flat_threshold < 0.0:
        raise ValueError("flat_threshold must be zero or a positive finite number")

    close = as_series(close, "close")
    average = sma(close, window)
    earlier = average.shift(slope_lookback)
    slope = (average - earlier) / earlier
    slope = slope.where(earlier > 0.0)

    close_values = close.to_numpy(dtype=float)
    average_values = average.to_numpy(dtype=float)
    slope_values = slope.to_numpy(dtype=float)
    stages = np.full(len(close), np.nan)
    last_trend: int | None = None

    for t in range(len(close)):
        avg = average_values[t]
        change = slope_values[t]
        price = close_values[t]
        if not np.isfinite(avg) or not np.isfinite(change) or not np.isfinite(price):
            continue
        rising = change > flat_threshold
        falling = change < -flat_threshold
        if rising and price > avg:
            stages[t] = 2
            last_trend = 2
        elif falling and price < avg:
            stages[t] = 4
            last_trend = 4
        elif last_trend == 2:
            stages[t] = 3
        elif last_trend == 4:
            stages[t] = 1
        else:
            stages[t] = 0

    stage = pd.Series(stages, index=close.index).astype("Int64")
    frame = pd.DataFrame(
        {
            "average": average,
            "slope": slope,
            "stage": stage,
        }
    )
    frame["stage_en"] = stage.map(lambda value: STAGE_TEXT.get(int(value), (None, None))[0] if pd.notna(value) else pd.NA)
    frame["stage_zh"] = stage.map(lambda value: STAGE_TEXT.get(int(value), (None, None))[1] if pd.notna(value) else pd.NA)
    return frame
