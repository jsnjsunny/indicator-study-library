# Wyckoff's laws, and the Weis wave

> This repository is for study and observation only. It is not investment advice, it is not a trading system, and it is not a promise of returns. Nothing here places an order or connects to a broker.

Richard Wyckoff wrote about reading a market from price and volume in the early twentieth century. Two different things often get the same nickname, so this page separates them.

- The **three laws**, and the four-phase way of talking about a campaign, are Wyckoff's. They are a way of looking. They are not a formula with one right output.
- The **Weis wave** is David Weis's later adaptation: group closes into waves, and add up the volume inside each wave. The code here is a study of the public description. It is not his commercial plugin.

## Four ways of speaking

![Four boxes: accumulation, markup, distribution, markdown, with an arrow back to the start.](../figures/wyckoff-sketch.en.png)

| Word | Plain meaning |
| --- | --- |
| Accumulation | A sideways range after a decline. |
| Markup | The advance that leaves that range. |
| Distribution | A sideways range after an advance. |
| Markdown | The decline that leaves that range. |

This library does not stamp those names onto your data. A person decides them by reading the chart. Springs, upthrusts, and the other named events belong to the later teaching tradition. Hank Pruden's *The Three Skills of Top Trading* (Wiley, 2007) is one widely cited modern presentation. They are not computed here.

Wyckoff also told students to think in waves, and he drew intraday wave charts of leading stocks. The index still kept under the name "Wyckoff Wave" is that kind of market chart. It is not the Weis wave.

## Three laws, in beginner wording

These sentences are this library's own short wording, so a new reader can hold them. They are not a quotation.

**Supply and demand.** Price rises when buyers take more than sellers are offering, and falls when the opposite happens. A chart shows the result of that push, together with volume.

**Cause and effect.** A sideways range builds a cause. The move that leaves the range is the effect. Wyckoff estimated the possible size of the effect with a point-and-figure count. The count depends on how the chart is built, so there is not one official target to code. This library does not compute a price objective.

**Effort versus result.** Volume is the effort. The distance price travels is the result. A lot of effort with little result, or a little effort with a long result, is something to look at. There is no official number that means "the mismatch has now begun."

![A tall volume block with a short price arrow, beside a shorter volume block with a longer price arrow.](../figures/effort-cartoon.en.png)

The block and the arrow are not in the same units. The picture is only the contrast.

You can also look at one bar at a time. The spread (high minus low) is the distance traveled inside the bar. The volume is the effort on that same bar.

![High-low spread and volume on the same dates, around the sharp drop in the practice series.](../figures/bar-effort.en.png)

A tall pair is not an instruction. `bar_effort_and_result` only puts the two measurements side by side. When the spread is zero, the ratio is left blank, because dividing by that distance would not mean anything.

## A wave turns from its extreme close

![Closes rising to 16, then 15, then 13. A dashed line sits 2 points under 16. 15 has not crossed it. 13 has.](../figures/reversal-rule.en.png)

David Weis adapted the wave idea for modern charts. In this library a wave is a run of closes in one direction. It keeps going until a later close has moved back from the **most extreme close of that run** by at least a distance you choose.

On the toy the distance is 2.

- The highest close is 16.
- A later close at 15 is only 1 below 16. The up wave continues.
- A later close at 13 is 3 below 16. The up wave ends, and it is drawn back to the high **after** that later bar has printed.

Some descriptions flip a wave when one close differs from yesterday's close by the threshold. That is a different rule. This library follows the point-and-figure style reversal: small pullbacks inside a wave are ignored until they reach the distance. An exact tie counts as a turn. If two bars share the extreme close, the later bar is the end.

The turning bar stays with the wave that printed the extreme. The next wave's distance is still measured from that same extreme, so the size of the move is not lost and the volume is not counted twice.

You only know the extreme was the end after a later bar has traveled the distance. The picture is for studying a finished chart. It is not a value you could have frozen on the day of the extreme.

## The comparison, on made-up waves

![The toy closes colored by wave, and one volume block per wave. The second up wave is much taller in volume and shorter in price.](../figures/effort-handmade.en.png)

These numbers were chosen so the contrast is obvious. They are not the practice series.

The first up wave runs from 10 to 16. Its volume is 200. The next finished up wave runs from 13 to 15. Its volume is 800. More volume, less distance. The reading is "more effort, smaller result." That reading compares a finished wave with the previous finished wave **in the same direction**. The first wave in a direction has nothing to compare. A wave that is still unfolding is not compared, because its extreme can still move.

A pullback that has not reached the reversal distance stays inside the open wave. Its volume is included. The price progress of that open wave is still measured to the extreme, not to the small pullback.

## On the practice series

![Invented daily closes colored as up and down waves, with one volume block for each wave. The reversal distance is 5 percent.](../figures/weis-waves.en.png)

Five percent is so this picture stays readable. It is not a setting from Weis. He picked a distance by eye for the market in front of him. In percent mode, `0.05` means 5 percent of the extreme close, not the number 5.

The faint stretch at the very start is before the first wave has a direction. Bars are left blank until price has moved the reversal distance.

On this particular series, volume was generated so that bigger price moves tend to come with more volume. Effort and result therefore often move together. Real markets are not built that way. The cartoon and the made-up waves show the contrast more clearly than this series does. The series is still useful: it shows the segmentation itself.

Weis's own plugin page says the wave does not give automatic buy and sell signals. This function does not either.

## Sources

- Richard D. Wyckoff, *Studies in Tape Reading*, 1910, published under the name Rollo Tape.
- Richard D. Wyckoff's course in stock-market technique, early 1930s.
- StockCharts ChartSchool, "The Wyckoff Method: A Tutorial," a secondary public summary of the three laws: <https://chartschool.stockcharts.com/table-of-contents/market-analysis/wyckoff-analysis-articles/the-wyckoff-method-a-tutorial>.
- Hank Pruden, *The Three Skills of Top Trading*, Wiley, 2007, for the later schematic vocabulary, which is not detected here.
- David H. Weis, *Trades About to Happen: A Modern Adaptation of the Wyckoff Method*, Wiley, 2013.
- The public plugin description, which says the indicator does not provide automatic buy and sell signals: <https://weisonwyckoff.com/weis-wave/>.

## Try it

```bash
python examples/04_weis_wyckoff.py
```

`tests/test_weis_wave.py` checks the toy waves, the "more effort, smaller result" reading, and the rule that a one-point dip does not end a wave whose distance is 2.
