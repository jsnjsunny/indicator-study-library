"""Williams' published ratio, including the made-up 10-bar lesson."""

import numpy as np
import pandas as pd
import pytest

from indicator_study.teaching_series import (
    VIX_TOY_CLOSE,
    VIX_TOY_LAST_VALUE,
    VIX_TOY_LOW,
    VIX_TOY_PERIOD,
)
from indicator_study.vixfix import williams_vix_fix


def test_toy_lesson_ends_at_40():
    out = williams_vix_fix(VIX_TOY_CLOSE, VIX_TOY_LOW, VIX_TOY_PERIOD)
    assert out.iloc[-1] == pytest.approx(VIX_TOY_LAST_VALUE)
    assert out.iloc[:-1].isna().all()


def test_hand_window_of_three():
    close = [10, 11, 12, 11, 13, 12, 14]
    low = [9, 10, 11, 10, 12, 11, 13]
    out = williams_vix_fix(close, low, 3)
    assert np.isnan(out.iloc[0]) and np.isnan(out.iloc[1])
    assert out.iloc[2] == pytest.approx((12 - 11) / 12 * 100)
    assert out.iloc[3] == pytest.approx((12 - 10) / 12 * 100)
    assert out.iloc[4] == pytest.approx((13 - 12) / 13 * 100)
    assert out.iloc[6] == pytest.approx((14 - 13) / 14 * 100)


def test_highest_close_includes_today_and_zero_is_blank():
    out = williams_vix_fix([5, 5, 8], [4, 4, 7], 3)
    assert out.iloc[-1] == pytest.approx((8 - 7) / 8 * 100)
    blank = williams_vix_fix([0, 0, 0], [0, 0, 0], 3)
    assert pd.isna(blank.iloc[-1])


def test_formula_is_not_clipped_when_the_bar_is_inconsistent():
    # A low above the highest close is bad OHLC. The ratio is still the published one.
    out = williams_vix_fix([10, 10, 10], [11, 11, 12], 3)
    assert out.iloc[-1] == pytest.approx((10 - 12) / 10 * 100)


def test_length_mismatch_is_an_error():
    with pytest.raises(ValueError):
        williams_vix_fix([1, 2, 3], [1, 2], 2)
