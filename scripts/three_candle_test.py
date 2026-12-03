"""Backtest of the user's 3-candle reversal pattern (chart shared Dec 3 2026, SPX 5m):
volatility candle -> inverted hammer -> engulfer.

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

  python scripts/three_candle_test.py  -> reports/three_candle.md
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from vpa_trading import pit  # noqa: E402

SYMS = ["SPY", "QQQ", "AAPL", "AMZN", "GOOGL", "META", "MSFT", "NVDA", "TSLA"]
TFS = [5, 15, 30, 60, "D"]
COST = 0.0003
TARGETS = (1, 2, 3)
DAILY_HOLD = 10


def rth_1m(sym):
    d = pd.read_csv(f"data/alpaca/{sym}-1m-ext.csv.gz", index_col=0, parse_dates=True)
    d.index = d.index.tz_localize("UTC").tz_convert("America/New_York")
    m = d.index.hour * 60 + d.index.minute
    return d[(m >= 570) & (m < 960)]


def bars(m1, tf):
    m = m1.index.hour * 60 + m1.index.minute
    key = [m1.index.date, (m - 570) // tf]
    g = m1.groupby(key)
    b = pd.DataFrame({"open": g.open.first(), "high": g.high.max(), "low": g.low.min(), "close": g.close.last()})
    b.index = pd.MultiIndex.from_tuples(b.index, names=["day", "k"])
    b = b.reset_index()
    b["day"] = pd.to_datetime(b.day)
    return b


def daily(sym):
    d = pd.read_csv(f"data/daily/{sym}.csv.gz", index_col=0, parse_dates=True)[["open", "high", "low", "close"]]
    d = d.reset_index().rename(columns={d.index.name or "index": "day"})
    d = d.rename(columns={d.columns[0]: "day"})
    d["k"] = 0
    return d


def signals(b):
    o, h, l, c = (b[x].to_numpy() for x in ("open", "high", "low", "close"))
    rng = h - l
    body = np.abs(c - o)
    avg = pd.Series(rng).rolling(20).mean().shift(1).to_numpy()   # average range of the 20 bars before
    top, bot = np.maximum(o, c), np.minimum(o, c)
    up_w, lo_w = h - top, bot - l
    out = []
    for i in range(22, len(b)):
        a, m, e = i - 2, i - 1, i                                 # volatility, hammer, engulfer
        vol = rng[a] >= 1.5 * avg[a] and body[a] >= 0.5 * rng[a] and rng[a] > 0
        if not vol or rng[m] <= 0:
            continue
        mid = (h[a] + l[a]) / 2
        small = body[m] <= 0.35 * rng[m]
        # bullish: red vol candle, inverted hammer at its bottom, green engulfer
        if c[a] < o[a] and small and up_w[m] >= 2 * body[m] and lo_w[m] <= 0.25 * rng[m] and top[m] < mid \
                and c[e] > o[e] and o[e] <= bot[m] and c[e] >= top[m]:
            out.append((i, 1, c[e] > h[m]))
        # bearish mirror: green vol candle, shooting star at its top, red engulfer
        if c[a] > o[a] and small and lo_w[m] >= 2 * body[m] and up_w[m] <= 0.25 * rng[m] and bot[m] > mid \
                and c[e] < o[e] and o[e] >= top[m] and c[e] <= bot[m]:
            out.append((i, -1, c[e] < l[m]))
    return out


def plain_engulfers(b):
    o, c = b.open.to_numpy(), b.close.to_numpy()
    top, bot = np.maximum(o, c), np.minimum(o, c)
    out = []
    for i in range(22, len(b)):
        m = i - 1
        if c[i] > o[i] and c[m] < o[m] and o[i] <= bot[m] and c[i] >= top[m]:
            out.append((i, 1, False))
        if c[i] < o[i] and c[m] > o[m] and o[i] >= top[m] and c[i] <= bot[m]:
            out.append((i, -1, False))
    return out


def trade(b, i, side, intraday, lows3, highs3):
    """R results for each target, from the next bar's open."""
    if i + 1 >= len(b):
        return None
    day = b.day.to_numpy()
    if intraday and day[i + 1] != day[i]:
        return None                                   # pattern on the day's last bar: no trade
    o, h, l, c = (b[x].to_numpy() for x in ("open", "high", "low", "close"))
    entry = o[i + 1]
    tick = entry * 0.0001
    stop = (lows3 - tick) if side > 0 else (highs3 + tick)
    risk = (entry - stop) * side
    if risk <= 0:
        return None
    last = len(b) - 1
    if intraday:
        same = np.nonzero(day[i + 1:] == day[i + 1])[0]
        last = i + 1 + same[-1]
    else:
        last = min(last, i + DAILY_HOLD)
    res = []
    for t in TARGETS:
        tgt = entry + side * t * risk
        r = None
        for j in range(i + 1, last + 1):
            hit_stop = l[j] <= stop if side > 0 else h[j] >= stop
            hit_tgt = h[j] >= tgt if side > 0 else l[j] <= tgt
            if hit_stop:
                r = -1.0
                break
            if hit_tgt:
                r = float(t)
                break
        if r is None:
            r = (c[last] - entry) * side / risk
        res.append(r - COST * entry / risk)
    return res, risk / entry


def run(b, sigs, intraday, sym, tf, name):
    h, l = b.high.to_numpy(), b.low.to_numpy()
    rows = []
    for i, side, strict in sigs:
        lo3, hi3 = l[i - 2:i + 1].min(), h[i - 2:i + 1].max()
        t = trade(b, i, side, intraday, lo3, hi3)
        if t is None:
            continue
        r, riskpct = t
        rows.append({"sym": sym, "tf": tf, "set": name, "day": b.day.iat[i], "side": side, "strict": strict,
                     "r1": r[0], "r2": r[1], "r3": r[2], "risk_pct": riskpct * 100})
    return rows


def summ(t, col):
    if len(t) == 0:
        return "-"
    x = t[col]
    return f"{x.mean():+.2f}R (t {pit.tstat(x):.1f})"


def main():
    rows = []
    for sym in SYMS:
        m1 = rth_1m(sym)
        for tf in TFS:
            b = daily(sym) if tf == "D" else bars(m1, tf)
            intraday = tf != "D"
            rows += run(b, signals(b), intraday, sym, tf, "pattern")
            rows += run(b, plain_engulfers(b), intraday, sym, tf, "plain engulfer")
        print(sym, "done", flush=True)
    t = pd.DataFrame(rows)
    t.to_csv("results/three_candle_trades.csv", index=False)
    ins = t[t.day < pit.HOLDOUT_START]
    hold = t[t.day >= pit.HOLDOUT_START]
    ntr = 0
    L = ["# 3-candle reversal (volatility candle -> inverted hammer -> engulfer) backtest\n",
         __doc__.split("\n\n")[1], "", __doc__.split("\n\n")[2], "", __doc__.split("\n\n")[3], "",
         "Cells: average result per trade in R after costs (t-statistic). 1R = the distance from entry to the stop.\n"]
    for title, d in [("Before the holdout (Nov 2021 / 2016 to May 20 2026)", ins), ("Holdout (May 21 2026 on)", hold)]:
        L += [f"\n## {title}\n", "| Timeframe | Set | Trades | Win rate at 2R | Typical risk | 1R target | 2R target | 3R target |",
              "|---|---|--:|--:|--:|--:|--:|--:|"]
        for tf in TFS:
            for name, sub in [("Pattern, both sides", d[(d.tf == tf) & (d.set == "pattern")]),
                              ("Pattern, long only", d[(d.tf == tf) & (d.set == "pattern") & (d.side > 0)]),
                              ("Pattern, short only", d[(d.tf == tf) & (d.set == "pattern") & (d.side < 0)]),
                              ("Pattern, strict engulfer", d[(d.tf == tf) & (d.set == "pattern") & d.strict]),
                              ("Plain engulfer (baseline)", d[(d.tf == tf) & (d.set == "plain engulfer")])]:
                lab = f"{tf}m" if tf != "D" else "daily"
                win = f"{(sub.r2 > 0).mean() * 100:.0f}%" if len(sub) else "-"
                rk = f"{sub.risk_pct.median():.2f}%" if len(sub) else "-"
                L.append(f"| {lab} | {name} | {len(sub)} | {win} | {rk} | {summ(sub, 'r1')} | {summ(sub, 'r2')} | {summ(sub, 'r3')} |")
                if d is ins and name.startswith("Pattern"):
                    for col in ("r1", "r2", "r3"):
                        if len(sub) > 1:
                            pit.log_trial("three_candle", f"{lab} {name} {col}", len(sub), sub[col].mean(), pit.tstat(sub[col]), "R")
                            ntr += 1
    L += ["", f"{ntr} pattern variants were scored before the holdout; with that many tries a result needs t above "
          f"{pit.required_t(max(ntr, 1)):.1f} to be more than luck (Bonferroni)."]
    # per symbol, pattern both sides, 2R, all data
    p = t[t.set == "pattern"]
    L += ["\n## By symbol (pattern, both sides, 2R target, all years)\n", "| Symbol | " + " | ".join(f"{x}m" if x != "D" else "daily" for x in TFS) + " |",
          "|---|" + "--:|" * len(TFS)]
    for s in SYMS:
        cells = []
        for tf in TFS:
            sub = p[(p.sym == s) & (p.tf == tf)]
            cells.append(f"{sub.r2.mean():+.2f}R ({len(sub)})" if len(sub) else "-")
        L.append(f"| {s} | " + " | ".join(cells) + " |")
    # before costs, all years, pattern both sides
    L += ["\n## Before costs (pattern, both sides, all years)\n",
          "The 0.03% round-trip cost is large next to a 0.1-0.3% stop, so this shows the pattern itself with costs added back.\n",
          "| Timeframe | Trades | 1R target | 2R target | 3R target |", "|---|--:|--:|--:|--:|"]
    for tf in TFS:
        sub = p[p.tf == tf]
        g = {c: sub[c] + COST * 100 / sub.risk_pct for c in ("r1", "r2", "r3")}
        L.append(f"| {tf}m | {len(sub)} | " + " | ".join(f"{g[c].mean():+.2f}R (t {pit.tstat(g[c]):.1f})" for c in g) + " |"
                 if tf != "D" else f"| daily | {len(sub)} | " + " | ".join(f"{g[c].mean():+.2f}R" for c in g) + " |")
    # daily on the whole S&P 500 (the 9 symbols give too few daily patterns)
    wide = []
    for f in sorted(Path("data/daily").glob("*.csv.gz")):
        s = f.name.split(".")[0]
        try:
            b = daily(s)
        except Exception:
            continue
        b = b[b.close > 5].reset_index(drop=True)
        if len(b) < 60:
            continue
        wide += run(b, signals(b), False, s, "D", "pattern")
    w = pd.DataFrame(wide)
    w.to_csv("results/three_candle_daily_sp500.csv", index=False)
    L += [f"\n## Daily candles on all {w.sym.nunique()} S&P 500 stocks and ETFs on file (2016 to Nov 2026, 10-day time stop)\n",
          "| Set | Trades | Win rate at 2R | Typical risk | 1R target | 2R target | 3R target |", "|---|--:|--:|--:|--:|--:|--:|"]
    for name, sub in [("Before the holdout, both sides", w[w.day < pit.HOLDOUT_START]),
                      ("Before the holdout, long only", w[(w.day < pit.HOLDOUT_START) & (w.side > 0)]),
                      ("Before the holdout, short only", w[(w.day < pit.HOLDOUT_START) & (w.side < 0)]),
                      ("Holdout, both sides", w[w.day >= pit.HOLDOUT_START])]:
        win = f"{(sub.r2 > 0).mean() * 100:.0f}%" if len(sub) else "-"
        rk = f"{sub.risk_pct.median():.2f}%" if len(sub) else "-"
        L.append(f"| {name} | {len(sub)} | {win} | {rk} | {summ(sub, 'r1')} | {summ(sub, 'r2')} | {summ(sub, 'r3')} |")
        if name.startswith("Before") and len(sub) > 1:
            pit.log_trial("three_candle", f"daily sp500 {name} r2", len(sub), sub.r2.mean(), pit.tstat(sub.r2), "R")
    Path("reports/three_candle.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
