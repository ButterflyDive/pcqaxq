#!/usr/bin/env python3
# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
"""Generate an auditable manifest for the Fusion Cipher TradingView suite."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parent
OUTPUT_DIR = ROOT / "backtest_output"

ARTIFACTS = {
    "fusion_cipher_a_overlay.pine": "A-style EMA ribbon and chart-symbol overlay",
    "fusion_cipher_b_oscillator.pine": "B-style oscillator pane",
    "fusion_cipher_sr_scalper.pine": "SR-style intraday support/resistance and VWAP overlay",
    "fusion_cipher_dbsi.pine": "DBSI-style -5..28 candle score",
    "fusion_cipher_risk_calculator.pine": "Risk calculator companion",
    "fusion_cipher_toolkit.pine": "Combined multi-module toolkit",
    "fusion_cipher_strategy.pine": "Backtestable confluence strategy",
    "vwap_momentum_strategy.pine": "Simpler VWAP momentum strategy",
    "backtest_fusion_cipher.py": "Local sanity backtester for confluence strategy",
    "backtest_vwap_momentum.py": "Local sanity backtester for VWAP momentum strategy",
    "pine_suite_qa.py": "Static QA scanner for suite feature evidence",
    "tool_vulnerability_audit.py": "Static risk audit for repaint, execution, and TradingView-limit vulnerabilities",
    "feature_coverage_audit.py": "Requirement-by-requirement feature coverage audit",
    "TRADINGVIEW_VALIDATION_CHECKLIST.md": "Manual Pine Editor validation checklist",
    "FUSION_CIPHER_FIDELITY_AUDIT.md": "Current fidelity and gap audit",
    "TOOL_VULNERABILITIES.md": "Trading-system vulnerability notes",
    "README.md": "User-facing overview and install notes",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def plot_count(text: str) -> int:
    count = 0
    for line in text.splitlines():
        if re.match(r"^\s*(plot|plotshape|alertcondition|barcolor|fill)\(", line):
            count += 1
    return count


def main() -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)
    qa_path = OUTPUT_DIR / "pine_suite_qa.json"
    qa_summary = None
    if qa_path.exists():
        qa_summary = json.loads(qa_path.read_text(encoding="utf-8")).get("summary")

    manifest = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "suite": "Fusion Cipher TradingView Suite [Original]",
        "affiliation": "Not affiliated with Market Cipher; no proprietary source code included.",
        "qa_summary": qa_summary,
        "artifacts": [],
    }

    for filename, role in ARTIFACTS.items():
        path = ROOT / filename
        entry = {
            "file": filename,
            "role": role,
            "exists": path.exists(),
        }
        if path.exists():
            text = path.read_text(encoding="utf-8", errors="replace")
            entry.update(
                {
                    "bytes": path.stat().st_size,
                    "sha256": sha256(path),
                    "line_count": len(text.splitlines()),
                    "pine_v6": text.startswith("//@version=6") if filename.endswith(".pine") else None,
                    "plot_count": plot_count(text) if filename.endswith(".pine") else None,
                }
            )
        manifest["artifacts"].append(entry)

    manifest_path = OUTPUT_DIR / "fusion_cipher_suite_manifest.json"
    report_path = OUTPUT_DIR / "fusion_cipher_suite_manifest.md"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    lines = [
        "# Fusion Cipher Suite Manifest",
        "",
        f"Generated: {manifest['generated_at']}",
        "",
        f"QA summary: `{qa_summary}`",
        "",
        "| File | Exists | Role | Lines | Plot Count | SHA-256 |",
        "|---|---:|---|---:|---:|---|",
    ]
    for artifact in manifest["artifacts"]:
        sha = artifact.get("sha256", "")
        lines.append(
            f"| {artifact['file']} | {artifact['exists']} | {artifact['role']} | "
            f"{artifact.get('line_count', '')} | {artifact.get('plot_count', '')} | {sha[:16]}... |"
        )
    report_path.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"manifest": str(manifest_path), "report": str(report_path)}, indent=2))


if __name__ == "__main__":
    main()
