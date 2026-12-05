"""Draw the lesson charts in English or Chinese.

Importing this package needs matplotlib. The calculation modules do not.
"""

from __future__ import annotations

from pathlib import Path

from indicator_study.charts._style import figures_dir, localized_name
from indicator_study.charts.moving_averages import (
    fig_ma_overlay,
    fig_ohlc_anatomy,
    fig_ramp_lag,
    fig_sma_window,
    fig_step_response,
    fig_weight_shapes,
)
from indicator_study.charts.vixfix import fig_vixfix_chart, fig_vixfix_construction
from indicator_study.charts.weinstein import fig_stage_chart, fig_stage_sketch, fig_stage_toy
from indicator_study.charts.wyckoff_weis import (
    fig_bar_effort,
    fig_effort_cartoon,
    fig_effort_handmade,
    fig_reversal_rule,
    fig_weis_chart,
    fig_wyckoff_sketch,
)

LESSON_CHARTS = (
    ("ohlc-anatomy", fig_ohlc_anatomy),
    ("sma-window", fig_sma_window),
    ("weight-shapes", fig_weight_shapes),
    ("step-response", fig_step_response),
    ("ramp-lag", fig_ramp_lag),
    ("ma-overlay", fig_ma_overlay),
    ("vixfix-construction", fig_vixfix_construction),
    ("vixfix-chart", fig_vixfix_chart),
    ("stage-sketch", fig_stage_sketch),
    ("stage-toy", fig_stage_toy),
    ("stage-chart", fig_stage_chart),
    ("wyckoff-sketch", fig_wyckoff_sketch),
    ("effort-cartoon", fig_effort_cartoon),
    ("reversal-rule", fig_reversal_rule),
    ("effort-handmade", fig_effort_handmade),
    ("bar-effort", fig_bar_effort),
    ("weis-waves", fig_weis_chart),
)


def render_all(directory: Path | None = None, langs: tuple[str, ...] = ("en", "zh")) -> list[Path]:
    """Write every lesson chart. Returns the file paths."""
    folder = Path(directory) if directory is not None else figures_dir()
    written: list[Path] = []
    for stem, drawer in LESSON_CHARTS:
        for lang in langs:
            written.append(drawer(folder / localized_name(stem, lang), lang))
    return written


def main() -> None:
    paths = render_all()
    print(f"wrote {len(paths)} charts into {figures_dir()}")


if __name__ == "__main__":
    main()
