from __future__ import annotations

import logging
import time
import uuid
from datetime import datetime, timezone
from typing import Any

from tradebot.config import period_seconds
from tradebot.storage.duckdb_store import DuckDBStore

logger = logging.getLogger(__name__)


def _as_dict(obj: Any) -> dict[str, Any]:
    if obj is None:
        return {}
    if isinstance(obj, dict):
        return obj
    if hasattr(obj, "to_dict") and callable(obj.to_dict):
        return dict(obj.to_dict())
    return {}


def _safe_float(val: Any, default: float = 0.0) -> float:
    try:
        f = float(val)
        if f != f or f in (float("inf"), float("-inf")):
            return default
        return f
    except (TypeError, ValueError):
        return default


def _bar_ts_unix(bar: dict[str, Any]) -> int:
    if bar.get("ts") is not None:
        try:
            return int(bar["ts"])
        except (TypeError, ValueError):
            pass
    t_str = str(bar.get("time") or "").rstrip("Z")
    if t_str:
        try:
            return int(datetime.fromisoformat(t_str).replace(tzinfo=timezone.utc).timestamp())
        except ValueError:
            pass
    return 0


class KronosShadowTracker:
    """Zero-money Shadow Validation Tracker for Kronos + Gemini signals.

    Logs every Kronos prediction + Gemini verdict into DuckDB and evaluates open shadow
    signals bar-by-bar against subsequent real MT5 K-line high/low bars
    (OPEN -> HIT_TP / HIT_SL / EXPIRED) with simulated R-multiples and win rate.
    """

    def __init__(self, store: DuckDBStore) -> None:
        self.store = store

    def record_prediction_and_shadow(
        self,
        *,
        prediction_id: str,
        symbol: str,
        timeframe: str,
        forecast: dict[str, Any] | Any,
        signal: dict[str, Any] | Any,
        gemini: dict[str, Any] | None,
        payload: dict[str, Any],
        jev: dict[str, Any] | None = None,
    ) -> dict[str, Any] | None:
        fc = _as_dict(forecast)
        sig = _as_dict(signal)
        gem = _as_dict(gemini)

        now = datetime.now(timezone.utc).replace(tzinfo=None)
        tf_u = str(timeframe or "M15").upper()

        bull_pct = fc.get("bullish_pct")
        if bull_pct is None and fc.get("bull_path_ratio") is not None:
            bull_pct = _safe_float(fc.get("bull_path_ratio")) * 100.0

        last_close = _safe_float(
            fc.get("last_close") or (fc.get("last_bar") or {}).get("close") or sig.get("entry"),
            0.0,
        )
        entry = _safe_float(sig.get("entry"), last_close)
        sl = _safe_float(sig.get("stop_loss") or sig.get("sl"), 0.0)
        tp = _safe_float(sig.get("take_profit") or sig.get("tp"), 0.0)
        invalidation = _safe_float(
            gem.get("invalidation_price") or sig.get("invalidation_price"),
            sl or entry,
        )

        quant_decision = str(sig.get("quant_decision") or sig.get("decision") or "SKIP").upper()
        final_decision = str(gem.get("decision") or quant_decision).upper()
        direction = str(sig.get("direction") or "NONE").upper()
        size_mult = _safe_float(
            gem.get("size_multiplier")
            if gem.get("size_multiplier") is not None
            else (
                sig.get("risk_multiplier")
                if sig.get("risk_multiplier") is not None
                else sig.get("size_multiplier")
            ),
            0.0,
        )
        p_tp = _safe_float(sig.get("p_tp_before_sl"), 0.0)
        ev_r = _safe_float(
            sig.get("net_ev_r") if sig.get("net_ev_r") is not None else sig.get("expected_r"),
            0.0,
        )

        self.store.upsert_kronos_prediction(
            {
                "prediction_id": prediction_id,
                "ts": now,
                "symbol": symbol,
                "timeframe": tf_u,
                "input_bars": int(fc.get("input_bars") or fc.get("context_bars") or 0),
                "pred_len": int(fc.get("pred_len") or 100),
                "n_samples": int(sig.get("n_samples") or fc.get("n_samples") or 100),
                "last_close": last_close,
                "consensus": str(fc.get("consensus") or sig.get("consensus") or "CHOPPY"),
                "bullish_pct": _safe_float(bull_pct, 50.0),
                "dispersion_pct": _safe_float(fc.get("dispersion_pct"), 0.0),
                "direction": direction,
                "entry_price": entry,
                "sl_price": sl,
                "tp_price": tp,
                "tp_first_count": int(sig.get("tp_first_count") or 0),
                "sl_first_count": int(sig.get("sl_first_count") or 0),
                "neither_count": int(sig.get("neither_count") or 0),
                "p_tp_before_sl": p_tp,
                "expected_r": ev_r,
                "quant_decision": quant_decision,
                "gemini_decision": final_decision,
                "gemini_confidence": _safe_float(gem.get("confidence"), 0.0),
                "gemini_size_mult": size_mult,
                "gemini_source": str(gem.get("source") or "quant_fallback"),
                "gemini_model": str(gem.get("model_used") or ""),
                "payload": payload,
                "jev": jev,
            }
        )

        # Open a shadow trade only if actionable with valid geometry
        if (
            final_decision not in ("EXECUTE", "REDUCE_SIZE")
            or direction not in ("LONG", "SHORT")
            or entry <= 0
            or sl <= 0
            or tp <= 0
            or abs(entry - sl) <= 1e-9
        ):
            return None

        last_ts = int(
            fc.get("last_ts")
            or _bar_ts_unix(fc.get("last_bar") or {})
            or int(time.time())
        )
        horizon_bars = max(1, int(fc.get("pred_len") or 100))
        bar_sec = int(fc.get("bar_seconds") or period_seconds(tf_u))
        shadow_id = f"shd_{uuid.uuid4().hex[:12]}"

        shadow_record: dict[str, Any] = {
            "shadow_id": shadow_id,
            "prediction_id": prediction_id,
            "ts_open": now,
            "ts_open_unix": last_ts,
            "ts_eval": now,
            "ts_close": None,
            "symbol": symbol,
            "timeframe": tf_u,
            "direction": direction,
            "decision": final_decision,
            "size_multiplier": round(max(0.1, min(1.0, size_mult or 0.5)), 3),
            "entry_price": entry,
            "sl_price": sl,
            "tp_price": tp,
            "invalidation_price": invalidation,
            "p_tp_before_sl": round(p_tp, 4),
            "expected_r": round(ev_r, 3),
            "horizon_bars": horizon_bars,
            "bar_seconds": bar_sec,
            "status": "OPEN",
            "exit_price": None,
            "simulated_r": 0.0,
            "bars_elapsed": 0,
            "max_favorable_r": 0.0,
            "max_adverse_r": 0.0,
            "gemini_source": str(gem.get("source") or "quant_fallback"),
            "gemini_model": str(gem.get("model_used") or ""),
            "notes": str(gem.get("thesis_en") or sig.get("reason") or "")[:240],
        }
        self.store.upsert_kronos_shadow_trade(shadow_record)
        return self.store.get_kronos_shadow_trades(symbol=symbol, timeframe=tf_u, limit=1)[0]

    def evaluate_bars(
        self,
        *,
        symbol: str,
        bars: list[dict[str, Any]],
        timeframe: str | None = None,
    ) -> dict[str, Any]:
        """Evaluate all OPEN shadow trades for symbol (and optional timeframe) against real OHLC bars."""
        open_trades = self.store.get_kronos_shadow_trades(
            symbol=symbol,
            timeframe=timeframe,
            status="OPEN",
            limit=200,
        )
        if not open_trades or not bars:
            return {
                "evaluated": len(open_trades),
                "updated": 0,
                "closed": 0,
            }

        sorted_bars = sorted(
            [b for b in bars if _bar_ts_unix(b) > 0],
            key=_bar_ts_unix,
        )
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        updated = 0
        closed = 0

        for tr in open_trades:
            open_ts = int(tr["ts_open_unix"])
            subsequent = [b for b in sorted_bars if _bar_ts_unix(b) > open_ts]
            if not subsequent:
                continue

            entry = float(tr["entry_price"])
            sl = float(tr["sl_price"])
            tp = float(tr["tp_price"])
            risk = abs(entry - sl)
            if risk <= 1e-9:
                continue

            direction = str(tr["direction"]).upper()
            horizon = max(1, int(tr["horizon_bars"] or 100))
            eval_slice = subsequent[:horizon]

            status = "OPEN"
            exit_price: float | None = None
            sim_r = 0.0
            ts_close: datetime | None = None
            bars_elapsed = 0
            max_fav_r = float(tr.get("max_favorable_r") or 0.0)
            max_adv_r = float(tr.get("max_adverse_r") or 0.0)

            for idx, bar in enumerate(eval_slice, start=1):
                bars_elapsed = idx
                hi = float(bar["high"])
                lo = float(bar["low"])
                cl = float(bar["close"])
                bts = _bar_ts_unix(bar)
                bar_dt = datetime.fromtimestamp(bts, tz=timezone.utc).replace(tzinfo=None)

                if direction == "LONG":
                    fav_r = (hi - entry) / risk
                    adv_r = (lo - entry) / risk
                    hit_sl = lo <= sl
                    hit_tp = hi >= tp
                    mark_r = (cl - entry) / risk
                else:
                    fav_r = (entry - lo) / risk
                    adv_r = (entry - hi) / risk
                    hit_sl = hi >= sl
                    hit_tp = lo <= tp
                    mark_r = (entry - cl) / risk

                max_fav_r = max(max_fav_r, fav_r)
                max_adv_r = min(max_adv_r, adv_r)

                # Conservative tie-breaker: if both SL and TP touched in same bar, SL wins
                if hit_sl:
                    status = "HIT_SL"
                    exit_price = sl
                    sim_r = -1.0
                    ts_close = bar_dt
                    break
                if hit_tp:
                    status = "HIT_TP"
                    exit_price = tp
                    sim_r = abs(tp - entry) / risk
                    ts_close = bar_dt
                    break
                sim_r = mark_r

            if status == "OPEN" and bars_elapsed >= horizon:
                last_bar = eval_slice[-1]
                cl = float(last_bar["close"])
                bts = _bar_ts_unix(last_bar)
                status = "EXPIRED"
                exit_price = cl
                sim_r = ((cl - entry) / risk) if direction == "LONG" else ((entry - cl) / risk)
                ts_close = datetime.fromtimestamp(bts, tz=timezone.utc).replace(tzinfo=None)

            tr_open_dt = datetime.fromisoformat(str(tr["ts_open"]).rstrip("Z"))
            self.store.upsert_kronos_shadow_trade(
                {
                    **tr,
                    "ts_open": tr_open_dt,
                    "ts_eval": now,
                    "ts_close": ts_close,
                    "status": status,
                    "exit_price": exit_price,
                    "simulated_r": round(sim_r, 3),
                    "bars_elapsed": bars_elapsed,
                    "max_favorable_r": round(max_fav_r, 3),
                    "max_adverse_r": round(max_adv_r, 3),
                }
            )
            updated += 1
            if status != "OPEN":
                closed += 1

        return {
            "evaluated": len(open_trades),
            "updated": updated,
            "closed": closed,
        }

    async def evaluate_open_with_mt5(
        self,
        mt5_client: Any,
        *,
        symbol: str | None = None,
        timeframe: str | None = None,
    ) -> dict[str, Any]:
        """Fetch latest real MT5 bars for open shadow signals and evaluate them."""
        open_trades = self.store.get_kronos_shadow_trades(
            symbol=symbol,
            timeframe=timeframe,
            status="OPEN",
            limit=200,
        )
        if not open_trades or mt5_client is None:
            return {"evaluated": 0, "updated": 0, "closed": 0}

        pair_horizon: dict[tuple[str, str], int] = {}
        for t in open_trades:
            key = (str(t["symbol"]), str(t["timeframe"]).upper())
            pair_horizon[key] = max(pair_horizon.get(key, 100), int(t.get("horizon_bars") or 100))

        total_eval = 0
        total_upd = 0
        total_closed = 0
        for (sym, tf), max_h in sorted(pair_horizon.items()):
            try:
                fetch_lim = max(240, max_h + 80)
                bars = await mt5_client.get_candles(sym, period=tf, limit=fetch_lim)
                if bars:
                    res = self.evaluate_bars(symbol=sym, timeframe=tf, bars=bars)
                    total_eval += res["evaluated"]
                    total_upd += res["updated"]
                    total_closed += res["closed"]
            except Exception as exc:
                logger.debug("Shadow evaluation skipped for %s %s: %s", sym, tf, exc)
        return {
            "evaluated": total_eval,
            "updated": total_upd,
            "closed": total_closed,
        }

    def get_summary(self, symbol: str | None = None) -> dict[str, Any]:
        return self.store.get_kronos_shadow_summary(symbol=symbol)

    def get_recent_trades(
        self,
        *,
        symbol: str | None = None,
        timeframe: str | None = None,
        limit: int = 30,
    ) -> list[dict[str, Any]]:
        return self.store.get_kronos_shadow_trades(
            symbol=symbol,
            timeframe=timeframe,
            limit=limit,
        )
