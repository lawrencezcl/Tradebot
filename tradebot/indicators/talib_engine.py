from __future__ import annotations

import math
from typing import Any

import numpy as np
import pandas as pd
import talib

from tradebot.config import is_subminute_period, period_seconds
from tradebot.strategies.symbol_profiles import get_symbol_profile


def bars_to_dataframe(bars: list[dict[str, Any]]) -> pd.DataFrame:
    if not bars:
        return pd.DataFrame(columns=["time", "ts", "open", "high", "low", "close", "volume"])
    df = pd.DataFrame(bars)
    df["dt"] = pd.to_datetime(df["ts"], unit="s", utc=True)
    df = df.set_index("dt", drop=False)
    for col in ("open", "high", "low", "close", "volume"):
        df[col] = df[col].astype(float)
    for opt in ("upticks", "downticks", "delta", "ofi", "cvd", "vwap", "tick_intensity", "spread_bps"):
        if opt in df.columns:
            df[opt] = df[opt].astype(float)
    return df


def kalman_filter_1d(prices: np.ndarray, q: float = 1e-4, r: float = 1e-2) -> np.ndarray:
    """Zero-lag 1D Adaptive Kalman fair-value estimator for noisy tick/intraday series."""
    n = len(prices)
    est = np.empty(n, dtype=np.float64)
    if n == 0:
        return est
    x = float(prices[0])
    p = 1.0
    for i in range(n):
        z = float(prices[i])
        p = p + q
        k = p / (p + r)
        x = x + k * (z - x)
        p = (1.0 - k) * p
        est[i] = x
    return est


def compute_supertrend(
    high: np.ndarray,
    low: np.ndarray,
    close: np.ndarray,
    period: int = 10,
    mult: float = 2.2,
) -> tuple[np.ndarray, np.ndarray]:
    n = len(close)
    st = np.full(n, np.nan, dtype=np.float64)
    direction = np.ones(n, dtype=np.int8)
    if n < period + 2:
        return st, direction
    atr = talib.ATR(high, low, close, timeperiod=period)
    hl2 = (high + low) / 2.0
    upper = hl2 + mult * atr
    lower = hl2 - mult * atr
    for i in range(period, n):
        if np.isnan(atr[i]):
            continue
        if i == period or np.isnan(st[i - 1]):
            st[i] = lower[i]
            direction[i] = 1
            continue
        prev_st = st[i - 1]
        prev_dir = direction[i - 1]
        if prev_dir == 1:
            curr_lower = max(lower[i], prev_st)
            if close[i] < curr_lower:
                direction[i] = -1
                st[i] = upper[i]
            else:
                direction[i] = 1
                st[i] = curr_lower
        else:
            curr_upper = min(upper[i], prev_st)
            if close[i] > curr_upper:
                direction[i] = 1
                st[i] = lower[i]
            else:
                direction[i] = -1
                st[i] = curr_upper
    return st, direction


def compute_choppiness(high: np.ndarray, low: np.ndarray, close: np.ndarray, period: int = 14) -> np.ndarray:
    """Choppiness Index [0..100]: >50 = ranging/mean-reverting, <45 = strong directional trend."""
    if len(close) < period + 2:
        return np.full(len(close), 50.0, dtype=np.float64)
    tr = talib.TRANGE(high, low, close)
    tr_sum = pd.Series(tr).rolling(period).sum().to_numpy(dtype=np.float64)
    hh = pd.Series(high).rolling(period).max().to_numpy(dtype=np.float64)
    ll = pd.Series(low).rolling(period).min().to_numpy(dtype=np.float64)
    rng = np.maximum(hh - ll, 1e-12)
    chop = 100.0 * np.log10(np.maximum(tr_sum / rng, 1e-12)) / math.log10(period)
    return np.clip(np.nan_to_num(chop, nan=50.0), 0.0, 100.0)


def compute_ker(close: np.ndarray, period: int = 10) -> np.ndarray:
    """Kaufman Efficiency Ratio [0..1]: measures directional purity vs chop noise."""
    s = pd.Series(close)
    change = s.diff(period).abs()
    vol = s.diff().abs().rolling(period).sum().clip(lower=1e-12)
    return (change / vol).fillna(0.0).clip(0.0, 1.0).to_numpy(dtype=np.float64)


def compute_talib_indicators(
    df: pd.DataFrame,
    fast_ema: int = 9,
    slow_ema: int = 21,
    trend_ema: int = 50,
    period: str = "M5",
    symbol: str | None = None,
    kalman_q: float | None = None,
    kalman_r: float | None = None,
    supertrend_mult: float | None = None,
) -> pd.DataFrame:
    """Module 06 (Upgraded): TA-Lib + institutional high-win-rate microstructure indicators
    (1D Kalman Filter, Connors RSI(2/3), KAMA, KER, Choppiness Index, ATR SuperTrend,
    TTM Squeeze, Tick/Volume VWAP Z-Score, OFI & CVD) with per-symbol Walk-Forward calibration.
    """
    if df.empty or len(df) < 5:
        return df.copy()

    prof = get_symbol_profile(symbol) if symbol else None
    eff_st_mult = (
        float(supertrend_mult)
        if supertrend_mult is not None
        else (prof.supertrend_mult if prof is not None else 2.2)
    )
    eff_st_period = prof.supertrend_period if prof is not None else 10

    out = df.copy()
    close = out["close"].to_numpy(dtype=np.float64)
    high = out["high"].to_numpy(dtype=np.float64)
    low = out["low"].to_numpy(dtype=np.float64)
    volume = out["volume"].to_numpy(dtype=np.float64)
    n = len(close)

    # Horizon scale for S5 (6), S15 (2), S30 (1), M1+ (1) so sub-minute bars span > 3-10m fair value
    sec = period_seconds(period)
    scale = max(1, int(30 // max(sec, 5))) if is_subminute_period(period) else 1

    # Core TA-Lib indicators
    out["ema_fast"] = talib.EMA(close, timeperiod=max(2, int(fast_ema)))
    out["ema_slow"] = talib.EMA(close, timeperiod=max(3, int(slow_ema)))
    out["ema_trend"] = talib.EMA(close, timeperiod=max(5, int(trend_ema)))
    out["rsi"] = talib.RSI(close, timeperiod=14)
    out["rsi_2"] = talib.RSI(close, timeperiod=max(2, min(6, 2 * scale)))
    out["rsi_3"] = talib.RSI(close, timeperiod=max(3, min(9, 3 * scale)))
    macd, macd_signal, macd_hist = talib.MACD(close, fastperiod=12, slowperiod=26, signalperiod=9)
    out["macd"] = macd
    out["macd_signal"] = macd_signal
    out["macd_hist"] = macd_hist
    bb_upper, bb_mid, bb_lower = talib.BBANDS(close, timeperiod=20, nbdevup=2.0, nbdevdn=2.0)
    out["bb_upper"] = bb_upper
    out["bb_mid"] = bb_mid
    out["bb_lower"] = bb_lower
    band_width = np.where((bb_upper - bb_lower) > 1e-12, bb_upper - bb_lower, np.nan)
    out["bb_pct"] = (close - bb_lower) / band_width

    atr_p = min(max(14, 14 * scale), max(14, n // 4))
    out["atr"] = talib.ATR(high, low, close, timeperiod=atr_p)
    out["adx"] = talib.ADX(high, low, close, timeperiod=14)
    slowk, slowd = talib.STOCH(high, low, close, fastk_period=14, slowk_period=3, slowd_period=3)
    out["stoch_k"] = slowk
    out["stoch_d"] = slowd
    out["obv"] = talib.OBV(close, volume)
    out["roc_6"] = talib.ROC(close, timeperiod=6)
    out["linreg_slope"] = talib.LINEARREG_SLOPE(close, timeperiod=10)
    out["stddev_20"] = talib.STDDEV(close, timeperiod=20)

    # High-Win-Rate Institutional Indicators
    kama_p = min(max(14, 12 * scale), max(14, n // 4))
    out["kama"] = talib.KAMA(close, timeperiod=kama_p)
    out["ker"] = compute_ker(close, period=min(max(10, 8 * scale), max(10, n // 4)))
    out["chop"] = compute_choppiness(high, low, close, period=min(max(14, 10 * scale), max(14, n // 4)))

    st, st_dir = compute_supertrend(high, low, close, period=eff_st_period, mult=eff_st_mult)
    out["supertrend"] = st
    out["supertrend_dir"] = st_dir

    # 1D Adaptive Kalman Filter & Z-Score (calibrated per-symbol when available)
    base_q = float(kalman_q) if kalman_q is not None else (prof.kalman_q if prof is not None else 1e-4)
    base_r = float(kalman_r) if kalman_r is not None else (prof.kalman_r if prof is not None else 1e-2)
    q_kal = (min(base_q, 2e-5) / scale) if is_subminute_period(period) else base_q
    r_kal = (base_r * 2.0) if is_subminute_period(period) else base_r
    kal = kalman_filter_1d(close, q=q_kal, r=r_kal)
    out["kalman"] = kal
    kal_win = min(max(20, 24 * scale), max(20, n // 3))
    kal_diff = pd.Series(close - kal, index=out.index)
    kal_std = kal_diff.rolling(kal_win, min_periods=10).std().clip(lower=1e-9)
    out["kalman_z"] = (kal_diff / kal_std).fillna(0.0).clip(-5.0, 5.0)

    # TTM Squeeze (Bollinger inside Keltner Channel)
    kc_mid = pd.Series(talib.EMA(close, timeperiod=20), index=out.index)
    atr_s = out["atr"].bfill().fillna(0.0)
    kc_u = kc_mid + 1.5 * atr_s
    kc_l = kc_mid - 1.5 * atr_s
    out["squeeze_on"] = ((out["bb_upper"] < kc_u) & (out["bb_lower"] > kc_l)).fillna(False)
    out["squeeze_mom"] = talib.LINEARREG(
        (out["close"] - ((out["bb_mid"] + kc_mid) / 2.0).fillna(out["close"])).to_numpy(dtype=np.float64),
        timeperiod=12,
    )

    # Tick-Weighted or Rolling Volume VWAP & Z-Score
    if "vwap" not in out.columns or out["vwap"].isna().all():
        tp = (out["high"] + out["low"] + out["close"]) / 3.0
        vw_win = min(max(40, 30 * scale), max(20, n // 2))
        out["vwap"] = (
            (tp * out["volume"]).rolling(vw_win, min_periods=10).sum()
            / out["volume"].rolling(vw_win, min_periods=10).sum().clip(lower=1.0)
        ).bfill()
    out["vwap_z"] = ((out["close"] - out["vwap"]) / (atr_s * 1.4).clip(lower=1e-9)).fillna(0.0).clip(-5.0, 5.0)

    # Microstructure Order Flow Imbalance (OFI) & CVD Slope & Tick Intensity
    if "ofi" in out.columns:
        out["ofi_smooth"] = out["ofi"].rolling(max(2, scale), min_periods=1).mean().fillna(0.0)
        out["cvd_slope"] = out["cvd"].diff(max(2, scale * 2)).fillna(0.0)
    else:
        proxy_dir = pd.Series(np.sign(np.diff(close, prepend=close[0])), index=out.index)
        out["ofi"] = proxy_dir
        out["ofi_smooth"] = proxy_dir.rolling(4, min_periods=1).mean().fillna(0.0)
        out["cvd"] = (proxy_dir * out["volume"]).cumsum()
        out["cvd_slope"] = out["obv"].diff(3).fillna(0.0)

    if "tick_intensity" not in out.columns:
        out["tick_intensity"] = (
            out["volume"] / out["volume"].rolling(20, min_periods=5).mean().clip(lower=1.0)
        ).fillna(1.0)

    # Live Market Regime classification
    is_trend = (out["ker"] > 0.32) | (out["chop"] < 45.0) | (out["adx"].fillna(20.0) > 26.0)
    out["regime"] = np.where(is_trend, "TRENDING", "RANGING")
    return out


def compute_entanglement_map(
    candles_by_label: dict[str, pd.DataFrame],
    window: int = 80,
) -> dict[str, Any]:
    series_map: dict[str, pd.Series] = {}
    for label, df in candles_by_label.items():
        if df is not None and not df.empty and len(df) >= 20:
            s = df["close"].pct_change().dropna().tail(window)
            if len(s) >= 15:
                series_map[label] = s

    labels = list(series_map.keys())
    if len(labels) < 2:
        return {"nodes": [], "edges": [], "histogram": [], "avg_corr": 0.0}

    aligned = pd.DataFrame(series_map).dropna()
    if len(aligned) < 10:
        aligned = pd.DataFrame(series_map).fillna(0.0)
    corr_df = aligned.corr().fillna(0.0)

    nodes = []
    n = len(labels)
    for i, lbl in enumerate(labels):
        angle = (2.0 * np.pi * i / n) - np.pi / 2.0
        vol = float(aligned[lbl].std() * 100.0) if lbl in aligned else 0.1
        last_ret = float(aligned[lbl].iloc[-1] * 100.0) if len(aligned) else 0.0
        nodes.append(
            {
                "id": lbl,
                "angle": round(float(angle), 4),
                "volatility_pct": round(vol, 4),
                "last_ret_pct": round(last_ret, 4),
            }
        )

    edges = []
    corrs = []
    for i in range(n):
        for j in range(i + 1, n):
            c = float(corr_df.iloc[i, j])
            if np.isnan(c):
                c = 0.0
            corrs.append(abs(c))
            edges.append(
                {
                    "source": labels[i],
                    "target": labels[j],
                    "corr": round(c, 3),
                    "positive": c >= 0,
                }
            )

    hist = []
    if len(labels) >= 2 and len(aligned) >= 16:
        roll = aligned[labels[0]].rolling(12).corr(aligned[labels[1]]).dropna().tail(18)
        hist = [round(float(v), 3) for v in roll.tolist() if math.isfinite(v)]
    if not hist:
        hist = [round(e["corr"], 3) for e in edges]

    return {
        "nodes": nodes,
        "edges": edges,
        "histogram": hist,
        "avg_corr": round(float(np.mean(corrs)) if corrs else 0.0, 3),
    }
