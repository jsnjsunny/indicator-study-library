"""Print the stage walkthrough and refresh its pictures."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from indicator_study.charts._style import figures_dir
from indicator_study.charts.weinstein import fig_stage_chart, fig_stage_sketch, fig_stage_toy
from indicator_study.disclaimer import DISCLAIMER_EN, DISCLAIMER_ZH
from indicator_study.synthetic import synthetic_weekly
from indicator_study.teaching_series import (
    STAGE_TOY_CLOSE,
    STAGE_TOY_FLAT_THRESHOLD,
    STAGE_TOY_SLOPE_LOOKBACK,
    STAGE_TOY_WINDOW,
)
from indicator_study.weinstein import weinstein_stages


def main() -> None:
    print(DISCLAIMER_ZH)
    print(DISCLAIMER_EN)
    print()
    print("四个阶段是讲周线图的一种说法：筑底、上涨、筑顶、下跌。颜色是名字，不是买卖指令。")
    print("The four stages are a way of talking about a weekly chart: basing, advancing, topping, declining. Colors are names, not instructions.")
    toy = weinstein_stages(
        STAGE_TOY_CLOSE,
        window=STAGE_TOY_WINDOW,
        slope_lookback=STAGE_TOY_SLOPE_LOOKBACK,
        flat_threshold=STAGE_TOY_FLAT_THRESHOLD,
    )
    print()
    print("十八根小例子（窗口 3，界限 5%）：")
    print(toy.loc[:, ["average", "slope", "stage", "stage_zh", "stage_en"]].to_string())
    weekly = synthetic_weekly()
    stages = weinstein_stages(weekly["close"])
    print()
    print("周线练习数据上，各阶段的根数（空白是均线还没算出来）：")
    print(stages["stage_zh"].value_counts(dropna=False).to_string())
    print("很短的色块是 1% 界限在抖动。这个 1% 不在 1988 年的书里。")
    folder = figures_dir()
    for lang in ("en", "zh"):
        fig_stage_sketch(folder / f"stage-sketch.{lang}.png", lang)
        fig_stage_toy(folder / f"stage-toy.{lang}.png", lang)
        fig_stage_chart(folder / f"stage-chart.{lang}.png", lang)
    print()
    print(f"图已写到 {folder}")
    print("先读 notes/zh/03-weinstein-stages.md 或 notes/en/03-weinstein-stages.md")


if __name__ == "__main__":
    main()
