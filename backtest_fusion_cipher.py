#!/usr/bin/env python3
# free signals: https://194-242-56-10.sslip.io/m/gh
"""Dependency-light local sanity backtester for fusion_cipher_strategy.pine.

The TradingView strategy remains the source of truth for Pine broker-emulator
results. This script mirrors the default formulas closely enough to test the
rules on public data before pasting the strategy into TradingView.
"""

from __future__ import annotations

import csv
import json
import math
import os
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone


START_CAPITAL = 10_000.0
COMMISSION = 0.0006
SLIPPAGE = 0.0002


def dt_to_ms(value: datetime) -> int:
    return int(value.timestamp() * 1000)


def dt_to_unix(value: datetime) -> int:
    return int(value.timestamp())


def iso_to_dt(value: str) -> datetime:
    return datetime.fromisoformat(value).replace(tzinfo=timezone.utc)


def get_json(url: str) -> object:
    req = urllib.request.Request(url, headers={"User-Agent": "fusion-cipher-backtest/1.0"})
    with urllib.request.urlopen(req, timeout=45) as response:
        return json.loads(response.read().decode("utf-8"))


def fetch_binance_klines(symbol: str, interval: str, start: datetime, end: datetime) -> list[dict]:
    interval_ms = {
        "1h": 60 * 60 * 1000,
        "4h": 4 * 60 * 60 * 1000,
        "1d": 24 * 60 * 60 * 1000,
    }[interval]
    start_ms = dt_to_ms(start)
    end_ms = dt_to_ms(end)
    bars: list[dict] = []

    while start_ms < end_ms:
        params = urllib.parse.urlencode(
            {
                "symbol": symbol,
                "interval": interval,
                "startTime": start_ms,
                "endTime": end_ms,
                "limit": 1000,
            }
        )
        url = f"https://api.binance.com/api/v3/klines?{params}"
        batch = get_json(url)
        if not batch:
            break
        for row in batch:
            open_time = int(row[0])
            close_time = int(row[6])
            if close_time > end_ms:
                continue
            bars.append(
                {
                    "time": datetime.fromtimestamp(open_time / 1000, tz=timezone.utc),
                    "open": float(row[1]),
                    "high": float(row[2]),
                    "low": float(row[3]),
                    "close": float(row[4]),
                    "volume": float(row[5]),
                }
            )
        next_start = int(batch[-1][0]) + interval_ms
        if next_start <= start_ms:
            break
        start_ms = next_start
        time.sleep(0.08)

    return dedupe_bars(bars)


def fetch_yahoo_chart(symbol: str, interval: str, start: datetime, end: datetime) -> list[dict]:
    encoded = urllib.parse.quote(symbol, safe="")
    params = urllib.parse.urlencode(
        {
            "period1": dt_to_unix(start),
            "period2": dt_to_unix(end),
            "interval": interval,
            "includePrePost": "false",
        }
    )
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{encoded}?{params}"
    payload = get_json(url)
    result = payload["chart"]["result"][0]
    timestamps = result["timestamp"]
    quote = result["indicators"]["quote"][0]
    bars: list[dict] = []

    for i, ts in enumerate(timestamps):
        values = [quote[key][i] for key in ("open", "high", "low", "close")]
        if any(value is None for value in values):
            continue
        volume = quote.get("volume", [None] * len(timestamps))[i]
        bars.append(
            {
                "time": datetime.fromtimestamp(ts, tz=timezone.utc),
                "open": float(values[0]),
                "high": float(values[1]),
                "low": float(values[2]),
                "close": float(values[3]),
                "volume": float(volume or 1.0),
            }
        )

    return dedupe_bars(bars)


def dedupe_bars(bars: list[dict]) -> list[dict]:
    seen: dict[datetime, dict] = {}
    for bar in bars:
        seen[bar["time"]] = bar
    return [seen[key] for key in sorted(seen)]


def nz(value: float | None, fallback: float = 0.0) -> float:
    return fallback if value is None or math.isnan(value) else value


def safe_div(numerator: float | None, denominator: float | None, fallback: float = 0.0) -> float | None:
    if numerator is None or denominator is None or denominator == 0:
        return fallback
    return numerator / denominator


def sma(values: list[float | None], length: int) -> list[float | None]:
    out: list[float | None] = []
    window: list[float] = []
    total = 0.0
    for value in values:
        if value is None:
            out.append(None)
            window.clear()
            total = 0.0
            continue
        window.append(value)
        total += value
        if len(window) > length:
            total -= window.pop(0)
        out.append(total / length if len(window) == length else None)
    return out


def ema(values: list[float | None], length: int) -> list[float | None]:
    out: list[float | None] = []
    alpha = 2.0 / (length + 1.0)
    prev: float | None = None
    for value in values:
        if value is None:
            out.append(None)
            continue
        prev = value if prev is None else alpha * value + (1.0 - alpha) * prev
        out.append(prev)
    return out


def rma(values: list[float | None], length: int) -> list[float | None]:
    out: list[float | None] = []
    seed: list[float] = []
    prev: float | None = None
    for value in values:
        if value is None:
            out.append(None)
            continue
        if prev is None:
            seed.append(value)
            if len(seed) == length:
                prev = sum(seed) / length
                out.append(prev)
            else:
                out.append(None)
        else:
            prev = (prev * (length - 1) + value) / length
            out.append(prev)
    return out


def rolling_min(values: list[float | None], length: int) -> list[float | None]:
    out: list[float | None] = []
    for i in range(len(values)):
        if i + 1 < length:
            out.append(None)
            continue
        window = values[i - length + 1 : i + 1]
        out.append(min(window) if all(value is not None for value in window) else None)
    return out


def rolling_max(values: list[float | None], length: int) -> list[float | None]:
    out: list[float | None] = []
    for i in range(len(values)):
        if i + 1 < length:
            out.append(None)
            continue
        window = values[i - length + 1 : i + 1]
        out.append(max(window) if all(value is not None for value in window) else None)
    return out


def true_range(highs: list[float], lows: list[float], closes: list[float]) -> list[float]:
    out = []
    for i, high in enumerate(highs):
        if i == 0:
            out.append(high - lows[i])
        else:
            out.append(max(high - lows[i], abs(high - closes[i - 1]), abs(lows[i] - closes[i - 1])))
    return out


def rsi(closes: list[float], length: int) -> list[float | None]:
    gains = [0.0]
    losses = [0.0]
    for i in range(1, len(closes)):
        change = closes[i] - closes[i - 1]
        gains.append(max(change, 0.0))
        losses.append(max(-change, 0.0))
    avg_gain = rma(gains, length)
    avg_loss = rma(losses, length)
    out: list[float | None] = []
    for gain, loss in zip(avg_gain, avg_loss):
        if gain is None or loss is None:
            out.append(None)
        elif loss == 0:
            out.append(100.0)
        elif gain == 0:
            out.append(0.0)
        else:
            rs = gain / loss
            out.append(100.0 - 100.0 / (1.0 + rs))
    return out


def roc(values: list[float], length: int) -> list[float | None]:
    out: list[float | None] = []
    for i, value in enumerate(values):
        if i < length or values[i - length] == 0:
            out.append(None)
        else:
            out.append((value - values[i - length]) / values[i - length] * 100.0)
    return out


def cmo(values: list[float], length: int) -> list[float | None]:
    out: list[float | None] = [None]
    gains: list[float] = []
    losses: list[float] = []
    for i in range(1, len(values)):
        change = values[i] - values[i - 1]
        gains.append(max(change, 0.0))
        losses.append(max(-change, 0.0))
        if len(gains) > length:
            gains.pop(0)
            losses.pop(0)
        if len(gains) == length:
            up = sum(gains)
            down = sum(losses)
            out.append(0.0 if up + down == 0 else 100.0 * (up - down) / (up + down))
        else:
            out.append(None)
    return out


def cci(highs: list[float], lows: list[float], closes: list[float], length: int) -> list[float | None]:
    tp = [(h + l + c) / 3.0 for h, l, c in zip(highs, lows, closes)]
    ma = sma(tp, length)
    out: list[float | None] = []
    for i, value in enumerate(tp):
        if i + 1 < length or ma[i] is None:
            out.append(None)
            continue
        window = tp[i - length + 1 : i + 1]
        mean_dev = sum(abs(x - ma[i]) for x in window) / length
        out.append(0.0 if mean_dev == 0 else (value - ma[i]) / (0.015 * mean_dev))
    return out


def macd_hist(closes: list[float], fast: int = 12, slow: int = 26, signal: int = 9) -> list[float | None]:
    fast_ema = ema(closes, fast)
    slow_ema = ema(closes, slow)
    line = [None if a is None or b is None else a - b for a, b in zip(fast_ema, slow_ema)]
    sig = ema(line, signal)
    return [None if a is None or b is None else a - b for a, b in zip(line, sig)]


def dmi(highs: list[float], lows: list[float], closes: list[float], length: int = 14, smooth: int = 14) -> tuple[list, list, list]:
    plus_dm = [0.0]
    minus_dm = [0.0]
    tr = true_range(highs, lows, closes)
    for i in range(1, len(highs)):
        up = highs[i] - highs[i - 1]
        down = lows[i - 1] - lows[i]
        plus_dm.append(up if up > down and up > 0 else 0.0)
        minus_dm.append(down if down > up and down > 0 else 0.0)
    atr_rma = rma(tr, length)
    plus_rma = rma(plus_dm, length)
    minus_rma = rma(minus_dm, length)
    plus_di = [None if a is None or b is None or b == 0 else 100.0 * a / b for a, b in zip(plus_rma, atr_rma)]
    minus_di = [None if a is None or b is None or b == 0 else 100.0 * a / b for a, b in zip(minus_rma, atr_rma)]
    dx = []
    for p, m in zip(plus_di, minus_di):
        dx.append(None if p is None or m is None or p + m == 0 else 100.0 * abs(p - m) / (p + m))
    return plus_di, minus_di, rma(dx, smooth)


def vwma(values: list[float], volumes: list[float], length: int) -> list[float | None]:
    out: list[float | None] = []
    pv_window: list[float] = []
    v_window: list[float] = []
    pv_sum = 0.0
    v_sum = 0.0
    for value, volume in zip(values, volumes):
        volume = volume or 1.0
        pv = value * volume
        pv_window.append(pv)
        v_window.append(volume)
        pv_sum += pv
        v_sum += volume
        if len(v_window) > length:
            pv_sum -= pv_window.pop(0)
            v_sum -= v_window.pop(0)
        out.append(pv_sum / v_sum if len(v_window) == length and v_sum != 0 else None)
    return out


def anchored_daily_vwap(times: list[datetime], values: list[float], volumes: list[float]) -> list[float | None]:
    out: list[float | None] = []
    current_day = None
    pv_sum = 0.0
    v_sum = 0.0
    for ts, value, volume in zip(times, values, volumes):
        day = ts.date()
        if day != current_day:
            current_day = day
            pv_sum = 0.0
            v_sum = 0.0
        volume = volume or 1.0
        pv_sum += value * volume
        v_sum += volume
        out.append(pv_sum / v_sum if v_sum else None)
    return out


def cross_over(a: list, b: list, i: int) -> bool:
    return i > 0 and None not in (a[i], b[i], a[i - 1], b[i - 1]) and a[i] > b[i] and a[i - 1] <= b[i - 1]


def cross_under(a: list, b: list, i: int) -> bool:
    return i > 0 and None not in (a[i], b[i], a[i - 1], b[i - 1]) and a[i] < b[i] and a[i - 1] >= b[i - 1]


def pivotlow(values: list[float | None], i: int, left: int, right: int) -> int | None:
    center = i - right
    if center - left < 0 or center + right >= len(values) or values[center] is None:
        return None
    window = values[center - left : center + right + 1]
    if any(value is None for value in window):
        return None
    return center if values[center] == min(window) else None


def pivothigh(values: list[float | None], i: int, left: int, right: int) -> int | None:
    center = i - right
    if center - left < 0 or center + right >= len(values) or values[center] is None:
        return None
    window = values[center - left : center + right + 1]
    if any(value is None for value in window):
        return None
    return center if values[center] == max(window) else None


def build_indicators(bars: list[dict], intraday: bool) -> dict:
    times = [bar["time"] for bar in bars]
    opens = [bar["open"] for bar in bars]
    highs = [bar["high"] for bar in bars]
    lows = [bar["low"] for bar in bars]
    closes = [bar["close"] for bar in bars]
    volumes = [bar["volume"] or 1.0 for bar in bars]
    hlc3 = [(h + l + c) / 3.0 for h, l, c in zip(highs, lows, closes)]

    esa = ema(hlc3, 10)
    abs_dev = [None if a is None else abs(x - a) for x, a in zip(hlc3, esa)]
    de = ema(abs_dev, 10)
    ci = [safe_div(x - a, 0.015 * d, 0.0) if a is not None and d is not None else None for x, a, d in zip(hlc3, esa, de)]
    wt_raw = ema(ci, 21)
    wt1 = ema(wt_raw, 3)
    wt2 = sma(wt1, 4)

    candle_range = [max(h - l, 1e-12) for h, l in zip(highs, lows)]
    mf_multiplier = [((c - l) - (h - c)) / r for h, l, c, r in zip(highs, lows, closes, candle_range)]
    mf_volume = [m * v for m, v in zip(mf_multiplier, volumes)]
    cmf_num = sma(mf_volume, 60)
    cmf_den = sma(volumes, 60)
    cmf = [safe_div(a, b, 0.0) * 100.0 if a is not None and b is not None else None for a, b in zip(cmf_num, cmf_den)]
    mf_osc = ema(cmf, 5)

    tr = true_range(highs, lows, closes)
    atr = rma(tr, 14)
    vwap_base = anchored_daily_vwap(times, hlc3, volumes) if intraday else vwma(hlc3, volumes, 48)
    fallback_vwap = ema(hlc3, 48)
    vwap_base = [fallback if value is None else value for value, fallback in zip(vwap_base, fallback_vwap)]
    vwap_raw_osc = [safe_div(x - v, max(a or 1e-12, 1e-12), 0.0) * 18.0 if v is not None else None for x, v, a in zip(hlc3, vwap_base, atr)]
    vwap_osc = ema(vwap_raw_osc, 3)

    rsi_value = rsi(closes, 14)
    rsi_centered = [None if value is None else (value - 50.0) * 2.0 for value in ema(rsi_value, 5)]
    rsi_stoch = rsi(closes, 14)
    rsi_low = rolling_min(rsi_stoch, 14)
    rsi_high = rolling_max(rsi_stoch, 14)
    stoch_raw = [
        safe_div(value - low, high - low, 0.5) * 100.0 if None not in (value, low, high) else None
        for value, low, high in zip(rsi_stoch, rsi_low, rsi_high)
    ]
    stoch_k = sma(stoch_raw, 3)
    stoch_d = sma(stoch_k, 3)

    ema1 = ema(closes, 8)
    ema2 = ema(closes, 13)
    ema3 = ema(closes, 21)
    ema4 = ema(closes, 34)
    ema5 = ema(closes, 55)
    ema6 = ema(closes, 89)
    ema7 = ema(closes, 144)
    ema8 = ema(closes, 233)
    ribbon_top = []
    ribbon_bottom = []
    ribbon_bull = []
    ribbon_bear = []
    for values in zip(ema1, ema2, ema3, ema4, ema5, ema6, ema7, ema8):
        if any(value is None for value in values):
            ribbon_top.append(None)
            ribbon_bottom.append(None)
            ribbon_bull.append(False)
            ribbon_bear.append(False)
        else:
            ribbon_top.append(max(values))
            ribbon_bottom.append(min(values))
            ribbon_bull.append(values[0] > values[1] > values[2] > values[3] > values[4] > values[5])
            ribbon_bear.append(values[0] < values[1] < values[2] < values[3] < values[4] < values[5])

    macd = macd_hist(closes)
    plus_di, minus_di, adx = dmi(highs, lows, closes)
    roc_value = roc(closes, 9)
    cmo_value = cmo(closes, 14)
    cci_value = cci(highs, lows, closes, 20)
    obv = []
    running_obv = 0.0
    for i, close in enumerate(closes):
        if i > 0:
            running_obv += volumes[i] if close > closes[i - 1] else -volumes[i] if close < closes[i - 1] else 0.0
        obv.append(running_obv)

    bull_cross = [cross_over(wt1, wt2, i) for i in range(len(bars))]
    bear_cross = [cross_under(wt1, wt2, i) for i in range(len(bars))]
    bull_dot = [bull_cross[i] and nz(wt1[i]) < -60 for i in range(len(bars))]
    bear_dot = [bear_cross[i] and nz(wt1[i]) > 60 for i in range(len(bars))]
    bull_div = [False] * len(bars)
    bear_div = [False] * len(bars)
    prev_bull_osc = prev_bull_price = None
    prev_bear_osc = prev_bear_price = None
    for i in range(len(bars)):
        low_pivot = pivotlow(wt1, i, 5, 5)
        if low_pivot is not None:
            current_osc = wt1[low_pivot]
            current_price = lows[low_pivot]
            bull_div[i] = (
                prev_bull_osc is not None
                and prev_bull_price is not None
                and current_price < prev_bull_price
                and current_osc > prev_bull_osc
            )
            prev_bull_osc = current_osc
            prev_bull_price = current_price
        high_pivot = pivothigh(wt1, i, 5, 5)
        if high_pivot is not None:
            current_osc = wt1[high_pivot]
            current_price = highs[high_pivot]
            bear_div[i] = (
                prev_bear_osc is not None
                and prev_bear_price is not None
                and current_price > prev_bear_price
                and current_osc < prev_bear_osc
            )
            prev_bear_osc = current_osc
            prev_bear_price = current_price

    bull_score = []
    for i in range(len(bars)):
        checks = [
            closes[i] > nz(ema1[i], math.inf),
            nz(ema1[i]) > nz(ema2[i]),
            nz(ema2[i]) > nz(ema3[i]),
            nz(ema3[i]) > nz(ema4[i]),
            nz(ema4[i]) > nz(ema5[i]),
            closes[i] > nz(ribbon_top[i], math.inf),
            closes[i] > nz(vwap_base[i], math.inf),
            nz(wt1[i]) > nz(wt2[i]),
            i > 0 and nz(wt1[i]) > nz(wt1[i - 1]),
            bull_cross[i] or (nz(wt1[i]) < -60 and i > 0 and nz(wt1[i]) > nz(wt1[i - 1])),
            nz(vwap_osc[i]) > 0,
            i > 0 and nz(vwap_osc[i]) > nz(vwap_osc[i - 1]),
            nz(mf_osc[i]) > 0,
            i > 0 and nz(mf_osc[i]) > nz(mf_osc[i - 1]),
            nz(rsi_centered[i]) > 0,
            i > 0 and nz(rsi_centered[i]) > nz(rsi_centered[i - 1]),
            nz(stoch_k[i]) > nz(stoch_d[i]),
            i > 0 and nz(stoch_k[i]) > nz(stoch_k[i - 1]),
            nz(macd[i]) > 0,
            i > 0 and nz(macd[i]) > nz(macd[i - 1]),
            nz(roc_value[i]) > 0,
            nz(cmo_value[i]) > 0,
            nz(cci_value[i]) > 0,
            nz(plus_di[i]) > nz(minus_di[i]),
            i > 0 and nz(adx[i]) > nz(adx[i - 1]) and nz(plus_di[i]) > nz(minus_di[i]),
            i > 0 and obv[i] > obv[i - 1],
            closes[i] > opens[i],
        ]
        penalty = [
            closes[i] < nz(ema1[i], -math.inf),
            nz(ema1[i]) < nz(ema2[i]) and nz(ema2[i]) < nz(ema3[i]),
            nz(wt1[i]) < nz(wt2[i]),
            nz(mf_osc[i]) < 0,
            nz(macd[i]) < 0,
        ]
        bull_score.append(sum(1 for item in checks if item) - sum(1 for item in penalty if item))

    score_series = [float(value) for value in bull_score]
    return {
        "atr": atr,
        "wt1": wt1,
        "wt2": wt2,
        "bull_cross": bull_cross,
        "bear_cross": bear_cross,
        "bull_dot": bull_dot,
        "bear_dot": bear_dot,
        "bull_div": bull_div,
        "bear_div": bear_div,
        "mf_osc": mf_osc,
        "vwap_base": vwap_base,
        "vwap_osc": vwap_osc,
        "rsi_centered": rsi_centered,
        "ema1": ema1,
        "ema3": ema3,
        "ema4": ema4,
        "ema5": ema5,
        "ema8": ema8,
        "ribbon_top": ribbon_top,
        "ribbon_bull": ribbon_bull,
        "ribbon_bear": ribbon_bear,
        "adx": adx,
        "score": bull_score,
        "score_long_cross": [i > 0 and score_series[i] >= 16.0 and score_series[i - 1] < 16.0 for i in range(len(bars))],
        "score_short_cross": [i > 0 and score_series[i] <= 8.0 and score_series[i - 1] > 8.0 for i in range(len(bars))],
    }


def signal_sets(bars: list[dict], ind: dict, allow_short: bool) -> tuple[list[bool], list[bool], list[bool], list[bool]]:
    long_entries = []
    short_entries = []
    long_exits = []
    short_exits = []
    for i, bar in enumerate(bars):
        close = bar["close"]
        trend_long = close > nz(ind["ema8"][i], math.inf) and nz(ind["ema1"][i]) > nz(ind["ema4"][i])
        trend_short = close < nz(ind["ema8"][i], -math.inf) and nz(ind["ema1"][i]) < nz(ind["ema4"][i])
        long_trigger = (
            (ind["bull_cross"][i] and nz(ind["wt1"][i]) < 0.0)
            or ind["bull_dot"][i]
            or ind["bull_div"][i]
            or ind["score_long_cross"][i]
        )
        short_trigger = (
            (ind["bear_cross"][i] and nz(ind["wt1"][i]) > -5.0)
            or ind["bear_dot"][i]
            or ind["bear_div"][i]
            or ind["score_short_cross"][i]
        )
        long_context = (
            trend_long
            and nz(ind["mf_osc"][i]) > -15.0
            and nz(ind["vwap_osc"][i]) > -10.0
            and nz(ind["rsi_centered"][i]) > -30.0
            and ind["score"][i] >= 16
            and nz(ind["adx"][i]) >= 14.0
        )
        short_context = (
            trend_short
            and nz(ind["mf_osc"][i]) < 15.0
            and nz(ind["vwap_osc"][i]) < 12.0
            and nz(ind["rsi_centered"][i]) < 30.0
            and ind["score"][i] <= 8
            and nz(ind["adx"][i]) >= 14.0
        )
        long_entries.append(long_trigger and long_context)
        short_entries.append(allow_short and short_trigger and short_context)
        long_exits.append(
            (i > 0 and ind["score"][i] < 6 and ind["score"][i - 1] >= 6)
            or (close < nz(ind["ema8"][i], -math.inf))
            or (nz(ind["ema1"][i]) < nz(ind["ema4"][i]) and nz(ind["wt1"][i]) < nz(ind["wt2"][i]))
        )
        short_exits.append(
            (i > 0 and ind["score"][i] >= 16 and ind["score"][i - 1] < 16)
            or (close > nz(ind["ema8"][i], math.inf))
            or (nz(ind["ema1"][i]) > nz(ind["ema4"][i]) and nz(ind["wt1"][i]) > nz(ind["wt2"][i]))
        )
    return long_entries, short_entries, long_exits, short_exits


def run_backtest(bars: list[dict], intraday: bool, allow_short: bool = False) -> dict:
    ind = build_indicators(bars, intraday=intraday)
    long_entries, short_entries, long_exits, short_exits = signal_sets(bars, ind, allow_short)

    equity = START_CAPITAL
    position = 0
    entry_price = 0.0
    entry_time: datetime | None = None
    pending: str | None = None
    last_entry_i = -10_000
    trades: list[dict] = []
    curve: list[dict] = []

    def close_position(i: int, fill_price: float, reason: str) -> None:
        nonlocal equity, position, entry_price, entry_time
        if position == 0:
            return
        gross = 1.0 + position * (fill_price - entry_price) / entry_price
        before = equity
        equity *= gross
        equity *= 1.0 - COMMISSION
        trades.append(
            {
                "entry_time": entry_time.isoformat() if entry_time else "",
                "exit_time": bars[i]["time"].isoformat(),
                "side": "long" if position > 0 else "short",
                "entry": entry_price,
                "exit": fill_price,
                "return_pct": (equity / before - 1.0) * 100.0,
                "reason": reason,
                "equity": equity,
            }
        )
        position = 0
        entry_price = 0.0
        entry_time = None

    def open_position(i: int, side: int) -> None:
        nonlocal equity, position, entry_price, entry_time, last_entry_i
        raw_open = bars[i]["open"]
        entry_price = raw_open * (1.0 + SLIPPAGE if side > 0 else 1.0 - SLIPPAGE)
        equity *= 1.0 - COMMISSION
        position = side
        entry_time = bars[i]["time"]
        last_entry_i = i

    for i in range(1, len(bars) - 1):
        if pending == "exit" and position != 0:
            fill = bars[i]["open"] * (1.0 - SLIPPAGE if position > 0 else 1.0 + SLIPPAGE)
            close_position(i, fill, "signal")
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

        if position != 0 and ind["atr"][i] is not None:
            if position > 0:
                stop = entry_price - ind["atr"][i] * 3.0
                target = entry_price + ind["atr"][i] * 12.0
                if bars[i]["low"] <= stop:
                    close_position(i, stop * (1.0 - SLIPPAGE), "stop")
                elif bars[i]["high"] >= target:
                    close_position(i, target * (1.0 - SLIPPAGE), "target")
            else:
                stop = entry_price + ind["atr"][i] * 3.0
                target = entry_price - ind["atr"][i] * 12.0
                if bars[i]["high"] >= stop:
                    close_position(i, stop * (1.0 + SLIPPAGE), "stop")
                elif bars[i]["low"] <= target:
                    close_position(i, target * (1.0 + SLIPPAGE), "target")

        mtm = equity
        if position != 0:
            mtm *= 1.0 + position * (bars[i]["close"] - entry_price) / entry_price
        curve.append({"time": bars[i]["time"], "equity": mtm})

        if position > 0 and long_exits[i]:
            pending = "exit"
        elif position < 0 and short_exits[i]:
            pending = "exit"
        elif position == 0 and i - last_entry_i > 4:
            if long_entries[i]:
                pending = "long"
            elif short_entries[i]:
                pending = "short"

    if position != 0:
        fill = bars[-1]["close"] * (1.0 - SLIPPAGE if position > 0 else 1.0 + SLIPPAGE)
        close_position(len(bars) - 1, fill, "final")

    return summarize(bars, trades, curve, equity)


def summarize(bars: list[dict], trades: list[dict], curve: list[dict], equity: float) -> dict:
    if not curve:
        return {}
    peak = curve[0]["equity"]
    max_dd = 0.0
    for point in curve:
        peak = max(peak, point["equity"])
        max_dd = min(max_dd, point["equity"] / peak - 1.0)
    wins = [trade for trade in trades if trade["return_pct"] > 0]
    losses = [trade for trade in trades if trade["return_pct"] <= 0]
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
    with open("backtest_output/backtest_results.json", "w", encoding="utf-8") as handle:
        json.dump(results, handle, indent=2)

    rows = []
    for market, modes in results.items():
        for mode, metrics in modes.items():
            row = {"market": market, "mode": mode}
            row.update({key: value for key, value in metrics.items() if key != "trades_detail"})
            rows.append(row)

    with open("backtest_output/backtest_summary.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    lines = [
        "# Fusion Cipher Local Backtest",
        "",
        f"Generated: {datetime.now(timezone.utc).isoformat(timespec='seconds')}",
        "",
        "Assumptions: next-bar-open signal fills, ATR stop/target checked intrabar, stop wins if stop and target both touch in one bar, 0.06% commission per side, 0.02% slippage per fill.",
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
    lines.append("")
    lines.append("Data sources: Binance spot klines for BTCUSDT; Yahoo Finance chart API for COMEX Gold Futures GC=F.")
    with open("backtest_output/backtest_report.md", "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines))


def main() -> None:
    start = iso_to_dt("2021-01-01")
    end = datetime.now(timezone.utc)

    btc = fetch_binance_klines("BTCUSDT", "4h", start, end)
    gold = fetch_yahoo_chart("GC=F", "1d", start, end)

    results = {
        "BTCUSDT Binance 4h": {
            "long_only": run_backtest(btc, intraday=True, allow_short=False),
            "long_short": run_backtest(btc, intraday=True, allow_short=True),
        },
        "GC=F Yahoo daily": {
            "long_only": run_backtest(gold, intraday=False, allow_short=False),
            "long_short": run_backtest(gold, intraday=False, allow_short=True),
        },
    }
    write_outputs(results)
    print(json.dumps({market: {mode: {k: v for k, v in metrics.items() if k != "trades_detail"} for mode, metrics in modes.items()} for market, modes in results.items()}, indent=2))


if __name__ == "__main__":
    main()
