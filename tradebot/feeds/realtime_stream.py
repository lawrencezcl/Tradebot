from __future__ import annotations

import math
import time
from collections import deque
from typing import Any

import ccxt

try:
    import cryptofeed  # noqa: F401

    CRYPTOFEED_AVAILABLE = True
    CRYPTOFEED_VERSION = getattr(cryptofeed, "__version__", "2.5.0")
except Exception:
    CRYPTOFEED_AVAILABLE = False
    CRYPTOFEED_VERSION = "mt5-stream"


class RealtimeFeedHub:
    """100% MT5 MCP-driven real-time tick river & trade tape aggregator.

    - When mt5_only=True (default), ZERO external exchange HTTP/WebSocket calls are made.
      All quotes, tick arrivals, bid/ask spread dynamics, synthetic tick-depth imbalance,
      WATCH RIVER 500ms buckets, and TRADE TAPE 1500ms bubbles are built strictly from
      MetaTrader 5 MCP (`get_marketwatch_symbols` + `get_chart_ticks_history`).
    - Keeps ccxt and cryptofeed packages registered in diagnostics as standby adapters.
    """

    def __init__(self, mt5_only: bool = True) -> None:
        self.mt5_only: bool = mt5_only
        self.exchange_name: str = "MT5-MCP" if mt5_only else "uninitialized"
        self.ccxt_version: str = getattr(ccxt, "__version__", "4.5")
        self.cryptofeed_available: bool = CRYPTOFEED_AVAILABLE
        self.cryptofeed_version: str = CRYPTOFEED_VERSION

        # Per-symbol rolling 500ms WATCH RIVER buckets and 1500ms TRADE TAPE streams
        self.watch_river_by_symbol: dict[str, deque[dict[str, Any]]] = {}
        self.trade_tape_by_symbol: dict[str, deque[dict[str, Any]]] = {}
        self.tick_messages_ingested: int = 0

    def get_watch_river(self, symbol: str) -> list[dict[str, Any]]:
        buf = self.watch_river_by_symbol.get(symbol)
        return list(buf) if buf else []

    def get_trade_tape(self, symbol: str) -> list[dict[str, Any]]:
        buf = self.trade_tape_by_symbol.get(symbol)
        return list(buf) if buf else []

    async def start_ws_stream(self) -> None:
        # Pure MT5 MCP data mode: no external exchange WebSocket connections
        return None

    async def stop_ws_stream(self) -> None:
        return None

    async def refresh_ccxt(self) -> dict[str, Any]:
        # Pure MT5 MCP data mode: no external CCXT polling
        return {}

    async def refresh_polymarket(self) -> list[dict[str, Any]]:
        return []

    def record_river_bucket(
        self,
        quote: dict[str, Any],
        mt5_ticks: list[dict[str, Any]],
        active_trades: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        """Build one 500ms WATCH RIVER stacked tick/depth bucket & TRADE TAPE point purely from MT5 MCP."""
        symbol = str(quote.get("symbol") or "UNKNOWN")
        river_buf = self.watch_river_by_symbol.setdefault(symbol, deque(maxlen=48))
        tape_buf = self.trade_tape_by_symbol.setdefault(symbol, deque(maxlen=60))

        now_ms = int(time.time() * 1000)
        bid = float(quote.get("bid") or 0.0)
        ask = float(quote.get("ask") or bid)
        mid = (bid + ask) / 2.0 if bid else 0.0
        spread_bps = ((ask - bid) / mid * 10000.0) if mid > 0 else 0.0

        upticks = 0
        downticks = 0
        tick_range_bps = 0.0
        if len(mt5_ticks) >= 2:
            recent = mt5_ticks[-50:]
            self.tick_messages_ingested += len(recent)
            for i in range(1, len(recent)):
                diff = recent[i]["mid"] - recent[i - 1]["mid"]
                if diff > 0:
                    upticks += 1
                elif diff < 0:
                    downticks += 1
            mids = [t["mid"] for t in recent]
            if mid > 0:
                tick_range_bps = (max(mids) - min(mids)) / mid * 10000.0

        total_ticks = max(upticks + downticks, 1)
        buy_ratio = upticks / total_ticks
        sell_ratio = downticks / total_ticks
        imbalance = round(buy_ratio - sell_ratio, 4)

        # 5 visual depth/flow layers derived purely from MT5 tick cadence, range, and spread
        tick_density = math.log1p(len(mt5_ticks)) * 4.2
        l1_bid = max(10.0, min(42.0, 14.0 + buy_ratio * 26.0))
        l2_flow = max(8.0, min(32.0, 10.0 + tick_density))
        l3_mid = max(6.0, min(28.0, 8.0 + min(tick_range_bps, 25.0) * 0.75))
        l4_ask = max(8.0, min(32.0, 12.0 + sell_ratio * 24.0))
        l5_spread = max(5.0, min(22.0, 7.0 + min(spread_bps, 12.0) * 1.1))

        bucket = {
            "symbol": symbol,
            "ts_ms": now_ms,
            "ts_label": time.strftime("%H:%M:%S", time.gmtime()),
            "bid": bid,
            "ask": ask,
            "mid": mid,
            "spread_bps": round(spread_bps, 3),
            "upticks": upticks,
            "downticks": downticks,
            "buy_vol_bucket": round(l1_bid + l2_flow, 2),
            "sell_vol_bucket": round(l4_ask + l5_spread, 2),
            "depth_imbalance": imbalance,
            "layers": [
                round(l1_bid, 1),
                round(l2_flow, 1),
                round(l3_mid, 1),
                round(l4_ask, 1),
                round(l5_spread, 1),
            ],
            "delta": round(imbalance, 3),
        }
        river_buf.append(bucket)

        now_sec = time.time()
        last_trade_event = None
        if active_trades:
            last_trade_event = next((t for t in active_trades if t.get("symbol") == symbol), None)

        tape_point = {
            "ts_ms": now_ms,
            "ts_label": bucket["ts_label"],
            "price": mid,
            "side": "buy" if upticks >= downticks else "sell",
            "size": round(max(1.2, (upticks + downticks) * 0.32 + tick_range_bps * 0.25), 2),
            "imbalance": imbalance,
            "has_fill": bool(
                last_trade_event and abs(now_sec - float(last_trade_event.get("ts_open_unix", 0))) < 5.0
            ),
            "fill_side": last_trade_event.get("side") if last_trade_event else None,
        }
        tape_buf.append(tape_point)
        return bucket
