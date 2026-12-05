"""Tiny made-up series used by the notes, the charts, and the tests.

These numbers are not market data. They are short enough that a beginner can
recompute them with a calculator. The chart code and the tests both import
them from here, so the pictures and the checks stay on the same example.
"""

from __future__ import annotations

# Ten closes and lows. The highest close is 15. The last low is 9.
# With a window of 10, Williams' formula gives (15 - 9) / 15 * 100 = 40.
VIX_TOY_CLOSE = [10, 11, 12, 13, 14, 13, 12, 15, 14, 13]
VIX_TOY_LOW = [9.0, 10, 11, 12, 13, 12, 11, 14, 12, 9]
VIX_TOY_PERIOD = 10
VIX_TOY_LAST_VALUE = 40.0

# Eighteen closes for the stage walkthrough.
# Window 3, slope lookback 1, flat cutoff 0.05.
# See tests/test_weinstein.py for the hand-checked labels.
STAGE_TOY_CLOSE = [
    10,
    9,
    8,
    7,
    7,
    7,
    7,
    8,
    9,
    10,
    11,
    12,
    12,
    12,
    12,
    11,
    10,
    9,
]
STAGE_TOY_WINDOW = 3
STAGE_TOY_SLOPE_LOOKBACK = 1
STAGE_TOY_FLAT_THRESHOLD = 0.05

# Closes and volume for one Weis-wave walkthrough. Reversal distance is 2.
# Two upward waves: the second has more volume and less price progress.
WEIS_TOY_CLOSE = [10, 12, 14, 16, 15, 13, 14, 15, 14, 13]
WEIS_TOY_VOLUME = [50, 50, 50, 50, 40, 40, 400, 400, 10, 10]
WEIS_TOY_REVERSAL = 2.0
