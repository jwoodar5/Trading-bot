#!/usr/bin/env python3
"""Research backtest for BTCUSDT daily regime breakout strategy.

Downloads Binance public daily klines and evaluates a close-to-close approximation
of the companion TradingView Pine strategy. This is for research only; TradingView
Strategy Tester remains the authoritative implementation check for Pine orders.
"""
from __future__ import annotations

import csv
import math
import sys
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timezone

API = "https://api.binance.com/api/v3/klines"
SYMBOL = "BTCUSDT"
INTERVAL = "1d"
START = "2017-08-17"
END = "2026-07-20"
INITIAL_CAPITAL = 100_000.0
COMMISSION = 0.001
SLIPPAGE_BPS = 2.0


def ms(date: str) -> int:
    return int(datetime.fromisoformat(date).replace(tzinfo=timezone.utc).timestamp() * 1000)


def fetch_klines() -> list[dict[str, float]]:
    start = ms(START)
    end = ms(END)
    rows = []
    while start < end:
        url = f"{API}?symbol={SYMBOL}&interval={INTERVAL}&limit=1000&startTime={start}&endTime={end}"
        with urllib.request.urlopen(url, timeout=30) as response:
            batch = response.read()
        data = __import__("json").loads(batch)
        if not data:
            break
        for r in data:
            rows.append({
                "time": r[0], "open": float(r[1]), "high": float(r[2]),
                "low": float(r[3]), "close": float(r[4]), "volume": float(r[5]),
            })
        start = data[-1][0] + 24 * 60 * 60 * 1000
    return rows


def ema(values: list[float], length: int) -> list[float]:
    out, alpha, prev = [], 2 / (length + 1), None
    for v in values:
        prev = v if prev is None else alpha * v + (1 - alpha) * prev
        out.append(prev)
    return out


def atr(rows: list[dict[str, float]], length: int) -> list[float]:
    trs = []
    for i, r in enumerate(rows):
        prev_close = rows[i - 1]["close"] if i else r["close"]
        trs.append(max(r["high"] - r["low"], abs(r["high"] - prev_close), abs(r["low"] - prev_close)))
    return ema(trs, length)


@dataclass
class Trade:
    side: str
    entry_time: int
    exit_time: int
    entry: float
    exit: float
    qty: float
    pnl: float


def run(params: tuple[int, int, int, int, float, float, float]) -> dict[str, float]:
    fast_len, slow_len, breakout_len, exit_len, stop_mult, trail_mult, risk_pct = params
    rows = fetch_klines()
    closes = [r["close"] for r in rows]
    fast, slow, avol = ema(closes, fast_len), ema(closes, slow_len), atr(rows, 14)
    equity = INITIAL_CAPITAL
    pos_qty = entry = trail = 0.0
    trades: list[Trade] = []
    equity_curve = []
    peak = INITIAL_CAPITAL
    max_dd = 0.0
    exposure = 0
    for i, r in enumerate(rows):
        close = r["close"]
        if i < max(slow_len, breakout_len, exit_len) + 1:
            equity_curve.append(equity)
            continue
        if pos_qty > 0:
            exposure += 1
            candidate = close - avol[i] * trail_mult
            initial = entry - avol[i] * stop_mult
            trail = max(trail, candidate, initial)
            prior_exit = min(x["low"] for x in rows[i-exit_len:i])
            if close <= trail or close < prior_exit or close < slow[i]:
                fill = close * (1 - SLIPPAGE_BPS / 10000)
                gross = (fill - entry) * pos_qty
                fee = (fill * pos_qty + entry * pos_qty) * COMMISSION
                pnl = gross - fee
                equity += pnl
                trades.append(Trade("long", rows[i]["time"], rows[i]["time"], entry, fill, pos_qty, pnl))
                pos_qty = entry = trail = 0.0
        if pos_qty == 0:
            prior_high = max(x["high"] for x in rows[i-breakout_len:i])
            bull = close > slow[i] and fast[i] > slow[i]
            if bull and close > prior_high:
                fill = close * (1 + SLIPPAGE_BPS / 10000)
                stop_dist = avol[i] * stop_mult
                qty = min(equity * risk_pct / 100 / stop_dist, equity / fill) if stop_dist > 0 else 0
                if qty > 0:
                    entry = fill
                    pos_qty = qty
                    trail = entry - stop_dist
        mtm = equity + (close - entry) * pos_qty if pos_qty else equity
        peak = max(peak, mtm)
        max_dd = min(max_dd, (mtm / peak - 1) * 100)
        equity_curve.append(mtm)
    wins = [t.pnl for t in trades if t.pnl > 0]
    losses = [t.pnl for t in trades if t.pnl <= 0]
    years = (rows[-1]["time"] - rows[0]["time"]) / (365.25 * 24 * 60 * 60 * 1000)
    net = equity - INITIAL_CAPITAL
    bh = INITIAL_CAPITAL * rows[-1]["close"] / rows[0]["close"] - INITIAL_CAPITAL
    return {
        "trades": len(trades), "net_profit_pct": net / INITIAL_CAPITAL * 100,
        "cagr_pct": ((equity / INITIAL_CAPITAL) ** (1 / years) - 1) * 100,
        "profit_factor": sum(wins) / abs(sum(losses)) if losses else math.inf,
        "win_rate_pct": len(wins) / len(trades) * 100 if trades else 0,
        "max_drawdown_pct": max_dd, "avg_trade": net / len(trades) if trades else 0,
        "avg_win": sum(wins) / len(wins) if wins else 0,
        "avg_loss": sum(losses) / len(losses) if losses else 0,
        "payoff_ratio": (sum(wins) / len(wins)) / abs(sum(losses) / len(losses)) if wins and losses else 0,
        "exposure_pct": exposure / len(rows) * 100, "buy_hold_net_pct": bh / INITIAL_CAPITAL * 100,
    }


if __name__ == "__main__":
    baseline = (50, 200, 55, 20, 3.0, 4.0, 1.0)
    results = run(baseline)
    writer = csv.DictWriter(sys.stdout, fieldnames=results.keys())
    writer.writeheader()
    writer.writerow({k: round(v, 4) if isinstance(v, float) else v for k, v in results.items()})
