"""The stage toy is short enough to recompute by hand. These are those labels."""

import pandas as pd
import pytest

from indicator_study.teaching_series import (
    STAGE_TOY_CLOSE,
    STAGE_TOY_FLAT_THRESHOLD,
    STAGE_TOY_SLOPE_LOOKBACK,
    STAGE_TOY_WINDOW,
)
from indicator_study.weinstein import weinstein_stages


def _toy():
    return weinstein_stages(
        STAGE_TOY_CLOSE,
        window=STAGE_TOY_WINDOW,
        slope_lookback=STAGE_TOY_SLOPE_LOOKBACK,
        flat_threshold=STAGE_TOY_FLAT_THRESHOLD,
    )


def test_hand_checked_labels_on_the_toy():
    stages = _toy()["stage"]
    # Not enough bars for a slope yet.
    assert pd.isna(stages.iloc[0]) and pd.isna(stages.iloc[1]) and pd.isna(stages.iloc[2])
    # Falling average, price underneath: declining.
    assert int(stages.iloc[3]) == 4
    assert int(stages.iloc[4]) == 4
    # Average flattens after the decline: basing, including the early pop above the average.
    assert int(stages.iloc[5]) == 1
    assert int(stages.iloc[6]) == 1
    assert int(stages.iloc[7]) == 1
    # Average itself turns up and price is above it: advancing.
    assert list(map(int, stages.iloc[8:12])) == [2, 2, 2, 2]
    # After the advance, a flat average is a top, not a new base.
    assert int(stages.iloc[13]) == 3
    assert int(stages.iloc[14]) == 3
    assert int(stages.iloc[15]) == 3
    # Average turns down and price is below it: declining again.
    assert int(stages.iloc[16]) == 4
    assert int(stages.iloc[17]) == 4


def test_names_are_bilingual_and_warmup_is_not_unresolved():
    frame = _toy()
    assert frame["stage_en"].iloc[3] == "declining"
    assert frame["stage_zh"].iloc[5] == "筑底"
    assert frame["stage_en"].iloc[13] == "topping"
    assert pd.isna(frame["stage_en"].iloc[0])
    assert frame["stage_zh"].iloc[0] is pd.NA or pd.isna(frame["stage_zh"].iloc[0])


def test_a_flat_start_stays_unresolved_until_a_trend_appears():
    flat = [10, 10, 10, 10, 10, 10]
    frame = weinstein_stages(flat, window=3, slope_lookback=1, flat_threshold=0.05)
    labeled = frame["stage"].dropna()
    assert (labeled == 0).all()
    assert frame["stage_en"].dropna().eq("unresolved").all()


def test_cutoff_must_not_be_negative():
    with pytest.raises(ValueError):
        weinstein_stages([1, 2, 3, 4, 5], window=2, slope_lookback=1, flat_threshold=-0.1)
