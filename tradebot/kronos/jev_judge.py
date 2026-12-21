from __future__ import annotations

import logging
import math
import time
from datetime import datetime, timezone
from typing import Any

import httpx

from tradebot.config import DEFAULT_JEV_BASE_URL, DEFAULT_JEV_MODEL, JevSettings, load_jev_settings

logger = logging.getLogger(__name__)

JEV_QUESTIONS: dict[str, dict[str, Any]] = {
    "action_choice": {
        "type": "choice",
        "instructions": "Select the best immediate trading bias.",
        "criteria": {
            "LONG": "Clear bullish alignment across trend, flow, and Kronos paths with favorable R:R.",
            "SHORT": "Clear bearish alignment across trend, flow, and Kronos paths with favorable R:R.",
            "WAIT": "Conflicting signals, choppy range, poor EV, or elevated volatility.",
        },
    },
    "signal_valid": {
        "type": "noul",
        "instructions": "Is this setup a genuine actionable trading signal rather than market noise?",
        "criteria": {
            "true": "Coherent trend/flow/forecast alignment with positive net EV.",
            "false": "Random chop, spread trap, conflicting timeframes, or thin edge.",
        },
    },
    "regime_risk": {
        "type": "choice",
        "instructions": "Classify the current microstructure and forecast risk regime.",
        "criteria": {
            "CLEAN_TREND": "Directional persistence, low dispersion, aligned EMAs and SuperTrend.",
            "MEAN_REV": "Stretched from EMA/VWAP with fading momentum favoring reversion.",
            "CHOP_TRAP": "Bidirectional dispersion, high choppiness, stop-hunt whipsaw risk.",
            "TAIL_RISK": "Extreme volatility expansion, news/spread spike, unstable book.",
        },
    },
}


def _safe_float(val: Any, default: float = 0.0) -> float:
    try:
        f = float(val)
        if not math.isfinite(f):
            return default
        return f
    except (TypeError, ValueError):
        return default


def _as_dict(obj: Any) -> dict[str, Any]:
    if obj is None:
        return {}
    if isinstance(obj, dict):
        return obj
    if hasattr(obj, "to_dict") and callable(obj.to_dict):
        return dict(obj.to_dict())
    return {}


def _softmax(logits: list[float], temperature: float = 1.0) -> list[float]:
    t = max(0.05, float(temperature))
    scaled = [x / t for x in logits]
    m = max(scaled)
    exps = [math.exp(max(-30.0, min(30.0, x - m))) for x in scaled]
    denom = sum(exps) or 1.0
    return [e / denom for e in exps]


def _sigmoid(x: float) -> float:
    x_clamped = max(-20.0, min(20.0, float(x)))
    return 1.0 / (1.0 + math.exp(-x_clamped))


def extract_market_features(
    *,
    symbol: str,
    timeframe: str = "M15",
    quote: dict[str, Any] | None = None,
    indicators: dict[str, Any] | None = None,
    orderbook_imbalance: float | None = None,
    forecast: dict[str, Any] | Any = None,
    signal: dict[str, Any] | Any = None,
    ict_summary: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Normalize live MT5 quote, TA indicators, orderbook flow, and optional Kronos stats."""
    q = dict(quote or {})
    ind = dict(indicators or {})
    fc = _as_dict(forecast)
    sig = _as_dict(signal)

    price = _safe_float(
        q.get("mid")
        or q.get("bid")
        or ind.get("close")
        or fc.get("last_close")
        or sig.get("entry"),
        0.0,
    )
    spread = max(0.0, _safe_float(q.get("spread"), 0.0))
    atr = max(
        0.0,
        _safe_float(ind.get("atr") or sig.get("atr") or fc.get("atr"), 0.0),
    )
    if atr <= 0 and price > 0:
        atr = price * 0.0015

    spread_atr_ratio = (spread / atr) if atr > 1e-12 else 0.0
    spread_bps = (spread / price * 10000.0) if price > 1e-12 else 0.0

    ema_fast = _safe_float(ind.get("ema_fast"), price)
    ema_slow = _safe_float(ind.get("ema_slow"), price)
    ema_trend = _safe_float(ind.get("ema_trend"), price)
    rsi = _safe_float(ind.get("rsi"), 50.0)
    adx = _safe_float(ind.get("adx"), 22.0)
    chop = _safe_float(ind.get("chop"), 48.0)
    ker = _safe_float(ind.get("ker"), 0.35)
    macd_hist = _safe_float(ind.get("macd_hist"), 0.0)
    bb_pct = _safe_float(ind.get("bb_pct"), 0.5)
    st_dir = int(round(_safe_float(ind.get("supertrend_dir"), 0.0)))
    st_val = ind.get("supertrend")
    if st_dir == 0 and st_val is not None and price > 0:
        st_f = _safe_float(st_val, 0.0)
        if st_f > 0:
            st_dir = 1 if price >= st_f else -1

    atr_ratio = _safe_float(ind.get("atr_ratio") or fc.get("vol_ratio"), 1.0)
    dist_ema_atr = ((price - ema_slow) / atr) if (atr > 1e-12 and ema_slow > 0) else 0.0
    imbalance = max(-1.0, min(1.0, _safe_float(orderbook_imbalance, 0.0)))

    has_kronos = bool(fc or sig)
    bull_pct = fc.get("bullish_pct")
    if bull_pct is None and fc.get("bull_path_ratio") is not None:
        bull_pct = _safe_float(fc.get("bull_path_ratio")) * 100.0
    kronos_bull_pct = _safe_float(bull_pct, 50.0) if has_kronos else 50.0
    kronos_consensus = str(fc.get("consensus") or sig.get("consensus") or "NONE").upper()
    kronos_direction = str(sig.get("direction") or "NONE").upper()
    kronos_tp_first = int(round(_safe_float(sig.get("tp_first_count"), 0)))
    kronos_sl_first = int(round(_safe_float(sig.get("sl_first_count"), 0)))
    kronos_neither = int(round(_safe_float(sig.get("neither_count"), 0)))
    kronos_n_samples = max(1, int(round(_safe_float(sig.get("n_samples") or fc.get("n_samples"), 100))))
    kronos_pred_len = max(1, int(round(_safe_float(fc.get("pred_len"), 100))))
    kronos_p_tp = _safe_float(sig.get("p_tp_before_sl"), 0.0)
    kronos_net_ev_r = _safe_float(
        sig.get("net_ev_r") if sig.get("net_ev_r") is not None else sig.get("expected_r"),
        0.0,
    )
    kronos_dispersion = _safe_float(fc.get("dispersion_pct"), 0.0)
    kronos_snr = _safe_float(fc.get("snr"), 0.0)
    kronos_vol_ratio = _safe_float(fc.get("vol_ratio"), atr_ratio)

    return {
        "symbol": str(symbol or "UNKNOWN"),
        "timeframe": str(timeframe or "M15").upper(),
        "price": round(price, 5),
        "spread": round(spread, 5),
        "spread_bps": round(spread_bps, 2),
        "spread_atr_ratio": round(spread_atr_ratio, 3),
        "atr": round(atr, 5),
        "atr_ratio": round(atr_ratio, 2),
        "ema_fast": round(ema_fast, 5),
        "ema_slow": round(ema_slow, 5),
        "ema_trend": round(ema_trend, 5),
        "dist_ema_atr": round(dist_ema_atr, 2),
        "rsi": round(rsi, 1),
        "adx": round(adx, 1),
        "chop": round(chop, 1),
        "ker": round(ker, 3),
        "macd_hist": round(macd_hist, 5),
        "bb_pct": round(bb_pct, 3),
        "supertrend_dir": st_dir,
        "orderbook_imbalance": round(imbalance, 3),
        "has_kronos": has_kronos,
        "kronos_consensus": kronos_consensus,
        "kronos_direction": kronos_direction,
        "kronos_bull_pct": round(kronos_bull_pct, 1),
        "kronos_tp_first": kronos_tp_first,
        "kronos_sl_first": kronos_sl_first,
        "kronos_neither": kronos_neither,
        "kronos_n_samples": kronos_n_samples,
        "kronos_pred_len": kronos_pred_len,
        "kronos_p_tp": round(kronos_p_tp, 4),
        "kronos_net_ev_r": round(kronos_net_ev_r, 3),
        "kronos_dispersion": round(kronos_dispersion, 3),
        "kronos_snr": round(kronos_snr, 3),
        "kronos_vol_ratio": round(kronos_vol_ratio, 2),
        "ict_summary": dict(ict_summary) if isinstance(ict_summary, dict) and ict_summary else None,
    }


def verbalize_market_state(feat: dict[str, Any]) -> str:
    """Translate quantitative state into crisp <400-token verbal description ('代码算数，模型读字')."""
    sym = feat["symbol"]
    tf = feat["timeframe"]
    price = feat["price"]
    ef, es, et = feat["ema_fast"], feat["ema_slow"], feat["ema_trend"]

    if ef > es > et:
        ema_desc = "strong bullish EMA stack (fast>slow>trend)"
    elif ef < es < et:
        ema_desc = "strong bearish EMA stack (fast<slow<trend)"
    elif ef > es:
        ema_desc = "mild bullish EMA tilt (fast>slow)"
    elif ef < es:
        ema_desc = "mild bearish EMA tilt (fast<slow)"
    else:
        ema_desc = "flat intertwined EMAs"

    dist = feat["dist_ema_atr"]
    if abs(dist) >= 2.0:
        ext_desc = f"stretched {dist:+.2f} ATR from slow EMA (overextended)"
    elif abs(dist) >= 0.5:
        ext_desc = f"{dist:+.2f} ATR from slow EMA (healthy impulse)"
    else:
        ext_desc = f"{dist:+.2f} ATR near slow EMA (equilibrium)"

    rsi = feat["rsi"]
    if rsi >= 70:
        rsi_desc = f"RSI14={rsi:.1f} overbought"
    elif rsi <= 30:
        rsi_desc = f"RSI14={rsi:.1f} oversold"
    elif rsi >= 55:
        rsi_desc = f"RSI14={rsi:.1f} bullish momentum"
    elif rsi <= 45:
        rsi_desc = f"RSI14={rsi:.1f} bearish momentum"
    else:
        rsi_desc = f"RSI14={rsi:.1f} neutral"

    st_dir = feat["supertrend_dir"]
    st_desc = "bullish" if st_dir > 0 else ("bearish" if st_dir < 0 else "neutral")

    chop = feat["chop"]
    ker = feat["ker"]
    adx = feat["adx"]
    if chop >= 58 or ker <= 0.22:
        struct_desc = f"choppy/noisy structure (CHOP={chop:.1f}, KER={ker:.2f}, ADX={adx:.1f})"
    elif adx >= 25 and ker >= 0.40:
        struct_desc = f"clean directional trend (ADX={adx:.1f}, KER={ker:.2f}, CHOP={chop:.1f})"
    else:
        struct_desc = f"mixed transition regime (ADX={adx:.1f}, KER={ker:.2f}, CHOP={chop:.1f})"

    sp_r = feat["spread_atr_ratio"]
    sp_desc = (
        f"wide spread trap ({sp_r:.2f} ATR)"
        if sp_r >= 0.30
        else (f"moderate spread ({sp_r:.2f} ATR)" if sp_r >= 0.14 else f"tight spread ({sp_r:.2f} ATR)")
    )

    imb = feat["orderbook_imbalance"]
    if imb >= 0.22:
        flow_desc = f"buy-side orderbook imbalance ({imb:+.2f})"
    elif imb <= -0.22:
        flow_desc = f"sell-side orderbook imbalance ({imb:+.2f})"
    else:
        flow_desc = f"balanced orderbook ({imb:+.2f})"

    vol_r = feat["kronos_vol_ratio"]
    vol_desc = (
        f"extreme volatility expansion ({vol_r:.2f}x normal)"
        if vol_r >= 1.6
        else (f"elevated volatility ({vol_r:.2f}x)" if vol_r >= 1.25 else f"normal volatility ({vol_r:.2f}x)")
    )

    parts = [
        f"Asset: {sym} ({tf}) @ {price}.",
        f"Trend: {ema_desc}; price {ext_desc}; SuperTrend {st_desc}; {rsi_desc}.",
        f"Microstructure: {struct_desc}; {sp_desc}; {flow_desc}; {vol_desc}.",
    ]
    if feat["has_kronos"]:
        parts.append(
            f"Kronos {feat['kronos_n_samples']}-path ({feat['kronos_pred_len']}-bar) forecast: "
            f"consensus={feat['kronos_consensus']}, "
            f"direction={feat['kronos_direction']}, bull_paths={feat['kronos_bull_pct']:.1f}%, "
            f"TP-first={feat['kronos_tp_first']} vs SL-first={feat['kronos_sl_first']} "
            f"(neither={feat['kronos_neither']}), P(TP<SL)={feat['kronos_p_tp']*100:.1f}%, "
            f"net EV={feat['kronos_net_ev_r']:+.2f}R, dispersion={feat['kronos_dispersion']:.2f}%."
        )
    else:
        parts.append("Kronos forecast: none cached yet; evaluate pure live MT5 market state.")

    if feat.get("ict_summary"):
        ict = feat["ict_summary"]
        ict_bits = [
            f"ICT SMC: bias={ict.get('bias', 'NEUTRAL')}",
            f"zone={ict.get('zone', 'EQUILIBRIUM')}({ict.get('current_pos_pct', 50)}%)",
            f"last_structure={ict.get('last_structure', 'NONE')}",
        ]
        nfvg = ict.get("nearest_fvg")
        if isinstance(nfvg, dict) and nfvg.get("ce_mid") is not None:
            ict_bits.append(
                f"nearest_fvg={nfvg.get('side', '')}@{nfvg.get('ce_mid')}(dist {nfvg.get('dist_atr', 0)} ATR)"
            )
        nliq = ict.get("nearest_liquidity")
        if isinstance(nliq, dict) and nliq.get("price") is not None:
            ict_bits.append(
                f"nearest_liq={nliq.get('type', '')}@{nliq.get('price')}(dist {nliq.get('dist_atr', 0)} ATR)"
            )
        parts.append(", ".join(ict_bits) + ".")

    return " ".join(parts)


def compute_cascade_verdict(
    *,
    probs: dict[str, float],
    noul: float,
    regime_probs: dict[str, float],
    kronos_direction: str = "NONE",
) -> tuple[str, str, int, str]:
    """Apply exact System-1 -> System-2 cascade thresholds.

    Returns (verdict, recommended_action, confidence_0_100, top_regime).
    """
    action_items = sorted(
        [("LONG", probs["long"]), ("SHORT", probs["short"]), ("WAIT", probs["wait"])],
        key=lambda kv: kv[1],
        reverse=True,
    )
    top_action, action_conf = action_items[0]
    second_conf = action_items[1][1]

    # Do not call a directional action when top-2 probabilities are effectively tied (margin < 6 pts)
    if top_action in ("LONG", "SHORT") and (action_conf - second_conf) < 0.06:
        rec_action = "WAIT"
        eff_action_conf = probs["wait"]
    else:
        rec_action = top_action
        eff_action_conf = action_conf

    regime_items = [
        ("CLEAN_TREND", regime_probs["clean_trend"]),
        ("MEAN_REV", regime_probs["mean_rev"]),
        ("CHOP_TRAP", regime_probs["chop_trap"]),
        ("TAIL_RISK", regime_probs["tail_risk"]),
    ]
    top_regime, top_regime_prob = max(regime_items, key=lambda kv: kv[1])

    k_dir = str(kronos_direction or "NONE").upper()
    dir_conflict = k_dir in ("LONG", "SHORT") and rec_action in ("LONG", "SHORT") and k_dir != rec_action

    # FAST_VETO rules
    if (
        noul < 0.40
        or (top_regime in ("TAIL_RISK", "CHOP_TRAP") and top_regime_prob >= 0.55)
        or (rec_action == "WAIT" and probs["wait"] >= 0.65)
    ):
        verdict = "FAST_VETO"
        # A veto never recommends entering a directional trade
        rec_action = "WAIT"
    # FAST_PASS rules
    elif (
        noul >= 0.68
        and rec_action in ("LONG", "SHORT")
        and eff_action_conf >= 0.65
        and not dir_conflict
        and regime_probs["tail_risk"] < 0.25
    ):
        verdict = "FAST_PASS"
    else:
        verdict = "ESCALATE_S2"

    # Calibrated confidence: veto certainty on FAST_VETO, setup conviction otherwise
    if verdict == "FAST_VETO":
        conf = int(round(max(1.0 - noul, probs["wait"], top_regime_prob) * 100.0))
    else:
        conf = int(round((0.6 * eff_action_conf + 0.4 * noul) * 100.0))
    conf = max(5, min(99, conf))

    return verdict, rec_action, conf, top_regime


def _build_bilingual_summary(
    *,
    feat: dict[str, Any],
    verdict: str,
    rec_action: str,
    noul: float,
    probs: dict[str, float],
    top_regime: str,
    source: str,
    short_circuited_s2: bool,
) -> tuple[str, str]:
    src_zh = "JEV 实时直觉" if source == "jev_live" else "本地校准回退"
    src_en = "JEV Live S1" if source == "jev_live" else "Local Calibrated S1 Fallback"
    verdict_zh = {
        "FAST_PASS": "快速放行 (FAST_PASS)",
        "ESCALATE_S2": "升级至 Gemini System-2 深度复核",
        "FAST_VETO": "快速否决 (FAST_VETO)",
    }.get(verdict, verdict)
    action_zh = {"LONG": "做多", "SHORT": "做空", "WAIT": "观望"}.get(rec_action, rec_action)
    regime_zh = {
        "CLEAN_TREND": "清晰趋势",
        "MEAN_REV": "均值回归",
        "CHOP_TRAP": "震荡陷阱",
        "TAIL_RISK": "尾部波动风险",
    }.get(top_regime, top_regime)

    sc_zh = "，已短路跳过 System-2 节省延迟" if short_circuited_s2 else ""
    sc_en = "; short-circuited System-2 Gemini call" if short_circuited_s2 else ""

    summary_zh = (
        f"[{src_zh}] {feat['symbol']} {feat['timeframe']} 判定：{verdict_zh} · "
        f"建议={action_zh}（多 {probs['long']*100:.0f}% / 空 {probs['short']*100:.0f}% / 等 {probs['wait']*100:.0f}%）· "
        f"信号质量 {noul*100:.0f}% · 市场状态={regime_zh}{sc_zh}。"
    )
    summary_en = (
        f"[{src_en}] {feat['symbol']} {feat['timeframe']} verdict: {verdict} · "
        f"action={rec_action} (L {probs['long']*100:.0f}% / S {probs['short']*100:.0f}% / W {probs['wait']*100:.0f}%) · "
        f"signal quality {noul*100:.0f}% · regime={top_regime}{sc_en}."
    )
    return summary_zh, summary_en


def evaluate_calibrated_local_fallback(
    feat: dict[str, Any],
    *,
    state_text: str,
    error: str | None = None,
    latency_override_ms: float | None = None,
) -> dict[str, Any]:
    """Sub-10ms calibrated logistic/temperature-scaled local System-1 estimator.

    100% honest: ALWAYS sets source='calibrated_local_fallback', NEVER fakes 'jev_live'.
    """
    t0 = time.perf_counter()

    # Directional score from live MT5 microstructure & indicators
    dir_score = 0.0
    if feat["ema_fast"] > feat["ema_slow"]:
        dir_score += 0.55
    elif feat["ema_fast"] < feat["ema_slow"]:
        dir_score -= 0.55

    if feat["ema_slow"] > feat["ema_trend"]:
        dir_score += 0.35
    elif feat["ema_slow"] < feat["ema_trend"]:
        dir_score -= 0.35

    dir_score += 0.45 * float(feat["supertrend_dir"])
    dir_score += max(-0.6, min(0.6, (feat["rsi"] - 50.0) / 28.0))
    dir_score += 0.55 * feat["orderbook_imbalance"]

    # Incorporate Kronos 100-path distribution strongly when present
    if feat["has_kronos"]:
        k_tilt = (feat["kronos_bull_pct"] - 50.0) / 22.0  # ~[-2.2, +2.2]
        dir_score += k_tilt
        if feat["kronos_direction"] == "LONG":
            dir_score += 0.65 + max(-0.4, min(1.0, feat["kronos_net_ev_r"]))
        elif feat["kronos_direction"] == "SHORT":
            dir_score -= 0.65 + max(-0.4, min(1.0, feat["kronos_net_ev_r"]))

    # Noise / chop / spread penalty raises WAIT logit
    chop_pen = max(0.0, (feat["chop"] - 50.0) / 14.0)
    ker_pen = max(0.0, (0.35 - feat["ker"]) * 3.0)
    spread_pen = max(0.0, (feat["spread_atr_ratio"] - 0.12) * 5.0)
    vol_pen = max(0.0, (feat["kronos_vol_ratio"] - 1.35) * 3.0)

    kronos_wait_boost = 0.0
    if feat["has_kronos"]:
        if feat["kronos_consensus"] in ("CHOPPY", "EXTREME_VOL_SKIP"):
            kronos_wait_boost += 1.35
        if feat["kronos_direction"] == "NONE":
            kronos_wait_boost += 0.85
        if feat["kronos_net_ev_r"] <= 0.0:
            kronos_wait_boost += 0.90
        elif feat["kronos_net_ev_r"] >= 0.30 and feat["kronos_p_tp"] >= 0.58:
            kronos_wait_boost -= 0.95

    # Soft-saturate directional logit so calibrated probabilities stay realistic (never overconfident 99.9%)
    sat_dir = 2.4 * math.tanh(dir_score / 2.6)
    z_long = sat_dir
    z_short = -sat_dir
    z_wait = (
        0.55
        + 1.6 * math.tanh((chop_pen + ker_pen + spread_pen + vol_pen + kronos_wait_boost) / 2.2)
        - 0.25 * abs(sat_dir)
    )

    p_long, p_short, p_wait = _softmax([z_long, z_short, z_wait], temperature=1.45)
    probs = {
        "long": round(p_long, 4),
        "short": round(p_short, 4),
        "wait": round(p_wait, 4),
    }

    # Signal validity (noul: calibrated prob of genuine signal vs noise)
    noul_logit = (
        0.10
        + 0.35 * min(2.4, abs(sat_dir))
        + (feat["ker"] - 0.32) * 1.8
        + (feat["adx"] - 22.0) / 26.0
        - chop_pen * 0.85
        - spread_pen * 1.05
        - vol_pen * 1.25
    )
    if feat["has_kronos"]:
        noul_logit += (feat["kronos_p_tp"] - 0.50) * 3.0 + max(-1.0, min(1.0, feat["kronos_net_ev_r"])) * 1.1
        if feat["kronos_consensus"] == "EXTREME_VOL_SKIP":
            noul_logit -= 2.2
        elif feat["kronos_consensus"] == "CHOPPY":
            noul_logit -= 1.0
        # Penalize strong indicator-vs-Kronos directional clash
        if (feat["kronos_direction"] == "LONG" and feat["supertrend_dir"] < 0 and feat["ema_fast"] < feat["ema_slow"]) or (
            feat["kronos_direction"] == "SHORT" and feat["supertrend_dir"] > 0 and feat["ema_fast"] > feat["ema_slow"]
        ):
            noul_logit -= 0.75

    noul = round(max(0.06, min(0.91, _sigmoid(noul_logit * 0.82))), 4)

    # 4-regime calibrated distribution
    z_trend = (
        (feat["adx"] - 20.0) / 14.0
        + (feat["ker"] - 0.30) * 2.8
        + (0.9 if feat["kronos_consensus"] in ("TREND_BULL", "TREND_BEAR") else 0.0)
        - chop_pen
    )
    z_mean_rev = (
        max(0.0, abs(feat["dist_ema_atr"]) - 1.1) * 1.1
        + (0.7 if (feat["rsi"] >= 68 or feat["rsi"] <= 32) else -0.2)
    )
    z_chop = (
        (feat["chop"] - 46.0) / 11.0
        + max(0.0, 0.35 - feat["ker"]) * 2.5
        + (1.1 if feat["kronos_consensus"] == "CHOPPY" else 0.0)
    )
    z_tail = (
        -0.8
        + max(0.0, feat["kronos_vol_ratio"] - 1.2) * 3.4
        + max(0.0, feat["spread_atr_ratio"] - 0.18) * 4.0
        + (1.8 if feat["kronos_consensus"] == "EXTREME_VOL_SKIP" else 0.0)
    )
    r_trend, r_mr, r_chop, r_tail = _softmax([z_trend, z_mean_rev, z_chop, z_tail], temperature=1.05)
    regime_probs = {
        "clean_trend": round(r_trend, 4),
        "mean_rev": round(r_mr, 4),
        "chop_trap": round(r_chop, 4),
        "tail_risk": round(r_tail, 4),
    }

    verdict, rec_action, confidence, top_regime = compute_cascade_verdict(
        probs=probs,
        noul=noul,
        regime_probs=regime_probs,
        kronos_direction=feat["kronos_direction"],
    )
    summary_zh, summary_en = _build_bilingual_summary(
        feat=feat,
        verdict=verdict,
        rec_action=rec_action,
        noul=noul,
        probs=probs,
        top_regime=top_regime,
        source="calibrated_local_fallback",
        short_circuited_s2=False,
    )

    elapsed_ms = (
        latency_override_ms
        if latency_override_ms is not None
        else round((time.perf_counter() - t0) * 1000.0, 2)
    )

    return {
        "symbol": feat["symbol"],
        "timeframe": feat["timeframe"],
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "verdict": verdict,
        "recommended_action": rec_action,
        "confidence": confidence,
        "confidence_kind": "veto" if verdict == "FAST_VETO" else "signal",
        "signal_quality_pct": int(round(noul * 100.0)),
        "probs": probs,
        "regime": top_regime,
        "regime_probs": regime_probs,
        "latency_ms": round(float(elapsed_ms), 2),
        "model_used": "local-calibrated-s1-v1",
        "source": "calibrated_local_fallback",
        "short_circuited_s2": False,
        "summary_zh": summary_zh,
        "summary_en": summary_en,
        "criteria_breakdown": [
            {
                "head": "action_choice",
                "type": "choice",
                "choice": rec_action,
                "confidence": round(probs[rec_action.lower()], 4),
                "probabilities": {"LONG": probs["long"], "SHORT": probs["short"], "WAIT": probs["wait"]},
            },
            {
                "head": "signal_valid",
                "type": "noul",
                "noul": noul,
                "label": "VALID_SIGNAL" if noul >= 0.5 else "MARKET_NOISE",
            },
            {
                "head": "regime_risk",
                "type": "choice",
                "choice": top_regime,
                "confidence": round(regime_probs[top_regime.lower()], 4),
                "probabilities": {
                    "CLEAN_TREND": regime_probs["clean_trend"],
                    "MEAN_REV": regime_probs["mean_rev"],
                    "CHOP_TRAP": regime_probs["chop_trap"],
                    "TAIL_RISK": regime_probs["tail_risk"],
                },
            },
        ],
        "state_preview": state_text,
        "has_kronos_context": feat["has_kronos"],
        "error": error,
    }


def _parse_live_systemone_response(
    body: dict[str, Any],
    feat: dict[str, Any],
    *,
    state_text: str,
    model_used: str,
    latency_ms: float,
) -> dict[str, Any]:
    answers = body.get("answers")
    if not isinstance(answers, dict):
        raise ValueError("Missing 'answers' object in TypeSafe /v1/systemone response")

    act = answers.get("action_choice") or {}
    raw_act_probs = act.get("probabilities") or {}
    p_l = max(0.0, _safe_float(raw_act_probs.get("LONG"), 0.0))
    p_s = max(0.0, _safe_float(raw_act_probs.get("SHORT"), 0.0))
    p_w = max(0.0, _safe_float(raw_act_probs.get("WAIT"), 0.0))
    act_sum = p_l + p_s + p_w
    if act_sum <= 1e-9:
        c = str(act.get("choice") or "WAIT").upper()
        conf = max(0.34, min(0.99, _safe_float(act.get("confidence"), 0.5)))
        rem = (1.0 - conf) / 2.0
        p_l = conf if c == "LONG" else rem
        p_s = conf if c == "SHORT" else rem
        p_w = conf if c == "WAIT" else rem
        act_sum = p_l + p_s + p_w
    probs = {
        "long": round(p_l / act_sum, 4),
        "short": round(p_s / act_sum, 4),
        "wait": round(p_w / act_sum, 4),
    }

    sig_ans = answers.get("signal_valid") or {}
    if "noul" not in sig_ans:
        raise ValueError("Missing 'noul' field in signal_valid answer")
    noul = round(max(0.0, min(1.0, _safe_float(sig_ans.get("noul"), 0.5))), 4)

    reg = answers.get("regime_risk") or {}
    raw_reg_probs = reg.get("probabilities") or {}
    rt = max(0.0, _safe_float(raw_reg_probs.get("CLEAN_TREND"), 0.0))
    rm = max(0.0, _safe_float(raw_reg_probs.get("MEAN_REV"), 0.0))
    rc = max(0.0, _safe_float(raw_reg_probs.get("CHOP_TRAP"), 0.0))
    rk = max(0.0, _safe_float(raw_reg_probs.get("TAIL_RISK"), 0.0))
    reg_sum = rt + rm + rc + rk
    if reg_sum <= 1e-9:
        rt, rm, rc, rk = 0.25, 0.25, 0.25, 0.25
        reg_sum = 1.0
    regime_probs = {
        "clean_trend": round(rt / reg_sum, 4),
        "mean_rev": round(rm / reg_sum, 4),
        "chop_trap": round(rc / reg_sum, 4),
        "tail_risk": round(rk / reg_sum, 4),
    }

    verdict, rec_action, confidence, top_regime = compute_cascade_verdict(
        probs=probs,
        noul=noul,
        regime_probs=regime_probs,
        kronos_direction=feat["kronos_direction"],
    )
    summary_zh, summary_en = _build_bilingual_summary(
        feat=feat,
        verdict=verdict,
        rec_action=rec_action,
        noul=noul,
        probs=probs,
        top_regime=top_regime,
        source="jev_live",
        short_circuited_s2=False,
    )

    resp_model = str(body.get("model") or model_used)
    return {
        "symbol": feat["symbol"],
        "timeframe": feat["timeframe"],
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "verdict": verdict,
        "recommended_action": rec_action,
        "confidence": confidence,
        "confidence_kind": "veto" if verdict == "FAST_VETO" else "signal",
        "signal_quality_pct": int(round(noul * 100.0)),
        "probs": probs,
        "regime": top_regime,
        "regime_probs": regime_probs,
        "latency_ms": round(latency_ms, 2),
        "model_used": resp_model,
        "source": "jev_live",
        "short_circuited_s2": False,
        "summary_zh": summary_zh,
        "summary_en": summary_en,
        "criteria_breakdown": [
            {
                "head": "action_choice",
                "type": "choice",
                "choice": rec_action,
                "confidence": round(probs[rec_action.lower()], 4),
                "probabilities": {"LONG": probs["long"], "SHORT": probs["short"], "WAIT": probs["wait"]},
            },
            {
                "head": "signal_valid",
                "type": "noul",
                "noul": noul,
                "label": "VALID_SIGNAL" if noul >= 0.5 else "MARKET_NOISE",
            },
            {
                "head": "regime_risk",
                "type": "choice",
                "choice": top_regime,
                "confidence": round(regime_probs[top_regime.lower()], 4),
                "probabilities": {
                    "CLEAN_TREND": regime_probs["clean_trend"],
                    "MEAN_REV": regime_probs["mean_rev"],
                    "CHOP_TRAP": regime_probs["chop_trap"],
                    "TAIL_RISK": regime_probs["tail_risk"],
                },
            },
        ],
        "state_preview": state_text,
        "has_kronos_context": feat["has_kronos"],
        "usage": body.get("usage"),
        "error": None,
    }


def mark_short_circuited(jev_result: dict[str, Any]) -> dict[str, Any]:
    """Return a copy of jev_result flagged with short_circuited_s2=True and updated summaries."""
    out = dict(jev_result)
    out["short_circuited_s2"] = True
    if "已短路跳过 System-2" not in str(out.get("summary_zh") or ""):
        out["summary_zh"] = str(out.get("summary_zh") or "").rstrip("。") + "，已短路跳过 System-2 节省延迟。"
    if "short-circuited System-2" not in str(out.get("summary_en") or ""):
        out["summary_en"] = str(out.get("summary_en") or "").rstrip(".") + "; short-circuited System-2 Gemini call."
    return out


class JevSystemOneJudge:
    """TypeSafe AI Jev ('System 1') Fast Calibrated Judgment client with honest local fallback."""

    def __init__(
        self,
        settings: JevSettings | None = None,
        *,
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        self.settings: JevSettings = settings or load_jev_settings()
        self._injected_client = http_client
        self.last_latency_ms: float | None = None
        self.last_error: str | None = None

    def reload_settings(self, settings: JevSettings | None = None) -> JevSettings:
        self.settings = settings or load_jev_settings()
        return self.settings

    def get_public_status(self) -> dict[str, Any]:
        return self.settings.public_dict(
            last_latency_ms=self.last_latency_ms,
            last_error=self.last_error,
        )

    def _build_client(self, timeout_s: float | None = None) -> httpx.AsyncClient:
        proxy = (self.settings.proxy_url or "").strip() or None
        eff_timeout = timeout_s if timeout_s is not None else max(0.3, self.settings.timeout_ms / 1000.0)
        return httpx.AsyncClient(
            proxy=proxy,
            trust_env=True,
            timeout=eff_timeout,
        )

    def _auth_headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.settings.api_key.strip()}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

    async def test_connection(self) -> dict[str, Any]:
        """Verify live TypeSafe AI Jev connectivity & auth via lightweight GET /v1/models."""
        base_url = (self.settings.base_url or DEFAULT_JEV_BASE_URL).rstrip("/")
        model = (self.settings.model or DEFAULT_JEV_MODEL).strip()
        if not self.settings.configured:
            err = "TYPESAFE_API_KEY / JEV_API_KEY is not configured (using calibrated_local_fallback)"
            self.last_error = err
            return {
                "ok": False,
                "configured": False,
                "status_code": None,
                "latency_ms": 0.0,
                "base_url": base_url,
                "model": model,
                "models": [],
                "source_mode": "calibrated_local_fallback",
                "error": err,
            }

        url = f"{base_url}/v1/models"
        close_after = self._injected_client is None
        client = self._injected_client or self._build_client(timeout_s=max(3.0, self.settings.timeout_ms / 1000.0))
        t0 = time.perf_counter()
        try:
            resp = await client.get(url, headers=self._auth_headers())
            latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)
            self.last_latency_ms = latency_ms
            try:
                body = resp.json()
            except Exception:
                body = {}
            if resp.status_code == 200:
                raw_models = body.get("models") if isinstance(body, dict) else []
                names = [
                    str(m.get("name") or m.get("id") or m)
                    for m in (raw_models or [])
                    if m
                ]
                self.last_error = None
                return {
                    "ok": True,
                    "configured": True,
                    "status_code": resp.status_code,
                    "latency_ms": latency_ms,
                    "base_url": base_url,
                    "model": model,
                    "models": names,
                    "source_mode": "jev_live",
                    "error": None,
                }
            detail = (
                (body.get("error") if isinstance(body, dict) else None)
                or (body.get("detail") if isinstance(body, dict) else None)
                or resp.text[:220]
                or f"HTTP {resp.status_code}"
            )
            err = f"TypeSafe Jev API error ({resp.status_code}): {detail}"
            self.last_error = err
            return {
                "ok": False,
                "configured": True,
                "status_code": resp.status_code,
                "latency_ms": latency_ms,
                "base_url": base_url,
                "model": model,
                "models": [],
                "source_mode": "jev_live",
                "error": err,
            }
        except Exception as exc:
            latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)
            err = f"{type(exc).__name__}: {str(exc)[:220]}"
            self.last_error = err
            return {
                "ok": False,
                "configured": True,
                "status_code": None,
                "latency_ms": latency_ms,
                "base_url": base_url,
                "model": model,
                "models": [],
                "source_mode": "jev_live",
                "error": err,
            }
        finally:
            if close_after:
                await client.aclose()

    async def judge(
        self,
        *,
        symbol: str,
        timeframe: str = "M15",
        quote: dict[str, Any] | None = None,
        indicators: dict[str, Any] | None = None,
        orderbook_imbalance: float | None = None,
        forecast: dict[str, Any] | Any = None,
        signal: dict[str, Any] | Any = None,
        ict_summary: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Run System-1 calibrated judgment (live TypeSafe Jev if configured, else honest local fallback)."""
        feat = extract_market_features(
            symbol=symbol,
            timeframe=timeframe,
            quote=quote,
            indicators=indicators,
            orderbook_imbalance=orderbook_imbalance,
            forecast=forecast,
            signal=signal,
            ict_summary=ict_summary,
        )
        state_text = verbalize_market_state(feat)

        if not self.settings.configured:
            res = evaluate_calibrated_local_fallback(feat, state_text=state_text, error=None)
            self.last_latency_ms = res["latency_ms"]
            return res

        base_url = (self.settings.base_url or DEFAULT_JEV_BASE_URL).rstrip("/")
        target_model = (self.settings.model or DEFAULT_JEV_MODEL).strip()
        url = f"{base_url}/v1/systemone"
        payload = {
            "model": target_model,
            "state": state_text,
            "questions": JEV_QUESTIONS,
        }

        close_after = self._injected_client is None
        client = self._injected_client or self._build_client()
        t0 = time.perf_counter()
        try:
            resp = await client.post(url, headers=self._auth_headers(), json=payload)
            latency_ms = (time.perf_counter() - t0) * 1000.0
            if resp.status_code != 200:
                detail = resp.text[:200] or f"HTTP {resp.status_code}"
                raise RuntimeError(f"HTTP {resp.status_code}: {detail}")
            body = resp.json()
            res = _parse_live_systemone_response(
                body,
                feat,
                state_text=state_text,
                model_used=target_model,
                latency_ms=latency_ms,
            )
            self.last_latency_ms = res["latency_ms"]
            self.last_error = None
            return res
        except Exception as exc:
            latency_ms = (time.perf_counter() - t0) * 1000.0
            err = f"{type(exc).__name__}: {str(exc)[:220]}"
            self.last_error = err
            self.last_latency_ms = round(latency_ms, 2)
            logger.warning("Live TypeSafe Jev call failed (%s); falling back to calibrated local S1", err)
            return evaluate_calibrated_local_fallback(
                feat,
                state_text=state_text,
                error=err,
                latency_override_ms=latency_ms,
            )
        finally:
            if close_after:
                await client.aclose()
