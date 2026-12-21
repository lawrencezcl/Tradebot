from __future__ import annotations

import asyncio
import logging
import math
import time
from datetime import datetime, timezone
from typing import Any

import numpy as np
import pandas as pd
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from tradebot.analytics.ai_analyst import analyze_open_positions, build_ai_market_report
from tradebot.analytics.quantstats_reporter import generate_quantstats_report
from tradebot.backtest.vectorbt_engine import (
    ALPHA_FAMILIES,
    SymbolBacktestResult,
    run_vectorbt_grid_backtest,
)
from tradebot.config import (
    DEFAULT_FALLBACK_SYMBOLS,
    MACRO_REFERENCE_SYMBOLS,
    REPORTS_DIR,
    VALID_PERIODS,
    AppConfig,
    is_subminute_period,
    load_config,
    period_seconds,
    period_to_lookback_hours,
    short_symbol_label,
)
from tradebot.execution.executor import OrderExecutor
from tradebot.feeds.realtime_stream import RealtimeFeedHub
from tradebot.indicators.ict_smc import compute_ict_smc
from tradebot.indicators.talib_engine import (
    bars_to_dataframe,
    compute_entanglement_map,
    compute_talib_indicators,
)
from tradebot.mcp.mt5_client import MT5MCPClient
from tradebot.portfolio.skfolio_optimizer import optimize_portfolio_skfolio
from tradebot.risk.compounding import PROFILES, SmallAccountCompounder
from tradebot.risk.guard import DeterministicRiskGuard
from tradebot.storage.duckdb_store import DuckDBStore
from tradebot.strategies.grok_swarm_strategy import SwarmCoordinator
from tradebot.strategies.symbol_profiles import (
    SYMBOL_TUNING_PROFILES,
    get_symbol_profile,
    list_symbol_profiles,
)

logger = logging.getLogger(__name__)


class TradingOrchestrator:
    """Module 02 (APScheduler): Evolved closed-loop coordinator supporting 5s/15s/30s
    tick-level precision, 6-family high-win-rate Alpha Lab evolution, and 100% MT5 MCP data.
    """

    def __init__(self, config: AppConfig | None = None) -> None:
        self.config = config or load_config()
        self.store = DuckDBStore()
        self.mt5 = MT5MCPClient(
            terminal_cfg=self.config.mcp_servers["terminal"],
            metaeditor_cfg=self.config.mcp_servers.get("metaeditor"),
        )
        self.feeds = RealtimeFeedHub(mt5_only=self.config.mt5_only_market_data)
        self.guard = DeterministicRiskGuard(self.config.risk)
        self.compounder = SmallAccountCompounder(initial_profile="SNIPER")
        self.executor = OrderExecutor(
            mt5=self.mt5,
            store=self.store,
            guard=self.guard,
            limits=self.config.risk,
        )
        self.swarm = SwarmCoordinator()
        self.scheduler = AsyncIOScheduler(timezone="UTC")

        self.active_symbols: list[str] = list(DEFAULT_FALLBACK_SYMBOLS)
        self.symbol_periods: dict[str, str] = {s: "M5" for s in self.active_symbols}
        self.focus_symbol: str = self.active_symbols[0]
        self.focus_period_override: str | None = None  # "S5", "S15", "S30", "M1", "M5", "H1", or None (AUTO)
        self.alpha_pin: str = "AUTO"  # "AUTO" (champion) or explicit alpha family name

        self.started_at: float = time.time()
        self.scan_count: int = 0
        self._fast_tick_counter: int = 0
        self.account_info: dict[str, Any] = {}
        self.terminal_info: dict[str, Any] = {}
        self.mt5_open_positions: list[dict[str, Any]] = []
        self.quotes: dict[str, dict[str, Any]] = {}
        self.candles_df: dict[str, pd.DataFrame] = {}
        self._candles_period: dict[str, str] = {}
        self.m1_candles_df: dict[str, pd.DataFrame] = {}
        self.indicators_df: dict[str, pd.DataFrame] = {}
        self.macro_df: dict[str, pd.DataFrame] = {}
        self.ticks_cache: dict[str, list[dict[str, Any]]] = {}
        self.mt5_chart_overlays: dict[str, dict[str, float | None]] = {}
        self.ict_summaries: dict[str, dict[str, Any]] = {}
        self._ai_cache: dict[str, tuple[float, dict[str, Any]]] = {}

        self.backtest_results: dict[str, SymbolBacktestResult] = {}
        self.backtest_params: dict[str, dict[str, Any]] = {}
        self.backtest_meta: dict[str, dict[str, Any]] = {}
        self.skfolio_result: dict[str, Any] = {
            "method": "pending",
            "weights": {},
            "expected_sharpe": 0.0,
            "expected_vol_pct": 0.0,
        }
        self.quantstats_metrics: dict[str, Any] = {
            "sharpe": 0.0,
            "sortino": 0.0,
            "max_drawdown_pct": 0.0,
            "win_rate_pct": 50.0,
            "volatility_pct": 0.0,
            "calmar": 0.0,
            "profit_factor": 1.0,
            "cumulative_return_pct": 0.0,
            "report_path": str(REPORTS_DIR / "quantstats_report.html"),
            "html_ready": False,
        }
        self.entanglement_map: dict[str, Any] = {"nodes": [], "edges": [], "histogram": [], "avg_corr": 0.0}
        self.swarm_state: dict[str, Any] = {
            "score_ladder": [],
            "top_signal": None,
            "focus_symbol": self.focus_symbol,
            "microfish": {"agents": {}, "density_histogram": [], "wave_series": []},
            "edge_oscillator": {"current": {}, "history": []},
            "monte_carlo": {},
        }
        self._ws_clients: set[asyncio.Queue[dict[str, Any]]] = set()
        self.kronos_live_meta: dict[str, Any] = {}
        self._running = False
        self._backtest_lock = asyncio.Lock()

    def register_ws_queue(self) -> asyncio.Queue[dict[str, Any]]:
        q: asyncio.Queue[dict[str, Any]] = asyncio.Queue(maxsize=4)
        self._ws_clients.add(q)
        return q

    def unregister_ws_queue(self, q: asyncio.Queue[dict[str, Any]]) -> None:
        self._ws_clients.discard(q)

    def _broadcast_state(self) -> None:
        if not self._ws_clients:
            return
        payload = self.get_dashboard_state()
        self.broadcast_ws_payload(payload)

    def broadcast_ws_payload(self, payload: dict[str, Any]) -> None:
        if not self._ws_clients:
            return
        for q in list(self._ws_clients):
            if q.full():
                try:
                    q.get_nowait()
                except asyncio.QueueEmpty:
                    pass
            try:
                q.put_nowait(payload)
            except asyncio.QueueFull:
                pass

    def _effective_period(self, symbol: str) -> str:
        if symbol == self.focus_symbol and self.focus_period_override:
            return self.focus_period_override
        return self.symbol_periods.get(symbol, "M5")

    async def start(self) -> None:
        if self._running:
            return
        self._running = True
        purged = self.store.purge_paper_trades()
        self.store.add_agent_log(
            "MCP",
            "SYSTEM",
            f"Initializing GROK // TRADING SYSTEM (100% MT5 Live Terminal · purged {purged} legacy paper rows)...",
            level="info",
        )

        try:
            await self.mt5.connect()
            open_charts = await self.mt5.list_open_charts()
            await self.mt5.get_catalog_symbols()
            self.quotes = await self.mt5.get_quotes()

            if open_charts:
                seen: list[str] = []
                periods: dict[str, str] = {}
                for ch in open_charts:
                    sym = ch["symbol"]
                    if sym not in seen:
                        seen.append(sym)
                        periods[sym] = ch.get("period", "M5")
                self.active_symbols = seen
                self.symbol_periods = periods
                self.focus_symbol = self.active_symbols[0]
            else:
                self.active_symbols = list(DEFAULT_FALLBACK_SYMBOLS)
                self.symbol_periods = {s: "M5" for s in self.active_symbols}
                self.focus_symbol = self.active_symbols[0]

            for sym in self.active_symbols:
                if sym not in self.quotes:
                    await self.mt5.ensure_symbol_visible(sym)
            self.quotes = await self.mt5.get_quotes()
            for sym in self.active_symbols:
                mid = float(self.quotes.get(sym, {}).get("mid") or 0.0)
                if mid > 0:
                    await self.mt5.get_usd_unit_value(sym, mid)

            await self.job_mt5_account_sync()
            hist = await self.mt5.get_history_positions(days=365, limit=80)
            seeded = self.store.seed_mt5_history_positions(hist)
            self.store.add_agent_log(
                "MCP",
                "MT5",
                f"Connected {self.account_info.get('server', 'MT5')} · loaded {len(self.active_symbols)} open charts · seeded {seeded} deals",
                level="info",
            )
        except Exception as exc:
            logger.error("Initial MT5 MCP connect error: %s", exc)
            self.store.add_agent_log("VETO", "MT5", f"MT5 connect error: {exc}", level="error")

        await self.run_backtest_and_portfolio()
        await self.job_fast_ticks()

        fq = self.quotes.get(self.focus_symbol, {})
        fticks = self.ticks_cache.get(self.focus_symbol, [])
        if len(self.feeds.get_watch_river(self.focus_symbol)) < 20 and fq:
            for i in range(20):
                sub = fticks[: max(2, int(len(fticks) * (i + 1) / 20))] if fticks else []
                self.feeds.record_river_bucket(fq, sub)

        await self.job_swarm_scan()

        self.scheduler.add_job(
            self.job_fast_ticks,
            "interval",
            seconds=1.0,
            id="fast_ticks",
            max_instances=1,
            coalesce=True,
        )
        self.scheduler.add_job(
            self.job_swarm_scan,
            "interval",
            seconds=5.0,
            id="swarm_scan",
            max_instances=1,
            coalesce=True,
        )
        self.scheduler.add_job(
            self.job_mt5_account_sync,
            "interval",
            seconds=15.0,
            id="mt5_account_sync",
            max_instances=1,
            coalesce=True,
        )
        self.scheduler.add_job(
            self.run_backtest_and_portfolio,
            "interval",
            seconds=300.0,
            id="backtest_portfolio",
            max_instances=1,
            coalesce=True,
        )
        self.scheduler.start()
        self.store.add_agent_log(
            "SCAN",
            "APSCHED",
            f"APScheduler active ({len(self.active_symbols)} MT5 pairs · S5/S15/S30 tick precision ready)",
            level="info",
        )

    async def stop(self) -> None:
        self._running = False
        if self.scheduler.running:
            self.scheduler.shutdown(wait=False)
        await self.feeds.stop_ws_stream()
        await self.mt5.close()
        self.store.close()

    async def set_precision(self, precision: str) -> dict[str, Any]:
        """Switch live chart & focus-symbol tick precision (S5, S15, S30, M1, M5, H1, AUTO)."""
        pu = precision.upper().strip()
        if pu == "AUTO":
            self.focus_period_override = None
        elif pu in VALID_PERIODS:
            self.focus_period_override = pu
        else:
            return {"ok": False, "error": f"Unsupported precision: {precision}"}

        eff = self._effective_period(self.focus_symbol)
        # Immediately rebuild focus symbol bars + evolve champion alpha on this precision
        explore = await self.explore_symbol_alphas(self.focus_symbol, eff)
        await self.job_swarm_scan()
        self.store.add_agent_log(
            "VBT",
            f"{short_symbol_label(self.focus_symbol)} {eff}",
            f"Precision -> {eff} · Champion {explore.get('champion_alpha')} (WR {explore.get('win_rate_pct')}% · OOS {explore.get('oos_win_rate_pct')}% · PF {explore.get('profit_factor')})",
            level="info",
        )
        self._broadcast_state()
        return {
            "ok": True,
            "focus_symbol": self.focus_symbol,
            "focus_period": eff,
            "period_override": self.focus_period_override or "AUTO",
            "is_subminute": is_subminute_period(eff),
            "alpha_exploration": explore,
        }

    async def explore_symbol_alphas(self, symbol: str, period: str | None = None) -> dict[str, Any]:
        """Run full 6-alpha Walk-Forward High-Win-Rate exploration on real MT5 ticks/bars."""
        sym = symbol.strip()
        per = (period or self._effective_period(sym)).upper()
        if per not in VALID_PERIODS:
            per = "M5"

        bars = await self.mt5.get_candles(sym, period=per, limit=650 if is_subminute_period(per) else 850)
        df = bars_to_dataframe(bars)
        res = await asyncio.to_thread(
            run_vectorbt_grid_backtest, short_symbol_label(sym), sym, df, per
        )
        if not df.empty:
            self.candles_df[sym] = df
            self._candles_period[sym] = per
            self.indicators_df[sym] = compute_talib_indicators(
                df,
                fast_ema=int(res.best_params.get("fast_ema", 9)),
                slow_ema=int(res.best_params.get("slow_ema", 21)),
                period=per,
                symbol=sym,
            )
        self.backtest_results[sym] = res
        self.backtest_params[sym] = res.best_params
        self.backtest_meta[sym] = {
            "alpha_name": res.alpha_name,
            "period": per,
            "win_rate_pct": res.win_rate_pct,
            "oos_win_rate_pct": res.oos_win_rate_pct,
            "profit_factor": res.profit_factor,
            "sharpe": res.sharpe,
            "max_dd_pct": res.max_dd_pct,
            "total_return_pct": res.total_return_pct,
            "trade_count": res.trade_count,
            "leaderboard": res.leaderboard,
        }
        return {
            "ok": True,
            "symbol": sym,
            "period": per,
            "is_subminute": is_subminute_period(per),
            "bars_analyzed": len(df),
            "combos_tested": res.combos_tested,
            "champion_alpha": res.alpha_name,
            "pinned_alpha": self.alpha_pin,
            "win_rate_pct": res.win_rate_pct,
            "oos_win_rate_pct": res.oos_win_rate_pct,
            "profit_factor": res.profit_factor,
            "sharpe": res.sharpe,
            "max_dd_pct": res.max_dd_pct,
            "return_pct": res.total_return_pct,
            "trade_count": res.trade_count,
            "leaderboard": res.leaderboard,
        }

    def set_alpha_pin(self, alpha_name: str) -> dict[str, Any]:
        name = alpha_name.strip()
        if name != "AUTO" and name not in ALPHA_FAMILIES:
            return {"ok": False, "error": f"Unknown alpha family: {name}"}
        self.alpha_pin = name
        self.store.add_agent_log(
            "VBT",
            "ALPHA-LAB",
            f"Active strategy selector set to: {name}",
            level="info",
        )
        self._broadcast_state()
        return {"ok": True, "alpha_pin": self.alpha_pin}

    async def sync_from_open_charts(self, period_filter: str = "ALL") -> dict[str, Any]:
        charts = await self.mt5.list_open_charts()
        pf = period_filter.upper().strip()
        selected: list[str] = []
        periods: dict[str, str] = {}
        for ch in charts:
            sym = ch["symbol"]
            per = ch.get("period", "M5").upper()
            if pf != "ALL" and per != pf:
                continue
            if sym not in selected:
                selected.append(sym)
                periods[sym] = per
        if not selected and charts:
            selected = [ch["symbol"] for ch in charts]
            periods = {ch["symbol"]: ch.get("period", "M5") for ch in charts}
        if not selected:
            return {"ok": False, "error": "No matching open charts found in MT5"}

        self.active_symbols = selected
        self.symbol_periods.update(periods)
        if self.focus_symbol not in self.active_symbols:
            self.focus_symbol = self.active_symbols[0]
        self.focus_period_override = None

        await self.run_backtest_and_portfolio()
        await self.job_swarm_scan()
        self.store.add_agent_log(
            "MCP",
            "SYNC",
            f"Synced {len(self.active_symbols)} MT5 open charts (filter={pf})",
            level="info",
        )
        self._broadcast_state()
        return {
            "ok": True,
            "active_symbols": self.active_symbols,
            "focus_symbol": self.focus_symbol,
            "symbol_periods": {s: self.symbol_periods.get(s, "M5") for s in self.active_symbols},
        }

    async def update_selected_symbols(
        self,
        symbols: list[str],
        focus_symbol: str | None = None,
        period_override: str | None = None,
        run_backtest: bool = True,
    ) -> dict[str, Any]:
        cleaned = []
        for s in symbols:
            st = str(s).strip()
            if st and st not in cleaned:
                cleaned.append(st)
        if not cleaned:
            return {"ok": False, "error": "At least one trading pair must be selected"}

        for sym in cleaned:
            if sym not in self.quotes:
                await self.mt5.ensure_symbol_visible(sym)
            if sym not in self.symbol_periods:
                ch = self.mt5.open_chart_by_symbol.get(sym)
                self.symbol_periods[sym] = ch["period"] if ch else "M5"

        self.quotes = await self.mt5.get_quotes()
        for sym in cleaned:
            mid = float(self.quotes.get(sym, {}).get("mid") or 0.0)
            if mid > 0:
                await self.mt5.get_usd_unit_value(sym, mid)

        self.active_symbols = cleaned
        if focus_symbol and focus_symbol in cleaned:
            self.focus_symbol = focus_symbol
        elif self.focus_symbol not in cleaned:
            self.focus_symbol = cleaned[0]

        if period_override and period_override.upper() in VALID_PERIODS:
            self.focus_period_override = period_override.upper()
        elif period_override == "AUTO":
            self.focus_period_override = None

        if run_backtest:
            await self.run_backtest_and_portfolio()
        else:
            await self._refresh_candles(limit=850)
        await self.job_swarm_scan()
        self.store.add_agent_log(
            "MCP",
            "PAIRS",
            f"Active pairs updated ({len(self.active_symbols)}): {', '.join(self.active_symbols[:6])}{'...' if len(self.active_symbols) > 6 else ''}",
            level="info",
        )
        self._broadcast_state()
        return {
            "ok": True,
            "active_symbols": self.active_symbols,
            "focus_symbol": self.focus_symbol,
            "focus_period": self._effective_period(self.focus_symbol),
        }

    async def set_focus_symbol(self, symbol: str, period: str | None = None) -> dict[str, Any]:
        sym = symbol.strip()
        if sym not in self.active_symbols:
            if sym not in self.quotes:
                await self.mt5.ensure_symbol_visible(sym)
                self.quotes = await self.mt5.get_quotes()
            if sym in self.quotes:
                self.active_symbols.append(sym)
                ch = self.mt5.open_chart_by_symbol.get(sym)
                self.symbol_periods[sym] = ch["period"] if ch else "M5"
            else:
                return {"ok": False, "error": f"Symbol {sym} not found in MT5"}

        self.focus_symbol = sym
        if period:
            pu = period.upper().strip()
            if pu == "AUTO":
                self.focus_period_override = None
            elif pu in VALID_PERIODS:
                self.focus_period_override = pu

        eff_per = self._effective_period(sym)
        try:
            if is_subminute_period(eff_per):
                await self.explore_symbol_alphas(sym, eff_per)
            ticks = await self.mt5.get_recent_ticks(sym, lookback_seconds=90, limit=120)
            if ticks:
                self.ticks_cache[sym] = ticks
            self.mt5_chart_overlays[sym] = await self.mt5.get_chart_custom_indicators(sym)
            fq = self.quotes.get(sym, {})
            if fq and len(self.feeds.get_watch_river(sym)) < 12:
                for i in range(12):
                    sub = ticks[: max(2, int(len(ticks) * (i + 1) / 12))] if ticks else []
                    self.feeds.record_river_bucket(fq, sub)
        except Exception as exc:
            logger.debug("Focus refresh note for %s: %s", sym, exc)

        await self.job_swarm_scan()
        return {
            "ok": True,
            "focus_symbol": self.focus_symbol,
            "focus_period": eff_per,
            "period_override": self.focus_period_override or "AUTO",
            "is_subminute": is_subminute_period(eff_per),
        }

    async def get_symbols_catalog(self) -> dict[str, Any]:
        if not self.mt5.open_charts and self.mt5.connected:
            await self.mt5.list_open_charts()
        if not self.mt5.catalog_symbols and self.mt5.connected:
            await self.mt5.get_catalog_symbols()

        open_list = []
        active_set = set(self.active_symbols)
        for ch in self.mt5.open_charts:
            sym = ch["symbol"]
            q = self.quotes.get(sym, {})
            open_list.append(
                {
                    "chart_id": ch["chart_id"],
                    "symbol": sym,
                    "short": short_symbol_label(sym),
                    "period": ch["period"],
                    "description": ch["description"],
                    "category": q.get("category", ""),
                    "bid": q.get("bid", 0.0),
                    "ask": q.get("ask", 0.0),
                    "digits": q.get("digits", ch.get("digits", 2)),
                    "indicators": ch.get("indicator_names", []),
                    "active": sym in active_set,
                }
            )

        mw_list = [
            {
                "symbol": sym,
                "short": short_symbol_label(sym),
                "category": q.get("category", ""),
                "description": q.get("description", sym),
                "bid": q.get("bid", 0.0),
                "ask": q.get("ask", 0.0),
                "digits": q.get("digits", 2),
                "active": sym in active_set,
                "is_open_chart": sym in self.mt5.open_chart_by_symbol,
            }
            for sym, q in self.quotes.items()
        ]

        return {
            "active_symbols": self.active_symbols,
            "focus_symbol": self.focus_symbol,
            "focus_period": self._effective_period(self.focus_symbol),
            "period_override": self.focus_period_override or "AUTO",
            "symbol_periods": {s: self.symbol_periods.get(s, "M5") for s in self.active_symbols},
            "open_charts": open_list,
            "market_watch": mw_list,
            "catalog_count": len(self.mt5.catalog_symbols),
            "catalog": self.mt5.catalog_symbols,
        }

    @staticmethod
    def _merge_candles_df(
        existing: pd.DataFrame | None,
        incoming: pd.DataFrame,
        max_bars: int = 1000,
    ) -> pd.DataFrame:
        if incoming is None or incoming.empty:
            return existing if existing is not None else pd.DataFrame()
        if existing is None or existing.empty:
            return incoming.tail(max_bars).copy()
        merged = pd.concat([existing, incoming], axis=0)
        merged = merged.drop_duplicates(subset=["ts"], keep="last")
        merged = merged.sort_values("ts").tail(max_bars)
        return merged

    async def _refresh_candles(self, limit: int = 850) -> None:
        for sym in self.active_symbols:
            period = self._effective_period(sym)
            try:
                eff_limit = 420 if is_subminute_period(period) else limit
                bars = await self.mt5.get_candles(sym, period=period, limit=eff_limit)
                if bars:
                    df = bars_to_dataframe(bars)
                    self.candles_df[sym] = df
                    self._candles_period[sym] = period
                    p = self.backtest_params.get(sym, {})
                    self.indicators_df[sym] = compute_talib_indicators(
                        df,
                        fast_ema=int(p.get("fast_ema", 9)),
                        slow_ema=int(p.get("slow_ema", 21)),
                        period=period,
                        symbol=sym,
                    )
                    if sym == self.focus_symbol and len(bars) >= 20:
                        ict_res = compute_ict_smc(bars)
                        if ict_res.get("ok"):
                            self.ict_summaries[sym] = ict_res["summary"]
            except Exception as exc:
                logger.debug("Candle refresh failed for %s (%s): %s", sym, period, exc)

        for msym in MACRO_REFERENCE_SYMBOLS:
            if msym in self.candles_df:
                self.macro_df[msym] = self.candles_df[msym]
            else:
                try:
                    bars = await self.mt5.get_candles(msym, period="M5", lookback_hours=24, limit=160)
                    if bars:
                        self.macro_df[msym] = bars_to_dataframe(bars)
                except Exception:
                    pass

        ent_inputs: dict[str, pd.DataFrame] = {}
        for sym in self.active_symbols[:8]:
            if sym in self.candles_df:
                ent_inputs[short_symbol_label(sym)] = self.candles_df[sym]
        self.entanglement_map = compute_entanglement_map(ent_inputs)

    async def run_backtest_and_portfolio(self) -> dict[str, Any]:
        """Run 6-Alpha High-Win-Rate VectorBT Evolution + skfolio + QuantStats."""
        async with self._backtest_lock:
            await self._refresh_candles(limit=850)

            active_candles = {s: self.candles_df[s] for s in self.active_symbols if s in self.candles_df}
            self.skfolio_result = await asyncio.to_thread(
                optimize_portfolio_skfolio,
                active_candles,
            )
            weights = self.skfolio_result.get("weights", {})

            returns_by_sym: dict[str, pd.Series] = {}
            summary_list = []
            for sym in self.active_symbols:
                df = self.candles_df.get(sym, pd.DataFrame())
                per = self._effective_period(sym)
                res = await asyncio.to_thread(
                    run_vectorbt_grid_backtest, short_symbol_label(sym), sym, df, per
                )
                self.backtest_results[sym] = res
                self.backtest_params[sym] = res.best_params
                self.backtest_meta[sym] = {
                    "alpha_name": res.alpha_name,
                    "period": per,
                    "win_rate_pct": res.win_rate_pct,
                    "oos_win_rate_pct": res.oos_win_rate_pct,
                    "profit_factor": res.profit_factor,
                    "sharpe": res.sharpe,
                    "max_dd_pct": res.max_dd_pct,
                    "total_return_pct": res.total_return_pct,
                    "trade_count": res.trade_count,
                    "leaderboard": res.leaderboard,
                }
                if not res.returns_series.empty:
                    returns_by_sym[sym] = res.returns_series
                if not df.empty:
                    self.indicators_df[sym] = compute_talib_indicators(
                        df,
                        fast_ema=int(res.best_params.get("fast_ema", 9)),
                        slow_ema=int(res.best_params.get("slow_ema", 21)),
                        period=per,
                        symbol=sym,
                    )
                self.store.record_backtest_run(
                    {
                        "run_id": res.run_id,
                        "symbol": sym,
                        "best_params": {"alpha": res.alpha_name, **res.best_params},
                        "total_return_pct": res.total_return_pct,
                        "sharpe": res.sharpe,
                        "sortino": res.sortino,
                        "max_dd_pct": res.max_dd_pct,
                        "win_rate_pct": res.win_rate_pct,
                        "trade_count": res.trade_count,
                        "skfolio_weight": weights.get(sym, round(1.0 / max(len(self.active_symbols), 1), 4)),
                    }
                )
                summary_list.append(
                    {
                        "symbol": sym,
                        "period": per,
                        "alpha_name": res.alpha_name,
                        "params": res.best_params,
                        "return_pct": res.total_return_pct,
                        "sharpe": res.sharpe,
                        "max_dd_pct": res.max_dd_pct,
                        "win_rate_pct": res.win_rate_pct,
                        "oos_win_rate_pct": res.oos_win_rate_pct,
                        "profit_factor": res.profit_factor,
                        "trades": res.trade_count,
                        "combos_tested": res.combos_tested,
                        "weight": weights.get(sym, 0.0),
                    }
                )

            if returns_by_sym:
                hourly_map = {}
                for s, rs in returns_by_sym.items():
                    rs_clean = rs.copy()
                    if isinstance(rs_clean.index, pd.DatetimeIndex) and rs_clean.index.tz is not None:
                        rs_clean.index = rs_clean.index.tz_localize(None)
                    hourly_map[s] = rs_clean.resample("1h").apply(lambda x: (1.0 + x).prod() - 1.0).fillna(0.0)
                ret_df = pd.DataFrame(hourly_map).fillna(0.0)
                w_vec = np.array([weights.get(c, 1.0 / len(ret_df.columns)) for c in ret_df.columns], dtype=float)
                w_vec = w_vec / max(w_vec.sum(), 1e-9)
                port_ret = pd.Series(ret_df.to_numpy() @ w_vec, index=ret_df.index, name="GROK")
                bench_sym = self.focus_symbol if self.focus_symbol in self.candles_df else self.active_symbols[0]
                bench_s = (
                    self.candles_df[bench_sym]["close"].pct_change().fillna(0.0)
                    if bench_sym in self.candles_df
                    else None
                )
                self.quantstats_metrics = await asyncio.to_thread(
                    generate_quantstats_report,
                    port_ret,
                    bench_s,
                )

            self.guard.backtest_passed = True
            avg_wr = float(np.mean([r.win_rate_pct for r in self.backtest_results.values() if r.trade_count > 0] or [55.0]))
            total_combos = sum(r.combos_tested for r in self.backtest_results.values())
            self.store.add_agent_log(
                "VBT",
                "ALPHA-EVO",
                f"6-Alpha Evolution ({total_combos} runs · avg WR {avg_wr:.1f}%) + skfolio + QuantStats Sharpe {self.quantstats_metrics.get('sharpe', 0):.2f} · gate OPEN",
                level="info",
            )
            return {
                "ok": True,
                "backtests": summary_list,
                "skfolio": self.skfolio_result,
                "quantstats": self.quantstats_metrics,
            }

    async def job_mt5_account_sync(self) -> None:
        if not self.mt5.connected:
            try:
                await self.mt5.connect()
            except Exception:
                return
        try:
            acct_wrap = await self.mt5.get_account_and_terminal()
            self.account_info = acct_wrap.get("account", {})
            self.terminal_info = acct_wrap.get("terminal", {})
            open_wrap = await self.mt5.get_open_positions()
            self.mt5_open_positions = list(open_wrap.get("positions", []))
            targets = [self.focus_symbol] + [
                s for s in self.active_symbols if self.symbol_periods.get(s) == "M5" and s != self.focus_symbol
            ]
            for sym in targets[:8]:
                if sym in self.mt5.open_chart_by_symbol:
                    self.mt5_chart_overlays[sym] = await self.mt5.get_chart_custom_indicators(sym)
            acct = self.executor.get_account_metrics(
                self.account_info, self.mt5_open_positions, self.quotes
            )
            self.store.record_equity(
                mode=self.executor.mode,
                mt5_equity=acct["mt5_equity"],
                cumulative_pnl=acct["mt5_floating_pnl"],
                drawdown_pct=acct["drawdown_pct"],
            )
        except Exception as exc:
            logger.debug("MT5 account sync error: %s", exc)

    async def job_fast_ticks(self) -> None:
        self._fast_tick_counter += 1
        try:
            if self.mt5.connected:
                self.quotes = await self.mt5.get_quotes()
                fsym = self.focus_symbol
                fper = self._effective_period(fsym)

                # When in sub-minute S5/S15/S30 precision mode, incrementally update tick bars every 1s!
                if is_subminute_period(fper):
                    sec = period_seconds(fper)
                    bars = await self.mt5.get_tick_bars(fsym, seconds=sec, limit=420)
                    ticks = self.mt5.tick_engine.get_raw_ticks(fsym, limit=120)
                    if ticks:
                        self.ticks_cache[fsym] = ticks
                    if bars:
                        df = bars_to_dataframe(bars)
                        self.candles_df[fsym] = df
                        self._candles_period[fsym] = fper
                        self.indicators_df[fsym] = compute_talib_indicators(df, period=fper, symbol=fsym)
                    # Fast 2-second Swarm re-evaluation in sub-minute tick mode
                    if self._fast_tick_counter % 2 == 0:
                        now_sec = int(time.time())
                        cycle_id = (now_sec // self.config.risk.cycle_seconds) % 999 + 1
                        self.swarm_state = self.swarm.evaluate(
                            cycle_id=cycle_id,
                            active_symbols=self.active_symbols,
                            focus_symbol=fsym,
                            symbol_periods={s: self._effective_period(s) for s in self.active_symbols},
                            indicators_by_symbol=self.indicators_df,
                            quotes_by_symbol=self.quotes,
                            ticks_by_symbol=self.ticks_cache,
                            m1_candles_by_symbol=self.m1_candles_df,
                            mt5_chart_overlays=self.mt5_chart_overlays,
                            macro_candles=self.macro_df,
                            backtest_params=self.backtest_params,
                            backtest_meta=self.backtest_meta,
                            skfolio_weights=self.skfolio_result.get("weights", {}),
                            pinned_alpha=self.alpha_pin,
                        )
                else:
                    ticks = await self.mt5.get_recent_ticks(fsym, lookback_seconds=60, limit=120)
                    if ticks:
                        self.ticks_cache[fsym] = ticks

                fq = self.quotes.get(fsym, {})
                if fq:
                    recent_trades = self.store.get_recent_trades(limit=5)
                    bucket = self.feeds.record_river_bucket(fq, self.ticks_cache.get(fsym, []), recent_trades)
                    if self.scan_count % 3 == 0:
                        self.store.insert_tick_bucket(bucket)

            ladder_by_sym = {}
            for r in self.swarm_state.get("score_ladder", []):
                sym = r["symbol"]
                if sym not in ladder_by_sym or r["score"] > ladder_by_sym[sym]["score"]:
                    ladder_by_sym[sym] = r
            prof = self.compounder.profile
            await self.executor.monitor_mt5_positions(
                self.mt5_open_positions,
                self.quotes,
                self.terminal_info,
                ladder_by_symbol=ladder_by_sym,
                be_trigger_r=prof.be_trigger_r,
                trail_trigger_r=prof.trail_trigger_r,
                trail_atr_mult=prof.trail_atr_mult,
            )
        except Exception as exc:
            logger.debug("Fast ticks loop error: %s", exc)
        self._broadcast_state()

    async def job_swarm_scan(self) -> None:
        self.scan_count += 1
        now_sec = int(time.time())
        cycle_id = (now_sec // self.config.risk.cycle_seconds) % 999 + 1

        for sym in self.active_symbols:
            per = self._effective_period(sym)
            try:
                if self.mt5.connected:
                    is_sub = is_subminute_period(per)
                    existing_df = self.candles_df.get(sym)
                    same_period = self._candles_period.get(sym) == per
                    if is_sub:
                        bars = await self.mt5.get_candles(sym, period=per, limit=420)
                        merged_df = bars_to_dataframe(bars) if bars else None
                    elif same_period and existing_df is not None and len(existing_df) >= 700:
                        # Incremental fast tail refresh (60 bars) merged onto 800-1000 bar deep history
                        inc_hours = max(2, int(math.ceil((80 * period_seconds(per) / 3600.0) * 2.0)))
                        bars = await self.mt5.get_candles(sym, period=per, lookback_hours=inc_hours, limit=60)
                        merged_df = (
                            self._merge_candles_df(existing_df, bars_to_dataframe(bars), max_bars=1000)
                            if bars
                            else None
                        )
                    else:
                        bars = await self.mt5.get_candles(sym, period=per, limit=850)
                        merged_df = bars_to_dataframe(bars).tail(1000) if bars else None

                    if merged_df is not None and not merged_df.empty:
                        self.candles_df[sym] = merged_df
                        self._candles_period[sym] = per
                        p = self.backtest_params.get(sym, {})
                        self.indicators_df[sym] = compute_talib_indicators(
                            merged_df,
                            fast_ema=int(p.get("fast_ema", 9)),
                            slow_ema=int(p.get("slow_ema", 21)),
                            period=per,
                            symbol=sym,
                        )
                        if sym == self.focus_symbol and len(merged_df) >= 20:
                            try:
                                ict_bars = merged_df[["ts", "open", "high", "low", "close", "volume"]].to_dict("records")
                                ict_res = compute_ict_smc(ict_bars)
                                if ict_res.get("ok"):
                                    self.ict_summaries[sym] = ict_res["summary"]
                            except Exception:
                                pass
                    if sym == self.focus_symbol or self.symbol_periods.get(sym) == "M5":
                        if not is_subminute_period(per):
                            ticks = await self.mt5.get_recent_ticks(sym, lookback_seconds=60, limit=60)
                            if ticks:
                                self.ticks_cache[sym] = ticks
            except Exception as exc:
                logger.debug("Swarm scan refresh %s error: %s", sym, exc)

        if self.mt5.connected and self.focus_symbol:
            try:
                m1_bars = await self.mt5.get_candles(self.focus_symbol, period="M1", lookback_hours=2, limit=60)
                if m1_bars:
                    self.m1_candles_df[self.focus_symbol] = bars_to_dataframe(m1_bars)
            except Exception:
                pass

        self.swarm_state = self.swarm.evaluate(
            cycle_id=cycle_id,
            active_symbols=self.active_symbols,
            focus_symbol=self.focus_symbol,
            symbol_periods={s: self._effective_period(s) for s in self.active_symbols},
            indicators_by_symbol=self.indicators_df,
            quotes_by_symbol=self.quotes,
            ticks_by_symbol=self.ticks_cache,
            m1_candles_by_symbol=self.m1_candles_df,
            mt5_chart_overlays=self.mt5_chart_overlays,
            macro_candles=self.macro_df,
            backtest_params=self.backtest_params,
            backtest_meta=self.backtest_meta,
            skfolio_weights=self.skfolio_result.get("weights", {}),
            pinned_alpha=self.alpha_pin,
        )

        ladder = self.swarm_state.get("score_ladder", [])
        best_per_sym: dict[str, dict[str, Any]] = {}
        for row in ladder:
            s = row["symbol"]
            if s not in best_per_sym or row["score"] > best_per_sym[s]["score"]:
                best_per_sym[s] = row

        prof = self.compounder.profile
        prof_overrides = {
            "risk_per_trade_pct": prof.risk_per_trade_pct,
            "entry_score_min": prof.entry_score_min,
            "min_edge_cents": prof.min_edge_cents,
            "max_open_positions": prof.max_open_positions,
        }
        sess = self.compounder.get_session_status()
        for sym, row in best_per_sym.items():
            if row["score"] >= prof.entry_score_min:
                # Evaluate live ATR volatility & spread news shield per symbol
                df_s = self.indicators_df.get(sym)
                atr_ratio = 1.0
                if df_s is not None and len(df_s) >= 20 and "atr" in df_s:
                    cur_atr = float(df_s["atr"].iloc[-1] or 0.0)
                    med_atr = float(df_s["atr"].tail(40).median() or cur_atr or 1.0)
                    atr_ratio = cur_atr / max(med_atr, 1e-9)
                shield = self.compounder.evaluate_news_volatility_shield(
                    atr_ratio=atr_ratio, spread_bps=float(row.get("spread_bps", 0.0))
                )
                sym_prof = get_symbol_profile(sym)
                kz_block = (
                    prof.killzone_strict
                    and not sess["in_killzone"]
                    and not (sym_prof.killzone_exempt if sym_prof else False)
                    and not any(k in sym.upper() for k in ("BTC", "ETH", "SOL", "XRP"))
                )
                blocked = shield["blocked"] or kz_block
                reason = shield["reason_en"] if shield["blocked"] else (
                    "MONK mode: outside London/NY Killzone" if kz_block else ""
                )
                await self.executor.execute_signal(
                    signal=row,
                    account_info=self.account_info,
                    terminal_info=self.terminal_info,
                    quotes=self.quotes,
                    mt5_open_positions=self.mt5_open_positions,
                    news_shield_blocked=blocked,
                    news_shield_reason=reason,
                    profile_overrides=prof_overrides,
                )
            elif self.scan_count % 3 == 0 and sym == self.focus_symbol:
                self.store.add_agent_log(
                    "HOLD",
                    f"{short_symbol_label(sym)} {row['direction']}",
                    f"[{row['period']}] {row['alpha_name']} (WR {row['alpha_win_rate']}%) · score {row['score']:.0f} · kalZ {row['kalman_z']:+.2f} · OFI {row['ofi']:+.2f}",
                    level="info",
                )

        signal_rows = [
            {
                "cycle_id": cycle_id,
                "symbol": r["symbol"],
                "direction": r["direction"],
                "contract_label": r["contract_label"],
                "tape_score": r["tracks"]["TAPE"],
                "flow_score": r["tracks"]["FLOW"],
                "book_score": r["tracks"]["BOOK"],
                "mm_score": r["tracks"]["MM"],
                "arb_score": r["tracks"]["ARB"],
                "macro_score": r["tracks"]["MACRO"],
                "composite_score": r["score"],
                "model_prob": r["model_prob"],
                "book_prob": r["book_prob"],
                "sharp_prob": r["sharp_prob"],
                "edge_cents": r["edge_cents"],
                "action": r["action"],
                "veto_reason": r.get("veto_reason", ""),
            }
            for r in ladder[:16]
        ]
        self.store.insert_swarm_signals(signal_rows)
        self._broadcast_state()

    async def get_candles_payload(
        self, symbol_or_alias: str, period: str | None = None, limit: int = 800
    ) -> dict[str, Any]:
        sym = symbol_or_alias.strip()
        if sym not in self.quotes and sym not in self.candles_df:
            if f"{sym}z" in self.quotes:
                sym = f"{sym}z"
            elif f"{sym}USDz" in self.quotes:
                sym = f"{sym}USDz"

        eff_period = (
            period.upper()
            if (period and period.upper() in VALID_PERIODS)
            else self._effective_period(sym)
        )
        is_sub = is_subminute_period(eff_period)

        df = self.indicators_df.get(sym)
        cached_period = self._candles_period.get(sym) or self._effective_period(sym)
        needs_deep_fetch = (
            df is None
            or df.empty
            or eff_period != cached_period
            or is_sub
            or (not is_sub and len(df) < min(limit, 750))
        )
        if needs_deep_fetch:
            try:
                fetch_limit = max(limit, 420) if is_sub else max(limit, 850)
                if is_sub:
                    bars = await self.mt5.get_candles(sym, period=eff_period, limit=fetch_limit)
                else:
                    sec = period_seconds(eff_period)
                    need_hrs = max(
                        period_to_lookback_hours(eff_period),
                        int(math.ceil((fetch_limit * sec / 3600.0) * 2.4)),
                    )
                    bars = await self.mt5.get_candles(
                        sym, period=eff_period, lookback_hours=need_hrs, limit=fetch_limit
                    )
                    if len(bars) < min(limit, 600):
                        bars = await self.mt5.get_candles(
                            sym, period=eff_period, lookback_hours=need_hrs * 2, limit=fetch_limit
                        )
                if bars:
                    raw_df = bars_to_dataframe(bars)
                    p = self.backtest_params.get(sym, {})
                    df = compute_talib_indicators(
                        raw_df,
                        fast_ema=int(p.get("fast_ema", 9)),
                        slow_ema=int(p.get("slow_ema", 21)),
                        period=eff_period,
                        symbol=sym,
                    )
                    if eff_period == self._effective_period(sym):
                        self.candles_df[sym] = raw_df.tail(1000)
                        self._candles_period[sym] = eff_period
                        self.indicators_df[sym] = df.tail(1000)
            except Exception as exc:
                logger.debug("On-demand candle fetch %s %s failed: %s", sym, eff_period, exc)

        overlays = self.mt5_chart_overlays.get(sym)
        if overlays is None and sym in self.mt5.open_chart_by_symbol:
            overlays = await self.mt5.get_chart_custom_indicators(sym)
            self.mt5_chart_overlays[sym] = overlays
        overlays = overlays or {"supertrend": None, "chip_peak": None}

        candles = []
        kalman_series = []
        vwap_series = []
        kama_series = []
        ema_fast = []
        ema_slow = []
        bb_upper = []
        bb_lower = []
        volume_profile = []
        digits = int(self.quotes.get(sym, {}).get("digits", 2))
        micro_summary: dict[str, Any] = {}

        if df is not None and not df.empty:
            sub = df.tail(limit)
            for _, r in sub.iterrows():
                ts = int(r["ts"])
                candles.append(
                    {
                        "time": ts,
                        "open": round(float(r["open"]), digits + 1),
                        "high": round(float(r["high"]), digits + 1),
                        "low": round(float(r["low"]), digits + 1),
                        "close": round(float(r["close"]), digits + 1),
                        "volume": float(r["volume"]),
                    }
                )
                if "kalman" in r and not pd.isna(r["kalman"]):
                    kalman_series.append({"time": ts, "value": round(float(r["kalman"]), digits + 1)})
                if "vwap" in r and not pd.isna(r["vwap"]):
                    vwap_series.append({"time": ts, "value": round(float(r["vwap"]), digits + 1)})
                if "kama" in r and not pd.isna(r["kama"]):
                    kama_series.append({"time": ts, "value": round(float(r["kama"]), digits + 1)})
                if "ema_fast" in r and not pd.isna(r["ema_fast"]):
                    ema_fast.append({"time": ts, "value": round(float(r["ema_fast"]), digits + 1)})
                if "ema_slow" in r and not pd.isna(r["ema_slow"]):
                    ema_slow.append({"time": ts, "value": round(float(r["ema_slow"]), digits + 1)})
                if "bb_upper" in r and not pd.isna(r["bb_upper"]):
                    bb_upper.append({"time": ts, "value": round(float(r["bb_upper"]), digits + 1)})
                if "bb_lower" in r and not pd.isna(r["bb_lower"]):
                    bb_lower.append({"time": ts, "value": round(float(r["bb_lower"]), digits + 1)})

            last = sub.iloc[-1]
            meta = self.backtest_meta.get(sym, {})
            micro_summary = {
                "regime": str(last.get("regime", "RANGING")),
                "kalman_z": round(float(last.get("kalman_z", 0.0)), 2) if not pd.isna(last.get("kalman_z")) else 0.0,
                "vwap_z": round(float(last.get("vwap_z", 0.0)), 2) if not pd.isna(last.get("vwap_z")) else 0.0,
                "ofi": round(float(last.get("ofi_smooth", 0.0)), 3) if not pd.isna(last.get("ofi_smooth")) else 0.0,
                "ker": round(float(last.get("ker", 0.25)), 2) if not pd.isna(last.get("ker")) else 0.25,
                "chop": round(float(last.get("chop", 50.0)), 1) if not pd.isna(last.get("chop")) else 50.0,
                "rsi_2": round(float(last.get("rsi_2", 50.0)), 1) if not pd.isna(last.get("rsi_2")) else 50.0,
                "tick_intensity": round(float(last.get("tick_intensity", 1.0)), 2) if not pd.isna(last.get("tick_intensity")) else 1.0,
                "champion_alpha": self.alpha_pin if self.alpha_pin != "AUTO" else str(meta.get("alpha_name", "Kalman_RSI2_MeanRev")),
                "champion_wr": float(meta.get("win_rate_pct", 55.0)),
                "champion_oos_wr": float(meta.get("oos_win_rate_pct", 55.0)),
                "champion_pf": float(meta.get("profit_factor", 1.1)),
            }

            lo_p = float(sub["low"].min())
            hi_p = float(sub["high"].max())
            if hi_p > lo_p:
                bins = np.linspace(lo_p, hi_p, 17)
                vols = np.zeros(16, dtype=float)
                closes = sub["close"].to_numpy()
                bar_vols = sub["volume"].to_numpy()
                idxs = np.clip(np.digitize(closes, bins) - 1, 0, 15)
                for idx_b, v in zip(idxs, bar_vols):
                    vols[idx_b] += v
                max_v = max(float(vols.max()), 1.0)
                volume_profile = [
                    {"price": round(float((bins[i] + bins[i + 1]) / 2.0), digits), "pct": round(float(vols[i] / max_v * 100.0), 1)}
                    for i in range(16)
                ]

        markers = []
        if candles:
            min_ts = candles[0]["time"]
            max_ts = candles[-1]["time"]
            candle_times = [c["time"] for c in candles]
            trades = self.store.get_recent_trades(limit=40, symbol=sym)
            for t in trades:
                t_unix = int(t.get("ts_open_unix") or 0)
                if t_unix < min_ts - 600:
                    continue
                snapped = min(candle_times, key=lambda ct: abs(ct - min(t_unix, max_ts)))
                is_buy = t["side"] == "buy"
                markers.append(
                    {
                        "time": snapped,
                        "position": "belowBar" if is_buy else "aboveBar",
                        "color": "#00f0ff" if is_buy else "#ff3b5c",
                        "shape": "arrowUp" if is_buy else "arrowDown",
                        "text": f"{'BUY' if is_buy else 'SELL'} {t['volume']} ({t['mode'].upper()})",
                    }
                )
            markers.sort(key=lambda m: m["time"])

        ict_payload: dict[str, Any] | None = None
        if len(candles) >= 20:
            try:
                ict_payload = compute_ict_smc(candles)
                if ict_payload.get("ok") and eff_period == self._effective_period(sym):
                    self.ict_summaries[sym] = ict_payload["summary"]
            except Exception as exc:
                logger.debug("ICT SMC computation failed for %s: %s", sym, exc)
                ict_payload = None

        return {
            "asset": short_symbol_label(sym),
            "symbol": sym,
            "period": eff_period,
            "is_subminute": is_sub,
            "digits": digits,
            "history_bars_count": len(candles),
            "supertrend_level": overlays.get("supertrend"),
            "chip_peak_level": overlays.get("chip_peak"),
            "micro": micro_summary,
            "ict": ict_payload,
            "candles": candles,
            "kalman": kalman_series,
            "vwap": vwap_series,
            "kama": kama_series,
            "ema_fast": ema_fast,
            "ema_slow": ema_slow,
            "bb_upper": bb_upper,
            "bb_lower": bb_lower,
            "markers": markers,
            "volume_profile": volume_profile,
        }

    def get_pipeline_health(self) -> dict[str, Any]:
        counts = self.store.get_table_counts()
        jobs = [
            {"id": j.id, "next_run": j.next_run_time.isoformat() if j.next_run_time else None}
            for j in self.scheduler.get_jobs()
        ]
        return {
            "ok": True,
            "market_data_source": "MT5_MCP_ONLY",
            "tick_precision_supported": ["S5", "S15", "S30", "M1", "M5", "H1"],
            "active_precision": self._effective_period(self.focus_symbol),
            "alpha_pin": self.alpha_pin,
            "active_symbols": self.active_symbols,
            "open_charts_count": len(self.mt5.open_charts),
            "mcp": {
                "mcp_json_loaded": True,
                "codex_toml_valid": self.config.codex_config_valid,
                "mt5_terminal": {
                    "url": self.config.mcp_servers["terminal"].url,
                    "connected": self.mt5.connected,
                    "server": self.account_info.get("server", ""),
                    "login": self.account_info.get("login", ""),
                    "account_type": self.account_info.get("type", ""),
                    "equity_usd": float(self.account_info.get("equity") or 0.0),
                    "experts_trade_allowed": bool(self.terminal_info.get("experts_trade_allowed", False)),
                    "mcp_trade_allowed": bool(self.terminal_info.get("mcp_trade_allowed", False)),
                    "ping_ms": round(
                        float(self.terminal_info.get("connection", {}).get("ping_microseconds") or 0) / 1000.0,
                        1,
                    ),
                },
                "metaeditor": {
                    "url": self.config.mcp_servers["metaeditor"].url,
                    "online": self.mt5.metaeditor_online,
                    "note": "optional IDE compiler MCP (MetaEditor closed when offline)",
                },
            },
            "modules": {
                "01_lightweight_charts": {
                    "status": "active",
                    "bundle": "Lightweight Charts v4.2.3 (S5/S15/S30 Tick Bars + Kalman + VWAP + SuperTrend/筹码峰)",
                },
                "02_apscheduler": {"status": "active" if self.scheduler.running else "stopped", "jobs": jobs},
                "03_duckdb": {"status": "active", "db_path": str(self.store.db_path), "row_counts": counts},
                "04_quantstats": {
                    "status": "active" if self.quantstats_metrics.get("html_ready") else "pending",
                    "metrics": self.quantstats_metrics,
                },
                "05_skfolio": {"status": "active", "result": self.skfolio_result},
                "06_talib": {
                    "status": "active",
                    "indicators": "TA-Lib + 1D Kalman + Connors RSI(2/3) + KAMA/KER + Choppiness + SuperTrend + TTM Squeeze + Tick VWAP/OFI/CVD",
                    "assets_computed": list(self.indicators_df.keys()),
                },
                "07_vectorbt": {
                    "status": "active" if self.guard.backtest_passed else "pending",
                    "backtest_gate_passed": self.guard.backtest_passed,
                    "alpha_families": list(ALPHA_FAMILIES),
                    "results": self.store.get_latest_backtest_runs(),
                },
                "08_freqtrade": {
                    "status": "active",
                    "strategy": "GrokSwarmStrategy(IStrategy) + Champion Alpha",
                    "exported_path": "user_data/strategies/GrokSwarmStrategy.py",
                },
                "09_ccxt": {
                    "status": "active",
                    "version": self.feeds.ccxt_version,
                    "mode": "MT5 MCP Primary Data Mode",
                    "exchange": "MT5-MCP",
                    "pairs_live": self.active_symbols,
                },
                "10_cryptofeed_stream": {
                    "status": "active",
                    "cryptofeed_installed": self.feeds.cryptofeed_available,
                    "cryptofeed_version": self.feeds.cryptofeed_version,
                    "mode": "MT5 MCP S5/S15/S30 Millisecond Tick Engine",
                    "ticks_ingested": self.feeds.tick_messages_ingested,
                },
            },
        }

    async def apply_symbol_tuning(self, symbol: str, period: str | None = None) -> dict[str, Any]:
        """Focus a Walk-Forward tuned symbol (XAUUSDz / USTECz / BTCUSDz) and apply its calibrated
        indicator, strategy, and SL/TP/BE/Trail profile immediately.
        """
        prof = get_symbol_profile(symbol)
        if prof is None:
            return {"ok": False, "error": f"No dedicated tuning profile for {symbol}"}
        sym = prof.symbol
        if sym not in self.active_symbols:
            self.active_symbols.insert(0, sym)
            self.symbol_periods[sym] = "M5"
        self.focus_symbol = sym
        if period and period.upper() in VALID_PERIODS:
            self.focus_period_override = period.upper()
        elif period and period.upper() == "AUTO":
            self.focus_period_override = None
        eff_per = self._effective_period(sym)
        tuned_alpha = prof.active_alpha_for_period(eff_per)
        tuned_params = prof.active_params_for_period(eff_per)
        self.alpha_pin = "AUTO"
        explore = await self.explore_symbol_alphas(sym, eff_per)
        # Ensure the tuned parameter preset is preserved if live bars are short
        self.backtest_params[sym] = {**tuned_params, **self.backtest_params.get(sym, {})}
        await self.job_swarm_scan()
        self.store.add_agent_log(
            "VBT",
            f"{prof.short_name} TUNED",
            f"Applied Walk-Forward profile ({eff_per}) · {tuned_alpha} · SL {prof.sl_atr_mult}ATR / TP {prof.tp_atr_mult}ATR · BE +{prof.be_trigger_r}R · Trail {prof.trail_atr_mult}ATR (OOS WR {prof.wf_m5_oos_wr}%)",
            level="trade",
        )
        self._broadcast_state()
        return {
            "ok": True,
            "symbol": sym,
            "period": eff_per,
            "profile": prof.to_dict(),
            "alpha_exploration": explore,
        }

    async def get_ai_analysis(self, symbol: str | None = None, force: bool = False) -> dict[str, Any]:
        """Run full multi-horizon AI technical analysis (Short M5 + Medium H1, Chart Patterns,
        Indicator Matrix, Bull/Bear Probabilities, Dual Trade Plans) + Live Open Positions Deep Audit.
        """
        sym = (symbol or self.focus_symbol or "USTECz").strip()
        if sym not in self.quotes and f"{sym}z" in self.quotes:
            sym = f"{sym}z"

        now = time.time()
        acct = self.executor.get_account_metrics(
            self.account_info, self.mt5_open_positions, self.quotes
        )
        open_pos = acct["open_mt5_positions"]
        cache_key = f"{sym}:{len(open_pos)}"
        cached = self._ai_cache.get(cache_key)
        if not force and cached and (now - cached[0]) < 8.0:
            return cached[1]

        async def _load_pair_dfs(target_sym: str) -> tuple[pd.DataFrame, pd.DataFrame]:
            df_m5 = pd.DataFrame()
            df_h1 = pd.DataFrame()
            cur_per = self._effective_period(target_sym)
            if cur_per == "M5" and target_sym in self.candles_df and len(self.candles_df[target_sym]) >= 60:
                df_m5 = self.candles_df[target_sym]
            elif self.mt5.connected:
                try:
                    bars = await self.mt5.get_candles(target_sym, period="M5", lookback_hours=48, limit=240)
                    if bars:
                        df_m5 = bars_to_dataframe(bars)
                except Exception:
                    pass

            if cur_per == "H1" and target_sym in self.candles_df and len(self.candles_df[target_sym]) >= 50:
                df_h1 = self.candles_df[target_sym]
            elif self.mt5.connected:
                try:
                    bars = await self.mt5.get_candles(target_sym, period="H1", lookback_hours=480, limit=200)
                    if bars:
                        df_h1 = bars_to_dataframe(bars)
                except Exception:
                    pass
            return df_m5, df_h1

        df_m5, df_h1 = await _load_pair_dfs(sym)
        q = self.quotes.get(sym, {})
        spec = self.mt5.symbol_specs.get(sym, {})
        digits = int(q.get("digits", spec.get("digits", 2)))
        mid = float(q.get("mid") or 0.0)
        unit_usd = await self.mt5.get_usd_unit_value(sym, mid) if mid > 0 else self.mt5.get_cached_usd_unit_value(sym)
        ov = self.mt5_chart_overlays.get(sym)
        prof_risk = self.compounder.profile.risk_per_trade_pct

        market_report = await asyncio.to_thread(
            build_ai_market_report,
            sym,
            df_m5,
            df_h1,
            digits,
            acct["mt5_equity"],
            prof_risk,
            unit_usd,
            spec,
            ov,
            self.backtest_meta.get(sym),
            "M5",
            "H1",
        )

        # Deep audit every open live MT5 position using fresh M5 + H1 evaluations
        tf_eval_by_sym: dict[str, dict[str, Any]] = {
            sym: {
                "short_term": market_report["short_term"],
                "medium_term": market_report["medium_term"],
            }
        }
        unit_by_sym: dict[str, float] = {sym: unit_usd}
        digits_by_sym: dict[str, int] = {sym: digits}

        for p in open_pos:
            psym = str(p.get("symbol") or "")
            if not psym or psym in tf_eval_by_sym:
                continue
            pm5, ph1 = await _load_pair_dfs(psym)
            pq = self.quotes.get(psym, {})
            pspec = self.mt5.symbol_specs.get(psym, {})
            pdig = int(pq.get("digits", pspec.get("digits", 2)))
            pmid = float(pq.get("mid") or p.get("current_price") or 0.0)
            punit = await self.mt5.get_usd_unit_value(psym, pmid) if pmid > 0 else self.mt5.get_cached_usd_unit_value(psym)
            prep = await asyncio.to_thread(
                build_ai_market_report,
                psym,
                pm5,
                ph1,
                pdig,
                acct["mt5_equity"],
                prof_risk,
                punit,
                pspec,
                self.mt5_chart_overlays.get(psym),
                self.backtest_meta.get(psym),
                "M5",
                "H1",
            )
            tf_eval_by_sym[psym] = {
                "short_term": prep["short_term"],
                "medium_term": prep["medium_term"],
            }
            unit_by_sym[psym] = punit
            digits_by_sym[psym] = pdig

        positions_advice = analyze_open_positions(
            open_positions=open_pos,
            equity_usd=acct["mt5_equity"],
            tf_eval_by_sym=tf_eval_by_sym,
            unit_usd_by_sym=unit_by_sym,
            digits_by_sym=digits_by_sym,
        )

        payload = {
            "ok": True,
            "market": market_report,
            "positions_advisor": positions_advice,
            "mt5_equity": acct["mt5_equity"],
            "experts_trade_allowed": bool(self.terminal_info.get("experts_trade_allowed", False)),
        }
        self._ai_cache[cache_key] = (now, payload)
        return payload

    async def apply_position_sltp(self, ticket: int, sl: float | None, tp: float | None) -> dict[str, Any]:
        target = next(
            (
                p
                for p in self.mt5_open_positions
                if int(p.get("position_id") or p.get("ticket") or p.get("identifier") or 0) == int(ticket)
            ),
            None,
        )
        if target is None:
            return {"ok": False, "error": f"MT5 position #{ticket} not found"}
        if not bool(self.terminal_info.get("experts_trade_allowed", False)):
            return {
                "ok": False,
                "error": "MT5 Algo Trading toolbar button is OFF — enable it in MT5 to modify SL/TP via MCP",
            }
        sym = str(target.get("symbol") or "")
        res = await self.mt5.modify_sl_tp(symbol=sym, position_ticket=int(ticket), sl=sl, tp=tp)
        if res.get("is_error") or res.get("ok") is False:
            return {"ok": False, "error": str(res.get("error", res))}
        self.store.add_agent_log(
            "TRADE",
            f"{short_symbol_label(sym)} #{ticket}",
            f"AI Advisor applied protective SL={sl} / TP={tp} on MT5 #{ticket}",
            level="trade",
        )
        self._ai_cache.clear()
        await self.job_mt5_account_sync()
        self._broadcast_state()
        return {"ok": True, "ticket": ticket, "symbol": sym, "sl": sl, "tp": tp}

    def get_dashboard_state(self) -> dict[str, Any]:
        now = datetime.now(timezone.utc)
        fsym = self.focus_symbol
        fper = self._effective_period(fsym)
        cycle_sec = period_seconds(fper) if is_subminute_period(fper) else self.config.risk.cycle_seconds
        epoch = int(now.timestamp())
        cycle_num = (epoch // max(cycle_sec, 5)) % 999 + 1
        rem_sec = cycle_sec - (epoch % max(cycle_sec, 5))
        rem_m, rem_s = divmod(rem_sec, 60)

        fquote = self.quotes.get(fsym, {})
        fprice = float(fquote.get("mid") or 0.0)
        fdigits = int(fquote.get("digits", 2))
        fmeta = self.backtest_meta.get(fsym, {})

        acct = self.executor.get_account_metrics(
            self.account_info, self.mt5_open_positions, self.quotes
        )
        recent_trades = self.store.get_recent_trades(limit=40)
        outcomes = self.store.get_recent_outcomes(limit=36)
        hist_mt5_pnl = round(
            sum(float(t["pnl_usd"]) for t in recent_trades if t["mode"] in ("mt5_history", "live")), 2
        )

        live_feed = []
        for t in recent_trades[:14]:
            short = short_symbol_label(t["symbol"])
            dir_str = "UP" if t["side"] == "buy" else "DN"
            live_feed.append(
                {
                    "tag": f"{t['mode'].upper()}-{short}",
                    "ts": t["ts_open"][5:16].replace("T", " "),
                    "side": dir_str,
                    "volume": t["volume"],
                    "price": t["entry_price"],
                    "pnl_usd": t["pnl_usd"],
                    "pnl_pct": t["pnl_pct"],
                    "status": t["status"].upper(),
                }
            )

        last_90 = self.store.get_last_90_scores()
        bands = [0] * 12
        for item in last_90:
            idx = min(11, max(0, int(item["score"] / (100.0 / 12.0))))
            bands[idx] += 1

        edge_cur = self.swarm_state.get("edge_oscillator", {}).get("current", {})
        top_sig = self.swarm_state.get("top_signal") or {}

        # Compute evolved portfolio average win rate across champion alphas
        champ_wrs = [
            float(m["win_rate_pct"]) for m in self.backtest_meta.values() if int(m.get("trade_count", 0)) > 0
        ]
        evolved_avg_wr = round(float(np.mean(champ_wrs)), 1) if champ_wrs else float(self.quantstats_metrics.get("win_rate_pct", 50.0))

        # Small-account compounding, Killzone session, News/Volatility shield & Trading Blocks
        sess = self.compounder.get_session_status()
        f_df = self.indicators_df.get(fsym)
        f_atr_ratio = 1.0
        if f_df is not None and len(f_df) >= 20 and "atr" in f_df:
            c_atr = float(f_df["atr"].iloc[-1] or 0.0)
            m_atr = float(f_df["atr"].tail(40).median() or c_atr or 1.0)
            f_atr_ratio = c_atr / max(m_atr, 1e-9)
        f_spread_bps = (float(fquote.get("spread", 0.0)) / max(fprice, 1e-9)) * 10000.0 if fprice > 0 else 0.0
        shield = self.compounder.evaluate_news_volatility_shield(
            atr_ratio=f_atr_ratio, spread_bps=f_spread_bps
        )
        compounding = self.compounder.compute_compounding_telemetry(
            equity_usd=acct["mt5_equity"],
            drawdown_pct=acct["drawdown_pct"],
            win_rate_pct=float(fmeta.get("win_rate_pct", evolved_avg_wr)),
            profit_factor=float(fmeta.get("profit_factor", 1.35)),
            active_mode=self.executor.mode,
            recent_outcomes=outcomes,
            daily_pnl_usd=acct["mt5_floating_pnl"],
        )

        # Build Live A+ Sniper Trade Setup Cards for our 3 Tuned Champions + Focus Symbol
        ladder_best: dict[str, dict[str, Any]] = {}
        for row in self.swarm_state.get("score_ladder", []):
            s = row["symbol"]
            if s not in ladder_best or row["score"] > ladder_best[s]["score"]:
                ladder_best[s] = row

        sniper_targets = ["XAUUSDz", "USTECz", "BTCUSDz"]
        if fsym and fsym not in sniper_targets:
            sniper_targets.append(fsym)
        sniper_cards: list[dict[str, Any]] = []
        base_eq = max(acct["mt5_equity"], 100.0)
        eff_risk_frac = max(compounding["effective_risk_pct"] / 100.0, 0.005)
        for s_sym in sniper_targets:
            q_s = self.quotes.get(s_sym)
            if not q_s:
                continue
            sp = get_symbol_profile(s_sym)
            row_s = ladder_best.get(s_sym, {})
            df_s = self.indicators_df.get(s_sym)
            meta_s = self.backtest_meta.get(s_sym, {})
            spec_s = self.mt5.symbol_specs.get(s_sym, {})
            dig = int(q_s.get("digits", spec_s.get("digits", 2)))
            side_s = str(row_s.get("side", "buy")).lower()
            dir_s = "UP" if side_s == "buy" else "DN"
            entry_p = float(q_s.get("ask") if side_s == "buy" else q_s.get("bid")) or float(q_s.get("mid", 0.0))
            atr_s = float(row_s.get("atr") or 0.0)
            if atr_s <= 0 and df_s is not None and len(df_s) >= 15 and "atr" in df_s:
                atr_s = float(df_s["atr"].iloc[-1] or 0.0)
            atr_s = max(atr_s, entry_p * 0.0008, 1e-6)

            sl_m = sp.sl_atr_mult if sp else self.config.risk.sl_atr_mult
            tp_m = sp.tp_atr_mult if sp else self.config.risk.tp_atr_mult
            be_r = sp.be_trigger_r if sp else compounding["be_trigger_r"]
            sl_d = atr_s * sl_m
            tp1_d = sl_d * max(1.0, be_r)
            tp2_d = atr_s * tp_m

            if side_s == "buy":
                sl_p = round(entry_p - sl_d, dig)
                tp1_p = round(entry_p + tp1_d, dig)
                tp2_p = round(entry_p + tp2_d, dig)
            else:
                sl_p = round(entry_p + sl_d, dig)
                tp1_p = round(entry_p - tp1_d, dig)
                tp2_p = round(entry_p - tp2_d, dig)

            unit_v = self.mt5.get_cached_usd_unit_value(s_sym)
            vmin = float(spec_s.get("volume_min") or 0.01)
            vstep = float(spec_s.get("volume_step") or 0.01)
            target_risk_usd = base_eq * eff_risk_frac
            raw_lot = target_risk_usd / max(sl_d * unit_v, 1e-6)
            stepped_lot = max(vmin, round(int(raw_lot / max(vstep, 1e-6)) * vstep, 2))
            est_risk = round(stepped_lot * sl_d * unit_v, 2)
            est_tp1 = round(stepped_lot * 0.5 * tp1_d * unit_v, 2)
            est_tp2 = round(stepped_lot * tp2_d * unit_v, 2)

            # Real Multi-Timeframe Confluence Dots (HTF Trend / M5 Structure / LTF Order Flow)
            htf_bull = True
            m5_bull = side_s == "buy"
            ltf_bull = side_s == "buy"
            if df_s is not None and len(df_s) >= 20:
                last = df_s.iloc[-1]
                c_p = float(last.get("close", entry_p))
                ema50 = float(last.get("ema_trend", c_p) or c_p)
                st_d = int(last.get("supertrend_dir", 1) or 1)
                ofi_v = float(last.get("ofi_smooth", 0.0) or 0.0)
                htf_bull = c_p >= ema50
                m5_bull = st_d >= 0
                ltf_bull = ofi_v >= 0
            align_cnt = sum(
                1 for b in (htf_bull, m5_bull, ltf_bull) if (b if side_s == "buy" else not b)
            )
            sc_s = float(row_s.get("score", 50.0))
            edge_s = float(row_s.get("edge_cents", 0.0))
            grade = (
                "A+ SNIPER"
                if (sc_s >= 64.0 and align_cnt >= 2 and edge_s >= 2.5)
                else ("A SETUP" if sc_s >= 58.0 else "B WATCH")
            )
            sniper_cards.append(
                {
                    "symbol": s_sym,
                    "short": short_symbol_label(s_sym),
                    "period": self._effective_period(s_sym),
                    "tuned": sp is not None,
                    "asset_class": sp.asset_class if sp else "MT5",
                    "side": side_s,
                    "direction": dir_s,
                    "grade": grade,
                    "score": round(sc_s, 1),
                    "edge_cents": round(edge_s, 2),
                    "alpha_name": str(row_s.get("alpha_name") or meta_s.get("alpha_name") or "Kalman_RSI2_MeanRev"),
                    "win_rate_pct": round(float(sp.wf_m5_oos_wr if sp else meta_s.get("win_rate_pct", 60.0)), 1),
                    "profit_factor": round(float(sp.wf_m5_oos_pf if sp else meta_s.get("profit_factor", 1.5)), 2),
                    "digits": dig,
                    "entry_price": round(entry_p, dig),
                    "sl_price": sl_p,
                    "tp1_price": tp1_p,
                    "tp2_price": tp2_p,
                    "rr_ratio": round(tp2_d / max(sl_d, 1e-9), 2),
                    "lot_size": stepped_lot,
                    "risk_usd": est_risk,
                    "tp1_usd": est_tp1,
                    "tp2_usd": est_tp2,
                    "be_trigger_r": be_r,
                    "mtf": {
                        "htf": "UP" if htf_bull else "DN",
                        "m5": "UP" if m5_bull else "DN",
                        "ltf": "UP" if ltf_bull else "DN",
                        "aligned": align_cnt,
                    },
                    "regime": str(row_s.get("regime", "RANGING")),
                }
            )

        # Build Alpha Arena live 6-family leaderboard across active MT5 symbols
        arena_buckets: dict[str, list[dict[str, Any]]] = {}
        for m_sym, m_data in self.backtest_meta.items():
            for lb_row in m_data.get("leaderboard", []):
                aname = str(lb_row.get("alpha_name", ""))
                if aname:
                    arena_buckets.setdefault(aname, []).append({**lb_row, "symbol": m_sym})
        alpha_arena: list[dict[str, Any]] = []
        for aname, items in arena_buckets.items():
            active_items = [x for x in items if int(x.get("trades", 0)) > 0] or items
            avg_wr = round(float(np.mean([float(x.get("win_rate_pct", 0.0)) for x in active_items])), 1)
            avg_oos = round(float(np.mean([float(x.get("oos_win_rate_pct", 0.0)) for x in active_items])), 1)
            avg_pf = round(float(np.mean([float(x.get("profit_factor", 0.0)) for x in active_items])), 2)
            avg_ret = round(float(np.mean([float(x.get("return_pct", 0.0)) for x in active_items])), 2)
            avg_dd = round(float(np.mean([float(x.get("max_dd_pct", 0.0)) for x in active_items])), 2)
            wins_cnt = sum(1 for x in items if x.get("is_champion"))
            alpha_arena.append(
                {
                    "alpha_name": aname,
                    "avg_win_rate": avg_wr,
                    "avg_oos_wr": avg_oos,
                    "avg_pf": avg_pf,
                    "avg_return_pct": avg_ret,
                    "avg_max_dd": avg_dd,
                    "champion_count": wins_cnt,
                    "symbols_tested": len(items),
                    "is_pinned": self.alpha_pin == aname,
                }
            )
        alpha_arena.sort(key=lambda x: (x["champion_count"], x["avg_oos_wr"], x["avg_pf"]), reverse=True)

        mf = self.swarm_state.get("microfish", {})
        f_prof = get_symbol_profile(fsym)
        f_alpha = self.alpha_pin if self.alpha_pin != "AUTO" else str(fmeta.get("alpha_name", "Kalman_RSI2_MeanRev"))
        f_wr = float(fmeta.get("win_rate_pct", evolved_avg_wr))
        f_reg = str(mf.get("regime", "RANGING"))
        f_kalz = float(mf.get("kalman_z", 0.0))
        f_ofi = float(mf.get("ofi", 0.0))
        f_score = float(mf.get("consensus_score", 50.0))
        f_dir = str(mf.get("consensus_direction", "UP"))
        eff_be_r = f_prof.be_trigger_r if f_prof else compounding["be_trigger_r"]
        eff_tr_r = f_prof.trail_trigger_r if f_prof else compounding["trail_trigger_r"]
        eff_tr_atr = f_prof.trail_atr_mult if f_prof else compounding["trail_atr_mult"]
        eff_sl_atr = f_prof.sl_atr_mult if f_prof else self.config.risk.sl_atr_mult
        eff_tp_atr = f_prof.tp_atr_mult if f_prof else self.config.risk.tp_atr_mult

        sw = self.compounder.get_block_switches()
        trading_blocks = [
            {
                "id": "feed",
                "step": "01",
                "title_zh": "MT5 逐笔数据源",
                "title_en": "MT5 TICK STREAM",
                "status": "ACTIVE" if self.mt5.connected else "VETO",
                "toggleable": False,
                "enabled": self.mt5.connected,
                "val": f"{fsym} · {fper}",
                "sub": f"{round(float(self.terminal_info.get('connection', {}).get('ping_microseconds') or 0)/1000.0, 1)}ms · {len(self.active_symbols)} pairs",
            },
            {
                "id": "mtf_gate",
                "step": "02",
                "title_zh": "多周期共振 & 时段",
                "title_en": "MTF CONFLUENCE",
                "status": (
                    "VETO"
                    if sess["rollover_blackout"]
                    else ("ACTIVE" if sw["mtf_gate"] else "PASS")
                ),
                "toggleable": True,
                "enabled": sw["mtf_gate"],
                "val": f"{f_reg} · {sess['session_id']}",
                "sub": f"KER {mf.get('ker', 0)} · CHOP {mf.get('chop', 50)}",
            },
            {
                "id": "alpha",
                "step": "03",
                "title_zh": "高胜率策略核",
                "title_en": "CHAMPION ALPHA",
                "status": "ACTIVE" if f_score >= self.compounder.profile.entry_score_min else "PASS",
                "toggleable": False,
                "enabled": True,
                "val": f"{f_alpha.replace('_', ' ')[:18]}",
                "sub": f"WR {f_wr:.1f}% · KalZ {f_kalz:+.2f} · OFI {f_ofi:+.2f}",
            },
            {
                "id": "news_shield",
                "step": "04",
                "title_zh": "新闻波动 & 成本盾",
                "title_en": "NEWS & COST SHIELD",
                "status": "VETO" if (shield["blocked"] or self.guard.kill_switch) else ("ACTIVE" if sw["news_shield"] else "PASS"),
                "toggleable": True,
                "enabled": sw["news_shield"],
                "val": shield["severity"],
                "sub": f"ATR {f_atr_ratio:.1f}x · TP >= 3x Cost",
            },
            {
                "id": "anti_martingale",
                "step": "05",
                "title_zh": "反马丁复利 & 分批保本",
                "title_en": "STREAK KELLY + BE",
                "status": "VETO" if compounding["gear"] == "HALT" else ("ACTIVE" if sw["anti_martingale"] else "PASS"),
                "toggleable": True,
                "enabled": sw["anti_martingale"],
                "val": f"{compounding['effective_risk_pct']}% (${compounding['risk_per_trade_usd']}) · {compounding['streak_mult']}x",
                "sub": f"+{eff_be_r}R 50%TP1+BE · {eff_tr_atr}ATR Trail",
            },
            {
                "id": "exec",
                "step": "06",
                "title_zh": "MT5 实盘直连路由",
                "title_en": "MT5 LIVE ROUTER",
                "status": "ACTIVE" if self.executor.mode == "live" else "PASS",
                "toggleable": False,
                "enabled": self.executor.mode == "live",
                "val": f"{self.executor.mode.upper()} · {len(acct['open_mt5_positions'])} OPEN",
                "sub": f"Target ${compounding['next_milestone_usd']:,.0f} ({compounding['progress_pct']}%)",
            },
        ]

        tuned_tag_zh = (
            f"★ 专项调优已激活（OOS胜率 {f_prof.wf_m5_oos_wr}% · PF {f_prof.wf_m5_oos_pf} · SL {eff_sl_atr}/TP {eff_tp_atr}ATR）"
            if f_prof
            else ""
        )
        tuned_tag_en = (
            f"★ TUNED PROFILE ACTIVE (OOS WR {f_prof.wf_m5_oos_wr}% · PF {f_prof.wf_m5_oos_pf} · SL {eff_sl_atr}/TP {eff_tp_atr}ATR) "
            if f_prof
            else ""
        )
        ai_rationale = {
            "zh": (
                f"[{fsym} {fper}] {tuned_tag_zh} 当前市场判定为【{'趋势延续' if f_reg == 'TRENDING' else '震荡均值回归'}】"
                f"（KER={mf.get('ker', 0)}, CHOP={mf.get('chop', 50)}），冠军策略 {f_alpha}（样本胜率 {f_wr:.1f}%）"
                f"检测到 Kalman 偏离 {f_kalz:+.2f}σ、订单流 OFI {f_ofi:+.2f}，综合评分 {f_score:.0f}/100 ({f_dir})。"
                f"复利档位【{compounding['profile_zh']} / {compounding['gear_zh']}】单笔风险锁定 ${compounding['risk_per_trade_usd']}，"
                f"盈利达 +{eff_be_r}R 自动移损保本，达 +{eff_tr_r}R 开启 {eff_tr_atr}×ATR 追踪放大盈亏比。"
            ),
            "en": (
                f"[{fsym} {fper}] {tuned_tag_en}Regime classified as [{f_reg}] (KER={mf.get('ker', 0)}, CHOP={mf.get('chop', 50)}). "
                f"Champion Alpha {f_alpha} (WR {f_wr:.1f}%) reads Kalman Z={f_kalz:+.2f}σ & tick OFI={f_ofi:+.2f}, "
                f"composite score {f_score:.0f}/100 ({f_dir}). Profile [{compounding['profile_en']} / {compounding['gear_en']}] "
                f"caps risk at ${compounding['risk_per_trade_usd']}/trade with auto Break-Even at +{eff_be_r}R & {eff_tr_atr}×ATR trailing."
            ),
        }

        return {
            "header": {
                "title": "GROK // TRADING SYSTEM",
                "focus_symbol": fsym,
                "focus_short": short_symbol_label(fsym),
                "focus_price": round(fprice, fdigits),
                "focus_digits": fdigits,
                "focus_period": fper,
                "is_subminute": is_subminute_period(fper),
                "period_override": self.focus_period_override or "AUTO",
                "alpha_pin": self.alpha_pin,
                "focus_alpha": self.alpha_pin if self.alpha_pin != "AUTO" else str(fmeta.get("alpha_name", "Kalman_RSI2_MeanRev")),
                "focus_alpha_wr": float(fmeta.get("win_rate_pct", evolved_avg_wr)),
                "focus_tuned": f_prof.to_dict() if f_prof else None,
                "tuned_symbols": list(SYMBOL_TUNING_PROFILES.keys()),
                "active_symbols": self.active_symbols,
                "active_count": len(self.active_symbols),
                "open_charts_count": len(self.mt5.open_charts),
                "symbol_periods": {s: self.symbol_periods.get(s, "M5") for s in self.active_symbols},
                "data_source": "MT5 MCP",
                "scan_count": self.scan_count,
                "best_edge_cents": round(float(top_sig.get("edge_cents") or edge_cur.get("edge_cents") or 0.0), 2),
                "model_prob": round(float(top_sig.get("model_prob") or edge_cur.get("model_prob") or 0.5), 3),
                "cycle_num": cycle_num,
                "cycle_countdown": f"{rem_m}:{rem_s:02d}",
                "utc_time": now.strftime("%H:%M:%S UTC"),
                "mode": self.executor.mode,
                "kill_switch": self.guard.kill_switch,
                "backtest_passed": self.guard.backtest_passed,
                "mt5_connected": self.mt5.connected,
                "mt5_server": self.account_info.get("server", "Disconnected"),
                "mt5_equity": round(float(self.account_info.get("equity") or 0.0), 2),
                "mt5_account_type": self.account_info.get("type", ""),
                "experts_trade_allowed": bool(self.terminal_info.get("experts_trade_allowed", False)),
            },
            "live_feed": live_feed,
            "wallet": {
                "mode": self.executor.mode.upper(),
                "mt5_balance": acct["mt5_balance"],
                "mt5_equity": acct["mt5_equity"],
                "mt5_margin_free": acct["mt5_margin_free"],
                "mt5_floating_pnl": acct["mt5_floating_pnl"],
                "mt5_history_pnl": hist_mt5_pnl,
                "drawdown_pct": acct["drawdown_pct"],
                "sharpe": self.quantstats_metrics.get("sharpe", 0.0),
                "win_rate_pct": evolved_avg_wr,
                "max_dd_pct": self.quantstats_metrics.get("max_drawdown_pct", 0.0),
                "equity_sparkline": self.store.get_equity_series(limit=40),
                "outcomes_matrix": outcomes,
            },
            "entanglement_map": self.entanglement_map,
            "microfish": self.swarm_state.get("microfish", {}),
            "watch_river": self.feeds.get_watch_river(fsym),
            "edge_oscillator": self.swarm_state.get("edge_oscillator", {}),
            "monte_carlo": self.swarm_state.get("monte_carlo", {}),
            "score_ladder": self.swarm_state.get("score_ladder", []),
            "score_mix": {"bands": bands, "stream": last_90[-60:]},
            "trade_tape": {
                "stream": self.feeds.get_trade_tape(fsym),
                "open_mt5_positions": acct["open_mt5_positions"],
            },
            "agent_log": self.store.get_agent_logs(limit=40),
            "compounding": compounding,
            "session": sess,
            "news_shield": shield,
            "trading_blocks": trading_blocks,
            "sniper_cards": sniper_cards,
            "alpha_arena": alpha_arena,
            "ai_rationale": ai_rationale,
            "skfolio": self.skfolio_result,
            "quantstats": self.quantstats_metrics,
            "alpha_meta": self.backtest_meta.get(fsym, {}),
            "tuned_profiles": list_symbol_profiles(),
            "backtests": self.store.get_latest_backtest_runs(),
            "quotes": {s: self.quotes.get(s, {}) for s in self.active_symbols},
            "kronos_live": dict(self.kronos_live_meta),
            "ict_summary": self.ict_summaries.get(fsym),
        }
