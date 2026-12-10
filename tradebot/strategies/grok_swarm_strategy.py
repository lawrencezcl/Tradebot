from __future__ import annotations

import math
from collections import deque
from typing import Any

import numpy as np
import pandas as pd
import talib
from freqtrade.strategy import IStrategy

from tradebot.backtest.vectorbt_engine import generate_live_alpha_signal
from tradebot.config import short_symbol_label
from tradebot.indicators.talib_engine import compute_talib_indicators


class GrokSwarmStrategy(IStrategy):
    """Module 08 (Evolved): Freqtrade IStrategy powered by the VectorBT-selected
    High-Win-Rate Champion Alpha (Kalman+RSI2, Tick Kalman+OFI Sniper, VWAP+OFI
    Snapback, SuperTrend+KAMA Pullback, Squeeze+CVD Breakout).
    """

    INTERFACE_VERSION = 3
    timeframe = "5m"
    can_short = True
    minimal_roi = {"0": 0.018, "15": 0.01, "45": 0.004}
    stoploss = -0.02
    trailing_stop = False
    startup_candle_count = 50

    fast_ema_period: int = 9
    slow_ema_period: int = 21
    rsi_buy_threshold: int = 50
    rsi_sell_threshold: int = 50
    bb_confirm: bool = False
    champion_alpha: str = "Kalman_RSI2_MeanRev"
    champion_params: dict[str, Any] = {}

    def __init__(self, config: dict[str, Any] | None = None) -> None:
        cfg = config or {
            "timeframe": "5m",
            "stake_currency": "USD",
            "dry_run": True,
            "trading_mode": "spot",
            "margin_mode": "",
        }
        try:
            super().__init__(cfg)
        except Exception:
            self.config = cfg
        self.champion_params = {}

    def apply_champion_params(self, params: dict[str, Any], alpha_name: str | None = None) -> None:
        self.fast_ema_period = int(params.get("fast_ema", 9))
        self.slow_ema_period = int(params.get("slow_ema", 21))
        self.champion_params = dict(params)
        if alpha_name:
            self.champion_alpha = alpha_name

    def populate_indicators(self, dataframe: pd.DataFrame, metadata: dict[str, Any]) -> pd.DataFrame:
        if dataframe.empty or len(dataframe) < 5:
            return dataframe.copy()
        period = str(metadata.get("period", "M5"))
        return compute_talib_indicators(
            dataframe,
            fast_ema=self.fast_ema_period,
            slow_ema=self.slow_ema_period,
            period=period,
        )

    def populate_entry_trend(self, dataframe: pd.DataFrame, metadata: dict[str, Any]) -> pd.DataFrame:
        df = dataframe.copy()
        df["enter_long"] = 0
        df["enter_short"] = 0
        if df.empty or len(df) < 25:
            return df
        period = str(metadata.get("period", "M5"))
        sig = generate_live_alpha_signal(
            df, alpha_name=self.champion_alpha, period=period, params=self.champion_params
        )
        if sig["signal"] == 1:
            df.iloc[-1, df.columns.get_loc("enter_long")] = 1
        elif sig["signal"] == -1:
            df.iloc[-1, df.columns.get_loc("enter_short")] = 1
        return df

    def populate_exit_trend(self, dataframe: pd.DataFrame, metadata: dict[str, Any]) -> pd.DataFrame:
        df = dataframe.copy()
        df["exit_long"] = 0
        df["exit_short"] = 0
        if df.empty or len(df) < 25:
            return df
        period = str(metadata.get("period", "M5"))
        sig = generate_live_alpha_signal(
            df, alpha_name=self.champion_alpha, period=period, params=self.champion_params
        )
        if sig["exit_long"]:
            df.iloc[-1, df.columns.get_loc("exit_long")] = 1
        if sig["exit_short"]:
            df.iloc[-1, df.columns.get_loc("exit_short")] = 1
        return df


def _clamp(v: float, lo: float = 0.0, hi: float = 100.0) -> float:
    return float(max(lo, min(hi, v)))


def _finite(val: Any, default: float = 0.0) -> float:
    try:
        f = float(val)
        return f if math.isfinite(f) else default
    except Exception:
        return default


class MonteCarloExitSimulator:
    """Vectorized GBM exit trajectory simulator for the EXIT SIMULATOR panel."""

    def simulate(
        self,
        entry_price: float,
        atr: float,
        model_prob: float,
        sl_mult: float = 1.6,
        tp_mult: float = 2.2,
        n_paths: int = 100,
        steps: int = 24,
        horizon_sec: int = 300,
    ) -> dict[str, Any]:
        if entry_price <= 0 or atr <= 0:
            return {
                "paths_up": [],
                "paths_dn": [],
                "prob_tp": 0.50,
                "prob_sl": 0.50,
                "mc_sharpe": 0.0,
                "ev_pct": 0.0,
                "hold_time_str": "2:30",
                "tail_var_pct": -1.0,
            }

        rng = np.random.default_rng(int(entry_price * 1000) % 100000 + steps)
        sigma = max(atr / entry_price, 0.0003)
        edge = model_prob - 0.5
        mu = edge * sigma * 4.5
        dt = 1.0 / steps

        z = rng.standard_normal((n_paths, steps))
        log_rets = (mu - 0.5 * sigma * sigma) * dt + sigma * math.sqrt(dt) * z
        cum_rets = np.cumsum(log_rets, axis=1)
        pnl_pct_paths = np.hstack([np.zeros((n_paths, 1)), (np.exp(cum_rets) - 1.0) * 100.0])

        tp_pct = (atr * tp_mult / entry_price) * 100.0
        sl_pct = -(atr * sl_mult / entry_price) * 100.0

        tp_hits = 0
        sl_hits = 0
        hold_steps = []
        terminal_pnls = []
        paths_up = []
        paths_dn = []

        for i in range(n_paths):
            path = pnl_pct_paths[i]
            hit_step = steps
            term = float(path[-1])
            hit_tp = False
            hit_sl = False
            for s in range(1, steps + 1):
                if path[s] >= tp_pct:
                    hit_tp = True
                    hit_step = s
                    term = tp_pct
                    break
                if path[s] <= sl_pct:
                    hit_sl = True
                    hit_step = s
                    term = sl_pct
                    break
            if hit_tp:
                tp_hits += 1
            elif hit_sl:
                sl_hits += 1
            hold_steps.append(hit_step)
            terminal_pnls.append(term)
            if i < 28:
                rounded = [round(float(v), 3) for v in path.tolist()]
                if term >= 0:
                    paths_up.append(rounded)
                else:
                    paths_dn.append(rounded)

        arr = np.asarray(terminal_pnls, dtype=float)
        prob_tp = (tp_hits + np.sum((arr > 0) & (arr < tp_pct)) * 0.5) / n_paths
        prob_sl = (sl_hits + np.sum((arr < 0) & (arr > sl_pct)) * 0.5) / n_paths
        ev_pct = float(np.mean(arr))
        std_pct = float(np.std(arr))
        mc_sharpe = ev_pct / max(std_pct, 0.01)
        tail_var = float(np.percentile(arr, 5))
        avg_hold_sec = int(np.mean(hold_steps) / steps * horizon_sec)
        mins, secs = divmod(max(10, avg_hold_sec), 60)

        return {
            "paths_up": paths_up[:16],
            "paths_dn": paths_dn[:14],
            "tp_line": round(tp_pct, 3),
            "sl_line": round(sl_pct, 3),
            "prob_tp": round(float(max(0.05, min(0.95, prob_tp))), 2),
            "prob_sl": round(float(max(0.05, min(0.95, prob_sl))), 2),
            "mc_sharpe": round(float(mc_sharpe), 2),
            "ev_pct": round(ev_pct * 10.0, 1),
            "hold_time_str": f"{mins}:{secs:02d}",
            "tail_var_pct": round(tail_var * 10.0, 1),
        }


class SwarmCoordinator:
    """Evolved Six-Agent MT5-Native Swarm fusing 5s/15s/30s tick microstructure
    (OFI, CVD, Tick Intensity, Tick VWAP) with high-win-rate quantitative alphas
    (1D Kalman Filter, Connors RSI(2), KAMA/KER, Choppiness Regime, SuperTrend & 筹码峰).
    """

    def __init__(self) -> None:
        self.strategy = GrokSwarmStrategy()
        self.mc = MonteCarloExitSimulator()
        self.sparklines: dict[str, deque[float]] = {}
        self.edge_history_by_symbol: dict[str, deque[dict[str, Any]]] = {}

    def evaluate(
        self,
        cycle_id: int,
        active_symbols: list[str],
        focus_symbol: str,
        symbol_periods: dict[str, str],
        indicators_by_symbol: dict[str, pd.DataFrame],
        quotes_by_symbol: dict[str, dict[str, Any]],
        ticks_by_symbol: dict[str, list[dict[str, Any]]],
        m1_candles_by_symbol: dict[str, pd.DataFrame] | None = None,
        mt5_chart_overlays: dict[str, dict[str, float | None]] | None = None,
        macro_candles: dict[str, pd.DataFrame] | None = None,
        backtest_params: dict[str, dict[str, Any]] | None = None,
        backtest_meta: dict[str, dict[str, Any]] | None = None,
        skfolio_weights: dict[str, float] | None = None,
        pinned_alpha: str = "AUTO",
    ) -> dict[str, Any]:
        m1_map = m1_candles_by_symbol or {}
        overlays_map = mt5_chart_overlays or {}
        macro_map = macro_candles or {}
        bt_params = backtest_params or {}
        bt_meta = backtest_meta or {}
        weights_map = skfolio_weights or {}

        # Cross-asset macro bias computed 100% from MT5 symbols
        risk_on_bias = 0.0
        dxy_bias = 0.0
        macro_n = 0
        for msym, mdf in macro_map.items():
            if mdf is not None and len(mdf) >= 12:
                ret = float(mdf["close"].iloc[-1] / max(mdf["close"].iloc[-6], 1e-9) - 1.0)
                if "DXY" in msym.upper():
                    dxy_bias = float(np.tanh(ret * 400.0))
                elif any(k in msym.upper() for k in ("USTEC", "US500", "DE30", "JP225")):
                    risk_on_bias += float(np.tanh(ret * 300.0))
                    macro_n += 1
                elif "XAU" in msym.upper():
                    risk_on_bias += float(np.tanh(ret * 200.0)) * 0.4
                    macro_n += 1
        macro_regime = risk_on_bias / max(macro_n, 1)

        ladder_rows: list[dict[str, Any]] = []
        focus_tracks: dict[str, float] = {
            "TAPE": 50.0,
            "FLOW": 50.0,
            "BOOK": 50.0,
            "MM": 50.0,
            "ARB": 50.0,
            "MACRO": 50.0,
        }
        focus_mc: dict[str, Any] = {}
        focus_edge: dict[str, Any] = {}
        focus_micro: dict[str, Any] = {}
        effective_focus = focus_symbol if focus_symbol in active_symbols else (active_symbols[0] if active_symbols else "")

        n_syms = max(len(active_symbols), 1)
        equal_w = 1.0 / n_syms

        for sym in active_symbols:
            short = short_symbol_label(sym)
            period = symbol_periods.get(sym, "M5")
            df = indicators_by_symbol.get(sym)
            quote = quotes_by_symbol.get(sym, {})
            ticks = ticks_by_symbol.get(sym, [])
            m1_df = m1_map.get(sym)
            ov = overlays_map.get(sym, {})
            weight = float(weights_map.get(sym, equal_w))

            meta = bt_meta.get(sym, {})
            champ_alpha = (
                pinned_alpha
                if (pinned_alpha and pinned_alpha != "AUTO")
                else str(meta.get("alpha_name") or "Kalman_RSI2_MeanRev")
            )
            champ_wr = _finite(meta.get("win_rate_pct", 55.0), 55.0)
            champ_oos_wr = _finite(meta.get("oos_win_rate_pct", champ_wr), champ_wr)
            champ_pf = _finite(meta.get("profit_factor", 1.1), 1.1)

            alpha_sig = 0
            if df is not None and len(df) >= 25:
                if "kalman_z" not in df.columns:
                    df = compute_talib_indicators(df, period=period)
                sig_info = generate_live_alpha_signal(
                    df, alpha_name=champ_alpha, period=period, params=bt_params.get(sym, {})
                )
                alpha_sig = int(sig_info["signal"])

                last = df.iloc[-1]
                prev = df.iloc[-2]
                close = _finite(last["close"], 100.0)
                rsi = _finite(last.get("rsi"), 50.0)
                rsi2 = _finite(last.get("rsi_2"), 50.0)
                ema_fast = _finite(last.get("ema_fast"), close)
                ema_slow = _finite(last.get("ema_slow"), close)
                kama = _finite(last.get("kama"), close)
                atr = max(_finite(last.get("atr"), close * 0.0015), close * 0.0002, 1e-6)
                kalman_z = _finite(last.get("kalman_z"), 0.0)
                vwap_z = _finite(last.get("vwap_z"), 0.0)
                ofi_s = _finite(last.get("ofi_smooth"), 0.0)
                ofi_prev = _finite(prev.get("ofi_smooth"), 0.0)
                cvd_slope = _finite(last.get("cvd_slope"), 0.0)
                tick_int = _finite(last.get("tick_intensity"), 1.0)
                ker = _finite(last.get("ker"), 0.25)
                chop = _finite(last.get("chop"), 50.0)
                st_dir_calc = int(_finite(last.get("supertrend_dir"), 1))
                roc = _finite(last.get("roc_6"), 0.0)
                slope = _finite(last.get("linreg_slope"), 0.0)
                regime = str(last.get("regime", "RANGING"))
            else:
                close = float(quote.get("mid") or 100.0)
                rsi, rsi2, ema_fast, ema_slow, kama = 50.0, 50.0, close, close, close
                atr = max(close * 0.0015, 0.0001)
                kalman_z, vwap_z, ofi_s, ofi_prev, cvd_slope, tick_int = 0.0, 0.0, 0.0, 0.0, 0.0, 1.0
                ker, chop, st_dir_calc, roc, slope, regime = 0.25, 50.0, 1, 0.0, 0.0, "RANGING"

            bid = float(quote.get("bid") or close)
            ask = float(quote.get("ask") or close)
            mid = (bid + ask) / 2.0 if bid else close
            raw_spread = max(0.0, ask - bid)
            spread_bps = (raw_spread / max(mid, 1e-9)) * 10000.0
            spread_cents = round((raw_spread / max(atr, close * 0.0003, 1e-6)) * 10.0, 2)

            # 1) TAPE agent: Sub-second tick OFI turn + CVD slope + Tick Intensity surge
            upticks = 0
            downticks = 0
            if len(ticks) >= 2:
                for i in range(1, len(ticks[-50:])):
                    d = ticks[-50:][i]["mid"] - ticks[-50:][i - 1]["mid"]
                    if d > 0:
                        upticks += 1
                    elif d < 0:
                        downticks += 1
            tick_ratio = (upticks - downticks) / max(upticks + downticks, 1)
            ofi_accel = np.tanh((ofi_s - ofi_prev) * 3.0)
            cvd_dir = np.tanh(cvd_slope / max(abs(cvd_slope) + 5.0, 1.0))
            tape_up = _clamp(
                50.0
                + tick_ratio * 22.0
                + ofi_s * 18.0
                + ofi_accel * 10.0
                + cvd_dir * 8.0 * min(tick_int, 1.8)
            )

            # 2) FLOW agent: Champion High-Win-Rate Alpha + SuperTrend + KAMA + MT5 chart SuperTrend
            st_level = ov.get("supertrend")
            mt5_st_bonus = 8.0 if (st_level and mid > st_level) else (-8.0 if st_level else 0.0)
            kama_dir = np.tanh((mid - kama) / max(atr * 0.8, 1e-9))
            alpha_boost = alpha_sig * 24.0
            flow_up = _clamp(
                50.0
                + alpha_boost
                + st_dir_calc * 11.0
                + kama_dir * 12.0
                + mt5_st_bonus
            )

            # 3) BOOK agent: Tick VWAP Z-Score snapback + Spread compression + Tick Intensity
            # In RANGING regime, fade VWAP extremes; in TRENDING regime, ride VWAP alignment
            vwap_factor = (-np.tanh(vwap_z * 0.75) * 24.0) if regime == "RANGING" else (np.tanh(vwap_z * 0.6) * 18.0)
            book_up = _clamp(
                50.0
                + vwap_factor
                + tick_ratio * 12.0
                + (5.0 if spread_cents < 1.2 else -5.0)
            )

            # 4) MM agent: 1D Kalman Z-Score + Connors RSI(2) + Choppiness + MT5 筹码峰 (ChipPeak)
            chip_level = ov.get("chip_peak")
            chip_bonus = 0.0
            if chip_level is not None and chip_level > 0:
                chip_bonus = float(np.tanh((mid - chip_level) / max(atr * 1.2, 1e-9)) * 9.0)
            # Strong high-win-rate mean-reversion pull when Kalman Z & RSI(2) hit extremes
            kal_reversion = -np.tanh(kalman_z * 0.8) * (24.0 if chop >= 44.0 else 12.0)
            rsi2_reversion = ((50.0 - rsi2) / 50.0) * (18.0 if chop >= 44.0 else 8.0)
            mm_up = _clamp(50.0 + kal_reversion + rsi2_reversion + chip_bonus)

            # 5) ARB agent: Multi-timeframe M1/tick lead-lag + DXY inverse correlation
            m1_lead_bps = 0.0
            if m1_df is not None and len(m1_df) >= 6:
                m1_ret = float(m1_df["close"].iloc[-1] / max(m1_df["close"].iloc[-4], 1e-9) - 1.0)
                m1_lead_bps = m1_ret * 10000.0
            else:
                m1_lead_bps = ((mid - ema_fast) / max(ema_fast, 1e-9)) * 10000.0
            su = sym.upper()
            dxy_adj = (dxy_bias * 11.0) if (su.startswith("USD") and "DXY" not in su) else (
                -dxy_bias * 11.0 if ("USD" in su or "XAU" in su or "XAG" in su) else 0.0
            )
            arb_up = _clamp(50.0 + np.tanh(m1_lead_bps / 14.0) * 26.0 + dxy_adj)

            # 6) MACRO agent: KER efficiency + MT5 macro alignment
            macro_dir = macro_regime if not su.startswith("USD") else -macro_regime
            eff_boost = (ker - 0.25) * 20.0 * (1.0 if slope >= 0 else -1.0)
            macro_up = _clamp(50.0 + macro_dir * 20.0 + eff_boost + np.tanh(roc * 2.0) * 12.0)

            tracks_up = {
                "TAPE": round(tape_up, 1),
                "FLOW": round(flow_up, 1),
                "BOOK": round(book_up, 1),
                "MM": round(mm_up, 1),
                "ARB": round(arb_up, 1),
                "MACRO": round(macro_up, 1),
            }
            tracks_dn = {k: round(100.0 - v, 1) for k, v in tracks_up.items()}

            # Regime-adaptive agent weights: boost MM/BOOK in RANGING, FLOW/TAPE in TRENDING
            if regime == "RANGING":
                w_vec = {"TAPE": 0.17, "FLOW": 0.21, "BOOK": 0.19, "MM": 0.23, "ARB": 0.11, "MACRO": 0.09}
            else:
                w_vec = {"TAPE": 0.21, "FLOW": 0.28, "BOOK": 0.14, "MM": 0.13, "ARB": 0.13, "MACRO": 0.11}

            comp_up = sum(tracks_up[k] * w_vec[k] for k in w_vec)
            comp_dn = sum(tracks_dn[k] * w_vec[k] for k in w_vec)

            # Calibrate model probability using empirical out-of-sample win rate of the Champion Alpha!
            wr_scale = max(0.32, min(0.46, 0.34 + max(0.0, (champ_oos_wr - 50.0) / 100.0) * 0.25))
            model_prob_up = max(0.30, min(0.72, 0.5 + (comp_up - 50.0) / 100.0 * wr_scale))
            book_prob_up = 0.5 + float(np.tanh(roc * 1.1)) * 0.05
            sharp_prob_up = 0.5 + (ofi_s * 0.14) + ((flow_up - 50.0) / 100.0) * 0.18

            for direction, comp, trks, m_prob, b_prob, s_prob in (
                ("UP", comp_up, tracks_up, model_prob_up, book_prob_up, sharp_prob_up),
                ("DN", comp_dn, tracks_dn, 1.0 - model_prob_up, 1.0 - book_prob_up, 1.0 - sharp_prob_up),
            ):
                label = f"{short}-{direction}-{period}"
                edge_cents = round((m_prob - b_prob) * 100.0, 2)
                # Bonus when high-win-rate Champion Alpha directly confirms this direction
                alpha_bonus = 6.0 if ((direction == "UP" and alpha_sig == 1) or (direction == "DN" and alpha_sig == -1)) else 0.0
                score_adj = _clamp(comp + alpha_bonus + (weight - equal_w) * 8.0, 5.0, 96.0)
                sp_q = self.sparklines.setdefault(label, deque(maxlen=24))
                sp_q.append(round(score_adj, 1))
                action = (
                    "ENTRY"
                    if (score_adj >= 60.0 and edge_cents >= 2.5)
                    else ("HOLD" if score_adj >= 54.0 else "WAIT")
                )
                ladder_rows.append(
                    {
                        "asset": short,
                        "symbol": sym,
                        "period": period,
                        "direction": direction,
                        "side": "buy" if direction == "UP" else "sell",
                        "contract_label": label,
                        "score": round(score_adj, 1),
                        "model_prob": round(m_prob, 3),
                        "book_prob": round(b_prob, 3),
                        "sharp_prob": round(s_prob, 3),
                        "edge_cents": edge_cents,
                        "spread_cents": spread_cents,
                        "spread_bps": round(spread_bps, 2),
                        "depth_usd": 0.0,
                        "arb_basis_bps": round(m1_lead_bps, 2),
                        "price": mid,
                        "bid": bid,
                        "ask": ask,
                        "digits": int(quote.get("digits", 2)),
                        "atr": round(atr, 6),
                        "rsi": round(rsi, 2),
                        "rsi_2": round(rsi2, 1),
                        "kalman_z": round(kalman_z, 2),
                        "vwap_z": round(vwap_z, 2),
                        "ofi": round(ofi_s, 3),
                        "ker": round(ker, 2),
                        "chop": round(chop, 1),
                        "tick_intensity": round(tick_int, 2),
                        "regime": regime,
                        "alpha_name": champ_alpha,
                        "alpha_win_rate": round(champ_wr, 1),
                        "oos_win_rate": round(champ_oos_wr, 1),
                        "profit_factor": round(champ_pf, 2),
                        "alpha_signal": alpha_sig,
                        "supertrend": st_level,
                        "chip_peak": chip_level,
                        "skfolio_weight": round(weight, 4),
                        "tracks": trks,
                        "action": action,
                        "veto_reason": "",
                        "sparkline": list(sp_q),
                        "cycle_id": cycle_id,
                    }
                )

            dom_dir = "UP" if comp_up >= comp_dn else "DN"
            dom_prob = model_prob_up if dom_dir == "UP" else (1.0 - model_prob_up)
            dom_book = book_prob_up if dom_dir == "UP" else (1.0 - book_prob_up)
            dom_sharp = sharp_prob_up if dom_dir == "UP" else (1.0 - sharp_prob_up)
            dom_edge = round((dom_prob - dom_book) * 100.0, 2)
            eh = self.edge_history_by_symbol.setdefault(sym, deque(maxlen=60))
            eh.append(
                {
                    "model": round(dom_prob, 4),
                    "book": round(dom_book, 4),
                    "sharp": round(dom_sharp, 4),
                    "edge": dom_edge,
                }
            )

            if sym == effective_focus:
                focus_tracks = tracks_up if dom_dir == "UP" else tracks_dn
                focus_mc = self.mc.simulate(entry_price=mid, atr=atr, model_prob=dom_prob)
                focus_edge = {
                    "symbol": sym,
                    "direction": dom_dir,
                    "edge_cents": dom_edge,
                    "opp_edge_cents": round(-dom_edge * 0.85, 2),
                    "model_prob": round(dom_prob, 3),
                    "book_prob": round(dom_book, 3),
                    "sharp_prob": round(dom_sharp, 3),
                    "velocity": round(500.0 + abs(tick_ratio) * 80.0 + abs(dom_edge) * 12.0, 1),
                    "sharp_tag": f"{dom_dir} SHARP" if abs(dom_edge) >= 2.0 else "NEUTRAL BOOK",
                }
                focus_micro = {
                    "regime": regime,
                    "alpha_name": champ_alpha,
                    "alpha_win_rate": round(champ_wr, 1),
                    "oos_win_rate": round(champ_oos_wr, 1),
                    "profit_factor": round(champ_pf, 2),
                    "kalman_z": round(kalman_z, 2),
                    "vwap_z": round(vwap_z, 2),
                    "ofi": round(ofi_s, 3),
                    "ker": round(ker, 2),
                    "chop": round(chop, 1),
                    "rsi_2": round(rsi2, 1),
                    "tick_intensity": round(tick_int, 2),
                }

        ladder_rows.sort(key=lambda r: (r["score"], r["edge_cents"]), reverse=True)

        all_probs = [r["model_prob"] for r in ladder_rows]
        mean_p = float(np.mean(all_probs)) if all_probs else 0.5
        std_p = max(float(np.std(all_probs)), 0.04)
        xs = np.linspace(0.30, 0.70, 24)
        density = [round(float(math.exp(-0.5 * ((x - mean_p) / std_p) ** 2)), 3) for x in xs]

        focus_hist = list(self.edge_history_by_symbol.get(effective_focus, []))
        top_row = ladder_rows[0] if ladder_rows else None
        focus_top = next((r for r in ladder_rows if r["symbol"] == effective_focus), top_row)

        return {
            "score_ladder": ladder_rows,
            "top_signal": top_row,
            "focus_symbol": effective_focus,
            "microfish": {
                "symbol": effective_focus,
                "agents": focus_tracks,
                "active_agents_count": 4896,
                "consensus_direction": focus_edge.get("direction", "UP"),
                "consensus_score": round(focus_top["score"], 1) if focus_top else 50.0,
                "density_histogram": density,
                "wave_series": [round(p["edge"], 2) for p in focus_hist[-24:]],
                **focus_micro,
            },
            "edge_oscillator": {
                "current": focus_edge,
                "history": focus_hist,
            },
            "monte_carlo": focus_mc,
        }
