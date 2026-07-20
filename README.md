# BTC Regime Breakout ATR Strategy V1

This repository preserves the **BTC Regime Breakout ATR Strategy** as **Baseline V1** in `btc_regime_breakout_atr_v1.pine`.

## Strategy Hypothesis

Bitcoin often exhibits persistent directional trends after confirmed upside breakouts. The strategy attempts to exploit that behavior by combining:

1. A long-term regime filter to avoid taking long trades when BTC is below its broader trend.
2. A Donchian-style breakout trigger to enter only after price exceeds a prior range high.
3. ATR-based risk controls so position sizing and exits adapt to volatility.

The baseline is intentionally simple and rules-based. Historical or backtested performance must not be treated as a guarantee of future profitability.

## Intended Market and Timeframe

- **Instrument:** Bitcoin, intended for `BINANCE:BTCUSDT` spot data in TradingView.
- **Timeframe:** 1D candles.
- **Strategy type:** Long-only trend-following breakout by default, with an optional symmetric short mode available in the script input.
- **Execution environment:** TradingView Strategy Tester first, then paper trading only if historical validation is acceptable.

## Default Parameters

| Parameter | Default |
| --- | ---: |
| Fast EMA length | 50 |
| Slow EMA length | 200 |
| Breakout lookback | 55 |
| Donchian exit lookback | 20 |
| ATR length | 14 |
| Initial stop ATR multiple | 3.0 |
| Trailing stop ATR multiple | 4.0 |
| Equity risk per trade | 1.0% |
| Maximum equity allocation | 100.0% |
| Enable symmetric short trades | false |

## Trading Rules

### Long Entries

A long position is opened when all of the following are true:

1. The close is above the slow EMA.
2. The fast EMA is above the slow EMA.
3. The close breaks above the prior breakout lookback high.
4. No position is currently open.

### Long Exits

A long position exits when any of the following occurs:

1. The ATR trailing stop is reached.
2. The close falls below the prior Donchian exit lookback low.
3. The close falls below the slow EMA.

### Risk Management

- Position quantity is volatility-adjusted using equity risk divided by ATR stop distance.
- Position quantity is capped by maximum equity allocation.
- Pyramiding is disabled.
- The script avoids look-ahead by using prior-bar breakout and exit levels.

## Backtesting Assumptions

The Pine strategy defines these baseline Strategy Tester assumptions:

- Initial capital: 100,000 USD.
- Commission: 0.10% per trade.
- Slippage: 2 ticks.
- Position sizing: calculated in-script from ATR risk and capped allocation.
- Orders are processed on bar close.

When validating in TradingView, use the longest reliable `BINANCE:BTCUSDT` 1D history available and compare against BTC buy-and-hold over the same period. Robustness testing should include higher fees, higher slippage, nearby parameter values, and separate in-sample/out-of-sample periods.

## Version History

### Baseline V1 — `btc_regime_breakout_atr_v1.pine`

- Preserves the current BTC Regime Breakout ATR Strategy Pine Script without modifying strategy logic.
- Implements EMA regime filtering, Donchian breakout/exit logic, ATR initial and trailing stops, volatility-adjusted sizing, and disabled pyramiding.
- Status: research baseline requiring TradingView validation and paper-trading forward testing before any live-capital consideration.
