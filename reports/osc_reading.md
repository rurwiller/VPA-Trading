# Reading Willard 3.1 big-spread oscillator candles on TSLA

- **Study:** `scripts/osc_spread_study.py`. The candles are ported in `vpa_trading/willard_osc.py:osc_candles`, which mirrors `f_osc_candle` in the Pine script.
- **Data:** TSLA regular-session bars from 2025-12-10 to 2026-12-10: 6,551 fifteen-minute and 19,652 five-minute.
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

48 variants were tried, so a result needs a t of about 3.3 to count. **No result reaches it.** Read the rows below as leans, not signals.

- **Disagree, red OSC on a green price candle:** price won. TSLA rose 71% of the time. In 82% of cases the previous price bar had closed lower, and the green body was small: 0.15 ATR, against 0.33 for a typical bar. This is the oscillator lagging the previous push.
- **Agree, red/red:** TSLA kept falling 60% of the time, and the effect shows in both halves of the year.
- **Green/green:** these faded, −0.115% at 30 minutes. The effect comes entirely from the first half of the year (t −4.0); the second half is flat.
- **Big red ending below 20:** this is what the 🕯 factor counts toward a Call. It kept falling 67% of the time (74 cases, −0.16% over the next hour, t −1.3). This test looks at the candle alone, without the indicator's Ready setup and alignment window.
- **5m:** no result reaches |t| 2.

Caveat: about half of this window falls after the research holdout start (2026-05-21). Treat it as a description, not a strategy test.
