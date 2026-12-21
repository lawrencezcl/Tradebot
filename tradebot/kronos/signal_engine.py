from __future__ import annotations

import math
from dataclasses import asdict, dataclass, field
from typing import Any

import numpy as np


def compute_atr(bars: list[dict[str, Any]], period: int = 14) -> float:
    """Compute Wilder ATR from OHLCV bar dicts."""
    if not bars or len(bars) < 2:
        if bars:
            c = float(bars[-1].get("close", 0.0))
            return max(c * 0.002, 1e-6)
        return 1e-6

    trs: list[float] = []
    prev_close = float(bars[0]["close"])
    for b in bars[1:]:
        h = float(b["high"])
        l = float(b["low"])
        c = float(b["close"])
        tr = max(h - l, abs(h - prev_close), abs(l - prev_close))
        if math.isfinite(tr) and tr >= 0:
            trs.append(tr)
        prev_close = c

    if not trs:
        c = float(bars[-1].get("close", 0.0))
        return max(c * 0.002, 1e-6)

    if len(trs) <= period:
        return max(float(np.mean(trs)), 1e-9)

    atr = float(np.mean(trs[:period]))
    alpha = 1.0 / period
    for tr in trs[period:]:
        atr = (1.0 - alpha) * atr + alpha * tr
    return max(atr, 1e-9)


def infer_price_digits(price: float) -> int:
    ap = abs(price)
    if ap >= 1000:
        return 2
    if ap >= 100:
        return 3
    if ap >= 10:
        return 3
    if ap >= 1:
        return 5
    return 6


@dataclass
class KronosSignalResult:
    symbol: str
    timeframe: str
    direction: str  # LONG | SHORT | NONE
    consensus: str  # TREND_BULL | TREND_BEAR | CHOPPY | EXTREME_VOL_SKIP
    entry: float
    stop_loss: float
    take_profit: float
    invalidation_price: float
    sl_distance: float
    tp_distance: float
    rr_ratio: float
    atr: float
    n_samples: int
    tp_first_count: int
    sl_first_count: int
    neither_count: int
    p_tp_before_sl: float
    p_tp_total: float
    p_sl_total: float
    p_neither: float
    direction_prob: float
    expected_r: float  # Gross expected R across all N paths
    net_ev_r: float  # Net EV in R after spread + commission + slippage
    cost_r: float
    spread_price: float
    total_cost_price: float
    tp_to_cost_ratio: float
    quant_decision: str  # EXECUTE | REDUCE_SIZE | SKIP
    risk_multiplier: float  # 1.0 | 0.5 | 0.0
    edge_score: float  # 0..100
    reason: str
    reasons: list[str] = field(default_factory=list)
    reasons_zh: list[str] = field(default_factory=list)
    long_stats: dict[str, Any] = field(default_factory=dict)
    short_stats: dict[str, Any] = field(default_factory=dict)
    pred_len: int = 100
    vol_ratio: float = 1.0

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        # Aliases for seamless compatibility across bridge / UI / Astra-Kronos conventions
        d["decision"] = self.quant_decision
        d["size_multiplier"] = self.risk_multiplier
        d["risk_dist"] = self.sl_distance
        d["reward_dist"] = self.tp_distance
        d["gross_expected_r"] = self.expected_r
        d["ev_r_net"] = self.net_ev_r
        return d

    def get(self, key: str, default: Any = None) -> Any:
        return self.to_dict().get(key, default)

    def __getitem__(self, key: str) -> Any:
        return self.to_dict()[key]


def _extract_field(obj: Any, key: str, default: Any = None) -> Any:
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


def _simulate_paths_tp_sl(
    paths_ohlc: np.ndarray,
    direction: str,
    entry: float,
    stop_loss: float,
    take_profit: float,
    sl_distance: float,
    rr_ratio: float,
) -> tuple[int, int, int, float]:
    """Evaluate all N Monte Carlo OHLC paths candle-by-candle for TP-before-SL hit order.

    Conservative tie-break (matching Astra-Kronos): if a candle touches both SL and TP
    on the same bar (t_stop <= t_tgt), count as STOP. Unhit paths exit at final bar close.
    """
    n_samples = int(paths_ohlc.shape[0])
    pred_len = int(paths_ohlc.shape[1])
    if n_samples == 0 or pred_len == 0 or direction not in ("LONG", "SHORT") or sl_distance <= 0:
        return 0, 0, n_samples, 0.0

    tp_first = 0
    sl_first = 0
    neither = 0
    path_r_sum = 0.0

    highs = paths_ohlc[:, :, 1]
    lows = paths_ohlc[:, :, 2]
    closes = paths_ohlc[:, :, 3]

    for i in range(n_samples):
        outcome = 0  # +1 TP, -1 SL, 0 neither
        for t in range(pred_len):
            h = float(highs[i, t])
            l = float(lows[i, t])
            if direction == "LONG":
                hit_sl = l <= stop_loss
                hit_tp = h >= take_profit
            else:
                hit_sl = h >= stop_loss
                hit_tp = l <= take_profit

            if hit_sl:
                # Same-candle tie -> conservative STOP
                outcome = -1
                break
            if hit_tp:
                outcome = 1
                break

        if outcome == 1:
            tp_first += 1
            path_r_sum += rr_ratio
        elif outcome == -1:
            sl_first += 1
            path_r_sum -= 1.0
        else:
            neither += 1
            end_c = float(closes[i, -1])
            if direction == "LONG":
                term_r = (end_c - entry) / sl_distance
            else:
                term_r = (entry - end_c) / sl_distance
            term_r = max(-1.0, min(rr_ratio, term_r))
            path_r_sum += term_r

    gross_expected_r = path_r_sum / max(1, n_samples)
    return tp_first, sl_first, neither, gross_expected_r


def _evaluate_side_bracket(
    side: str,
    paths_ohlc: np.ndarray,
    last_close: float,
    atr: float,
    effective_spread: float,
    total_cost_price: float,
    sl_atr_mult: float,
    rr_target: float,
    digits: int,
    bars: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Build candidate bracket for LONG or SHORT and score across all N Kronos paths."""
    base_sl = max(sl_atr_mult * atr, effective_spread * 3.0, last_close * 0.0005)
    sl_dist = base_sl

    # Mildly incorporate recent 20-bar structure if close to ATR stop
    if bars and len(bars) >= 20:
        recent = bars[-20:]
        if side == "LONG":
            swing = min(float(b["low"]) for b in recent)
            struct_dist = last_close - swing + 0.2 * atr
        else:
            swing = max(float(b["high"]) for b in recent)
            struct_dist = swing - last_close + 0.2 * atr
        if 0.9 * atr <= struct_dist <= 2.2 * atr:
            sl_dist = 0.75 * base_sl + 0.25 * struct_dist

    tp_dist = max(rr_target * sl_dist, sl_dist * 1.35)

    if side == "LONG":
        stop_loss = round(last_close - sl_dist, digits)
        take_profit = round(last_close + tp_dist, digits)
    else:
        stop_loss = round(last_close + sl_dist, digits)
        take_profit = round(last_close - tp_dist, digits)

    real_sl = abs(last_close - stop_loss) if abs(last_close - stop_loss) > 0 else sl_dist
    real_tp = abs(take_profit - last_close) if abs(take_profit - last_close) > 0 else tp_dist
    rr_ratio = real_tp / max(real_sl, 1e-9)

    tp_first, sl_first, neither, gross_r = _simulate_paths_tp_sl(
        paths_ohlc, side, last_close, stop_loss, take_profit, real_sl, rr_ratio
    )
    n_samples = int(paths_ohlc.shape[0])
    resolved = tp_first + sl_first
    p_tp_before_sl = (tp_first / resolved) if resolved > 0 else 0.0
    p_tp_total = (tp_first / n_samples) if n_samples > 0 else 0.0
    p_sl_total = (sl_first / n_samples) if n_samples > 0 else 0.0
    p_neither = (neither / n_samples) if n_samples > 0 else 0.0

    cost_r = total_cost_price / max(real_sl, 1e-9)
    net_ev_r = gross_r - cost_r
    tp_to_cost_ratio = real_tp / max(total_cost_price, 1e-9)

    return {
        "direction": side,
        "entry": round(last_close, digits),
        "stop_loss": stop_loss,
        "take_profit": take_profit,
        "sl_distance": round(real_sl, digits),
        "tp_distance": round(real_tp, digits),
        "rr_ratio": round(rr_ratio, 3),
        "tp_first_count": tp_first,
        "sl_first_count": sl_first,
        "neither_count": neither,
        "p_tp_before_sl": round(p_tp_before_sl, 4),
        "p_tp_total": round(p_tp_total, 4),
        "p_sl_total": round(p_sl_total, 4),
        "p_neither": round(p_neither, 4),
        "expected_r": round(gross_r, 4),
        "cost_r": round(cost_r, 4),
        "net_ev_r": round(net_ev_r, 4),
        "ev_r_net": round(net_ev_r, 4),
        "tp_to_cost_ratio": round(tp_to_cost_ratio, 2),
    }


def _compute_horizon_vol_ratio(
    paths_ohlc: np.ndarray,
    last_close: float,
    bars: list[dict[str, Any]] | None,
    pred_len: int,
    fallback_vol_ratio: float = 1.0,
) -> float:
    """Compute forecast_vol / realized_vol matched to horizon min(pred_len, len(bars)//3)."""
    if paths_ohlc.shape[0] < 2 or paths_ohlc.shape[1] < 1 or last_close <= 0 or not bars or len(bars) < 16:
        return fallback_vol_ratio
    final_closes = paths_ohlc[:, -1, 3]
    fc_lr = np.log(np.clip(final_closes / max(last_close, 1e-9), 1e-6, 1e6))
    fc_vol = float(np.std(fc_lr))

    closes = np.asarray([float(b["close"]) for b in bars if float(b.get("close", 0.0)) > 0], dtype=np.float64)
    if closes.size < 12:
        return fallback_vol_ratio
    log_c = np.log(closes)
    eff_h = max(4, min(pred_len, closes.size // 3))
    if log_c.size > eff_h + 4:
        h_rets = log_c[eff_h:] - log_c[:-eff_h]
        emp_h_vol = float(np.std(h_rets)) * math.sqrt(pred_len / max(1, eff_h))
        bar_lr = np.diff(log_c[-min(log_c.size, max(64, pred_len * 2) + 1) :])
        sqrt_h_vol = float(np.std(bar_lr)) * math.sqrt(pred_len) if bar_lr.size > 2 else emp_h_vol
        realized = max(0.5 * emp_h_vol + 0.5 * sqrt_h_vol, 1e-6)
        return fc_vol / realized
    return fallback_vol_ratio


def evaluate_signal(
    forecast: Any,
    bars: list[dict[str, Any]] | None = None,
    spread: float = 0.0,
    comm_bps: float = 2.2,
    slippage_bps: float = 1.5,
    sl_atr_mult: float = 1.5,
    rr_target: float = 2.0,
    digits: int | None = None,
) -> KronosSignalResult:
    """Evaluate BOTH LONG and SHORT brackets across all N Kronos paths and emit quant verdict."""
    symbol = str(_extract_field(forecast, "symbol", "UNKNOWN"))
    timeframe = str(_extract_field(forecast, "timeframe", "M15"))
    consensus = str(_extract_field(forecast, "consensus", "CHOPPY"))
    vol_ratio_raw = _extract_field(forecast, "vol_ratio", None)
    vol_ratio = float(vol_ratio_raw) if vol_ratio_raw is not None else 1.0

    last_close = float(_extract_field(forecast, "last_close", 0.0) or 0.0)
    if last_close <= 0 and bars:
        last_close = float(bars[-1]["close"])
    if last_close <= 0:
        last_bar = _extract_field(forecast, "last_bar", None)
        if isinstance(last_bar, dict):
            last_close = float(last_bar.get("close", 0.0))

    atr = float(_extract_field(forecast, "atr", 0.0) or 0.0)
    if atr <= 0 and bars:
        atr = compute_atr(bars)
    if atr <= 0:
        atr = max(last_close * 0.002, 1e-6)

    if digits is None:
        digits = infer_price_digits(last_close)

    # Extract full (N, H, 4) OHLC paths if available, else fall back to close trajectories
    paths_ohlc = _extract_field(forecast, "paths_ohlc", None)
    if paths_ohlc is None:
        paths_ohlc = _extract_field(forecast, "all_paths_ohlc", None)

    arr: np.ndarray | None = None
    if paths_ohlc is not None:
        cand = np.asarray(paths_ohlc, dtype=np.float64)
        if cand.ndim == 3 and cand.shape[2] >= 4:
            arr = cand[:, :, :4]

    if arr is None:
        sample_paths = _extract_field(forecast, "sample_paths", []) or []
        if sample_paths:
            if isinstance(sample_paths[0], dict):
                closes_2d = np.asarray([p["closes"] for p in sample_paths], dtype=np.float64)
            else:
                closes_2d = np.asarray(sample_paths, dtype=np.float64)
            arr = np.stack([closes_2d, closes_2d, closes_2d, closes_2d], axis=-1)
        else:
            arr = np.zeros((0, 0, 4), dtype=np.float64)

    n_samples = int(arr.shape[0]) if arr.size else int(_extract_field(forecast, "n_samples", 0) or 0)
    pred_len = int(arr.shape[1]) if arr.size else int(_extract_field(forecast, "pred_len", 100) or 100)
    if vol_ratio_raw is None and bars:
        vol_ratio = _compute_horizon_vol_ratio(arr, last_close, bars, pred_len, fallback_vol_ratio=1.0)

    bull_ratio = float(_extract_field(forecast, "bull_path_ratio", -1.0))
    if bull_ratio < 0:
        bull_pct = _extract_field(forecast, "bullish_pct", None)
        if bull_pct is not None:
            bull_ratio = float(bull_pct) / 100.0
        elif arr.shape[0] > 0 and last_close > 0:
            bull_ratio = float(np.mean(arr[:, -1, 3] > last_close))
        else:
            bull_ratio = 0.5
    bear_ratio = max(0.0, 1.0 - bull_ratio)

    # Realistic broker spread fallback (if 0/unavailable, estimate 1.5 bps Exness raw)
    effective_spread = float(spread) if spread and spread > 0 else max(last_close * 0.00015, 0.0)
    # Round-trip cost = spread + round-trip commission + round-trip slippage
    total_cost_price = effective_spread + last_close * (float(comm_bps) + float(slippage_bps)) / 10000.0

    long_stats = _evaluate_side_bracket(
        "LONG", arr, last_close, atr, effective_spread, total_cost_price, sl_atr_mult, rr_target, digits, bars
    )
    short_stats = _evaluate_side_bracket(
        "SHORT", arr, last_close, atr, effective_spread, total_cost_price, sl_atr_mult, rr_target, digits, bars
    )

    # Pick higher net EV side (or consensus-aligned side when consensus is clearly directional)
    if consensus == "TREND_BULL":
        chosen = long_stats
        direction_prob = bull_ratio
    elif consensus == "TREND_BEAR":
        chosen = short_stats
        direction_prob = bear_ratio
    else:
        if long_stats["net_ev_r"] >= short_stats["net_ev_r"]:
            chosen = long_stats
            direction_prob = bull_ratio
        else:
            chosen = short_stats
            direction_prob = bear_ratio

    direction = str(chosen["direction"]) if n_samples > 0 else "NONE"
    net_ev_r = float(chosen["net_ev_r"])
    expected_r = float(chosen["expected_r"])
    cost_r = float(chosen["cost_r"])
    p_tp_before_sl = float(chosen["p_tp_before_sl"])
    tp_first = int(chosen["tp_first_count"])
    sl_first = int(chosen["sl_first_count"])
    neither = int(chosen["neither_count"])
    tp_to_cost_ratio = float(chosen["tp_to_cost_ratio"])

    regime_matches = (consensus == "TREND_BULL" and direction == "LONG") or (
        consensus == "TREND_BEAR" and direction == "SHORT"
    )

    reasons: list[str] = []
    reasons_zh: list[str] = []

    if consensus == "EXTREME_VOL_SKIP":
        quant_decision = "SKIP"
        risk_multiplier = 0.0
        reasons.append(f"Extreme forecast volatility regime (vol_ratio={vol_ratio:.2f} >= 1.60) — skip.")
        reasons_zh.append(f"预测波动率比值过高（vol_ratio={vol_ratio:.2f} >= 1.60），极端波动环境跳过。")
    elif direction == "NONE" or n_samples == 0:
        quant_decision = "SKIP"
        risk_multiplier = 0.0
        reasons.append("No forecast paths available.")
        reasons_zh.append("缺少有效预测路径，跳过。")
    elif tp_to_cost_ratio < 3.0 or cost_r > 0.35:
        quant_decision = "SKIP"
        risk_multiplier = 0.0
        reasons.append(
            f"Execution cost too high vs target (TP/Cost={tp_to_cost_ratio:.1f}x, cost={cost_r:.2f}R)."
        )
        reasons_zh.append(
            f"点差与手续费占比过高（TP/成本={tp_to_cost_ratio:.1f}x，成本={cost_r:.2f}R），放弃交易。"
        )
    elif (
        regime_matches
        and direction_prob >= 0.58
        and net_ev_r >= 0.25
        and p_tp_before_sl >= 0.45
        and vol_ratio < 1.35
    ):
        quant_decision = "EXECUTE"
        risk_multiplier = 1.0
        reasons.append(
            f"Strong {direction} edge ({consensus}): {tp_first}/{n_samples} TP first vs {sl_first} SL first "
            f"(P(TP<SL)={p_tp_before_sl*100:.1f}%, P(dir)={direction_prob*100:.1f}%, Net EV=+{net_ev_r:.2f}R)."
        )
        reasons_zh.append(
            f"强{('做多' if direction=='LONG' else '做空')}共振（{consensus}）：{tp_first}/{n_samples} 先止盈 vs {sl_first} 先止损"
            f"（P(TP<SL)={p_tp_before_sl*100:.1f}%，方向概率 {direction_prob*100:.1f}%，净期望 +{net_ev_r:.2f}R），建议正常仓位执行。"
        )
    elif (
        (regime_matches or direction_prob >= 0.58)
        and net_ev_r >= 0.15
        and p_tp_before_sl >= 0.40
    ):
        quant_decision = "REDUCE_SIZE"
        risk_multiplier = 0.5
        reasons.append(
            f"Moderate {direction} edge ({consensus}): {tp_first}/{n_samples} TP first vs {sl_first} SL first "
            f"(P(TP<SL)={p_tp_before_sl*100:.1f}%, Net EV=+{net_ev_r:.2f}R) — reduce size to 0.5x."
        )
        reasons_zh.append(
            f"中等{('做多' if direction=='LONG' else '做空')}优势（{consensus}）：{tp_first}/{n_samples} 先止盈 vs {sl_first} 先止损"
            f"（净期望 +{net_ev_r:.2f}R），建议半仓试探（0.5x）。"
        )
    else:
        quant_decision = "SKIP"
        risk_multiplier = 0.0
        reasons.append(
            f"Gate not passed ({consensus}, best={direction}): {tp_first} TP vs {sl_first} SL ({neither} neither), "
            f"P(dir)={direction_prob*100:.1f}%, Net EV={net_ev_r:+.2f}R (< +0.15R gate)."
        )
        reasons_zh.append(
            f"未通过量化门槛（{consensus}，倾向 {direction}）：{tp_first} 止盈 vs {sl_first} 止损（{neither} 未触及），"
            f"方向概率 {direction_prob*100:.1f}%，净期望 {net_ev_r:+.2f}R，建议观望。"
        )

    # Composite edge score 0..100
    score_prob = max(0.0, min(1.0, (p_tp_before_sl - 0.30) / 0.45)) * 40.0
    score_ev = max(0.0, min(1.0, (net_ev_r + 0.10) / 0.70)) * 40.0
    score_reg = 20.0 if regime_matches else (8.0 if consensus == "CHOPPY" else 0.0)
    edge_score = round(max(0.0, min(100.0, score_prob + score_ev + score_reg)), 1)

    return KronosSignalResult(
        symbol=symbol,
        timeframe=timeframe,
        direction=direction,
        consensus=consensus,
        entry=float(chosen["entry"]),
        stop_loss=float(chosen["stop_loss"]),
        take_profit=float(chosen["take_profit"]),
        invalidation_price=float(chosen["stop_loss"]),
        sl_distance=float(chosen["sl_distance"]),
        tp_distance=float(chosen["tp_distance"]),
        rr_ratio=float(chosen["rr_ratio"]),
        atr=round(atr, digits),
        n_samples=n_samples,
        tp_first_count=tp_first,
        sl_first_count=sl_first,
        neither_count=neither,
        p_tp_before_sl=round(p_tp_before_sl, 4),
        p_tp_total=float(chosen["p_tp_total"]),
        p_sl_total=float(chosen["p_sl_total"]),
        p_neither=float(chosen["p_neither"]),
        direction_prob=round(direction_prob, 4),
        expected_r=round(expected_r, 4),
        net_ev_r=round(net_ev_r, 4),
        cost_r=round(cost_r, 4),
        spread_price=round(effective_spread, digits),
        total_cost_price=round(total_cost_price, digits),
        tp_to_cost_ratio=round(tp_to_cost_ratio, 2),
        quant_decision=quant_decision,
        risk_multiplier=risk_multiplier,
        edge_score=edge_score,
        reason=" ".join(reasons),
        reasons=reasons,
        reasons_zh=reasons_zh,
        long_stats=long_stats,
        short_stats=short_stats,
        pred_len=pred_len,
        vol_ratio=round(vol_ratio, 4),
    )


evaluate_kronos_signal = evaluate_signal
