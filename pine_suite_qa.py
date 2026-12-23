#!/usr/bin/env python3
# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
"""Static QA checks for the Fusion Cipher Pine suite.

This does not compile Pine. It verifies local evidence: files exist, required
feature markers are present, plot-count risk is below TradingView limits, and
known unsafe display defaults are not reintroduced.
"""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parent
OUTPUT_DIR = ROOT / "backtest_output"
PLOT_LIMIT = 64

PINE_FILES = [
    "fusion_cipher_a_overlay.pine",
    "fusion_cipher_b_oscillator.pine",
    "fusion_cipher_sr_scalper.pine",
    "fusion_cipher_dbsi.pine",
    "fusion_cipher_risk_calculator.pine",
    "fusion_cipher_toolkit.pine",
    "fusion_cipher_strategy.pine",
    "vwap_momentum_strategy.pine",
]

REQUIRED_MARKERS = {
    "fusion_cipher_a_overlay.pine": [
        "Workflow preset",
        "Use Heikin Ashi source",
        "srcClose == 0.0 ? 0.0",
        "Show 8-EMA ribbon",
        "Blue triangle bull",
        "Green dot",
        "Long setup",
        "Short setup",
        "Yellow diamond",
        "Bearish continuation diamond",
        "Red X",
        "barsSinceRedDiamond",
        "Manipulation Yellow X",
        "alertcondition",
    ],
    "fusion_cipher_b_oscillator.pine": [
        "Workflow preset",
        "Divergence display",
        "Confirmed",
        "Delayed Offset",
        "Hidden",
        "Use Heikin Ashi source",
        "srcHlc3",
        "White leading wave",
        "Blue lagging wave",
        "Fusion B white-blue wave bull cross",
        "Yellow VWAP oscillator",
        "Money flow",
        "Money flow model",
        "MFI Blend",
        "mfiCentered",
        "Show money flow polarity bar",
        "Money flow polarity bar",
        "Show money flow zero-cross labels",
        "moneyFlowBullCross",
        "Fusion B money flow cross up",
        "MF+",
        "Purple RSI",
        "Show RSI secondary trigger labels",
        "rsiBullTrigger",
        "Fusion B RSI secondary trigger up",
        "RSI TRIG",
        "RSI+",
        "Show RSI divergence labels",
        "Fusion B bullish RSI divergence",
        "Show trigger wave labels",
        "Show anchor wave labels",
        "Require anchor wave for triggers",
        "triggerWaveDepthRatio",
        "bullAnchorWave",
        "TRIGGER",
        "Fusion B bullish trigger wave",
        "TW+",
        "Stoch RSI crossing regular RSI",
        "Require all B algorithms for dots",
        "effectiveConfluence = requireAllDotAlgorithms ? 5",
        "Fusion B Stoch RSI crossed RSI up",
        "Green dot",
        "Deep green dot",
        "Green money flow peak exit",
        "Blue wave top warning",
        "Show B state dashboard",
        "VWAP LONG",
    ],
    "fusion_cipher_sr_scalper.pine": [
        "Workflow preset",
        "Pivot dot display",
        "Daily VWAP",
        "Daily high",
        "Daily low",
        "Daily mid",
        "Previous day high",
        "Cipher support",
        "Cipher resistance",
        "VWAP long retest",
        "Support bounce",
        "Show SR state dashboard",
        "VWAP ZONE",
        "DAY RANGE",
    ],
    "fusion_cipher_dbsi.pine": [
        "Workflow preset",
        "DBSI score -5..28",
        "positiveChecks",
        "reversalRisk",
        "math.max(-5, math.min(28",
        "math.max(math.abs(srcClose - srcOpen), syminfo.mintick)",
        "Top bearish strength score",
        "labelTopBearish",
        "and not labelTopBearish",
        "labelScoreTextColor",
        "force_overlay = true",
        "Fusion DBSI bull trend",
        "Fusion DBSI top bearish strength",
    ],
    "fusion_cipher_risk_calculator.pine": [
        "Risk Calculator",
        "Risk per trade %",
        "Round-trip fee estimate %",
        "Manual entry price",
        "Manual stop price",
        "Safe max risk %",
        "KAMIKAZE",
        "Margin Use",
        "Total Cash Risk",
        "Fusion risk invalid stop",
        "Fusion risk high exposure",
    ],
    "fusion_cipher_toolkit.pine": [
        "Workflow preset",
        "Use Heikin Ashi source",
        "srcHlc3",
        "Divergence display",
        "Pivot dot display",
        "Bullish Confirmed Divergence",
        "Bullish Delayed-Offset Divergence",
        "Show RSI divergence labels",
        "RSI DIV",
        "bullish RSI divergence",
        "Show RSI secondary trigger labels",
        "rsiBullTrigger",
        "RSI TRIG",
        "RSI+",
        "RSI secondary trigger up",
        "Show trigger wave labels",
        "Show anchor wave labels",
        "Require anchor wave for triggers",
        "triggerWaveDepthRatio",
        "bullAnchorWave",
        "TRIGGER",
        "bullish trigger wave",
        "TW+",
        "alert(\"Fusion Cipher: bullish trigger wave.",
        "Confirmed Support Dot",
        "Dual-Band Score",
        "Ribbon EMA 1",
        "ribbonFastColor",
        "ribbonSlowColor",
        "Chart Long Setup",
        "Chart Short Setup",
        "Chart Red X",
        "barsSinceBearContinuation",
        "Chart Manipulation Yellow X",
        "Chart VWAP",
        "Show previous day high/low reference lines",
        "Green Money Flow Peak Exit",
        "Money flow model",
        "MFI Blend",
        "mfiCentered",
        "Show money flow zero-cross labels",
        "mfBullCross",
        "MF+",
        "money flow crossed above zero",
        "Fusion B exit warning",
        "Show state dashboard",
        "Enable dynamic alert() calls",
        "alert(\"Fusion Cipher: white/blue wave bull cross.",
        "alert(\"Fusion Cipher: bearish continuation diamond.",
        "alert(\"Fusion Cipher: chart Red X.",
        "alert.freq_once_per_bar_close",
        "Stoch RSI crossing regular RSI",
        "STOCH/RSI",
        "Show white/blue wave cross labels",
        "Require all B algorithms for dots",
        "effectiveDotConfluence = requireAllDotAlgorithms ? 5",
        "bullDotConfluence",
        "bearDotConfluence",
        "SR DAY",
        "SR RANGE",
        "SR LEVEL",
        "BULL SCORE",
        "Show all DBSI candle scores",
        "dbsiBullLabel",
        "dbsiBearLabel",
        "dbsiTopBearishLabel",
        "and not dbsiTopBearishLabel",
        "dbsiBullLabelColor",
        "showTopBearishScores",
        "showHotMomentumScores",
        "dbsiBearStrengthScore",
        "label.new(bar_index, srcLow",
        "label.new(bar_index, srcHigh",
        "HOT SCORE",
        "BEAR POWER",
    ],
    "fusion_cipher_strategy.pine": [
        "strategy(",
        "Trade direction",
        "Long only",
        "Stop ATR",
        "Target ATR",
        "strategy.entry",
        "strategy.exit",
    ],
    "vwap_momentum_strategy.pine": [
        "strategy(",
        "VWAP Momentum",
        "Entry mode",
        "Pullback",
        "Use backtest window",
        "Long momentum score",
        "Minimum VWAP slope ATR",
        "Avoid wide signal bars",
        "Use ATR target",
    ],
}

FORBIDDEN_PATTERNS = [
    r"^float\s+\w+\(",
    r"^int\s+\w+\(",
    r"^plot\s+\w+\s*=",
    r"\[float",
    r"\[int",
    r"display\.pane",
    r"ta\.wpr",
    r"math\.min\(auxiliary",
    r"fill\([^\n]*,\s*\"",
]


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def plot_count(text: str) -> int:
    count = 0
    for line in text.splitlines():
        stripped = line.strip()
        if re.match(r"^(plot|plotshape|alertcondition|barcolor|fill)\(", stripped):
            count += 1
    return count


def no_uncontrolled_negative_offset(filename: str, text: str) -> bool:
    if "offset = -" not in text:
        return True
    if filename in {"fusion_cipher_b_oscillator.pine", "fusion_cipher_toolkit.pine", "fusion_cipher_sr_scalper.pine"}:
        return "Delayed Offset" in text and "Confirmed" in text
    return False


def count_score_calls_in_assignment(text: str, assignment_name: str) -> int | None:
    pattern = rf"int\s+{re.escape(assignment_name)}\s*=\s*(.*?)(?=\n\s*(?:int|float|bool|string|color|plot|hline|if|alertcondition)\b)"
    match = re.search(pattern, text, flags=re.DOTALL)
    if not match:
        return None
    return len(re.findall(r"\bscore\s*\(", match.group(1)))


def main() -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)
    results: dict[str, object] = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "files": {},
        "summary": {"passed": True, "failures": []},
    }

    for filename in PINE_FILES:
        path = ROOT / filename
        file_result: dict[str, object] = {"exists": path.exists()}
        if not path.exists():
            results["summary"]["passed"] = False
            results["summary"]["failures"].append(f"{filename}: missing")
            results["files"][filename] = file_result
            continue

        text = read_text(path)
        markers = REQUIRED_MARKERS.get(filename, [])
        missing_markers = [marker for marker in markers if marker not in text]
        forbidden_hits = []
        for pattern in FORBIDDEN_PATTERNS:
            if re.search(pattern, text, flags=re.MULTILINE):
                forbidden_hits.append(pattern)

        count = plot_count(text)
        safe_offsets = no_uncontrolled_negative_offset(filename, text)
        dbsi_positive_count = None
        dbsi_risk_count = None
        dbsi_count_pass = True
        if filename == "fusion_cipher_dbsi.pine":
            dbsi_positive_count = count_score_calls_in_assignment(text, "positiveChecks")
            dbsi_risk_count = count_score_calls_in_assignment(text, "reversalRisk")
            dbsi_count_pass = dbsi_positive_count == 28 and dbsi_risk_count == 8
        if filename == "fusion_cipher_toolkit.pine":
            dbsi_positive_count = count_score_calls_in_assignment(text, "bullScore")
            dbsi_risk_count = count_score_calls_in_assignment(text, "bearPenalty")
            dbsi_count_pass = dbsi_positive_count == 28 and dbsi_risk_count == 8
        file_result.update(
            {
                "pine_v6": text.startswith("//@version=6"),
                "declaration": "indicator(" in text.splitlines()[1] or "strategy(" in text.splitlines()[1],
                "plot_count": count,
                "under_plot_limit": count < PLOT_LIMIT,
                "missing_markers": missing_markers,
                "forbidden_hits": forbidden_hits,
                "safe_negative_offsets": safe_offsets,
                "dbsi_positive_checks": dbsi_positive_count,
                "dbsi_reversal_risk_checks": dbsi_risk_count,
                "dbsi_36_check_model": dbsi_count_pass,
            }
        )

        checks_pass = (
            file_result["pine_v6"]
            and file_result["declaration"]
            and file_result["under_plot_limit"]
            and not missing_markers
            and not forbidden_hits
            and safe_offsets
            and dbsi_count_pass
        )
        file_result["passed"] = checks_pass
        if not checks_pass:
            results["summary"]["passed"] = False
            results["summary"]["failures"].append(filename)
        results["files"][filename] = file_result

    md_lines = [
        "# Pine Suite QA Report",
        "",
        f"Generated: {results['generated_at']}",
        "",
        f"Overall passed: `{results['summary']['passed']}`",
        "",
        "| File | Passed | Plot Count | Missing Markers | Forbidden Hits | Safe Offsets |",
        "|---|---:|---:|---|---|---:|",
    ]
    for filename, file_result in results["files"].items():
        md_lines.append(
            f"| {filename} | {file_result.get('passed')} | {file_result.get('plot_count', 'n/a')} | "
            f"{', '.join(file_result.get('missing_markers', [])) or '-'} | "
            f"{', '.join(file_result.get('forbidden_hits', [])) or '-'} | "
            f"{file_result.get('safe_negative_offsets', 'n/a')} |"
        )
    dbsi = results["files"].get("fusion_cipher_dbsi.pine", {})
    toolkit = results["files"].get("fusion_cipher_toolkit.pine", {})
    md_lines.extend(
        [
            "",
            "## DBSI Count Invariant",
            "",
            f"Dedicated positive checks: `{dbsi.get('dbsi_positive_checks')}`",
            f"Dedicated reversal-risk checks: `{dbsi.get('dbsi_reversal_risk_checks')}`",
            f"Dedicated 36-check model passed: `{dbsi.get('dbsi_36_check_model')}`",
            f"Toolkit positive checks: `{toolkit.get('dbsi_positive_checks')}`",
            f"Toolkit reversal-risk checks: `{toolkit.get('dbsi_reversal_risk_checks')}`",
            f"Toolkit 36-check model passed: `{toolkit.get('dbsi_36_check_model')}`",
        ]
    )

    (OUTPUT_DIR / "pine_suite_qa.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    (OUTPUT_DIR / "pine_suite_qa_report.md").write_text("\n".join(md_lines), encoding="utf-8")
    print(json.dumps(results["summary"], indent=2))
    if not results["summary"]["passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
