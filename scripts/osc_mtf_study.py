"""Multi-timeframe read of the Willard 3.1 oscillator on TSLA: at one moment, look at 3/5/9/15/30/60-minute
charts (OSC level, OSC candle direction, volume) and ask whether it was worth getting in.

Every 15-minute mark from 9:45 to 15:00 is a decision point T. Each timeframe contributes its last CLOSED
candle at T (nothing from the future; the higher timeframes can be up to one candle old). The outcome is
TSLA's move from T to T+1h, from 1-minute closes.

  python scripts/osc_mtf_study.py -> results/osc_mtf/{points.csv, stats.json, cases.json}
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from osc_spread_study import SRC, START, END, bars  # noqa: E402

OUT = Path("results/osc_mtf")
TFS = [3, 5, 9, 15, 30, 60]
MOVE = 0.25  # % move in the next hour that counts as up / down (else chop)
BACK = 40    # closed candles shown before T in the trainer


def per_tf(m: int) -> pd.DataFrame:
    d = bars(f"{m}min")
    d["rv"] = d.volume / d.volume.rolling(20).mean()
    d["end"] = d.index + pd.Timedelta(minutes=m)
    d["end"] = d["end"].where(d["end"].dt.time <= pd.Timestamp("16:00").time(),
                              d["end"].dt.normalize() + pd.Timedelta(hours=16))
    return d


def zone(x: float) -> str:
    return "low" if x < 20 else "high" if x > 80 else "mid"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    one = pd.read_csv(SRC, index_col=0, parse_dates=True)
    px = one.close.copy()
    px.index = px.index + pd.Timedelta(minutes=1)  # price at the END of each 1m bar
    tf = {m: per_tf(m) for m in TFS}

    # decision points: every 15-minute mark 9:45-15:00 (so the next hour stays inside the session)
    T = pd.DatetimeIndex([t for t in px.index if t.minute % 15 == 0 and
                          pd.Timestamp("09:45").time() <= t.time() <= pd.Timestamp("15:00").time()])
    T = T[(T >= START) & (T < END)]
    p = pd.DataFrame(index=T)
    p["price"] = px.reindex(T).values
    p["ret_1h"] = (px.reindex(T + pd.Timedelta(hours=1)).values / p.price - 1) * 100
    p["ret_2h"] = (px.reindex(T + pd.Timedelta(hours=2)).values / p.price - 1) * 100
    for m, d in tf.items():
        last = d.reset_index().rename(columns={d.index.name or "index": "start"})
        last = last[["start", "end", "osc", "o_body", "o_rng", "o_avg_prev", "rv", "close", "open"]].sort_values("end")
        j = pd.merge_asof(pd.DataFrame({"T": T}), last, left_on="T", right_on="end", direction="backward")
        j = j.set_index("T")
        j = j[j["end"].dt.date == j.index.date]  # last closed candle must be from today
        p[f"osc{m}"] = j.osc
        p[f"up{m}"] = np.sign(j.o_body)
        p[f"big{m}"] = (j.o_rng >= 2.5 * j.o_avg_prev).astype(float).where(j.o_avg_prev > 0)
        p[f"rv{m}"] = j.rv
        p[f"start{m}"] = j.start
    p = p.dropna(subset=[f"osc{m}" for m in TFS] + ["ret_1h"])
    oscs = p[[f"osc{m}" for m in TFS]]
    p["n_low"] = (oscs < 20).sum(axis=1)
    p["n_high"] = (oscs > 80).sum(axis=1)
    p["n_up"] = (p[[f"up{m}" for m in TFS]] > 0).sum(axis=1)
    p["vol15"] = pd.cut(p.rv15, [0, 0.75, 1.25, 99], labels=["low", "avg", "high"]).astype(str)
    p["stretch"] = np.where(p.n_low >= 4, "4+ timeframes below 20",
                            np.where(p.n_high >= 4, "4+ timeframes above 80", "mixed"))
    p.to_csv(OUT / "points.csv")

    def s(g: pd.DataFrame) -> dict:
        r = g.ret_1h
        return {"n": int(len(g)), "avg_1h": round(float(r.mean()), 3), "up": round(float((r > MOVE).mean() * 100), 1),
                "dn": round(float((r < -MOVE).mean() * 100), 1), "avg_2h": round(float(g.ret_2h.mean()), 3),
                "t": round(float(r.mean() / (r.std() / np.sqrt(len(r)))), 1) if len(r) > 2 else None}

    mid = pd.Timestamp("2026-06-10")
    stats = {"all": s(p), "by_n_up": {}, "by_stretch": {}, "by_stretch_vol": {}, "by_stretch_n_up": {}}
    for k, g in p.groupby("n_up"):
        stats["by_n_up"][int(k)] = s(g) | {"h1": s(g[g.index < mid])["avg_1h"], "h2": s(g[g.index >= mid])["avg_1h"]}
    for k, g in p.groupby("stretch"):
        stats["by_stretch"][k] = s(g) | {"h1": s(g[g.index < mid])["avg_1h"], "h2": s(g[g.index >= mid])["avg_1h"]}
    for (k, v), g in p.groupby(["stretch", "vol15"]):
        if v != "nan" and len(g) >= 10:
            stats["by_stretch_vol"][f"{k} | {v} volume"] = s(g)
    p["turn"] = np.select([p.n_up >= 5, p.n_up <= 1], ["5-6 OSC candles green", "0-1 green (5-6 red)"], "mixed colours")
    for (k, v), g in p.groupby(["stretch", "turn"]):
        if len(g) >= 10:
            stats["by_stretch_n_up"][f"{k} | {v}"] = s(g)
    (OUT / "stats.json").write_text(json.dumps(stats, indent=1))

    # trainer cases: a spread of situations, 12 of each kind
    rng = np.random.default_rng(11)
    kinds = {"stretched low": p.n_low >= 4, "stretched high": p.n_high >= 4,
             "OSC candles mostly green": (p.n_up >= 5) & (p.n_low < 4) & (p.n_high < 4),
             "OSC candles mostly red": (p.n_up <= 1) & (p.n_low < 4) & (p.n_high < 4),
             "mixed": (p.n_up.between(2, 4)) & (p.n_low < 4) & (p.n_high < 4)}
    cases = []
    for kind, mask in kinds.items():
        for t in sorted(rng.choice(p.index[mask], size=min(int(mask.sum()), 12), replace=False)):
            t = pd.Timestamp(t)
            c = {"t": t.strftime("%Y-%m-%d %H:%M"), "kind": kind, "price": round(float(p.at[t, "price"]), 2),
                 "ret_1h": round(float(p.at[t, "ret_1h"]), 2),
                 "ret_2h": None if pd.isna(p.at[t, "ret_2h"]) else round(float(p.at[t, "ret_2h"]), 2),
                 "stretch": p.at[t, "stretch"], "n_up": int(p.at[t, "n_up"]), "tf": {}}
            for m, d in tf.items():
                i = d.index.get_loc(p.at[t, f"start{m}"])
                fut = d.iloc[i + 1:][lambda x: x.end <= t + pd.Timedelta(hours=1)]
                fut = fut[fut.day == t.date()].iloc[:20]
                w = pd.concat([d.iloc[max(0, i - BACK + 1): i + 1], fut])
                c["tf"][m] = {"sig": int(min(i, BACK - 1)), "rv": round(float(d.rv.iloc[i]), 2),
                              "bars": [[x.strftime("%m-%d %H:%M"), round(r.open, 2), round(r.high, 2), round(r.low, 2),
                                        round(r.close, 2), int(r.volume), round(float(r.rv), 2)]
                                       + [round(float(r[k]), 1) for k in ("o_open", "o_high", "o_low", "o_close")]
                                       for x, r in w.iterrows()]}
            cases.append(c)
    cases.sort(key=lambda c: c["t"])
    (OUT / "cases.json").write_text(json.dumps(cases, separators=(",", ":")))
    print(json.dumps(stats, indent=1))
    print(len(p), "decision points,", len(cases), "cases")


if __name__ == "__main__":
    main()
