> 📈 **free trading signals — daily picks** — [subscribe here](https://194-242-56-10.sslip.io/m/gh)

# Fusion Cipher Toolkit

`fusion_cipher_toolkit.pine` is an original TradingView Pine Script v6 indicator based on publicly available descriptions of cipher-style trading suites. It is not affiliated with Market Cipher and does not copy proprietary formulas, private source code, names, or artwork.

## Research Summary

Public Market Cipher pages describe a four-part suite:

- A: an 8-EMA ribbon with symbolic trend guidance.
- B: an oscillator stack using wave momentum, VWAP, money flow, RSI, Stochastic RSI, dots, and divergences.
- SR: intraday support/resistance, daily high/low/mid, and VWAP for scalping.
- DBSI: a candle-by-candle momentum scoring system with positive scores for bullish conditions and negative scores for bearish reversal risk.

The public home page also describes a risk calculator trading tool for position sizing and risk management, so this suite includes an original risk calculator companion.

TradingView's Pine v6 docs support this as a one-pane indicator by using `force_overlay` for price-chart plots while keeping oscillator plots in the script pane.

References:

- Market Cipher A public feature page: https://marketcipher.trade/market-cipher-a/
- Market Cipher B public feature page: https://marketcipher.trade/market-cipher-b/
- Market Cipher SR public feature page: https://marketcipher.trade/market-cipher-sr/
- Market Cipher DBSI public feature page: https://marketcipher.trade/market-cipher-dbsi/
- Market Cipher public home page / risk calculator description: https://marketcipher.trade/
- TradingView Pine Script v6 manual: https://www.tradingview.com/pine-script-docs/
- TradingView plot limits: https://www.tradingview.com/pine-script-docs/writing/limitations/

## Included Modules

- Dedicated A-style overlay in `fusion_cipher_a_overlay.pine`.
- Dedicated B-style oscillator in `fusion_cipher_b_oscillator.pine`.
- Dedicated SR-style scalper in `fusion_cipher_sr_scalper.pine`.
- Dedicated DBSI-style score in `fusion_cipher_dbsi.pine`.
- Risk calculator companion in `fusion_cipher_risk_calculator.pine`.
- Heikin Ashi or standard source workflow for A-style symbols, the B oscillator, DBSI, and the combined toolkit's oscillator/A-style/DBSI logic.
- Wave momentum oscillator with lead/signal waves.
- White/blue wave cross alerts on the dedicated B oscillator.
- Anchor-qualified trigger-wave labels and alerts when a smaller follow-up wave confirms with money-flow/VWAP context.
- Optional white/blue wave cross labels in the combined toolkit without consuming plot-count headroom.
- Dynamic `alert()` calls in the combined toolkit for white/blue wave crosses, anchor-qualified trigger waves, yellow VWAP crosses, Stoch RSI/RSI crosses, and RSI divergence without adding plot counts.
- Money flow area using an editable Candle Flow / MFI Blend / MFI / CMF model, defaulting to the candle-body Candle Flow model for closer B-style green/red money-flow behavior, with MFI Blend / MFI / CMF still selectable.
- Dedicated B money-flow polarity bar plus optional `MF+`/`MF-` zero-cross labels and alerts.
- Diagonal divergence connecting lines that join the two oscillator pivots on the dedicated B oscillator and the combined toolkit; the line is the primary divergence visual and does not consume plot-count headroom.
- Optional non-repainting higher-timeframe wave confirmation on the dedicated B oscillator that gates green/red dots on the higher-timeframe white/blue wave relationship and adds an `HTF` dashboard row.
- VWAP oscillator normalized by ATR.
- Smoothed RSI and Stochastic RSI overlays, including optional purple-RSI divergence labels plus RSI secondary trigger labels.
- Bull, bear, deep bull, and deep bear dots with default strict B-algorithm confluence.
- Money-flow peak/trough, blue-wave anchor/peak/trough, and trigger-wave warnings for exit/reversal/entry context.
- VWAP/MFI-bar/wave state dashboard that keeps the yellow VWAP cross state visible until the next opposite cross.
- Stoch RSI state based on crossing the regular RSI, matching the public B workflow's green/red cross behavior.
- Pivot-based bullish and bearish oscillator divergence.
- 8-EMA ribbon plotted on the price chart.
- Chart symbols for reversal warnings, continuation, and manipulation-style Yellow X / liquidity warnings.
- Long/Short setup labels derived from the A-style triangle/dot/diamond sequence.
- Combined toolkit Long/Short setup labels, Chart Red X, and Manipulation Yellow X aligned with the dedicated A overlay while staying under TradingView's plot limit.
- Session/chart VWAP, daily high/low/mid, previous-day reference lines in the combined toolkit, and pivot support/resistance.
- SR environment dashboards for long/short day bias, VWAP zone, daily range position, and nearest support/resistance distance.
- Editable 28-point dual-band score with bottom bullish labels, top bearish-strength labels, chart labels, and alerts.
- Combined toolkit DBSI now uses the same 28 positive + 8 reversal-risk model as the dedicated DBSI script, with optional all-candle score labels, hot-score labels, and top-bearish dynamic alerts.
- Table-based risk calculator with safe/risky/dangerous/kamikaze bands, entry/stop sizing, leverage margin estimate, fee estimate, target R multiple, and high-risk alerts.

## A-Style Overlay

`fusion_cipher_a_overlay.pine` is a dedicated overlay that more closely matches the public Market Cipher A workflow:

- 8-EMA ribbon.
- Heikin Ashi source option, enabled by default.
- Bullish/bearish blue triangles for possible trend reversal warnings.
- Green/red dots for short confirmation sequences.
- Long/Short setup labels following the public A-style sequence logic.
- Yellow diamonds for bullish continuation.
- Red diamonds for weakening trend warnings.
- Bearish continuation diamonds for confirmed bearish continuation after the bearish triangle/dot sequence.
- Red X sequencing that follows a recent red diamond context with a compressed bearish ribbon, plus explicit Manipulation Yellow X style warning markers.
- Symbol-specific alert conditions.

This is separate from the combined toolkit so the A-style chart symbols can evolve without hitting the combined indicator's plot-count limits.

## Fidelity Audit

See `FUSION_CIPHER_FIDELITY_AUDIT.md` for the current module-by-module gap list. The suite now has dedicated A, B, SR, and DBSI-style scripts. Current public-feature coverage is roughly 90%+, but exact formula parity is not claimed because the source formulas are proprietary and TradingView compile/visual verification is still required.

## Dedicated Suite Files

- `fusion_cipher_a_overlay.pine`: EMA ribbon and chart-symbol guidance.
- `fusion_cipher_b_oscillator.pine`: wave/VWAP/money-flow/MFI-bar/RSI/Stoch RSI oscillator with dots, RSI secondary triggers, trigger waves, divergence connecting lines, and optional non-repainting higher-timeframe wave confirmation.
- `fusion_cipher_sr_scalper.pine`: intraday VWAP, daily levels, support/resistance dots, SR state dashboard, and scalping context.
- `fusion_cipher_dbsi.pine`: -5..28 candle score using a transparent 36-check momentum model.
- `fusion_cipher_risk_calculator.pine`: table-based position sizing and risk-band calculator.
- `fusion_cipher_toolkit.pine`: combined multi-module dashboard.
- `fusion_cipher_strategy.pine`: backtestable confluence strategy.
- `vwap_momentum_strategy.pine`: simpler VWAP/momentum strategy for cleaner testing.
- `pine_suite_qa.py`: local static QA scanner for required suite features, plot-count risk, and known Pine text traps.
- `tool_vulnerability_audit.py`: static vulnerability scanner for repaint appearance, pivot delay, execution assumptions, VWAP/session risk, and TradingView plot-limit headroom.
- `feature_coverage_audit.py`: requirement-by-requirement public-feature marker coverage audit.
- `backtest_b_signals.py`: isolated per-signal forward-return quality test for the B oscillator's green/red dots and dots-with-divergence versus a random baseline.
- `generate_suite_manifest.py`: artifact inventory and checksum generator.
- `TRADINGVIEW_VALIDATION_CHECKLIST.md`: manual Pine Editor compile and visual QA checklist.

Preset and repaint-safety updates:

- B, SR, and DBSI now include workflow presets for crypto, gold, and scalping contexts.
- B and the combined toolkit include a `Use Heikin Ashi source` option, enabled by default for smoother oscillator/A-style signal behavior.
- B and the combined toolkit now default dots to strict all-B-algorithm confluence, while keeping the looser minimum-confluence setting editable.
- B and the combined toolkit now default the money-flow waves to the candle-body Candle Flow model, with MFI Blend, pure MFI, and CMF modes still available for tuning. Candle Flow uses `sma((close-open)/(high-low) * 150, length)`, scaled to sit inside the same centered +/-100 band as the other models.
- B and the combined toolkit now draw diagonal divergence connecting lines between the two oscillator pivots (green/red for wave divergence, purple for RSI divergence). Lines are drawn on confirmed bars only, respect the `Hidden` divergence mode, and do not add to the plot count.
- The dedicated B oscillator adds an optional `Higher Timeframe` group with `Require higher-timeframe wave agreement` and a `Higher timeframe` input (default 240). It uses a non-repainting `request.security` idiom (`lookahead_off`, confirmed-bar shift on realtime) so the higher-timeframe gate does not repaint.
- DBSI includes `Use Heikin Ashi source`, while the combined toolkit reuses the same HA/standard source toggle for its score inputs.
- A ribbon compression and combined DBSI label placement now use the selected HA/standard source consistently.
- DBSI all-candle score labels are optional and priority-based so top-bearish scores remain visible without duplicate above-candle labels.
- The combined toolkit includes optional `Show white/blue wave cross labels` markers using labels rather than plots. Divergence pivot X marks were also moved from plots to confirmed-bar labels, which recovered plot-count headroom so the toolkit now sits at 59 counted plots/alerts/fills.
- The combined toolkit also uses dynamic `alert()` calls for B-style wave crosses, money-flow zero crosses, RSI secondary triggers, anchor-qualified trigger waves, VWAP, Stoch RSI/RSI crosses, and RSI divergence. TradingView exposes these through `Any alert() function call`, and they do not add plot counts.
- B and the combined toolkit now default trigger waves to require a prior extreme anchor wave inside the configured `Trigger anchor window`; disabling `Require anchor wave for triggers` restores looser wave-turn behavior.
- B and the combined toolkit default divergence display to **Confirmed**, so divergence marks appear when they are actually confirmed instead of being shifted backward. The old historical-offset view is still available as **Delayed Offset**.
- SR pivot dots now also default to confirmed/non-shifted display, with delayed-offset mode available for historical context.

Local suite QA:

```powershell
python pine_suite_qa.py
```

Latest report: `backtest_output/pine_suite_qa_report.md`.

Vulnerability audit:

```powershell
python tool_vulnerability_audit.py
```

Latest report: `backtest_output/tool_vulnerability_audit.md`. Current blocking status is pass: 0 blocking failures, 45 expected warnings covering pivot confirmation delay, delayed-offset historical display, VWAP session sensitivity, feed volume quality, daily level updates, all-candle label-cap risk, risk-calculator estimation limits, full-equity strategy sizing, and the combined toolkit's remaining plot-count headroom. The combined toolkit is currently at 59 counted plots/alerts/fills, leaving 5 counts of headroom below TradingView's 64-count limit. The combined previous-day high/low references and the divergence connecting lines use `line.new(...)` so they do not consume additional plot counts.

Feature coverage audit:

```powershell
python feature_coverage_audit.py
```

Latest coverage report: `backtest_output/feature_coverage_audit.md`.

Current coverage: 57/57 local public-feature requirements.

Suite manifest:

```powershell
python generate_suite_manifest.py
```

Latest manifest: `backtest_output/fusion_cipher_suite_manifest.md`.

## Strategy And Backtest

The refined strategy companion is `fusion_cipher_strategy.pine`. It defaults to **Long only** because local tests showed the short side degraded both BTCUSDT and gold results.

Default strategy filters:

- Price must be above the 233 EMA.
- EMA 8 must be above EMA 34.
- Score must cross/hold at 16 or better.
- Money flow, VWAP oscillator, RSI context, and ADX must agree.
- ATR stop is 3.0x and ATR target is 12.0x.
- Opposite-dot exits are available, but off by default because they were too noisy on BTCUSDT 4h.

Local sanity backtest command:

```powershell
python backtest_fusion_cipher.py
```

Latest local backtest output is in `backtest_output/backtest_report.md`.

Summary from the run generated on 2026-05-21 UTC:

| Market | Mode | Dates | Trades | Net | Buy/Hold | Max DD | Profit Factor |
|---|---:|---|---:|---:|---:|---:|---:|
| BTCUSDT Binance 4h | long only | 2021-01-01 to 2026-05-21 | 186 | 241.63% | 168.61% | -24.19% | 1.76 |
| GC=F Yahoo daily | long only | 2021-01-04 to 2026-05-21 | 17 | 29.89% | 137.53% | -11.56% | 2.76 |

Backtest assumptions: next-bar-open fills, intrabar ATR stop/target checks, stop-first if stop and target both touch in one bar, 0.06% commission per side, and 0.02% slippage per fill.

## B Signal Quality Test

`backtest_b_signals.py` is an isolated per-signal quality test, not a portfolio strategy. It reuses the data loader and indicator math from `backtest_fusion_cipher.py`, reproduces the dedicated B oscillator's core signals (WaveTrend waves, wave cross, oversold/overbought thresholds, money-flow direction, the 5-component confluence score, and the green/red dot definition), and measures forward returns at +5/+10/+20 bars per signal against a random-entry baseline on BTCUSDT 4h.

```powershell
python backtest_b_signals.py
```

Latest report: `backtest_output/b_signal_quality.md` (plus `b_signal_quality.json`). It measures dots at confluence >= 4 of 5, because the strict 5/5 default is effectively unreachable at a deep-oversold cross (the RSI confluence component conflicts with deep oversold). Dots-with-divergence require a same-direction confirmed pivot divergence within the trailing 20 bars. In the latest run, green dots cleared the long random baseline on win rate and mean forward return, while the short-side red dots underperformed the short baseline, consistent with the long-only default used elsewhere in the suite.

## VWAP Momentum Strategy

`vwap_momentum_strategy.pine` is a simpler strategy built to reduce the larger toolkit's vulnerabilities. It uses:

- Anchored VWAP on intraday charts and VWMA fallback on daily charts.
- Pullbacks to VWAP in an existing uptrend.
- A strict 7-point momentum score using ROC, RSI, MACD histogram, DI/ADX, EMA position, EMA trend, and candle direction.
- A minimum VWAP-slope filter and max signal-bar range filter to reduce chop entries and avoid chasing unusually large candles.
- ATR stop with no fixed profit target by default.
- Optional Pine backtest window inputs, default off.
- Long-only default.

Local test command:

```powershell
python backtest_vwap_momentum.py
```

Latest VWAP momentum report: `backtest_output/vwap_momentum_report.md`.

Key results from the latest run, generated on 2026-05-30 UTC:

| Market | Period | Mode | Net | Buy/Hold | Max DD | Trades | PF |
|---|---|---:|---:|---:|---:|---:|---:|
| BTCUSDT 4h | 2021-01-01 to 2026-05-29 | long only | 189.05% | 153.98% | -26.29% | 141 | 1.77 |
| BTCUSDT 4h | 2025-01-01 to 2025-12-31 | long only | 16.27% | -6.33% | -11.27% | 19 | 2.13 |
| BTCUSDT 4h | 2025-01-01 to 2025-12-31 | long/short | 3.64% | -6.33% | -16.74% | 60 | 1.15 |
| GC=F daily | 2021-01-04 to 2026-05-29 | long only | -7.53% | 138.99% | -8.62% | 3 | 0.00 |
| GC=F daily | 2025-01-02 to 2025-12-31 | long only | 0.00% | 64.28% | 0.00% | 0 | n/a |

For a $100 scenario from 2025-01-01 through 2025-12-31, BTCUSDT 4H long-only would have ended near `$116.27` before tax and funding assumptions. BTCUSDT long/short would have ended near `$103.64`. GC=F daily took no trades with the hardened default settings, so the modeled $100 stayed `$100.00`.

This VWAP/momentum version is more selective and works better on BTCUSDT in the tested periods. It is too selective for gold daily by default, so gold needs separate tuning or a lower momentum threshold.

## Install

1. Open TradingView.
2. Open the Pine Editor.
3. Paste the contents of `fusion_cipher_toolkit.pine`.
4. Save, then choose **Add to chart**.
5. Use the indicator settings to enable/disable modules and tune lengths/thresholds.

## Notes

- This is an indicator, not an automated strategy.
- Dots and score labels are confirmation tools, not standalone entries.
- Pivot divergences confirm only after the right-side pivot bars have printed, so they are intentionally delayed.
- The default settings are a strong starting point for crypto and liquid stocks, but should be forward-tested per symbol and timeframe.


---

### 📡 Daily signals

- free trading signals — daily picks → https://194-242-56-10.sslip.io/m/gh
- [Get the picks →](https://194-242-56-10.sslip.io/m/gh)
