# Fusion Cipher Fidelity Audit

This audit tracks how close the current original implementation is to the publicly described Market Cipher-style suite. It is not a claim of affiliation, exact formula parity, or copied proprietary behavior.

## Public Feature Target

Sources reviewed:

- https://marketcipher.trade/market-cipher-a/
- https://marketcipher.trade/market-cipher-b/
- https://marketcipher.trade/market-cipher-sr/
- https://marketcipher.trade/market-cipher-dbsi/
- https://marketcipher.trade/

## Current Artifacts

| Area | Current file | Coverage | Notes |
|---|---|---:|---|
| A overlay | `fusion_cipher_a_overlay.pine` | High | Dedicated 8-EMA ribbon, Heikin Ashi source option with source-consistent compression, blue triangle, green/red dots, Long/Short setup labels, bullish and bearish continuation diamonds, weakening red diamond, Red X sequenced after recent red-diamond context and compressed bearish ribbon, explicit Manipulation Yellow X warning, symbol alerts, and workflow presets. |
| B oscillator | `fusion_cipher_b_oscillator.pine` | High | Dedicated B-style oscillator with Heikin Ashi source option, leading/lagging waves, white/blue wave cross alerts, anchor-qualified trigger-wave labels/alerts, VWAP oscillator, candle-body Candle Flow money-flow default with optional MFI Blend/MFI/CMF modes, money-flow polarity bar with zero-cross labels/alerts, RSI with optional secondary trigger and purple-RSI divergence labels/alerts, Stoch RSI crossing regular RSI, strict all-algorithm confluence dots by default, deep dots, money-flow/wave peak warnings, diagonal divergence connecting lines between oscillator pivots, optional non-repainting higher-timeframe wave confirmation with an HTF dashboard row, VWAP/MFI-bar/wave/trigger/RSI state dashboard, wave-divergence display modes, VWAP-cross alerts, and workflow presets. |
| SR | `fusion_cipher_sr_scalper.pine` | High | Dedicated SR-style scalper with daily-reset VWAP, daily high/low/mid, previous day levels, support/resistance dots, pivot display modes, zones, VWAP retests, long/short day bias alerts, SR state dashboard for VWAP zone/range/nearby levels, and intraday workflow presets. |
| DBSI | `fusion_cipher_dbsi.pine` | High | Dedicated -5..28 score from a transparent 36-check model: 28 positive momentum checks and 8 reversal-risk checks, Heikin Ashi/standard source option, priority-based all-candle labels where top-bearish strength wins above-candle conflicts, bottom bullish labels, top bearish-strength labels, hot momentum labels, bar coloring, alerts, and workflow presets. |
| Risk calculator | `fusion_cipher_risk_calculator.pine` | Medium-High | Original table-based position-sizing tool with safe/risky/dangerous/kamikaze bands, chart-close or manual entry, manual or ATR fallback stop, target R multiple, leverage margin estimate, fee estimate, total cash risk, and high-risk alerts. |
| Combined toolkit | `fusion_cipher_toolkit.pine` | High | Combined A/B/SR/DBSI workflow with Heikin Ashi source option for oscillator/A-style/DBSI logic and source-consistent score labels, candle-body Candle Flow money-flow default with optional MFI Blend/MFI/CMF modes, money-flow zero-cross labels/dynamic alerts, RSI secondary trigger and divergence labels/dynamic alerts, diagonal divergence connecting lines between oscillator pivots, anchor-qualified trigger-wave labels/dynamic alerts, blue/white vs gray EMA ribbon coloring, strict B-dot confluence by default, optional all-candle DBSI score labels, optional white/blue wave cross labels, dynamic `alert()` calls for B-style crosses and DBSI hot/top-bearish events, A-style Long/Short setup labels, Chart Red X sequenced after recent red-diamond context and compressed bearish ribbon, explicit manipulation Yellow X, oscillator/SR/trigger/MFI-bar/RSI/range state dashboard, chart VWAP, SR dots, daily levels, previous-day high/low reference lines, and DBSI labels. Its DBSI logic now matches the dedicated 28 positive + 8 reversal-risk check model. Moving the divergence pivot X marks from plots to labels recovered plot-count headroom, so it now sits at 59 counted plots/alerts/fills (5 below TradingView's 64-count limit). |
| Strategy | `fusion_cipher_strategy.pine` | Medium | Backtestable approximation of cipher-style confluence. Long-only default is evidence-based. |
| VWAP/momentum strategy | `vwap_momentum_strategy.pine` | High for its narrower scope | Clean non-pivot VWAP pullback momentum model with VWAP-slope, wide-bar, and optional backtest-window controls; not intended as a Market Cipher clone. |
| Manifest and QA | `pine_suite_qa.py`, `generate_suite_manifest.py` | High | Static feature evidence, plot-count checks, controlled-offset checks, checksums, and import-ready artifact inventory. |
| Vulnerability audit | `tool_vulnerability_audit.py` | High | Static scan for future-leak patterns, controlled negative offsets, pivot delay, VWAP/session risk, volume-feed risk, strategy execution assumptions, and TradingView plot-limit headroom. |
| Feature coverage audit | `feature_coverage_audit.py` | High | Requirement-by-requirement marker audit for A, B, SR, DBSI, combined toolkit, strategies, vulnerability evidence, and validation evidence. |

## Main Gaps Remaining

- Validate all Pine scripts in TradingView Pine Editor and capture chart screenshots for visual comparison.
- Tune final visual defaults after TradingView screenshots on BTCUSDT 4H, BTCUSDT 1H, GOLD daily, and 15M/5M scalping charts.
- Execute `TRADINGVIEW_VALIDATION_CHECKLIST.md` and record pass/fail results.

## Local QA Evidence

Latest local static evidence is generated by:

```powershell
python pine_suite_qa.py
```

Current report: `backtest_output/pine_suite_qa_report.md`

The current QA report passes all eight Pine artifacts, confirms required feature markers, checks known Pine text-risk patterns, verifies negative offsets are controlled by confirmed/delayed display modes, and reports plot-count risk below TradingView's 64-count limit.

Vulnerability report: `backtest_output/tool_vulnerability_audit.md`

The current vulnerability audit has 0 blocking failures and 45 expected warnings. The warnings are retained because they document real trading-system risks: pivot confirmation delay, delayed-offset historical display, current-day level updates, VWAP session dependence, feed volume quality, optional all-candle label-cap risk, risk-calculator estimation limits, full-equity sizing, and the combined toolkit's remaining plot-count headroom. The combined toolkit is at 59 counted plots/alerts/fills, leaving 5 counts below TradingView's 64-count limit.

Manifest report: `backtest_output/fusion_cipher_suite_manifest.md`

The manifest records each source artifact, role, line count, plot count where applicable, and SHA-256 checksum for import/version tracking.

Feature coverage report: `backtest_output/feature_coverage_audit.md`

The current feature coverage audit passes 57/57 local requirements and maps each public-feature target area to concrete source markers. This is local evidence only; it does not prove proprietary formula parity.

## Fidelity Estimate

The current project is closer to a functional public-feature recreation than an exact clone:

- Visual/module coverage: roughly 92-96% against public feature descriptions.
- Formula parity: unknown and intentionally not claimed, because the original formulas are proprietary.
- Workflow parity: high; the suite now has dedicated A, B, SR, and DBSI-style scripts.
- Verification parity: incomplete until Pine Editor compile and visual chart checks are performed.


---

📡 daily picks: [https://194-242-56-10.sslip.io/m/gh](https://194-242-56-10.sslip.io/m/gh)
