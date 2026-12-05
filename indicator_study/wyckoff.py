"""What Wyckoff actually handed down, and what this library will compute.

Richard Wyckoff wrote about reading the market from price and volume in the
early twentieth century. The part that is sturdy enough to explain to a
beginner is three laws, plus a four-phase way of talking about a campaign.
The part that is not a formula is everything with a colorful event name.

中文：理查德·威科夫在二十世纪初用价格和成交量来读市场。适合初学、而且说得清
的部分，是三条定律，外加“吸筹、上涨、派发、下跌”这四个阶段的讲法。那些带有
生动名字的事件（弹簧、上冲失败，等等）不是一条公式。

Three laws, in this library's own beginner wording
--------------------------------------------------
Supply and demand. Price rises when buyers take more than sellers are
offering, and falls when the opposite happens. A chart shows the result of
that push, together with volume.

Cause and effect. A sideways range builds a cause. The move that leaves the
range is the effect. Wyckoff estimated the possible size of the effect with
a point-and-figure count. That count depends on how the chart is built, so
there is not one official target to code. This library does not compute a
price objective.

Effort versus result. Volume is the effort. The distance price travels is
the result. A lot of effort with little result, or a little effort with a
long result, is something to look at. Wyckoff did not leave a single number
that means "the divergence has now happened."

What came later
---------------
Wyckoff also taught students to think in waves. He drew intraday wave charts
of leading stocks. The index still maintained under the name "Wyckoff Wave"
is that kind of market chart. It is not the Weis Wave.

David Weis later adapted the wave idea and added the volume of each wave.
That calculation lives in ``weis_wave.py``, because it is Weis's adaptation,
not a formula from Wyckoff's course.

Detailed accumulation and distribution schematics, with names such as
spring, upthrust, sign of strength, and last point of support, belong to the
later teaching tradition. Hank Pruden's The Three Skills of Top Trading
(Wiley, 2007) is one widely cited modern presentation. This library does not
detect those events.

The only number computed here is the bar-by-bar pair a person would look at
while thinking about effort and result: the high-low spread, and the volume.

Sources
-------
Richard D. Wyckoff, Studies in Tape Reading, 1910 (published under the name Rollo Tape).
Richard D. Wyckoff's course in stock-market technique, early 1930s.
StockCharts ChartSchool, "The Wyckoff Method: A Tutorial"
(https://chartschool.stockcharts.com/table-of-contents/market-analysis/wyckoff-analysis-articles/the-wyckoff-method-a-tutorial),
a secondary public summary of the three laws.
Hank Pruden, The Three Skills of Top Trading, Wiley, 2007, for the later schematic teaching.
"""

from __future__ import annotations

import pandas as pd

from indicator_study.moving_averages import as_series

SOURCES = (
    "Richard D. Wyckoff, Studies in Tape Reading, 1910 (as Rollo Tape).",
    "Richard D. Wyckoff, course in stock-market technique, early 1930s.",
    "StockCharts ChartSchool, 'The Wyckoff Method: A Tutorial,' secondary public summary of the three laws.",
    "Hank Pruden, The Three Skills of Top Trading, Wiley, 2007. Cited for the later schematic vocabulary, which this library does not detect.",
    "The Wyckoff Wave maintained by the Stock Market Institute is an intraday chart of leading stocks, not the Weis Wave.",
)

LAWS = (
    {
        "id": "supply_and_demand",
        "title_en": "Supply and demand",
        "title_zh": "供给和需求",
        "plain_en": (
            "Price rises when buyers take more than sellers are offering, and falls when the opposite happens. "
            "A chart shows the result of that push, together with volume."
        ),
        "plain_zh": (
            "买方吃下的数量超过卖方挂出的数量时，价格上涨；反过来就下跌。"
            "图上能看见的是这个推拉的结果，再加上成交量。"
        ),
    },
    {
        "id": "cause_and_effect",
        "title_en": "Cause and effect",
        "title_zh": "原因和结果",
        "plain_en": (
            "A sideways range builds a cause. The move that leaves the range is the effect. "
            "Wyckoff estimated that effect with a point-and-figure count. "
            "The count depends on how the chart is built, so this library does not compute a price target."
        ),
        "plain_zh": (
            "横盘区间在积累原因，离开区间的那段运动是结果。"
            "威科夫用点数图的横向计数来估计这段结果可能有多远。"
            "计数取决于图怎么画，所以本库不计算价格目标。"
        ),
    },
    {
        "id": "effort_versus_result",
        "title_en": "Effort versus result",
        "title_zh": "努力和结果",
        "plain_en": (
            "Volume is the effort. The distance price travels is the result. "
            "A mismatch is something to look at. There is no official number that means the mismatch has begun."
        ),
        "plain_zh": (
            "成交量是努力，价格走出的距离是结果。"
            "两者对不上的时候，值得多看一眼。没有一个官方数字表示“背离已经开始”。"
        ),
    },
)

PHASES = (
    ("accumulation", "吸筹", "A sideways range after a decline, in the Wyckoff way of speaking."),
    ("markup", "上涨", "The advance that leaves that range."),
    ("distribution", "派发", "A sideways range after an advance."),
    ("markdown", "下跌", "The decline that leaves that range."),
)


def bar_effort_and_result(high, low, volume) -> pd.DataFrame:
    """Put a bar's spread next to its volume.

    ``spread = high - low``. That is the distance price traveled inside the
    bar. ``volume`` is the effort on that same bar. ``effort_per_unit_of_spread``
    is volume divided by spread. A large ratio means a lot of volume was
    spent to travel a small distance. A blank ratio means the spread was zero,
    so the division is not meaningful.

    The columns are a description. They are not a score, and they are not an
    event from a Wyckoff schematic.
    """
    high = as_series(high, "high")
    low = as_series(low, "low")
    volume = as_series(volume, "volume")
    if not (len(high) == len(low) == len(volume)):
        raise ValueError("high, low, and volume must have the same length")
    low = pd.Series(low.to_numpy(dtype=float), index=high.index)
    volume = pd.Series(volume.to_numpy(dtype=float), index=high.index)
    spread = high - low
    ratio = volume / spread
    ratio = ratio.where(spread > 0.0)
    return pd.DataFrame(
        {
            "spread": spread,
            "volume": volume,
            "effort_per_unit_of_spread": ratio,
        }
    )
