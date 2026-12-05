"""Wyckoff's bar pair, the invented sample, and the visible disclaimer."""

from pathlib import Path

import pandas as pd
import pytest

from indicator_study.disclaimer import DISCLAIMER_EN, DISCLAIMER_ZH
from indicator_study.synthetic import synthetic_daily, synthetic_weekly, write_samples
from indicator_study.wyckoff import LAWS, bar_effort_and_result


def test_spread_and_volume_stay_descriptive():
    frame = bar_effort_and_result([10, 12], [8, 12], [100, 50])
    assert frame["spread"].tolist() == pytest.approx([2, 0])
    assert frame["effort_per_unit_of_spread"].iloc[0] == pytest.approx(50)
    assert pd.isna(frame["effort_per_unit_of_spread"].iloc[1])
    assert len(LAWS) == 3
    assert {law["id"] for law in LAWS} == {
        "supply_and_demand",
        "cause_and_effect",
        "effort_versus_result",
    }


def test_samples_are_reproducible_ohlc_and_match_the_csv_files(tmp_path):
    daily = synthetic_daily()
    weekly = synthetic_weekly()
    assert daily.equals(synthetic_daily())
    assert weekly.equals(synthetic_weekly())
    for frame in (daily, weekly):
        assert (frame["high"] >= frame[["open", "close"]].max(axis=1)).all()
        assert (frame["low"] <= frame[["open", "close"]].min(axis=1)).all()
        assert (frame["close"] > 1).all()
        assert (frame["volume"] > 0).all()
    daily_path, weekly_path = write_samples(tmp_path)
    saved_daily = pd.read_csv(daily_path, parse_dates=["date"])
    saved_weekly = pd.read_csv(weekly_path, parse_dates=["date"])
    pd.testing.assert_frame_equal(saved_daily, daily)
    pd.testing.assert_frame_equal(saved_weekly, weekly)


def test_disclaimer_is_in_the_readmes_and_the_notes():
    root = Path(__file__).resolve().parents[1]
    english_notes = list((root / "notes" / "en").glob("*.md"))
    chinese_notes = list((root / "notes" / "zh").glob("*.md"))
    assert len(english_notes) >= 4
    assert len(chinese_notes) >= 4
    for path in english_notes:
        assert DISCLAIMER_EN in path.read_text(encoding="utf-8")
    for path in chinese_notes:
        assert DISCLAIMER_ZH in path.read_text(encoding="utf-8")
    readme = (root / "README.md").read_text(encoding="utf-8")
    assert DISCLAIMER_EN in readme and DISCLAIMER_ZH in readme
    chinese = (root / "README.zh-CN.md").read_text(encoding="utf-8")
    assert DISCLAIMER_ZH in chinese


def test_checked_in_samples_match_the_generator():
    from indicator_study.synthetic import data_dir

    folder = data_dir()
    daily = pd.read_csv(folder / "synthetic_daily.csv", parse_dates=["date"])
    weekly = pd.read_csv(folder / "synthetic_weekly.csv", parse_dates=["date"])
    pd.testing.assert_frame_equal(daily, synthetic_daily())
    pd.testing.assert_frame_equal(weekly, synthetic_weekly())


def test_modules_name_their_sources():
    import indicator_study.moving_averages as averages
    import indicator_study.vixfix as vixfix
    import indicator_study.weinstein as weinstein
    import indicator_study.weis_wave as weis
    import indicator_study.wyckoff as wyckoff

    assert "2007" in vixfix.__doc__
    assert "1988" in weinstein.__doc__
    assert "Wyckoff" in wyckoff.__doc__
    assert "Weis" in weis.__doc__
    assert "Mulloy" in averages.__doc__
