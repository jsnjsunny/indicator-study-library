# Weinstein's four stages

> This repository is for study and observation only. It is not investment advice, it is not a trading system, and it is not a promise of returns. Nothing here places an order or connects to a broker.

Stan Weinstein looked at weekly charts and a 30-week simple average of the weekly closes. He described four stages of a major cycle. The colors below are names for that story. They are not instructions.

| Stage | Plain name | The idea |
| --- | --- | --- |
| 1 | Basing | After a decline, the average flattens and price swings around it. |
| 2 | Advancing | Price is above a rising average. |
| 3 | Topping | After an advance, the average flattens and price swings around it. |
| 4 | Declining | Price is below a falling average. |

The book also talks about volume, relative strength, and whether a breakout has room. None of that is a single formula. The coloring in this library uses only the close and the average. The numeric cutoff is a study choice, explained below. It is not a number from the 1988 book.

## A tidy sketch, drawn by hand

![A hand-drawn price path through a decline, a base, an advance, a top, and another decline, with a slower average underneath.](../figures/stage-sketch.en.png)

This picture is not calculated. It is the story with the wrinkles ironed out. The next two pictures are calculated, and they are less tidy. That is the point of having both.

## Eighteen closes you can recompute

![Eighteen made-up closes, a 3-bar average, and the stage colors from the study rules.](../figures/stage-toy.en.png)

The real lesson uses 30 weeks. This toy uses a window of 3, a slope over 1 bar, and a flat cutoff of 5%, so the arithmetic fits on a page.

Rules, once the average and its slope both exist:

- **Advancing** when the close is above the average and the average has risen by more than the cutoff.
- **Declining** when the close is below the average and the average has fallen by more than the cutoff.
- Otherwise, if the last advance-or-decline was an advance, call it **topping**.
- Otherwise, if that last one was a decline, call it **basing**.
- Otherwise call it **unresolved**. A flat average can be a base or a top, and the difference is what came before. If that earlier trend is not on the chart, the function refuses to guess.

A close that lands exactly on the average is neither above nor below.

On the toy, bar 7 is already back above the average, and the label is still basing. The average itself has not risen enough yet. The encoding waits for the average, not for one poke through the line. Bars 0, 1, and 2 are blank: there is not enough data for a slope. Blank is not the same thing as unresolved.

```mermaid
stateDiagram-v2
  [*] --> Unresolved
  Unresolved --> Advancing: average rising and close above it
  Unresolved --> Declining: average falling and close below it
  Declining --> Basing: no longer a clear decline
  Basing --> Advancing: average rising and close above it
  Advancing --> Topping: no longer a clear advance
  Topping --> Declining: average falling and close below it
```

An advance can also go straight to a decline, and a decline straight to an advance, when the bar meets the other rule. The diagram's "otherwise" arrows are the flat stretches.

## The same rules on weekly practice data

![Invented weekly closes, a 30-week average, and stage shading. Long stretches are named. A thin flicker shows the cutoff twitching.](../figures/stage-chart.en.png)

Defaults for this picture, and for `weinstein_stages`:

- window of 30 bars, the weekly length Weinstein described
- slope measured over 5 bars
- flat cutoff of 1 percent over those 5 bars, not 1 percent per bar

The 1 percent is a round teaching cutoff. Change it and the edges move. Short flickers, including the thin mark near the 2016–2017 peak, are the cutoff twitching. They are left on the picture so the encoding does not look cleaner than it is.

The function does not resample. If you pass daily closes and leave the window at 30, you get a 30-day average, which is a different study. Build weekly closes first, or choose another window on purpose.

The gray footer still applies: the colors are names, not a plan.

## Source

Stan Weinstein, *Secrets for Profiting in Bull and Bear Markets*, McGraw-Hill, 1988.

A short public restatement, which is a summary and not the book: Investopedia, "Trading with Stage Analysis," <https://www.investopedia.com/articles/investing/070715/trading-stage-analysis.asp>.

## Try it

```bash
python examples/03_weinstein.py
```

`tests/test_weinstein.py` checks the eighteen-bar labels by hand, including the bar that pops above the average and stays labeled basing.
