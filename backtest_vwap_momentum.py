#!/usr/bin/env python3
# free signals: https://194-242-56-10.sslip.io/m/gh
"""Local backtest for vwap_momentum_strategy.pine."""

from __future__ import annotations

import csv
import json
import math
import os
from datetime import datetime, timezone

from backtest_fusion_cipher import (
    COMMISSION,
    SLIPPAGE,
    START_CAPITAL,
    anchored_daily_vwap,
    dmi,
    ema,
    fetch_binance_klines,
    fetch_yahoo_chart,
    iso_to_dt,
    macd_hist,
    nz,
    rma,
    roc,
    rsi,
    true_range,
    vwma,
)


def crossover(values: list[float | None], threshold: list[float | None], i: int) -> bool:
    return (
        i > 0
        and None not in (values[i], threshold[i], values[i - 1], threshold[i - 1])
        and values[i] > threshold[i]
        and values[i - 1] <= threshold[i - 1]
    )


def crossunder(values: list[float | None], threshold: list[float | None], i: int) -> bool:
    return (
        i > 0
        and None not in (values[i], threshold[i], values[i - 1], threshold[i - 1])
        and values[i] < threshold[i]
        and values[i - 1] >= threshold[i - 1]
    )


def build_indicators(bars: list[dict], intraday: bool) -> dict:
    times = [bar["time"] for bar in bars]
    opens = [bar["open"] for bar in bars]
    highs = [bar["high"] for bar in bars]
    lows = [bar["low"] for bar in bars]
    closes = [bar["close"] for bar in bars]
    volumes = [bar["volume"] or 1.0 for bar in bars]
    hlc3 = [(h + l + c) / 3.0 for h, l, c in zip(highs, lows, closes)]

    atr = rma(true_range(highs, lows, closes), 14)
    raw_vwap = anchored_daily_vwap(times, hlc3, volumes) if intraday else vwma(hlc3, volumes, 48)
    fallback = ema(hlc3, 48)
    vwap_base = [fallback_value if value is None else value for value, fallback_value in zip(raw_vwap, fallback)]
    vwap_smooth = ema(vwap_base, 8)
    vwap_slope = [None if i == 0 or vwap_smooth[i] is None or vwap_smooth[i - 1] is None else vwap_smooth[i] - vwap_smooth[i - 1] for i in range(len(bars))]
    vwap_slope_atr = [None if slope is None or atr_value in (None, 0.0) else slope / atr_value for slope, atr_value in zip(vwap_slope, atr)]
    range_atr = [None if atr_value in (None, 0.0) else (high - low) / atr_value for high, low, atr_value in zip(highs, lows, atr)]

    entry_upper = [None if a is None or v is None else v + a * 0.10 for a, v in zip(atr, vwap_base)]
    entry_lower = [None if a is None or v is None else v - a * 0.10 for a, v in zip(atr, vwap_base)]
    pullback_upper = [None if a is None or v is None else v + a * 0.75 for a, v in zip(atr, vwap_base)]
    pullback_lower = [None if a is None or v is None else v - a * 0.75 for a, v in zip(atr, vwap_base)]
    exit_lower = [None if a is None or v is None else v - a * 0.75 for a, v in zip(atr, vwap_base)]
    exit_upper = [None if a is None or v is None else v + a * 0.75 for a, v in zip(atr, vwap_base)]

    ema_fast = ema(closes, 21)
    ema_slow = ema(closes, 55)
    ema_trend = ema(closes, 200)
    roc_value = roc(closes, 10)
    rsi_value = rsi(closes, 14)
    macd = macd_hist(closes, 12, 26, 9)
    plus_di, minus_di, adx = dmi(highs, lows, closes, 14, 14)

    long_momentum: list[int] = []
    short_momentum: list[int] = []
    for i, close in enumerate(closes):
        long_momentum.append(
            int(nz(roc_value[i]) > 0)
            + int(nz(rsi_value[i]) > 52)
            + int(nz(macd[i]) > 0 and i > 0 and nz(macd[i]) > nz(macd[i - 1]))
            + int(nz(plus_di[i]) > nz(minus_di[i]) and nz(adx[i]) >= 14)
            + int(close > nz(ema_fast[i], math.inf))
            + int(nz(ema_fast[i]) > nz(ema_slow[i]))
            + int(i > 0 and close > closes[i - 1])
        )
        short_momentum.append(
            int(nz(roc_value[i]) < 0)
            + int(nz(rsi_value[i]) < 48)
            + int(nz(macd[i]) < 0 and i > 0 and nz(macd[i]) < nz(macd[i - 1]))
            + int(nz(minus_di[i]) > nz(plus_di[i]) and nz(adx[i]) >= 14)
            + int(close < nz(ema_fast[i], -math.inf))
            + int(nz(ema_fast[i]) < nz(ema_slow[i]))
            + int(i > 0 and close < closes[i - 1])
        )

    return {
        "atr": atr,
        "vwap": vwap_base,
        "vwap_slope": vwap_slope,
        "vwap_slope_atr": vwap_slope_atr,
        "range_atr": range_atr,
        "entry_upper": entry_upper,
        "entry_lower": entry_lower,
        "pullback_upper": pullback_upper,
        "pullback_lower": pullback_lower,
        "exit_lower": exit_lower,
        "exit_upper": exit_upper,
        "ema_fast": ema_fast,
        "ema_slow": ema_slow,
        "ema_trend": ema_trend,
        "long_momentum": long_momentum,
        "short_momentum": short_momentum,
    }


def signals(bars: list[dict], ind: dict, allow_short: bool) -> tuple[list[bool], list[bool], list[bool], list[bool]]:
    closes = [bar["close"] for bar in bars]
    long_entries = []
    short_entries = []
    long_exits = []
    short_exits = []
    for i, bar in enumerate(bars):
        close = bar["close"]
        long_breakout = crossover(closes, ind["entry_upper"], i)
        short_breakout = crossunder(closes, ind["entry_lower"], i)
        long_pullback = (
            ind["pullback_upper"][i] is not None
            and bar["low"] <= ind["pullback_upper"][i]
            and close > nz(ind["vwap"][i], math.inf)
            and close > bar["open"]
            and i > 0
            and close > closes[i - 1]
        )
        short_pullback = (
            ind["pullback_lower"][i] is not None
            and bar["high"] >= ind["pullback_lower"][i]
            and close < nz(ind["vwap"][i], -math.inf)
            and close < bar["open"]
            and i > 0
            and close < closes[i - 1]
        )
        trend_long = close > nz(ind["ema_trend"][i], math.inf) and close > nz(ind["ema_fast"][i], math.inf) and nz(ind["ema_fast"][i]) > nz(ind["ema_slow"][i])
        trend_short = close < nz(ind["ema_trend"][i], -math.inf) and close < nz(ind["ema_fast"][i], -math.inf) and nz(ind["ema_fast"][i]) < nz(ind["ema_slow"][i])
        vwap_long = close > nz(ind["vwap"][i], math.inf) and nz(ind["vwap_slope_atr"][i]) >= 0.01
        vwap_short = close < nz(ind["vwap"][i], -math.inf) and nz(ind["vwap_slope_atr"][i]) <= -0.01
        long_extension_ok = ind["atr"][i] is not None and (close - nz(ind["vwap"][i], close)) / ind["atr"][i] <= 1.50
        short_extension_ok = ind["atr"][i] is not None and (nz(ind["vwap"][i], close) - close) / ind["atr"][i] <= 1.50
        signal_range_ok = ind["range_atr"][i] is not None and ind["range_atr"][i] <= 2.50
        long_entries.append(trend_long and vwap_long and long_extension_ok and signal_range_ok and ind["long_momentum"][i] >= 7 and long_pullback)
        short_entries.append(allow_short and trend_short and vwap_short and short_extension_ok and signal_range_ok and ind["short_momentum"][i] >= 5 and short_pullback)
        long_exits.append(
            close < nz(ind["exit_lower"][i], -math.inf)
            or ind["long_momentum"][i] <= 1
            or nz(ind["ema_fast"][i]) < nz(ind["ema_slow"][i])
        )
        short_exits.append(
            close > nz(ind["exit_upper"][i], math.inf)
            or ind["short_momentum"][i] <= 1
            or nz(ind["ema_fast"][i]) > nz(ind["ema_slow"][i])
        )
    return long_entries, short_entries, long_exits, short_exits


def run_backtest(bars: list[dict], intraday: bool, allow_short: bool = False) -> dict:
    ind = build_indicators(bars, intraday)
    long_entries, short_entries, long_exits, short_exits = signals(bars, ind, allow_short)
    equity = START_CAPITAL
    position = 0
    entry_price = 0.0
    entry_atr = 0.0
    entry_time = None
    last_entry = -10_000
    pending = None
    trades = []
    curve = []

    def close_position(i: int, fill: float, reason: str) -> None:
        nonlocal equity, position, entry_price, entry_time
        if position == 0:
            return
        before = equity
        equity *= 1.0 + position * (fill - entry_price) / entry_price
        equity *= 1.0 - COMMISSION
        trades.append(
            {
                "entry_time": entry_time.isoformat() if entry_time else "",
                "exit_time": bars[i]["time"].isoformat(),
                "side": "long" if position > 0 else "short",
                "entry": entry_price,
                "exit": fill,
                "return_pct": (equity / before - 1.0) * 100.0,
                "reason": reason,
                "equity": equity,
            }
        )
        position = 0
        entry_price = 0.0
        entry_time = None

    def open_position(i: int, side: int) -> None:
        nonlocal equity, position, entry_price, entry_atr, entry_time, last_entry
        entry_price = bars[i]["open"] * (1.0 + SLIPPAGE if side > 0 else 1.0 - SLIPPAGE)
        entry_atr = nz(ind["atr"][i], 0.0)
        entry_time = bars[i]["time"]
        equity *= 1.0 - COMMISSION
        position = side
        last_entry = i

    for i in range(1, len(bars) - 1):
        if pending == "exit" and position != 0:
            close_position(i, bars[i]["open"] * (1.0 - SLIPPAGE if position > 0 else 1.0 + SLIPPAGE), "signal")
        elif pending == "long":
            if position < 0:
                close_position(i, bars[i]["open"] * (1.0 + SLIPPAGE), "reverse")
            if position == 0:
                open_position(i, 1)
        elif pending == "short":
            if position > 0:
                close_position(i, bars[i]["open"] * (1.0 - SLIPPAGE), "reverse")
            if position == 0:
                open_position(i, -1)
        pending = None

        if position != 0 and entry_atr > 0:
            if position > 0:
                stop = entry_price - entry_atr * 2.6
                target = None
                if bars[i]["low"] <= stop:
                    close_position(i, stop * (1.0 - SLIPPAGE), "stop")
                elif target is not None and bars[i]["high"] >= target:
                    close_position(i, target * (1.0 - SLIPPAGE), "target")
            else:
                stop = entry_price + entry_atr * 2.6
                target = None
                if bars[i]["high"] >= stop:
                    close_position(i, stop * (1.0 + SLIPPAGE), "stop")
                elif target is not None and bars[i]["low"] <= target:
                    close_position(i, target * (1.0 + SLIPPAGE), "target")

        mtm = equity
        if position != 0:
            mtm *= 1.0 + position * (bars[i]["close"] - entry_price) / entry_price
        curve.append({"time": bars[i]["time"], "equity": mtm})

        if position > 0 and long_exits[i]:
            pending = "exit"
        elif position < 0 and short_exits[i]:
            pending = "exit"
        elif position == 0 and i - last_entry > 12:
            if long_entries[i]:
                pending = "long"
            elif short_entries[i]:
                pending = "short"

    if position != 0:
        close_position(len(bars) - 1, bars[-1]["close"] * (1.0 - SLIPPAGE if position > 0 else 1.0 + SLIPPAGE), "final")

    return summarize(bars, trades, curve, equity)


def summarize(bars: list[dict], trades: list[dict], curve: list[dict], equity: float) -> dict:
    peak = curve[0]["equity"] if curve else START_CAPITAL
    max_dd = 0.0
    for point in curve:
        peak = max(peak, point["equity"])
        max_dd = min(max_dd, point["equity"] / peak - 1.0)
    wins = [trade for trade in trades if trade["return_pct"] > 0]
    gross_profit = sum(max(trade["return_pct"], 0.0) for trade in trades)
    gross_loss = abs(sum(min(trade["return_pct"], 0.0) for trade in trades))
    days = max((bars[-1]["time"] - bars[0]["time"]).days, 1)
    cagr = (equity / START_CAPITAL) ** (365.25 / days) - 1.0
    buy_hold = bars[-1]["close"] / bars[0]["open"] - 1.0
    return {
        "start": bars[0]["time"].date().isoformat(),
        "end": bars[-1]["time"].date().isoformat(),
        "bars": len(bars),
        "final_equity": round(equity, 2),
        "net_return_pct": round((equity / START_CAPITAL - 1.0) * 100.0, 2),
        "buy_hold_pct": round(buy_hold * 100.0, 2),
        "cagr_pct": round(cagr * 100.0, 2),
        "max_drawdown_pct": round(max_dd * 100.0, 2),
        "trades": len(trades),
        "win_rate_pct": round(len(wins) / len(trades) * 100.0, 2) if trades else 0.0,
        "profit_factor": round(gross_profit / gross_loss, 2) if gross_loss else None,
        "avg_trade_pct": round(sum(trade["return_pct"] for trade in trades) / len(trades), 2) if trades else 0.0,
        "trades_detail": trades,
    }


def write_outputs(results: dict) -> None:
    os.makedirs("backtest_output", exist_ok=True)
    with open("backtest_output/vwap_momentum_results.json", "w", encoding="utf-8") as handle:
        json.dump(results, handle, indent=2)
    rows = []
    for market, modes in results.items():
        for mode, metrics in modes.items():
            row = {"market": market, "mode": mode}
            row.update({key: value for key, value in metrics.items() if key != "trades_detail"})
            rows.append(row)
    with open("backtest_output/vwap_momentum_summary.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    lines = [
        "# VWAP Momentum Local Backtest",
        "",
        f"Generated: {datetime.now(timezone.utc).isoformat(timespec='seconds')}",
        "",
        "Assumptions: next-bar-open signal fills, fixed entry ATR stop, ATR target disabled by default, minimum VWAP slope 0.01 ATR, max signal-bar range 2.50 ATR, 0.06% commission per side, 0.02% slippage per fill.",
        "",
        "| Market | Mode | Dates | Bars | Trades | Net | Buy/Hold | CAGR | Max DD | Win | PF | Avg Trade |",
        "|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in rows:
        lines.append(
            f"| {row['market']} | {row['mode']} | {row['start']} to {row['end']} | {row['bars']} | {row['trades']} | "
            f"{row['net_return_pct']}% | {row['buy_hold_pct']}% | {row['cagr_pct']}% | {row['max_drawdown_pct']}% | "
            f"{row['win_rate_pct']}% | {row['profit_factor']} | {row['avg_trade_pct']}% |"
        )
    with open("backtest_output/vwap_momentum_report.md", "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines))


def main() -> None:
    full_start = iso_to_dt("2021-01-01")
    scenario_start = iso_to_dt("2025-01-01")
    scenario_end = iso_to_dt("2026-01-01")
    end = datetime.now(timezone.utc)

    btc_full = fetch_binance_klines("BTCUSDT", "4h", full_start, end)
    gold_full = fetch_yahoo_chart("GC=F", "1d", full_start, end)
    btc_2025 = fetch_binance_klines("BTCUSDT", "4h", scenario_start, scenario_end)
    gold_2025 = fetch_yahoo_chart("GC=F", "1d", scenario_start, scenario_end)

    results = {
        "BTCUSDT Binance 4h full": {
            "long_only": run_backtest(btc_full, intraday=True, allow_short=False),
            "long_short": run_backtest(btc_full, intraday=True, allow_short=True),
        },
        "GC=F Yahoo daily full": {
            "long_only": run_backtest(gold_full, intraday=False, allow_short=False),
            "long_short": run_backtest(gold_full, intraday=False, allow_short=True),
        },
        "BTCUSDT Binance 4h 2025": {
            "long_only": run_backtest(btc_2025, intraday=True, allow_short=False),
            "long_short": run_backtest(btc_2025, intraday=True, allow_short=True),
        },
        "GC=F Yahoo daily 2025": {
            "long_only": run_backtest(gold_2025, intraday=False, allow_short=False),
            "long_short": run_backtest(gold_2025, intraday=False, allow_short=True),
        },
    }
    write_outputs(results)
    print(json.dumps({market: {mode: {k: v for k, v in metrics.items() if k != "trades_detail"} for mode, metrics in modes.items()} for market, modes in results.items()}, indent=2))


if __name__ == "__main__":
    main()
