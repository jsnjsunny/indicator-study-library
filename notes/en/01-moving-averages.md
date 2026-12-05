# Moving averages

> This repository is for study and observation only. It is not investment advice, it is not a trading system, and it is not a promise of returns. Nothing here places an order or connects to a broker.

A moving average is a smoother line drawn from recent prices. It is there so you can see the general direction without every small wiggle. It does not know what happens next.

If you remember three things, the rest of the family is easier:

- On a straight ramp, the simple average and the usual exponential average lag by about the same amount. After a sharp turn, the exponential average hugs the price sooner.
- Wilder's smoother lags more. It is the slow cousin inside his RSI and ATR.
- DEMA, TEMA, Hull, the zero-lag EMA, and T3 try to buy some of that lag back. The usual price is extra wobble, or a line that shoots past the price. Kaufman and McGinley change speed on purpose.

## One point is a window of closes

![Five closes averaged into one dot. The filled dot is drawn on the newest bar. The open dot marks the middle of the same five bars.](../figures/sma-window.en.png)

The simple average adds the closes in the window and divides by how many there are. Every close counts the same.

Charting programs, including this library, draw that average on the **newest** bar of the window, not in the middle. Part of the lag you see is just that drawing choice. The open dot in the picture is the middle of the same five bars. The filled dot is where the line actually goes.

## Who gets a say

![Weight shapes for a simple average, a weighted average, an EMA's memory, a triangular average, and ALMA.](../figures/weight-shapes.en.png)

Taller means that close pulls the line harder. Older bars are on the left.

| Line | In one sentence | Where it comes from |
| --- | --- | --- |
| Simple (SMA) | Ordinary average. Equal weights. | Classical. No single inventor. |
| Weighted (WMA) | Newest close gets weight n, then n−1, down to 1. | Classical. |
| Exponential (EMA) | Newer closes count more. The charting fade is `2/(n+1)`. | The fade that matches an SMA's lag is discussed by Patrick Mulloy, *Technical Analysis of Stocks & Commodities*, January 1994. |
| Wilder | Same idea as an EMA, but the fade is `1/n`, so it is slower. | J. Welles Wilder Jr., *New Concepts in Technical Trading Systems*, 1978. |
| Triangular | Weights rise to the middle, then fall. | Classical. This library uses those weights, not "an average of an average." |
| Volume-weighted | Like a simple average, except busier bars pull harder. | The close is multiplied by volume. |
| DEMA | `2×EMA − EMA(EMA)`. On a straight ramp the usual lag disappears. | Patrick Mulloy, TASC, January 1994. |
| TEMA | `3×EMA1 − 3×EMA2 + EMA3`. Three layers, for a curving path. | Patrick Mulloy, TASC, February 1994. Not the same as smoothing three times and stopping. |
| Hull | A fast weighted average and a slow one are mixed, then smoothed again. | Alan Hull, [hull moving average](https://alanhull.com/hull-moving-average). Often dated 2005. |
| Kaufman (KAMA) | Speeds up when price travels in a straight line, slows down when price chops. | Perry Kaufman, *Smarter Trading*, 1995. Teaching defaults here are 10, 2, and 30. |
| ALMA | A Gaussian hump of weights, shifted toward the newer bars. | Arnaud Legoux, 2009, often credited jointly to Dimitris Kouzis-Loukas. Offset 0.85 and sigma 6. This study does not floor the center of the hump. |
| McGinley | Takes a bigger step when price runs away from it, and chases a drop faster than a rise. | John McGinley, 1990s. A public walkthrough is Brian Twomey, TASC, March 2010. The extra 0.6 some programs use is off unless you pass `k=0.6`. |
| Zero-lag EMA | Nudge the price forward by about half a window, then take an EMA. | The construction commonly published as ZLEMA. John Ehlers wrote at length about lag. This is that published construction, not a vendor's function. |
| T3 | Tim Tillson's 1998 smoother. | TASC, January 1998. The "volume factor" defaults to 0.7. It is a mixing dial, **not** the number of shares traded. |

Kaufman and McGinley are missing from the weight picture because their weights change with the path. The EMA bars are only the shape of its memory, cut off and rescaled. A real EMA never quite forgets.

## After a jump

![A price that stays at 0, then jumps to 1. The simple average arrives late, the exponential average curves up, and Hull overshoots.](../figures/step-response.en.png)

The price sits still, then jumps, then sits still again. The simple average needs the whole window to arrive: every old 0 has to fall out of the window. Hull gets there sooner and goes past 1. Less lag is not free.

## On a straight ramp, the lag is a number

![A straight ramp with a simple average, an exponential average, Wilder, and DEMA. The simple and exponential averages share one gap. DEMA sits on the ramp.](../figures/ramp-lag.en.png)

This is a lab bench, not a market. The price goes up by 1 each bar, so the vertical gap **is** the lag in bars.

For a window of 21:

- Simple and exponential: about 10 bars behind. That is `(21 − 1) / 2`. Mulloy points out that those two lags match, once the exponential average has settled.
- Wilder: about 20 bars behind. That is `21 − 1`, because its fade is slower.
- DEMA: about 0. That is what Mulloy built it to do on a straight line.

The dotted price line sits under DEMA. They are drawn on top of each other on purpose.

The example script measures every average, not only these four. Two results are easy to misread. McGinley falls far behind on a rising ramp, because the formula takes small steps while price is above the line. A lag of hundreds of bars on this lab bench is that behavior, not a broken calculation. T3, despite the low-lag reputation, is still about 9 bars behind on this same ramp. DEMA, TEMA, and the zero-lag EMA are the ones that sit on the price here. Hull is under a bar behind. The table is the measurement.

## On the practice series

![Close, 20-bar simple average, 20-bar exponential average, and 20-bar Hull on the invented daily series.](../figures/ma-overlay.en.png)

The drop is exaggerated so the delay is easy to see. After the sharp turn, the simple average is the last to follow. Hull turns sooner and can cut inside the move. None of these lines is a signal.

## Try the numbers

```bash
python examples/01_moving_averages.py
```

The script prints the one-sentence catalog and the measured lag of each line on a ramp. `tests/test_moving_averages.py` checks the formulas that have a single right answer, including the ramp lags.
