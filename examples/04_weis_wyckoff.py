"""Print the Wyckoff and Weis walkthrough and refresh its pictures."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from indicator_study.charts._style import figures_dir
from indicator_study.charts.wyckoff_weis import (
    fig_bar_effort,
    fig_effort_cartoon,
    fig_effort_handmade,
    fig_reversal_rule,
    fig_weis_chart,
    fig_wyckoff_sketch,
)
from indicator_study.disclaimer import DISCLAIMER_EN, DISCLAIMER_ZH
from indicator_study.synthetic import synthetic_daily
from indicator_study.teaching_series import WEIS_TOY_CLOSE, WEIS_TOY_REVERSAL, WEIS_TOY_VOLUME
from indicator_study.weis_wave import weis_waves
from indicator_study.wyckoff import LAWS


def main() -> None:
    print(DISCLAIMER_ZH)
    print(DISCLAIMER_EN)
    print()
    print("威科夫留下的是三条看法，不是一条公式。韦斯波段是后来把成交量按波段加总的一种改法。")
    print("Wyckoff left three ways of looking, not one formula. The Weis wave is a later way of adding volume up by wave.")
    print()
    for law in LAWS:
        print(f"- {law['title_zh']}：{law['plain_zh']}")
        print(f"  {law['title_en']}: {law['plain_en']}")
    toy = weis_waves(WEIS_TOY_CLOSE, WEIS_TOY_VOLUME, WEIS_TOY_REVERSAL)
    columns = ["wave_id", "direction_zh", "price_progress", "volume", "reading_zh", "confirmed"]
    print()
    print("编出来的小波段。第二段向上的波，成交量更大，价格却走得更近：")
    print(toy.waves.loc[:, columns].to_string(index=False))
    practice = synthetic_daily()
    waves = weis_waves(practice["close"], practice["volume"], 0.05, mode="percent")
    print()
    print("练习日线用 5% 分段，是为了让图好读，不是韦斯的参数。波段要等后面的 K 线走出来才知道终点。")
    print(waves.waves.loc[:, ["wave_id", "direction_zh", "n_bars", "price_progress", "reading_zh"]].to_string(index=False))
    folder = figures_dir()
    drawers = (
        (fig_wyckoff_sketch, "wyckoff-sketch"),
        (fig_effort_cartoon, "effort-cartoon"),
        (fig_bar_effort, "bar-effort"),
        (fig_reversal_rule, "reversal-rule"),
        (fig_effort_handmade, "effort-handmade"),
        (fig_weis_chart, "weis-waves"),
    )
    for drawer, stem in drawers:
        for lang in ("en", "zh"):
            drawer(folder / f"{stem}.{lang}.png", lang)
    print()
    print(f"图已写到 {folder}")
    print("先读 notes/zh/04-wyckoff-and-weis.md 或 notes/en/04-wyckoff-and-weis.md")


if __name__ == "__main__":
    main()
