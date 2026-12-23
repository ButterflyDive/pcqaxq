# TradingView Validation Checklist

Use this checklist inside TradingView Pine Editor. Local static checks are not enough to prove Pine runtime behavior.

## Compile Checks

Paste each file into Pine Editor, save it, and add it to the chart without compile errors:

- `fusion_cipher_a_overlay.pine`
- `fusion_cipher_b_oscillator.pine`
- `fusion_cipher_sr_scalper.pine`
- `fusion_cipher_dbsi.pine`
- `fusion_cipher_risk_calculator.pine`
- `fusion_cipher_toolkit.pine`
- `fusion_cipher_strategy.pine`
- `vwap_momentum_strategy.pine`

Before importing, local checks should pass:

- `python pine_suite_qa.py`
- `python tool_vulnerability_audit.py`
- `python feature_coverage_audit.py`

## Visual Checks

### BTCUSDT 4H

- A overlay: 8-EMA ribbon visible, symbols render above/below candles, Heikin Ashi source toggle changes signal timing.
- A overlay: changing `Use Heikin Ashi source` changes ribbon compression/symbol timing consistently, including compressed-ribbon reversal markers.
- A overlay: Long/Short setup labels appear only after the intended triangle/dot/diamond sequence.
- A overlay: bullish continuation yellow diamonds and bearish continuation red diamonds appear as separate continuation concepts.
- A overlay and combined toolkit: Red X appears only after recent red-diamond context while the ribbon is compressed and bearish.
- A overlay: Manipulation Yellow X markers appear on high-volume upper-wick bearish candles and match the dedicated alert name.
- Combined toolkit: Chart Long Setup, Chart Short Setup, Chart Red X, and Chart Manipulation Yellow X labels align with the dedicated A overlay sequence while the script remains below the 64 plot-count limit.
- B oscillator: waves, white/blue wave cross alerts, money flow, VWAP oscillator, RSI, Stoch RSI crossing regular RSI, dots, money-flow peak/trough warnings, blue-wave peak/trough warnings, state dashboard, and divergence display modes render in a separate pane.
- B oscillator and combined toolkit: `Money flow model` defaults to `MFI Blend`; switching to `MFI` or `CMF` should visibly change green/red money-flow waves without breaking dot or dashboard state.
- B oscillator: `Show money flow polarity bar` renders a green/red bottom strip; enabling `Show money flow zero-cross labels` prints `MF+`/`MF-` labels and fires the dedicated B money-flow cross alerts.
- Combined toolkit: enabling `Show money flow zero-cross labels` prints `MF+`/`MF-` labels, updates the `MF CROSS` dashboard row, and fires through `Any alert() function call` without increasing plot count.
- B oscillator and combined toolkit: `Show RSI divergence labels` marks purple-RSI divergence; combined alerts should fire through `Any alert() function call`.
- B oscillator and combined toolkit: `Show RSI secondary trigger labels` prints `RSI+`/`RSI-` labels when smoothed RSI leaves overbought/oversold trigger zones with money-flow/VWAP context; combined alerts fire through `Any alert() function call`.
- B oscillator and combined toolkit: `Show trigger wave labels` prints `TW+`/`TW-` labels only on confirmed wave turns with money-flow/VWAP context; by default `Require anchor wave for triggers` requires a prior extreme anchor wave inside the `Trigger anchor window`. Combined alerts fire through `Any alert() function call`.
- B oscillator and combined toolkit: enabling `Show anchor wave labels` prints `A+`/`A-` on extreme blue-wave anchors and the dashboard `TRIGGER` row switches between anchor, trigger, and wait states.
- B oscillator and combined toolkit: `Require all B algorithms for dots` should reduce low-quality dots; disabling it should make dot printing more permissive without breaking deep-dot logic.
- Combined toolkit: enabling `Show white/blue wave cross labels` marks wave crosses in the oscillator pane without changing the counted plot total.
- Combined toolkit: creating an alert from `Any alert() function call` fires on white/blue wave crosses, money-flow zero crosses, RSI secondary triggers, trigger waves, yellow VWAP crosses, and Stoch RSI/RSI crosses when `Enable dynamic alert() calls` is on.
- B oscillator and combined toolkit: toggling `Use Heikin Ashi source` visibly changes oscillator/symbol timing without breaking dots, VWAP state, or divergence modes.
- DBSI: score pane stays within -5..28, bottom bullish labels and top bearish-strength labels appear only at transitions unless all-labels mode is enabled.
- DBSI: enabling `Show all candle scores` prints one primary score label per confirmed bar without duplicate bull/bear labels on the same candle; disable it again on long histories if labels crowd the chart.
- DBSI and combined toolkit: when bearish reversal and top bearish strength happen together, the top bearish-strength label should take priority above the candle.
- DBSI: toggling `Use Heikin Ashi source` changes score timing while keeping scores clamped inside -5..28.
- Combined toolkit: DBSI score stays clamped inside -5..28; top bearish-strength labels appear above candles, hot momentum labels appear below candles, and dynamic DBSI alerts fire when enabled.
- Combined toolkit: DBSI labels use the same HA/standard source high/low placement as the selected source mode.
- Combined toolkit: enabling `Show all DBSI candle scores` prints source-consistent score labels without changing the counted plot total.
- Risk calculator: table renders on the chart, `Risk per trade %` changes the risk band color, invalid stops trigger the invalid state, and dangerous/kamikaze plans trigger the high-risk alert condition.
- Strategy: Strategy Tester opens and long-only default produces trades.
- VWAP strategy: enabling `Use backtest window` with 2025-01-01 to 2026-01-01 constrains trades to that scenario window.

### BTCUSDT 1H

- Set B preset to `Crypto 1H`; dots and wave turns should become more responsive than `Manual`.
- Set DBSI preset to `Crypto 1H`; thresholds should tighten.
- SR: daily VWAP resets cleanly at the day boundary.
- SR: `Show SR state dashboard` displays `SR DAY`, `VWAP ZONE`, `DAY RANGE`, nearest support distance, and nearest resistance distance without adding plot count.
- Combined toolkit: previous-day high/low reference lines refresh at the new day boundary and appear on the price chart.
- Combined toolkit: dashboard rows `SR RANGE` and `SR LEVEL` update with daily range position and nearest support/resistance distance.

### GOLD / GC Futures Daily

- DBSI `Gold Daily` preset should produce fewer reversal labels than crypto presets.
- B `Gold Daily` preset should smooth waves and money flow.
- SR daily/VWMA fallback should still display usable levels even outside intraday VWAP behavior.

### Intraday Scalping 15M/5M

- SR `Crypto 15M` or `Scalp 5M` preset should show support/resistance dots and VWAP retests without overcrowding the chart.
- B `Scalp 15M` preset should use faster waves and shallower overbought/oversold levels.

## Non-Repainting Divergence Check

For `fusion_cipher_b_oscillator.pine` and `fusion_cipher_toolkit.pine`:

- `Confirmed`: divergence label appears on the confirmation bar.
- `Delayed Offset`: divergence label is shifted back to the pivot bar and should be treated as historical context only.
- `Hidden`: divergence marks are not displayed, while alerts can still be configured separately.
- RSI divergence labels follow the same confirmed vs delayed-offset display rule when `Show RSI divergence labels` is enabled.

## Pass Criteria

- All scripts compile.
- No script exceeds TradingView plot/label limits during normal use.
- Risk calculator values match the exchange order ticket before live use.
- Labels do not crowd the default view unreasonably.
- Presets change behavior visibly and coherently.
- Strategy Tester can run the two strategy scripts.
- Any remaining differences from Market Cipher are documented as intentional original formulas or proprietary parity limits.


---

📡 free trading signals — daily picks → [https://194-242-56-10.sslip.io/m/gh](https://194-242-56-10.sslip.io/m/gh)
