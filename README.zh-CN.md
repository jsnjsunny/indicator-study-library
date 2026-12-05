# 指标学习笔记

> 本仓库只用于学习和观察。它不是投资建议，不是交易系统，也不承诺任何收益。这里没有任何下单功能，也不连接券商。

这是一个很小的学习库，用来认识几种著名的看图方法。代码根据公开的方法说明来计算，并把结果画出来。它不告诉你该买还是该卖。

英文说明在 [README.md](README.md)。中文课从 [notes/zh/00-start-here.md](notes/zh/00-start-here.md) 开始。

![一根编出来的 K 线，标出开盘价、最高价、最低价、收盘价和成交量。](notes/figures/ohlc-anatomy.zh.png)

## 写给谁

写给第一次见到这些名字的人。每一课都先说这个方法想让你看见什么，第一次出现的词会解释，句子旁边有图。顺序是：

1. [移动平均线](notes/zh/01-moving-averages.md)。最温和的一个想法。
2. [威廉姆斯 VIX Fix](notes/zh/02-williams-vixfix.md)。一条很短的公式。
3. [温斯坦的四个阶段](notes/zh/03-weinstein-stages.md)。用均线来讲周线的一个故事。
4. [威科夫的定律和韦斯波段](notes/zh/04-wyckoff-and-weis.md)。最多需要“用眼睛看”的一页，所以放在最后。

```mermaid
flowchart LR
  A["价格柱"] --> B["移动平均"]
  B --> C["VIX Fix"]
  C --> D["四个阶段"]
  D --> E["威科夫和韦斯"]
```

## 安装和运行

在本目录，使用 Python 3.10 或更新版本：

```bash
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest
python examples/run_all.py
```

`pytest` 检查算术。示例脚本会用中文和英文打印一段简短说明，并刷新 `notes/figures/` 里的图。图已经嵌在笔记里，所以不运行也可以先读。

一次只看一课：

```bash
python examples/01_moving_averages.py
python examples/02_vixfix.py
python examples/03_weinstein.py
python examples/04_weis_wyckoff.py
```

依赖只有 NumPy、pandas、Matplotlib 和 pytest。安装里没有交易平台。

## 仓库里有什么

| 部分 | 内容 |
| --- | --- |
| `indicator_study/moving_averages.py` | 简单、指数、加权、怀尔德、三角、成交量加权、DEMA、TEMA、赫尔、考夫曼、勒古、麦金利、零滞后、T3。 |
| `indicator_study/vixfix.py` | 只有威廉姆斯 2007 年的那个比值。 |
| `indicator_study/weinstein.py` | 四个阶段的学习写法。界限是我们定的，笔记里写明了。 |
| `indicator_study/wyckoff.py` | 用初学的话写的三条定律，以及把每根 K 线的价差和成交量并排放。没有价格目标。 |
| `indicator_study/weis_wave.py` | 从极端收盘价量转折，并把每一段波里的成交量加总。 |
| `notes/` | 中文和英文的入门课，图在里面。 |
| `data/` | 两套编出来的 OHLC。不是交易所行情。 |
| `tests/` | 公式没有歧义的地方，用手算结果来核对。 |

## 仓库里没有什么

- 没有下单，也没有券商或交易所接口。
- 没有复制 Pine 脚本、TradingView 脚本或别人的仓库。
- 没有把回测说成某人的历史收益，也没有对收益作承诺。
- VIX Fix 上没有布林带式的轨道。那些是后来加上的，尤其是 2014 年的一份图表脚本，不是威廉姆斯 2007 年的公式。
- 不会自动标出后来的威科夫示意图事件（弹簧、上冲失败，等等）。
- 没有点数图的价格目标。

## 出处，简表

每课里有更完整的说明。这里是一张地图。

| 主题 | 方法从哪里来 |
| --- | --- |
| 简单、加权、三角平均 | 古典平滑。没有单独的发明人。 |
| 图上常见的 EMA，以及滞后 | 帕特里克·马洛伊，1994 年 1 月。`alpha = 2/(n+1)` 的 EMA，稳定后的滞后和简单平均一样，是 `(n−1)/2`。 |
| 怀尔德平滑 | 小韦尔斯·怀尔德，《技术交易系统的新概念》，1978。 |
| DEMA 和 TEMA | 帕特里克·马洛伊，1994 年 1 月和 2 月。 |
| 赫尔 | 艾伦·赫尔，<https://alanhull.com/hull-moving-average>。 |
| KAMA | 佩里·考夫曼，《Smarter Trading》，1995。 |
| ALMA | 阿诺·勒古，2009。偏移 0.85，sigma 为 6。本学习不把高斯中心取整。 |
| 麦金利动态线 | 约翰·麦金利，1990 年代。公式讲解：布莱恩·图米，2010 年 3 月。 |
| T3 | 蒂姆·蒂尔森，1998 年 1 月。volume factor 不是成交股数。 |
| 零滞后指数平均 | 公开资料里常叫 ZLEMA 的那种做法。 |
| VIX Fix | 拉里·威廉姆斯，《The VIX Fix》，《Active Trader》，2007 年 12 月。他贴出的文本：<https://ireallytrade.com/newsletters/VIXFix.pdf>。 |
| 四个阶段 | 斯坦·温斯坦，《牛市与熊市中获利的秘密》，McGraw-Hill，1988。 |
| 三条定律 | 理查德·威科夫，1910 年的盘口书，以及他二十世纪三十年代初的课程。StockCharts ChartSchool 有一份公开的二手综述。 |
| 后来的示意图名字 | 汉克·普鲁登，《顶级交易的三项技能》，Wiley，2007。这里不识别它们。 |
| 韦斯波段 | 大卫·韦斯，《Trades About to Happen》，Wiley，2013。公开说明：<https://weisonwyckoff.com/weis-wave/>。 |

## 数据

`data/synthetic_daily.csv` 和 `data/synthetic_weekly.csv` 由 `indicator_study/synthetic.py` 生成。它们是带固定随机种子的随机游走，加了几段手设的走势，然后做了四舍五入。日线的下跌和周线的趋势都被夸大了，好让第一张图好读。它们随本仓库以 MIT 许可发布。它们不是行情，也没有数据商的许可问题。

重新生成：

```bash
python -m indicator_study.synthetic
```

## 看图之前值得知道的限度

- 直线上的均线滞后是实验室里的测量。市场不是直线。赫尔在价格跳变时会冲过头。阶跃那张图能看见这一点。
- VIX Fix 只在价格走弱时变大。它不是统计波动率，也不是芝加哥期权交易所的 VIX。
- 温斯坦是用眼睛看图的，其中还包括成交量和相对强弱。涂色的阶段只是“价格相对于均线”的一种写明规则的版本。1% 的斜率界限不在书里。很短的色块是界限在抖动。
- 威科夫的阶段名字是一种判断。本库不指定吸筹或派发。
- 韦斯波段的终点是极端收盘价，而你要等后面的 K 线走出设定的距离才知道这一点。图用了后见之明。练习图上的 5% 是为了好读，不是韦斯的参数。
- 练习数据在生成成交量时，让较大的价格波动往往配上较多的成交量。不要把它的“努力和结果”读法当成真实市场的性质。对比更清楚的是那组编出来的小波段。

## 目录

```text
indicator_study/     计算、编出来的数据，以及画图
notes/en, notes/zh   入门课
notes/figures/       课文里嵌的图
examples/            重新计算并刷新图片的脚本
tests/               算术核对
data/                两份 CSV 练习数据
```

## 许可

[MIT](LICENSE)。编出来的练习数据包含在这项许可里。上面引用的书和文章不包含在内。本仓库描述它们已经公开的方法，不复录原文。
