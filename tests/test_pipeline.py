from __future__ import annotations

import json
import math
import time
import tomllib
from pathlib import Path

import pandas as pd
import pytest
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from tradebot.analytics.quantstats_reporter import generate_quantstats_report
from tradebot.backtest.vectorbt_engine import run_vectorbt_grid_backtest
from tradebot.config import CODEX_TOML_PATH, MCP_JSON_PATH, PROJECT_ROOT, load_config, short_symbol_label
from tradebot.feeds.realtime_stream import CRYPTOFEED_AVAILABLE, RealtimeFeedHub
from tradebot.indicators.talib_engine import (
    bars_to_dataframe,
    compute_entanglement_map,
    compute_talib_indicators,
)
from tradebot.mcp.mt5_client import MT5MCPClient
from tradebot.portfolio.skfolio_optimizer import optimize_portfolio_skfolio
from tradebot.risk.guard import DeterministicRiskGuard
from tradebot.storage.duckdb_store import DuckDBStore
from tradebot.strategies.grok_swarm_strategy import (
    GrokSwarmStrategy,
    MonteCarloExitSimulator,
    SwarmCoordinator,
)


def test_mcp_config_files_exist_and_valid():
    assert MCP_JSON_PATH.exists(), ".mcp.json missing"
    assert CODEX_TOML_PATH.exists(), ".codex/config.toml missing"

    mcp_json = json.loads(MCP_JSON_PATH.read_text(encoding="utf-8"))
    assert mcp_json["mcpServers"]["terminal"]["url"] == "http://127.0.0.1:22346/mcp"
    assert mcp_json["mcpServers"]["metaeditor"]["url"] == "http://127.0.0.1:22345/mcp"
    assert "Bearer " in mcp_json["mcpServers"]["terminal"]["headers"]["Authorization"]

    codex_toml = tomllib.loads(CODEX_TOML_PATH.read_text(encoding="utf-8"))
    assert codex_toml["mcp_servers"]["terminal"]["url"] == "http://127.0.0.1:22346/mcp"
    assert codex_toml["mcp_servers"]["metaeditor"]["enabled"] is True

    lwc_path = PROJECT_ROOT / "tradebot" / "web" / "vendor" / "lightweight-charts.js"
    assert lwc_path.exists() and lwc_path.stat().st_size > 100_000


def test_deterministic_risk_guard_vetoes_and_multi_asset_lots():
    guard = DeterministicRiskGuard()
    base_sig = {
        "symbol": "USTECz",
        "asset": "USTEC",
        "side": "buy",
        "score": 68.0,
        "edge_cents": 3.5,
        "spread_cents": 1.2,
        "model_prob": 0.58,
        "ask": 26640.0,
        "bid": 26639.0,
        "price": 26639.5,
        "atr": 45.0,
        "depth_usd": 0.0,
        "skfolio_weight": 0.25,
    }
    ustec_spec = {"digits": 2, "volume_min": 0.05, "volume_step": 0.01, "volume_max": 200.0, "contract_size": 1.0}

    # Gate 1: Backtest not passed yet
    d = guard.evaluate(base_sig, 10000.0, 9000.0, 0.0, [], symbol_spec=ustec_spec, usd_unit_value=1.0)
    assert not d.approved and d.veto_code == "BACKTEST_GATE"

    guard.backtest_passed = True

    # Gate 2: Kill switch
    guard.kill_switch = True
    d = guard.evaluate(base_sig, 10000.0, 9000.0, 0.0, [], symbol_spec=ustec_spec, usd_unit_value=1.0)
    assert not d.approved and d.veto_code == "KILL_SWITCH"
    guard.kill_switch = False

    # Gate 3: Daily drawdown cap 3%
    d = guard.evaluate(base_sig, 10000.0, 9000.0, 3.2, [], symbol_spec=ustec_spec, usd_unit_value=1.0)
    assert not d.approved and d.veto_code == "DAILY_DD_CAP"

    # Gate 4: Score < 60
    d = guard.evaluate({**base_sig, "score": 58.0}, 10000.0, 9000.0, 0.0, [], symbol_spec=ustec_spec, usd_unit_value=1.0)
    assert not d.approved and d.veto_code == "SCORE_LOW"

    # Gate 5: Edge < 2.5c
    d = guard.evaluate({**base_sig, "edge_cents": 1.9}, 10000.0, 9000.0, 0.0, [], symbol_spec=ustec_spec, usd_unit_value=1.0)
    assert not d.approved and d.veto_code == "EDGE_LOW"

    # Gate 6: Spread >= 3.0c
    d = guard.evaluate({**base_sig, "spread_cents": 3.4}, 10000.0, 9000.0, 0.0, [], symbol_spec=ustec_spec, usd_unit_value=1.0)
    assert not d.approved and d.veto_code == "SPREAD_CAP"

    # Valid signal -> approved with broker vol_min respected
    d = guard.evaluate(base_sig, 10000.0, 9000.0, 0.0, [], symbol_spec=ustec_spec, estimated_margin_per_min_lot=5.0, usd_unit_value=1.0)
    assert d.approved
    assert 0.05 <= d.volume_lots <= 0.25
    assert d.sl_price < base_sig["ask"] < d.tp_price

    # Gate 7: Cooldown 90s
    now = time.time()
    guard.record_entry("USTECz", ts=now)
    d = guard.evaluate(base_sig, 10000.0, 9000.0, 0.0, [], symbol_spec=ustec_spec, now=now + 20)
    assert not d.approved and d.veto_code == "COOLDOWN"

    # Gate 8: Min lot risk > 4% equity veto
    d = guard.evaluate({**base_sig, "symbol": "XAUUSDz", "atr": 100.0}, 200.0, 200.0, 0.0, [], symbol_spec={"digits": 2, "volume_min": 0.1, "volume_step": 0.01, "volume_max": 100.0}, usd_unit_value=100.0, now=now + 120)
    assert not d.approved and d.veto_code == "MIN_LOT_RISK_HIGH"

    # Gate 9: Sub-cost micro-noise veto (TP bps < 3x round-trip cost bps)
    d = guard.evaluate({**base_sig, "atr": 1.0, "price": 26640.0, "ask": 26640.0, "bid": 26639.0, "spread_bps": 1.0}, 10000.0, 9000.0, 0.0, [], symbol_spec=ustec_spec, usd_unit_value=1.0, now=now + 120)
    assert not d.approved and d.veto_code == "COST_RATIO_LOW"

    # Gate 10: News/Volatility Shield veto
    d = guard.evaluate(base_sig, 10000.0, 9000.0, 0.0, [], symbol_spec=ustec_spec, usd_unit_value=1.0, news_shield_blocked=True, news_shield_reason="CPI shock", now=now + 120)
    assert not d.approved and d.veto_code == "NEWS_SHIELD"


def test_small_account_compounding_and_shield():
    from tradebot.risk.compounding import SmallAccountCompounder

    comp = SmallAccountCompounder("SNIPER")
    t1 = comp.compute_compounding_telemetry(664.87, drawdown_pct=0.4, win_rate_pct=68.0, profit_factor=1.8)
    assert t1["next_milestone_usd"] == 1000.0
    assert t1["gear"] == "COMPOUND"
    assert t1["projected_30t_usd"] > 664.87
    assert len(t1["projection"]["baseline"]) == 31

    # Drawdown defense downshift at >= 1.8%
    t2 = comp.compute_compounding_telemetry(664.87, drawdown_pct=2.1, win_rate_pct=68.0, profit_factor=1.8)
    assert t2["gear"] == "DEFENSE"
    assert t2["effective_risk_pct"] < t1["effective_risk_pct"]

    # News/Volatility shock shield
    sh = comp.evaluate_news_volatility_shield(atr_ratio=3.2, spread_bps=1.0)
    assert sh["blocked"] is True and sh["severity"] == "SHOCK"


def test_symbol_tuning_profiles():
    from tradebot.strategies.symbol_profiles import get_symbol_profile, list_symbol_profiles

    profiles = list_symbol_profiles()
    syms = {p["symbol"] for p in profiles}
    assert syms == {"XAUUSDz", "USTECz", "BTCUSDz"}

    xau = get_symbol_profile("XAUUSDz")
    ustec = get_symbol_profile("USTECz")
    btc = get_symbol_profile("BTCUSDz")
    assert xau is not None and ustec is not None and btc is not None

    # Verify per-symbol Walk-Forward calibration values
    assert xau.kalman_q == 5e-5 and xau.be_trigger_r == 0.85 and xau.sl_atr_mult == 1.50
    assert ustec.supertrend_mult == 3.2 and ustec.m5_params["z_thresh"] == 1.85
    assert btc.primary_alpha_m5 == "SuperTrend_KAMA_Pullback" and btc.killzone_exempt is True
    assert btc.active_alpha_for_period("M1") == "Kalman_RSI2_MeanRev"
    assert btc.active_alpha_for_period("M5") == "SuperTrend_KAMA_Pullback"

    # Verify DeterministicRiskGuard honors per-symbol SL/TP & cooldown overrides
    guard = DeterministicRiskGuard()
    guard.backtest_passed = True
    sig = {
        "symbol": "XAUUSDz",
        "side": "buy",
        "score": 68.0,
        "edge_cents": 3.5,
        "spread_cents": 0.3,
        "spread_bps": 0.2,
        "model_prob": 0.62,
        "price": 3760.0,
        "ask": 3760.2,
        "bid": 3760.0,
        "atr": 5.4,
        "depth_usd": 50000.0,
        "skfolio_weight": 0.25,
    }
    d = guard.evaluate(
        sig,
        equity_usd=1000.0,
        margin_free_usd=800.0,
        daily_drawdown_pct=0.0,
        open_positions=[],
        symbol_spec={"digits": 3, "volume_min": 0.01, "volume_step": 0.01, "volume_max": 100.0},
        usd_unit_value=100.0,
        sl_atr_mult_override=xau.sl_atr_mult,
        tp_atr_mult_override=xau.tp_atr_mult,
        cooldown_override=xau.cooldown_seconds,
    )
    assert d.approved
    assert abs((sig["ask"] - d.sl_price) - (5.4 * 1.50)) < 0.05
    assert abs((d.tp_price - sig["ask"]) - (5.4 * 2.40)) < 0.05


def test_ai_analyst_and_position_advisor():
    import numpy as np
    import pandas as pd
    from tradebot.analytics.ai_analyst import analyze_open_positions, build_ai_market_report

    idx = pd.date_range("2026-12-01", periods=120, freq="5min", tz="UTC")
    base = 26500.0 + np.cumsum(np.sin(np.linspace(0, 12, 120)) * 8.0 + 1.5)
    df = pd.DataFrame(
        {
            "open": base - 3.0,
            "high": base + 12.0,
            "low": base - 10.0,
            "close": base,
            "volume": np.linspace(100, 300, 120),
        },
        index=idx,
    )
    rep = build_ai_market_report(
        symbol="USTECz",
        df_short=df,
        df_medium=df,
        digits=2,
        equity_usd=780.0,
        risk_pct=0.015,
        unit_usd=1.0,
        symbol_spec={"volume_min": 0.05, "volume_step": 0.01},
    )
    comp = rep["composite"]
    assert abs((comp["bull_prob"] + comp["bear_prob"] + comp["neutral_prob"]) - 100.0) < 0.5
    assert rep["plans"]["short_term"]["sl_price"] > 0
    assert rep["plans"]["medium_term"]["tp2_price"] > 0
    assert len(rep["short_term"]["indicators"]) == 7

    # Audit an open MT5 position with NO stop loss & oversized 1.0 lot
    adv = analyze_open_positions(
        open_positions=[
            {
                "ticket": 1569185708,
                "symbol": "USTECz",
                "side": "buy",
                "volume": 1.0,
                "entry_price": float(base[-1]) + 15.0,
                "current_price": float(base[-1]),
                "sl_price": 0.0,
                "tp_price": 0.0,
                "unrealized_pnl_usd": -15.0,
            }
        ],
        equity_usd=780.0,
        tf_eval_by_sym={"USTECz": {"short_term": rep["short_term"], "medium_term": rep["medium_term"]}},
        unit_usd_by_sym={"USTECz": 1.0},
        digits_by_sym={"USTECz": 2},
    )
    assert adv["count"] == 1 and adv["no_sl_count"] == 1
    assert adv["status"] == "HIGH_RISK"
    assert adv["positions"][0]["suggested_sl"] < float(base[-1])
    assert adv["positions"][0]["risk_grade"] in ("DANGER", "CRITICAL")


def test_duckdb_store_roundtrip(tmp_path: Path):
    store = DuckDBStore(db_path=tmp_path / "test_tradebot.duckdb")
    store.insert_swarm_signals(
        [
            {
                "cycle_id": 1,
                "symbol": "USTECz",
                "direction": "UP",
                "contract_label": "USTEC-UP-M5",
                "composite_score": 66.5,
                "edge_cents": 3.2,
                "action": "ENTRY",
            }
        ]
    )
    store.upsert_trade(
        {
            "trade_id": "mt5_live_test_1",
            "mode": "live",
            "symbol": "USTECz",
            "side": "buy",
            "contract_label": "USTEC-UP-M5",
            "volume": 0.05,
            "entry_price": 26640.0,
            "sl_price": 26580.0,
            "tp_price": 26730.0,
            "pnl_usd": 4.25,
            "status": "closed",
        }
    )
    store.add_agent_log("TRADE", "USTEC UP", "test log line")

    assert len(store.get_last_90_scores()) == 1
    assert len(store.get_recent_outcomes()) == 1
    assert len(store.get_agent_logs()) == 1
    counts = store.get_table_counts()
    assert counts["swarm_signals"] == 1
    assert counts["orders_and_trades"] == 1
    store.close()


@pytest.mark.asyncio
async def test_live_mt5_open_charts_and_pure_mt5_10_module_pipeline(tmp_path: Path):
    cfg = load_config()
    mt5 = MT5MCPClient(cfg.mcp_servers["terminal"], cfg.mcp_servers.get("metaeditor"))
    try:
        # 1. Live MT5 MCP handshake + Open Charts discovery (read-only)
        ws_info = await mt5.connect()
        assert mt5.connected and "workspace" in ws_info

        acct_wrap = await mt5.get_account_and_terminal()
        assert acct_wrap["account"]["server"] == "Exness-MT5Real5"

        open_charts = await mt5.list_open_charts()
        assert len(open_charts) >= 1, "Expected at least 1 open MT5 chart"
        open_syms = [c["symbol"] for c in open_charts]
        assert "USTECz" in open_syms and "BTCUSDz" in open_syms and "XAUUSDz" in open_syms

        # Read attached MT5 custom indicators (SuperTrend + 筹码峰) with finite filtering
        custom_ind = await mt5.get_chart_custom_indicators("USTECz")
        for k, v in custom_ind.items():
            if v is not None:
                assert math.isfinite(v) and abs(v) < 1e15, f"{k} was non-finite: {v}"

        quotes = await mt5.get_quotes()
        assert "USTECz" in quotes and "XAUUSDz" in quotes and "USDJPYz" in quotes

        # Verify broker USD unit value calibration for cross-currency & metal symbols
        xau_unit = await mt5.get_usd_unit_value("XAUUSDz", quotes["XAUUSDz"]["mid"])
        jpy_unit = await mt5.get_usd_unit_value("USDJPYz", quotes["USDJPYz"]["mid"])
        assert xau_unit > 50.0 and math.isfinite(xau_unit)
        assert jpy_unit > 100.0 and math.isfinite(jpy_unit)

        # 2. Fetch real MT5 candles for a 4-symbol subset of the user's open charts
        selected = ["USTECz", "BTCUSDz", "XAUUSDz", "EURUSDz"]
        periods = {s: mt5.open_chart_by_symbol[s]["period"] for s in selected}
        candles_by_sym: dict[str, pd.DataFrame] = {}
        ind_by_sym: dict[str, pd.DataFrame] = {}
        ticks_by_sym = {}

        for sym in selected:
            bars = await mt5.get_candles(sym, period=periods[sym], limit=240)
            assert len(bars) >= 80
            df = bars_to_dataframe(bars)
            candles_by_sym[sym] = df
            ind = compute_talib_indicators(df)
            assert not pd.isna(ind["rsi"].iloc[-1])
            ind_by_sym[sym] = ind
        ticks_by_sym["USTECz"] = await mt5.get_recent_ticks("USTECz", lookback_seconds=120, limit=80)

        ent = compute_entanglement_map({short_symbol_label(k): v for k, v in candles_by_sym.items()})
        assert len(ent["nodes"]) == 4

        # 3. Multi-Alpha High-Win-Rate Evolution on M5 AND Sub-Minute S5/S15/S30 MT5 Tick Bars
        vbt_res = run_vectorbt_grid_backtest("USTEC", "USTECz", candles_by_sym["USTECz"], period=periods["USTECz"])
        assert len(vbt_res.leaderboard) == 6
        assert math.isfinite(vbt_res.win_rate_pct) and math.isfinite(vbt_res.oos_win_rate_pct)

        for sub_per in ("S5", "S15", "S30"):
            t_bars = await mt5.get_candles("USTECz", period=sub_per, limit=260)
            assert len(t_bars) >= 60, f"Expected >= 60 {sub_per} tick bars"
            ts_list = [b["ts"] for b in t_bars]
            assert ts_list == sorted(set(ts_list)), f"{sub_per} timestamps must be strictly ascending"
            assert "ofi" in t_bars[-1] and "cvd" in t_bars[-1] and "vwap" in t_bars[-1]
            t_df = compute_talib_indicators(bars_to_dataframe(t_bars), period=sub_per)
            for col in ("kalman", "kalman_z", "rsi_2", "kama", "ker", "chop", "supertrend", "regime"):
                assert col in t_df.columns
            if sub_per == "S30":
                s30_res = run_vectorbt_grid_backtest("USTEC", "USTECz", t_df, period="S30")
                assert len(s30_res.leaderboard) == 6 and s30_res.combos_tested >= 10

        # 4. skfolio portfolio optimization across dynamic open MT5 symbols
        sk_res = optimize_portfolio_skfolio(candles_by_sym)
        assert abs(sum(sk_res["weights"].values()) - 1.0) < 1e-2

        # Single-symbol skfolio edge case
        sk_one = optimize_portfolio_skfolio({"XAUUSDz": candles_by_sym["XAUUSDz"]})
        assert sk_one["weights"] == {"XAUUSDz": 1.0}

        # 5. QuantStats HTML tearsheet
        qs_out = tmp_path / "qs_test.html"
        qs_res = generate_quantstats_report(
            vbt_res.returns_series,
            candles_by_sym["USTECz"]["close"].pct_change().fillna(0.0),
            output_path=qs_out,
        )
        assert qs_res["html_ready"] is True and qs_out.exists()

        # 6. Freqtrade IStrategy + 100% MT5-native 6-agent Swarm + Monte Carlo
        strat = GrokSwarmStrategy()
        ft_df = strat.populate_indicators(candles_by_sym["USTECz"], {"pair": "USTECz"})
        ft_df = strat.populate_entry_trend(ft_df, {"pair": "USTECz"})
        ft_df = strat.populate_exit_trend(ft_df, {"pair": "USTECz"})
        assert "enter_long" in ft_df and "exit_long" in ft_df

        mc = MonteCarloExitSimulator().simulate(
            quotes["USTECz"]["mid"], float(ind_by_sym["USTECz"]["atr"].iloc[-1]), 0.56
        )
        assert len(mc["paths_up"]) + len(mc["paths_dn"]) > 0

        # 7. Pure MT5 RealtimeFeedHub (mt5_only=True -> zero external calls)
        hub = RealtimeFeedHub(mt5_only=True)
        assert CRYPTOFEED_AVAILABLE is True
        bucket = hub.record_river_bucket(quotes["USTECz"], ticks_by_sym["USTECz"])
        assert bucket["symbol"] == "USTECz" and len(bucket["layers"]) == 5

        swarm = SwarmCoordinator()
        sw_out = swarm.evaluate(
            cycle_id=1,
            active_symbols=selected,
            focus_symbol="USTECz",
            symbol_periods=periods,
            indicators_by_symbol=ind_by_sym,
            quotes_by_symbol=quotes,
            ticks_by_symbol=ticks_by_sym,
            mt5_chart_overlays={"USTECz": custom_ind},
            backtest_params={"USTECz": vbt_res.best_params},
            skfolio_weights=sk_res["weights"],
        )
        assert len(sw_out["score_ladder"]) == 8
        assert sw_out["focus_symbol"] == "USTECz"
        assert set(sw_out["microfish"]["agents"].keys()) == {"TAPE", "FLOW", "BOOK", "MM", "ARB", "MACRO"}

        # 8. APScheduler smoke check
        sched = AsyncIOScheduler(timezone="UTC")
        sched.add_job(lambda: None, "interval", seconds=5, id="smoke_job")
        assert len(sched.get_jobs()) == 1
    finally:
        await mt5.close()
