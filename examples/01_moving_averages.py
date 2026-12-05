"""Print the moving-average walkthrough and refresh its pictures."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from indicator_study.charts._style import figures_dir
from indicator_study.charts.moving_averages import (
    fig_ma_overlay,
    fig_ohlc_anatomy,
    fig_ramp_lag,
    fig_sma_window,
    fig_step_response,
    fig_weight_shapes,
)
from indicator_study.disclaimer import DISCLAIMER_EN, DISCLAIMER_ZH
from indicator_study.moving_averages import average_names, catalog, measured_ramp_lag, textbook_ramp_lag


def main() -> None:
    print(DISCLAIMER_ZH)
    print(DISCLAIMER_EN)
    print()
    print("移动平均是一条把最近价格抹平的线。它让你看见大致方向。它不知道下一步。")
    print("A moving average is a smoother line through recent prices. It shows the general direction. It does not know what is next.")
    print()
    table = catalog()
    print(table.to_string(index=False))
    print()
    print("窗口 21，在一条每根涨 1 的直线上，尾部量到的滞后（单位：根）：")
    print("Window 21, lag in bars on a ramp that rises by 1 each bar:")
    for name in average_names():
        if name == "vwma":
            continue
        try:
            measured = measured_ramp_lag(name, 21, length=400, tail=40)
        except ValueError:
            continue
        book = textbook_ramp_lag(name, 21)
        book_text = "—" if book is None else f"{book:.1f}"
        print(f"  {name:12} measured {measured:7.2f}    textbook {book_text}")
    print()
    print("麦金利在上升的直线上会落得很远，因为价格在它上方时它故意放慢。那个很大的数是这种行为，不是算错。")
    print("McGinley falls far behind on a rising ramp, because it slows down while price is above it. The large number is that behavior, not a bad calculation.")
    print("T3 在这条直线上仍然大约落后 9 根。名字表达的是愿望，表里才是量到的结果。")
    print("T3 is still about 9 bars behind on this ramp. The name is a hope. The table is the measurement.")
    folder = figures_dir()
    for drawer, stem in (
        (fig_ohlc_anatomy, "ohlc-anatomy"),
        (fig_sma_window, "sma-window"),
        (fig_weight_shapes, "weight-shapes"),
        (fig_step_response, "step-response"),
        (fig_ramp_lag, "ramp-lag"),
        (fig_ma_overlay, "ma-overlay"),
    ):
        for lang in ("en", "zh"):
            drawer(folder / f"{stem}.{lang}.png", lang)
    print()
    print(f"图已写到 {folder}")
    print("先读 notes/zh/01-moving-averages.md 或 notes/en/01-moving-averages.md")


if __name__ == "__main__":
    main()
