# Reading big one-bar OSC swings on TSLA

The study is `scripts/osc_spread_study.py`. The data is TSLA regular-session bars from 2025-12-10 to 2026-12-10: 6,551 fifteen-minute bars and 19,652 five-minute bars. The Willard oscillator is set to Medium. The interactive trainer is in `reports/osc_trainer/`.

**Definitions**
- **Big swing:** the oscillator changes by 30 points or more from one bar to the next, out of a 0–100 scale. About 14% of bars qualify.
- **Diverging bar:** the oscillator drops while the candle closes green, or jumps while the candle closes red.
- **Baseline:** every other candle of the same colour that had no big oscillator move.

**15-minute results**

| Bar type | n | Avg next 1h | Baseline | t | Called direction | Avg next 30m | t |
|---|---|---|---|---|---|---|---|
| OSC drops, red candle | 407 | −0.059% | 0.000% | −1.4 | 52.1% | −0.022% | −0.8 |
| OSC drops, green candle (diverges) | 68 | −0.052% | +0.023% | −0.7 | 53.3% | +0.043% | 0.3 |
| OSC jumps, green candle | 381 | −0.062% | +0.023% | −1.8 | 46.0% | −0.089% | **−3.2** |
| OSC jumps, red candle (diverges) | 59 | 0.000% | 0.000% | 0.0 | 44.7% | −0.031% | −0.4 |

24 variants were tried, so a result needs a t of about 3.1 to count.
- Nothing predicts direction.
- The only borderline result: a big jump on a green 15-minute candle tends to fade slightly. It leans the same way in both halves of the year, and its size, −0.09%, is below trading costs.
- On the 5-minute chart, no result passes the t threshold.

**Why divergences happen**
- On 15-minute bars, 97% of "OSC drops, green candle" cases come right after a bar that closed lower, and 90% of "OSC jumps, red candle" cases come right after a bar that closed higher. On 5-minute bars the figures are 91% and 96%.
- The diverging candle has a small body: a median of 0.16 ATR, against 0.33–0.38 for all bars.
- In short, the smoothed oscillator lags by about a bar. A one-bar divergence is the oscillator catching up with the previous candle during a pause. It is not hidden selling or buying.

**Caveat:** about half of this window falls after the research holdout start (2026-05-21). Treat this report as a description, not a strategy test.
