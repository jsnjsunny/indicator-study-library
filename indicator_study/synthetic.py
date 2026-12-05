"""Synthetic OHLC practice data.

The series in this module are invented. They are a random walk with a few
hand-set regimes, so a lesson can show a rise, a drop, a flat stretch, and
another rise without downloading anyone's market history. Nothing here is a
quotation, and nothing here is meant to look like a particular crash or a
particular stock.

中文：这里的价格是编出来的。它是一段带有几个手设阶段的随机游走，用来在课堂上
看见上涨、下跌和横盘。它不是任何交易所的行情，也不模仿某一次真实的崩盘或某只股票。

Recipe, daily and weekly
------------------------
Start at a chosen price. Each bar multiplies the price by ``exp(shock)``,
where ``shock`` is a normal draw with the regime's drift and volatility.
The open is the previous close. The high sits above the body by a positive
random wick scaled to that bar's volatility. The low sits below the body the
same way. Volume is a base size, larger when the bar's return is larger, times
a little noise. After that, prices are rounded to 4 decimals and volume to an
integer, and the high and low are pushed back out if rounding broke them.

The daily drop is steeper than the other regimes on purpose, so the VIX Fix
picture has an obvious spike. The weekly regimes are strong enough that a
30-week average has something to do. Both exaggerations are teaching choices.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

DAILY_SEED = 7
WEEKLY_SEED = 11
DAILY_START = 100.0
WEEKLY_START = 80.0

# (bars, drift per bar, volatility per bar)
DAILY_REGIMES = (
    (60, 0.0015, 0.008),
    (12, -0.028, 0.018),
    (40, 0.0022, 0.010),
    (25, -0.010, 0.014),
    (50, 0.0010, 0.009),
    (18, 0.0000, 0.020),
    (40, 0.0025, 0.010),
)
WEEKLY_REGIMES = (
    (36, -0.016, 0.018),
    (40, 0.0000, 0.012),
    (60, 0.013, 0.014),
    (36, 0.0000, 0.013),
    (40, -0.015, 0.018),
    (36, 0.0010, 0.012),
    (50, 0.012, 0.014),
)

SAMPLE_BLURB = {
    "daily": {
        "en": (
            "The daily practice series is invented. It drifts, then drops sharply on purpose, "
            "then recovers, chops, and drifts again. The drop is exaggerated so the VIX Fix spike "
            "is easy to see. It is not a historical crash."
        ),
        "zh": (
            "日线练习数据是编出来的。它先慢慢走，然后故意陡跌一段，再修复、震荡、继续走。"
            "下跌被夸大了，这样 VIX Fix 的尖峰才容易看见。它不是某一次真实的崩盘。"
        ),
    },
    "weekly": {
        "en": (
            "The weekly practice series is invented. The drifts are strong and the flat stretches "
            "are long, so a 30-week average has a clear story to tell. Real weekly charts are usually messier."
        ),
        "zh": (
            "周线练习数据是编出来的。趋势段比较强，横盘段比较长，好让 30 周均线有一段清楚的故事。"
            "真实的周线图通常更乱。"
        ),
    },
}


def data_dir() -> Path:
    """Repository ``data`` directory, next to the package when you run from a checkout."""
    return Path(__file__).resolve().parents[1] / "data"


def _build(
    regimes: tuple[tuple[int, float, float], ...],
    start: float,
    seed: int,
    freq: str,
    first_date: str,
) -> pd.DataFrame:
    lengths = [length for length, _drift, _vol in regimes]
    n = int(sum(lengths))
    drifts = np.concatenate(
        [np.full(length, drift) for length, drift, _vol in regimes]
    )
    vols = np.concatenate([np.full(length, vol) for length, _drift, vol in regimes])
    rng = np.random.default_rng(seed)
    shocks = rng.normal(0.0, 1.0, n) * vols + drifts
    close = start * np.exp(np.cumsum(shocks))
    open_ = np.empty(n)
    open_[0] = start
    open_[1:] = close[:-1]
    high = np.maximum(open_, close) + np.abs(rng.normal(0.0, 0.55, n)) * vols * close
    low = np.minimum(open_, close) - np.abs(rng.normal(0.0, 0.55, n)) * vols * close
    returns = np.abs(np.diff(np.log(close), prepend=np.log(open_[0])))
    volume = 800_000.0 * (1.0 + 12.0 * returns) * rng.uniform(0.75, 1.25, n)

    frame = pd.DataFrame(
        {
            "open": np.round(open_, 4),
            "high": np.round(high, 4),
            "low": np.round(low, 4),
            "close": np.round(close, 4),
            "volume": np.rint(volume).astype(int),
        }
    )
    frame["high"] = frame[["open", "close", "high"]].max(axis=1)
    frame["low"] = frame[["open", "close", "low"]].min(axis=1)
    if freq == "B":
        dates = pd.bdate_range(first_date, periods=n)
    elif freq == "W-FRI":
        dates = pd.date_range(first_date, periods=n, freq="W-FRI")
    else:
        raise ValueError("freq must be 'B' or 'W-FRI'")
    frame.insert(0, "date", dates)
    return frame


def synthetic_daily() -> pd.DataFrame:
    """Invented business-day bars. Seed and regimes are module constants."""
    return _build(DAILY_REGIMES, DAILY_START, DAILY_SEED, "B", "2018-01-02")


def synthetic_weekly() -> pd.DataFrame:
    """Invented Friday bars. Seed and regimes are module constants."""
    return _build(WEEKLY_REGIMES, WEEKLY_START, WEEKLY_SEED, "W-FRI", "2014-01-03")


def write_samples(directory: Path | None = None) -> tuple[Path, Path]:
    """Write both practice series to CSV. Returns the two paths."""
    folder = Path(directory) if directory is not None else data_dir()
    folder.mkdir(parents=True, exist_ok=True)
    daily_path = folder / "synthetic_daily.csv"
    weekly_path = folder / "synthetic_weekly.csv"
    synthetic_daily().to_csv(daily_path, index=False)
    synthetic_weekly().to_csv(weekly_path, index=False)
    return daily_path, weekly_path


def main() -> None:
    daily_path, weekly_path = write_samples()
    print(f"wrote {daily_path}")
    print(f"wrote {weekly_path}")


if __name__ == "__main__":
    main()
