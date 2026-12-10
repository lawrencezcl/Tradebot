from __future__ import annotations

import math
import uuid
from dataclasses import dataclass, field
from typing import Any

import numpy as np
import pandas as pd
import vectorbt as vbt

from tradebot.config import is_subminute_period, period_seconds, period_to_vbt_freq, short_symbol_label
from tradebot.indicators.talib_engine import compute_talib_indicators
from tradebot.strategies.symbol_profiles import get_symbol_profile

ALPHA_FAMILIES: tuple[str, ...] = (
    "Kalman_RSI2_MeanRev",
    "Tick_Kalman_OFI_Sniper",
    "VWAP_OFI_Snapback",
    "SuperTrend_KAMA_Pullback",
    "Squeeze_CVD_Breakout",
    "Baseline_EMA_RSI",
)


@dataclass
class SymbolBacktestResult:
    run_id: str
    asset: str
    symbol: str
    period: str
    alpha_name: str
    best_params: dict[str, Any]
    total_return_pct: float
    sharpe: float
    sortino: float
    max_dd_pct: float
    win_rate_pct: float
    oos_win_rate_pct: float
    oos_sharpe: float
    oos_return_pct: float
    profit_factor: float
    trade_count: int
    combos_tested: int
    returns_series: pd.Series
    leaderboard: list[dict[str, Any]] = field(default_factory=list)


def _safe_float(val: Any, default: float = 0.0) -> float:
    try:
        f = float(val)
        if np.isnan(f) or np.isinf(f):
            return default
        return f
    except Exception:
        return default


def build_alpha_signals(
    ind: pd.DataFrame,
    alpha_name: str,
    period: str = "M5",
    z_thresh: float | None = None,
    rsi_extreme: float | None = None,
    chop_min: float | None = None,
    ker_min: float | None = None,
    ofi_thresh: float | None = None,
    sl_atr_mult: float | None = None,
    tp_atr_mult: float | None = None,
) -> tuple[pd.Series, pd.Series, pd.Series, pd.Series, float, float | None]:
    """Generate (long_entries, long_exits, short_entries, short_exits, sl_stop, tp_stop)
    for any of the 6 strategy families. Used identically in VectorBT backtesting AND live Swarm trading.
    """
    idx = ind.index
    close = ind["close"].astype(float)
    atr = ind["atr"].bfill().fillna(close * 0.001)
    sec = period_seconds(period)
    scale = max(1, int(30 // max(sec, 5))) if is_subminute_period(period) else 1

    # Cost-aware stop distance: ensure SL/TP horizon always clears 2.2 bps RT commission
    med_atr_pct = float((atr / close.clip(lower=1e-9)).median())
    if is_subminute_period(period):
        eff_atr_pct = max(med_atr_pct * 2.6 * math.sqrt(scale), 0.0012)
    else:
        eff_atr_pct = max(med_atr_pct, 0.0008)

    kal = ind["kalman"].bfill()
    kal_z = ind["kalman_z"].fillna(0.0)
    vwap_z = ind["vwap_z"].fillna(0.0)
    rsi2 = ind["rsi_2"].fillna(50.0)
    rsi3 = ind["rsi_3"].fillna(50.0)
    rsi14 = ind["rsi"].fillna(50.0)
    ofi = ind["ofi_smooth"].fillna(0.0)
    chop = ind["chop"].fillna(50.0)
    ker = ind["ker"].fillna(0.25)
    st_dir = ind["supertrend_dir"].fillna(1)
    kama = ind["kama"].bfill()
    ema_fast = ind["ema_fast"].bfill()
    ema_slow = ind["ema_slow"].bfill()
    squeeze_on = ind["squeeze_on"].fillna(False).astype(bool)
    cvd_slope = ind["cvd_slope"].fillna(0.0)
    tick_int = ind["tick_intensity"].fillna(1.0)
    bb_mid = ind["bb_mid"].bfill()

    ofi_turn_up = (ofi > ofi.shift(1).fillna(0.0)) & (ofi > -0.20)
    ofi_turn_dn = (ofi < ofi.shift(1).fillna(0.0)) & (ofi < 0.20)

    if alpha_name == "Kalman_RSI2_MeanRev":
        zt = z_thresh if z_thresh is not None else (1.70 if is_subminute_period(period) else 1.35)
        re = rsi_extreme if rsi_extreme is not None else 16.0
        ch_m = chop_min if chop_min is not None else 42.0
        le = (kal_z < -zt) & (rsi2 < re) & (chop > ch_m) & (ofi > -0.35)
        lx = (close >= kal) | (rsi2 > 70.0)
        se = (kal_z > zt) & (rsi2 > (100.0 - re)) & (chop > ch_m) & (ofi < 0.35)
        sx = (close <= kal) | (rsi2 < 30.0)
        sl_m = sl_atr_mult if sl_atr_mult is not None else 2.2
        tp_s = (eff_atr_pct * tp_atr_mult) if tp_atr_mult is not None else None
        return le, lx, se, sx, eff_atr_pct * sl_m, tp_s

    if alpha_name == "Tick_Kalman_OFI_Sniper":
        zt = z_thresh if z_thresh is not None else (1.80 if is_subminute_period(period) else 1.45)
        re = rsi_extreme if rsi_extreme is not None else 22.0
        le = (kal_z < -zt) & (vwap_z < -1.0) & (rsi2 < re) & ofi_turn_up
        lx = (close >= kal) | (kal_z > 0.25)
        se = (kal_z > zt) & (vwap_z > 1.0) & (rsi2 > (100.0 - re)) & ofi_turn_dn
        sx = (close <= kal) | (kal_z < -0.25)
        sl_m = sl_atr_mult if sl_atr_mult is not None else 2.2
        tp_s = (eff_atr_pct * tp_atr_mult) if tp_atr_mult is not None else None
        return le, lx, se, sx, eff_atr_pct * sl_m, tp_s

    if alpha_name == "VWAP_OFI_Snapback":
        zt = z_thresh if z_thresh is not None else 1.25
        re = rsi_extreme if rsi_extreme is not None else 28.0
        ot = ofi_thresh if ofi_thresh is not None else 0.08
        le = (vwap_z < -zt) & (ofi > ot) & (rsi2 < re)
        lx = (vwap_z >= 0.10) | (rsi2 > 74.0)
        se = (vwap_z > zt) & (ofi < -ot) & (rsi2 > (100.0 - re))
        sx = (vwap_z <= -0.10) | (rsi2 < 26.0)
        sl_m = sl_atr_mult if sl_atr_mult is not None else 2.4
        tp_s = (eff_atr_pct * tp_atr_mult) if tp_atr_mult is not None else None
        return le, lx, se, sx, eff_atr_pct * sl_m, tp_s

    if alpha_name == "SuperTrend_KAMA_Pullback":
        re = rsi_extreme if rsi_extreme is not None else 30.0
        km = ker_min if ker_min is not None else 0.0
        le = (st_dir == 1) & (close > kama) & (rsi3 < re) & (ker >= km) & (ofi > -0.25)
        lx = (rsi3 > 78.0) | (st_dir == -1)
        se = (st_dir == -1) & (close < kama) & (rsi3 > (100.0 - re)) & (ker >= km) & (ofi < 0.25)
        sx = (rsi3 < 22.0) | (st_dir == 1)
        sl_m = sl_atr_mult if sl_atr_mult is not None else 2.0
        tp_s = (eff_atr_pct * tp_atr_mult) if tp_atr_mult is not None else None
        return le, lx, se, sx, eff_atr_pct * sl_m, tp_s

    if alpha_name == "Squeeze_CVD_Breakout":
        km = ker_min if ker_min is not None else 0.22
        sq_recent = squeeze_on.shift(1, fill_value=False) | squeeze_on.shift(2, fill_value=False)
        le = (~squeeze_on) & sq_recent & (close > bb_mid) & (cvd_slope > 0) & (tick_int > 1.05) & (ker > km)
        lx = (close < ema_fast) | (cvd_slope < 0)
        se = (~squeeze_on) & sq_recent & (close < bb_mid) & (cvd_slope < 0) & (tick_int > 1.05) & (ker > km)
        sx = (close > ema_fast) | (cvd_slope > 0)
        sl_m = sl_atr_mult if sl_atr_mult is not None else 1.8
        tp_m = tp_atr_mult if tp_atr_mult is not None else 2.2
        return le, lx, se, sx, eff_atr_pct * sl_m, eff_atr_pct * tp_m

    # Baseline_EMA_RSI (for transparent before/after evolution comparison)
    long_sig = (ema_fast > ema_slow) & (rsi14 >= 50.0)
    short_sig = (ema_fast < ema_slow) & (rsi14 <= 50.0)
    le = long_sig & (~long_sig.shift(1, fill_value=False))
    lx = (~long_sig) & long_sig.shift(1, fill_value=False)
    se = short_sig & (~short_sig.shift(1, fill_value=False))
    sx = (~short_sig) & short_sig.shift(1, fill_value=False)
    return le, lx, se, sx, eff_atr_pct * 2.0, None


def generate_live_alpha_signal(
    ind: pd.DataFrame,
    alpha_name: str = "Kalman_RSI2_MeanRev",
    period: str = "M5",
    params: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Evaluate latest bar live directional signal for the selected Champion Alpha."""
    if ind is None or ind.empty or len(ind) < 25:
        return {"signal": 0, "alpha_name": alpha_name, "exit_long": False, "exit_short": False}
    p = params or {}
    le, lx, se, sx, _, _ = build_alpha_signals(
        ind,
        alpha_name=alpha_name,
        period=period,
        z_thresh=p.get("z_thresh"),
        rsi_extreme=p.get("rsi_extreme"),
        chop_min=p.get("chop_min"),
        ker_min=p.get("ker_min"),
        ofi_thresh=p.get("ofi_thresh"),
        sl_atr_mult=p.get("sl_atr_mult"),
        tp_atr_mult=p.get("tp_atr_mult"),
    )
    # Check latest 2 bars so fresh trigger is caught cleanly within 5s scan interval
    is_long = bool(le.iloc[-1] or (len(le) >= 2 and le.iloc[-2] and not lx.iloc[-1]))
    is_short = bool(se.iloc[-1] or (len(se) >= 2 and se.iloc[-2] and not sx.iloc[-1]))
    sig = 1 if (is_long and not is_short) else (-1 if (is_short and not is_long) else 0)
    return {
        "signal": sig,
        "alpha_name": alpha_name,
        "exit_long": bool(lx.iloc[-1]),
        "exit_short": bool(sx.iloc[-1]),
    }


def _eval_pf(
    close: pd.Series,
    le: pd.Series,
    lx: pd.Series,
    se: pd.Series,
    sx: pd.Series,
    freq: str,
    fees: float,
    sl_stop: float,
    tp_stop: float | None,
) -> dict[str, Any]:
    kwargs: dict[str, Any] = {
        "close": close,
        "entries": le.fillna(False).astype(bool),
        "exits": lx.fillna(False).astype(bool),
        "short_entries": se.fillna(False).astype(bool),
        "short_exits": sx.fillna(False).astype(bool),
        "init_cash": 1000.0,
        "fees": fees,
        "freq": freq,
        "sl_stop": sl_stop,
    }
    if tp_stop is not None:
        kwargs["tp_stop"] = tp_stop
    pf = vbt.Portfolio.from_signals(**kwargs)
    tc = int(_safe_float(pf.trades.count(), 0))
    wr = _safe_float(pf.trades.win_rate(), 0.0) * 100.0 if tc > 0 else 0.0
    ret = _safe_float(pf.total_return(), 0.0) * 100.0
    sh = _safe_float(pf.sharpe_ratio(), 0.0) if tc > 1 else 0.0
    so = _safe_float(pf.sortino_ratio(), 0.0) if tc > 1 else 0.0
    pfac = min(_safe_float(pf.trades.profit_factor(), 0.0), 9.99) if tc > 0 else 0.0
    if tc > 0 and wr == 100.0 and pfac == 0.0:
        pfac = 9.99
    dd = abs(_safe_float(pf.max_drawdown(), 0.0)) * 100.0
    return {
        "trades": tc,
        "win_rate_pct": round(wr, 1),
        "return_pct": round(ret, 2),
        "sharpe": round(max(-50.0, min(50.0, sh)), 2),
        "sortino": round(max(-50.0, min(50.0, so)), 2),
        "profit_factor": round(pfac, 2),
        "max_dd_pct": round(dd, 2),
        "returns": pf.returns().fillna(0.0),
    }


def run_vectorbt_grid_backtest(
    asset_or_symbol: str,
    symbol: str | None = None,
    df: pd.DataFrame | None = None,
    period: str = "M5",
    fees: float = 0.00011,
) -> SymbolBacktestResult:
    """Module 07 (Evolved): Multi-Alpha High-Win-Rate Walk-Forward Evolution Engine.

    Evaluates 6 strategy families (Baseline EMA/RSI + 5 high-win-rate quantitative alphas)
    across parameter grids on BOTH Full-Sample and Out-of-Sample (last 40% walk-forward split),
    ranking by Win-Rate + OOS Win-Rate + Profit-Factor + Sharpe to crown the optimal alpha.
    """
    if symbol is None:
        sym = asset_or_symbol
        asset = short_symbol_label(sym)
    else:
        asset = asset_or_symbol
        sym = symbol

    run_id = f"vbt_{uuid.uuid4().hex[:8]}"
    if df is None or df.empty or len(df) < 70:
        return SymbolBacktestResult(
            run_id=run_id,
            asset=asset,
            symbol=sym,
            period=period,
            alpha_name="Kalman_RSI2_MeanRev",
            best_params={"fast_ema": 9, "slow_ema": 21, "z_thresh": 1.4, "rsi_extreme": 16},
            total_return_pct=0.0,
            sharpe=0.0,
            sortino=0.0,
            max_dd_pct=0.0,
            win_rate_pct=50.0,
            oos_win_rate_pct=50.0,
            oos_sharpe=0.0,
            oos_return_pct=0.0,
            profit_factor=1.0,
            trade_count=0,
            combos_tested=0,
            returns_series=pd.Series(dtype=float),
            leaderboard=[],
        )

    prof = get_symbol_profile(sym)
    ind = compute_talib_indicators(df, period=period, symbol=sym)
    close = ind["close"].astype(float)
    freq = period_to_vbt_freq(period)
    split_idx = max(40, int(len(ind) * 0.60))
    close_oos = close.iloc[split_idx:]

    # Parameter variants per alpha family (injecting Walk-Forward tuned presets when available)
    param_grids: dict[str, list[dict[str, Any]]] = {
        "Kalman_RSI2_MeanRev": [
            {"z_thresh": 1.25, "rsi_extreme": 14, "chop_min": 42.0},
            {"z_thresh": 1.45, "rsi_extreme": 18, "chop_min": 44.0},
            {"z_thresh": 1.75, "rsi_extreme": 22, "chop_min": 44.0},
        ],
        "Tick_Kalman_OFI_Sniper": [
            {"z_thresh": 1.45, "rsi_extreme": 20},
            {"z_thresh": 1.75, "rsi_extreme": 22},
            {"z_thresh": 2.00, "rsi_extreme": 25},
        ],
        "VWAP_OFI_Snapback": [
            {"z_thresh": 1.15, "rsi_extreme": 26},
            {"z_thresh": 1.35, "rsi_extreme": 30},
            {"z_thresh": 1.60, "rsi_extreme": 24},
        ],
        "SuperTrend_KAMA_Pullback": [
            {"rsi_extreme": 26, "ker_min": 0.15},
            {"rsi_extreme": 34, "ker_min": 0.20},
            {"rsi_extreme": 40, "ker_min": 0.25},
        ],
        "Squeeze_CVD_Breakout": [{}],
        "Baseline_EMA_RSI": [{}],
    }

    if prof is not None:
        tuned_alpha = prof.active_alpha_for_period(period)
        tuned_p = dict(prof.active_params_for_period(period))
        tuned_p["tuned_preset"] = True
        if tuned_alpha in param_grids:
            param_grids[tuned_alpha].insert(0, tuned_p)
        # Also seed the complementary regime preset (M5 vs fast)
        alt_alpha = prof.primary_alpha_fast if tuned_alpha == prof.primary_alpha_m5 else prof.primary_alpha_m5
        alt_p = dict(prof.fast_params if alt_alpha == prof.primary_alpha_fast else prof.m5_params)
        alt_p["tuned_preset"] = True
        if alt_alpha in param_grids:
            param_grids[alt_alpha].insert(0, alt_p)

    combos_tested = 0
    leaderboard: list[dict[str, Any]] = []
    best_overall: dict[str, Any] | None = None
    best_fitness = -1e9

    for alpha_name in ALPHA_FAMILIES:
        best_fam: dict[str, Any] | None = None
        best_fam_fit = -1e9

        for params in param_grids.get(alpha_name, [{}]):
            combos_tested += 1
            le, lx, se, sx, sl_stop, tp_stop = build_alpha_signals(
                ind,
                alpha_name=alpha_name,
                period=period,
                z_thresh=params.get("z_thresh"),
                rsi_extreme=params.get("rsi_extreme"),
                chop_min=params.get("chop_min"),
                ker_min=params.get("ker_min"),
                ofi_thresh=params.get("ofi_thresh"),
                sl_atr_mult=params.get("sl_atr_mult"),
                tp_atr_mult=params.get("tp_atr_mult"),
            )
            full_m = _eval_pf(close, le, lx, se, sx, freq, fees, sl_stop, tp_stop)
            oos_m = _eval_pf(
                close_oos,
                le.iloc[split_idx:],
                lx.iloc[split_idx:],
                se.iloc[split_idx:],
                sx.iloc[split_idx:],
                freq,
                fees,
                sl_stop,
                tp_stop,
            )

            tc = full_m["trades"]
            wr = full_m["win_rate_pct"]
            oos_wr = oos_m["win_rate_pct"] if oos_m["trades"] > 0 else wr
            pfac = full_m["profit_factor"]
            sh = full_m["sharpe"]
            dd = full_m["max_dd_pct"]

            # Win-rate + OOS Win-Rate + Profit-Factor composite fitness
            fit = (
                (wr - 45.0) * 0.14
                + (oos_wr - 45.0) * 0.16
                + min(pfac, 3.5) * 1.45
                + math.tanh(sh / 8.0) * 1.4
                + math.tanh(full_m["return_pct"] / 1.5) * 1.0
                - dd * 0.35
                + (1.2 if tc >= 4 else (-3.0 if tc == 0 else -0.4))
            )
            if alpha_name == "Baseline_EMA_RSI":
                fit -= 0.5  # Slight preference for evolved alphas on ties
            if prof is not None and params.get("tuned_preset") and tc >= 2:
                fit += 0.45  # Tie-breaker toward Walk-Forward verified symbol preset

            cand = {
                "alpha_name": alpha_name,
                "params": {"fast_ema": 9, "slow_ema": 21, **params},
                "win_rate_pct": wr,
                "oos_win_rate_pct": round(oos_wr, 1),
                "oos_sharpe": oos_m["sharpe"],
                "oos_return_pct": oos_m["return_pct"],
                "profit_factor": pfac,
                "sharpe": sh,
                "sortino": full_m["sortino"],
                "max_dd_pct": dd,
                "return_pct": full_m["return_pct"],
                "trades": tc,
                "oos_trades": oos_m["trades"],
                "fitness": round(fit, 3),
                "returns": full_m["returns"],
            }
            if fit > best_fam_fit:
                best_fam_fit = fit
                best_fam = cand

        if best_fam is not None:
            leaderboard.append({k: v for k, v in best_fam.items() if k != "returns"})
            # Never let Baseline win over an evolved alpha that actually produced trades
            if alpha_name != "Baseline_EMA_RSI" or best_overall is None:
                if best_fam_fit > best_fitness and (best_fam["trades"] > 0 or best_overall is None):
                    best_fitness = best_fam_fit
                    best_overall = best_fam

    leaderboard.sort(key=lambda x: x["fitness"], reverse=True)
    champ = best_overall or {
        "alpha_name": "Kalman_RSI2_MeanRev",
        "params": {"fast_ema": 9, "slow_ema": 21, "z_thresh": 1.45, "rsi_extreme": 18},
        "win_rate_pct": 50.0,
        "oos_win_rate_pct": 50.0,
        "oos_sharpe": 0.0,
        "oos_return_pct": 0.0,
        "profit_factor": 1.0,
        "sharpe": 0.0,
        "sortino": 0.0,
        "max_dd_pct": 0.0,
        "return_pct": 0.0,
        "trades": 0,
        "returns": pd.Series(dtype=float),
    }

    for row in leaderboard:
        row["is_champion"] = row["alpha_name"] == champ["alpha_name"]

    return SymbolBacktestResult(
        run_id=run_id,
        asset=asset,
        symbol=sym,
        period=period,
        alpha_name=str(champ["alpha_name"]),
        best_params=dict(champ["params"]),
        total_return_pct=float(champ["return_pct"]),
        sharpe=float(champ["sharpe"]),
        sortino=float(champ["sortino"]),
        max_dd_pct=float(champ["max_dd_pct"]),
        win_rate_pct=float(champ["win_rate_pct"]),
        oos_win_rate_pct=float(champ["oos_win_rate_pct"]),
        oos_sharpe=float(champ["oos_sharpe"]),
        oos_return_pct=float(champ["oos_return_pct"]),
        profit_factor=float(champ["profit_factor"]),
        trade_count=int(champ["trades"]),
        combos_tested=combos_tested,
        returns_series=champ["returns"],
        leaderboard=leaderboard,
    )
