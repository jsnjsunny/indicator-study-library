# Williams VIX Fix

> This repository is for study and observation only. It is not investment advice, it is not a trading system, and it is not a promise of returns. Nothing here places an order or connects to a broker.

The VIX is a well-known fear gauge for the S&P 500. It is built from option prices. Larry Williams wanted a rough cousin of that gauge for markets that have no option market, so he used the price bars themselves.

The question the formula asks is small:

**How far is today's low below the highest close of the last 22 bars, in percent?**

A large number means today's low was far under that recent closing peak. A number near zero means today's low was close to the recent closing peak. A rally does not push the line up. Only weakness does.

Williams wrote that this is a reference for the volatility background, not a complete trading strategy. This page follows that.

## The arithmetic, on ten bars

![Ten made-up closes. The highest close is 15. The last low is 9. The gap between them is the VIX Fix.](../figures/vixfix-construction.en.png)

Williams used 22 bars, because a month has at most 22 trading days. He said the number was not optimized. Ten bars are easier to label, and the arithmetic is the same.

```text
highest close of the window = 15
today's low                 = 9
VIX Fix = (15 − 9) / 15 × 100 = 40
```

The window includes today. The first bars of a series stay blank until the window is full.

```mermaid
flowchart LR
  A["Highest close of the last n bars"] --> B["Subtract today's low"]
  B --> C["Divide by that highest close"]
  C --> D["Multiply by 100"]
```

On a normal bar the low is at or below the closes, so the result is at least 0. This library does not clip the number. A negative result would mean the low is above the highest close, which is broken data, and the formula is still applied as written.

## On the practice series

![The invented daily close, and Williams' 22-bar VIX Fix underneath. The spike lines up with the sharp drop.](../figures/vixfix-chart.en.png)

The top panel is the close. The bottom panel is the formula. The spike, about 34 on this series, means the low that day was far below the highest close of the previous 22 bars. It is a description of that distance. It is not a mark to buy or sell.

The drop in the practice series is exaggerated so the spike is obvious. It is not a historical crash. Williams also mentioned 26 as a more natural length on a weekly chart. Pass `period=26` if you want to look at that remark. The default stays 22.

## What is left out on purpose

A 2014 chart script, widely circulated under Chris Moody's name, drew Bollinger-style bands and a percentile line on top of the VIX Fix. Those additions are not in Williams's December 2007 article. They are not computed here.

## Source

Larry Williams, "The VIX Fix," *Active Trader*, December 2007. He also posted the article at <https://ireallytrade.com/newsletters/VIXFix.pdf>.

The formula, in his notation: `WVF = (Highest(Close, 22) − Low) / Highest(Close, 22) × 100`.

## Try it

```bash
python examples/02_vixfix.py
```

`tests/test_vixfix.py` checks the toy value of 40 and a few smaller windows by hand.
