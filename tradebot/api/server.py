from __future__ import annotations

import asyncio
import logging
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from tradebot.config import REPORTS_DIR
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
    try:
        yield
    finally:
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
async def api_candles(symbol: str, period: str | None = None, limit: int = 220) -> dict[str, Any]:
    return await orchestrator.get_candles_payload(
        symbol, period=period, limit=max(20, min(limit, 600))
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
