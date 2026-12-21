from __future__ import annotations

import asyncio
import logging
import math
import threading
import time
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any

import numpy as np

from tradebot.config import period_seconds
from tradebot.kronos.model_runner import KronosModelRunner, get_kronos_runner
from tradebot.kronos.signal_engine import compute_atr, evaluate_signal

logger = logging.getLogger(__name__)


def _simulate_real_trade(
    future_bars: list[dict[str, Any]],
    direction: str,
    sl_distance: float,
    tp_distance: float,
    total_cost_price: float,
    risk_multiplier: float = 1.0,
) -> dict[str, Any]:
    """Simulate a single real walk-forward trade starting at future_bars[0]['open'].

    Zero lookahead: entry is next candle open; same-candle tie counts conservatively as STOP;
    if neither SL nor TP hits within future_bars, exit at the final bar's close.
    """
    entry = float(future_bars[0]["open"])
    if sl_distance <= 0 or entry <= 0:
        return {
            "entry": entry,
            "exit_price": entry,
            "outcome": "TIME_EXIT",
            "bars_held": len(future_bars),
            "gross_r": 0.0,
            "cost_r": 0.0,
            "net_r": 0.0,
            "weighted_r": 0.0,
        }

    rr = tp_distance / sl_distance
    if direction == "LONG":
        sl_price = entry - sl_distance
        tp_price = entry + tp_distance
    else:
        sl_price = entry + sl_distance
        tp_price = entry - tp_distance

    outcome = "TIME_EXIT"
    exit_price = float(future_bars[-1]["close"])
    bars_held = len(future_bars)
    gross_r = 0.0

    for idx, bar in enumerate(future_bars):
        h = float(bar["high"])
        l = float(bar["low"])
        if direction == "LONG":
            hit_sl = l <= sl_price
            hit_tp = h >= tp_price
        else:
            hit_sl = h >= sl_price
            hit_tp = l <= tp_price

        if hit_sl:
            # Conservative tie-break: same-bar touch -> STOP
            outcome = "HIT_SL"
            exit_price = sl_price
            bars_held = idx + 1
            gross_r = -1.0
            break
        if hit_tp:
            outcome = "HIT_TP"
            exit_price = tp_price
            bars_held = idx + 1
            gross_r = rr
            break

    if outcome == "TIME_EXIT":
        if direction == "LONG":
            gross_r = (exit_price - entry) / sl_distance
        else:
            gross_r = (entry - exit_price) / sl_distance
        gross_r = max(-1.5, min(rr, gross_r))

    cost_r = total_cost_price / sl_distance
    net_r = gross_r - cost_r
    weighted_r = net_r * risk_multiplier

    return {
        "entry": entry,
        "stop_loss": sl_price,
        "take_profit": tp_price,
        "exit_price": exit_price,
        "outcome": outcome,
        "bars_held": bars_held,
        "gross_r": round(gross_r, 4),
        "cost_r": round(cost_r, 4),
        "net_r": round(net_r, 4),
        "weighted_r": round(weighted_r, 4),
    }


def _compute_portfolio_stats(
    r_series: list[float],
    risk_per_trade_pct: float = 0.01,
    initial_equity: float = 100.0,
) -> dict[str, Any]:
    """Compute Win Rate, Profit Factor, Total Return %, Max DD %, Sharpe, Avg R, Equity Curve."""
    n = len(r_series)
    equity = initial_equity
    peak = initial_equity
    max_dd_pct = 0.0
    curve: list[float] = [round(initial_equity, 3)]

    gross_wins = 0.0
    gross_losses = 0.0
    win_count = 0
    step_returns: list[float] = []

    for r in r_series:
        ret = r * risk_per_trade_pct
        step_returns.append(ret)
        equity = max(1.0, equity * (1.0 + ret))
        curve.append(round(equity, 3))
        if equity > peak:
            peak = equity
        dd = (peak - equity) / max(peak, 1e-9) * 100.0
        if dd > max_dd_pct:
            max_dd_pct = dd
        if r > 0:
            win_count += 1
            gross_wins += r
        elif r < 0:
            gross_losses += abs(r)

    win_rate_pct = (win_count / n * 100.0) if n > 0 else 0.0
    if gross_losses > 1e-9:
        profit_factor = min(99.0, gross_wins / gross_losses)
    elif gross_wins > 0:
        profit_factor = 9.99
    else:
        profit_factor = 0.0

    total_return_pct = (equity - initial_equity) / initial_equity * 100.0
    avg_r = float(np.mean(r_series)) if n > 0 else 0.0

    if n >= 2:
        std_ret = float(np.std(step_returns, ddof=1))
        sharpe = (float(np.mean(step_returns)) / std_ret * math.sqrt(min(252, max(12, n)))) if std_ret > 1e-9 else 0.0
    else:
        sharpe = 0.0

    return {
        "trade_count": n,
        "win_rate_pct": round(win_rate_pct, 2),
        "profit_factor": round(profit_factor, 3),
        "total_return_pct": round(total_return_pct, 2),
        "max_drawdown_pct": round(max_dd_pct, 2),
        "sharpe": round(sharpe, 3),
        "avg_r": round(avg_r, 4),
        "expectancy_r": round(avg_r, 4),
        "equity_curve": curve,
    }


@dataclass
class KronosBacktestResult:
    ok: bool
    run_id: str
    timestamp: str
    symbol: str
    timeframe: str
    bars_used: int
    n_windows: int
    n_samples: int
    pred_len: int
    spread_used: float
    commission_bps: float
    slippage_bps: float
    kronos: dict[str, Any]
    random_baseline: dict[str, Any]
    alpha_vs_random: dict[str, Any]
    verdict: str  # EDGE_CONFIRMED | MARGINAL | NO_EDGE
    verdict_zh: str
    latency_ms: float
    equity_curve: list[dict[str, Any]] = field(default_factory=list)
    trades: list[dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["generated_at"] = self.timestamp
        d["window_count"] = self.n_windows
        d["alpha"] = self.alpha_vs_random
        return d

    def get(self, key: str, default: Any = None) -> Any:
        return self.to_dict().get(key, default)

    def __getitem__(self, key: str) -> Any:
        return self.to_dict()[key]


_BT_LOCK = threading.Lock()
_BT_CACHE: dict[tuple[str, str], KronosBacktestResult] = {}
_BT_LATEST_KEY: tuple[str, str] | None = None


def get_latest_backtest(symbol: str | None = None, timeframe: str | None = None) -> dict[str, Any] | None:
    with _BT_LOCK:
        if symbol and timeframe:
            res = _BT_CACHE.get((symbol, str(timeframe).upper()))
            return res.to_dict() if res else None
        if symbol:
            for (sym, _tf), res in reversed(list(_BT_CACHE.items())):
                if sym == symbol:
                    return res.to_dict()
            return None
        if _BT_LATEST_KEY and _BT_LATEST_KEY in _BT_CACHE:
            return _BT_CACHE[_BT_LATEST_KEY].to_dict()
        return None


def run_kronos_backtest(
    bars: list[dict[str, Any]],
    symbol: str,
    timeframe: str = "M15",
    n_windows: int = 24,
    n_samples: int = 40,
    pred_len: int = 24,
    context_len: int = 512,
    spread: float = 0.0,
    comm_bps: float = 2.2,
    slippage_bps: float = 1.5,
    runner: KronosModelRunner | None = None,
    random_trials: int = 50,
    seed: int = 42,
    risk_per_trade_pct: float = 0.01,
) -> KronosBacktestResult:
    """Walk-forward zero-lookahead Kronos backtest vs Monte Carlo Random Guess Baseline."""
    t0 = time.perf_counter()
    tf = str(timeframe).upper()
    model_runner = runner or get_kronos_runner()

    sorted_bars = sorted(bars, key=lambda b: int(b.get("ts", 0)))
    total_bars = len(sorted_bars)
    pred_len = max(4, min(int(pred_len), 120))
    # Keep context + pred_len compatible with Kronos max_context while ensuring enough history
    eff_context = min(int(context_len), max(64, total_bars - pred_len - max(6, n_windows)))
    if total_bars < eff_context + pred_len + 2:
        raise ValueError(
            f"Not enough historical bars for backtest: need at least {eff_context + pred_len + 2}, got {total_bars}"
        )

    start_idx = eff_context
    end_idx = total_bars - pred_len
    available = end_idx - start_idx
    eff_windows = max(1, min(int(n_windows), available))

    # Evenly spaced walk-forward evaluation timestamps across the full historical range
    if eff_windows == 1:
        window_indices = [start_idx]
    else:
        window_indices = [
            int(round(start_idx + i * (available - 1) / (eff_windows - 1)))
            for i in range(eff_windows)
        ]
        window_indices = sorted(set(window_indices))

    kronos_r: list[float] = []
    trades: list[dict[str, Any]] = []
    trade_window_specs: list[tuple[list[dict[str, Any]], float, float, float, float, str]] = []
    all_window_specs: list[tuple[list[dict[str, Any]], float, float, float, float, str]] = []

    execute_count = 0
    reduce_count = 0
    skip_count = 0

    for w_i, t_idx in enumerate(window_indices):
        ctx_bars = sorted_bars[t_idx - eff_context : t_idx]
        future_bars = sorted_bars[t_idx : t_idx + pred_len]
        last_close = float(ctx_bars[-1]["close"])

        eff_spread = float(spread) if spread and spread > 0 else max(last_close * 0.00015, 0.0)
        total_cost = eff_spread + last_close * (float(comm_bps) + float(slippage_bps)) / 10000.0

        forecast = model_runner.predict(
            bars=ctx_bars,
            symbol=symbol,
            timeframe=tf,
            n_samples=n_samples,
            pred_len=pred_len,
            use_cache=False,
            seed=seed + w_i * 131,
        )
        sig = evaluate_signal(
            forecast,
            bars=ctx_bars,
            spread=eff_spread,
            comm_bps=comm_bps,
            slippage_bps=slippage_bps,
        )

        # Save window spec for baseline
        atr_val = compute_atr(ctx_bars)
        sl_dist = sig.sl_distance if sig.sl_distance > 0 else max(1.5 * atr_val, eff_spread * 3.0)
        tp_dist = sig.tp_distance if sig.tp_distance > 0 else sl_dist * 2.0
        entry_time = str(future_bars[0].get("time", ""))

        all_window_specs.append((future_bars, sl_dist, tp_dist, total_cost, 1.0, entry_time))

        if sig.quant_decision in ("EXECUTE", "REDUCE_SIZE") and sig.direction in ("LONG", "SHORT"):
            if sig.quant_decision == "EXECUTE":
                execute_count += 1
            else:
                reduce_count += 1

            sim = _simulate_real_trade(
                future_bars=future_bars,
                direction=sig.direction,
                sl_distance=sl_dist,
                tp_distance=tp_dist,
                total_cost_price=total_cost,
                risk_multiplier=sig.risk_multiplier,
            )
            kronos_r.append(float(sim["weighted_r"]))
            trade_window_specs.append((future_bars, sl_dist, tp_dist, total_cost, sig.risk_multiplier, entry_time))
            trades.append(
                {
                    "window_index": w_i,
                    "entry_time": entry_time,
                    "direction": sig.direction,
                    "decision": sig.quant_decision,
                    "risk_multiplier": sig.risk_multiplier,
                    "consensus": sig.consensus,
                    "p_tp_before_sl": sig.p_tp_before_sl,
                    "pred_net_ev_r": sig.net_ev_r,
                    **sim,
                }
            )
        else:
            skip_count += 1

    kronos_stats = _compute_portfolio_stats(kronos_r, risk_per_trade_pct=risk_per_trade_pct)
    kronos_stats["execute_count"] = execute_count
    kronos_stats["reduce_count"] = reduce_count
    kronos_stats["skip_count"] = skip_count

    # Random Guess Baseline (Monte Carlo averaged over random_trials)
    # Uses the exact same trade windows, SL/TP geometry, risk weights, and fees/slippage.
    # If Kronos skipped every single window, compare against all windows so random baseline is informative.
    baseline_specs = trade_window_specs if trade_window_specs else all_window_specs
    rng = np.random.default_rng(seed + 9999)
    trial_stats: list[dict[str, Any]] = []
    trial_curves: list[list[float]] = []
    all_random_r: list[float] = []

    for _ in range(max(5, int(random_trials))):
        r_trial: list[float] = []
        for fbars, sl_d, tp_d, cost_p, w_mult, _etime in baseline_specs:
            rand_dir = "LONG" if rng.random() < 0.5 else "SHORT"
            sim = _simulate_real_trade(
                future_bars=fbars,
                direction=rand_dir,
                sl_distance=sl_d,
                tp_distance=tp_d,
                total_cost_price=cost_p,
                risk_multiplier=w_mult,
            )
            r_trial.append(float(sim["weighted_r"]))
        all_random_r.extend(r_trial)
        st = _compute_portfolio_stats(r_trial, risk_per_trade_pct=risk_per_trade_pct)
        trial_stats.append(st)
        trial_curves.append(st["equity_curve"])

    avg_curve = (
        [round(float(v), 3) for v in np.mean(np.asarray(trial_curves, dtype=np.float64), axis=0)]
        if trial_curves
        else [100.0]
    )
    random_baseline = {
        "trials": len(trial_stats),
        "trade_count": len(baseline_specs),
        "win_rate_pct": round(float(np.mean([s["win_rate_pct"] for s in trial_stats])), 2),
        "profit_factor": round(float(np.mean([s["profit_factor"] for s in trial_stats])), 3),
        "total_return_pct": round(float(np.mean([s["total_return_pct"] for s in trial_stats])), 2),
        "max_drawdown_pct": round(float(np.mean([s["max_drawdown_pct"] for s in trial_stats])), 2),
        "sharpe": round(float(np.mean([s["sharpe"] for s in trial_stats])), 3),
        "avg_r": round(float(np.mean([s["avg_r"] for s in trial_stats])), 4),
        "expectancy_r": round(float(np.mean([s["avg_r"] for s in trial_stats])), 4),
        "equity_curve": avg_curve,
    }

    # Alpha vs Random + statistical z-score
    win_diff = round(kronos_stats["win_rate_pct"] - random_baseline["win_rate_pct"], 2)
    ret_diff = round(kronos_stats["total_return_pct"] - random_baseline["total_return_pct"], 2)
    sharpe_diff = round(kronos_stats["sharpe"] - random_baseline["sharpe"], 3)
    pf_diff = round(kronos_stats["profit_factor"] - random_baseline["profit_factor"], 3)
    exp_diff = round(kronos_stats["avg_r"] - random_baseline["avg_r"], 4)

    if len(kronos_r) >= 2 and all_random_r:
        rand_std = float(np.std(all_random_r, ddof=1))
        se = rand_std / math.sqrt(len(kronos_r)) if rand_std > 1e-9 else 0.0
        z_score = round((kronos_stats["avg_r"] - random_baseline["avg_r"]) / se, 3) if se > 1e-9 else 0.0
    else:
        z_score = 0.0

    alpha_vs_random = {
        "win_rate_diff_pct": win_diff,
        "return_diff_pct": ret_diff,
        "sharpe_diff": sharpe_diff,
        "pf_diff": pf_diff,
        "profit_factor_diff": pf_diff,
        "expectancy_diff_r": exp_diff,
        "z_score": z_score,
    }

    # Honest statistical edge verdict
    tc = kronos_stats["trade_count"]
    if (
        tc >= 5
        and kronos_stats["avg_r"] > 0.10
        and ret_diff > 0.5
        and kronos_stats["profit_factor"] >= 1.25
    ):
        verdict = "EDGE_CONFIRMED"
        verdict_zh = "统计优势确认：Kronos 策略在扣费后显著跑赢随机基准"
    elif tc >= 3 and kronos_stats["avg_r"] > 0.0 and (ret_diff > 0.0 or win_diff > 0.0):
        verdict = "MARGINAL"
        verdict_zh = "微弱正优势：样本量或超额收益有限，建议继续影子盘观察"
    else:
        verdict = "NO_EDGE"
        if tc < 3:
            verdict_zh = f"样本不足（仅触发 {tc} 笔交易），暂无法确认统计优势"
        else:
            verdict_zh = "未确认统计优势：扣费后未显著超越随机猜方向基准"

    # Build aligned step-by-step equity curve for plotting
    k_curve = kronos_stats["equity_curve"]
    r_curve = random_baseline["equity_curve"]
    eq_points: list[dict[str, Any]] = []
    n_pts = max(len(k_curve), len(r_curve))
    for i in range(n_pts):
        t_label = "START" if i == 0 else (trades[i - 1]["entry_time"] if i - 1 < len(trades) else f"T+{i}")
        eq_points.append(
            {
                "step": i,
                "time": t_label,
                "kronos_equity": k_curve[min(i, len(k_curve) - 1)],
                "random_equity": r_curve[min(i, len(r_curve) - 1)],
            }
        )

    eff_spread_used = float(spread) if spread and spread > 0 else round(float(sorted_bars[-1]["close"]) * 0.00015, 5)
    latency_ms = round((time.perf_counter() - t0) * 1000.0, 1)

    res = KronosBacktestResult(
        ok=True,
        run_id=uuid.uuid4().hex[:12],
        timestamp=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        symbol=symbol,
        timeframe=tf,
        bars_used=total_bars,
        n_windows=len(window_indices),
        n_samples=int(n_samples),
        pred_len=int(pred_len),
        spread_used=eff_spread_used,
        commission_bps=float(comm_bps),
        slippage_bps=float(slippage_bps),
        kronos=kronos_stats,
        random_baseline=random_baseline,
        alpha_vs_random=alpha_vs_random,
        verdict=verdict,
        verdict_zh=verdict_zh,
        latency_ms=latency_ms,
        equity_curve=eq_points,
        trades=trades,
    )

    with _BT_LOCK:
        _BT_CACHE[(symbol, tf)] = res
        global _BT_LATEST_KEY
        _BT_LATEST_KEY = (symbol, tf)

    return res


async def run_kronos_backtest_from_mt5(
    mt5_client: Any,
    symbol: str,
    timeframe: str = "M15",
    bars_limit: int = 1500,
    n_windows: int = 24,
    n_samples: int = 40,
    pred_len: int = 24,
    spread: float | None = None,
    comm_bps: float = 2.2,
    slippage_bps: float = 1.5,
    runner: KronosModelRunner | None = None,
) -> KronosBacktestResult:
    """Fetch multi-month historical MT5 bars via MCP and run walk-forward Kronos backtest."""
    tf = str(timeframe).upper()
    sec = period_seconds(tf)
    target_bars = max(700, min(int(bars_limit), 5000))
    lookback_hours = max(24, int(math.ceil((target_bars * sec / 3600.0) * 2.0)))

    bars = await mt5_client.get_candles(symbol, period=tf, lookback_hours=lookback_hours, limit=target_bars)
    if len(bars) < 600:
        bars = await mt5_client.get_candles(symbol, period=tf, lookback_hours=lookback_hours * 2, limit=target_bars)

    eff_spread = spread
    if eff_spread is None:
        try:
            quotes = await mt5_client.get_quotes([symbol])
            q = quotes.get(symbol, {})
            eff_spread = float(q.get("spread") or 0.0)
        except Exception:
            eff_spread = 0.0

    return await asyncio.to_thread(
        run_kronos_backtest,
        bars=bars,
        symbol=symbol,
        timeframe=tf,
        n_windows=n_windows,
        n_samples=n_samples,
        pred_len=pred_len,
        spread=float(eff_spread or 0.0),
        comm_bps=comm_bps,
        slippage_bps=slippage_bps,
        runner=runner,
    )
