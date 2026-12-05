"""One chart must draw. The full set is refreshed by the examples."""

from indicator_study.charts.vixfix import fig_vixfix_construction


def test_one_lesson_chart_writes_a_png(tmp_path):
    path = fig_vixfix_construction(tmp_path / "vixfix-construction.en.png", "en")
    assert path.exists()
    assert path.stat().st_size > 1000
