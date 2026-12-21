from __future__ import annotations

import json
import math
import os
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import httpx
import numpy as np
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from tradebot.api.server import KronosService, create_kronos_router
from tradebot.config import (
    GeminiSettings,
    TelegramSettings,
    load_gemini_settings,
    load_telegram_settings,
    mask_secret,
    save_runtime_settings,
)
from tradebot.kronos.gemini_advisor import GeminiDecisionAdvisor
from tradebot.kronos.shadow_tracker import KronosShadowTracker
from tradebot.notifications.telegram_bot import TelegramNotifier
from tradebot.storage.duckdb_store import DuckDBStore


def _make_bars(
    n: int = 560,
    start_price: float = 2650.0,
    step_sec: int = 900,
    start_ts: int = 1734000000,
    drift: float = 0.25,
) -> list[dict[str, Any]]:
    bars: list[dict[str, Any]] = []
    price = start_price
    for i in range(n):
        ts = start_ts + i * step_sec
        delta = drift + math.sin(i * 0.2) * 1.4
        o = price
        c = max(10.0, o + delta)
        h = max(o, c) + 2.0
        l = min(o, c) - 1.8
        bars.append(
            {
                "ts": ts,
                "time": datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%S"),
                "open": round(o, 2),
                "high": round(h, 2),
                "low": round(l, 2),
                "close": round(c, 2),
                "volume": 120.0 + (i % 25),
            }
        )
        price = c
    return bars


class _StubKronosRunner:
    """Fast deterministic Kronos runner stub producing realistic 100-path OHLC arrays."""

    def __init__(self, bullish: bool = True) -> None:
        self.bullish = bullish
        self.ready = False
        self.loading = False

    def get_status(self) -> dict[str, Any]:
        return {
            "status": "ready" if self.ready else "not_loaded",
            "state": "ready" if self.ready else "not_loaded",
            "ready": self.ready,
            "loading": self.loading,
            "model_id": "NeoQuasar/Kronos-small",
            "tokenizer_id": "NeoQuasar/Kronos-Tokenizer-base",
            "device": "cpu",
            "progress_pct": 100.0 if self.ready else 0.0,
            "message": "ready" if self.ready else "idle",
            "error": None,
            "last_latency_ms": 12.5,
        }

    def start_setup_background(self) -> dict[str, Any]:
        self.ready = True
        self.loading = False
        return self.get_status()

    def predict(
        self,
        bars: list[dict[str, Any]],
        symbol: str,
        timeframe: str = "M15",
        n_samples: int = 100,
        pred_len: int = 24,
        **_kwargs: Any,
    ) -> dict[str, Any]:
        self.ready = True
        last_bar = bars[-1]
        last_close = float(last_bar["close"])
        last_ts = int(last_bar["ts"])
        bar_sec = 900 if timeframe.upper() == "M15" else 300

        rng = np.random.default_rng(7)
        paths_ohlc = np.zeros((n_samples, pred_len, 4), dtype=np.float64)
        step_drift = 1.6 if self.bullish else -1.6

        for s in range(n_samples):
            cur = last_close
            # 78% paths align with trend, 22% counter-trend
            sign = 1.0 if s < int(n_samples * 0.78) else -1.0
            for t in range(pred_len):
                ret = sign * step_drift + rng.normal(0.0, 1.4)
                o = cur
                c = max(1.0, o + ret)
                h = max(o, c) + 1.5
                l = min(o, c) - 1.5
                paths_ohlc[s, t] = [o, h, l, c]
                cur = c

        closes = paths_ohlc[:, :, 3]
        future_ts = [last_ts + (i + 1) * bar_sec for i in range(pred_len)]
        percentiles = {
            f"p{q}": [round(float(v), 2) for v in np.percentile(closes, q, axis=0)]
            for q in (10, 25, 50, 75, 90)
        }
        sample_paths = [[round(float(x), 2) for x in closes[i]] for i in range(min(25, n_samples))]
        bull_pct = float(np.mean(closes[:, -1] > last_close) * 100.0)
        bear_pct = 100.0 - bull_pct
        disp_pct = float((percentiles["p90"][-1] - percentiles["p10"][-1]) / last_close * 100.0)
        exp_move = float((percentiles["p50"][-1] - last_close) / last_close * 100.0)

        return {
            "symbol": symbol,
            "timeframe": timeframe.upper(),
            "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "input_bars": len(bars),
            "pred_len": pred_len,
            "n_samples": n_samples,
            "last_close": last_close,
            "last_ts": last_ts,
            "bar_seconds": bar_sec,
            "future_timestamps": future_ts,
            "percentiles": percentiles,
            "sample_paths": sample_paths,
            "paths_ohlc": paths_ohlc,
            "consensus": "TREND_BULL" if self.bullish else "TREND_BEAR",
            "bullish_pct": round(bull_pct, 1),
            "bearish_pct": round(bear_pct, 1),
            "dispersion_pct": round(disp_pct, 3),
            "expected_move_pct": round(exp_move, 3),
            "atr": 4.2,
            "device": "cpu",
            "latency_ms": 12.5,
            "model_id": "NeoQuasar/Kronos-small",
        }


class _StubMT5:
    def __init__(self, bars: list[dict[str, Any]]) -> None:
        self._bars = bars
        self.connected = True

    async def get_candles(
        self,
        symbol: str,
        period: str = "M15",
        lookback_hours: int | None = None,
        limit: int = 600,
    ) -> list[dict[str, Any]]:
        return self._bars[-limit:]


def test_runtime_config_persistence_and_secret_masking(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    for k in ("GEMINI_API_KEY", "GOOGLE_API_KEY", "GEMINI_MODEL", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID", "TELEGRAM_ENABLED"):
        monkeypatch.delenv(k, raising=False)

    env_path = tmp_path / ".env"
    local_path = tmp_path / ".env.local"

    gem0 = load_gemini_settings(env_path=env_path, local_path=local_path)
    tg0 = load_telegram_settings(env_path=env_path, local_path=local_path)
    assert gem0.configured is False
    assert gem0.public_dict()["source_mode"] == "quant_fallback"
    assert tg0.configured is False
    assert tg0.enabled is False

    gem1, tg1 = save_runtime_settings(
        gemini_api_key="test-gemini-placeholder-key-5678",
        gemini_model="gemini-2.5-pro",
        telegram_bot_token="123456789:AAFakeTelegramBotToken9999",
        telegram_chat_id="-100987654321",
        telegram_enabled=True,
        env_path=env_path,
        local_path=local_path,
    )
    assert gem1.configured is True
    assert gem1.model == "gemini-2.5-pro"
    assert gem1.public_dict()["key_masked"] == "****5678"
    assert "placeholder" not in json.dumps(gem1.public_dict())

    assert tg1.configured is True
    assert tg1.enabled is True
    assert tg1.public_dict()["bot_token_masked"] == "****9999"
    assert "AAFakeTelegram" not in json.dumps(tg1.public_dict())

    # File mode should be restrictive 0600 on POSIX
    mode = os.stat(local_path).st_mode & 0o777
    assert mode == 0o600

    # Updating model with empty secret MUST NOT erase stored API key or bot token
    gem2, tg2 = save_runtime_settings(
        gemini_api_key="",
        gemini_model="gemini-2.5-flash",
        telegram_bot_token="",
        telegram_chat_id="",
        telegram_enabled=False,
        env_path=env_path,
        local_path=local_path,
    )
    assert gem2.api_key == "test-gemini-placeholder-key-5678"
    assert gem2.model == "gemini-2.5-flash"
    assert tg2.bot_token == "123456789:AAFakeTelegramBotToken9999"
    assert tg2.chat_id == "-100987654321"
    assert tg2.enabled is False

    # Explicit clear
    gem3, _ = save_runtime_settings(
        gemini_api_key="__CLEAR__",
        env_path=env_path,
        local_path=local_path,
    )
    assert gem3.configured is False
    assert mask_secret("short") == "****"


def test_gemini_advisor_honest_fallback_and_live_guardrails():
    forecast = {
        "symbol": "XAUUSDz",
        "timeframe": "M15",
        "consensus": "TREND_BULL",
        "n_samples": 100,
        "pred_len": 24,
        "bullish_pct": 74.0,
        "bearish_pct": 26.0,
        "dispersion_pct": 0.65,
        "expected_move_pct": 0.48,
        "atr": 5.0,
        "last_close": 2650.0,
        "percentiles": {"p10": [2640.0], "p50": [2662.0], "p90": [2675.0]},
    }
    strong_signal = {
        "symbol": "XAUUSDz",
        "timeframe": "M15",
        "direction": "LONG",
        "consensus": "TREND_BULL",
        "entry": 2650.0,
        "stop_loss": 2642.5,
        "take_profit": 2665.0,
        "invalidation_price": 2642.5,
        "rr_ratio": 2.0,
        "atr": 5.0,
        "n_samples": 100,
        "tp_first_count": 68,
        "sl_first_count": 22,
        "neither_count": 10,
        "p_tp_before_sl": 0.7556,
        "expected_r": 1.12,
        "net_ev_r": 0.95,
        "cost_r": 0.08,
        "quant_decision": "EXECUTE",
        "risk_multiplier": 1.0,
        "reason": "Strong bullish consensus",
    }

    # 1) Unconfigured advisor MUST honestly report quant_fallback
    advisor_no_key = GeminiDecisionAdvisor(GeminiSettings(api_key="", model="gemini-2.5-flash"))
    res_fb = advisor_no_key.advise_sync(
        forecast=forecast,
        signal=strong_signal,
        quote={"bid": 2649.8, "ask": 2650.2, "mid": 2650.0, "spread": 0.4, "digits": 2},
        account_info={"equity": 5000.0, "balance": 5000.0},
        mt5_open_positions=[],
    )
    assert res_fb["source"] == "quant_fallback"
    assert res_fb["model_used"] == "quant_fallback"
    assert res_fb["decision"] == "EXECUTE"
    assert 0.5 <= res_fb["size_multiplier"] <= 1.0
    assert res_fb["thesis_zh"] and res_fb["thesis_en"]
    assert res_fb["risk_notes_zh"] and res_fb["risk_notes_en"]

    # 2) Mocked live Gemini client + hard risk guardrails (widened SL, extreme confidence, upsize)
    advisor_live = GeminiDecisionAdvisor(
        GeminiSettings(api_key="AIzaFakeTestKey9999", model="gemini-2.5-pro")
    )

    class _FakeModels:
        def __init__(self, payload: dict[str, Any]) -> None:
            self._payload = payload

        def generate_content(self, **_kwargs: Any) -> Any:
            return SimpleNamespace(text=json.dumps(self._payload), parsed=None)

    # Attempt to widen SL to 2600 (below 2642.5), set confidence=99, size_multiplier=1.0
    advisor_live._build_client = lambda: SimpleNamespace(  # type: ignore[method-assign]
        models=_FakeModels(
            {
                "decision": "EXECUTE",
                "size_multiplier": 1.0,
                "confidence": 99,
                "thesis_zh": "多头路径占优，允许执行。",
                "thesis_en": "Bullish path race dominates; approve execution.",
                "risk_notes_zh": "注意美盘波动。",
                "risk_notes_en": "Watch NY session volatility.",
                "invalidation_price": 2600.0,  # illegal widening!
            }
        )
    )
    res_live = advisor_live.advise_sync(
        forecast=forecast,
        signal=strong_signal,
        quote={"bid": 2649.8, "ask": 2650.2, "mid": 2650.0, "spread": 0.4, "digits": 2},
    )
    assert res_live["source"] == "gemini_live"
    assert res_live["model_used"] == "gemini-2.5-pro"
    assert res_live["decision"] == "EXECUTE"
    # Widening blocked: invalidation_price cannot be below stop_loss (2642.5)
    assert res_live["invalidation_price"] >= 2642.5
    # Confidence anchored to 68/(68+22)=76% ± 15 => <= 91
    assert res_live["confidence"] <= 91

    # 3) Hard guardrail: LLM cannot override a quant SKIP into EXECUTE
    skip_signal = {**strong_signal, "quant_decision": "SKIP", "risk_multiplier": 0.0}
    res_skip = advisor_live.advise_sync(forecast=forecast, signal=skip_signal)
    assert res_skip["source"] == "gemini_live"
    assert res_skip["decision"] == "SKIP"
    assert res_skip["size_multiplier"] == 0.0

    # 4) API error -> honest quant_fallback with error field populated
    def _boom() -> Any:
        raise RuntimeError("network timeout")

    advisor_live._build_client = _boom  # type: ignore[method-assign]
    res_err = advisor_live.advise_sync(forecast=forecast, signal=strong_signal)
    assert res_err["source"] == "quant_fallback"
    assert res_err["error"] and "network timeout" in res_err["error"]


@pytest.mark.asyncio
async def test_telegram_notifier_delivery_cooldown_and_test_alert():
    sent_requests: list[dict[str, Any]] = []

    def _handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content.decode("utf-8"))
        sent_requests.append({"url": str(request.url), "body": body})
        return httpx.Response(
            200,
            json={"ok": True, "result": {"message_id": 100 + len(sent_requests)}},
        )

    transport = httpx.MockTransport(_handler)
    async with httpx.AsyncClient(transport=transport) as client:
        notifier = TelegramNotifier(
            TelegramSettings(
                bot_token="999:FakeBotTokenXYZ",
                chat_id="12345678",
                enabled=True,
                cooldown_seconds=300,
            ),
            http_client=client,
        )

        # Test alert succeeds
        test_res = await notifier.send_test_alert()
        assert test_res["ok"] is True
        assert test_res["status_code"] == 200
        assert test_res["message_id"] == 101

        sig = {
            "direction": "LONG",
            "entry": 2650.0,
            "stop_loss": 2642.0,
            "take_profit": 2666.0,
            "tp_first_count": 70,
            "sl_first_count": 20,
            "n_samples": 100,
            "p_tp_before_sl": 0.78,
            "net_ev_r": 0.85,
            "quant_decision": "EXECUTE",
            "risk_multiplier": 1.0,
        }
        gem = {
            "decision": "EXECUTE",
            "size_multiplier": 1.0,
            "confidence": 82,
            "thesis_zh": "多头共振",
            "thesis_en": "Bullish alignment",
            "source": "quant_fallback",
            "model_used": "quant_fallback",
        }

        # First alert sends
        r1 = await notifier.notify_signal(
            symbol="XAUUSDz", timeframe="M15", forecast={"consensus": "TREND_BULL"}, signal=sig, gemini=gem
        )
        assert r1["sent"] is True
        assert r1["attempted"] is True

        # Second alert for same symbol hits cooldown
        r2 = await notifier.notify_signal(
            symbol="XAUUSDz", timeframe="M15", forecast={"consensus": "TREND_BULL"}, signal=sig, gemini=gem
        )
        assert r2["sent"] is False
        assert str(r2["skipped_reason"]).startswith("cooldown_active_")

        # Different symbol still sends
        r3 = await notifier.notify_signal(
            symbol="BTCUSDz", timeframe="M15", forecast={"consensus": "TREND_BULL"}, signal=sig, gemini=gem
        )
        assert r3["sent"] is True

        # SKIP never sends
        r4 = await notifier.notify_signal(
            symbol="USTECz",
            timeframe="M15",
            forecast={"consensus": "CHOPPY"},
            signal={**sig, "quant_decision": "SKIP"},
            gemini={**gem, "decision": "SKIP"},
        )
        assert r4["sent"] is False
        assert r4["skipped_reason"] == "decision_is_skip"


def test_shadow_tracker_duckdb_lifecycle_tp_sl_tie_and_expiry(tmp_path: Path):
    store = DuckDBStore(db_path=tmp_path / "shadow_test.duckdb")
    try:
        tracker = KronosShadowTracker(store)
        base_ts = 1734500000

        # 1) Open LONG trade that will HIT_TP
        tr_tp = tracker.record_prediction_and_shadow(
            prediction_id="pred_tp",
            symbol="XAUUSDz",
            timeframe="M15",
            forecast={"last_ts": base_ts, "last_close": 2650.0, "pred_len": 4, "consensus": "TREND_BULL"},
            signal={
                "direction": "LONG",
                "entry": 2650.0,
                "stop_loss": 2640.0,
                "take_profit": 2670.0,
                "p_tp_before_sl": 0.72,
                "net_ev_r": 0.85,
                "quant_decision": "EXECUTE",
                "risk_multiplier": 1.0,
            },
            gemini={"decision": "EXECUTE", "size_multiplier": 1.0, "confidence": 75, "source": "quant_fallback"},
            payload={"ok": True},
        )
        assert tr_tp is not None and tr_tp["status"] == "OPEN"

        # 2) SKIP should NOT create shadow trade
        tr_skip = tracker.record_prediction_and_shadow(
            prediction_id="pred_skip",
            symbol="XAUUSDz",
            timeframe="M15",
            forecast={"last_ts": base_ts, "last_close": 2650.0, "pred_len": 4, "consensus": "CHOPPY"},
            signal={"direction": "NONE", "entry": 2650.0, "stop_loss": 0.0, "take_profit": 0.0, "quant_decision": "SKIP"},
            gemini={"decision": "SKIP", "size_multiplier": 0.0},
            payload={"ok": True},
        )
        assert tr_skip is None

        # Evaluate bars -> bar 2 hits TP (2672 >= 2670)
        res_tp = tracker.evaluate_bars(
            symbol="XAUUSDz",
            timeframe="M15",
            bars=[
                {"ts": base_ts + 900, "open": 2650.0, "high": 2658.0, "low": 2646.0, "close": 2656.0},
                {"ts": base_ts + 1800, "open": 2656.0, "high": 2672.0, "low": 2655.0, "close": 2669.0},
            ],
        )
        assert res_tp["closed"] == 1
        trades = tracker.get_recent_trades(symbol="XAUUSDz")
        assert trades[0]["status"] == "HIT_TP"
        assert trades[0]["simulated_r"] == pytest.approx(2.0, abs=0.01)

        # 3) Same-bar SL & TP touch -> conservative HIT_SL (-1.0R)
        tracker.record_prediction_and_shadow(
            prediction_id="pred_tie",
            symbol="BTCUSDz",
            timeframe="M15",
            forecast={"last_ts": base_ts, "last_close": 100000.0, "pred_len": 3, "consensus": "TREND_BULL"},
            signal={
                "direction": "LONG",
                "entry": 100000.0,
                "stop_loss": 99000.0,
                "take_profit": 102000.0,
                "quant_decision": "REDUCE_SIZE",
                "risk_multiplier": 0.5,
            },
            gemini={"decision": "REDUCE_SIZE", "size_multiplier": 0.5, "confidence": 60, "source": "quant_fallback"},
            payload={"ok": True},
        )
        tracker.evaluate_bars(
            symbol="BTCUSDz",
            timeframe="M15",
            bars=[
                {"ts": base_ts + 900, "open": 100000.0, "high": 102500.0, "low": 98500.0, "close": 101000.0},
            ],
        )
        btc_tr = tracker.get_recent_trades(symbol="BTCUSDz")[0]
        assert btc_tr["status"] == "HIT_SL"
        assert btc_tr["simulated_r"] == pytest.approx(-1.0, abs=0.01)

        # 4) Horizon elapsed -> EXPIRED with mark-to-market R
        tracker.record_prediction_and_shadow(
            prediction_id="pred_exp",
            symbol="USTECz",
            timeframe="M15",
            forecast={"last_ts": base_ts, "last_close": 20000.0, "pred_len": 2, "consensus": "TREND_SHORT"},
            signal={
                "direction": "SHORT",
                "entry": 20000.0,
                "stop_loss": 20100.0,
                "take_profit": 19800.0,
                "quant_decision": "EXECUTE",
                "risk_multiplier": 1.0,
            },
            gemini={"decision": "EXECUTE", "size_multiplier": 1.0, "confidence": 68, "source": "quant_fallback"},
            payload={"ok": True},
        )
        tracker.evaluate_bars(
            symbol="USTECz",
            timeframe="M15",
            bars=[
                {"ts": base_ts + 900, "open": 20000.0, "high": 20040.0, "low": 19950.0, "close": 19960.0},
                {"ts": base_ts + 1800, "open": 19960.0, "high": 19980.0, "low": 19920.0, "close": 19950.0},
            ],
        )
        ustec_tr = tracker.get_recent_trades(symbol="USTECz")[0]
        assert ustec_tr["status"] == "EXPIRED"
        assert ustec_tr["simulated_r"] == pytest.approx(0.5, abs=0.01)

        summary = tracker.get_summary()
        assert summary["total"] == 3
        assert summary["hit_tp"] == 1
        assert summary["hit_sl"] == 1
        assert summary["expired"] == 1
        assert summary["win_rate_pct"] == 50.0
        assert summary["total_r"] == pytest.approx(1.5, abs=0.02)

        # Verify table counts include both new tables
        counts = store.get_table_counts()
        assert counts["kronos_predictions"] == 4
        assert counts["kronos_shadow_trades"] == 3
    finally:
        store.close()


def test_kronos_fastapi_endpoints_end_to_end(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    for k in ("GEMINI_API_KEY", "GOOGLE_API_KEY", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID", "TELEGRAM_ENABLED"):
        monkeypatch.delenv(k, raising=False)

    store = DuckDBStore(db_path=tmp_path / "api_test.duckdb")
    bars = _make_bars(n=720)
    orch = SimpleNamespace(
        store=store,
        mt5=_StubMT5(bars),
        focus_symbol="XAUUSDz",
        quotes={"XAUUSDz": {"symbol": "XAUUSDz", "bid": 2789.8, "ask": 2790.2, "mid": 2790.0, "spread": 0.4, "digits": 2}},
        account_info={"equity": 10000.0, "balance": 10000.0, "margin_free": 9500.0},
        mt5_open_positions=[],
    )

    tg_calls: list[dict[str, Any]] = []

    def _tg_handler(request: httpx.Request) -> httpx.Response:
        tg_calls.append(json.loads(request.content.decode("utf-8")))
        return httpx.Response(200, json={"ok": True, "result": {"message_id": 777}})

    tg_client = httpx.AsyncClient(transport=httpx.MockTransport(_tg_handler))
    env_path = tmp_path / ".env"
    local_path = tmp_path / ".env.local"

    service = KronosService(
        orchestrator_ref=orch,
        runner=_StubKronosRunner(bullish=True),
        advisor=GeminiDecisionAdvisor(load_gemini_settings(env_path=env_path, local_path=local_path)),
        notifier=TelegramNotifier(
            load_telegram_settings(env_path=env_path, local_path=local_path),
            http_client=tg_client,
        ),
        env_path=env_path,
        local_path=local_path,
    )

    test_app = FastAPI()
    test_app.include_router(create_kronos_router(service))

    try:
        with TestClient(test_app) as client:
            # 1) GET /api/kronos/status
            r_status = client.get("/api/kronos/status")
            assert r_status.status_code == 200
            st = r_status.json()
            assert st["ok"] is True
            assert st["gemini"]["configured"] is False
            assert st["gemini"]["source_mode"] == "quant_fallback"
            assert st["telegram"]["configured"] is False

            # 2) POST /api/kronos/setup
            r_setup = client.post("/api/kronos/setup")
            assert r_setup.status_code == 200
            assert r_setup.json()["model"]["ready"] is True

            # 3) POST /api/kronos/config (configure Telegram + Gemini model without leaking raw secrets)
            r_cfg = client.post(
                "/api/kronos/config",
                json={
                    "gemini_model": "gemini-2.5-pro",
                    "telegram_bot_token": "555:SecretBotTokenABCD",
                    "telegram_chat_id": "99887766",
                    "telegram_enabled": True,
                },
            )
            assert r_cfg.status_code == 200
            cfg_body = r_cfg.json()
            assert cfg_body["gemini"]["model"] == "gemini-2.5-pro"
            assert cfg_body["telegram"]["configured"] is True
            assert cfg_body["telegram"]["enabled"] is True
            assert cfg_body["telegram"]["bot_token_masked"] == "****ABCD"
            assert "SecretBotToken" not in r_cfg.text

            # 4) POST /api/kronos/telegram/test
            r_tg = client.post("/api/kronos/telegram/test")
            assert r_tg.status_code == 200
            assert r_tg.json()["ok"] is True
            assert r_tg.json()["message_id"] == 777

            # 5) POST /api/kronos/predict (default pred_len=100)
            r_pred = client.post(
                "/api/kronos/predict",
                json={
                    "symbol": "XAUUSDz",
                    "timeframe": "M15",
                    "n_samples": 100,
                    "run_gemini": True,
                    "notify_telegram": True,
                },
            )
            assert r_pred.status_code == 200
            pred = r_pred.json()
            assert pred["ok"] is True
            assert pred["has_data"] is True
            assert "paths_ohlc" not in pred["forecast"]
            assert pred["forecast"]["pred_len"] == 100
            assert len(pred["forecast"]["percentiles"]["p50"]) == 100
            assert len(pred["forecast"]["sample_paths"]) == 25
            assert pred["signal"]["tp_first_count"] + pred["signal"]["sl_first_count"] + pred["signal"]["neither_count"] == 100
            assert pred["gemini"]["source"] == "quant_fallback"
            assert pred["gemini"]["decision"] in ("EXECUTE", "REDUCE_SIZE")
            assert pred["shadow_trade"] is not None
            assert pred["shadow_trade"]["status"] == "OPEN"
            assert pred["shadow_trade"]["horizon_bars"] == 100
            assert pred["ict"] is not None and pred["ict"]["ok"] is True
            assert "summary" in pred["ict"] and "fvgs" in pred["ict"]
            assert pred["telegram"]["sent"] is True

            # 6) GET /api/kronos/latest
            r_latest = client.get("/api/kronos/latest?symbol=XAUUSDz&timeframe=M15")
            assert r_latest.status_code == 200
            latest = r_latest.json()
            assert latest["has_data"] is True
            assert latest["prediction_id"] == pred["prediction_id"]
            assert latest["ict"] is not None and latest["ict"]["ok"] is True
            assert latest["shadow_summary"]["total"] == 1

            # 7) POST /api/kronos/backtest + GET /api/kronos/backtest/latest
            r_bt = client.post(
                "/api/kronos/backtest",
                json={
                    "symbol": "XAUUSDz",
                    "timeframe": "M15",
                    "bars": 720,
                    "n_windows": 6,
                    "n_samples": 20,
                },
            )
            assert r_bt.status_code == 200
            bt = r_bt.json()
            assert bt["ok"] is True
            assert bt["has_data"] is True
            assert "kronos" in bt and "random_baseline" in bt
            assert bt["verdict"] in ("EDGE_CONFIRMED", "MARGINAL", "NO_EDGE")

            r_bt_latest = client.get("/api/kronos/backtest/latest?symbol=XAUUSDz&timeframe=M15")
            assert r_bt_latest.status_code == 200
            assert r_bt_latest.json()["has_data"] is True
            assert r_bt_latest.json()["run_id"] == bt["run_id"]

            # 8) POST /api/kronos/auto & status auto_predict fields
            st2 = client.get("/api/kronos/status").json()
            assert "auto_predict" in st2
            assert st2["auto_predict"]["enabled"] is True
            assert st2["auto_predict"]["interval_seconds"] == 15
            assert st2["auto_predict"]["pred_len"] == 100
            assert st2["auto_predict"]["run_count"] >= 1

            r_auto = client.post(
                "/api/kronos/auto",
                json={
                    "enabled": False,
                    "interval_seconds": 20,
                    "timeframe": "M5",
                    "pred_len": 50,
                    "symbol": "USTECz",
                },
            )
            assert r_auto.status_code == 200
            ap = r_auto.json()["auto_predict"]
            assert ap["enabled"] is False
            assert ap["interval_seconds"] == 20
            assert ap["timeframe"] == "M5"
            assert ap["pred_len"] == 50
            assert ap["symbol"] == "USTECz"
            assert ap["tracking_focus"] is False

            # Empty symbol resets to track focus_symbol
            r_auto2 = client.post("/api/kronos/auto", json={"enabled": True, "symbol": ""})
            assert r_auto2.status_code == 200
            ap2 = r_auto2.json()["auto_predict"]
            assert ap2["enabled"] is True
            assert ap2["tracking_focus"] is True
            assert ap2["symbol"] == "XAUUSDz"
    finally:
        store.close()


def test_kronos_auto_trigger_rules_and_ws_broadcast(tmp_path: Path):
    store = DuckDBStore(db_path=tmp_path / "auto_trigger.duckdb")
    ws_messages: list[dict[str, Any]] = []
    bars = _make_bars(n=640)
    orch = SimpleNamespace(
        store=store,
        mt5=_StubMT5(bars),
        focus_symbol="USTECz",
        quotes={"USTECz": {"symbol": "USTECz", "bid": 28000.0, "ask": 28000.5, "mid": 28000.25, "spread": 0.5, "digits": 2}},
        account_info={"equity": 10000.0},
        mt5_open_positions=[],
        kronos_live_meta={},
        broadcast_ws_payload=lambda payload: ws_messages.append(payload),
    )
    service = KronosService(
        orchestrator_ref=orch,
        runner=_StubKronosRunner(bullish=True),
        env_path=tmp_path / ".env",
        local_path=tmp_path / ".env.local",
    )
    try:
        # Startup trigger
        assert service._evaluate_auto_trigger("USTECz", "M5", 100) == "startup"

        # After setting last state, check price_move trigger (>= 0.20 * ATR)
        import time as _t

        service._auto_last_key = ("USTECz", "M5", 100)
        service._auto_last_run_ts = _t.monotonic() - 5.0
        service._auto_last_bar_ts = int(_t.time()) + 3600
        service._auto_last_price = 28000.25
        service._auto_last_atr = 20.0
        assert service._evaluate_auto_trigger("USTECz", "M5", 100) is None

        # Price moves +5.0 (>= 0.20 * 20 = 4.0) -> triggers price_move
        orch.quotes["USTECz"]["mid"] = 28005.5
        assert service._evaluate_auto_trigger("USTECz", "M5", 100) == "price_move"

        # Symbol/tf change -> triggers symbol_or_tf_change
        assert service._evaluate_auto_trigger("USTECz", "M15", 100) == "symbol_or_tf_change"

        # Verify WS push payload format on publish
        service._publish_live_update(
            {
                "prediction_id": "krn_ws_test",
                "symbol": "USTECz",
                "timeframe": "M5",
                "timestamp": "2026-12-21T12:15:00Z",
                "forecast": {"pred_len": 100, "n_samples": 100, "consensus": "TREND_BULL"},
                "signal": {"direction": "LONG"},
                "jev": {"verdict": "FAST_PASS"},
                "gemini": {"decision": "EXECUTE"},
            },
            trigger_reason="price_move",
        )
        assert len(ws_messages) == 1
        assert ws_messages[0]["type"] == "kronos_update"
        assert ws_messages[0]["kronos_live"]["prediction_id"] == "krn_ws_test"
        assert ws_messages[0]["kronos_live"]["trigger_reason"] == "price_move"
        assert orch.kronos_live_meta["prediction_id"] == "krn_ws_test"
    finally:
        store.close()
