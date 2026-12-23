#!/usr/bin/env python3
# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
"""Generate a requirement-by-requirement feature coverage matrix."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parent
OUTPUT_DIR = ROOT / "backtest_output"

REQUIREMENTS = [
    {
        "area": "A",
        "requirement": "8-EMA ribbon overlay",
        "file": "fusion_cipher_a_overlay.pine",
        "markers": ["Show 8-EMA ribbon", "EMA 1", "EMA 8", "Ribbon cloud"],
    },
    {
        "area": "A",
        "requirement": "Heikin Ashi source workflow",
        "file": "fusion_cipher_a_overlay.pine",
        "markers": ["Use Heikin Ashi source", "haClose", "effectiveUseHeikinAshi", "srcClose == 0.0 ? 0.0"],
    },
    {
        "area": "A",
        "requirement": "Chart symbols for trend guidance",
        "file": "fusion_cipher_a_overlay.pine",
        "markers": ["Blue triangle bull", "Green dot", "Long setup", "Short setup", "Yellow diamond", "Bearish continuation diamond", "Red X", "barsSinceRedDiamond", "Manipulation Yellow X"],
    },
    {
        "area": "A",
        "requirement": "Bullish and bearish continuation diamonds",
        "file": "fusion_cipher_a_overlay.pine",
        "markers": ["yellowDiamond", "bearishContinuationDiamond", "Fusion A yellow diamond", "Fusion A bearish continuation diamond"],
    },
    {
        "area": "A",
        "requirement": "Manipulation Yellow X warning",
        "file": "fusion_cipher_a_overlay.pine",
        "markers": ["manipulationYellowX", "Manipulation Yellow X volume spike", "Fusion A manipulation yellow X"],
    },
    {
        "area": "A",
        "requirement": "Market workflow presets",
        "file": "fusion_cipher_a_overlay.pine",
        "markers": ["Workflow preset", "Crypto 4H", "Gold Daily", "Scalp 15M"],
    },
    {
        "area": "B",
        "requirement": "Six-oscillator style pane",
        "file": "fusion_cipher_b_oscillator.pine",
        "markers": ["White leading wave", "Blue lagging wave", "Yellow VWAP oscillator", "Money flow", "Purple RSI", "Stoch RSI crossing regular RSI"],
    },
    {
        "area": "B",
        "requirement": "Heikin Ashi oscillator source workflow",
        "file": "fusion_cipher_b_oscillator.pine",
        "markers": ["Use Heikin Ashi source", "haClose", "srcHlc3", "srcClose"],
    },
    {
        "area": "B",
        "requirement": "White/blue wave cross alerts",
        "file": "fusion_cipher_b_oscillator.pine",
        "markers": ["waveBullCross", "waveBearCross", "Fusion B white-blue wave bull cross", "Fusion B white-blue wave bear cross"],
    },
    {
        "area": "B",
        "requirement": "Confluence dots and deep dots",
        "file": "fusion_cipher_b_oscillator.pine",
        "markers": ["Green dot", "Red dot", "Deep green dot", "Deep red dot", "Minimum dot confluence", "Require all B algorithms for dots", "effectiveConfluence = requireAllDotAlgorithms ? 5"],
    },
    {
        "area": "B",
        "requirement": "Divergence with repaint-safe display modes",
        "file": "fusion_cipher_b_oscillator.pine",
        "markers": ["Divergence display", "Confirmed", "Delayed Offset", "Hidden", "Bullish confirmed divergence"],
    },
    {
        "area": "B",
        "requirement": "Divergence connecting lines between oscillator pivots",
        "file": "fusion_cipher_b_oscillator.pine",
        "markers": ["max_lines_count = 500", "drawDivLines", "prevBullOscBar", "prevBearOscBar", "line.new(prevBull", "line.new(prevBear"],
    },
    {
        "area": "B",
        "requirement": "Candle-body money-flow model default",
        "file": "fusion_cipher_b_oscillator.pine",
        "markers": ["Candle Flow", "candleFlow", "input.string(\"Candle Flow\"", "moneyFlowBase"],
    },
    {
        "area": "B",
        "requirement": "Optional non-repainting higher-timeframe wave confirmation",
        "file": "fusion_cipher_b_oscillator.pine",
        "markers": ["Higher Timeframe", "useMtfConfirmation", "Higher timeframe", "htfWaveUp", "lookahead = barmerge.lookahead_off", "\"HTF\""],
    },
    {
        "area": "B",
        "requirement": "Purple RSI divergence labels and alerts",
        "file": "fusion_cipher_b_oscillator.pine",
        "markers": ["Show RSI divergence labels", "pivotRsiLow", "pivotRsiHigh", "rsiBullDiv", "rsiBearDiv", "Fusion B bullish RSI divergence", "Fusion B bearish RSI divergence"],
    },
    {
        "area": "B",
        "requirement": "RSI secondary trigger labels and alerts",
        "file": "fusion_cipher_b_oscillator.pine",
        "markers": ["Show RSI secondary trigger labels", "RSI secondary trigger level", "rsiBullTrigger", "rsiBearTrigger", "RSI+", "RSI-", "Fusion B RSI secondary trigger up", "Fusion B RSI secondary trigger down", "RSI TRIG"],
    },
    {
        "area": "B",
        "requirement": "Money-flow and wave peak warnings",
        "file": "fusion_cipher_b_oscillator.pine",
        "markers": ["Green money flow peak exit", "Red money flow trough long", "Blue wave top warning", "Blue wave bottom warning"],
    },
    {
        "area": "B",
        "requirement": "Trigger-wave entry labels and alerts",
        "file": "fusion_cipher_b_oscillator.pine",
        "markers": ["Show trigger wave labels", "blueWaveBottomSignal", "blueWaveTopSignal", "bullTriggerWave", "bearTriggerWave", "TW+", "Fusion B bullish trigger wave", "Fusion B bearish trigger wave"],
    },
    {
        "area": "B",
        "requirement": "Anchor-qualified trigger-wave logic",
        "file": "fusion_cipher_b_oscillator.pine",
        "markers": ["Show anchor wave labels", "Require anchor wave for triggers", "triggerAnchorWindow", "triggerWaveDepthRatio", "bullAnchorWave", "bearAnchorWave", "recentBullAnchor", "bullTriggerAnchorOk", "TRIGGER"],
    },
    {
        "area": "B",
        "requirement": "MFI-style money-flow model",
        "file": "fusion_cipher_b_oscillator.pine",
        "markers": ["Money flow model", "MFI Blend", "rawMoneyFlow", "mfiPositiveFlow", "mfiNegativeFlow", "mfiCentered", "moneyFlowBase"],
    },
    {
        "area": "B",
        "requirement": "Money-flow polarity bar and zero-cross alerts",
        "file": "fusion_cipher_b_oscillator.pine",
        "markers": ["Show money flow polarity bar", "Money flow polarity bar", "Show money flow zero-cross labels", "moneyFlowBullCross", "moneyFlowBearCross", "MF+", "Fusion B money flow cross up", "Fusion B money flow cross down", "MF CROSS"],
    },
    {
        "area": "B",
        "requirement": "VWAP/MFI/wave state dashboard",
        "file": "fusion_cipher_b_oscillator.pine",
        "markers": ["Show B state dashboard", "VWAP LONG", "FLOW IN", "WAVE UP", "STOCH/RSI"],
    },
    {
        "area": "B",
        "requirement": "Stoch RSI crosses regular RSI",
        "file": "fusion_cipher_b_oscillator.pine",
        "markers": ["stochAboveRsi", "stochRsiBullCross", "Fusion B Stoch RSI crossed RSI up", "Fusion B Stoch RSI crossed RSI down"],
    },
    {
        "area": "SR",
        "requirement": "Daily VWAP and daily high/low/mid",
        "file": "fusion_cipher_sr_scalper.pine",
        "markers": ["Daily VWAP", "Daily high", "Daily low", "Daily mid", "Previous day high"],
    },
    {
        "area": "SR",
        "requirement": "Support/resistance dots and zones",
        "file": "fusion_cipher_sr_scalper.pine",
        "markers": ["Cipher support", "Cipher resistance", "Support zone upper", "Resistance zone lower"],
    },
    {
        "area": "SR",
        "requirement": "Intraday scalping context",
        "file": "fusion_cipher_sr_scalper.pine",
        "markers": ["VWAP long retest", "VWAP short retest", "Long day", "Short day", "Support bounce"],
    },
    {
        "area": "SR",
        "requirement": "SR state dashboard for day bias and nearby levels",
        "file": "fusion_cipher_sr_scalper.pine",
        "markers": ["Show SR state dashboard", "SR DAY", "VWAP ZONE", "DAY RANGE", "SUPPORT", "RESIST", "supportDistanceAtr", "resistanceDistanceAtr"],
    },
    {
        "area": "SR",
        "requirement": "Safe pivot display modes",
        "file": "fusion_cipher_sr_scalper.pine",
        "markers": ["Pivot dot display", "Confirmed", "Delayed Offset", "Hidden"],
    },
    {
        "area": "DBSI",
        "requirement": "-5..28 score range",
        "file": "fusion_cipher_dbsi.pine",
        "markers": ["DBSI score -5..28", "math.max(-5, math.min(28", "Bull trend threshold", "Bear reversal threshold"],
    },
    {
        "area": "DBSI",
        "requirement": "36-check model",
        "file": "fusion_cipher_dbsi.pine",
        "markers": ["positiveChecks", "reversalRisk", "score(cmf > 0)", "score(mfiProxy < 45)"],
    },
    {
        "area": "DBSI",
        "requirement": "Heikin Ashi or standard source workflow",
        "file": "fusion_cipher_dbsi.pine",
        "markers": ["Use Heikin Ashi source", "haClose", "srcHlc3", "srcClose", "math.max(math.abs(srcClose - srcOpen), syminfo.mintick)"],
    },
    {
        "area": "DBSI",
        "requirement": "Chart labels and alerts",
        "file": "fusion_cipher_dbsi.pine",
        "markers": ["label.new", "force_overlay = true", "labelTopBearish", "and not labelTopBearish", "labelScoreTextColor", "Fusion DBSI bull trend", "Fusion DBSI bearish reversal"],
    },
    {
        "area": "DBSI",
        "requirement": "Top/bottom dual-band score behavior",
        "file": "fusion_cipher_dbsi.pine",
        "markers": ["Top bearish strength score", "showTopBearishScores", "Fusion DBSI top bearish strength", "labelTopBearish"],
    },
    {
        "area": "Risk",
        "requirement": "Risk calculator trading tool",
        "file": "fusion_cipher_risk_calculator.pine",
        "markers": ["Risk Calculator", "Risk per trade %", "Manual entry price", "Manual stop price", "SAFE", "RISKY", "DANGEROUS", "KAMIKAZE", "Margin Use", "Total Cash Risk"],
    },
    {
        "area": "Combined",
        "requirement": "All-in-one toolkit preserves major modules",
        "file": "fusion_cipher_toolkit.pine",
        "markers": ["Workflow preset", "Wave Lead", "Ribbon EMA 1", "Chart Long Setup", "Chart Short Setup", "Chart Red X", "Chart Manipulation Yellow X", "Chart VWAP", "Dual-Band Score", "Green Money Flow Peak Exit", "Fusion B exit warning", "Show state dashboard", "STOCH/RSI", "SR DAY", "BULL SCORE", "BEAR POWER"],
    },
    {
        "area": "Combined",
        "requirement": "Combined A ribbon color and Red X parity",
        "file": "fusion_cipher_toolkit.pine",
        "markers": ["ribbonFastColor", "ribbonSlowColor", "Chart Red X", "chartRedX", "barsSinceBearContinuation", "alert(\"Fusion Cipher: chart Red X."],
    },
    {
        "area": "Combined",
        "requirement": "Combined Heikin Ashi source workflow",
        "file": "fusion_cipher_toolkit.pine",
        "markers": ["Use Heikin Ashi source", "haClose", "srcHlc3", "srcClose", "useHeikinAshiSource"],
    },
    {
        "area": "Combined",
        "requirement": "Combined white/blue wave cross visibility",
        "file": "fusion_cipher_toolkit.pine",
        "markers": ["Show white/blue wave cross labels", "bullCross", "bearCross", "W/B+", "W/B-"],
    },
    {
        "area": "Combined",
        "requirement": "Combined Purple RSI divergence labels and alerts",
        "file": "fusion_cipher_toolkit.pine",
        "markers": ["Show RSI divergence labels", "pivotRsiLow", "pivotRsiHigh", "rsiBullDiv", "rsiBearDiv", "RSI DIV", "bullish RSI divergence", "bearish RSI divergence"],
    },
    {
        "area": "Combined",
        "requirement": "Combined RSI secondary trigger labels and dynamic alerts without plot-count increase",
        "file": "fusion_cipher_toolkit.pine",
        "markers": ["Show RSI secondary trigger labels", "RSI secondary trigger level", "rsiBullTrigger", "rsiBearTrigger", "RSI+", "RSI-", "RSI TRIG", "RSI secondary trigger up", "RSI secondary trigger down"],
    },
    {
        "area": "Combined",
        "requirement": "Combined strict B-dot confluence",
        "file": "fusion_cipher_toolkit.pine",
        "markers": ["Require all B algorithms for dots", "effectiveDotConfluence = requireAllDotAlgorithms ? 5", "bullDotConfluence", "bearDotConfluence", "stochRsiBullCross"],
    },
    {
        "area": "Combined",
        "requirement": "Combined MFI-style money-flow model",
        "file": "fusion_cipher_toolkit.pine",
        "markers": ["Money flow model", "MFI Blend", "rawMoneyFlow", "mfiPositiveFlow", "mfiNegativeFlow", "mfiCentered", "mfBase"],
    },
    {
        "area": "Combined",
        "requirement": "Combined candle-body money-flow model default",
        "file": "fusion_cipher_toolkit.pine",
        "markers": ["Candle Flow", "candleFlow", "input.string(\"Candle Flow\"", "mfBase"],
    },
    {
        "area": "Combined",
        "requirement": "Combined divergence connecting lines between oscillator pivots",
        "file": "fusion_cipher_toolkit.pine",
        "markers": ["max_lines_count = 500", "drawDivLines", "prevBullOscBar", "prevBearOscBar", "line.new(prevBull", "line.new(prevBear"],
    },
    {
        "area": "Combined",
        "requirement": "Combined money-flow zero-cross labels and dynamic alerts without plot-count increase",
        "file": "fusion_cipher_toolkit.pine",
        "markers": ["Show money flow zero-cross labels", "mfBullCross", "mfBearCross", "MF+", "MF-", "MF CROSS", "money flow crossed above zero", "money flow crossed below zero"],
    },
    {
        "area": "Combined",
        "requirement": "Combined dynamic B alerts without plot-count increase",
        "file": "fusion_cipher_toolkit.pine",
        "markers": ["Enable dynamic alert() calls", "alert(\"Fusion Cipher: white/blue wave bull cross.", "yellow VWAP cross up", "Stoch RSI crossed regular RSI up", "bearish continuation diamond", "alert.freq_once_per_bar_close"],
    },
    {
        "area": "Combined",
        "requirement": "Combined trigger-wave labels without plot-count increase",
        "file": "fusion_cipher_toolkit.pine",
        "markers": ["Show trigger wave labels", "blueWaveBottomSignal", "blueWaveTopSignal", "bullTriggerWave", "bearTriggerWave", "TW+", "TW-", "alert(\"Fusion Cipher: bullish trigger wave."],
    },
    {
        "area": "Combined",
        "requirement": "Combined anchor-qualified trigger waves without plot-count increase",
        "file": "fusion_cipher_toolkit.pine",
        "markers": ["Show anchor wave labels", "Require anchor wave for triggers", "triggerAnchorWindow", "triggerWaveDepthRatio", "bullAnchorWave", "bearAnchorWave", "recentBullAnchor", "bullTriggerAnchorOk", "TRIGGER"],
    },
    {
        "area": "Combined",
        "requirement": "Combined SR previous-day context",
        "file": "fusion_cipher_toolkit.pine",
        "markers": ["Show previous day high/low reference lines", "prevDayHigh", "prevDayLow", "line.new", "force_overlay = true"],
    },
    {
        "area": "Combined",
        "requirement": "Combined SR dashboard range and nearest-level context",
        "file": "fusion_cipher_toolkit.pine",
        "markers": ["SR RANGE", "SR LEVEL", "srDailyPosition", "srSupportDistanceAtr", "srResistanceDistanceAtr", "srSupportText", "srResistanceText"],
    },
    {
        "area": "Combined",
        "requirement": "Combined DBSI 36-check parity",
        "file": "fusion_cipher_toolkit.pine",
        "markers": ["bullScore", "bearPenalty", "rawDbsiScore", "dbsiBearStrengthScore", "showTopBearishScores"],
    },
    {
        "area": "Combined",
        "requirement": "Combined DBSI hot/top-bearish dynamic alerts",
        "file": "fusion_cipher_toolkit.pine",
        "markers": ["showHotMomentumScores", "HOT SCORE", "DBSI top bearish strength", "DBSI hot momentum", "dbsiHotSignal", "label.new(bar_index, srcLow", "label.new(bar_index, srcHigh"],
    },
    {
        "area": "Combined",
        "requirement": "Combined DBSI all-candle score label mode",
        "file": "fusion_cipher_toolkit.pine",
        "markers": ["Show all DBSI candle scores", "dbsiBullLabel", "dbsiBearLabel", "dbsiTopBearishLabel", "and not dbsiTopBearishLabel", "dbsiBullLabelColor"],
    },
    {
        "area": "Strategies",
        "requirement": "Backtestable strategy artifacts",
        "file": "fusion_cipher_strategy.pine",
        "markers": ["strategy(", "strategy.entry", "strategy.exit", "Long only"],
    },
    {
        "area": "Strategies",
        "requirement": "Clean VWAP momentum alternative",
        "file": "vwap_momentum_strategy.pine",
        "markers": ["VWAP Momentum", "Entry mode", "Pullback", "Use backtest window", "Long momentum score", "Minimum VWAP slope ATR", "Avoid wide signal bars"],
    },
    {
        "area": "Evidence",
        "requirement": "Static vulnerability audit",
        "file": "tool_vulnerability_audit.py",
        "markers": ["future-leak", "repaint-appearance", "execution-model", "position-sizing"],
    },
    {
        "area": "Evidence",
        "requirement": "Local QA and TradingView validation plan",
        "file": "TRADINGVIEW_VALIDATION_CHECKLIST.md",
        "markers": ["Compile Checks", "Visual Checks", "Non-Repainting Divergence Check", "Pass Criteria"],
    },
]


def main() -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)
    rows = []
    for requirement in REQUIREMENTS:
        path = ROOT / requirement["file"]
        text = path.read_text(encoding="utf-8", errors="replace") if path.exists() else ""
        missing = [marker for marker in requirement["markers"] if marker not in text]
        rows.append(
            {
                **requirement,
                "exists": path.exists(),
                "passed": path.exists() and not missing,
                "missing": missing,
            }
        )

    passed = sum(1 for row in rows if row["passed"])
    total = len(rows)
    coverage_pct = round(passed / total * 100.0, 2) if total else 0.0
    result = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "passed": passed,
        "total": total,
        "coverage_pct": coverage_pct,
        "rows": rows,
    }

    (OUTPUT_DIR / "feature_coverage_audit.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    lines = [
        "# Feature Coverage Audit",
        "",
        f"Generated: {result['generated_at']}",
        "",
        f"Coverage: `{passed}/{total}` requirements, `{coverage_pct}%` marker coverage.",
        "",
        "| Area | Requirement | File | Passed | Missing Markers |",
        "|---|---|---|---:|---|",
    ]
    for row in rows:
        lines.append(
            f"| {row['area']} | {row['requirement']} | {row['file']} | {row['passed']} | "
            f"{', '.join(row['missing']) or '-'} |"
        )
    (OUTPUT_DIR / "feature_coverage_audit.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"passed": passed, "total": total, "coverage_pct": coverage_pct}, indent=2))
    if passed != total:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
