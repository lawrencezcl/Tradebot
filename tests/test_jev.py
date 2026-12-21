from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import duckdb
import httpx
import pandas as pd
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from tests.test_kronos_api import _StubKronosRunner, _StubMT5, _make_bars
from tradebot.api.server import KronosService, create_kronos_router
from tradebot.config import (
    JevSettings,
    load_gemini_settings,
    load_jev_settings,
    load_telegram_settings,
    save_runtime_settings,
)
from tradebot.kronos.gemini_advisor import GeminiDecisionAdvisor
from tradebot.kronos.jev_judge import (
    JevSystemOneJudge,
    compute_cascade_verdict,
    extract_market_features,
    verbalize_market_state,
)
from tradebot.notifications.telegram_bot import TelegramNotifier
from tradebot.storage.duckdb_store import DuckDBStore


def test_jev_config_persistence_and_masking(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    for k in (
        "TYPESAFE_API_KEY",
        "JEV_API_KEY",
        "TYPESAFE_BASE_URL",
        "JEV_BASE_URL",
        "TYPESAFE_DEFAULT_MODEL",
        "JEV_MODEL",
        "JEV_ENABLED",
        "JEV_VETO_SKIPS_GEMINI",
        "JEV_TIMEOUT_MS",
    ):
        monkeypatch.delenv(k, raising=False)

    env_path = tmp_path / ".env"
    local_path = tmp_path / ".env.local"

    j0 = load_jev_settings(env_path=env_path, local_path=local_path)
    assert j0.configured is False
    assert j0.enabled is True
    assert j0.veto_skips_gemini is True
    assert j0.base_url == "https://api.typesafe.ai"
    assert j0.model == "jev-latest"
    assert j0.public_dict()["source_mode"] == "calibrated_local_fallback"

    save_runtime_settings(
        jev_api_key="ts_live_secret_token_9876",
        jev_base_url="https://api.typesafe.ai/",
        jev_model="jev-2026-09-15",
        jev_enabled=True,
        jev_veto_skips_gemini=False,
        jev_timeout_ms=1800,
        env_path=env_path,
        local_path=local_path,
    )
    j1 = load_jev_settings(env_path=env_path, local_path=local_path)
    assert j1.configured is True
    assert j1.model == "jev-2026-09-15"
    assert j1.base_url == "https://api.typesafe.ai"
    assert j1.veto_skips_gemini is False
    assert j1.timeout_ms == 1800
    pub = j1.public_dict()
    assert pub["key_masked"] == "****9876"
    assert pub["source_mode"] == "jev_live"
    assert "ts_live_secret" not in json.dumps(pub)

    # Empty key preserves stored secret
    save_runtime_settings(
        jev_api_key="",
        jev_model="jev-latest",
        jev_veto_skips_gemini=True,
        env_path=env_path,
        local_path=local_path,
    )
    j2 = load_jev_settings(env_path=env_path, local_path=local_path)
    assert j2.api_key == "ts_live_secret_token_9876"
    assert j2.model == "jev-latest"
    assert j2.veto_skips_gemini is True

    # Explicit clear removes secret
    save_runtime_settings(jev_api_key="__CLEAR__", env_path=env_path, local_path=local_path)
    j3 = load_jev_settings(env_path=env_path, local_path=local_path)
    assert j3.configured is False


@pytest.mark.asyncio
async def test_jev_live_systemone_wire_format_and_test_connection():
    captured: list[dict[str, Any]] = []

    def _handler(request: httpx.Request) -> httpx.Response:
        assert request.headers.get("authorization") == "Bearer ts_test_key_1234"
        if request.method == "GET" and request.url.path == "/v1/models":
            return httpx.Response(
                200,
                json={"models": [{"name": "jev-latest"}, {"name": "jev-2026-09-15"}]},
            )
        if request.method == "POST" and request.url.path == "/v1/systemone":
            body = json.loads(request.content.decode("utf-8"))
            captured.append(body)
            assert body["model"] == "jev-latest"
            assert set(body["questions"].keys()) == {"action_choice", "signal_valid", "regime_risk"}
            assert body["questions"]["signal_valid"]["type"] == "noul"
            return httpx.Response(
                200,
                json={
                    "model": "jev-2026-09-15",
                    "usage": {"input_tokens": 185, "output_tokens": 12},
                    "answers": {
                        "action_choice": {
                            "type": "choice",
                            "choice": "LONG",
                            "confidence": 0.81,
                            "probabilities": {"LONG": 0.81, "SHORT": 0.07, "WAIT": 0.12},
                        },
                        "signal_valid": {"type": "noul", "noul": 0.79},
                        "regime_risk": {
                            "type": "choice",
                            "choice": "CLEAN_TREND",
                            "confidence": 0.76,
                            "probabilities": {
                                "CLEAN_TREND": 0.76,
                                "MEAN_REV": 0.10,
                                "CHOP_TRAP": 0.09,
                                "TAIL_RISK": 0.05,
                            },
                        },
                    },
                },
            )
        return httpx.Response(404, json={"detail": "Not found"})

    async with httpx.AsyncClient(transport=httpx.MockTransport(_handler)) as client:
        judge = JevSystemOneJudge(
            JevSettings(
                api_key="ts_test_key_1234",
                base_url="https://api.typesafe.ai",
                model="jev-latest",
                enabled=True,
                veto_skips_gemini=True,
                timeout_ms=2000,
            ),
            http_client=client,
        )

        conn = await judge.test_connection()
        assert conn["ok"] is True
        assert conn["status_code"] == 200
        assert "jev-latest" in conn["models"]

        res = await judge.judge(
            symbol="XAUUSDz",
            timeframe="M15",
            quote={"mid": 2650.0, "spread": 0.35},
            indicators={
                "ema_fast": 2648.0,
                "ema_slow": 2644.0,
                "ema_trend": 2635.0,
                "rsi": 61.5,
                "adx": 31.0,
                "chop": 38.0,
                "ker": 0.54,
                "atr": 4.5,
                "supertrend_dir": 1,
            },
            orderbook_imbalance=0.35,
            forecast={"consensus": "TREND_BULL", "bullish_pct": 76.0, "n_samples": 100, "vol_ratio": 0.95},
            signal={"direction": "LONG", "tp_first_count": 62, "sl_first_count": 26, "neither_count": 12, "p_tp_before_sl": 0.70, "net_ev_r": 0.68},
        )
        assert len(captured) == 1
        assert "XAUUSDz" in captured[0]["state"]
        assert "Kronos 100-path" in captured[0]["state"]
        assert res["source"] == "jev_live"
        assert res["model_used"] == "jev-2026-09-15"
        assert res["verdict"] == "FAST_PASS"
        assert res["recommended_action"] == "LONG"
        assert res["signal_quality_pct"] == 79
        assert res["regime"] == "CLEAN_TREND"
        assert res["error"] is None


@pytest.mark.asyncio
async def test_jev_local_calibrated_fallback_regimes_and_error_fallback():
    judge = JevSystemOneJudge(JevSettings(api_key=""))

    # 1) Clean bullish trend + strong Kronos -> FAST_PASS in <10ms
    pass_res = await judge.judge(
        symbol="XAUUSDz",
        timeframe="M15",
        quote={"mid": 2650.0, "spread": 0.25},
        indicators={
            "ema_fast": 2649.0,
            "ema_slow": 2644.0,
            "ema_trend": 2630.0,
            "rsi": 62.0,
            "adx": 34.0,
            "chop": 34.0,
            "ker": 0.62,
            "atr": 5.0,
            "supertrend_dir": 1,
        },
        orderbook_imbalance=0.45,
        forecast={"consensus": "TREND_BULL", "bullish_pct": 84.0, "n_samples": 100, "vol_ratio": 0.92},
        signal={"direction": "LONG", "tp_first_count": 68, "sl_first_count": 20, "neither_count": 12, "p_tp_before_sl": 0.77, "net_ev_r": 0.95},
    )
    assert pass_res["source"] == "calibrated_local_fallback"
    assert pass_res["verdict"] == "FAST_PASS"
    assert pass_res["recommended_action"] == "LONG"
    assert pass_res["latency_ms"] < 50.0
    assert sum(pass_res["probs"].values()) == pytest.approx(1.0, abs=0.01)
    assert sum(pass_res["regime_probs"].values()) == pytest.approx(1.0, abs=0.01)

    # 2) Extreme volatility + chop + wide spread + negative EV -> FAST_VETO
    veto_res = await judge.judge(
        symbol="USTECz",
        timeframe="M15",
        quote={"mid": 20000.0, "spread": 18.0},
        indicators={
            "ema_fast": 20001.0,
            "ema_slow": 20002.0,
            "ema_trend": 20000.0,
            "rsi": 49.0,
            "adx": 12.0,
            "chop": 69.0,
            "ker": 0.10,
            "atr": 45.0,
            "supertrend_dir": 0,
        },
        orderbook_imbalance=-0.05,
        forecast={"consensus": "EXTREME_VOL_SKIP", "bullish_pct": 51.0, "n_samples": 100, "vol_ratio": 2.1},
        signal={"direction": "NONE", "tp_first_count": 18, "sl_first_count": 62, "neither_count": 20, "p_tp_before_sl": 0.22, "net_ev_r": -0.45},
    )
    assert veto_res["source"] == "calibrated_local_fallback"
    assert veto_res["verdict"] == "FAST_VETO"
    assert veto_res["recommended_action"] == "WAIT"
    assert veto_res["confidence_kind"] == "veto"
    assert veto_res["signal_quality_pct"] < 40

    # 3) Middle ambiguity / tied top-2 probs (<6pt margin) -> WAIT + ESCALATE_S2
    v_esc, act_esc, _, _ = compute_cascade_verdict(
        probs={"long": 0.48, "short": 0.06, "wait": 0.46},
        noul=0.58,
        regime_probs={"clean_trend": 0.45, "mean_rev": 0.25, "chop_trap": 0.20, "tail_risk": 0.10},
        kronos_direction="LONG",
    )
    assert v_esc == "ESCALATE_S2"
    assert act_esc == "WAIT"

    # 4) Live API 500 error -> honest fallback with error populated
    async with httpx.AsyncClient(
        transport=httpx.MockTransport(lambda _r: httpx.Response(500, text="upstream down"))
    ) as bad_client:
        err_judge = JevSystemOneJudge(
            JevSettings(api_key="ts_key", base_url="https://api.typesafe.ai"),
            http_client=bad_client,
        )
        err_res = await err_judge.judge(symbol="BTCUSDz", timeframe="M15")
        assert err_res["source"] == "calibrated_local_fallback"
        assert err_res["error"] and "500" in err_res["error"]


def test_duckdb_migration_adds_jev_json_column(tmp_path: Path):
    db_file = tmp_path / "legacy_kronos.duckdb"
    # Simulate an existing pre-JEV DuckDB without jev_json column
    conn = duckdb.connect(str(db_file))
    conn.execute(
        """
        CREATE TABLE kronos_predictions (
            prediction_id VARCHAR PRIMARY KEY,
            ts TIMESTAMP,
            symbol VARCHAR,
            timeframe VARCHAR,
            input_bars INTEGER,
            pred_len INTEGER,
            n_samples INTEGER,
            last_close DOUBLE,
            consensus VARCHAR,
            bullish_pct DOUBLE,
            dispersion_pct DOUBLE,
            direction VARCHAR,
            entry_price DOUBLE,
            sl_price DOUBLE,
            tp_price DOUBLE,
            tp_first_count INTEGER,
            sl_first_count INTEGER,
            neither_count INTEGER,
            p_tp_before_sl DOUBLE,
            expected_r DOUBLE,
            quant_decision VARCHAR,
            gemini_decision VARCHAR,
            gemini_confidence DOUBLE,
            gemini_size_mult DOUBLE,
            gemini_source VARCHAR,
            gemini_model VARCHAR,
            payload_json VARCHAR
        )
        """
    )
    conn.close()

    store = DuckDBStore(db_path=db_file)
    try:
        store.upsert_kronos_prediction(
            {
                "prediction_id": "krn_migrated",
                "symbol": "XAUUSDz",
                "timeframe": "M15",
                "payload": {"ok": True},
                "jev": {"verdict": "FAST_PASS", "source": "calibrated_local_fallback"},
            }
        )
        latest = store.get_latest_kronos_prediction(symbol="XAUUSDz", timeframe="M15")
        assert latest is not None
        assert latest["jev"]["verdict"] == "FAST_PASS"
    finally:
        store.close()


def test_jev_dual_system_cascade_and_fastapi_routes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    for k in ("GEMINI_API_KEY", "GOOGLE_API_KEY", "TYPESAFE_API_KEY", "JEV_API_KEY", "TELEGRAM_BOT_TOKEN"):
        monkeypatch.delenv(k, raising=False)

    store = DuckDBStore(db_path=tmp_path / "jev_api.duckdb")
    bars = _make_bars(n=560)
    ind_df = pd.DataFrame(
        [
            {
                "close": 2790.0,
                "ema_fast": 2788.0,
                "ema_slow": 2784.0,
                "ema_trend": 2770.0,
                "rsi": 60.0,
                "adx": 28.0,
                "chop": 40.0,
                "ker": 0.50,
                "atr": 4.2,
                "supertrend_dir": 1,
            }
        ]
    )
    orch = SimpleNamespace(
        store=store,
        mt5=_StubMT5(bars),
        focus_symbol="XAUUSDz",
        quotes={"XAUUSDz": {"symbol": "XAUUSDz", "bid": 2789.8, "ask": 2790.2, "mid": 2790.0, "spread": 0.4, "digits": 2}},
        account_info={"equity": 10000.0, "balance": 10000.0, "margin_free": 9500.0},
        mt5_open_positions=[],
        indicators_df={"XAUUSDz": ind_df},
        mt5_chart_overlays={},
        feeds=SimpleNamespace(get_watch_river=lambda _s: [{"depth_imbalance": 0.28}]),
    )

    env_path = tmp_path / ".env"
    local_path = tmp_path / ".env.local"
    advisor = GeminiDecisionAdvisor(load_gemini_settings(env_path=env_path, local_path=local_path))
    gemini_calls: list[dict[str, Any]] = []
    orig_advise = advisor.advise

    async def _tracked_advise(**kwargs: Any) -> dict[str, Any]:
        gemini_calls.append(kwargs)
        return await orig_advise(**kwargs)

    advisor.advise = _tracked_advise  # type: ignore[method-assign]

    service = KronosService(
        orchestrator_ref=orch,
        runner=_StubKronosRunner(bullish=True),
        advisor=advisor,
        notifier=TelegramNotifier(load_telegram_settings(env_path=env_path, local_path=local_path)),
        jev=JevSystemOneJudge(load_jev_settings(env_path=env_path, local_path=local_path)),
        env_path=env_path,
        local_path=local_path,
    )
    app = FastAPI()
    app.include_router(create_kronos_router(service))

    try:
        with TestClient(app) as client:
            # 1) GET /api/kronos/status includes jev block
            st = client.get("/api/kronos/status").json()
            assert "jev" in st
            assert st["jev"]["configured"] is False
            assert st["jev"]["source_mode"] == "calibrated_local_fallback"
            assert st["jev"]["veto_skips_gemini"] is True

            # 2) POST /api/kronos/jev/judge standalone ultra-fast judgment
            r_j = client.post("/api/kronos/jev/judge", json={"symbol": "XAUUSDz", "timeframe": "M15"})
            assert r_j.status_code == 200
            jb = r_j.json()
            assert jb["ok"] is True
            assert jb["verdict"] in ("FAST_PASS", "ESCALATE_S2", "FAST_VETO")
            assert jb["source"] == "calibrated_local_fallback"
            assert jb["latency_ms"] < 50.0

            # 3) POST /api/kronos/jev/test honest unconfigured error
            r_jt = client.post("/api/kronos/jev/test")
            assert r_jt.status_code == 200
            assert r_jt.json()["ok"] is False
            assert r_jt.json()["configured"] is False

            # 4) POST /api/kronos/predict passes JEV System-1 into Gemini System-2 on FAST_PASS/ESCALATE_S2
            r_p = client.post(
                "/api/kronos/predict",
                json={"symbol": "XAUUSDz", "timeframe": "M15", "n_samples": 60, "pred_len": 24},
            )
            assert r_p.status_code == 200
            pb = r_p.json()
            assert pb["jev"] is not None
            assert pb["jev"]["short_circuited_s2"] is False
            assert len(gemini_calls) == 1
            assert gemini_calls[0]["jev_result"]["verdict"] == pb["jev"]["verdict"]

            # 5) FAST_VETO with veto_skips_gemini=True short-circuits Gemini System-2!
            async def _force_veto(**_kwargs: Any) -> dict[str, Any]:
                return {
                    "symbol": "XAUUSDz",
                    "timeframe": "M15",
                    "timestamp": "2026-12-20T11:15:00Z",
                    "verdict": "FAST_VETO",
                    "recommended_action": "WAIT",
                    "confidence": 82,
                    "signal_quality_pct": 24,
                    "probs": {"long": 0.10, "short": 0.12, "wait": 0.78},
                    "regime": "CHOP_TRAP",
                    "regime_probs": {"clean_trend": 0.10, "mean_rev": 0.15, "chop_trap": 0.65, "tail_risk": 0.10},
                    "latency_ms": 0.4,
                    "model_used": "local-calibrated-s1-v1",
                    "source": "calibrated_local_fallback",
                    "short_circuited_s2": False,
                    "summary_zh": "震荡陷阱否决。",
                    "summary_en": "Chop trap veto.",
                    "criteria_breakdown": [],
                    "error": None,
                }

            service.jev.judge = _force_veto  # type: ignore[method-assign]
            gemini_calls.clear()
            r_veto = client.post(
                "/api/kronos/predict",
                json={"symbol": "XAUUSDz", "timeframe": "M15", "n_samples": 60, "pred_len": 24},
            )
            assert r_veto.status_code == 200
            vb = r_veto.json()
            assert len(gemini_calls) == 0  # Gemini System-2 was NOT called!
            assert vb["jev"]["short_circuited_s2"] is True
            assert vb["gemini"]["decision"] == "SKIP"
            assert vb["gemini"]["size_multiplier"] == 0.0
            assert vb["gemini"]["confidence"] == 0
            assert vb["gemini"]["short_circuited"] is True
            assert vb["gemini"]["source"] == "jev_s1_short_circuit"
            assert vb["shadow_trade"] is None  # SKIP does not open shadow trade

            # 6) POST /api/kronos/config updates JEV settings cleanly (masked only)
            r_cfg = client.post(
                "/api/kronos/config",
                json={
                    "jev_api_key": "ts_config_secret_5544",
                    "jev_model": "jev-2026-09-15",
                    "jev_base_url": "https://api.typesafe.ai",
                    "jev_veto_skips_gemini": False,
                },
            )
            assert r_cfg.status_code == 200
            cb = r_cfg.json()
            assert cb["jev"]["configured"] is True
            assert cb["jev"]["key_masked"] == "****5544"
            assert cb["jev"]["veto_skips_gemini"] is False
            assert "ts_config_secret" not in r_cfg.text

            # 7) GET /api/kronos/latest returns jev block
            r_lat = client.get("/api/kronos/latest?symbol=XAUUSDz&timeframe=M15")
            assert r_lat.status_code == 200
            assert r_lat.json()["jev"]["verdict"] == "FAST_VETO"
    finally:
        store.close()
