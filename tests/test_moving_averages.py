"""Hand-checked values for the averages whose formulas are unambiguous."""

import numpy as np
import pandas as pd
import pytest

from indicator_study.moving_averages import (
    alma,
    average_names,
    catalog,
    compute_average,
    dema,
    ema,
    ema_shape_weights,
    hull_ma,
    kama,
    mcginley_dynamic,
    measured_ramp_lag,
    sma,
    sma_weights,
    t3,
    tema,
    textbook_ramp_lag,
    triangular_ma,
    triangular_weights,
    vwma,
    wilder_ma,
    wma,
    wma_weights,
    zlema,
)


def test_sma_and_weights_match_a_hand_average():
    series = pd.Series([1.0, 2.0, 3.0, 4.0, 5.0])
    out = sma(series, 3)
    assert np.isnan(out.iloc[0]) and np.isnan(out.iloc[1])
    assert out.iloc[2] == pytest.approx(2.0)
    assert out.iloc[3] == pytest.approx(3.0)
    assert out.iloc[4] == pytest.approx(4.0)
    assert sma_weights(4).tolist() == pytest.approx([0.25, 0.25, 0.25, 0.25])


def test_wma_uses_weights_1_through_n():
    series = pd.Series([1.0, 2.0, 3.0, 4.0, 5.0])
    out = wma(series, 3)
    # (1*1 + 2*2 + 3*3) / 6 = 14/6
    assert out.iloc[2] == pytest.approx(14.0 / 6.0)
    assert out.iloc[3] == pytest.approx(20.0 / 6.0)
    assert out.iloc[4] == pytest.approx(26.0 / 6.0)
    assert wma_weights(3).tolist() == pytest.approx([1 / 6, 2 / 6, 3 / 6])


def test_ema_and_wilder_follow_their_recursions():
    series = pd.Series([1.0, 2.0, 3.0, 4.0, 5.0])
    exponential = ema(series, 3)
    # alpha = 0.5, seed = 2, then 0.5*4 + 0.5*2 = 3, then 0.5*5 + 0.5*3 = 4
    assert exponential.iloc[2] == pytest.approx(2.0)
    assert exponential.iloc[3] == pytest.approx(3.0)
    assert exponential.iloc[4] == pytest.approx(4.0)

    wilder = wilder_ma(series, 3)
    # alpha = 1/3, seed = 2, then (1/3)*4 + (2/3)*2 = 8/3
    assert wilder.iloc[2] == pytest.approx(2.0)
    assert wilder.iloc[3] == pytest.approx(8.0 / 3.0)
    assert wilder.iloc[4] == pytest.approx((1.0 / 3.0) * 5.0 + (2.0 / 3.0) * (8.0 / 3.0))


def test_dema_and_tema_match_the_nested_definition():
    series = pd.Series([1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0])
    first = ema(series, 3)
    second = ema(first, 3)
    third = ema(second, 3)
    assert dema(series, 3).dropna().tolist() == pytest.approx((2 * first - second).dropna().tolist())
    assert tema(series, 3).dropna().tolist() == pytest.approx(
        (3 * first - 3 * second + third).dropna().tolist()
    )


def test_triangular_weights_peak_in_the_middle():
    assert triangular_weights(5).tolist() == pytest.approx(
        np.array([1, 2, 3, 2, 1], dtype=float) / 9.0
    )
    series = pd.Series([1.0, 2.0, 3.0, 4.0, 5.0])
    expected = np.dot([1, 2, 3, 4, 5], triangular_weights(5))
    assert triangular_ma(series, 5).iloc[-1] == pytest.approx(expected)


def test_vwma_weights_by_volume_and_matches_sma_when_volume_is_flat():
    price = pd.Series([1.0, 2.0, 3.0, 4.0])
    flat = pd.Series([10.0, 10.0, 10.0, 10.0])
    assert vwma(price, flat, 3).iloc[-1] == pytest.approx(sma(price, 3).iloc[-1])
    tilted = pd.Series([1.0, 1.0, 1.0, 3.0])
    # window 2,3,4 with volumes 1,1,3 -> (2*1 + 3*1 + 4*3) / 5 = 17/5
    assert vwma(price, tilted, 3).iloc[-1] == pytest.approx(17.0 / 5.0)


def test_alma_is_the_normalized_gaussian_dot_product():
    series = pd.Series([1.0, 3.0, 2.0, 5.0, 4.0])
    from indicator_study.moving_averages import alma_weights

    weights = alma_weights(4, offset=0.5, sigma=1.0)
    expected = float(np.dot(series.iloc[1:], weights))
    assert alma(series, 4, offset=0.5, sigma=1.0).iloc[-1] == pytest.approx(expected)


def test_kama_hand_steps_for_a_straight_jump_and_a_choppy_path():
    straight = kama(pd.Series([10.0, 10.0, 10.0, 14.0]), period=2, fast=2, slow=30)
    # Seed at index 2 equals 10. ER at the jump is 1, so SC = (2/3)**2.
    assert straight.iloc[2] == pytest.approx(10.0)
    assert straight.iloc[3] == pytest.approx(10.0 + (4.0 / 9.0) * 4.0)

    choppy = kama(pd.Series([0.0, 1.0, 0.0, 1.0, 0.0]), period=2, fast=2, slow=30)
    slow_sc = 2.0 / 31.0
    assert choppy.iloc[2] == pytest.approx(0.0)
    assert choppy.iloc[3] == pytest.approx(slow_sc**2)


def test_mcginley_matches_one_hand_step():
    series = pd.Series([10.0, 10.0, 10.0, 11.0])
    out = mcginley_dynamic(series, period=3, k=1.0)
    assert out.iloc[2] == pytest.approx(10.0)
    step = 1.0 / (3.0 * (11.0 / 10.0) ** 4)
    assert out.iloc[3] == pytest.approx(10.0 + step)


def test_hull_uses_integer_half_window_and_rounded_root():
    series = pd.Series(np.arange(1, 21, dtype=float))
    half = wma(series, 2)  # period 4 -> half 2
    slow = wma(series, 4)
    raw = 2.0 * half - slow
    expected = wma(raw, 2)  # round(sqrt(4)) = 2
    assert hull_ma(series, 4).dropna().tolist() == pytest.approx(expected.dropna().tolist())


def test_zlema_sits_on_an_odd_period_ramp_once_it_starts():
    period = 9
    price = pd.Series(np.arange(80, dtype=float))
    out = zlema(price, period)
    valid = out.dropna()
    assert not valid.empty
    assert valid.tolist() == pytest.approx(price.loc[valid.index].tolist())


def test_t3_matches_the_six_ema_mix():
    series = pd.Series(np.arange(1, 40, dtype=float))
    factor = 0.7
    e1 = ema(series, 4)
    e2 = ema(e1, 4)
    e3 = ema(e2, 4)
    e4 = ema(e3, 4)
    e5 = ema(e4, 4)
    e6 = ema(e5, 4)
    a = factor
    c1 = -(a**3)
    c2 = 3 * a**2 + 3 * a**3
    c3 = -6 * a**2 - 3 * a - 3 * a**3
    c4 = 1 + 3 * a + a**3 + 3 * a**2
    expected = c1 * e6 + c2 * e5 + c3 * e4 + c4 * e3
    assert t3(series, 4, factor).dropna().tolist() == pytest.approx(expected.dropna().tolist())


def test_ramp_lags_agree_with_the_textbook_where_one_exists():
    period = 21
    for name in ("sma", "ema", "wilder", "dema", "tema"):
        expected = textbook_ramp_lag(name, period)
        measured = measured_ramp_lag(name, period, length=400, tail=40)
        assert measured == pytest.approx(expected, abs=0.05)

    odd = 11
    assert measured_ramp_lag("zlema", odd, length=200, tail=30) == pytest.approx(0.0, abs=1e-8)
    assert textbook_ramp_lag("hull", 21) is None


def test_catalog_covers_every_average_in_both_languages():
    table = catalog()
    assert table["name"].tolist() == average_names()
    assert table["plain_en"].str.len().min() > 20
    assert table["plain_zh"].str.len().min() > 8
    assert compute_average("sma", [1, 2, 3, 4], 2).iloc[-1] == pytest.approx(3.5)


def test_bad_periods_are_rejected():
    with pytest.raises(ValueError):
        sma([1.0, 2.0], 0)
    with pytest.raises(ValueError):
        ema([1.0, 2.0, 3.0], 1.5)
    with pytest.raises(ValueError):
        kama([1.0, 2.0, 3.0, 4.0], period=3, fast=10, slow=2)
    with pytest.raises(ValueError):
        t3([1.0, 2.0, 3.0], 2, volume_factor=1.4)


def test_ema_shape_weights_are_a_rescaled_illustration_only():
    weights = ema_shape_weights(8)
    assert weights.sum() == pytest.approx(1.0)
    assert weights[-1] > weights[0]
