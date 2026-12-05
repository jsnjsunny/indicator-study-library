# 指标学习笔记

中文完整说明在 [README.zh-CN.md](README.zh-CN.md)。建议从 [中文学习路径](notes/zh/00-start-here.md) 读起。

> 本仓库只用于学习和观察。它不是投资建议，不是交易系统，也不承诺任何收益。这里没有任何下单功能，也不连接券商。

# Indicator study

A small library for learning a few well-known ways of looking at a price chart. The code computes those ideas from public descriptions and draws them. It does not tell you to buy or sell.

> This repository is for study and observation only. It is not investment advice, it is not a trading system, and it is not a promise of returns. Nothing here places an order or connects to a broker.

English lessons start at [notes/en/00-start-here.md](notes/en/00-start-here.md).

![A made-up price bar with the open, high, low, close, and volume named.](notes/figures/ohlc-anatomy.en.png)

## Who it is for

Someone meeting these names for the first time. Each lesson says what the method is trying to show, defines the words, and puts a chart next to the sentence. The order is:

1. [Moving averages](notes/en/01-moving-averages.md), the gentlest idea.
2. [Williams VIX Fix](notes/en/02-williams-vixfix.md), one short formula.
3. [Weinstein's four stages](notes/en/03-weinstein-stages.md), a weekly story built on an average.
4. [Wyckoff's laws and the Weis wave](notes/en/04-wyckoff-and-weis.md), the most interpretive page, so it comes last.

```mermaid
flowchart LR
  A["Price bar"] --> B["Moving averages"]
  B --> C["VIX Fix"]
  C --> D["Four stages"]
  D --> E["Wyckoff and Weis"]
```

## Set up and run

From this folder, with Python 3.10 or newer:

```bash
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest
python examples/run_all.py
```

`pytest` checks the arithmetic. The example script prints a short walkthrough in Chinese and English and refreshes the pictures in `notes/figures/`. The pictures are already in the notes, so you can read before you run anything.

One lesson at a time:

```bash
python examples/01_moving_averages.py
python examples/02_vixfix.py
python examples/03_weinstein.py
python examples/04_weis_wyckoff.py
```

Dependencies are only NumPy, pandas, Matplotlib, and pytest. There is no trading platform in the install.

## What is here

| Piece | What it is |
| --- | --- |
| `indicator_study/moving_averages.py` | SMA, EMA, WMA, Wilder, triangular, VWMA, DEMA, TEMA, Hull, KAMA, ALMA, McGinley, ZLEMA, T3. |
| `indicator_study/vixfix.py` | Williams's 2007 ratio only. |
| `indicator_study/weinstein.py` | A study encoding of the four stages. The cutoff is ours, and the notes say so. |
| `indicator_study/wyckoff.py` | The three laws in beginner wording, plus bar spread next to volume. No price target. |
| `indicator_study/weis_wave.py` | Waves from the extreme close, with volume summed inside each wave. |
| `notes/` | The lessons, in English and Chinese, with the charts. |
| `data/` | Two invented OHLC series. Not exchange quotations. |
| `tests/` | Hand-checked values where the formula is unambiguous. |

## What is not here

- No order placement, and no broker or exchange API.
- No copy of a Pine script, a TradingView script, or another repository.
- No backtest presented as someone's historical trading result, and no promise of returns.
- No Bollinger-style bands on the VIX Fix. Those were added later, notably in a 2014 chart script, and they are not Williams's 2007 formula.
- No automatic labels for later Wyckoff schematic events (spring, upthrust, and the rest).
- No point-and-figure price objective.

## Sources, in short

The lessons cite these in full. This is the map.

| Topic | Where the method comes from |
| --- | --- |
| Simple, weighted, triangular averages | Classical smoothing. No single inventor. |
| Charting EMA, and the lag identity | Patrick Mulloy, TASC, January 1994. Steady lag of an EMA with `alpha = 2/(n+1)` matches an SMA: `(n−1)/2`. |
| Wilder smoothing | J. Welles Wilder Jr., *New Concepts in Technical Trading Systems*, 1978. |
| DEMA and TEMA | Patrick Mulloy, TASC, January 1994 and February 1994. |
| Hull | Alan Hull, <https://alanhull.com/hull-moving-average>. |
| KAMA | Perry Kaufman, *Smarter Trading*, 1995. |
| ALMA | Arnaud Legoux, 2009. Offset 0.85, sigma 6. This study does not floor the Gaussian center. |
| McGinley Dynamic | John McGinley, 1990s. Formula walkthrough: Brian Twomey, TASC, March 2010. |
| T3 | Tim Tillson, TASC, January 1998. The "volume factor" is not share volume. |
| Zero-lag EMA | The construction commonly published as ZLEMA. |
| VIX Fix | Larry Williams, "The VIX Fix," *Active Trader*, December 2007. Posted copy: <https://ireallytrade.com/newsletters/VIXFix.pdf>. |
| Four stages | Stan Weinstein, *Secrets for Profiting in Bull and Bear Markets*, McGraw-Hill, 1988. |
| Three laws | Richard Wyckoff, tape-reading book (1910) and his early-1930s course. StockCharts ChartSchool has a secondary public summary. |
| Later schematic names | Hank Pruden, *The Three Skills of Top Trading*, Wiley, 2007. Not detected here. |
| Weis wave | David Weis, *Trades About to Happen*, Wiley, 2013. Public description: <https://weisonwyckoff.com/weis-wave/>. |

## Data

`data/synthetic_daily.csv` and `data/synthetic_weekly.csv` are generated by `indicator_study/synthetic.py`. They are a seeded random walk with a few hand-set regimes, then rounded. The daily drop and the weekly trends are exaggerated so a first picture is readable. They are released with this repository under the MIT license. They are not market data and they have no vendor license to worry about.

Regenerate them with:

```bash
python -m indicator_study.synthetic
```

## Caveats worth knowing before you trust a picture

- Moving-average lag on a straight ramp is a lab measurement. Markets are not straight ramps. Hull can overshoot a jump. That is visible in the step-response chart.
- The VIX Fix only grows when price is weak. It is not a statistical volatility estimate, and it is not the CBOE VIX.
- Weinstein read charts by eye, including volume and relative strength. The colored stages are an explicit encoding of price versus a moving average. The 1% slope cutoff is not in the book. Short color flickers are the cutoff twitching.
- A Wyckoff phase name is a judgment. The library does not assign accumulation or distribution.
- A Weis wave's end is the extreme close, and you only know that after a later bar has reversed by the chosen distance. The chart uses hindsight. Five percent on the practice picture is a display choice, not Weis's parameter.
- The practice series builds volume so that larger price moves tend to come with more volume. Do not treat its effort-versus-result readings as a property of real markets. The made-up wave example is the clearer contrast.

## Layout

```text
indicator_study/     calculations, invented data, and the chart drawers
notes/en, notes/zh   beginner lessons
notes/figures/       the pictures those lessons embed
examples/            scripts that recompute and refresh the pictures
tests/               arithmetic checks
data/                the two CSV practice series
```

## License

[MIT](LICENSE). The invented practice series is part of that grant. The books and articles cited above are not. This repository describes their public methods. It does not reproduce them.
