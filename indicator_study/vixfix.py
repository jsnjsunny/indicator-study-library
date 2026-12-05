"""Larry Williams' VIX Fix, the 2007 formula only.

The VIX is a well-known fear gauge for the S&P 500, built from option prices.
Williams wanted a rough cousin of that gauge for markets that have no option
market. His fix uses the price bars themselves.

Plainly: look back over the recent closes, find the highest one, and ask how
far today's low sits below it, in percent. A large number means today's low
is far under that recent closing peak. A number near zero means today's low
is close to the recent closing peak. The line only grows when price is weak.
A rally does not push it up.

中文：它在问“今天的最低价，比最近这段收盘价的最高点低了百分之几”。数字大，
说明今天曾经掉到离近期收盘高点很远的地方。数字接近 0，说明最低价就在近期
收盘高点旁边。上涨本身不会把这条线抬高。

Williams was clear that this is a reference for the volatility background,
not a complete trading strategy. This function does not add the later
Bollinger-style bands or percentile spike rules from chart scripts. Those
are a 2014 popularization, not the 2007 formula.

Sources
-------
Larry Williams, "The VIX Fix," Active Trader, December 2007.
Williams also posted the article at https://ireallytrade.com/newsletters/VIXFix.pdf.
He chose 22 because a month has at most 22 trading days, and he said the
number was not optimized. He mentioned 26 as a more natural length on a
weekly chart. Pass ``period=26`` if you want to study that remark.

A picture-first lesson is in ``notes/en/02-williams-vixfix.md`` and
``notes/zh/02-williams-vixfix.md``.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from indicator_study.moving_averages import _require_period, as_series

SOURCES = (
    "Larry Williams, 'The VIX Fix,' Active Trader, December 2007.",
    "Author's posted copy: https://ireallytrade.com/newsletters/VIXFix.pdf",
    "Formula, in his notation: WVF = (Highest(Close, 22) - Low) / Highest(Close, 22) * 100.",
    "Later Bollinger-style bands and a percentile threshold were popularized by chart scripts (notably Chris Moody's 2014 script). They are not part of the 2007 article and are not computed here.",
)


def williams_vix_fix(close, low, period: int = 22) -> pd.Series:
    """Williams VIX Fix for each bar.

    ``highest`` is the highest close of the last ``period`` bars, including today.

    ``VIX Fix = (highest - low) / highest * 100``

    The first ``period - 1`` bars are blank, because the window is not full.
    If the highest close is 0, that bar is blank. The result is not clipped:
    on a normal bar the low is at or below every close, so the number is at
    least 0. A negative number means the low is above the highest close,
    which is inconsistent OHLC, and the formula is still applied as written.

    Parameters
    ----------
    close, low:
        The close and the low of each bar. Both are required. This study
        does not invent a low from the close.
    period:
        Lookback. Williams used 22. Use 26 if you are following his weekly remark.
    """
    period = _require_period(period)
    close = as_series(close, "close")
    low = as_series(low, "low")
    if len(low) != len(close):
        raise ValueError("close and low must have the same length")
    low = pd.Series(low.to_numpy(dtype=float), index=close.index, name="low")
    finite = close.notna() & low.notna()
    finite_count = finite.rolling(period, min_periods=period).sum()
    highest = close.rolling(period, min_periods=period).max()
    highest = highest.where(finite_count == period)
    out = (highest - low) / highest * 100.0
    out = out.where(highest != 0.0)
    out = out.where(np.isfinite(highest) & np.isfinite(low))
    return out.rename("williams_vix_fix")
