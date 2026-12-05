"""Common moving averages, written out so the differences are visible.

A moving average is a smoother line drawn from recent prices. People use it
to see the general direction without every small wiggle. It does not know
the future, and it does not say when to buy or sell.

如果你只想记住三件事：在一条直线趋势上，简单平均和指数平均落后的距离差不多，
但拐弯之后指数平均会更快地贴上去。怀尔德平滑更慢。DEMA、TEMA、赫尔、零滞后
和 T3 都在想办法把滞后找回来，代价通常是更抖，或者会冲过价格。考夫曼和麦金利
则会故意变速。DEMA 和 TEMA 是 Patrick Mulloy 1994 年的做法。

The same idea in English: on a straight ramp, the simple average and the
exponential average lag by about the same distance, but after a turn the
exponential average hugs price sooner. Wilder smoothing lags more. DEMA,
TEMA, Hull, zero-lag EMA, and T3 try to buy some of that lag back, and the
usual price is extra wobble or an overshoot. Kaufman and McGinley change
speed on purpose.

Formula notes and sources are under each function. A picture-first lesson
is in ``notes/en/01-moving-averages.md`` and ``notes/zh/01-moving-averages.md``.
"""

from __future__ import annotations

import math

import numpy as np
import pandas as pd

SOURCES = (
    "Simple, weighted, and triangular averages are classical smoothing formulas, not one person's indicator.",
    "The charting EMA uses alpha = 2/(n+1). Patrick Mulloy records that this choice has the same steady-state lag on a straight line as an SMA of length n, namely (n-1)/2. See Mulloy, 'Smoothing Data With Faster Moving Averages,' Technical Analysis of Stocks & Commodities, January 1994.",
    "Wilder smoothing (alpha = 1/n) is the smoother inside RSI and ATR. J. Welles Wilder Jr., New Concepts in Technical Trading Systems, Trend Research, 1978.",
    "DEMA: Patrick G. Mulloy, 'Smoothing Data With Faster Moving Averages,' Technical Analysis of Stocks & Commodities, Vol. 12, No. 1, January 1994. DEMA = 2*EMA(price) - EMA(EMA(price)).",
    "TEMA: Patrick G. Mulloy, 'Smoothing Data With Less Lag,' Technical Analysis of Stocks & Commodities, Vol. 12, No. 2, February 1994. TEMA = 3*EMA1 - 3*EMA2 + EMA3.",
    "Hull moving average: Alan Hull, published description at https://alanhull.com/hull-moving-average. HMA = WMA(2*WMA(price, n/2) - WMA(price, n), round(sqrt(n))). Widely dated to 2005.",
    "Kaufman adaptive moving average: Perry J. Kaufman, Smarter Trading, McGraw-Hill, 1995. Efficiency ratio over n bars, smoothed between a fast period of 2 and a slow period of 30, with the smoothing constant squared.",
    "ALMA: Arnaud Legoux, 2009, often credited jointly to Dimitris Kouzis-Loukas. Gaussian weights on a window of n closes. This study uses offset 0.85 and sigma 6, the settings widely published with his description, and it does not floor the Gaussian center.",
    "McGinley Dynamic: John R. McGinley, introduced in the 1990s. A public walkthrough of the formula is Brian Twomey, 'The McGinley Dynamic,' Technical Analysis of Stocks & Commodities, March 2010. This study uses denominator n * (price/previous)^4, with no extra 0.6 multiplier.",
    "T3: Tim Tillson, 'Smoothing Techniques for More Accurate Signals,' Technical Analysis of Stocks & Commodities, January 1998. The default volume factor is his suggested 0.7. That factor is not traded volume.",
    "Zero-lag EMA: an EMA of a price series that has been shifted forward by (n-1)//2 bars. The construction is the one commonly published under the name ZLEMA. John Ehlers wrote extensively about reducing moving-average lag (for example Cybernetic Analysis for Stocks and Futures, Wiley, 2004); this file implements that published construction rather than a software vendor's function.",
)


def _require_period(period: int) -> int:
    if isinstance(period, bool) or not isinstance(period, (int, np.integer)):
        raise ValueError("period must be an integer of at least 1")
    period = int(period)
    if period < 1:
        raise ValueError("period must be an integer of at least 1")
    return period


def as_series(values, name: str = "value") -> pd.Series:
    """Return ``values`` as a float Series, keeping an existing index."""
    if isinstance(values, pd.Series):
        series = values.astype("float64")
        if series.name is None:
            series.name = name
        return series
    return pd.Series(np.asarray(values, dtype=float), dtype="float64", name=name)


def _first_full_window(values: np.ndarray, period: int) -> int | None:
    if len(values) < period:
        return None
    finite = np.isfinite(values).astype(np.int64)
    counts = np.convolve(finite, np.ones(period, dtype=np.int64), mode="valid")
    hits = np.flatnonzero(counts == period)
    if len(hits) == 0:
        return None
    return int(hits[0])


def _apply_weights(series: pd.Series, weights: np.ndarray, name: str) -> pd.Series:
    """Dot each full window with ``weights``. ``weights[0]`` belongs to the oldest bar."""
    values = series.to_numpy(dtype=float)
    period = len(weights)
    out = np.full(values.shape, np.nan)
    weights = np.asarray(weights, dtype=float)
    for end in range(period - 1, len(values)):
        window = values[end - period + 1 : end + 1]
        if np.isfinite(window).all():
            out[end] = float(np.dot(window, weights))
    return pd.Series(out, index=series.index, name=name)


def _recursive(series: pd.Series, period: int, alpha: float, name: str) -> pd.Series:
    """Seed with the mean of the first full window, then ``y = alpha*x + (1-alpha)*y_prev``."""
    period = _require_period(period)
    if not np.isfinite(alpha) or not 0.0 < alpha <= 1.0:
        raise ValueError("alpha must be greater than 0 and at most 1")
    values = series.to_numpy(dtype=float)
    out = np.full(values.shape, np.nan)
    start = _first_full_window(values, period)
    if start is None:
        return pd.Series(out, index=series.index, name=name)
    seed_at = start + period - 1
    out[seed_at] = float(np.mean(values[start : seed_at + 1]))
    for t in range(seed_at + 1, len(values)):
        price = values[t]
        prev = out[t - 1]
        if not np.isfinite(price) or not np.isfinite(prev):
            out[t] = np.nan
            continue
        out[t] = alpha * price + (1.0 - alpha) * prev
    return pd.Series(out, index=series.index, name=name)


def sma_weights(period: int) -> np.ndarray:
    """Equal weights. The oldest bar is on the left."""
    period = _require_period(period)
    return np.full(period, 1.0 / period)


def wma_weights(period: int) -> np.ndarray:
    """Linear weights 1, 2, ..., n. The newest bar gets weight n."""
    period = _require_period(period)
    weights = np.arange(1, period + 1, dtype=float)
    return weights / weights.sum()


def ema_shape_weights(period: int) -> np.ndarray:
    """The shape of an EMA's memory, kept for ``period`` bars and rescaled.

    A real EMA never fully forgets older prices. This helper drops everything
    older than the window and rescales what remains, so a bar chart can show
    the shape. Do not treat the result as the exact EMA calculation.
    """
    period = _require_period(period)
    alpha = 2.0 / (period + 1.0)
    lags_from_newest = np.arange(period - 1, -1, -1, dtype=float)
    raw = alpha * (1.0 - alpha) ** lags_from_newest
    return raw / raw.sum()


def triangular_weights(period: int) -> np.ndarray:
    """Weights that climb to the middle of the window and then fall."""
    period = _require_period(period)
    if period == 1:
        return np.ones(1)
    half = period // 2
    if period % 2 == 1:
        rising = np.arange(1, half + 2, dtype=float)
        falling = np.arange(half, 0, -1, dtype=float)
    else:
        rising = np.arange(1, half + 1, dtype=float)
        falling = np.arange(half, 0, -1, dtype=float)
    weights = np.concatenate([rising, falling])
    return weights / weights.sum()


def alma_weights(period: int, offset: float = 0.85, sigma: float = 6.0) -> np.ndarray:
    """Gaussian weights. Index 0 is the oldest close in the window.

    ``m = offset * (period - 1)`` is used as a real number. Some software
    floors ``m``. This study does not, and the docstring says so.
    """
    period = _require_period(period)
    offset = float(offset)
    sigma = float(sigma)
    if not 0.0 <= offset <= 1.0:
        raise ValueError("offset must be between 0 and 1")
    if not np.isfinite(sigma) or sigma <= 0.0:
        raise ValueError("sigma must be a positive finite number")
    if period == 1:
        return np.ones(1)
    center = offset * (period - 1)
    width = period / sigma
    positions = np.arange(period, dtype=float)
    weights = np.exp(-((positions - center) ** 2) / (2.0 * width * width))
    return weights / weights.sum()


def sma(series, period: int) -> pd.Series:
    """Simple moving average: the ordinary mean of the last ``period`` values.

    Plotted on the newest bar of the window, which is the usual charting
    convention. That choice is part of why the line looks late. See the
    window picture in the notes.

    Source: classical moving average. No single inventor.
    """
    series = as_series(series, "value")
    return _apply_weights(series, sma_weights(period), "sma")


def ema(series, period: int) -> pd.Series:
    """Exponential moving average, charting form.

    ``alpha = 2 / (period + 1)``

    ``EMA_t = alpha * price_t + (1 - alpha) * EMA_{t-1}``

    The first value is the simple average of the first ``period`` finite
    bars, not the first price alone. Later gaps stay blank: once a value is
    missing, the line does not quietly restart.

    On a straight line, after the start-up has faded, this lags by
    ``(period - 1) / 2`` bars, the same steady lag as an SMA of the same
    length. Mulloy states that identity in the January 1994 article cited
    in the module sources.
    """
    series = as_series(series, "value")
    period = _require_period(period)
    alpha = 2.0 / (period + 1.0)
    return _recursive(series, period, alpha, "ema")


def wma(series, period: int) -> pd.Series:
    """Linear weighted moving average.

    The oldest close in the window is multiplied by 1, the next by 2, and
    the newest by ``period``. Divide by the sum of those weights.

    Source: classical weighted average.
    """
    series = as_series(series, "value")
    return _apply_weights(series, wma_weights(period), "wma")


def wilder_ma(series, period: int) -> pd.Series:
    """Wilder's smoother, also called RMA or SMMA.

    Same recursion as an EMA, but ``alpha = 1 / period``. The seed is again
    the simple average of the first window. Because the fade is slower, the
    steady lag on a straight ramp is ``period - 1`` bars, not ``(period - 1) / 2``.

    Source: J. Welles Wilder Jr., New Concepts in Technical Trading Systems, 1978.
    """
    series = as_series(series, "value")
    period = _require_period(period)
    return _recursive(series, period, 1.0 / period, "wilder")


def triangular_ma(series, period: int) -> pd.Series:
    """Triangular moving average: symmetric weights that peak in the middle.

    This is the explicit weight definition, not the shortcut of taking an
    SMA of an SMA. Those two are related, but they are not the same series
    for every length, so the notes and the tests use the weights.
    """
    series = as_series(series, "value")
    return _apply_weights(series, triangular_weights(period), "triangular")


def vwma(price, volume, period: int) -> pd.Series:
    """Volume-weighted moving average.

    ``VWMA = sum(price * volume, period) / sum(volume, period)``

    A bar with more volume pulls the line harder. If the volumes in a window
    sum to zero, that point is left blank.
    """
    price = as_series(price, "price")
    volume = as_series(volume, "volume")
    if len(volume) != len(price):
        raise ValueError("price and volume must have the same length")
    volume = pd.Series(volume.to_numpy(dtype=float), index=price.index, name="volume")
    period = _require_period(period)
    weighted = price * volume
    numerator = weighted.rolling(period, min_periods=period).sum()
    denominator = volume.rolling(period, min_periods=period).sum()
    finite = price.notna() & volume.notna()
    finite_count = finite.rolling(period, min_periods=period).sum()
    out = numerator / denominator
    out = out.where((finite_count == period) & (denominator != 0))
    return out.rename("vwma")


def dema(series, period: int) -> pd.Series:
    """Double exponential moving average.

    ``DEMA = 2 * EMA(price) - EMA(EMA(price))``

    Both EMAs use the same period. Mulloy built this so that, on a straight
    ramp, the steady lag of a single EMA is removed. It is not "an EMA with
    half the period," and it is not two EMAs added together.

    Source: Patrick G. Mulloy, TASC, January 1994.
    """
    series = as_series(series, "value")
    first = ema(series, period)
    second = ema(first, period)
    return (2.0 * first - second).rename("dema")


def tema(series, period: int) -> pd.Series:
    """Triple exponential moving average.

    ``TEMA = 3 * EMA1 - 3 * EMA2 + EMA3``

    ``EMA1`` smooths price, ``EMA2`` smooths ``EMA1``, and ``EMA3`` smooths
    ``EMA2``. This is not the same thing as an EMA applied three times
    (that would be ``EMA3`` alone).

    Source: Patrick G. Mulloy, TASC, February 1994.
    """
    series = as_series(series, "value")
    first = ema(series, period)
    second = ema(first, period)
    third = ema(second, period)
    return (3.0 * first - 3.0 * second + third).rename("tema")


def hull_ma(series, period: int) -> pd.Series:
    """Hull moving average.

    ``half = period // 2`` (at least 1)

    ``root = round(sqrt(period))`` (at least 1; Python's round-half-even)

    ``raw = 2 * WMA(price, half) - WMA(price, period)``

    ``HMA = WMA(raw, root)``

    Integer division and rounding are part of the definition used here.
    Two programs can differ slightly when ``sqrt(period)`` lands on a .5.

    Source: Alan Hull, https://alanhull.com/hull-moving-average.
    """
    series = as_series(series, "value")
    period = _require_period(period)
    half = max(1, period // 2)
    root = max(1, int(round(math.sqrt(period))))
    raw = 2.0 * wma(series, half) - wma(series, period)
    return wma(raw, root).rename("hull")


def kama(series, period: int = 10, fast: int = 2, slow: int = 30) -> pd.Series:
    """Kaufman adaptive moving average.

    Efficiency ratio at bar t, over ``period`` steps::

        change = abs(price_t - price_{t-period})
        noise = sum of abs(price_i - price_{i-1}) for those same steps
        ER = change / noise     (ER = 1 when noise is 0, a perfectly straight path)

    Smoothing constants, then squared, as Kaufman published the adaptive form::

        fast_sc = 2 / (fast + 1)
        slow_sc = 2 / (slow + 1)
        SC = (ER * (fast_sc - slow_sc) + slow_sc) ** 2
        KAMA_t = KAMA_{t-1} + SC * (price_t - KAMA_{t-1})

    The line starts at the price on the first bar where a full efficiency
    window exists (index ``period``). ``fast`` must be a shorter period than
    ``slow``. The defaults 10, 2, and 30 are the commonly published teaching
    settings, not a claim that they are the best settings for trading.

    Source: Perry J. Kaufman, Smarter Trading, 1995.
    """
    series = as_series(series, "value")
    period = _require_period(period)
    fast = _require_period(fast)
    slow = _require_period(slow)
    if fast >= slow:
        raise ValueError("fast must be a shorter period than slow")
    values = series.to_numpy(dtype=float)
    out = np.full(values.shape, np.nan)
    if len(values) <= period:
        return pd.Series(out, index=series.index, name="kama")
    if not np.isfinite(values[period]):
        return pd.Series(out, index=series.index, name="kama")
    fast_sc = 2.0 / (fast + 1.0)
    slow_sc = 2.0 / (slow + 1.0)
    out[period] = values[period]
    for t in range(period + 1, len(values)):
        price = values[t]
        prev = out[t - 1]
        window = values[t - period : t + 1]
        steps = np.diff(window)
        if not np.isfinite(price) or not np.isfinite(prev) or not np.isfinite(steps).all():
            out[t] = np.nan
            continue
        noise = float(np.abs(steps).sum())
        change = abs(float(price - values[t - period]))
        efficiency = 1.0 if noise == 0.0 else change / noise
        smoothing = (efficiency * (fast_sc - slow_sc) + slow_sc) ** 2
        out[t] = prev + smoothing * (price - prev)
    return pd.Series(out, index=series.index, name="kama")


def alma(series, period: int, offset: float = 0.85, sigma: float = 6.0) -> pd.Series:
    """Arnaud Legoux moving average.

    Each point is the weighted average of the last ``period`` closes, using
    :func:`alma_weights`. Defaults follow the settings published with the
    method: offset 0.85, sigma 6.

    Source: Arnaud Legoux, 2009.
    """
    series = as_series(series, "value")
    return _apply_weights(series, alma_weights(period, offset, sigma), "alma")


def mcginley_dynamic(series, period: int = 20, k: float = 1.0) -> pd.Series:
    """McGinley Dynamic.

    The first value is the simple average of the first ``period`` bars. After that::

        MD_t = MD_{t-1} + (price_t - MD_{t-1}) / (k * period * (price_t / MD_{t-1}) ** 4)

    ``k`` defaults to 1, which is the basic published formula. Some charting
    programs multiply the denominator by 0.6; pass ``k=0.6`` if you want to
    study that variant, and say so when you compare pictures. Prices and the
    running value must stay positive. A non-positive price stops the line.

    The default period here is 20 so it can sit next to the other averages
    in the lesson. McGinley did not hand down one official length.

    Sources: John R. McGinley, 1990s; formula walkthrough in Brian Twomey, TASC, March 2010.
    """
    series = as_series(series, "value")
    period = _require_period(period)
    k = float(k)
    if not np.isfinite(k) or k <= 0.0:
        raise ValueError("k must be a positive finite number")
    values = series.to_numpy(dtype=float)
    out = np.full(values.shape, np.nan)
    start = _first_full_window(values, period)
    if start is None:
        return pd.Series(out, index=series.index, name="mcginley")
    seed_at = start + period - 1
    seed = float(np.mean(values[start : seed_at + 1]))
    if seed <= 0.0:
        return pd.Series(out, index=series.index, name="mcginley")
    out[seed_at] = seed
    for t in range(seed_at + 1, len(values)):
        prev = out[t - 1]
        price = values[t]
        if (
            not np.isfinite(prev)
            or not np.isfinite(price)
            or prev <= 0.0
            or price <= 0.0
        ):
            out[t] = np.nan
            continue
        out[t] = prev + (price - prev) / (k * period * (price / prev) ** 4)
    return pd.Series(out, index=series.index, name="mcginley")


def zlema(series, period: int) -> pd.Series:
    """Zero-lag EMA, in the commonly published construction.

    ``lag = (period - 1) // 2``

    ``adjusted_t = price_t + (price_t - price_{t-lag})``

    ``ZLEMA = EMA(adjusted, period)``

    On a straight ramp, when ``period`` is odd, ``lag`` equals the EMA's
    steady lag, so the line sits on the ramp once it has started. When
    ``period`` is even, integer division leaves about half a bar. The notes
    treat that as part of this definition, not as a defect to hide.

    See the module sources for the attribution limit: this is the published
    ZLEMA construction, not a claim that one Ehlers formula is being reproduced line for line.
    """
    series = as_series(series, "value")
    period = _require_period(period)
    lag = (period - 1) // 2
    adjusted = series + (series - series.shift(lag))
    return ema(adjusted, period).rename("zlema")


def t3(series, period: int, volume_factor: float = 0.7) -> pd.Series:
    """Tillson T3 moving average.

    Let ``a`` be the volume factor, default 0.7, and let ``e1`` ... ``e6``
    be six nested EMAs of ``price`` (each one smooths the previous one)::

        c1 = -a**3
        c2 = 3*a**2 + 3*a**3
        c3 = -6*a**2 - 3*a - 3*a**3
        c4 = 1 + 3*a + a**3 + 3*a**2
        T3 = c1*e6 + c2*e5 + c3*e4 + c4*e3

    The name "volume factor" does not mean share volume. It is Tillson's
    mixing dial. This study keeps the name so you can recognize it in other
    writing, and it only accepts a value from 0 to 1.

    Source: Tim Tillson, TASC, January 1998.
    """
    series = as_series(series, "value")
    volume_factor = float(volume_factor)
    if not np.isfinite(volume_factor) or not 0.0 <= volume_factor <= 1.0:
        raise ValueError("volume_factor must be between 0 and 1")
    e1 = ema(series, period)
    e2 = ema(e1, period)
    e3 = ema(e2, period)
    e4 = ema(e3, period)
    e5 = ema(e4, period)
    e6 = ema(e5, period)
    a = volume_factor
    c1 = -(a**3)
    c2 = 3.0 * a**2 + 3.0 * a**3
    c3 = -6.0 * a**2 - 3.0 * a - 3.0 * a**3
    c4 = 1.0 + 3.0 * a + a**3 + 3.0 * a**2
    return (c1 * e6 + c2 * e5 + c3 * e4 + c4 * e3).rename("t3")


def textbook_ramp_lag(name: str, period: int) -> float | None:
    """Steady lag, in bars, of a unit-slope ramp, where a textbook value exists.

    A unit slope means the price increases by 1 each bar. The lag in bars is
    then the same number as ``price - average``. ``None`` means this study
    does not claim a single textbook lag for that average.
    """
    period = _require_period(period)
    if name in {"sma", "ema"}:
        return (period - 1) / 2.0
    if name == "wilder":
        return float(period - 1)
    if name in {"dema", "tema"}:
        return 0.0
    if name == "zlema" and period % 2 == 1:
        return 0.0
    return None


_COMPUTERS = {
    "sma": lambda price, period, volume, kwargs: sma(price, period),
    "ema": lambda price, period, volume, kwargs: ema(price, period),
    "wma": lambda price, period, volume, kwargs: wma(price, period),
    "wilder": lambda price, period, volume, kwargs: wilder_ma(price, period),
    "triangular": lambda price, period, volume, kwargs: triangular_ma(price, period),
    "vwma": lambda price, period, volume, kwargs: vwma(price, volume, period),
    "dema": lambda price, period, volume, kwargs: dema(price, period),
    "tema": lambda price, period, volume, kwargs: tema(price, period),
    "hull": lambda price, period, volume, kwargs: hull_ma(price, period),
    "kama": lambda price, period, volume, kwargs: kama(
        price,
        period,
        kwargs.get("fast", 2),
        kwargs.get("slow", 30),
    ),
    "alma": lambda price, period, volume, kwargs: alma(
        price,
        period,
        kwargs.get("offset", 0.85),
        kwargs.get("sigma", 6.0),
    ),
    "mcginley": lambda price, period, volume, kwargs: mcginley_dynamic(
        price,
        period,
        kwargs.get("k", 1.0),
    ),
    "zlema": lambda price, period, volume, kwargs: zlema(price, period),
    "t3": lambda price, period, volume, kwargs: t3(
        price,
        period,
        kwargs.get("volume_factor", 0.7),
    ),
}


def compute_average(name: str, price, period: int, volume=None, **kwargs) -> pd.Series:
    """Compute one named average. ``volume`` is required for ``vwma``."""
    key = name.lower()
    if key not in _COMPUTERS:
        known = ", ".join(sorted(_COMPUTERS))
        raise ValueError(f"unknown average {name!r}. Known names: {known}")
    if key == "vwma" and volume is None:
        raise ValueError("vwma needs a volume series")
    return _COMPUTERS[key](price, period, volume, kwargs)


def average_names() -> list[str]:
    """Stable teaching order, not alphabetical order."""
    return [
        "sma",
        "ema",
        "wma",
        "wilder",
        "triangular",
        "vwma",
        "dema",
        "tema",
        "hull",
        "kama",
        "alma",
        "mcginley",
        "zlema",
        "t3",
    ]


def catalog() -> pd.DataFrame:
    """One beginner sentence per average, in English and Chinese."""
    rows = [
        ("sma", "简单移动平均", "Ordinary average of the last n closes. Every close counts the same.", "最近 n 个收盘价的普通平均。每一根的分量一样。"),
        ("ema", "指数移动平均", "Fading memory: newer closes count more. Charting fade is 2/(n+1).", "越近的收盘价分量越大。图上常见的衰减速度是 2/(n+1)。"),
        ("wma", "线性加权平均", "Newest close gets weight n, then n-1, down to 1 for the oldest.", "最新收盘价权重是 n，往前依次减 1，最旧的是 1。"),
        ("wilder", "怀尔德平滑", "Wilder's slower EMA, the smoother inside RSI and ATR. Fade is 1/n.", "怀尔德用的更慢指数平均，RSI 和 ATR 里面就是它。衰减是 1/n。"),
        ("triangular", "三角移动平均", "Weights rise to the middle of the window, then fall. Smooth and slower to turn.", "权重在窗口中间最高。很平滑，拐弯也比较慢。"),
        ("vwma", "成交量加权平均", "Like an SMA, except busier bars pull harder.", "像简单平均，但成交量大的那根更有分量。"),
        ("dema", "双重指数平均", "Mulloy's 1994 mix that removes the usual EMA lag on a straight ramp.", "马洛伊 1994 年的组合，用来消掉直线趋势上 EMA 的滞后。"),
        ("tema", "三重指数平均", "Mulloy's next mix, using three EMA layers, for a curving trend.", "马洛伊的下一步，混合三层 EMA，照顾弯曲的趋势。"),
        ("hull", "赫尔移动平均", "Hull's mix of a fast and a slow weighted average, smoothed once more.", "赫尔把一快一慢两条加权平均合成，再平滑一次。"),
        ("kama", "考夫曼自适应平均", "Speeds up on a straight path and slows down when price is choppy.", "价格走直线时跟得快，来回乱晃时放慢。"),
        ("alma", "勒古移动平均", "A Gaussian hump of weights, shifted toward the newer bars.", "一座偏向较新 K 线的高斯权重山丘。"),
        ("mcginley", "麦金利动态线", "Takes bigger steps when price runs away, and chases a drop faster than a rise.", "价格离它越远步子越大，下跌时比上涨时追得更快。"),
        ("zlema", "零滞后指数平均", "An EMA of a price nudged forward by about half a window.", "先把价格朝前补大约半个窗口，再做 EMA。"),
        ("t3", "蒂尔森 T3", "Tillson's 1998 smoother. Its 'volume factor' is a dial, not share volume.", "蒂尔森 1998 年的平滑线。所谓 volume factor 是旋钮，不是成交量。"),
    ]
    return pd.DataFrame(rows, columns=["name", "name_zh", "plain_en", "plain_zh"])


def measured_ramp_lag(name: str, period: int, length: int = 500, tail: int = 80) -> float:
    """Mean ``price - average`` over the last ``tail`` bars of a unit ramp.

    On a unit ramp the price increase per bar is 1, so this number is the lag
    in bars. It is a lab measurement, not a property of a market.
    """
    price = pd.Series(np.arange(length, dtype=float))
    volume = pd.Series(np.ones(length), index=price.index)
    average = compute_average(name, price, period, volume)
    gap = (price - average).iloc[-tail:]
    if not np.isfinite(gap.to_numpy()).all():
        raise ValueError(f"{name} never settled on a ramp of length {length}")
    return float(gap.mean())
