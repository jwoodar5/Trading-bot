# BTC Regime Breakout ATR Strategy Research Log

## Scope and caveats

This repository contains a Pine Script v6 strategy intended for TradingView research and paper-trading evaluation, not live trading. Backtests are hypothesis tests, not guarantees. The companion Python backtest is an approximate independent research harness; TradingView Strategy Tester should be treated as the execution reference for the Pine implementation.

## External research basis

- TradingView documents Pine Script v6 as the current Pine language version and provides a v6 reference manual, so the strategy is written as `//@version=6`.
- Binance documents public spot kline/candlestick data for `/api/v3/klines`, where klines are identified by open time; BTCUSDT spot daily klines are a practical, liquid Bitcoin research dataset.
- Published cryptocurrency momentum literature reports momentum/trend-following effects in crypto markets, but also indicates regime dependence and potential deterioration when market structure changes. This supports testing a simple time-series trend/breakout hypothesis rather than assuming persistence.

## Instrument, venue, and timeframe

- Instrument: `BINANCE:BTCUSDT` spot Bitcoin/Tether.
- Timeframe: 1 day.
- Style: long-only trend following with breakout confirmation and volatility-adjusted risk.
- Rationale: BTC has a positive long-run drift but severe drawdowns. A long-only daily system attempts to participate in persistent upside trends while moving to cash during bearish regimes. Daily bars reduce microstructure noise and trading frequency relative to intraday systems.

## Strategy hypothesis

Bitcoin often trends after sustained upside breakouts because reflexive flows, leverage cycles, media attention, and slow-moving allocation decisions can create persistence. The strategy therefore enters only when price is above a long-term trend filter and confirms strength by closing above a prior Donchian high. Risk is controlled with ATR-based initial and trailing stops plus a Donchian/regime exit.

Expected strengths:

- Strong bull trends and post-consolidation breakouts.
- High-volatility upside expansions where trailing stops can let winners run.

Expected weaknesses:

- Sideways/choppy markets that repeatedly break out and reverse.
- Fast V-shaped reversals after stop-outs.
- Persistent bear markets if shorts are disabled.
- Exchange outages, gaps, spreads, and slippage worse than modeled.

## Objective rules

Entry rules:

1. Fast EMA is above slow EMA.
2. Close is above slow EMA.
3. Close breaks above the prior `breakoutLen` high.
4. No existing position is open.

Exit rules:

1. ATR trailing stop is hit; or
2. Close falls below the prior `exitLen` low; or
3. Close falls below the slow EMA.

Risk rules:

- Position size is based on a configurable percent of equity divided by ATR stop distance.
- Position size is capped by a maximum equity allocation.
- Default commission is 0.10% and default slippage is two ticks in Pine; the Python harness uses 0.10% commission and 2 bps slippage.
- Pyramiding is disabled.

## Strategy version log

### v1: BTC Regime Breakout ATR Strategy

Hypothesis: a long-only 200-day regime filter plus 55-day breakout captures BTC upside momentum while ATR exits reduce crash exposure.

Parameters:

- Fast EMA: 50
- Slow EMA: 200
- Breakout lookback: 55
- Donchian exit lookback: 20
- ATR length: 14
- Initial stop: 3 ATR
- Trailing stop: 4 ATR
- Risk per trade: 1% equity
- Maximum allocation: 100% equity

## Backtesting plan for TradingView

1. Open TradingView chart `BINANCE:BTCUSDT` on the 1D timeframe.
2. Paste `strategies/btc_regime_breakout_strategy.pine` into Pine Editor.
3. Add to chart and confirm it compiles as a strategy.
4. In Strategy Tester, use the longest available Binance BTCUSDT history.
5. Record net profit, annualized return, profit factor, win rate, max drawdown, average trade, average win/loss, payoff ratio, total trade count, consecutive losses, and exposure.
6. Compare against buy-and-hold over the identical date range.
7. Repeat with less favorable costs, e.g. 0.20% commission and higher slippage.
8. Split data into in-sample and out-of-sample periods using TradingView date filters. Suggested development period: 2017-08-17 through 2022-12-31. Suggested validation period: 2023-01-01 through the present.

## Optimization protocol

Only test broad, economically sensible ranges:

- Slow EMA: 150, 200, 250
- Breakout lookback: 40, 55, 70
- Exit lookback: 15, 20, 30
- Initial stop ATR: 2.5, 3.0, 3.5
- Trailing stop ATR: 3.0, 4.0, 5.0

Retain a change only if it improves robustness across multiple regimes and does not merely maximize one historical metric. Do not optimize repeatedly on the out-of-sample period.

## Current recommendation

Classification: Revise.

Reason: the strategy has a coherent, testable hypothesis and complete Pine implementation, but it cannot be classified as a forward-test candidate until TradingView Strategy Tester results, in-sample/out-of-sample validation, and robustness checks are recorded from the target chart environment.
