"""The made-up Weis series, plus the reversal rule's edges."""

import pandas as pd
import pytest

from indicator_study.teaching_series import (
    WEIS_TOY_CLOSE,
    WEIS_TOY_REVERSAL,
    WEIS_TOY_VOLUME,
)
from indicator_study.weis_wave import weis_waves


def test_toy_waves_volumes_and_the_effort_reading():
    result = weis_waves(WEIS_TOY_CLOSE, WEIS_TOY_VOLUME, WEIS_TOY_REVERSAL)
    waves = result.waves
    assert waves["direction"].tolist() == ["up", "down", "up", "down"]
    assert waves["confirmed"].tolist() == [True, True, True, False]
    # Up 10 -> 16, volume on bars 0..3.
    assert waves.loc[0, "price_progress"] == pytest.approx(6)
    assert waves.loc[0, "volume"] == pytest.approx(200)
    # Down from 16 to 13, volume on bars 4..5. The extreme bar stays with the up wave.
    assert waves.loc[1, "price_progress"] == pytest.approx(-3)
    assert waves.loc[1, "volume"] == pytest.approx(80)
    # Next up wave, 13 -> 15, volume 800. More volume, less distance than the first up wave.
    assert waves.loc[2, "price_progress"] == pytest.approx(2)
    assert waves.loc[2, "volume"] == pytest.approx(800)
    assert waves.loc[2, "reading"] == "more_effort_smaller_result"
    assert waves.loc[2, "reading_zh"] == "成交量更大，价格走出的距离却更小"
    assert waves.loc[0, "reading"] == "first_in_direction"
    assert waves.loc[3, "reading"] == "still_unfolding"
    # No bar is counted twice, and the bars after the last confirmed extreme are in the open wave.
    assert result.bars["wave_id"].tolist() == [1, 1, 1, 1, 2, 2, 3, 3, 4, 4]


def test_a_small_pullback_stays_inside_the_open_wave():
    result = weis_waves([10, 12, 14, 13], [1, 1, 1, 5], 2)
    wave = result.waves.iloc[0]
    assert len(result.waves) == 1
    assert bool(wave["confirmed"]) is False
    assert wave["volume"] == pytest.approx(8)
    assert wave["price_progress"] == pytest.approx(4)
    assert result.bars["wave_id"].tolist() == [1, 1, 1, 1]


def test_a_slow_decline_does_not_flip_until_the_extreme_is_reached():
    # Each step is smaller than 2, but the drop from the high eventually reaches 2.
    close = [10, 11, 12, 11, 10, 9]
    volume = [1, 1, 1, 1, 1, 1]
    waves = weis_waves(close, volume, 2).waves
    assert waves.iloc[0]["direction"] == "up"
    assert waves.iloc[0]["end_close"] == pytest.approx(12)
    assert waves.iloc[1]["direction"] == "down"
    assert bool(waves.iloc[1]["confirmed"]) is False


def test_percent_mode_uses_a_fraction_of_the_extreme():
    close = [100, 103, 101, 100]
    volume = [1, 1, 1, 1]
    # 2% of 100 is 2, so 100 -> 103 starts an up wave. 2% of 103 is 2.06.
    # 103 -> 101 is only 2, so it does not turn. 103 -> 100 is 3, so it does.
    waves = weis_waves(close, volume, 0.02, mode="percent").waves
    assert waves.iloc[0]["direction"] == "up"
    assert waves.iloc[0]["end_close"] == pytest.approx(103)
    assert waves.iloc[1]["direction"] == "down"


def test_no_wave_when_price_never_moves_the_distance():
    result = weis_waves([10, 10.5, 10.2, 10.4], [1, 1, 1, 1], 2)
    assert result.waves.empty
    assert not result.bars["in_wave"].any()


def test_bad_volume_and_bad_mode_are_errors():
    with pytest.raises(ValueError):
        weis_waves([1, 2, 3], [1, -1, 1], 1)
    with pytest.raises(ValueError):
        weis_waves([1, 2, 3], [1, 1, 1], 0)
    with pytest.raises(ValueError):
        weis_waves([1, 2, 3], [1, 1, 1], 0.1, mode="ticks")


def test_less_effort_can_travel_farther():
    # First up wave is heavy and short. Second up wave is light and long.
    close = [10, 12, 11, 9, 12, 15, 13]
    volume = [100, 100, 10, 10, 5, 5, 1]
    waves = weis_waves(close, volume, 2).waves
    second_up = waves[(waves["direction"] == "up") & (waves["confirmed"])].iloc[-1]
    assert second_up["reading"] == "less_effort_larger_result"
