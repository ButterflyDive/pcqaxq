# Tool Vulnerabilities And Trading Risks

This is a trading-system weakness review, not a software security audit.

## Main Issues Found

- **Overfitting risk:** The current defaults were refined after looking at BTCUSDT and gold. They may not generalize to other symbols, sessions, fee models, or market regimes.
- **Pivot/divergence delay:** The cipher-style indicator uses pivot divergence confirmation. Those marks are delayed by the right-side pivot bars and are plotted with an offset, so they can look earlier than they were actually knowable.
- **Daily level repainting:** Intraday high/low/mid levels update during the active day. They are useful context, but they are not finalized support/resistance until the day closes.
- **Too many correlated signals:** The cipher-style score includes many momentum indicators that often measure similar behavior. A high score may look more diversified than it really is.
- **VWAP session sensitivity:** Intraday VWAP resets by session/day. Crypto trades 24/7, while gold futures have exchange sessions and gaps. A VWAP signal can change meaning across venues.
- **Volume quality:** Crypto spot volume and futures volume are not directly comparable. Gold daily data from Yahoo uses futures volume, while fallback VWMA depends on whatever volume the feed supplies.
- **Execution realism:** Local tests assume next-bar-open fills, fixed commission, fixed slippage, no funding, no spread expansion, no partial fills, and no exchange minimum order size.
- **Small-account realism:** A $100 gold futures simulation is a percentage-return model, not a realistic GC contract account.
- **Short-side weakness:** Both the cipher strategy and the VWAP/momentum tests show short-side rules are less reliable. Defaulting to long-only is intentional.
- **All-score label crowding:** Optional all-candle DBSI labels can hit TradingView's label cap or crowd long histories. They are intended for short-window score audits, not normal full-history charting.
- **Risk calculator precision:** Position size and liquidation estimates do not know exchange-specific contract multipliers, maintenance-margin tiers, funding, spread expansion, or minimum order sizes.
- **Pine compile limitation:** Local checks can catch obvious text/script issues, but only TradingView's Pine Editor can fully validate Pine runtime behavior.

## Static Audit Result

Generated report: `backtest_output/tool_vulnerability_audit.md`.

Latest local audit status:

- Blocking failures: 0.
- Expected warnings: 47.
- Main warnings: controlled delayed-offset displays, pivot confirmation delay, daily level updates, VWAP session dependence, volume-feed quality, all-candle label-cap risk, risk-calculator estimation limits, full-equity strategy sizing, and the combined toolkit's limited plot-count headroom.
- Combined toolkit plot budget: 63 counted plots/alerts/fills, leaving 1 count below TradingView's 64-count limit.

## Mitigations Added

- Created `vwap_momentum_strategy.pine` as a simpler alternative with no pivots or divergence offsets.
- Added local `backtest_vwap_momentum.py` with separate full-period and 2025 scenario tests.
- Kept long-only as the default execution mode.
- Used explicit VWAP bias, trend EMA, momentum score, ATR stop, and optional ATR target rules.
- Added a minimum VWAP-slope filter and max signal-bar range filter to reduce chop entries and avoid chasing unusually wide candles.
- Added optional Pine backtest window inputs to reproduce fixed windows such as 2025-01-01 through 2026-01-01 inside TradingView.
- Added A-style Long/Short setup labels after the triangle/dot/diamond sequence.
- Added matching Long/Short setup labels to the combined toolkit and removed one non-public extra marker to preserve plot-count headroom.
- Added B-style money-flow peak/trough and blue-wave peak/trough warnings for exit and reversal context.
- Added DBSI top bearish-strength labels so high bearish pressure can print above candles while bullish strength prints below candles.
- Aligned the combined toolkit DBSI with the dedicated 36-check model: 28 positive checks and 8 reversal-risk checks, clamped to -5..28.
- Renamed and exposed the A-style manipulation Yellow X warning explicitly in the dedicated overlay and combined toolkit.
- Added combined-toolkit previous-day high/low reference lines with `line.new(..., force_overlay = true)` to improve SR context without increasing plot-count risk.
- Added SR state dashboards for VWAP zone, day-range location, and nearest support/resistance distance without adding plot-count pressure.
- Added the combined toolkit's `Use Heikin Ashi source` workflow so its oscillator and A-style symbols align with the dedicated B/A source behavior.
- Added optional combined-toolkit white/blue wave cross labels through `label.new`, avoiding new `plot()` or `alertcondition()` calls while preserving plot-count headroom.
- Added combined-toolkit dynamic `alert()` calls for B-style wave, VWAP, and Stoch RSI/RSI crosses. These use TradingView's `Any alert() function call` path and avoid new plot-count pressure from `alertcondition()`.
- Added a dedicated A-style bearish continuation diamond instead of overloading the weakening red diamond, and linked it into Short setup sequencing.
- Added combined-toolkit DBSI hot momentum labels plus dynamic alerts for top bearish strength and hot momentum without adding plot-count pressure.
- Tightened source consistency by using Heikin Ashi/standard `srcClose` for A ribbon-compression normalization, source highs/lows for combined DBSI labels, and a mintick body floor for DBSI wick-risk scoring.
- Made DBSI all-candle score labels priority-based and added the same optional mode to the combined toolkit using labels rather than plots.
- Tightened B-style green/red dots to require all B-algorithm confluence by default in both the dedicated oscillator and combined toolkit.
- Added an original TradingView risk calculator companion with safe/risky/dangerous/kamikaze bands, position sizing, margin estimate, fee estimate, and high-risk alerts.
- Added combined-toolkit Chart Red X and blue/white vs gray ribbon coloring to better match the dedicated A-style workflow.
- Tightened Red X sequencing so it follows recent red-diamond context with compressed bearish ribbon state instead of only recent red-dot state.
- Switched B-style money-flow waves to a default MFI-style blend while keeping pure MFI and CMF modes editable.
- Prioritized DBSI top-bearish labels over ordinary bear-reversal labels so high bearish strength remains visible without duplicate above-candle labels.
- Added optional purple-RSI divergence labels in B and combined dynamic RSI divergence alerts without consuming the combined toolkit's last plot-count slot.
- Added B and combined anchor-qualified trigger-wave labels/alerts for confirmed wave turns with money-flow/VWAP context; the combined version uses labels and dynamic `alert()` calls without consuming the final plot-count slot.
- Added configurable anchor-window and trigger-depth controls so trigger waves default to smaller follow-up waves after an extreme anchor instead of firing on every qualifying wave turn.
- Added a dedicated B money-flow polarity bar plus `MF+`/`MF-` zero-cross labels/alerts; the combined toolkit adds equivalent labels and dynamic alerts without consuming its last plot-count slot.
- Added RSI secondary trigger labels/alerts in B and combined dynamic RSI trigger alerts to expose RSI as a secondary/tertiary trigger without adding combined plot-count pressure.

## Latest $100 Scenario

Using the hardened VWAP/momentum defaults and percentage-return sizing:

| Market | Window | Mode | Modeled Result From $100 |
|---|---|---:|---:|
| BTCUSDT Binance 4H | 2025-01-01 to 2025-12-31 | Long only | $116.27 |
| BTCUSDT Binance 4H | 2025-01-01 to 2025-12-31 | Long/short | $103.64 |
| GC=F Yahoo daily | 2025-01-02 to 2025-12-31 | Long only | $100.00 |

The gold result is not a real $100 futures-account simulation; it is a percentage-return model and the default rules took no trades.


---

[📡 free trading signals — daily picks](https://194-242-56-10.sslip.io/m/gh)
