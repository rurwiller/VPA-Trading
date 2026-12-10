"""How to read big-spread oscillator candles (Willard 3.1) on TSLA.

A big spread = an oscillator candle whose wick-to-wick size is >= 2.5x the average of the previous 20
(the indicator's own Big Spread factor). It either agrees with the price candle (red osc candle + red
price candle) or disagrees with it (red osc candle + green price candle). For each case this
measures, on 3/5/9/15/30/60-minute candles, what TSLA did over the next 30 min, 1 hour and 2 hours, against the same kind of price candle
without a big oscillator move (so the numbers show what the oscillator adds, not just the candle).

  python scripts/osc_spread_study.py   -> results/osc_spread/{events.csv, stats.json, cases_<min>.json}
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from vpa_trading.willard_osc import osc_candles, willard_osc  # noqa: E402

SRC = Path("data/alpaca/TSLA-1m-rth.csv.gz")  # regular session 1m, 2025-10-01 on (warm-up before START)
OUT = Path("results/osc_spread")
START, END = "2025-12-10", "2026-12-11"
BIG = 2.5  # x average size of the previous 20 oscillator candles
TFS = [3, 5, 9, 15, 30, 60]  # minutes; bars start at 9:30 each session, like TradingView
# bars ahead for each horizon, rounded (9m: 3 / 7 / 13 bars); a 30-minute horizon is skipped on 1h candles
HORIZONS = {f"{m}min": {k: round(v / m) for k, v in {"30m": 30, "1h": 60, "2h": 120}.items() if v >= m} for m in TFS}


def bars(tf: str) -> pd.DataFrame:
    d = pd.read_csv(SRC, index_col=0, parse_dates=True)
    if tf != "1min":
        d = (d.groupby(d.index.date, group_keys=False)
             .apply(lambda g: g.resample(tf, origin="start_day", offset="30min")
                    .agg({"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"}))
             .dropna())
    d["osc"] = willard_osc(d)["osc"]
    d = d.join(osc_candles(d, d["osc"]))
    tr = pd.concat([d.high - d.low, (d.high - d.close.shift()).abs(), (d.low - d.close.shift()).abs()], axis=1).max(axis=1)
    d["atr"] = tr.rolling(14).mean()
    d["day"] = d.index.date
    return d


def label(d: pd.DataFrame, tf: str) -> pd.DataFrame:
    d = d.copy()
    d["dosc"] = d.osc.diff()
    d["prev_osc"] = d.osc.shift()
    d["candle"] = np.where(d.close > d.open, "green", np.where(d.close < d.open, "red", "doji"))
    big = d.o_avg_prev.gt(0) & (d.o_rng >= BIG * d.o_avg_prev)
    d["osc_move"] = np.where(big & (d.o_body < 0), "big drop", np.where(big & (d.o_body > 0), "big jump", "normal"))
    d["zone"] = pd.cut(d.o_close, [-1, 20, 80, 101], labels=["into low (<20)", "middle", "into high (>80)"])
    pos = d.groupby("day").cumcount()
    n_day = d.groupby("day").close.transform("size")
    for name, h in HORIZONS[tf].items():
        fut = d.groupby("day").close.shift(-h)  # same session only
        d[f"ret_{name}"] = (fut / d.close - 1) * 100
        d[f"r_{name}"] = (fut - d.close) / d.atr  # in ATRs of this timeframe
        d.loc[pos + h >= n_day, [f"ret_{name}", f"r_{name}"]] = np.nan
    # best / worst move in the next hour (for "did it go my way first?")
    h = HORIZONS[tf]["1h"]
    hi = pd.concat([d.groupby("day").high.shift(-k) for k in range(1, h + 1)], axis=1).max(axis=1)
    lo = pd.concat([d.groupby("day").low.shift(-k) for k in range(1, h + 1)], axis=1).min(axis=1)
    d["up_1h"], d["dn_1h"] = (hi / d.close - 1) * 100, (1 - lo / d.close) * 100
    return d.loc[START:END]


def summarise(g: pd.DataFrame, base: pd.DataFrame, sign: int) -> dict:
    """sign=-1: the pattern 'says down', so a hit is a lower price."""
    out = {"n": int(len(g))}
    for k in ["30m", "1h", "2h"]:
        if f"ret_{k}" not in g:
            continue
        x, b = g[f"ret_{k}"].dropna(), base[f"ret_{k}"].dropna()
        out[f"avg_{k}"] = round(float(x.mean()), 3) if len(x) else None
        out[f"hit_{k}"] = round(float((np.sign(x) == sign).mean() * 100), 1) if len(x) else None
        out[f"base_{k}"] = round(float(b.mean()), 3)
        out[f"base_hit_{k}"] = round(float((np.sign(b) == sign).mean() * 100), 1)
        if len(x) > 2 and len(b) > 2:  # Welch t of the difference from the baseline candle
            se = np.sqrt(x.var() / len(x) + b.var() / len(b))
            out[f"t_{k}"] = round(float((x.mean() - b.mean()) / se), 1)
    out["up_1h"] = round(float(g.up_1h.mean()), 2)
    out["dn_1h"] = round(float(g.dn_1h.mean()), 2)
    return out


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    stats, cases, events = {}, [], []
    for tf in HORIZONS:
        d = label(bars(tf), tf)
        normal = d[d.osc_move == "normal"]
        st = {}
        for move, sign in [("big drop", -1), ("big jump", 1)]:
            for candle in ["red", "green"]:
                g = d[(d.osc_move == move) & (d.candle == candle)]
                base = normal[normal.candle == candle]
                key = f"{move} | {candle} candle"
                st[key] = summarise(g, base, sign)
                st[key]["by_zone"] = {str(z): summarise(gz, base, sign) for z, gz in g.groupby("zone", observed=True)
                                      if len(gz) >= 15}
                # halves: does it hold up in both halves of the year?
                mid = pd.Timestamp("2026-06-10")
                st[key]["first_half"] = summarise(g[g.index < mid], base[base.index < mid], sign)
                st[key]["second_half"] = summarise(g[g.index >= mid], base[base.index >= mid], sign)
        st["_all_bars"] = {"n": int(len(d)), "big_share_pct": round(float((d.osc_move != "normal").mean() * 100), 1)}
        stats[tf] = st
        ev = d[d.osc_move != "normal"].assign(tf=tf)
        events.append(ev)
        # chart cases for the trainer: signals on this timeframe, the bars around them
        cases = []
        if True:
            ev = ev.dropna(subset=["ret_1h"])
            rng = np.random.default_rng(7)
            picks = []
            for (move, candle), g in ev.groupby(["osc_move", "candle"]):
                if candle == "doji":
                    continue
                picks += list(rng.choice(g.index, size=min(len(g), 12), replace=False))
            for t in sorted(pd.Timestamp(p) for p in picks):
                i = d.index.get_loc(t)
                w = d.iloc[max(0, i - 30): i + 1 + max(4, min(20, HORIZONS[tf]['2h']))]
                cases.append({
                    "t": t.strftime("%Y-%m-%d %H:%M"), "move": d.at[t, "osc_move"], "candle": d.at[t, "candle"],
                    "zone": str(d.at[t, "zone"]), "osc_from": round(float(d.at[t, "prev_osc"]), 1),
                    "osc_to": round(float(d.at[t, "osc"]), 1), "size_x": round(float(d.at[t, "o_rng"] / d.at[t, "o_avg_prev"]), 1), "ret_1h": round(float(d.at[t, "ret_1h"]), 2),
                    "ret_2h": None if "ret_2h" not in d or pd.isna(d.at[t, "ret_2h"]) else round(float(d.at[t, "ret_2h"]), 2),
                    "sig": int(min(i, 30)),
                    "bars": [[x.strftime("%m-%d %H:%M"), round(r.open, 2), round(r.high, 2), round(r.low, 2),
                              round(r.close, 2)] + [round(float(r[k]), 1) for k in ("o_open", "o_high", "o_low", "o_close")] for x, r in w.iterrows()],
                })
        (OUT / f"cases_{tf[:-3]}.json").write_text(json.dumps(cases))
    pd.concat(events).to_csv(OUT / "events.csv")
    (OUT / "stats.json").write_text(json.dumps(stats, indent=1))
    print(json.dumps({tf: {k: {kk: v.get(kk) for kk in ("n", "avg_1h", "base_1h", "t_1h", "hit_1h", "base_hit_1h")}
                           for k, v in s.items() if not k.startswith("_")} for tf, s in stats.items()}, indent=1))


if __name__ == "__main__":
    main()
