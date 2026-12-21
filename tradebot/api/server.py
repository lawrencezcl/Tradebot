from __future__ import annotations

import asyncio
import logging
import math
import time
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import APIRouter, FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from tradebot.config import (
    ENV_LOCAL_PATH,
    ENV_PATH,
    REPORTS_DIR,
    load_jev_settings,
    period_seconds,
    save_runtime_settings,
)
from tradebot.indicators.ict_smc import compute_ict_smc
from tradebot.kronos.gemini_advisor import (
    GeminiDecisionAdvisor,
    build_decision_context,
    build_jev_veto_skip_decision,
    build_quant_fallback_decision,
)
from tradebot.kronos.jev_judge import JevSystemOneJudge, mark_short_circuited
from tradebot.kronos.shadow_tracker import KronosShadowTracker
from tradebot.notifications.telegram_bot import TelegramNotifier
from tradebot.scheduler.orchestrator import TradingOrchestrator
from tradebot.strategies.symbol_profiles import list_symbol_profiles

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

WEB_DIR = Path(__file__).resolve().parent.parent / "web"
orchestrator = TradingOrchestrator()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    await orchestrator.start()
    kronos_service.start_auto_loop()
    try:
        yield
    finally:
        await kronos_service.stop_auto_loop()
        await orchestrator.stop()


app = FastAPI(
    title="GROK // TRADING SYSTEM",
    version="1.1.0",
    lifespan=lifespan,
)

if WEB_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(WEB_DIR)), name="static")


class ModeRequest(BaseModel):
    mode: str
    confirm_live: bool = False


class KillSwitchRequest(BaseModel):
    enabled: bool
    close_all_mt5: bool = False


class SymbolsSelectRequest(BaseModel):
    symbols: list[str]
    focus_symbol: str | None = None
    period_override: str | None = None
    run_backtest: bool = True


class FocusSymbolRequest(BaseModel):
    symbol: str
    period: str | None = None


class SyncOpenChartsRequest(BaseModel):
    period_filter: str = "ALL"


class PrecisionRequest(BaseModel):
    precision: str = "S15"


class AlphaPinRequest(BaseModel):
    alpha_name: str = "AUTO"


class ProfileRequest(BaseModel):
    profile: str = "SNIPER"


class NewsShieldRequest(BaseModel):
    enabled: bool = True


class BlockToggleRequest(BaseModel):
    block_id: str
    enabled: bool


class SniperExecuteRequest(BaseModel):
    symbol: str
    side: str = "buy"
    confirm_live: bool = False


class ApplySLTPRequest(BaseModel):
    sl: float | None = None
    tp: float | None = None


class KronosPredictRequest(BaseModel):
    symbol: str | None = None
    timeframe: str = "M15"
    n_samples: int = 100
    pred_len: int = 100
    run_jev: bool = True
    run_gemini: bool = True
    notify_telegram: bool = False
    async_mode: bool = False


class KronosJevJudgeRequest(BaseModel):
    symbol: str | None = None
    timeframe: str = "M15"


class KronosAutoRequest(BaseModel):
    enabled: bool | None = None
    interval_seconds: int | None = None
    symbol: str | None = None
    timeframe: str | None = None
    pred_len: int | None = None
    n_samples: int | None = None


class KronosBacktestRequest(BaseModel):
    symbol: str | None = None
    timeframe: str = "M15"
    bars: int = 1500
    n_windows: int = 24
    n_samples: int = 40
    pred_len: int = 24


class KronosConfigRequest(BaseModel):
    gemini_api_key: str | None = None
    gemini_model: str | None = None
    telegram_bot_token: str | None = None
    telegram_chat_id: str | None = None
    telegram_enabled: bool | None = None
    telegram_cooldown_seconds: int | None = None
    jev_api_key: str | None = None
    jev_base_url: str | None = None
    jev_model: str | None = None
    jev_enabled: bool | None = None
    jev_veto_skips_gemini: bool | None = None
    jev_timeout_ms: int | None = None


def _obj_to_dict(obj: Any) -> dict[str, Any]:
    if obj is None:
        return {}
    if isinstance(obj, dict):
        return dict(obj)
    if hasattr(obj, "to_dict") and callable(obj.to_dict):
        return dict(obj.to_dict())
    return {}


def _safe_compute_ict(bars: list[dict[str, Any]] | None) -> dict[str, Any] | None:
    if not bars or len(bars) < 20:
        return None
    try:
        return compute_ict_smc(bars)
    except Exception as exc:
        logger.debug("ICT SMC computation skipped: %s", exc)
        return None


class KronosService:
    """Coordinator for Kronos K-line inference, Gemini advisor, Shadow Tracker, and Telegram alerts."""

    def __init__(
        self,
        *,
        orchestrator_ref: Any,
        runner: Any = None,
        advisor: GeminiDecisionAdvisor | None = None,
        notifier: TelegramNotifier | None = None,
        shadow: KronosShadowTracker | None = None,
        jev: JevSystemOneJudge | None = None,
        env_path: Path = ENV_PATH,
        local_path: Path = ENV_LOCAL_PATH,
    ) -> None:
        self.orchestrator = orchestrator_ref
        self._runner = runner
        self.advisor = advisor or GeminiDecisionAdvisor()
        self.notifier = notifier or TelegramNotifier()
        self.shadow = shadow or KronosShadowTracker(orchestrator_ref.store)
        self.jev = jev or JevSystemOneJudge(
            load_jev_settings(env_path=env_path, local_path=local_path)
        )
        self.env_path = env_path
        self.local_path = local_path

        self._latest_predictions: dict[tuple[str, str], dict[str, Any]] = {}
        self._latest_prediction_any: dict[str, Any] | None = None
        self._latest_jev: dict[tuple[str, str], dict[str, Any]] = {}
        self._latest_jev_any: dict[str, Any] | None = None
        self._latest_backtests: dict[tuple[str, str], dict[str, Any]] = {}
        self._latest_backtest_any: dict[str, Any] | None = None

        self.predict_job: dict[str, Any] = {
            "running": False,
            "symbol": None,
            "timeframe": None,
            "started_at": None,
            "error": None,
        }
        self.backtest_job: dict[str, Any] = {
            "running": False,
            "symbol": None,
            "timeframe": None,
            "started_at": None,
            "error": None,
        }
        self._predict_lock = asyncio.Lock()
        self._backtest_lock = asyncio.Lock()

        # Realtime Live Auto-Predict loop state (enabled by default)
        self.auto_predict_enabled: bool = True
        self.auto_interval_seconds: int = 15
        self.auto_symbol_override: str | None = None
        self.auto_timeframe: str = "M15"
        self.auto_pred_len: int = 100
        self.auto_n_samples: int = 100
        self.auto_run_count: int = 0
        self.auto_last_trigger: str | None = None
        self.auto_last_run_at: str | None = None
        self.auto_last_error: str | None = None
        self._auto_last_run_ts: float = 0.0
        self._auto_last_bar_ts: int = 0
        self._auto_last_price: float = 0.0
        self._auto_last_atr: float = 0.0
        self._auto_last_key: tuple[str, str, int] | None = None
        self._auto_last_gemini_ts: float = 0.0
        self._auto_last_sig_key: tuple[str, str, str, str] | None = None
        self._auto_task: asyncio.Task[None] | None = None
        self._auto_wakeup = asyncio.Event()

    def _effective_auto_symbol(self) -> str:
        return (
            self.auto_symbol_override
            or getattr(self.orchestrator, "focus_symbol", None)
            or "USTECz"
        ).strip()

    def get_auto_status(self) -> dict[str, Any]:
        return {
            "enabled": bool(self.auto_predict_enabled),
            "interval_seconds": int(self.auto_interval_seconds),
            "symbol": self._effective_auto_symbol(),
            "tracking_focus": self.auto_symbol_override is None,
            "timeframe": self.auto_timeframe,
            "pred_len": int(self.auto_pred_len),
            "n_samples": int(self.auto_n_samples),
            "running": bool(self.predict_job.get("running", False)),
            "run_count": int(self.auto_run_count),
            "last_trigger": self.auto_last_trigger,
            "last_run_at": self.auto_last_run_at,
            "last_error": self.auto_last_error,
        }

    def update_auto_config(self, req: KronosAutoRequest) -> dict[str, Any]:
        if req.enabled is not None:
            self.auto_predict_enabled = bool(req.enabled)
        if req.interval_seconds is not None:
            self.auto_interval_seconds = max(5, min(300, int(req.interval_seconds)))
        if req.symbol is not None:
            cleaned = req.symbol.strip()
            self.auto_symbol_override = cleaned if cleaned else None
        if req.timeframe is not None and req.timeframe.strip():
            self.auto_timeframe = req.timeframe.upper().strip()
        if req.pred_len is not None:
            self.auto_pred_len = max(12, min(120, int(req.pred_len)))
        if req.n_samples is not None:
            self.auto_n_samples = max(20, min(200, int(req.n_samples)))

        if hasattr(self.orchestrator, "kronos_live_meta"):
            self.orchestrator.kronos_live_meta = {
                **(getattr(self.orchestrator, "kronos_live_meta", None) or {}),
                "auto_predict": self.get_auto_status(),
            }
        self._auto_wakeup.set()
        return {
            "ok": True,
            "auto_predict": self.get_auto_status(),
        }

    def start_auto_loop(self) -> None:
        if self._auto_task is not None and not self._auto_task.done():
            return
        self._auto_task = asyncio.create_task(self._auto_predict_loop(), name="kronos-auto-predict")

    async def stop_auto_loop(self) -> None:
        if self._auto_task is not None and not self._auto_task.done():
            self._auto_task.cancel()
            try:
                await self._auto_task
            except asyncio.CancelledError:
                pass
        self._auto_task = None

    def _publish_live_update(self, response_payload: dict[str, Any], trigger_reason: str) -> None:
        meta = {
            "prediction_id": response_payload.get("prediction_id"),
            "symbol": response_payload.get("symbol"),
            "timeframe": response_payload.get("timeframe"),
            "pred_len": (response_payload.get("forecast") or {}).get("pred_len", self.auto_pred_len),
            "n_samples": (response_payload.get("forecast") or {}).get("n_samples", self.auto_n_samples),
            "generated_at": response_payload.get("timestamp"),
            "trigger_reason": trigger_reason,
            "consensus": (response_payload.get("forecast") or {}).get("consensus"),
            "direction": (response_payload.get("signal") or {}).get("direction"),
            "jev_verdict": (response_payload.get("jev") or {}).get("verdict"),
            "gemini_decision": (response_payload.get("gemini") or {}).get("decision"),
            "ict_bias": ((response_payload.get("ict") or {}).get("summary") or {}).get("bias"),
            "ict_zone": ((response_payload.get("ict") or {}).get("summary") or {}).get("zone"),
            "auto_predict": self.get_auto_status(),
        }
        if hasattr(self.orchestrator, "kronos_live_meta"):
            self.orchestrator.kronos_live_meta = meta
        if hasattr(self.orchestrator, "broadcast_ws_payload"):
            try:
                self.orchestrator.broadcast_ws_payload(
                    {
                        "type": "kronos_update",
                        "kronos_live": meta,
                        "data": response_payload,
                    }
                )
            except Exception as exc:
                logger.debug("WS kronos_update broadcast error: %s", exc)

    def _evaluate_auto_trigger(self, sym: str, tf: str, pred_len: int) -> str | None:
        now = time.monotonic()
        target_key = (sym, tf, pred_len)
        if self._auto_last_key is None:
            return "startup"
        if self._auto_last_key != target_key:
            return "symbol_or_tf_change"

        quotes = getattr(self.orchestrator, "quotes", None) or {}
        q = quotes.get(sym) or {}
        live_price = float(q.get("mid") or q.get("bid") or 0.0)

        # (a) New MT5 bar opened for target timeframe
        bar_sec = max(60, period_seconds(tf))
        current_bucket_ts = (int(time.time()) // bar_sec) * bar_sec
        candles_map = getattr(self.orchestrator, "candles_df", None) or {}
        df = candles_map.get(sym)
        if (
            df is not None
            and len(df) > 0
            and (getattr(self.orchestrator, "_candles_period", None) or {}).get(sym) == tf
        ):
            try:
                latest_bar_ts = int(df["ts"].iloc[-1])
            except Exception:
                latest_bar_ts = current_bucket_ts
        else:
            latest_bar_ts = current_bucket_ts

        if self._auto_last_bar_ts > 0 and latest_bar_ts > self._auto_last_bar_ts:
            return "new_bar"

        # (b) Price moved >= 0.20 * ATR since last forecast (minimum 3s debounce)
        if (
            live_price > 0
            and self._auto_last_price > 0
            and (now - self._auto_last_run_ts) >= 3.0
        ):
            ref_atr = max(self._auto_last_atr, live_price * 0.0005)
            if abs(live_price - self._auto_last_price) >= 0.20 * ref_atr:
                return "price_move"

        # (c) Periodic interval elapsed
        if (now - self._auto_last_run_ts) >= float(self.auto_interval_seconds):
            return "interval"

        return None

    async def _auto_predict_loop(self) -> None:
        """Background non-blocking live prediction loop driven by incoming MT5 market data."""
        await asyncio.sleep(2.5)
        while True:
            try:
                if (
                    self.auto_predict_enabled
                    and not self._predict_lock.locked()
                    and not self.predict_job.get("running", False)
                ):
                    mt5 = getattr(self.orchestrator, "mt5", None)
                    if mt5 is not None and getattr(mt5, "connected", False):
                        sym = self._effective_auto_symbol()
                        tf = self.auto_timeframe
                        pred_len = self.auto_pred_len
                        trigger = self._evaluate_auto_trigger(sym, tf, pred_len)
                        if trigger is not None:
                            try:
                                await self.run_predict(
                                    KronosPredictRequest(
                                        symbol=sym,
                                        timeframe=tf,
                                        n_samples=self.auto_n_samples,
                                        pred_len=pred_len,
                                        run_jev=True,
                                        run_gemini=True,
                                        notify_telegram=False,
                                        async_mode=False,
                                    ),
                                    trigger_reason=trigger,
                                    is_auto=True,
                                )
                                self.auto_last_error = None
                            except Exception as exc:
                                self.auto_last_error = str(exc)[:220]
                                self._auto_last_run_ts = time.monotonic()
                                logger.debug("Auto-predict (%s %s) skipped: %s", sym, tf, exc)
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                self.auto_last_error = str(exc)[:220]
                logger.debug("Auto-predict loop tick error: %s", exc)

            self._auto_wakeup.clear()
            try:
                await asyncio.wait_for(self._auto_wakeup.wait(), timeout=1.5)
            except asyncio.TimeoutError:
                pass

    def get_runner(self) -> Any:
        if self._runner is not None:
            return self._runner
        from tradebot.kronos.model_runner import get_kronos_runner

        self._runner = get_kronos_runner()
        return self._runner

    def get_model_status(self) -> dict[str, Any]:
        try:
            runner = self.get_runner()
            raw = _obj_to_dict(runner.get_status())
        except Exception as exc:
            raw = {
                "status": "error",
                "state": "error",
                "ready": False,
                "loading": False,
                "model_id": "NeoQuasar/Kronos-small",
                "tokenizer_id": "NeoQuasar/Kronos-Tokenizer-base",
                "device": "cpu",
                "progress_pct": 0.0,
                "message": "Kronos model runner unavailable",
                "error": str(exc),
                "last_latency_ms": None,
            }
        # Normalize dual alias keys so UI always sees both status/state and last_latency_ms
        st = raw.get("status") or raw.get("state") or ("ready" if raw.get("ready") else "not_loaded")
        raw["status"] = st
        raw["state"] = st
        if "last_latency_ms" not in raw and "last_inference_ms" in raw:
            raw["last_latency_ms"] = raw["last_inference_ms"]
        return raw

    def get_status(self) -> dict[str, Any]:
        return {
            "ok": True,
            "model": self.get_model_status(),
            "predict_job": dict(self.predict_job),
            "backtest_job": dict(self.backtest_job),
            "auto_predict": self.get_auto_status(),
            "gemini": self.advisor.get_public_status(),
            "jev": self.jev.get_public_status(),
            "telegram": self.notifier.get_public_status(),
            "shadow": self.shadow.get_summary(),
        }

    def _collect_live_indicators(self, symbol: str) -> tuple[dict[str, Any], float]:
        """Extract latest live TA indicators + orderbook imbalance from orchestrator in <1ms."""
        ind: dict[str, Any] = {}
        ind_map = getattr(self.orchestrator, "indicators_df", None) or {}
        df = ind_map.get(symbol)
        if df is not None and len(df) > 0:
            try:
                last = df.iloc[-1]
                for col in (
                    "close",
                    "ema_fast",
                    "ema_slow",
                    "ema_trend",
                    "rsi",
                    "adx",
                    "chop",
                    "ker",
                    "macd_hist",
                    "bb_pct",
                    "atr",
                    "supertrend",
                    "supertrend_dir",
                ):
                    if col in df.columns:
                        val = last[col]
                        if val is not None and val == val:
                            ind[col] = float(val)
                if "atr" in df.columns and len(df) >= 20:
                    c_atr = float(last["atr"] or 0.0)
                    m_atr = float(df["atr"].tail(40).median() or c_atr or 1.0)
                    if m_atr > 1e-9:
                        ind["atr_ratio"] = c_atr / m_atr
            except Exception:
                pass

        overlays = (getattr(self.orchestrator, "mt5_chart_overlays", None) or {}).get(symbol) or {}
        if overlays.get("supertrend") is not None and "supertrend" not in ind:
            ind["supertrend"] = float(overlays["supertrend"])

        imbalance = 0.0
        feeds = getattr(self.orchestrator, "feeds", None)
        if feeds is not None and hasattr(feeds, "get_watch_river"):
            try:
                river = feeds.get_watch_river(symbol)
                if river:
                    imbalance = float(river[-1].get("depth_imbalance") or 0.0)
            except Exception:
                pass
        return ind, imbalance

    async def run_jev_judge(self, req: KronosJevJudgeRequest) -> dict[str, Any]:
        sym = (req.symbol or self.orchestrator.focus_symbol or "XAUUSDz").strip()
        tf = str(req.timeframe or "M15").upper().strip()
        quotes = getattr(self.orchestrator, "quotes", {}) or {}
        quote = dict(quotes.get(sym) or {})
        indicators, imbalance = self._collect_live_indicators(sym)

        cached_pred = self._latest_predictions.get((sym, tf))
        if cached_pred is None:
            cached_pred = self.orchestrator.store.get_latest_kronos_prediction(symbol=sym, timeframe=tf)
        forecast = (cached_pred or {}).get("forecast")
        signal = (cached_pred or {}).get("signal")
        ict_summary = (
            ((cached_pred or {}).get("ict") or {}).get("summary")
            or (getattr(self.orchestrator, "ict_summaries", None) or {}).get(sym)
        )

        jev_res = await self.jev.judge(
            symbol=sym,
            timeframe=tf,
            quote=quote,
            indicators=indicators,
            orderbook_imbalance=imbalance,
            forecast=forecast,
            signal=signal,
            ict_summary=ict_summary,
        )
        self._latest_jev[(sym, tf)] = jev_res
        self._latest_jev_any = jev_res
        if (sym, tf) in self._latest_predictions:
            self._latest_predictions[(sym, tf)] = {
                **self._latest_predictions[(sym, tf)],
                "jev": jev_res,
            }
        if hasattr(self.orchestrator, "store"):
            self.orchestrator.store.add_agent_log(
                "JEV-S1",
                sym,
                f"{tf} {jev_res['verdict']} · {jev_res['recommended_action']} "
                f"(qual {jev_res['signal_quality_pct']}% · {jev_res['regime']} · {jev_res['latency_ms']}ms · {jev_res['source']})",
                level="info",
            )
        return {"ok": True, **jev_res}

    async def test_jev(self) -> dict[str, Any]:
        return await self.jev.test_connection()

    def start_setup(self) -> dict[str, Any]:
        runner = self.get_runner()
        before = _obj_to_dict(runner.get_status())
        already_busy = bool(before.get("ready") or before.get("loading"))
        if hasattr(runner, "start_setup_background"):
            after = _obj_to_dict(runner.start_setup_background())
        else:
            import threading

            if not already_busy:
                fn = getattr(runner, "setup", None) or getattr(runner, "ensure_loaded", None)
                if callable(fn):
                    threading.Thread(target=fn, daemon=True, name="kronos-setup").start()
            after = _obj_to_dict(runner.get_status())
        st = after.get("status") or after.get("state") or ("ready" if after.get("ready") else "downloading")
        after["status"] = st
        after["state"] = st
        return {
            "ok": True,
            "started": not already_busy,
            "model": after,
        }

    async def _fetch_mt5_bars(
        self, symbol: str, timeframe: str, target_bars: int = 600
    ) -> list[dict[str, Any]]:
        tf = str(timeframe or "M15").upper()
        sec = period_seconds(tf)
        eff_target = max(int(target_bars), 600)
        needed_hours = max(6, int(math.ceil((eff_target * sec / 3600.0) * 2.4)))
        limit = max(eff_target + 100, 720)
        mt5 = self.orchestrator.mt5
        bars = await mt5.get_candles(symbol, period=tf, lookback_hours=needed_hours, limit=limit)
        if len(bars) < min(eff_target, 512):
            bars = await mt5.get_candles(
                symbol, period=tf, lookback_hours=needed_hours * 2, limit=limit
            )
        return bars

    async def run_predict(
        self,
        req: KronosPredictRequest,
        *,
        trigger_reason: str = "manual",
        is_auto: bool = False,
    ) -> dict[str, Any]:
        sym = (req.symbol or self.orchestrator.focus_symbol or "XAUUSDz").strip()
        tf = str(req.timeframe or "M15").upper().strip()
        n_samples = max(10, min(int(req.n_samples), 200))
        pred_len = max(6, min(int(req.pred_len), 120))

        # Manual predictions sync auto-predict's target timeframe & horizon seamlessly
        if not is_auto:
            self.auto_timeframe = tf
            self.auto_pred_len = max(12, min(120, pred_len))

        if req.async_mode:
            if not self.predict_job["running"]:
                sync_req = KronosPredictRequest(
                    symbol=sym,
                    timeframe=tf,
                    n_samples=n_samples,
                    pred_len=pred_len,
                    run_jev=req.run_jev,
                    run_gemini=req.run_gemini,
                    notify_telegram=req.notify_telegram,
                    async_mode=False,
                )
                asyncio.create_task(self.run_predict(sync_req, trigger_reason=trigger_reason, is_auto=is_auto))
            return {
                "ok": True,
                "status": "running",
                "symbol": sym,
                "timeframe": tf,
                "predict_job": dict(self.predict_job),
            }

        async with self._predict_lock:
            self.predict_job = {
                "running": True,
                "symbol": sym,
                "timeframe": tf,
                "started_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "error": None,
            }
            try:
                bars = await self._fetch_mt5_bars(sym, tf, target_bars=600)
                if len(bars) < 32:
                    raise HTTPException(
                        status_code=400,
                        detail=f"Insufficient MT5 bars for {sym} {tf}: got {len(bars)}, need >= 32",
                    )

                # Evaluate any open shadow trades for this symbol/timeframe using fresh real MT5 bars
                self.shadow.evaluate_bars(symbol=sym, timeframe=tf, bars=bars)

                runner = self.get_runner()
                forecast_obj = await asyncio.to_thread(
                    runner.predict,
                    bars,
                    sym,
                    tf,
                    n_samples=n_samples,
                    pred_len=pred_len,
                )

                quotes = getattr(self.orchestrator, "quotes", {}) or {}
                quote = dict(quotes.get(sym) or {})
                spread = float(quote.get("spread") or 0.0)
                digits = int(quote.get("digits") or 0) or None

                from tradebot.kronos.signal_engine import evaluate_signal

                signal_obj = evaluate_signal(
                    forecast_obj,
                    bars=bars,
                    spread=spread,
                    digits=digits,
                )

                forecast_dict = _obj_to_dict(forecast_obj)
                forecast_dict.pop("paths_ohlc", None)
                signal_dict = _obj_to_dict(signal_obj)

                account_info = getattr(self.orchestrator, "account_info", {}) or {}
                open_positions = getattr(self.orchestrator, "mt5_open_positions", []) or []

                # Compute ICT Smart Money Concepts on history_tail (or full bars) for chart overlay + AI context
                ict_bars = forecast_dict.get("history_tail") or bars
                ict_payload = _safe_compute_ict(ict_bars)
                ict_summary = (
                    ict_payload.get("summary")
                    if isinstance(ict_payload, dict) and ict_payload.get("ok")
                    else None
                )
                if ict_summary and hasattr(self.orchestrator, "ict_summaries"):
                    self.orchestrator.ict_summaries[sym] = ict_summary

                # System-1: Fast Calibrated JEV Judgment (runs right after Kronos 100-path engine)
                jev_dict: dict[str, Any] | None = None
                if req.run_jev and self.jev.settings.enabled:
                    indicators, imbalance = self._collect_live_indicators(sym)
                    jev_dict = await self.jev.judge(
                        symbol=sym,
                        timeframe=tf,
                        quote=quote,
                        indicators=indicators,
                        orderbook_imbalance=imbalance,
                        forecast=forecast_dict,
                        signal=signal_dict,
                        ict_summary=ict_summary,
                    )

                # System-2: Google Gemini (with auto-predict quota throttle + FAST_VETO short-circuit)
                now_mono = time.monotonic()
                sig_key = (
                    sym,
                    tf,
                    str(signal_dict.get("direction") or "NONE"),
                    str(signal_dict.get("quant_decision") or signal_dict.get("decision") or "SKIP"),
                )
                allow_live_gemini = bool(req.run_gemini)
                if is_auto and allow_live_gemini and self.advisor.settings.configured:
                    changed = sig_key != self._auto_last_sig_key
                    cooldown_elapsed = (now_mono - self._auto_last_gemini_ts) >= 60.0
                    if not (changed or cooldown_elapsed):
                        allow_live_gemini = False

                if (
                    jev_dict is not None
                    and jev_dict.get("verdict") == "FAST_VETO"
                    and self.jev.settings.veto_skips_gemini
                ):
                    jev_dict = mark_short_circuited(jev_dict)
                    ctx = build_decision_context(
                        forecast=forecast_dict,
                        signal=signal_dict,
                        quote=quote,
                        account_info=account_info,
                        mt5_open_positions=open_positions,
                        jev_result=jev_dict,
                        ict_summary=ict_summary,
                    )
                    gemini_dict = build_jev_veto_skip_decision(ctx, jev_dict)
                elif allow_live_gemini:
                    gemini_dict = await self.advisor.advise(
                        forecast=forecast_dict,
                        signal=signal_dict,
                        quote=quote,
                        account_info=account_info,
                        mt5_open_positions=open_positions,
                        jev_result=jev_dict,
                        ict_summary=ict_summary,
                    )
                    self._auto_last_gemini_ts = now_mono
                    self._auto_last_sig_key = sig_key
                else:
                    prev_cached = self._latest_predictions.get((sym, tf))
                    prev_gem = (prev_cached or {}).get("gemini") if is_auto else None
                    if (
                        is_auto
                        and isinstance(prev_gem, dict)
                        and prev_gem.get("source") == "gemini_live"
                    ):
                        gemini_dict = dict(prev_gem)
                    else:
                        ctx = build_decision_context(
                            forecast=forecast_dict,
                            signal=signal_dict,
                            quote=quote,
                            account_info=account_info,
                            mt5_open_positions=open_positions,
                            jev_result=jev_dict,
                            ict_summary=ict_summary,
                        )
                        gemini_dict = build_quant_fallback_decision(
                            ctx,
                            configured_model=self.advisor.settings.model,
                            error="auto_predict_quota_cached" if is_auto else "run_gemini=false",
                        )

                if jev_dict is not None:
                    self._latest_jev[(sym, tf)] = jev_dict
                    self._latest_jev_any = jev_dict

                prediction_id = f"krn_{uuid.uuid4().hex[:12]}"
                ts_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

                telegram_result: dict[str, Any] = {
                    "attempted": False,
                    "sent": False,
                    "skipped_reason": "telegram_disabled",
                    "error": None,
                }
                if req.notify_telegram or self.notifier.settings.enabled:
                    telegram_result = await self.notifier.notify_signal(
                        symbol=sym,
                        timeframe=tf,
                        forecast=forecast_dict,
                        signal=signal_dict,
                        gemini=gemini_dict,
                        ignore_disabled=bool(req.notify_telegram),
                    )

                payload_to_store = {
                    "ok": True,
                    "has_data": True,
                    "prediction_id": prediction_id,
                    "symbol": sym,
                    "timeframe": tf,
                    "timestamp": ts_iso,
                    "trigger_reason": trigger_reason,
                    "forecast": forecast_dict,
                    "signal": signal_dict,
                    "ict": ict_payload,
                    "jev": jev_dict,
                    "gemini": gemini_dict,
                    "telegram": telegram_result,
                }

                shadow_trade = self.shadow.record_prediction_and_shadow(
                    prediction_id=prediction_id,
                    symbol=sym,
                    timeframe=tf,
                    forecast=forecast_dict,
                    signal=signal_dict,
                    gemini=gemini_dict,
                    payload=payload_to_store,
                    jev=jev_dict,
                )

                # Update auto-predict tracking state
                self.auto_run_count += 1
                self.auto_last_trigger = trigger_reason
                self.auto_last_run_at = ts_iso
                self._auto_last_run_ts = now_mono
                self._auto_last_key = (sym, tf, pred_len)
                self._auto_last_bar_ts = int(
                    forecast_dict.get("last_ts") or (bars[-1].get("ts") if bars else 0) or 0
                )
                self._auto_last_price = float(
                    quote.get("mid") or forecast_dict.get("last_close") or (bars[-1]["close"] if bars else 0.0)
                )
                self._auto_last_atr = float(
                    signal_dict.get("atr") or forecast_dict.get("atr") or 0.0
                )

                response_payload = {
                    **payload_to_store,
                    "shadow_trade": shadow_trade,
                    "shadow_summary": self.shadow.get_summary(),
                    "shadow_trades": self.shadow.get_recent_trades(limit=25),
                    "auto_predict": self.get_auto_status(),
                }

                self._latest_predictions[(sym, tf)] = response_payload
                self._latest_prediction_any = response_payload

                if hasattr(self.orchestrator, "store"):
                    jev_tag = (
                        f" · JEV={jev_dict.get('verdict')}({jev_dict.get('latency_ms')}ms)"
                        if jev_dict
                        else ""
                    )
                    self.orchestrator.store.add_agent_log(
                        "KRONOS",
                        sym,
                        f"{tf}({pred_len}b/{trigger_reason}) {forecast_dict.get('consensus')} · TP-first {signal_dict.get('tp_first_count')}/{signal_dict.get('n_samples')} "
                        f"· EV {float(signal_dict.get('net_ev_r', signal_dict.get('expected_r', 0.0))):+.2f}R"
                        f"{jev_tag} · Gemini={gemini_dict.get('decision')} ({gemini_dict.get('source')})",
                        level="info",
                    )

                self.predict_job["running"] = False
                self._publish_live_update(response_payload, trigger_reason=trigger_reason)
                return response_payload
            except HTTPException:
                self.predict_job["running"] = False
                raise
            except Exception as exc:
                self.predict_job["running"] = False
                self.predict_job["error"] = str(exc)
                logger.exception("Kronos predict failed for %s %s", sym, tf)
                raise HTTPException(status_code=500, detail=f"Kronos predict failed: {exc}") from exc

    async def get_latest(
        self, symbol: str | None = None, timeframe: str | None = None
    ) -> dict[str, Any]:
        sym = symbol.strip() if symbol else None
        tf = timeframe.upper().strip() if timeframe else None

        # Best-effort live evaluation of any OPEN shadow signals against MT5 bars
        try:
            mt5 = getattr(self.orchestrator, "mt5", None)
            if mt5 is not None and getattr(mt5, "connected", False):
                await self.shadow.evaluate_open_with_mt5(mt5, symbol=sym, timeframe=tf)
        except Exception:
            pass

        cached: dict[str, Any] | None = None
        if sym and tf:
            cached = self._latest_predictions.get((sym, tf))
        elif sym:
            for (k_sym, _k_tf), val in reversed(list(self._latest_predictions.items())):
                if k_sym == sym:
                    cached = val
                    break
        else:
            cached = self._latest_prediction_any

        if cached is None:
            stored = self.orchestrator.store.get_latest_kronos_prediction(symbol=sym, timeframe=tf)
            if stored:
                cached = stored

        shadow_summary = self.shadow.get_summary()
        shadow_trades = self.shadow.get_recent_trades(limit=25)

        latest_jev: dict[str, Any] | None = None
        if sym and tf:
            latest_jev = self._latest_jev.get((sym, tf))
        elif sym:
            for (k_sym, _k_tf), val in reversed(list(self._latest_jev.items())):
                if k_sym == sym:
                    latest_jev = val
                    break
        else:
            latest_jev = self._latest_jev_any

        if cached is None:
            return {
                "ok": True,
                "has_data": False,
                "symbol": sym or getattr(self.orchestrator, "focus_symbol", None),
                "timeframe": tf or "M15",
                "forecast": None,
                "signal": None,
                "ict": None,
                "jev": latest_jev,
                "gemini": None,
                "telegram": None,
                "shadow_trade": None,
                "shadow_summary": shadow_summary,
                "shadow_trades": shadow_trades,
            }

        ict_out = cached.get("ict")
        if ict_out is None:
            hist_tail = (cached.get("forecast") or {}).get("history_tail")
            if isinstance(hist_tail, list) and len(hist_tail) >= 20:
                ict_out = _safe_compute_ict(hist_tail)

        return {
            **cached,
            "ict": ict_out,
            "jev": cached.get("jev") or latest_jev,
            "ok": True,
            "has_data": True,
            "shadow_summary": shadow_summary,
            "shadow_trades": shadow_trades,
        }

    async def run_backtest(self, req: KronosBacktestRequest) -> dict[str, Any]:
        sym = (req.symbol or self.orchestrator.focus_symbol or "XAUUSDz").strip()
        tf = str(req.timeframe or "M15").upper().strip()
        bars_target = max(600, min(int(req.bars), 5000))
        n_windows = max(4, min(int(req.n_windows), 120))
        n_samples = max(10, min(int(req.n_samples), 100))
        pred_len = max(6, min(int(req.pred_len), 48))

        async with self._backtest_lock:
            self.backtest_job = {
                "running": True,
                "symbol": sym,
                "timeframe": tf,
                "started_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "error": None,
            }
            try:
                bars = await self._fetch_mt5_bars(sym, tf, target_bars=bars_target)
                if len(bars) < 120:
                    raise HTTPException(
                        status_code=400,
                        detail=f"Insufficient MT5 bars for Kronos backtest ({sym} {tf}): got {len(bars)}",
                    )
                quotes = getattr(self.orchestrator, "quotes", {}) or {}
                spread = float((quotes.get(sym) or {}).get("spread") or 0.0)
                runner = self.get_runner()

                from tradebot.kronos.backtest import run_kronos_backtest

                bt_obj = await asyncio.to_thread(
                    run_kronos_backtest,
                    bars,
                    sym,
                    tf,
                    n_windows=n_windows,
                    n_samples=n_samples,
                    pred_len=pred_len,
                    spread=spread,
                    runner=runner,
                )
                bt_dict = _obj_to_dict(bt_obj)
                result = {
                    **bt_dict,
                    "ok": True,
                    "has_data": True,
                }
                self._latest_backtests[(sym, tf)] = result
                self._latest_backtest_any = result

                if hasattr(self.orchestrator, "store"):
                    self.orchestrator.store.add_agent_log(
                        "KRONOS",
                        sym,
                        f"Backtest {tf} ({n_windows}w × {n_samples}p): verdict={result.get('verdict')} "
                        f"· WR {result.get('kronos', {}).get('win_rate_pct', 0)}% vs Rand {result.get('random_baseline', {}).get('win_rate_pct', 0)}%",
                        level="info",
                    )

                self.backtest_job["running"] = False
                return result
            except HTTPException:
                self.backtest_job["running"] = False
                raise
            except Exception as exc:
                self.backtest_job["running"] = False
                self.backtest_job["error"] = str(exc)
                logger.exception("Kronos backtest failed for %s %s", sym, tf)
                raise HTTPException(status_code=500, detail=f"Kronos backtest failed: {exc}") from exc

    def get_latest_backtest(
        self, symbol: str | None = None, timeframe: str | None = None
    ) -> dict[str, Any]:
        sym = symbol.strip() if symbol else None
        tf = timeframe.upper().strip() if timeframe else None
        cached: dict[str, Any] | None = None
        if sym and tf:
            cached = self._latest_backtests.get((sym, tf))
        elif sym:
            for (k_sym, _k_tf), val in reversed(list(self._latest_backtests.items())):
                if k_sym == sym:
                    cached = val
                    break
        else:
            cached = self._latest_backtest_any

        if cached is None:
            try:
                from tradebot.kronos import backtest as kronos_bt

                if hasattr(kronos_bt, "get_latest_backtest"):
                    raw = kronos_bt.get_latest_backtest(symbol=sym, timeframe=tf)
                    if raw:
                        cached = {**_obj_to_dict(raw), "ok": True, "has_data": True}
            except Exception:
                pass

        if cached is None:
            return {
                "ok": True,
                "has_data": False,
                "symbol": sym or getattr(self.orchestrator, "focus_symbol", None),
                "timeframe": tf or "M15",
            }
        return cached

    def update_config(self, req: KronosConfigRequest) -> dict[str, Any]:
        gem_settings, tg_settings = save_runtime_settings(
            gemini_api_key=req.gemini_api_key,
            gemini_model=req.gemini_model,
            telegram_bot_token=req.telegram_bot_token,
            telegram_chat_id=req.telegram_chat_id,
            telegram_enabled=req.telegram_enabled,
            telegram_cooldown_seconds=req.telegram_cooldown_seconds,
            jev_api_key=req.jev_api_key,
            jev_base_url=req.jev_base_url,
            jev_model=req.jev_model,
            jev_enabled=req.jev_enabled,
            jev_veto_skips_gemini=req.jev_veto_skips_gemini,
            jev_timeout_ms=req.jev_timeout_ms,
            env_path=self.env_path,
            local_path=self.local_path,
        )
        jev_settings = load_jev_settings(env_path=self.env_path, local_path=self.local_path)
        self.advisor.reload_settings(gem_settings)
        self.notifier.reload_settings(tg_settings)
        self.jev.reload_settings(jev_settings)
        return {
            "ok": True,
            "gemini": self.advisor.get_public_status(),
            "jev": self.jev.get_public_status(),
            "telegram": self.notifier.get_public_status(),
        }

    async def test_telegram(self) -> dict[str, Any]:
        return await self.notifier.send_test_alert()


def create_kronos_router(service: KronosService) -> APIRouter:
    router = APIRouter(prefix="/api/kronos", tags=["kronos"])

    @router.get("/status")
    async def api_kronos_status() -> dict[str, Any]:
        return service.get_status()

    @router.post("/setup")
    async def api_kronos_setup() -> dict[str, Any]:
        return service.start_setup()

    @router.post("/predict")
    async def api_kronos_predict(req: KronosPredictRequest) -> dict[str, Any]:
        return await service.run_predict(req)

    @router.get("/latest")
    async def api_kronos_latest(
        symbol: str | None = None, timeframe: str | None = None
    ) -> dict[str, Any]:
        return await service.get_latest(symbol=symbol, timeframe=timeframe)

    @router.post("/jev/judge")
    async def api_kronos_jev_judge(req: KronosJevJudgeRequest) -> dict[str, Any]:
        return await service.run_jev_judge(req)

    @router.post("/jev/test")
    async def api_kronos_jev_test() -> dict[str, Any]:
        return await service.test_jev()

    @router.post("/auto")
    async def api_kronos_auto(req: KronosAutoRequest) -> dict[str, Any]:
        return service.update_auto_config(req)

    @router.post("/backtest")
    async def api_kronos_backtest(req: KronosBacktestRequest) -> dict[str, Any]:
        return await service.run_backtest(req)

    @router.get("/backtest/latest")
    async def api_kronos_backtest_latest(
        symbol: str | None = None, timeframe: str | None = None
    ) -> dict[str, Any]:
        return service.get_latest_backtest(symbol=symbol, timeframe=timeframe)

    @router.post("/config")
    async def api_kronos_config(req: KronosConfigRequest) -> dict[str, Any]:
        return service.update_config(req)

    @router.post("/telegram/test")
    async def api_kronos_telegram_test() -> dict[str, Any]:
        return await service.test_telegram()

    return router


kronos_service = KronosService(orchestrator_ref=orchestrator)
app.include_router(create_kronos_router(kronos_service))


@app.get("/", response_class=HTMLResponse)
async def index() -> FileResponse:
    idx_file = WEB_DIR / "index.html"
    if not idx_file.exists():
        raise HTTPException(status_code=404, detail="Dashboard frontend not found")
    return FileResponse(str(idx_file))


@app.get("/api/state")
async def api_state() -> dict[str, Any]:
    return orchestrator.get_dashboard_state()


@app.get("/api/symbols")
async def api_symbols() -> dict[str, Any]:
    return await orchestrator.get_symbols_catalog()


@app.post("/api/symbols/select")
async def api_symbols_select(req: SymbolsSelectRequest) -> dict[str, Any]:
    res = await orchestrator.update_selected_symbols(
        symbols=req.symbols,
        focus_symbol=req.focus_symbol,
        period_override=req.period_override,
        run_backtest=req.run_backtest,
    )
    if not res.get("ok"):
        raise HTTPException(status_code=400, detail=res.get("error", "Invalid symbol selection"))
    return res


@app.post("/api/symbols/focus")
async def api_symbols_focus(req: FocusSymbolRequest) -> dict[str, Any]:
    res = await orchestrator.set_focus_symbol(req.symbol, period=req.period)
    if not res.get("ok"):
        raise HTTPException(status_code=400, detail=res.get("error", "Could not focus symbol"))
    return res


@app.post("/api/symbols/sync-open-charts")
async def api_symbols_sync_open_charts(req: SyncOpenChartsRequest) -> dict[str, Any]:
    res = await orchestrator.sync_from_open_charts(period_filter=req.period_filter)
    if not res.get("ok"):
        raise HTTPException(status_code=400, detail=res.get("error", "Sync open charts failed"))
    return res


@app.post("/api/precision")
async def api_precision(req: PrecisionRequest) -> dict[str, Any]:
    res = await orchestrator.set_precision(req.precision)
    if not res.get("ok"):
        raise HTTPException(status_code=400, detail=res.get("error", "Precision switch failed"))
    return res


@app.get("/api/alpha/explore")
async def api_alpha_explore(symbol: str | None = None, period: str | None = None) -> dict[str, Any]:
    sym = (symbol or orchestrator.focus_symbol).strip()
    return await orchestrator.explore_symbol_alphas(sym, period=period)


@app.post("/api/alpha/pin")
async def api_alpha_pin(req: AlphaPinRequest) -> dict[str, Any]:
    res = orchestrator.set_alpha_pin(req.alpha_name)
    if not res.get("ok"):
        raise HTTPException(status_code=400, detail=res.get("error", "Alpha pin failed"))
    return res


@app.get("/api/tuning/profiles")
async def api_tuning_profiles() -> dict[str, Any]:
    return {
        "ok": True,
        "profiles": list_symbol_profiles(),
        "focus_symbol": orchestrator.focus_symbol,
    }


@app.post("/api/tuning/apply/{symbol}")
async def api_tuning_apply(symbol: str, period: str | None = None) -> dict[str, Any]:
    res = await orchestrator.apply_symbol_tuning(symbol, period=period)
    if not res.get("ok"):
        raise HTTPException(status_code=400, detail=res.get("error", "Tuning apply failed"))
    return res


@app.post("/api/control/profile")
async def api_control_profile(req: ProfileRequest) -> dict[str, Any]:
    prof = orchestrator.compounder.set_profile(req.profile)
    orchestrator.store.add_agent_log(
        "MCP",
        "COMPOUND",
        f"Strategy Profile -> {prof.name} (risk {prof.risk_per_trade_pct*100:.1f}% · score >= {prof.entry_score_min:.0f} · BE +{prof.be_trigger_r}R · trail {prof.trail_atr_mult}ATR)",
        level="info",
    )
    orchestrator._broadcast_state()
    return {"ok": True, "profile": prof.name}


@app.post("/api/control/news-shield")
async def api_control_news_shield(req: NewsShieldRequest) -> dict[str, Any]:
    orchestrator.compounder.news_shield_enabled = req.enabled
    orchestrator.store.add_agent_log(
        "MCP",
        "SHIELD",
        f"News & Volatility Shield {'ENABLED' if req.enabled else 'DISABLED'}",
        level="info",
    )
    orchestrator._broadcast_state()
    return {"ok": True, "enabled": req.enabled}


@app.post("/api/blocks/toggle")
async def api_blocks_toggle(req: BlockToggleRequest) -> dict[str, Any]:
    switches = orchestrator.compounder.set_block_switch(req.block_id, req.enabled)
    orchestrator.store.add_agent_log(
        "MCP",
        f"BLK:{req.block_id.upper()}",
        f"Trading Block [{req.block_id}] -> {'ON' if req.enabled else 'OFF'}",
        level="info",
    )
    orchestrator._broadcast_state()
    return {"ok": True, "switches": switches}


@app.post("/api/trade/sniper-execute")
async def api_trade_sniper_execute(req: SniperExecuteRequest) -> dict[str, Any]:
    """One-click guarded MT5 live sniper execution (still strictly enforces LIVE armed +
    MT5 Algo Trading permission + DeterministicRiskGuard!).
    """
    if orchestrator.executor.mode != "live" or not req.confirm_live:
        return {
            "ok": False,
            "error": "Auto-Trade LIVE mode must be armed before sending real MT5 orders",
        }
    sym = req.symbol.strip()
    row = next(
        (r for r in orchestrator.swarm_state.get("score_ladder", []) if r["symbol"] == sym),
        None,
    )
    if row is None:
        return {"ok": False, "error": f"No live telemetry for {sym}"}
    sig = {**row, "side": req.side.lower(), "direction": "UP" if req.side.lower() == "buy" else "DN"}
    prof = orchestrator.compounder.profile
    res = await orchestrator.executor.execute_signal(
        signal=sig,
        account_info=orchestrator.account_info,
        terminal_info=orchestrator.terminal_info,
        quotes=orchestrator.quotes,
        mt5_open_positions=orchestrator.mt5_open_positions,
        profile_overrides={
            "risk_per_trade_pct": prof.risk_per_trade_pct,
            "entry_score_min": 0.0,  # Operator explicitly confirmed this sniper setup
            "min_edge_cents": 0.0,
            "max_open_positions": prof.max_open_positions,
        },
    )
    await orchestrator.job_mt5_account_sync()
    orchestrator._broadcast_state()
    if not res.get("executed"):
        return {"ok": False, "error": res.get("error") or res["decision"].reason}
    return {"ok": True, "trade": res.get("trade")}


@app.get("/api/candles/{symbol}")
async def api_candles(symbol: str, period: str | None = None, limit: int = 800) -> dict[str, Any]:
    return await orchestrator.get_candles_payload(
        symbol, period=period, limit=max(20, min(limit, 1200))
    )


@app.get("/api/ai/analysis")
async def api_ai_analysis(symbol: str | None = None, force: bool = False) -> dict[str, Any]:
    return await orchestrator.get_ai_analysis(symbol=symbol, force=force)


@app.post("/api/ai/positions/{ticket}/apply-sltp")
async def api_ai_apply_sltp(ticket: int, req: ApplySLTPRequest) -> dict[str, Any]:
    res = await orchestrator.apply_position_sltp(ticket=ticket, sl=req.sl, tp=req.tp)
    if not res.get("ok"):
        raise HTTPException(status_code=400, detail=res.get("error", "Modify SL/TP failed"))
    return res


@app.get("/api/pipeline/health")
async def api_pipeline_health() -> dict[str, Any]:
    return orchestrator.get_pipeline_health()


@app.post("/api/backtest/run")
async def api_backtest_run() -> dict[str, Any]:
    return await orchestrator.run_backtest_and_portfolio()


@app.get("/api/quantstats/metrics")
async def api_quantstats_metrics() -> dict[str, Any]:
    return orchestrator.quantstats_metrics


@app.get("/api/quantstats/report", response_class=HTMLResponse)
async def api_quantstats_report() -> HTMLResponse:
    report_path = Path(
        orchestrator.quantstats_metrics.get("report_path") or (REPORTS_DIR / "quantstats_report.html")
    )
    if not report_path.exists():
        return HTMLResponse(
            "<html><body style='background:#05070d;color:#d6e4ff;font-family:monospace;padding:24px'>"
            "<h2>QuantStats report is generating...</h2></body></html>"
        )
    html_txt = report_path.read_text(encoding="utf-8")
    if "</head>" in html_txt and "function save(" not in html_txt:
        html_txt = html_txt.replace("</head>", "<script>function save(){}</script></head>", 1)
    return HTMLResponse(html_txt)


@app.post("/api/control/mode")
async def api_control_mode(req: ModeRequest) -> dict[str, Any]:
    res = orchestrator.executor.set_mode(req.mode, confirm_live=req.confirm_live)
    if not res.get("ok"):
        raise HTTPException(status_code=400, detail=res.get("error", "Mode change rejected"))
    orchestrator._broadcast_state()
    return res


@app.post("/api/control/kill-switch")
async def api_kill_switch(req: KillSwitchRequest) -> dict[str, Any]:
    orchestrator.guard.kill_switch = req.enabled
    if req.enabled:
        orchestrator.executor.set_mode("monitor", confirm_live=False)
    closed = []
    if req.enabled and req.close_all_mt5:
        closed = await orchestrator.executor.close_all_mt5_positions(
            orchestrator.mt5_open_positions, orchestrator.terminal_info
        )
    orchestrator.store.add_agent_log(
        "VETO" if req.enabled else "MCP",
        "KILL-SW",
        f"Kill switch {'ENGAGED (MT5 live trading halted)' if req.enabled else 'RELEASED'} · closed {len(closed)} MT5 pos",
        level="error" if req.enabled else "info",
    )
    orchestrator._broadcast_state()
    return {"ok": True, "kill_switch": orchestrator.guard.kill_switch, "closed_count": len(closed)}


@app.post("/api/trade/close-mt5/{ticket}")
async def api_close_mt5_position(ticket: int) -> dict[str, Any]:
    target = next(
        (
            p
            for p in orchestrator.mt5_open_positions
            if int(p.get("position_id") or p.get("ticket") or p.get("identifier") or 0) == int(ticket)
        ),
        None,
    )
    if target is None:
        raise HTTPException(status_code=404, detail="Open MT5 position not found")
    sym = str(target.get("symbol") or "")
    res = await orchestrator.executor.close_mt5_position(sym, int(ticket), orchestrator.terminal_info)
    if not res.get("ok"):
        raise HTTPException(status_code=400, detail=res.get("error", "MT5 close failed"))
    await orchestrator.job_mt5_account_sync()
    orchestrator._broadcast_state()
    return res


@app.websocket("/ws/live")
async def ws_live(websocket: WebSocket) -> None:
    await websocket.accept()
    queue = orchestrator.register_ws_queue()
    try:
        await websocket.send_json(orchestrator.get_dashboard_state())
        while True:
            try:
                payload = await asyncio.wait_for(queue.get(), timeout=15.0)
                await websocket.send_json(payload)
            except asyncio.TimeoutError:
                await websocket.send_json(orchestrator.get_dashboard_state())
    except WebSocketDisconnect:
        pass
    except Exception:
        pass
    finally:
        orchestrator.unregister_ws_queue(queue)
