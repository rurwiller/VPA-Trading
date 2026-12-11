# Reading Willard 3.1 big-spread oscillator candles on TSLA

- **Study:** `scripts/osc_spread_study.py`. The candles are ported in `vpa_trading/willard_osc.py:osc_candles`, which mirrors `f_osc_candle` in the Pine script.
- **Data:** TSLA regular-session 1m bars from 2025-12-10 to 2026-12-10, resampled to 3, 5, 9, 15, 30 and 60 minutes from 9:30 each session.
- **Trainer:** `reports/osc_trainer/`.

**Definitions**
- **Oscillator candle:** opens at the previous oscillator value. Relative volume (against a 20-bar average) scales both parts:
  - Body: ×0.74 when volume is below 0.75× average, ×1.26 when above 1.25×.
  - Wicks: ×1.26 for low volume and ×0.74 for high.
- **Big spread:** the indicator's own 🕯 rule, a wick-to-wick size of at least 2.5× the average of the previous 20 candles. That's 8.6% of 15m candles and 7.5% of 5m candles.
- **Baseline:** every other price candle of the same colour that had no big spread.

## 15-minute results

"OSC's way" means price fell after a red oscillator candle or rose after a green one.

| OSC candle / price candle | n | Avg next 30m | t | Avg next 1h | Baseline | t | OSC's way |
|---|---|---|---|---|---|---|---|
| Red / red (agree) | 225 | −0.040% | −1.1 | −0.118% | 0.000% | −2.1 | 60.3% |
| Red / green (disagree) | 50 | +0.160% | 1.8 | +0.226% | +0.023% | 1.8 | 29.3% |
| Green / green (agree) | 225 | −0.115% | −3.0 | −0.091% | +0.023% | −1.9 | 44.7% |
| Green / red (disagree) | 62 | −0.106% | −1.5 | −0.102% | 0.000% | −0.9 | 49.0% |

With all six timeframes, 92 variants were tried, so a result needs a t of about 3.5 to count. **No result reaches it.** Read the rows below as leans, not signals.

- **Disagree, red OSC on a green price candle:** price won. TSLA rose 71% of the time. In 82% of cases the previous price bar had closed lower, and the green body was small: 0.15 ATR, against 0.33 for a typical bar. This is the oscillator lagging the previous push.
- **Agree, red/red:** TSLA kept falling 60% of the time, and the effect shows in both halves of the year.
- **Green/green:** these faded, −0.115% at 30 minutes. The effect comes entirely from the first half of the year (t −4.0); the second half is flat.
- **Big red ending below 20:** this is what the 🕯 factor counts toward a Call. It kept falling 67% of the time (74 cases, −0.16% over the next hour, t −1.3). This test looks at the candle alone, without the indicator's Ready setup and alignment window.

## Next hour on every timeframe

Each cell is the average move over the next hour, then (how often price went the OSC's way, number of cases, t against the baseline). On 9m candles the hour is 7 candles (63 minutes).

| OSC / price candle | 3m | 5m | 9m | 15m | 30m | 1h |
|---|---|---|---|---|---|---|
| Red OSC / red price | -0.03% (53%, n 1060, t -1.3) | +0.02% (49%, n 618, t 0.6) | +0.05% (49%, n 349, t 0.9) | -0.12% (60%, n 225, t -2.1) | -0.08% (46%, n 110, t -1.2) | -0.02% (52%, n 46, t -0.4) |
| Red OSC / green price | -0.06% (55%, n 161, t -1.0) | -0.01% (60%, n 134, t -0.1) | +0.04% (50%, n 68, t 0.3) | +0.23% (29%, n 50, t 1.8) | +0.27% (33%, n 28, t 1.8) | -0.26% (82%, n 11, t -2.7) |
| Green OSC / green price | -0.01% (48%, n 1005, t -0.5) | +0.03% (52%, n 605, t 0.7) | -0.03% (43%, n 339, t -0.7) | -0.09% (45%, n 225, t -1.9) | +0.09% (49%, n 123, t 1.1) | -0.12% (42%, n 48, t -1.7) |
| Green OSC / red price | +0.00% (47%, n 210, t -0.0) | +0.07% (56%, n 112, t 0.9) | -0.20% (34%, n 78, t -2.1) | -0.10% (49%, n 62, t -0.9) | -0.13% (42%, n 45, t -1.0) | -0.19% (31%, n 15, t -2.0) |

- **3m to 9m:** almost nothing.
- **15m and 30m:** both show the "red OSC on a green price candle → price rises" lean.
- **1h:** the samples are too small to read.

Caveat: about half of this window falls after the research holdout start (2026-05-21). Treat it as a description, not a strategy test.

## All six timeframes at one moment (`scripts/osc_mtf_study.py`)

**Method**
- Decision points: every 15-minute mark from 9:45 to 15:00, 4,787 in total.
- Inputs: each timeframe's last *closed* candle, so higher timeframes can be up to one candle old.
- Outcome: TSLA's move over the next hour, from 1-minute closes. Up or down means more than 0.25%; anything smaller is chop.

**Baseline**

| Every moment | Up | Down | Chop |
|---|---|---|---|
| Next hour | 29% | 32% | 39% |

**Findings**
- **More green OSC candles, slightly worse next hour.** With all 6 green (62 times), the next hour was up 18%, down 44%, average −0.12% (t −1.7). The average falls step by step from 0–1 green (about +0.02%) to 6 green.
- **OSC above 80 on 4 or more timeframes leans down.** Over 146 moments the next hour was up 25%, down 39%, average −0.10% (t −1.8). The lean shows in both halves of the year.
- **OSC below 20 on 4 or more timeframes leans nowhere.** Average +0.02%.
- **High volume helps a little.** In a mixed picture where the last 15m candle had volume above 1.25× its average (463 moments), the next hour averaged +0.10% (t 2.4).

**Why these numbers are weaker than they look**
- Decision points are 15 minutes apart, so their next-hour windows overlap. The t-values overstate the evidence.
- 26 splits were tried.
- None of the results is a trading signal.

**Known issue in the port: OSC pinned at 50**
- The ported OSC sits at exactly 50 on 4–9% of candles, for stretches of up to 20 candles. An example is TSLA 9m on 2026-05-29 from 11:45.
- The cause: `ta.stoch` of the VWAP z-score returns na when its 6-bar range is flat. The port's 20-bar `lowest`/`highest` then return na for 20 bars, and the normalisation falls back to 50.
- Whether TradingView behaves the same way depends on how Pine's `ta.lowest`/`ta.highest` treat na values. This still needs to be checked against a chart.
