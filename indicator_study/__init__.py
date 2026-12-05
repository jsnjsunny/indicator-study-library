"""Beginner study implementations of a few public technical-analysis methods.

Start with the notes, not with this file:

- Chinese: ``notes/zh/00-start-here.md``
- English: ``notes/en/00-start-here.md``

The functions compute. They do not place orders, and they do not score a strategy.
"""

from indicator_study.disclaimer import DISCLAIMER_EN, DISCLAIMER_ZH
from indicator_study.moving_averages import (
    alma,
    average_names,
    catalog,
    compute_average,
    dema,
    ema,
    hull_ma,
    kama,
    mcginley_dynamic,
    sma,
    t3,
    tema,
    triangular_ma,
    vwma,
    wilder_ma,
    wma,
    zlema,
)
from indicator_study.vixfix import williams_vix_fix
from indicator_study.weinstein import weinstein_stages
from indicator_study.weis_wave import weis_waves
from indicator_study.wyckoff import LAWS, bar_effort_and_result

__all__ = [
    "DISCLAIMER_EN",
    "DISCLAIMER_ZH",
    "LAWS",
    "alma",
    "average_names",
    "bar_effort_and_result",
    "catalog",
    "compute_average",
    "dema",
    "ema",
    "hull_ma",
    "kama",
    "mcginley_dynamic",
    "sma",
    "t3",
    "tema",
    "triangular_ma",
    "vwma",
    "weinstein_stages",
    "weis_waves",
    "wilder_ma",
    "williams_vix_fix",
    "wma",
    "zlema",
]
