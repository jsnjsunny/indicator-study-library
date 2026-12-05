"""Print the VIX Fix walkthrough and refresh its pictures."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from indicator_study.charts._style import figures_dir
from indicator_study.charts.vixfix import fig_vixfix_chart, fig_vixfix_construction
from indicator_study.disclaimer import DISCLAIMER_EN, DISCLAIMER_ZH
from indicator_study.synthetic import synthetic_daily
from indicator_study.teaching_series import VIX_TOY_CLOSE, VIX_TOY_LOW, VIX_TOY_PERIOD
from indicator_study.vixfix import williams_vix_fix


def main() -> None:
    print(DISCLAIMER_ZH)
    print(DISCLAIMER_EN)
    print()
    print("VIX Fix 问的是：今天的最低价，比最近这段最高收盘价低了百分之几。数字大只说明跌得离高点远，不是买卖信号。")
    print("The VIX Fix asks how far today's low sits below the recent highest close, in percent. A large number describes that distance. It is not a signal.")
    toy = williams_vix_fix(VIX_TOY_CLOSE, VIX_TOY_LOW, VIX_TOY_PERIOD)
    print()
    print(f"十根小例子的最后一个值是 {float(toy.iloc[-1]):.0f}。算法是 (15 - 9) / 15 * 100。")
    print(f"The ten-bar toy ends at {float(toy.iloc[-1]):.0f}. That is (15 - 9) / 15 * 100.")
    frame = synthetic_daily()
    fix = williams_vix_fix(frame["close"], frame["low"], 22)
    peak = int(np.nanargmax(fix.to_numpy()))
    when = frame["date"].iloc[peak].date()
    print()
    print(f"练习日线上，22 根公式的高点大约是 {float(fix.iloc[peak]):.1f}，日期 {when}。这段下跌是故意夸大的。")
    print(f"On the practice series the 22-bar formula peaks near {float(fix.iloc[peak]):.1f} on {when}. The drop is exaggerated on purpose.")
    folder = figures_dir()
    for lang in ("en", "zh"):
        fig_vixfix_construction(folder / f"vixfix-construction.{lang}.png", lang)
        fig_vixfix_chart(folder / f"vixfix-chart.{lang}.png", lang)
    print()
    print(f"图已写到 {folder}")
    print("先读 notes/zh/02-williams-vixfix.md 或 notes/en/02-williams-vixfix.md")


if __name__ == "__main__":
    main()
