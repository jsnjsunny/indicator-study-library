"""A study implementation of the Weis wave, from the public description.

David Weis adapted Wyckoff's "think in waves" idea. A wave here is a run of
closes in one direction. It continues until price turns back from the most
extreme close of that run by at least a chosen distance. The volume of the
wave is the sum of the volume on its bars. Comparing that volume (effort)
with the price distance (result) is why the wave is interesting. Weis's own
plugin page says the wave does not give automatic buy and sell signals.
This function does not either.

中文：大卫·韦斯把威科夫“用波段来想”的想法做成了波段成交量。这里的一段波，是
收盘价朝一个方向的连续运行。只有当收盘价从这段波最极端的那个收盘价往回走了
至少一段设定的距离，波才结束。这段波的成交量是里面每一根成交量的合计。拿
合计成交量（努力）和价格走出的距离（结果）对照，才是它想让你看的东西。
韦斯自己的说明写明：这个工具不提供自动买卖信号。本函数也不提供。

How a reversal is decided
-------------------------
Measure from the extreme close of the current wave, not from yesterday's
close. An up wave ends when a later close is at least the reversal distance
below the highest close of that wave. A down wave ends when a later close is
at least that distance above the lowest close. An exact tie counts as a turn.
If two bars share the extreme close, the later bar is the end.

Some forum descriptions instead flip the wave when one close differs from the
previous close by the threshold. That is a different rule. This file follows
the point-and-figure style reversal Weis describes: small pullbacks inside a
wave are ignored until they reach the reversal distance.

The turning bar stays with the wave that made the extreme, because that bar
printed the extreme close. The next wave's distance is still measured from
that same extreme, so the size of the move is not lost, and the volume is
not counted twice. Bars before the first wave has a direction are left blank.

Hindsight
---------
The end of a wave is the extreme bar. You only know it was the end after a
later bar has traveled the reversal distance. The picture is for studying a
finished chart. It is not a value you could have printed on the day of the
extreme and then left unchanged.

The last wave is still open. It is returned, and it is not compared with
earlier waves, because its extreme can still move.

The reversal distance is a display choice. Weis picked a distance by eye for
the market in front of him. Nothing here is "the" Weis setting. Percent mode
takes a fraction: 0.05 means 5 percent of the extreme close, not 5.

Sources
-------
David H. Weis, Trades About to Happen: A Modern Adaptation of the Wyckoff Method, Wiley, 2013.
The idea is described publicly, without a trading signal, at https://weisonwyckoff.com/weis-wave/.
Wyckoff's earlier wave charts are a different object. See ``wyckoff.py``.
This code is an original study of that public description. It is not the
commercial Weis Wave plugin and it is not copied from a chart script.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from indicator_study.moving_averages import as_series

SOURCES = (
    "David H. Weis, Trades About to Happen: A Modern Adaptation of the Wyckoff Method, Wiley, 2013.",
    "Weis Wave plugin description: https://weisonwyckoff.com/weis-wave/ . The page says the indicator does not provide automatic buy and sell signals.",
    "Richard Wyckoff taught wave charts earlier. The Stock Market Institute's Wyckoff Wave is a chart of leading stocks, not this calculation.",
    "Reversal rule used here: from the extreme close of the wave, by a user-chosen distance, in the spirit of the point-and-figure reversal Weis describes. A one-bar close-to-close threshold is a different rule and is not implemented.",
)

READING_TEXT = {
    "still_unfolding": ("still unfolding", "这段还在走，先不比较"),
    "first_in_direction": ("first wave in this direction", "这个方向上的第一段，没有更早的段可以比"),
    "more_effort_smaller_result": (
        "more effort, smaller result",
        "成交量更大，价格走出的距离却更小",
    ),
    "less_effort_larger_result": (
        "less effort, larger result",
        "成交量更小，价格走出的距离却更大",
    ),
    "moved_together": (
        "effort and result moved together",
        "成交量和价格距离同向变化",
    ),
    "cannot_compare": (
        "cannot compare with the previous wave",
        "上一段的距离或成交量是 0，没法比",
    ),
}


@dataclass(frozen=True)
class WeisResult:
    """``waves`` has one row per wave. ``bars`` has one row per input bar."""

    waves: pd.DataFrame
    bars: pd.DataFrame
    reversal: float
    mode: str


def _distance(level: float, reversal: float, mode: str) -> float:
    if mode == "absolute":
        distance = float(reversal)
    elif mode == "percent":
        distance = abs(float(level)) * float(reversal)
    else:
        raise ValueError("mode must be 'absolute' or 'percent'")
    if not np.isfinite(distance) or distance <= 0.0:
        raise ValueError("reversal distance must be a positive finite number")
    return float(distance)


def _readings(waves: list[dict], close: np.ndarray, volume: np.ndarray) -> None:
    last_confirmed: dict[str, dict | None] = {"up": None, "down": None}
    for wave in waves:
        progress = float(close[wave["extreme"]] - close[wave["origin"]])
        wave_volume = float(volume[wave["start"] : wave["end"] + 1].sum())
        wave["price_progress"] = progress
        wave["volume"] = wave_volume
        if not wave["confirmed"]:
            wave["reading"] = "still_unfolding"
            wave["compared_with"] = None
            continue
        previous = last_confirmed[wave["direction"]]
        last_confirmed[wave["direction"]] = wave
        if previous is None:
            wave["reading"] = "first_in_direction"
            wave["compared_with"] = None
            continue
        old_progress = abs(float(previous["price_progress"]))
        old_volume = float(previous["volume"])
        if old_progress == 0.0 or old_volume == 0.0:
            wave["reading"] = "cannot_compare"
            wave["compared_with"] = previous["wave_id"]
            continue
        progress_ratio = abs(progress) / old_progress
        volume_ratio = wave_volume / old_volume
        wave["compared_with"] = previous["wave_id"]
        if volume_ratio > 1.0 and progress_ratio < 1.0:
            wave["reading"] = "more_effort_smaller_result"
        elif volume_ratio < 1.0 and progress_ratio > 1.0:
            wave["reading"] = "less_effort_larger_result"
        else:
            wave["reading"] = "moved_together"


def weis_waves(close, volume, reversal: float, mode: str = "absolute") -> WeisResult:
    """Segment ``close`` into Weis-style waves and sum ``volume`` inside each one.

    See the module docstring for the reversal rule, the volume assignment,
    and the hindsight limit. ``reversal`` is a price distance in absolute
    mode, and a fraction of the extreme close in percent mode (0.05 means
    5 percent).
    """
    close_series = as_series(close, "close")
    volume_series = as_series(volume, "volume")
    if len(volume_series) != len(close_series):
        raise ValueError("close and volume must have the same length")
    closes = close_series.to_numpy(dtype=float)
    volumes = volume_series.to_numpy(dtype=float)
    if not np.isfinite(closes).all():
        raise ValueError("close must be finite on every bar")
    if not np.isfinite(volumes).all() or np.any(volumes < 0.0):
        raise ValueError("volume must be finite and zero or positive on every bar")
    # Validate the reversal once up front. Percent mode is checked again per extreme.
    if mode == "absolute":
        _distance(1.0, reversal, mode)
    elif mode == "percent":
        if not np.isfinite(reversal) or float(reversal) <= 0.0:
            raise ValueError("percent reversal must be a positive finite fraction")
    else:
        raise ValueError("mode must be 'absolute' or 'percent'")

    n = len(closes)
    waves: list[dict] = []
    current: dict | None = None
    direction = 0
    peak_i = 0
    trough_i = 0

    def finish(confirmed: bool) -> None:
        nonlocal current
        if current is None:
            return
        # A confirmed wave ends on the extreme close. The bars after that
        # extreme belong to the next wave. An open wave still owns every bar
        # through the end of the series, including a pullback that has not
        # yet reached the reversal distance. Its price progress is measured
        # to the extreme, not to that unfinished pullback.
        wave = {
            "direction": current["direction"],
            "origin": current["origin"],
            "start": current["start"],
            "extreme": current["extreme"],
            "end": current["extreme"] if confirmed else n - 1,
            "confirmed": confirmed,
        }
        if wave["start"] > wave["end"]:
            raise RuntimeError("wave ended before it started")
        waves.append(wave)
        if confirmed:
            current = None

    for t in range(1, n):
        if direction == 0:
            if closes[t] >= closes[peak_i]:
                peak_i = t
            if closes[t] <= closes[trough_i]:
                trough_i = t
            if closes[t] - closes[trough_i] >= _distance(closes[trough_i], reversal, mode) and t != trough_i:
                direction = 1
                current = {"direction": "up", "origin": trough_i, "start": trough_i, "extreme": t}
            elif closes[peak_i] - closes[t] >= _distance(closes[peak_i], reversal, mode) and t != peak_i:
                direction = -1
                current = {"direction": "down", "origin": peak_i, "start": peak_i, "extreme": t}
            continue

        if direction == 1:
            extreme = current["extreme"]
            if closes[t] >= closes[extreme]:
                current["extreme"] = t
            elif closes[extreme] - closes[t] >= _distance(closes[extreme], reversal, mode):
                finish(True)
                direction = -1
                current = {"direction": "down", "origin": extreme, "start": extreme + 1, "extreme": t}
        else:
            extreme = current["extreme"]
            if closes[t] <= closes[extreme]:
                current["extreme"] = t
            elif closes[t] - closes[extreme] >= _distance(closes[extreme], reversal, mode):
                finish(True)
                direction = 1
                current = {"direction": "up", "origin": extreme, "start": extreme + 1, "extreme": t}

    if current is not None:
        finish(False)

    for i, wave in enumerate(waves, start=1):
        wave["wave_id"] = i
    _readings(waves, closes, volumes)

    covered = np.zeros(n, dtype=bool)
    bar_id = np.zeros(n, dtype=int)
    bar_direction = np.array([""] * n, dtype=object)
    for wave in waves:
        sl = slice(wave["start"], wave["end"] + 1)
        if covered[sl].any():
            raise RuntimeError("waves overlap")
        covered[sl] = True
        bar_id[sl] = wave["wave_id"]
        bar_direction[sl] = wave["direction"]

    index = close_series.index
    wave_rows = []
    for wave in waves:
        reading_en, reading_zh = READING_TEXT[wave["reading"]]
        wave_rows.append(
            {
                "wave_id": wave["wave_id"],
                "direction": wave["direction"],
                "direction_zh": "向上" if wave["direction"] == "up" else "向下",
                "start_index": index[wave["start"]],
                "end_index": index[wave["end"]],
                "origin_index": index[wave["origin"]],
                "start_iloc": wave["start"],
                "end_iloc": wave["end"],
                "origin_iloc": wave["origin"],
                "n_bars": wave["end"] - wave["start"] + 1,
                "origin_close": float(closes[wave["origin"]]),
                "end_close": float(closes[wave["end"]]),
                "extreme_close": float(closes[wave["extreme"]]),
                "price_progress": wave["price_progress"],
                "volume": wave["volume"],
                "confirmed": wave["confirmed"],
                "compared_with": wave["compared_with"] if wave["compared_with"] is not None else pd.NA,
                "reading": wave["reading"],
                "reading_en": reading_en,
                "reading_zh": reading_zh,
            }
        )
    wave_frame = pd.DataFrame(wave_rows)
    bars = pd.DataFrame(
        {
            "wave_id": bar_id,
            "direction": bar_direction,
            "in_wave": bar_id > 0,
        },
        index=index,
    )
    return WeisResult(waves=wave_frame, bars=bars, reversal=float(reversal), mode=mode)
