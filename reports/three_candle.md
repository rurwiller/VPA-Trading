# 3-candle reversal (volatility candle -> inverted hammer -> engulfer) backtest

Bullish version (as on the chart), bars 1-2-3:
  1. volatility candle: red, range >= 1.5x the average range of the 20 bars before it, body >= 50% of its range
  2. inverted hammer:   body <= 35% of its range, upper wick >= 2x body, lower wick <= 25% of range,
                        sitting at the bottom of bar 1 (body top below bar 1's midpoint)
  3. engulfer:          green, opens at or below bar 2's body bottom and closes at or above bar 2's body top
Bearish version = the mirror (big green candle, shooting star at its top, red engulfer).
"Strict" variant: the engulfer must also close beyond bar 2's whole candle (above its high / below its low).

Trade: enter at the next bar's open. Stop just beyond the 3-bar pattern's extreme. Exits at 1R, 2R or 3R targets;
if neither stop nor target is hit, intraday trades close at the day's last bar (no overnight), daily trades after
10 bars. Stop and target in the same bar counts as the stop. Cost 0.03% of price a round trip, charged in R.
Baseline: the same trade on every plain engulfing candle (no volatility candle or hammer needed), to show whether
the first two candles add anything.

Data: Alpaca 1-minute bars Nov 2021 - Nov 3 2026 (regular hours only, built into 5/15/30/60-minute bars from 9:30)
and daily bars 2016 - Nov 2026. SPY stands in for SPX. Symbols: SPY, QQQ and the Mag 7.
Results are split: before the holdout (to May 20 2026) and the holdout (May 21 2026 on).

Cells: average result per trade in R after costs (t-statistic). 1R = the distance from entry to the stop.


## Before the holdout (Nov 2021 / 2016 to May 20 2026)

| Timeframe | Set | Trades | Win rate at 2R | Typical risk | 1R target | 2R target | 3R target |
|---|---|--:|--:|--:|--:|--:|--:|
| 5m | Pattern, both sides | 942 | 32% | 0.12% | -0.41R (t -10.5) | -0.43R (t -8.9) | -0.43R (t -7.8) |
| 5m | Pattern, long only | 420 | 33% | 0.12% | -0.43R (t -7.4) | -0.43R (t -5.8) | -0.44R (t -5.2) |
| 5m | Pattern, short only | 522 | 32% | 0.12% | -0.39R (t -7.4) | -0.44R (t -6.8) | -0.43R (t -5.8) |
| 5m | Pattern, strict engulfer | 228 | 34% | 0.19% | -0.27R (t -3.7) | -0.28R (t -3.0) | -0.27R (t -2.5) |
| 5m | Plain engulfer (baseline) | 72008 | 35% | 0.14% | -0.67R (t -3.2) | -0.64R (t -3.0) | -0.62R (t -3.0) |
| 15m | Pattern, both sides | 333 | 36% | 0.24% | -0.22R (t -4.2) | -0.24R (t -3.8) | -0.19R (t -2.7) |
| 15m | Pattern, long only | 160 | 34% | 0.24% | -0.24R (t -3.2) | -0.27R (t -3.0) | -0.19R (t -1.8) |
| 15m | Pattern, short only | 173 | 38% | 0.23% | -0.20R (t -2.8) | -0.21R (t -2.4) | -0.20R (t -2.0) |
| 15m | Pattern, strict engulfer | 76 | 36% | 0.42% | -0.25R (t -2.6) | -0.20R (t -1.8) | -0.23R (t -2.0) |
| 15m | Plain engulfer (baseline) | 25954 | 38% | 0.22% | -0.25R (t -28.5) | -0.22R (t -23.3) | -0.22R (t -21.2) |
| 30m | Pattern, both sides | 168 | 38% | 0.27% | -0.22R (t -3.5) | -0.24R (t -3.4) | -0.26R (t -3.4) |
| 30m | Pattern, long only | 70 | 41% | 0.30% | -0.19R (t -1.9) | -0.26R (t -2.4) | -0.24R (t -2.1) |
| 30m | Pattern, short only | 98 | 36% | 0.25% | -0.25R (t -3.0) | -0.23R (t -2.4) | -0.28R (t -2.6) |
| 30m | Pattern, strict engulfer | 28 | 46% | 0.38% | -0.10R (t -0.8) | -0.04R (t -0.3) | -0.18R (t -1.4) |
| 30m | Plain engulfer (baseline) | 12284 | 40% | 0.34% | -0.18R (t -18.1) | -0.15R (t -14.8) | -0.15R (t -13.4) |
| 60m | Pattern, both sides | 105 | 37% | 0.28% | -0.21R (t -3.3) | -0.22R (t -3.1) | -0.21R (t -2.9) |
| 60m | Pattern, long only | 50 | 44% | 0.32% | -0.15R (t -1.4) | -0.12R (t -1.0) | -0.11R (t -0.9) |
| 60m | Pattern, short only | 55 | 31% | 0.21% | -0.27R (t -3.4) | -0.31R (t -4.0) | -0.31R (t -4.0) |
| 60m | Pattern, strict engulfer | 19 | 63% | 0.71% | -0.02R (t -0.3) | -0.02R (t -0.3) | -0.02R (t -0.3) |
| 60m | Plain engulfer (baseline) | 5706 | 41% | 0.51% | -0.10R (t -12.1) | -0.09R (t -10.2) | -0.09R (t -9.7) |
| daily | Pattern, both sides | 12 | 42% | 1.24% | -0.27R (t -1.0) | +0.06R (t 0.1) | -0.18R (t -0.4) |
| daily | Pattern, long only | 2 | 50% | 1.24% | -0.03R (t nan) | +0.47R (t nan) | +0.97R (t nan) |
| daily | Pattern, short only | 10 | 40% | 1.53% | -0.32R (t -1.1) | -0.02R (t -0.1) | -0.41R (t -1.0) |
| daily | Pattern, strict engulfer | 4 | 50% | 3.88% | -0.23R (t -0.5) | +0.02R (t 0.0) | -0.43R (t -1.3) |
| daily | Plain engulfer (baseline) | 1717 | 37% | 2.40% | -0.10R (t -4.1) | -0.06R (t -1.9) | -0.08R (t -2.4) |

## Holdout (May 21 2026 on)

| Timeframe | Set | Trades | Win rate at 2R | Typical risk | 1R target | 2R target | 3R target |
|---|---|--:|--:|--:|--:|--:|--:|
| 5m | Pattern, both sides | 89 | 33% | 0.13% | -0.36R (t -3.3) | -0.40R (t -2.8) | -0.51R (t -3.2) |
| 5m | Pattern, long only | 45 | 24% | 0.15% | -0.38R (t -2.5) | -0.57R (t -3.2) | -0.61R (t -3.2) |
| 5m | Pattern, short only | 44 | 41% | 0.12% | -0.35R (t -2.1) | -0.23R (t -1.0) | -0.40R (t -1.5) |
| 5m | Pattern, strict engulfer | 24 | 29% | 0.15% | -0.58R (t -2.6) | -0.37R (t -1.2) | -0.49R (t -1.6) |
| 5m | Plain engulfer (baseline) | 8754 | 34% | 0.12% | -0.41R (t -26.5) | -0.39R (t -21.8) | -0.40R (t -20.5) |
| 15m | Pattern, both sides | 29 | 38% | 0.18% | +0.03R (t 0.2) | +0.05R (t 0.2) | +0.05R (t 0.2) |
| 15m | Pattern, long only | 14 | 29% | 0.20% | +0.15R (t 0.6) | -0.21R (t -0.6) | -0.31R (t -0.8) |
| 15m | Pattern, short only | 15 | 47% | 0.16% | -0.08R (t -0.3) | +0.29R (t 0.7) | +0.39R (t 0.9) |
| 15m | Pattern, strict engulfer | 4 | 25% | 0.33% | -0.54R (t -1.0) | -0.29R (t -0.4) | -0.26R (t -0.3) |
| 15m | Plain engulfer (baseline) | 3004 | 37% | 0.21% | -0.23R (t -13.8) | -0.23R (t -11.1) | -0.22R (t -9.8) |
| 30m | Pattern, both sides | 23 | 35% | 0.33% | -0.20R (t -1.2) | -0.02R (t -0.1) | +0.08R (t 0.3) |
| 30m | Pattern, long only | 13 | 31% | 0.31% | -0.29R (t -1.3) | -0.23R (t -0.9) | -0.16R (t -0.5) |
| 30m | Pattern, short only | 10 | 40% | 0.34% | -0.08R (t -0.3) | +0.27R (t 0.6) | +0.38R (t 0.8) |
| 30m | Pattern, strict engulfer | 4 | 0% | 0.43% | -0.24R (t -1.9) | -0.24R (t -1.9) | -0.24R (t -1.9) |
| 30m | Plain engulfer (baseline) | 1482 | 39% | 0.32% | -0.14R (t -7.0) | -0.15R (t -6.5) | -0.16R (t -6.8) |
| 60m | Pattern, both sides | 4 | 50% | 1.00% | -0.18R (t -0.8) | -0.18R (t -0.8) | -0.18R (t -0.8) |
| 60m | Pattern, long only | 3 | 67% | 1.16% | +0.03R (t 0.2) | +0.03R (t 0.2) | +0.03R (t 0.2) |
| 60m | Pattern, short only | 1 | 0% | 0.85% | -0.80R (t nan) | -0.80R (t nan) | -0.80R (t nan) |
| 60m | Pattern, strict engulfer | 1 | 0% | 3.00% | -0.16R (t nan) | -0.16R (t nan) | -0.16R (t nan) |
| 60m | Plain engulfer (baseline) | 662 | 41% | 0.51% | -0.10R (t -4.6) | -0.11R (t -4.6) | -0.10R (t -4.3) |
| daily | Pattern, both sides | 0 | - | - | - | - | - |
| daily | Pattern, long only | 0 | - | - | - | - | - |
| daily | Pattern, short only | 0 | - | - | - | - | - |
| daily | Pattern, strict engulfer | 0 | - | - | - | - | - |
| daily | Plain engulfer (baseline) | 58 | 41% | 3.41% | -0.06R (t -0.5) | +0.01R (t 0.1) | +0.07R (t 0.4) |

60 pattern variants were scored before the holdout; with that many tries a result needs t above 3.3 to be more than luck (Bonferroni).

## By symbol (pattern, both sides, 2R target, all years)

| Symbol | 5m | 15m | 30m | 60m | daily |
|---|--:|--:|--:|--:|--:|
| SPY | -0.82R (111) | -0.21R (43) | -0.34R (10) | -0.39R (21) | +1.92R (1) |
| QQQ | -0.77R (106) | -0.09R (35) | -0.42R (28) | -0.22R (18) | -0.06R (3) |
| AAPL | -0.54R (116) | -0.09R (48) | +0.04R (22) | -0.08R (14) | - |
| AMZN | -0.39R (121) | -0.44R (45) | +0.01R (28) | -0.17R (15) | +0.36R (3) |
| GOOGL | -0.22R (108) | -0.30R (30) | -0.08R (26) | -0.50R (8) | -0.03R (3) |
| META | -0.28R (101) | -0.30R (40) | -0.38R (20) | -0.15R (9) | - |
| MSFT | -0.43R (129) | -0.41R (43) | -0.26R (17) | +0.02R (7) | - |
| NVDA | -0.14R (144) | +0.05R (51) | -0.31R (20) | -0.15R (13) | -1.01R (1) |
| TSLA | -0.36R (95) | -0.22R (27) | -0.32R (20) | -0.13R (4) | -1.01R (1) |

## Before costs (pattern, both sides, all years)

The 0.03% round-trip cost is large next to a 0.1-0.3% stop, so this shows the pattern itself with costs added back.

| Timeframe | Trades | 1R target | 2R target | 3R target |
|---|--:|--:|--:|--:|
| 5m | 1031 | +0.03R (t 0.9) | +0.00R (t 0.0) | -0.01R (t -0.2) |
| 15m | 362 | -0.03R (t -0.6) | -0.05R (t -0.8) | -0.00R (t -0.1) |
| 30m | 191 | -0.09R (t -1.5) | -0.08R (t -1.2) | -0.09R (t -1.2) |
| 60m | 109 | -0.05R (t -1.0) | -0.06R (t -0.9) | -0.05R (t -0.8) |
| daily | 12 | -0.24R | +0.09R | -0.14R |

## Daily candles on all 415 S&P 500 stocks and ETFs on file (2016 to Nov 2026, 10-day time stop)

| Set | Trades | Win rate at 2R | Typical risk | 1R target | 2R target | 3R target |
|---|--:|--:|--:|--:|--:|--:|
| Before the holdout, both sides | 858 | 38% | 2.07% | -0.03R (t -0.7) | +0.00R (t 0.0) | -0.00R (t -0.0) |
| Before the holdout, long only | 393 | 43% | 2.24% | +0.09R (t 1.9) | +0.12R (t 1.8) | +0.10R (t 1.4) |
| Before the holdout, short only | 465 | 35% | 1.95% | -0.13R (t -2.4) | -0.10R (t -1.5) | -0.09R (t -1.3) |
| Holdout, both sides | 39 | 36% | 2.39% | -0.20R (t -1.3) | +0.07R (t 0.3) | +0.34R (t 1.1) |
