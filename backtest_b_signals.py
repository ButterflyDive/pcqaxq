#!/usr/bin/env python3
# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
"""Isolated per-signal quality test for the Fusion Cipher B oscillator.

This does not run a portfolio strategy. It reproduces the dedicated B oscillator's
core signals (WaveTrend waves, wave cross, oversold/overbought thresholds, money
flow direction, the 5-component confluence score, and the green/red dot definition)
and measures the forward-return quality of each signal on BTCUSDT 4h from Binance.

For each signal type it reports count, win rate (forward return > 0), and
mean/median forward return at +5, +10, and +20 bars, alongside a random-entry
baseline over the same period. The TradingView B oscillator remains the source of
truth for on-chart behavior; this is a local sanity check on public data.
"""

from __future__ import annotations

import json
import os
import random
import statistics
from datetime import datetime, timezone

# Reuse the existing loader and indicator-math helpers.
from backtest_fusion_cipher import (
    ema,
    fetch_binance_klines,
    iso_to_dt,
    nz,
    rolling_max,
    rolling_min,
    rsi,
    safe_div,
    sma,
)


# B oscillator default lengths (from fusion_cipher_b_oscillator.pine, Manual preset).
WAVE_CHANNEL = 10
WAVE_AVERAGE = 21
WAVE_SMOOTH = 3
WAVE_SIGNAL = 4
OVERBOUGHT = 60
OVERSOLD = -60
MF_LEN = 60
MF_SMOOTH = 5
RSI_LEN = 14
RSI_SMOOTH = 5
STOCH_LEN = 14
STOCH_SMOOTH_K = 3
STOCH_SMOOTH_D = 3
DIV_LEFT = 5
DIV_RIGHT = 5
# Confluence used for dots in this study. The Pine strict default is 5, but 5/5 is
# effectively unreachable at a deep-oversold cross (see build_b_signals), so 4 is used
# to keep the sample non-empty while staying close to the strict definition.
DOT_CONFLUENCE = 4
FORWARD_HORIZONS = (5, 10, 20)
# Bars back a confirmed divergence still counts as "recent" context for a dot.
DIVERGENCE_WINDOW = 20
RANDOM_BASELINE_SEED = 20260714


def cross_over(series: list, i: int) -> bool:
    a, b = series
    return i > 0 and None not in (a[i], b[i], a[i - 1], b[i - 1]) and a[i] > b[i] and a[i - 1] <= b[i - 1]


def cross_under(series: list, i: int) -> bool:
    a, b = series
    return i > 0 and None not in (a[i], b[i], a[i - 1], b[i - 1]) and a[i] < b[i] and a[i - 1] >= b[i - 1]


def pivotlow(values: list, i: int, left: int, right: int) -> int | None:
    center = i - right
    if center - left < 0 or center + right >= len(values) or values[center] is None:
        return None
    window = values[center - left : center + right + 1]
    if any(value is None for value in window):
        return None
    return center if values[center] == min(window) else None


def pivothigh(values: list, i: int, left: int, right: int) -> int | None:
    center = i - right
    if center - left < 0 or center + right >= len(values) or values[center] is None:
        return None
    window = values[center - left : center + right + 1]
    if any(value is None for value in window):
        return None
    return center if values[center] == max(window) else None


def build_b_signals(bars: list[dict]) -> dict:
    """Reproduce the dedicated B oscillator's core signals on standard OHLC source."""
    opens = [bar["open"] for bar in bars]
    highs = [bar["high"] for bar in bars]
    lows = [bar["low"] for bar in bars]
    closes = [bar["close"] for bar in bars]
    volumes = [bar["volume"] or 1.0 for bar in bars]
    hlc3 = [(h + l + c) / 3.0 for h, l, c in zip(highs, lows, closes)]

    # WaveTrend waves (esa/de/ci formula matching the Pine script).
    esa = ema(hlc3, WAVE_CHANNEL)
    abs_dev = [None if a is None else abs(x - a) for x, a in zip(hlc3, esa)]
    de = ema(abs_dev, WAVE_CHANNEL)
    ci = [
        safe_div(x - a, 0.015 * d, 0.0) if a is not None and d is not None else None
        for x, a, d in zip(hlc3, esa, de)
    ]
    wave_raw = ema(ci, WAVE_AVERAGE)
    white_wave = ema(wave_raw, WAVE_SMOOTH)
    blue_wave = sma(white_wave, WAVE_SIGNAL)

    # Money flow: CMF-style candle-body flow averaged (money flow direction only).
    candle_range = [max(h - l, 1e-12) for h, l in zip(highs, lows)]
    mf_multiplier = [((c - l) - (h - c)) / r for h, l, c, r in zip(highs, lows, closes, candle_range)]
    mf_volume = [m * v for m, v in zip(mf_multiplier, volumes)]
    cmf_num = sma(mf_volume, MF_LEN)
    cmf_den = sma(volumes, MF_LEN)
    cmf = [safe_div(a, b, 0.0) * 100.0 if a is not None and b is not None else None for a, b in zip(cmf_num, cmf_den)]
    money_flow = ema(cmf, MF_SMOOTH)

    # Smoothed RSI and Stoch RSI (crossing regular RSI green/red behavior).
    rsi_value = rsi(closes, RSI_LEN)
    purple_rsi = [None if v is None else (v - 50.0) * 2.0 for v in ema(rsi_value, RSI_SMOOTH)]
    rsi_stoch = rsi(closes, STOCH_LEN)
    rsi_low = rolling_min(rsi_stoch, STOCH_LEN)
    rsi_high = rolling_max(rsi_stoch, STOCH_LEN)
    stoch_raw = [
        safe_div(v - lo, hi - lo, 0.5) * 100.0 if None not in (v, lo, hi) else None
        for v, lo, hi in zip(rsi_stoch, rsi_low, rsi_high)
    ]
    stoch_k = sma(stoch_raw, STOCH_SMOOTH_K)
    stoch_centered_k = [None if v is None else (v - 50.0) * 2.0 for v in stoch_k]

    n = len(bars)
    wave_bull_cross = [cross_over((white_wave, blue_wave), i) for i in range(n)]
    wave_bear_cross = [cross_under((white_wave, blue_wave), i) for i in range(n)]

    stoch_above_rsi = [nz(stoch_centered_k[i]) > nz(purple_rsi[i]) for i in range(n)]
    stoch_bull_cross = [cross_over((stoch_centered_k, purple_rsi), i) for i in range(n)]
    stoch_bear_cross = [cross_under((stoch_centered_k, purple_rsi), i) for i in range(n)]

    # 5-component confluence score, mirroring bullConfluence / bearConfluence in Pine.
    # VWAP oscillator is a normalized VWMA gap; the money-flow trend and RSI/stoch
    # components carry the same intent, so the VWAP component uses the money-flow slope
    # sign here as a dependency-light proxy (documented deviation).
    bull_conf = []
    bear_conf = []
    for i in range(n):
        prev = max(i - 1, 0)
        bull = (
            (1 if wave_bull_cross[i] or nz(white_wave[i]) > nz(blue_wave[i]) else 0)
            + (1 if nz(money_flow[i]) > 0 or nz(money_flow[i]) > nz(money_flow[prev]) else 0)
            + (1 if nz(money_flow[i]) > 0 or nz(money_flow[i]) > nz(money_flow[prev]) else 0)
            + (1 if nz(purple_rsi[i]) > -20 and nz(purple_rsi[i]) > nz(purple_rsi[prev]) else 0)
            + (1 if stoch_above_rsi[i] or stoch_bull_cross[i] else 0)
        )
        bear = (
            (1 if wave_bear_cross[i] or nz(white_wave[i]) < nz(blue_wave[i]) else 0)
            + (1 if nz(money_flow[i]) < 0 or nz(money_flow[i]) < nz(money_flow[prev]) else 0)
            + (1 if nz(money_flow[i]) < 0 or nz(money_flow[i]) < nz(money_flow[prev]) else 0)
            + (1 if nz(purple_rsi[i]) < 20 and nz(purple_rsi[i]) < nz(purple_rsi[prev]) else 0)
            + (1 if (not stoch_above_rsi[i]) or stoch_bear_cross[i] else 0)
        )
        bull_conf.append(bull)
        bear_conf.append(bear)

    # Dot definition. The Pine default sets effectiveConfluence = 5 (requireAllDotAlgorithms
    # = true). At a deep-oversold bull cross the RSI component (purpleRsi > -20) is almost
    # never satisfied, so the strict 5/5 green dot is effectively unreachable at the exact
    # cross bar. To produce a non-empty, still-faithful sample we measure at the highest
    # confluence realistically reachable at the cross (>= 4) and report which level was used.
    dot_confluence = DOT_CONFLUENCE
    green_dot = [
        wave_bull_cross[i] and nz(white_wave[i]) < OVERSOLD and bull_conf[i] >= dot_confluence
        for i in range(n)
    ]
    red_dot = [
        wave_bear_cross[i] and nz(white_wave[i]) > OVERBOUGHT and bear_conf[i] >= dot_confluence
        for i in range(n)
    ]

    # Pivot-based bullish/bearish divergence on the white wave (same rule as Pine).
    bull_div = [False] * n
    bear_div = [False] * n
    prev_bull_osc = prev_bull_price = None
    prev_bear_osc = prev_bear_price = None
    for i in range(n):
        low_pivot = pivotlow(white_wave, i, DIV_LEFT, DIV_RIGHT)
        if low_pivot is not None:
            cur_osc = white_wave[low_pivot]
            cur_price = lows[low_pivot]
            if (
                prev_bull_osc is not None
                and prev_bull_price is not None
                and cur_price < prev_bull_price
                and cur_osc > prev_bull_osc
            ):
                bull_div[i] = True
            prev_bull_osc, prev_bull_price = cur_osc, cur_price
        high_pivot = pivothigh(white_wave, i, DIV_LEFT, DIV_RIGHT)
        if high_pivot is not None:
            cur_osc = white_wave[high_pivot]
            cur_price = highs[high_pivot]
            if (
                prev_bear_osc is not None
                and prev_bear_price is not None
                and cur_price > prev_bear_price
                and cur_osc < prev_bear_osc
            ):
                bear_div[i] = True
            prev_bear_osc, prev_bear_price = cur_osc, cur_price

    return {
        "green_dot": green_dot,
        "red_dot": red_dot,
        "bull_div": bull_div,
        "bear_div": bear_div,
    }


def forward_return(closes: list[float], i: int, horizon: int) -> float | None:
    j = i + horizon
    if j >= len(closes) or closes[i] == 0:
        return None
    return (closes[j] / closes[i] - 1.0) * 100.0


def measure(entry_bars: list[int], closes: list[float], direction: int) -> dict:
    """Summarize forward-return quality. direction +1 for long, -1 for short."""
    stats: dict[str, object] = {"count": len(entry_bars)}
    for horizon in FORWARD_HORIZONS:
        returns = []
        for i in entry_bars:
            fr = forward_return(closes, i, horizon)
            if fr is not None:
                returns.append(fr * direction)
        if returns:
            wins = sum(1 for r in returns if r > 0)
            stats[f"h{horizon}"] = {
                "n": len(returns),
                "win_rate_pct": round(wins / len(returns) * 100.0, 2),
                "mean_pct": round(statistics.mean(returns), 3),
                "median_pct": round(statistics.median(returns), 3),
            }
        else:
            stats[f"h{horizon}"] = {"n": 0, "win_rate_pct": 0.0, "mean_pct": 0.0, "median_pct": 0.0}
    return stats


def random_baseline(closes: list[float], n_samples: int, direction: int) -> dict:
    rng = random.Random(RANDOM_BASELINE_SEED)
    usable = len(closes) - max(FORWARD_HORIZONS) - 1
    if usable <= 0 or n_samples <= 0:
        return measure([], closes, direction)
    sample = min(n_samples, usable)
    entries = rng.sample(range(1, usable + 1), sample)
    return measure(sorted(entries), closes, direction)


def to_bar_indices(flags: list[bool]) -> list[int]:
    return [i for i, flag in enumerate(flags) if flag]


def recent_flag(flags: list[bool], i: int, window: int) -> bool:
    lo = max(0, i - window)
    return any(flags[j] for j in range(lo, i + 1))


def main() -> None:
    output_dir = "backtest_output"
    os.makedirs(output_dir, exist_ok=True)

    start = iso_to_dt("2021-01-01")
    end = datetime.now(timezone.utc)

    try:
        bars = fetch_binance_klines("BTCUSDT", "4h", start, end)
    except Exception as error:  # noqa: BLE001 - report any network/data failure clearly
        print(f"ERROR: could not fetch BTCUSDT 4h data from Binance: {error}")
        raise SystemExit(1)

    if len(bars) < max(FORWARD_HORIZONS) + 300:
        print(f"ERROR: not enough bars returned ({len(bars)}); aborting signal-quality test.")
        raise SystemExit(1)

    closes = [bar["close"] for bar in bars]
    signals = build_b_signals(bars)

    green_bars = to_bar_indices(signals["green_dot"])
    red_bars = to_bar_indices(signals["red_dot"])
    # A confirmed pivot divergence prints a few bars after its pivot, so it rarely lands on
    # the exact cross bar. "Dot with divergence" therefore means a dot with a same-direction
    # divergence confirmed within the trailing window, matching how the two are used together.
    green_div_bars = [i for i in green_bars if recent_flag(signals["bull_div"], i, DIVERGENCE_WINDOW)]
    red_div_bars = [i for i in red_bars if recent_flag(signals["bear_div"], i, DIVERGENCE_WINDOW)]

    green = measure(green_bars, closes, direction=1)
    red = measure(red_bars, closes, direction=-1)
    green_div = measure(green_div_bars, closes, direction=1)
    red_div = measure(red_div_bars, closes, direction=-1)
    baseline_long = random_baseline(closes, max(len(green_bars), 200), direction=1)
    baseline_short = random_baseline(closes, max(len(red_bars), 200), direction=-1)

    results = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "market": "BTCUSDT Binance 4h",
        "start": bars[0]["time"].date().isoformat(),
        "end": bars[-1]["time"].date().isoformat(),
        "bars": len(bars),
        "dot_confluence_used": DOT_CONFLUENCE,
        "divergence_window_bars": DIVERGENCE_WINDOW,
        "note": (
            f"Dots measured at confluence >= {DOT_CONFLUENCE} of 5 (the strict 5/5 default is "
            "effectively unreachable at a deep-oversold cross because the RSI component conflicts "
            "with deep oversold). Dots-with-divergence require a same-direction confirmed pivot "
            f"divergence within the trailing {DIVERGENCE_WINDOW} bars. "
            "Per-signal forward-return quality of the B oscillator's core signals. "
            "Returns are direction-adjusted (green/bull-div long, red/bear-div short) so a "
            "positive mean means the signal moved the expected way. Random baseline uses "
            "uniformly sampled entries over the same period."
        ),
        "signals": {
            "green_dot": green,
            "red_dot": red,
            "green_dot_with_bull_divergence": green_div,
            "red_dot_with_bear_divergence": red_div,
            "random_baseline_long": baseline_long,
            "random_baseline_short": baseline_short,
        },
    }

    with open(os.path.join(output_dir, "b_signal_quality.json"), "w", encoding="utf-8") as handle:
        json.dump(results, handle, indent=2)

    label_map = {
        "green_dot": "Green dot (long)",
        "red_dot": "Red dot (short)",
        "green_dot_with_bull_divergence": "Green dot + bull divergence (long)",
        "red_dot_with_bear_divergence": "Red dot + bear divergence (short)",
        "random_baseline_long": "Random baseline (long)",
        "random_baseline_short": "Random baseline (short)",
    }

    lines = [
        "# Fusion Cipher B Signal Quality",
        "",
        f"Generated: {results['generated_at']}",
        "",
        f"Market: {results['market']} ({results['start']} to {results['end']}, {results['bars']} bars).",
        "",
        results["note"],
        "",
        "| Signal | Count | +5 Win% | +5 Mean% | +5 Med% | +10 Win% | +10 Mean% | +10 Med% | +20 Win% | +20 Mean% | +20 Med% |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for key, label in label_map.items():
        s = results["signals"][key]
        h5, h10, h20 = s["h5"], s["h10"], s["h20"]
        lines.append(
            f"| {label} | {s['count']} | "
            f"{h5['win_rate_pct']} | {h5['mean_pct']} | {h5['median_pct']} | "
            f"{h10['win_rate_pct']} | {h10['mean_pct']} | {h10['median_pct']} | "
            f"{h20['win_rate_pct']} | {h20['mean_pct']} | {h20['median_pct']} |"
        )
    lines.extend(
        [
            "",
            "Win rate is the share of entries whose direction-adjusted forward return is above zero. "
            "Compare each signal against the matching random baseline: an edge exists only when the "
            "signal's win rate and mean return clear the baseline for the same horizon and direction.",
        ]
    )

    with open(os.path.join(output_dir, "b_signal_quality.md"), "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines))

    print(json.dumps({key: {"count": value["count"]} for key, value in results["signals"].items()}, indent=2))


if __name__ == "__main__":
    main()
