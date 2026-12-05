# Start here

> This repository is for study and observation only. It is not investment advice, it is not a trading system, and it is not a promise of returns. Nothing here places an order or connects to a broker.

This is a small library for learning a few famous ways of looking at a price chart. The programs compute those ideas and draw them. They do not tell you to buy or sell.

If you have never used a chart indicator, read the pages in order. Each one starts from the picture.

中文从头读起：[notes/zh/00-start-here.md](../zh/00-start-here.md)。

## Read in this order

```mermaid
flowchart LR
  A["What a price bar is"] --> B["Moving averages"]
  B --> C["Williams VIX Fix"]
  C --> D["Weinstein's four stages"]
  D --> E["Wyckoff and the Weis wave"]
```

1. [Moving averages](01-moving-averages.md). A smoother line through recent prices. The gentlest idea, and the one the later pages lean on.
2. [Williams VIX Fix](02-williams-vixfix.md). One short formula. It asks how far today's low sits below the recent highest close.
3. [Weinstein's four stages](03-weinstein-stages.md). A way of talking about a weekly chart with a 30-week average. The code is a classroom version of that story, not the book itself.
4. [Wyckoff and the Weis wave](04-wyckoff-and-weis.md). Three old ideas about price and volume, then a wave chart that adds the volume up. This page is last because more of it is a way of looking, not a formula.

## Words used on every page

A **price bar** is one period of trading: a day, a week, or whatever clock you chose. It has four prices and a volume.

![One made-up price bar, with the open, high, low, close, and volume named.](../figures/ohlc-anatomy.en.png)

| Word | Meaning here |
| --- | --- |
| Open | Where the bar started. |
| High | The highest trade during the bar. |
| Low | The lowest trade during the bar. |
| Close | Where the bar ended. Most of the averages use this. |
| Volume | How much traded during the bar. On the practice data, the number is invented. |
| Window, or period | How many recent bars a formula looks back over. A 20-bar average uses the last 20 closes. |
| Lag | The smoother is late. It follows the price instead of sitting on top of it. |
| Practice series | Prices this project made up, so the pictures have something to draw. Not a quotation from an exchange. |

Every chart in these notes has a gray line at the bottom: it is a study picture, not a signal.

## The practice data

Two invented series live in [`data/`](../../data).

- `synthetic_daily.csv` drifts, then drops more sharply than the rest of the path, on purpose, so the VIX Fix has an obvious spike. It is not a historical crash.
- `synthetic_weekly.csv` has strong rises and long flat stretches, so a 30-week average has a clear story. Real weekly charts are usually messier.

The recipe is in `indicator_study/synthetic.py`, with the random seed written down. You can open the CSV in a spreadsheet. Running the examples recomputes the same numbers.

## Run the examples

From the repository folder:

```bash
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest
python examples/run_all.py
```

`pytest` checks the arithmetic. `examples/run_all.py` prints a short walkthrough and refreshes the pictures in `notes/figures/`. You do not need that step to read the notes. The pictures are already here.

To refresh one lesson only:

```bash
python examples/01_moving_averages.py
python examples/02_vixfix.py
python examples/03_weinstein.py
python examples/04_weis_wyckoff.py
```

## What this project will not do

- It does not place an order or connect to a broker or an exchange.
- It does not copy a TradingView script, a Pine script, or someone else's repository.
- It does not report a profit, a backtest of a person's trades, or a promise about the future.
- It does not stamp Wyckoff event names (a spring, an upthrust, and the rest) onto a chart. Those are later teaching words. The page on Wyckoff says which part is old and which part came later.
