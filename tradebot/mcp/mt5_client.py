from __future__ import annotations

import asyncio
import json
import logging
import math
import time
from datetime import datetime, timedelta, timezone
from typing import Any

import httpx

from tradebot.config import (
    MCPServerConfig,
    is_subminute_period,
    period_seconds,
    period_to_lookback_hours,
)
from tradebot.feeds.tick_bars import TickBarEngine

logger = logging.getLogger(__name__)


class MT5MCPError(RuntimeError):
    """Raised when an MT5 MCP RPC call fails."""


def _latest_finite(values: list[Any]) -> float | None:
    for v in reversed(values):
        if isinstance(v, (int, float)) and math.isfinite(v) and abs(v) < 1e15:
            return float(v)
    return None


class MT5MCPClient:
    """Async Streamable-HTTP client for MetaTrader 5 MCP (terminal + optional metaeditor).

    CRITICAL: Uses trust_env=False so system proxy variables never intercept 127.0.0.1.
    Always runs the mandatory initialize -> notifications/initialized -> get_workspace_info
    pre-flight sequence before any other tool call.
    """

    def __init__(
        self,
        terminal_cfg: MCPServerConfig,
        metaeditor_cfg: MCPServerConfig | None = None,
    ) -> None:
        self.terminal_cfg = terminal_cfg
        self.metaeditor_cfg = metaeditor_cfg
        self._client = httpx.AsyncClient(trust_env=False, timeout=15.0)
        self._session_lock = asyncio.Lock()
        self._session_id: str | None = None
        self._req_id = 0
        self._initialized = False
        self.connected = False
        self.metaeditor_online = False
        self.workspace_info: dict[str, Any] = {}
        self.symbol_specs: dict[str, dict[str, Any]] = {}
        self.catalog_symbols: list[dict[str, Any]] = []
        self.open_charts: list[dict[str, Any]] = []
        self.open_chart_by_symbol: dict[str, dict[str, Any]] = {}
        self._custom_ind_cache: dict[str, tuple[float, dict[str, float | None]]] = {}
        self._usd_unit_cache: dict[str, float] = {}
        self._subscribed_books: set[str] = set()
        self.tick_engine = TickBarEngine()
        self.last_error: str | None = None
        self.last_server_time: datetime | None = None

    def _next_id(self) -> int:
        self._req_id += 1
        return self._req_id

    def _build_headers(self, cfg: MCPServerConfig, session_id: str | None = None) -> dict[str, str]:
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        }
        headers.update(cfg.headers)
        if session_id:
            headers["Mcp-Session-Id"] = session_id
        return headers

    @staticmethod
    def _decode_rpc_body(resp: httpx.Response) -> dict[str, Any]:
        ctype = resp.headers.get("content-type", "")
        text = resp.text.strip()
        if not text:
            return {}
        if "text/event-stream" in ctype or text.startswith("data:") or text.startswith("event:"):
            last_obj: dict[str, Any] = {}
            for line in text.splitlines():
                if line.startswith("data:"):
                    payload = line[5:].strip()
                    if payload:
                        try:
                            last_obj = json.loads(payload)
                        except json.JSONDecodeError:
                            pass
            return last_obj
        return resp.json()

    @staticmethod
    def _extract_tool_payload(rpc_resp: dict[str, Any]) -> Any:
        if "error" in rpc_resp:
            raise MT5MCPError(f"MCP RPC error: {rpc_resp['error']}")
        result = rpc_resp.get("result", {})
        if isinstance(result, dict):
            if result.get("isError"):
                content = result.get("content", [])
                err_txt = content[0].get("text", str(result)) if content else str(result)
                return {"ok": False, "error": err_txt, "is_error": True}
            if "structuredContent" in result and result["structuredContent"] is not None:
                return result["structuredContent"]
            content = result.get("content", [])
            if content and isinstance(content, list):
                txt = content[0].get("text", "")
                if isinstance(txt, str):
                    try:
                        return json.loads(txt)
                    except json.JSONDecodeError:
                        return txt
        return result

    async def probe_metaeditor(self) -> bool:
        if not self.metaeditor_cfg:
            self.metaeditor_online = False
            return False
        try:
            payload = {
                "jsonrpc": "2.0",
                "id": self._next_id(),
                "method": "initialize",
                "params": {
                    "protocolVersion": "2025-06-18",
                    "capabilities": {},
                    "clientInfo": {"name": "grok-tradebot", "version": "1.0.0"},
                },
            }
            resp = await self._client.post(
                self.metaeditor_cfg.url,
                headers=self._build_headers(self.metaeditor_cfg),
                json=payload,
                timeout=3.0,
            )
            self.metaeditor_online = resp.status_code == 200
        except Exception:
            self.metaeditor_online = False
        return self.metaeditor_online

    async def connect(self, force: bool = False) -> dict[str, Any]:
        async with self._session_lock:
            if self._initialized and self.connected and not force:
                return self.workspace_info

            init_payload = {
                "jsonrpc": "2.0",
                "id": self._next_id(),
                "method": "initialize",
                "params": {
                    "protocolVersion": "2025-06-18",
                    "capabilities": {},
                    "clientInfo": {"name": "grok-tradebot", "version": "1.0.0"},
                },
            }
            try:
                resp = await self._client.post(
                    self.terminal_cfg.url,
                    headers=self._build_headers(self.terminal_cfg),
                    json=init_payload,
                )
                resp.raise_for_status()
                self._session_id = resp.headers.get("Mcp-Session-Id") or resp.headers.get(
                    "mcp-session-id"
                )
                try:
                    await self._client.post(
                        self.terminal_cfg.url,
                        headers=self._build_headers(self.terminal_cfg, self._session_id),
                        json={"jsonrpc": "2.0", "method": "notifications/initialized"},
                        timeout=5.0,
                    )
                except Exception:
                    pass

                # Mandatory pre-flight step: get_workspace_info
                ws_resp = await self._client.post(
                    self.terminal_cfg.url,
                    headers=self._build_headers(self.terminal_cfg, self._session_id),
                    json={
                        "jsonrpc": "2.0",
                        "id": self._next_id(),
                        "method": "tools/call",
                        "params": {"name": "get_workspace_info", "arguments": {}},
                    },
                )
                ws_resp.raise_for_status()
                self.workspace_info = self._extract_tool_payload(self._decode_rpc_body(ws_resp))
                self._initialized = True
                self.connected = True
                self.last_error = None
            except Exception as exc:
                self.connected = False
                self._initialized = False
                self.last_error = str(exc)
                raise MT5MCPError(f"Failed to initialize MT5 terminal MCP: {exc}") from exc

        await self.probe_metaeditor()
        return self.workspace_info

    async def call_tool(self, name: str, arguments: dict[str, Any] | None = None) -> Any:
        if not self._initialized:
            await self.connect()

        args = arguments or {}
        for attempt in range(2):
            try:
                resp = await self._client.post(
                    self.terminal_cfg.url,
                    headers=self._build_headers(self.terminal_cfg, self._session_id),
                    json={
                        "jsonrpc": "2.0",
                        "id": self._next_id(),
                        "method": "tools/call",
                        "params": {"name": name, "arguments": args},
                    },
                )
                if resp.status_code in (400, 401, 404) and attempt == 0:
                    await self.connect(force=True)
                    continue
                resp.raise_for_status()
                body = self._decode_rpc_body(resp)
                if "error" in body and attempt == 0:
                    await self.connect(force=True)
                    continue
                self.connected = True
                self.last_error = None
                return self._extract_tool_payload(body)
            except Exception as exc:
                self.last_error = str(exc)
                if attempt == 0:
                    try:
                        await self.connect(force=True)
                        continue
                    except Exception:
                        pass
                raise MT5MCPError(f"MT5 MCP tool '{name}' failed: {exc}") from exc

        raise MT5MCPError(f"MT5 MCP tool '{name}' failed after retry")

    async def get_server_time(self) -> datetime:
        data = await self.call_tool("get_time_information", {})
        if isinstance(data, dict):
            raw = data.get("trade_server_last_known_time") or data.get("utc_time")
            if isinstance(raw, str) and raw:
                clean = raw.rstrip("Z").split(".")[0]
                try:
                    dt = datetime.fromisoformat(clean)
                    self.last_server_time = dt
                    return dt
                except ValueError:
                    pass
        dt = datetime.now(timezone.utc).replace(tzinfo=None)
        self.last_server_time = dt
        return dt

    async def list_open_charts(self) -> list[dict[str, Any]]:
        """Discover all currently open charts in the user's MT5 terminal."""
        resp = await self.call_tool("list_open_charts", {})
        charts_raw = resp.get("charts", []) if isinstance(resp, dict) else []
        parsed: list[dict[str, Any]] = []
        by_sym: dict[str, dict[str, Any]] = {}
        for ch in charts_raw:
            if not isinstance(ch, dict):
                continue
            sym = str(ch.get("symbol") or "").strip()
            if not sym:
                continue
            inds = []
            for ind in ch.get("indicators", []):
                if isinstance(ind, dict):
                    inds.append(
                        {
                            "window": int(ind.get("window", 0)),
                            "short_name": str(ind.get("short_name", "")),
                            "name": str(ind.get("name", "")),
                        }
                    )
            entry = {
                "chart_id": str(ch.get("chart_id", "")),
                "symbol": sym,
                "period": str(ch.get("period", "M5")).upper(),
                "description": str(ch.get("description", sym)),
                "digits": int(ch.get("digits", 2)),
                "indicators": inds,
                "indicator_names": [i["short_name"] for i in inds if i["short_name"]],
            }
            parsed.append(entry)
            if sym not in by_sym:
                by_sym[sym] = entry
        self.open_charts = parsed
        self.open_chart_by_symbol = by_sym
        return parsed

    async def get_chart_custom_indicators(
        self, symbol: str, ttl_seconds: float = 15.0
    ) -> dict[str, float | None]:
        """Read live SuperTrend & 筹码峰 (ChipPeak) levels from the user's open MT5 chart."""
        now = time.time()
        cached = self._custom_ind_cache.get(symbol)
        if cached and (now - cached[0]) < ttl_seconds:
            return cached[1]

        out: dict[str, float | None] = {"supertrend": None, "chip_peak": None}
        chart = self.open_chart_by_symbol.get(symbol)
        if not chart:
            return out

        chart_id = chart["chart_id"]
        ind_list = chart.get("indicators", [])

        for ind in ind_list:
            sname = ind.get("short_name", "")
            win = int(ind.get("window", 0))
            if sname == "SuperTrend" and out["supertrend"] is None:
                try:
                    st = await self.call_tool(
                        "chart_get_indicator_state",
                        {"chart_id": chart_id, "window": win, "short_name": sname},
                    )
                    bufs = st.get("state", {}).get("indicator", {}).get("buffers", [])
                    # Prefer buffer 2 (line), fallback to 0/1
                    for b_idx in (2, 0, 1):
                        match = next((b for b in bufs if b.get("buffer_index") == b_idx), None)
                        if match:
                            val = _latest_finite(match.get("values", []))
                            if val is not None:
                                out["supertrend"] = round(val, int(chart.get("digits", 4)))
                                break
                except Exception as exc:
                    logger.debug("SuperTrend read skipped for %s: %s", symbol, exc)
            elif sname == "筹码峰" and out["chip_peak"] is None:
                try:
                    st = await self.call_tool(
                        "chart_get_indicator_state",
                        {"chart_id": chart_id, "window": win, "short_name": sname},
                    )
                    bufs = st.get("state", {}).get("indicator", {}).get("buffers", [])
                    if bufs:
                        val = _latest_finite(bufs[0].get("values", []))
                        if val is not None:
                            out["chip_peak"] = round(val, int(chart.get("digits", 4)))
                except Exception as exc:
                    logger.debug("ChipPeak read skipped for %s: %s", symbol, exc)

        self._custom_ind_cache[symbol] = (now, out)
        return out

    async def get_catalog_symbols(self, force: bool = False) -> list[dict[str, Any]]:
        if self.catalog_symbols and not force:
            return self.catalog_symbols
        resp = await self.call_tool(
            "get_marketwatch_symbols", {"include_hidden": True, "limit": 2000}
        )
        raw = resp.get("symbols", []) if isinstance(resp, dict) else []
        out = []
        for s in raw:
            if not isinstance(s, dict) or not s.get("symbol"):
                continue
            out.append(
                {
                    "symbol": str(s["symbol"]),
                    "category": str(s.get("category", "")),
                    "description": str(s.get("description", "")),
                    "selected": bool(s.get("selected", False)),
                    "digits": int(s.get("digits", 2)),
                    "volume_min": float(s.get("volume_min") or 0.01),
                    "contract_size": float(s.get("contract_size") or 1.0),
                    "currency_profit": str(s.get("currency_profit", "USD")),
                }
            )
        self.catalog_symbols = out
        return out

    async def ensure_symbol_visible(self, symbol: str) -> bool:
        """Add a symbol to MT5 Market Watch if not already visible."""
        if symbol in self.symbol_specs:
            return True
        try:
            await self.call_tool("add_marketwatch_symbol", {"symbol": symbol, "show": True})
            await self.get_quotes()
            return symbol in self.symbol_specs
        except Exception as exc:
            logger.warning("Could not add %s to Market Watch: %s", symbol, exc)
            return False

    async def get_usd_unit_value(self, symbol: str, mid_price: float) -> float:
        """Exact broker-computed USD PnL per 1.0 price unit per 1.0 lot via trade_order_calc_profit."""
        if symbol in self._usd_unit_cache and self._usd_unit_cache[symbol] > 0:
            return self._usd_unit_cache[symbol]
        spec = self.symbol_specs.get(symbol, {})
        fallback = float(spec.get("contract_size") or 1.0)
        if not self.connected or mid_price <= 0:
            return fallback
        point = float(spec.get("point") or 0.01)
        step = max(mid_price * 0.001, point * 10.0)
        try:
            res = await self.calc_profit(symbol, "buy", 1.0, mid_price, mid_price + step)
            if res.get("ok") and "profit" in res:
                prof = abs(float(res["profit"]))
                if math.isfinite(prof) and prof > 0:
                    val = prof / step
                    self._usd_unit_cache[symbol] = val
                    return val
        except Exception:
            pass
        self._usd_unit_cache[symbol] = fallback
        return fallback

    def get_cached_usd_unit_value(self, symbol: str) -> float:
        if symbol in self._usd_unit_cache and self._usd_unit_cache[symbol] > 0:
            return self._usd_unit_cache[symbol]
        return float(self.symbol_specs.get(symbol, {}).get("contract_size") or 1.0)

    async def get_account_and_terminal(self) -> dict[str, Any]:
        acct_data = await self.call_tool("get_trading_account_info", {})
        if not isinstance(acct_data, dict):
            return {"account": {}, "terminal": {}}
        return acct_data

    async def get_quotes(self, symbols: list[str] | None = None) -> dict[str, dict[str, Any]]:
        vis_resp = await self.call_tool(
            "get_marketwatch_symbols", {"include_hidden": False, "limit": 300}
        )
        vis_list = vis_resp.get("symbols", []) if isinstance(vis_resp, dict) else []
        out: dict[str, dict[str, Any]] = {}
        target_set = set(symbols) if symbols else None
        for item in vis_list:
            if not isinstance(item, dict):
                continue
            sym = item.get("symbol")
            if not sym:
                continue
            self.symbol_specs[sym] = item
            if target_set is None or sym in target_set:
                bid = float(item.get("bid") or 0.0)
                ask = float(item.get("ask") or bid)
                mid = (bid + ask) / 2.0 if bid and ask else bid or ask
                out[sym] = {
                    "symbol": sym,
                    "bid": bid,
                    "ask": ask,
                    "mid": mid,
                    "spread": max(0.0, ask - bid),
                    "digits": int(item.get("digits") or 2),
                    "point": float(item.get("point") or 0.01),
                    "contract_size": float(item.get("contract_size") or 1.0),
                    "currency_profit": str(item.get("currency_profit") or "USD"),
                    "volume_min": float(item.get("volume_min") or 0.01),
                    "volume_max": float(item.get("volume_max") or 200.0),
                    "volume_step": float(item.get("volume_step") or 0.01),
                    "bid_high": float(item.get("bid_high") or mid),
                    "bid_low": float(item.get("bid_low") or mid),
                    "price_open": float(item.get("price_open") or mid),
                    "update_time": item.get("update_time", ""),
                    "category": item.get("category", ""),
                    "description": item.get("description", sym),
                }
        return out

    async def get_tick_bars(
        self,
        symbol: str,
        seconds: int = 15,
        lookback_minutes: int = 150,
        limit: int = 420,
    ) -> list[dict[str, Any]]:
        """Fetch/incrementally update MT5 millisecond ticks and aggregate into S5/S15/S30 bars."""
        now_srv = await self.get_server_time()
        last_dt = self.tick_engine.get_last_timestamp(symbol)
        if not self.tick_engine.has_history(symbol) or last_dt is None:
            dt_from = (now_srv - timedelta(minutes=lookback_minutes)).strftime("%Y-%m-%dT%H:%M:%S")
            fetch_limit = 75000
        else:
            # Incremental fetch: only pull ticks since last cached tick - 3s overlap
            dt_from = (last_dt - timedelta(seconds=3)).strftime("%Y-%m-%dT%H:%M:%S")
            fetch_limit = 8000
        dt_to = (now_srv + timedelta(minutes=2)).strftime("%Y-%m-%dT%H:%M:%S")
        resp = await self.call_tool(
            "get_chart_ticks_history",
            {
                "symbol": symbol,
                "datetime_from": dt_from,
                "datetime_to": dt_to,
                "limit": fetch_limit,
            },
        )
        raw = resp.get("history", []) if isinstance(resp, dict) else []
        ticks = []
        for row in raw:
            bid = float(row.get("bid") or 0.0)
            ask = float(row.get("ask") or bid)
            if bid <= 0:
                continue
            ticks.append(
                {
                    "time_ms": str(row.get("time_ms") or row.get("time") or ""),
                    "bid": bid,
                    "ask": ask,
                    "mid": (bid + ask) / 2.0,
                    "spread": max(0.0, ask - bid),
                }
            )
        self.tick_engine.ingest_ticks(symbol, ticks)
        return self.tick_engine.build_bars_list(symbol, seconds=seconds, limit=limit)

    async def get_candles(
        self,
        symbol: str,
        period: str = "M5",
        lookback_hours: int | None = None,
        limit: int = 600,
    ) -> list[dict[str, Any]]:
        per_u = period.upper()
        if is_subminute_period(per_u):
            sec = period_seconds(per_u)
            mins = (lookback_hours * 60) if lookback_hours is not None else (120 if sec <= 5 else 180)
            return await self.get_tick_bars(symbol, seconds=sec, lookback_minutes=mins, limit=limit)

        now_srv = await self.get_server_time()
        hrs = lookback_hours if lookback_hours is not None else period_to_lookback_hours(per_u)
        dt_from = (now_srv - timedelta(hours=hrs)).strftime("%Y-%m-%dT%H:%M:%S")
        dt_to = (now_srv + timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%S")
        resp = await self.call_tool(
            "get_chart_history",
            {
                "symbol": symbol,
                "period": per_u,
                "datetime_from": dt_from,
                "datetime_to": dt_to,
                "limit": limit,
            },
        )
        history = resp.get("history", []) if isinstance(resp, dict) else []
        bars: list[dict[str, Any]] = []
        for row in history:
            t_str = str(row.get("time", "")).rstrip("Z")
            try:
                dt = datetime.fromisoformat(t_str).replace(tzinfo=timezone.utc)
                ts = int(dt.timestamp())
            except ValueError:
                continue
            bars.append(
                {
                    "time": t_str,
                    "ts": ts,
                    "open": float(row["open"]),
                    "high": float(row["high"]),
                    "low": float(row["low"]),
                    "close": float(row["close"]),
                    "volume": float(row.get("tick_volume") or row.get("real_volume") or 1.0),
                }
            )
        bars.sort(key=lambda x: x["ts"])
        return bars

    async def get_recent_ticks(
        self,
        symbol: str,
        lookback_seconds: int = 120,
        limit: int = 400,
    ) -> list[dict[str, Any]]:
        now_srv = self.last_server_time or await self.get_server_time()
        dt_from = (now_srv - timedelta(seconds=lookback_seconds)).strftime("%Y-%m-%dT%H:%M:%S")
        dt_to = (now_srv + timedelta(minutes=5)).strftime("%Y-%m-%dT%H:%M:%S")
        resp = await self.call_tool(
            "get_chart_ticks_history",
            {
                "symbol": symbol,
                "datetime_from": dt_from,
                "datetime_to": dt_to,
                "limit": limit,
            },
        )
        history = resp.get("history", []) if isinstance(resp, dict) else []
        ticks: list[dict[str, Any]] = []
        for row in history[-limit:]:
            bid = float(row.get("bid") or 0.0)
            ask = float(row.get("ask") or bid)
            if bid <= 0:
                continue
            ticks.append(
                {
                    "time_ms": str(row.get("time_ms") or row.get("time") or ""),
                    "bid": bid,
                    "ask": ask,
                    "mid": (bid + ask) / 2.0,
                    "spread": max(0.0, ask - bid),
                }
            )
        return ticks

    async def get_orderbook(self, symbol: str) -> dict[str, Any]:
        if symbol not in self._subscribed_books:
            try:
                await self.call_tool("market_book_subscribe", {"symbol": symbol})
                self._subscribed_books.add(symbol)
            except Exception:
                return {"ok": False, "bids": [], "asks": []}
        try:
            resp = await self.call_tool("market_book_get", {"symbol": symbol})
            if isinstance(resp, dict):
                return resp
        except Exception:
            pass
        return {"ok": False, "bids": [], "asks": []}

    async def get_open_positions(self, symbol: str | None = None) -> dict[str, Any]:
        args: dict[str, Any] = {"include_orders": True}
        if symbol:
            args["symbol"] = symbol
        resp = await self.call_tool("get_trading_open_positions", args)
        return resp if isinstance(resp, dict) else {"positions": [], "orders": []}

    async def get_history_positions(self, days: int = 365, limit: int = 100) -> list[dict[str, Any]]:
        now_srv = self.last_server_time or await self.get_server_time()
        dt_from = (now_srv - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%S")
        dt_to = (now_srv + timedelta(days=1)).strftime("%Y-%m-%dT%H:%M:%S")
        resp = await self.call_tool(
            "get_trading_history_positions",
            {"datetime_from": dt_from, "datetime_to": dt_to, "limit": limit},
        )
        if isinstance(resp, dict):
            return list(resp.get("positions", []))
        return []

    async def calc_margin(
        self, symbol: str, side: str, volume: float, price: float
    ) -> dict[str, Any]:
        resp = await self.call_tool(
            "trade_order_calc_margin",
            {"symbol": symbol, "type": side.lower(), "volume": float(volume), "price": float(price)},
        )
        return resp if isinstance(resp, dict) else {"ok": False, "raw": resp}

    async def calc_profit(
        self, symbol: str, side: str, volume: float, price_open: float, price_close: float
    ) -> dict[str, Any]:
        resp = await self.call_tool(
            "trade_order_calc_profit",
            {
                "symbol": symbol,
                "type": side.lower(),
                "volume": float(volume),
                "price_open": float(price_open),
                "price_close": float(price_close),
            },
        )
        return resp if isinstance(resp, dict) else {"ok": False, "raw": resp}

    async def check_market_order(
        self,
        symbol: str,
        side: str,
        volume: float,
        sl: float | None = None,
        tp: float | None = None,
    ) -> dict[str, Any]:
        args: dict[str, Any] = {
            "symbol": symbol,
            "type": side.lower(),
            "volume": float(volume),
        }
        if sl is not None:
            args["sl"] = float(sl)
        if tp is not None:
            args["tp"] = float(tp)
        resp = await self.call_tool("trade_check_market_order", args)
        if isinstance(resp, dict):
            return resp
        return {"ok": False, "error": str(resp)}

    async def send_market_order(
        self,
        symbol: str,
        side: str,
        volume: float,
        sl: float | None = None,
        tp: float | None = None,
        comment: str = "GROK_BOT",
    ) -> dict[str, Any]:
        args: dict[str, Any] = {
            "symbol": symbol,
            "type": side.lower(),
            "volume": float(volume),
            "comment": comment,
        }
        if sl is not None:
            args["sl"] = float(sl)
        if tp is not None:
            args["tp"] = float(tp)
        resp = await self.call_tool("trade_send_market_order", args)
        if isinstance(resp, dict):
            return resp
        return {"ok": False, "error": str(resp)}

    async def modify_sl_tp(
        self,
        symbol: str,
        position_ticket: int,
        sl: float | None = None,
        tp: float | None = None,
    ) -> dict[str, Any]:
        args: dict[str, Any] = {"symbol": symbol, "position_ticket": int(position_ticket)}
        if sl is not None:
            args["sl"] = float(sl)
        if tp is not None:
            args["tp"] = float(tp)
        resp = await self.call_tool("trade_modify_sl_tp", args)
        return resp if isinstance(resp, dict) else {"ok": False, "error": str(resp)}

    async def close_position(self, symbol: str, position_ticket: int) -> dict[str, Any]:
        resp = await self.call_tool(
            "trade_close_single_position",
            {"symbol": symbol, "position_ticket": int(position_ticket)},
        )
        return resp if isinstance(resp, dict) else {"ok": False, "error": str(resp)}

    async def close(self) -> None:
        await self._client.aclose()
