from __future__ import annotations

import math
from datetime import datetime, timezone
from typing import Any

import numpy as np
import pandas as pd
import talib

from tradebot.config import short_symbol_label
from tradebot.indicators.talib_engine import compute_talib_indicators
from tradebot.strategies.symbol_profiles import get_symbol_profile


def _sf(val: Any, default: float = 0.0) -> float:
    try:
        f = float(val)
        return default if (math.isnan(f) or math.isinf(f)) else f
    except Exception:
        return default


def _detect_patterns(df: pd.DataFrame, ind: pd.DataFrame, digits: int) -> list[dict[str, Any]]:
    """Detect real candlestick, structural (BOS/CHoCH, Double Top/Bottom), FVG,
    liquidity sweep, and volatility compression patterns on live OHLCV bars.
    """
    patterns: list[dict[str, Any]] = []
    if df is None or df.empty or len(df) < 35:
        return patterns

    o = df["open"].to_numpy(dtype=np.float64)
    h = df["high"].to_numpy(dtype=np.float64)
    l = df["low"].to_numpy(dtype=np.float64)
    c = df["close"].to_numpy(dtype=np.float64)
    n = len(c)
    last_c = float(c[-1])
    atr = max(_sf(ind["atr"].iloc[-1], last_c * 0.001), 1e-6)

    # 1. TA-Lib Candlestick Pattern Recognition (last 3 bars)
    cdl_specs = [
        ("CDLENGULFING", "吞没形态", "Engulfing"),
        ("CDLHAMMER", "锤子线", "Hammer"),
        ("CDLSHOOTINGSTAR", "流星线", "Shooting Star"),
        ("CDLMORNINGSTAR", "启明星", "Morning Star"),
        ("CDLEVENINGSTAR", "黄昏星", "Evening Star"),
        ("CDLHARAMI", "孕线形态", "Harami"),
        ("CDLDOJI", "十字星变盘", "Doji Indecision"),
        ("CDLPIERCING", "刺透看涨", "Piercing Line"),
        ("CDLDARKCLOUDCOVER", "乌云盖顶", "Dark Cloud Cover"),
    ]
    for fn_name, zh_name, en_name in cdl_specs:
        fn = getattr(talib, fn_name, None)
        if fn is None:
            continue
        try:
            res = fn(o, h, l, c)
            # Check latest 2 closed/active bars
            val = int(res[-1]) if int(res[-1]) != 0 else int(res[-2])
            if val != 0:
                bias = "BULL" if val > 0 else ("BEAR" if val < 0 else "NEUTRAL")
                if fn_name == "CDLDOJI":
                    bias = "NEUTRAL"
                patterns.append(
                    {
                        "category": "CANDLE",
                        "name_zh": f"{'看涨' if bias == 'BULL' else ('看跌' if bias == 'BEAR' else '')}{zh_name}",
                        "name_en": f"{'Bullish ' if bias == 'BULL' else ('Bearish ' if bias == 'BEAR' else '')}{en_name}",
                        "bias": bias,
                        "strength": "HIGH" if abs(val) >= 100 and fn_name != "CDLDOJI" else "MEDIUM",
                        "level": round(last_c, digits),
                        "detail_zh": f"TA-Lib 检测到近两根K线形成{zh_name}信号 (强度 {val})",
                        "detail_en": f"TA-Lib detected {en_name} within last 2 bars (score {val})",
                    }
                )
        except Exception:
            pass

    # 2. Market Structure: Swing Highs / Swing Lows -> BOS / CHoCH
    win = min(60, n - 5)
    seg_h = h[-win:]
    seg_l = l[-win:]
    half = win // 2
    prev_sh = float(np.max(seg_h[:half]))
    curr_sh = float(np.max(seg_h[half:]))
    prev_sl = float(np.min(seg_l[:half]))
    curr_sl = float(np.min(seg_l[half:]))

    if last_c > prev_sh and curr_sl > prev_sl:
        patterns.append(
            {
                "category": "STRUCTURE",
                "name_zh": "多头结构突破 (Bullish BOS)",
                "name_en": "Bullish Break of Structure (BOS)",
                "bias": "BULL",
                "strength": "HIGH",
                "level": round(prev_sh, digits),
                "detail_zh": f"价格站稳前波段高点 {prev_sh:.{digits}f} 上方且低点抬升 ({prev_sl:.{digits}f} → {curr_sl:.{digits}f})",
                "detail_en": f"Price broke above prior swing high {prev_sh:.{digits}f} with higher low ({curr_sl:.{digits}f})",
            }
        )
    elif last_c < prev_sl and curr_sh < prev_sh:
        patterns.append(
            {
                "category": "STRUCTURE",
                "name_zh": "空头结构跌破 (Bearish BOS)",
                "name_en": "Bearish Break of Structure (BOS)",
                "bias": "BEAR",
                "strength": "HIGH",
                "level": round(prev_sl, digits),
                "detail_zh": f"价格有效跌破前波段低点 {prev_sl:.{digits}f} 且高点下移 ({prev_sh:.{digits}f} → {curr_sh:.{digits}f})",
                "detail_en": f"Price broke below prior swing low {prev_sl:.{digits}f} with lower high ({curr_sh:.{digits}f})",
            }
        )
    elif abs(curr_sh - prev_sh) <= atr * 0.45 and last_c < curr_sh - atr * 0.5:
        patterns.append(
            {
                "category": "CHART",
                "name_zh": "双顶阻力压制 (M顶雏形)",
                "name_en": "Double Top Resistance",
                "bias": "BEAR",
                "strength": "MEDIUM",
                "level": round(max(curr_sh, prev_sh), digits),
                "detail_zh": f"两次测试 {max(curr_sh, prev_sh):.{digits}f} 受阻回落，上方供应压力显著",
                "detail_en": f"Dual rejection near {max(curr_sh, prev_sh):.{digits}f} signals overhead supply",
            }
        )
    elif abs(curr_sl - prev_sl) <= atr * 0.45 and last_c > curr_sl + atr * 0.5:
        patterns.append(
            {
                "category": "CHART",
                "name_zh": "双底支撑企稳 (W底雏形)",
                "name_en": "Double Bottom Support",
                "bias": "BULL",
                "strength": "MEDIUM",
                "level": round(min(curr_sl, prev_sl), digits),
                "detail_zh": f"两次回踩 {min(curr_sl, prev_sl):.{digits}f} 获得买盘承接，底部支撑有效",
                "detail_en": f"Dual support hold near {min(curr_sl, prev_sl):.{digits}f} confirms demand floor",
            }
        )

    # 3. Liquidity Sweep (Stop-Hunt Wick Rejection in last 5 bars)
    recent_prev_h = float(np.max(h[-25:-5]))
    recent_prev_l = float(np.min(l[-25:-5]))
    last5_h = float(np.max(h[-5:]))
    last5_l = float(np.min(l[-5:]))
    if last5_h > recent_prev_h and last_c < recent_prev_h:
        patterns.append(
            {
                "category": "LIQUIDITY",
                "name_zh": "上方流动性扫损 (假突破回落)",
                "name_en": "Bearish Liquidity Sweep",
                "bias": "BEAR",
                "strength": "HIGH",
                "level": round(recent_prev_h, digits),
                "detail_zh": f"插针刺破前高 {recent_prev_h:.{digits}f} 后迅速收回下方，典型多头扫损陷阱",
                "detail_en": f"Wick swept above {recent_prev_h:.{digits}f} and closed back below — classic stop-hunt",
            }
        )
    elif last5_l < recent_prev_l and last_c > recent_prev_l:
        patterns.append(
            {
                "category": "LIQUIDITY",
                "name_zh": "下方流动性扫损 (假跌破反抽)",
                "name_en": "Bullish Liquidity Sweep",
                "bias": "BULL",
                "strength": "HIGH",
                "level": round(recent_prev_l, digits),
                "detail_zh": f"插针跌破前低 {recent_prev_l:.{digits}f} 后强势收回上方，买盘吸收显著",
                "detail_en": f"Wick swept below {recent_prev_l:.{digits}f} and reclaimed above — strong absorption",
            }
        )

    # 4. Fair Value Gap (FVG Imbalance in last 6 bars)
    for k in range(n - 1, max(n - 6, 2), -1):
        if l[k] > h[k - 2] + atr * 0.15:
            patterns.append(
                {
                    "category": "SMC",
                    "name_zh": "看涨失衡缺口 (Bullish FVG)",
                    "name_en": "Bullish Fair Value Gap (FVG)",
                    "bias": "BULL",
                    "strength": "MEDIUM",
                    "level": round(float((l[k] + h[k - 2]) / 2.0), digits),
                    "detail_zh": f"买方强势推升留下失衡区 [{h[k - 2]:.{digits}f} – {l[k]:.{digits}f}]，回踩可作为支撑",
                    "detail_en": f"Bullish imbalance zone [{h[k - 2]:.{digits}f} – {l[k]:.{digits}f}] acts as pullback magnet",
                }
            )
            break
        if h[k] < l[k - 2] - atr * 0.15:
            patterns.append(
                {
                    "category": "SMC",
                    "name_zh": "看跌失衡缺口 (Bearish FVG)",
                    "name_en": "Bearish Fair Value Gap (FVG)",
                    "bias": "BEAR",
                    "strength": "MEDIUM",
                    "level": round(float((h[k] + l[k - 2]) / 2.0), digits),
                    "detail_zh": f"卖方强势砸盘留下失衡区 [{h[k]:.{digits}f} – {l[k - 2]:.{digits}f}]，反弹易遇阻",
                    "detail_en": f"Bearish imbalance zone [{h[k]:.{digits}f} – {l[k - 2]:.{digits}f}] acts as resistance",
                }
            )
            break

    # 5. TTM Volatility Squeeze & Channel Breakout
    sq_on = bool(ind["squeeze_on"].iloc[-1]) if "squeeze_on" in ind else False
    sq_mom = _sf(ind["squeeze_mom"].iloc[-1], 0.0) if "squeeze_mom" in ind else 0.0
    if sq_on:
        patterns.append(
            {
                "category": "VOLATILITY",
                "name_zh": "TTM 波动率压缩蓄势 (Squeeze)",
                "name_en": "TTM Volatility Squeeze",
                "bias": "BULL" if sq_mom > 0 else ("BEAR" if sq_mom < 0 else "NEUTRAL"),
                "strength": "MEDIUM",
                "level": round(last_c, digits),
                "detail_zh": f"布林带收口进入肯特纳通道内部，即将爆发方向性突破（动量 {'偏多' if sq_mom >= 0 else '偏空'}）",
                "detail_en": f"Bollinger contracted inside Keltner channel — imminent breakout ({'bullish' if sq_mom >= 0 else 'bearish'} bias)",
            }
        )

    bb_pct = _sf(ind["bb_pct"].iloc[-1], 0.5) if "bb_pct" in ind else 0.5
    if bb_pct > 1.02:
        patterns.append(
            {
                "category": "BAND",
                "name_zh": "布林上轨超买突破",
                "name_en": "Upper Bollinger Band Extension",
                "bias": "BEAR",
                "strength": "MEDIUM",
                "level": round(_sf(ind["bb_upper"].iloc[-1], last_c), digits),
                "detail_zh": f"价格偏离布林上轨 (%B={bb_pct:.2f})，警惕短线均值回归回撤",
                "detail_en": f"Price extended above upper band (%B={bb_pct:.2f}) — watch mean-reversion pullback",
            }
        )
    elif bb_pct < -0.02:
        patterns.append(
            {
                "category": "BAND",
                "name_zh": "布林下轨超卖反抽",
                "name_en": "Lower Bollinger Band Extension",
                "bias": "BULL",
                "strength": "MEDIUM",
                "level": round(_sf(ind["bb_lower"].iloc[-1], last_c), digits),
                "detail_zh": f"价格刺穿布林下轨 (%B={bb_pct:.2f})，存在短线超卖反弹动能",
                "detail_en": f"Price stretched below lower band (%B={bb_pct:.2f}) — oversold snapback potential",
            }
        )

    # Deduplicate by name_en & return top 6 strongest
    seen: set[str] = set()
    uniq = []
    for p in patterns:
        if p["name_en"] not in seen:
            seen.add(p["name_en"])
            uniq.append(p)
    return uniq[:6]


def _score_timeframe(
    df: pd.DataFrame,
    period: str,
    symbol: str,
    digits: int,
    overlays: dict[str, float | None] | None = None,
) -> dict[str, Any]:
    """Evaluate a single timeframe (e.g. M5 short-term or H1 medium-term):
    returns full indicator matrix, detected patterns, key S/R levels, and calibrated bull/bear probabilities.
    """
    if df is None or df.empty or len(df) < 30:
        return {
            "period": period,
            "available": False,
            "bull_prob": 34.0,
            "bear_prob": 33.0,
            "neutral_prob": 33.0,
            "bias": "NEUTRAL",
            "regime": "RANGING",
            "atr": 0.0,
            "close": 0.0,
            "indicators": [],
            "patterns": [],
            "levels": {},
        }

    ind = compute_talib_indicators(df, period=period, symbol=symbol)
    last = ind.iloc[-1]
    prev = ind.iloc[-2] if len(ind) >= 2 else last
    close = _sf(last["close"])
    atr = max(_sf(last.get("atr"), close * 0.001), 1e-6)
    ema9 = _sf(last.get("ema_fast"), close)
    ema21 = _sf(last.get("ema_slow"), close)
    ema50 = _sf(last.get("ema_trend"), close)
    kama = _sf(last.get("kama"), close)
    st_dir = int(_sf(last.get("supertrend_dir"), 1))
    st_val = _sf(last.get("supertrend"), close)
    rsi2 = _sf(last.get("rsi_2"), 50.0)
    rsi14 = _sf(last.get("rsi"), 50.0)
    macd_h = _sf(last.get("macd_hist"), 0.0)
    macd_h_prev = _sf(prev.get("macd_hist"), 0.0)
    adx = _sf(last.get("adx"), 20.0)
    ker = _sf(last.get("ker"), 0.25)
    chop = _sf(last.get("chop"), 50.0)
    kal_z = _sf(last.get("kalman_z"), 0.0)
    vwap = _sf(last.get("vwap"), close)
    vwap_z = _sf(last.get("vwap_z"), 0.0)
    ofi = _sf(last.get("ofi_smooth"), 0.0)
    cvd_s = _sf(last.get("cvd_slope"), 0.0)
    stoch_k = _sf(last.get("stoch_k"), 50.0)
    regime = str(last.get("regime", "RANGING"))

    # MT5 chart custom overlay alignment if present
    ov = overlays or {}
    mt5_st = ov.get("supertrend")
    mt5_poc = ov.get("chip_peak")

    # Component directional votes [-1.0 .. +1.0]
    ema_score = (
        (0.45 if ema9 > ema21 else -0.45)
        + (0.35 if close > ema50 else -0.35)
        + (0.20 if close > kama else -0.20)
    )
    st_score = 0.85 if st_dir > 0 else -0.85
    if mt5_st:
        st_score = 0.5 * st_score + (0.5 if close > mt5_st else -0.5)

    macd_score = (0.55 if macd_h > 0 else -0.55) + (0.35 if macd_h > macd_h_prev else -0.35)
    rsi14_score = max(-1.0, min(1.0, (rsi14 - 50.0) / 22.0))
    # Mean-reversion pull when ranging & extreme
    mr_score = 0.0
    if regime == "RANGING" or chop >= 48.0:
        if kal_z < -1.3 or rsi2 < 20:
            mr_score = 0.80
        elif kal_z > 1.3 or rsi2 > 80:
            mr_score = -0.80
    else:
        mr_score = max(-0.6, min(0.6, kal_z * 0.25))

    flow_score = max(-1.0, min(1.0, ofi * 0.7 + (0.3 if cvd_s > 0 else (-0.3 if cvd_s < 0 else 0.0))))

    patterns = _detect_patterns(df, ind, digits)
    pat_score = 0.0
    for p in patterns:
        w = 0.35 if p["strength"] == "HIGH" else 0.20
        if p["bias"] == "BULL":
            pat_score += w
        elif p["bias"] == "BEAR":
            pat_score -= w
    pat_score = max(-1.0, min(1.0, pat_score))

    # Weighted composite directional index [-1 .. +1]
    if regime == "TRENDING":
        raw_edge = (
            0.28 * ema_score
            + 0.24 * st_score
            + 0.16 * macd_score
            + 0.12 * flow_score
            + 0.12 * pat_score
            + 0.08 * rsi14_score
        )
    else:
        raw_edge = (
            0.26 * mr_score
            + 0.20 * flow_score
            + 0.18 * pat_score
            + 0.16 * st_score
            + 0.10 * ema_score
            + 0.10 * macd_score
        )

    # Convert to calibrated Bull / Bear / Neutral probabilities summing to 100%
    conviction = min(0.92, abs(raw_edge) * (1.15 if adx > 24 else 0.95))
    neutral_prob = round(max(8.0, min(48.0, (1.0 - conviction) * 44.0)), 1)
    rem = 100.0 - neutral_prob
    bull_share = 1.0 / (1.0 + math.exp(-raw_edge * 3.2))
    bull_prob = round(rem * bull_share, 1)
    bear_prob = round(max(0.0, 100.0 - neutral_prob - bull_prob), 1)

    if bull_prob - bear_prob >= 10.0:
        bias = "BULL"
    elif bear_prob - bull_prob >= 10.0:
        bias = "BEAR"
    else:
        bias = "NEUTRAL"

    # Key Support & Resistance levels
    look = min(80, len(df))
    swing_hi = float(df["high"].tail(look).max())
    swing_lo = float(df["low"].tail(look).min())
    pivot = (swing_hi + swing_lo + close) / 3.0
    r1 = round(min(swing_hi, close + atr * 1.6), digits)
    r2 = round(max(swing_hi, close + atr * 2.8), digits)
    s1 = round(max(swing_lo, close - atr * 1.6), digits)
    s2 = round(min(swing_lo, close - atr * 2.8), digits)

    def sig_lbl(v: float) -> str:
        return "BULL" if v > 0.15 else ("BEAR" if v < -0.15 else "NEUTRAL")

    indicators = [
        {
            "group": "TREND",
            "name": "EMA 9 / 21 / 50",
            "value": f"{ema9:.{digits}f} / {ema21:.{digits}f}",
            "signal": sig_lbl(ema_score),
        },
        {
            "group": "TREND",
            "name": "SuperTrend",
            "value": f"{(mt5_st or st_val):.{digits}f} ({'UP' if st_dir > 0 else 'DN'})",
            "signal": "BULL" if st_dir > 0 else "BEAR",
        },
        {
            "group": "TREND",
            "name": "ADX / KER",
            "value": f"ADX {adx:.1f} · KER {ker:.2f}",
            "signal": "BULL" if (adx > 25 and ema_score > 0) else ("BEAR" if (adx > 25 and ema_score < 0) else "NEUTRAL"),
        },
        {
            "group": "MOMENTUM",
            "name": "RSI(14) / RSI(2)",
            "value": f"{rsi14:.1f} / {rsi2:.0f}",
            "signal": "BULL" if (rsi2 < 20 or rsi14 > 58) else ("BEAR" if (rsi2 > 80 or rsi14 < 42) else "NEUTRAL"),
        },
        {
            "group": "MOMENTUM",
            "name": "MACD Hist / Stoch",
            "value": f"{macd_h:+.3f} · K={stoch_k:.0f}",
            "signal": sig_lbl(macd_score),
        },
        {
            "group": "VOLATILITY",
            "name": "Kalman Z / CHOP",
            "value": f"Z {kal_z:+.2f}σ · CHOP {chop:.0f}",
            "signal": sig_lbl(mr_score),
        },
        {
            "group": "FLOW",
            "name": "VWAP Z / OFI",
            "value": f"VZ {vwap_z:+.2f} · OFI {ofi:+.2f}",
            "signal": sig_lbl(flow_score),
        },
    ]

    return {
        "period": period,
        "available": True,
        "bull_prob": bull_prob,
        "bear_prob": bear_prob,
        "neutral_prob": neutral_prob,
        "bias": bias,
        "regime": regime,
        "atr": round(atr, digits + 1),
        "close": round(close, digits),
        "adx": round(adx, 1),
        "ker": round(ker, 2),
        "chop": round(chop, 1),
        "rsi_14": round(rsi14, 1),
        "rsi_2": round(rsi2, 1),
        "kalman_z": round(kal_z, 2),
        "ofi": round(ofi, 2),
        "supertrend": round(mt5_st or st_val, digits),
        "supertrend_dir": st_dir,
        "chip_peak": round(mt5_poc, digits) if mt5_poc else None,
        "vwap": round(vwap, digits),
        "indicators": indicators,
        "patterns": patterns,
        "levels": {
            "r2": r2,
            "r1": r1,
            "pivot": round(pivot, digits),
            "s1": s1,
            "s2": s2,
            "poc": round(mt5_poc, digits) if mt5_poc else None,
        },
    }


def _build_horizon_plan(
    symbol: str,
    horizon_id: str,
    tf_eval: dict[str, Any],
    digits: int,
    equity_usd: float,
    risk_pct: float,
    unit_usd: float,
    vol_min: float,
    vol_step: float,
    sl_mult: float,
    tp_mult: float,
    be_r: float,
) -> dict[str, Any]:
    close = _sf(tf_eval.get("close"))
    atr = max(_sf(tf_eval.get("atr")), close * 0.0008, 1e-6)
    bias = tf_eval.get("bias", "NEUTRAL")
    bull = _sf(tf_eval.get("bull_prob"), 50.0)
    bear = _sf(tf_eval.get("bear_prob"), 50.0)
    side = "buy" if bull >= bear else "sell"
    edge_prob = max(bull, bear)

    sl_d = atr * sl_mult
    tp1_d = sl_d * max(1.0, be_r)
    tp2_d = atr * tp_mult
    tp3_d = atr * (tp_mult * 1.45)

    if side == "buy":
        entry_lo = round(close - atr * 0.25, digits)
        entry_hi = round(close + atr * 0.10, digits)
        sl = round(close - sl_d, digits)
        tp1 = round(close + tp1_d, digits)
        tp2 = round(close + tp2_d, digits)
        tp3 = round(close + tp3_d, digits)
    else:
        entry_lo = round(close - atr * 0.10, digits)
        entry_hi = round(close + atr * 0.25, digits)
        sl = round(close + sl_d, digits)
        tp1 = round(close - tp1_d, digits)
        tp2 = round(close - tp2_d, digits)
        tp3 = round(close - tp3_d, digits)

    target_risk = max(equity_usd, 100.0) * max(risk_pct, 0.005)
    raw_lot = target_risk / max(sl_d * max(unit_usd, 1e-6), 1e-6)
    stepped = max(vol_min, round(math.floor(raw_lot / max(vol_step, 1e-6)) * vol_step, 2))
    risk_usd = round(stepped * sl_d * unit_usd, 2)
    tp2_usd = round(stepped * tp2_d * unit_usd, 2)
    rr = round(tp2_d / max(sl_d, 1e-9), 2)

    if bias == "NEUTRAL" or edge_prob < 48.0:
        action = "WAIT"
        conf = "C"
    elif edge_prob >= 62.0:
        action = "LONG" if side == "buy" else "SHORT"
        conf = "A+"
    elif edge_prob >= 54.0:
        action = "LONG" if side == "buy" else "SHORT"
        conf = "A"
    else:
        action = "LONG" if side == "buy" else "SHORT"
        conf = "B"

    inv_zh = (
        f"若K线收盘有效跌破 {sl:.{digits}f}（或 SuperTrend 翻空）则计划失效"
        if side == "buy"
        else f"若K线收盘有效站上 {sl:.{digits}f}（或 SuperTrend 翻多）则计划失效"
    )
    inv_en = (
        f"Invalidated on bar close below {sl:.{digits}f} or bearish SuperTrend flip"
        if side == "buy"
        else f"Invalidated on bar close above {sl:.{digits}f} or bullish SuperTrend flip"
    )

    return {
        "horizon": horizon_id,
        "period": tf_eval.get("period", "M5"),
        "action": action,
        "side": side,
        "confidence": conf,
        "bull_prob": bull,
        "bear_prob": bear,
        "entry_zone": f"{entry_lo:.{digits}f} – {entry_hi:.{digits}f}",
        "entry_ref": round(close, digits),
        "sl_price": sl,
        "tp1_price": tp1,
        "tp2_price": tp2,
        "tp3_price": tp3,
        "lot_size": stepped,
        "risk_usd": risk_usd,
        "reward_usd": tp2_usd,
        "rr_ratio": rr,
        "be_trigger_r": be_r,
        "invalidation_zh": inv_zh,
        "invalidation_en": inv_en,
    }


def analyze_open_positions(
    open_positions: list[dict[str, Any]],
    equity_usd: float,
    tf_eval_by_sym: dict[str, dict[str, Any]],
    unit_usd_by_sym: dict[str, float],
    digits_by_sym: dict[str, int],
) -> dict[str, Any]:
    """Deep quantitative audit & actionable advice for every open live MT5 position."""
    eq = max(float(equity_usd or 0.0), 100.0)
    advisories: list[dict[str, Any]] = []
    total_pnl = 0.0
    total_1atr_risk = 0.0
    no_sl_count = 0
    danger_count = 0

    for pos in open_positions:
        sym = str(pos.get("symbol") or "")
        ticket = int(pos.get("ticket") or 0)
        side = str(pos.get("side") or "buy").lower()
        vol = float(pos.get("volume") or 0.0)
        entry = float(pos.get("entry_price") or 0.0)
        cur = float(pos.get("current_price") or entry)
        sl = float(pos.get("sl_price") or 0.0)
        tp = float(pos.get("tp_price") or 0.0)
        pnl = float(pos.get("unrealized_pnl_usd") or 0.0)
        total_pnl += pnl

        dig = digits_by_sym.get(sym, 2)
        unit_v = max(unit_usd_by_sym.get(sym, 1.0), 1e-6)
        ev = tf_eval_by_sym.get(sym, {})
        m5 = ev.get("short_term", {})
        h1 = ev.get("medium_term", {})
        prof = get_symbol_profile(sym)

        atr = max(_sf(m5.get("atr")), _sf(h1.get("atr")) * 0.4, cur * 0.0012, 1e-6)
        sl_m = prof.sl_atr_mult if prof else 1.6
        tp_m = prof.tp_atr_mult if prof else 2.4
        be_r = prof.be_trigger_r if prof else 1.0

        one_atr_usd = round(vol * atr * unit_v, 2)
        one_atr_pct = round((one_atr_usd / eq) * 100.0, 2)
        total_1atr_risk += one_atr_usd
        pnl_pct = round((pnl / eq) * 100.0, 2)

        # Suggested protective SL & TP1/TP2 based on live ATR & structure
        if side == "buy":
            sug_sl = round(min(cur, entry) - atr * sl_m, dig)
            sug_be = round(entry + atr * 0.1, dig)
            sug_tp1 = round(entry + atr * sl_m * max(1.0, be_r), dig)
            sug_tp2 = round(entry + atr * tp_m, dig)
            price_r = (cur - entry) / max(atr * sl_m, 1e-6)
        else:
            sug_sl = round(max(cur, entry) + atr * sl_m, dig)
            sug_be = round(entry - atr * 0.1, dig)
            sug_tp1 = round(entry - atr * sl_m * max(1.0, be_r), dig)
            sug_tp2 = round(entry - atr * tp_m, dig)
            price_r = (entry - cur) / max(atr * sl_m, 1e-6)

        has_sl = sl > 0 and ((side == "buy" and sl < cur) or (side == "sell" and sl > cur))
        if not has_sl:
            no_sl_count += 1

        # Alignment with M5 & H1 technical bias
        want = "BULL" if side == "buy" else "BEAR"
        m5_bias = m5.get("bias", "NEUTRAL")
        h1_bias = h1.get("bias", "NEUTRAL")
        m5_aligned = m5_bias == want
        h1_aligned = h1_bias == want
        m5_against = (m5_bias != "NEUTRAL") and (m5_bias != want)
        h1_against = (h1_bias != "NEUTRAL") and (h1_bias != want)

        # Compute Position Health Score (0..100)
        health = 72
        if not has_sl:
            health -= 28
        if one_atr_pct > 4.0:
            health -= 22
        elif one_atr_pct > 2.0:
            health -= 10
        if m5_aligned:
            health += 10
        if h1_aligned:
            health += 12
        if m5_against:
            health -= 12
        if h1_against:
            health -= 15
        if pnl_pct < -2.0:
            health -= 12
        elif pnl_pct > 1.0:
            health += 8
        health = max(5, min(98, int(health)))

        # Decide concrete recommendation
        reasons_zh: list[str] = []
        reasons_en: list[str] = []

        if not has_sl:
            reasons_zh.append(f"该持仓当前【未设置止损 SL】，裸奔风险极高，建议立即补设 SL @ {sug_sl:.{dig}f}")
            reasons_en.append(f"NO STOP LOSS detected — unprotected downside. Set SL @ {sug_sl:.{dig}f} immediately")

        if one_atr_pct >= 2.5:
            reasons_zh.append(
                f"当前仓位 {vol} 手过重：仅 1 倍 M5 ATR 波动即造成 ${one_atr_usd:.2f}（占净值 {one_atr_pct:.1f}%），远超小账户 1.5% 单笔风控红线"
            )
            reasons_en.append(
                f"Oversized position ({vol} lot): a single 1-ATR move swings ${one_atr_usd:.2f} ({one_atr_pct:.1f}% equity), exceeding 1.5% small-account risk budget"
            )
        else:
            reasons_zh.append(f"仓位波动可控（1-ATR ≈ ${one_atr_usd:.2f} / 净值 {one_atr_pct:.1f}%）")
            reasons_en.append(f"Position sizing healthy (1-ATR ≈ ${one_atr_usd:.2f} / {one_atr_pct:.1f}% equity)")

        if m5_aligned and h1_aligned:
            reasons_zh.append(f"短线 M5({m5_bias}) 与中线 H1({h1_bias}) 均与持仓方向共振，顺势优势显著")
            reasons_en.append(f"Both short-term M5 ({m5_bias}) and medium-term H1 ({h1_bias}) align with position direction")
        elif m5_against and h1_against:
            reasons_zh.append(f"警惕：短线 M5({m5_bias}) 与中线 H1({h1_bias}) 双周期背离持仓方向，属于逆势单")
            reasons_en.append(f"Warning: counter-trend against both M5 ({m5_bias}) and H1 ({h1_bias})")
        else:
            reasons_zh.append(f"多周期存在分歧（M5: {m5_bias} / H1: {h1_bias}），建议严格止损并逢高分批落袋")
            reasons_en.append(f"Mixed MTF signals (M5: {m5_bias} / H1: {h1_bias}) — tighten stop and scale out on strength")

        if one_atr_pct >= 3.5 and (m5_against or pnl < 0):
            action = "REDUCE_OR_CLOSE"
            action_zh = "重仓/逆势 · 建议减仓或止损"
            action_en = "OVERSIZED / COUNTER-TREND · REDUCE"
            risk_grade = "CRITICAL"
            danger_count += 1
        elif not has_sl:
            action = "ADD_STOP_LOSS"
            action_zh = "高危无止损 · 立即补设 SL"
            action_en = "NO SL · ADD PROTECTIVE STOP"
            risk_grade = "DANGER"
            danger_count += 1
        elif price_r >= be_r:
            action = "PARTIAL_AND_BE"
            action_zh = "盈利达标 · 减半锁盈并移保本"
            action_en = "IN PROFIT · TAKE 50% & MOVE TO BE"
            risk_grade = "HEALTHY"
        elif m5_against and h1_against:
            action = "REDUCE_OR_CLOSE"
            action_zh = "双周期逆势 · 建议择机平仓"
            action_en = "COUNTER-TREND · CONSIDER EXIT"
            risk_grade = "DANGER"
            danger_count += 1
        else:
            action = "HOLD_AND_TRAIL"
            action_zh = "结构健康 · 持有并按 ATR 追踪"
            action_en = "ALIGNED · HOLD & TRAIL ATR"
            risk_grade = "HEALTHY" if health >= 65 else "WATCH"

        advisories.append(
            {
                "ticket": ticket,
                "symbol": sym,
                "side": side,
                "volume": vol,
                "entry_price": round(entry, dig),
                "current_price": round(cur, dig),
                "sl_price": round(sl, dig) if sl > 0 else 0.0,
                "tp_price": round(tp, dig) if tp > 0 else 0.0,
                "unrealized_pnl_usd": round(pnl, 2),
                "pnl_pct": pnl_pct,
                "r_multiple": round(price_r, 2),
                "has_sl": has_sl,
                "one_atr_usd": one_atr_usd,
                "one_atr_pct": one_atr_pct,
                "health_score": health,
                "risk_grade": risk_grade,
                "action": action,
                "action_zh": action_zh,
                "action_en": action_en,
                "m5_bias": m5_bias,
                "h1_bias": h1_bias,
                "suggested_sl": sug_be if (price_r >= be_r and has_sl) else sug_sl,
                "suggested_tp1": sug_tp1,
                "suggested_tp2": sug_tp2,
                "reasons_zh": reasons_zh,
                "reasons_en": reasons_en,
            }
        )

    port_1atr_pct = round((total_1atr_risk / eq) * 100.0, 2)
    if not advisories:
        port_status = "FLAT"
        summary_zh = "当前空仓，资金安全无敞口。可按上方短/中线 AI 交易计划等待高共振入场点。"
        summary_en = "Account is flat with zero open exposure. Wait for high-confluence setups from the AI plans above."
    elif danger_count > 0 or port_1atr_pct > 5.0:
        port_status = "HIGH_RISK"
        summary_zh = (
            f"检测到 {len(advisories)} 笔实盘持仓（总浮盈 {total_pnl:+.2f} USD），其中 {no_sl_count} 笔未设止损、"
            f"组合 1-ATR 波动敞口高达 ${total_1atr_risk:.2f}（占净值 {port_1atr_pct:.1f}%）。强烈建议立即补设保护止损并控制总仓位！"
        )
        summary_en = (
            f"{len(advisories)} live positions ({total_pnl:+.2f} USD PnL): {no_sl_count} missing SL, "
            f"combined 1-ATR swing is ${total_1atr_risk:.2f} ({port_1atr_pct:.1f}% equity). Add protective stops and trim exposure immediately."
        )
    else:
        port_status = "HEALTHY"
        summary_zh = f"当前 {len(advisories)} 笔实盘持仓整体受控（总浮盈 {total_pnl:+.2f} USD · 1-ATR 敞口 {port_1atr_pct:.1f}%），继续按保本与 ATR 追踪策略持有。"
        summary_en = f"{len(advisories)} live positions well-controlled ({total_pnl:+.2f} USD PnL · {port_1atr_pct:.1f}% 1-ATR exposure). Continue trailing."

    return {
        "count": len(advisories),
        "status": port_status,
        "total_pnl_usd": round(total_pnl, 2),
        "total_1atr_usd": round(total_1atr_risk, 2),
        "total_1atr_pct": port_1atr_pct,
        "no_sl_count": no_sl_count,
        "summary_zh": summary_zh,
        "summary_en": summary_en,
        "positions": advisories,
    }


def build_ai_market_report(
    symbol: str,
    df_short: pd.DataFrame,
    df_medium: pd.DataFrame,
    digits: int,
    equity_usd: float,
    risk_pct: float,
    unit_usd: float,
    symbol_spec: dict[str, Any],
    overlays: dict[str, float | None] | None = None,
    champion_meta: dict[str, Any] | None = None,
    short_period: str = "M5",
    medium_period: str = "H1",
) -> dict[str, Any]:
    """Build complete multi-horizon AI technical analysis report (Short-Term + Medium-Term,
    Chart Patterns, Full Indicator Matrix, Bull/Bear Probabilities, Dual Trade Plans).
    """
    short_eval = _score_timeframe(df_short, short_period, symbol, digits, overlays=overlays)
    med_eval = _score_timeframe(df_medium, medium_period, symbol, digits, overlays=overlays)

    # Composite probability (45% Short-Term + 55% Medium-Term when H1 available)
    if med_eval["available"] and short_eval["available"]:
        comp_bull = round(short_eval["bull_prob"] * 0.45 + med_eval["bull_prob"] * 0.55, 1)
        comp_bear = round(short_eval["bear_prob"] * 0.45 + med_eval["bear_prob"] * 0.55, 1)
        comp_neut = round(max(0.0, 100.0 - comp_bull - comp_bear), 1)
    elif short_eval["available"]:
        comp_bull, comp_bear, comp_neut = short_eval["bull_prob"], short_eval["bear_prob"], short_eval["neutral_prob"]
    else:
        comp_bull, comp_bear, comp_neut = med_eval["bull_prob"], med_eval["bear_prob"], med_eval["neutral_prob"]

    if comp_bull - comp_bear >= 10.0:
        comp_bias = "BULL"
    elif comp_bear - comp_bull >= 10.0:
        comp_bias = "BEAR"
    else:
        comp_bias = "NEUTRAL"

    prof = get_symbol_profile(symbol)
    vmin = float(symbol_spec.get("volume_min") or 0.01)
    vstep = float(symbol_spec.get("volume_step") or 0.01)
    sl_m = prof.sl_atr_mult if prof else 1.6
    tp_m = prof.tp_atr_mult if prof else 2.4
    be_r = prof.be_trigger_r if prof else 1.0

    short_plan = _build_horizon_plan(
        symbol, "SHORT_TERM", short_eval, digits, equity_usd, risk_pct, unit_usd, vmin, vstep, sl_m, tp_m, be_r
    )
    med_plan = _build_horizon_plan(
        symbol, "MEDIUM_TERM", med_eval if med_eval["available"] else short_eval, digits, equity_usd, risk_pct, unit_usd, vmin, vstep, sl_m * 1.15, tp_m * 1.25, 1.0
    )

    # Combine detected patterns with timeframe tags
    combined_patterns = []
    for p in short_eval.get("patterns", []):
        combined_patterns.append({**p, "tf": short_period})
    for p in med_eval.get("patterns", []):
        combined_patterns.append({**p, "tf": medium_period})

    aligned = short_eval["bias"] == med_eval["bias"] and short_eval["bias"] != "NEUTRAL"
    cmeta = champion_meta or {}
    champ_name = str(cmeta.get("alpha_name") or (prof.primary_alpha_m5 if prof else "Kalman_RSI2_MeanRev"))
    champ_wr = _sf(cmeta.get("win_rate_pct"), prof.wf_m5_oos_wr if prof else 65.0)

    bias_zh = "偏多看涨" if comp_bias == "BULL" else ("偏空看跌" if comp_bias == "BEAR" else "多空均衡震荡")
    bias_en = "Bullish Bias" if comp_bias == "BULL" else ("Bearish Bias" if comp_bias == "BEAR" else "Neutral / Range-Bound")

    narrative_zh = (
        f"【{symbol} AI 深度研判】综合判定为「{bias_zh}」（多头 {comp_bull}% / 空头 {comp_bear}% / 观望 {comp_neut}%）。"
        f"短线 {short_period} 处于{('趋势态' if short_eval['regime'] == 'TRENDING' else '震荡态')}（偏多 {short_eval['bull_prob']}% vs 偏空 {short_eval['bear_prob']}%，Kalman Z={short_eval['kalman_z']:+.2f}σ，OFI={short_eval['ofi']:+.2f}）；"
        f"中线 {medium_period} 呈 {med_eval['bias']} 格局（偏多 {med_eval['bull_prob']}% vs 偏空 {med_eval['bear_prob']}%，ADX={med_eval['adx']}）。"
        f"{'短中周期方向高度共振，可优先执行顺势计划。' if aligned else '短中周期存在一定分歧，建议轻仓或等待回踩关键支撑/阻力位再出手。'}"
        f"当前激活冠军引擎 {champ_name}（胜率 {champ_wr:.1f}%），建议严格执行 TP1(+{be_r}R) 减半保本策略。"
    )
    narrative_en = (
        f"[{symbol} AI Synthesis] Composite verdict: {bias_en} (Bull {comp_bull}% / Bear {comp_bear}% / Neutral {comp_neut}%). "
        f"Short-term {short_period} is {short_eval['regime']} (Bull {short_eval['bull_prob']}% vs Bear {short_eval['bear_prob']}%, KalZ {short_eval['kalman_z']:+.2f}σ, OFI {short_eval['ofi']:+.2f}); "
        f"Medium-term {medium_period} reads {med_eval['bias']} (Bull {med_eval['bull_prob']}% vs Bear {med_eval['bear_prob']}%, ADX {med_eval['adx']}). "
        f"{'Multi-horizon alignment favors high-conviction continuation.' if aligned else 'Cross-horizon divergence warrants patience at key S/R zones.'} "
        f"Champion Alpha {champ_name} ({champ_wr:.1f}% WR) active with +{be_r}R partial-TP + break-even."
    )

    return {
        "symbol": symbol,
        "short_name": short_symbol_label(symbol),
        "generated_at": datetime.now(timezone.utc).strftime("%H:%M:%S UTC"),
        "price": short_eval["close"] or med_eval["close"],
        "digits": digits,
        "tuned": prof is not None,
        "composite": {
            "bias": comp_bias,
            "bull_prob": comp_bull,
            "bear_prob": comp_bear,
            "neutral_prob": comp_neut,
            "mtf_aligned": aligned,
            "champion_alpha": champ_name,
            "champion_wr": round(champ_wr, 1),
        },
        "short_term": short_eval,
        "medium_term": med_eval,
        "plans": {
            "short_term": short_plan,
            "medium_term": med_plan,
        },
        "patterns": combined_patterns[:10],
        "narrative": {"zh": narrative_zh, "en": narrative_en},
    }
