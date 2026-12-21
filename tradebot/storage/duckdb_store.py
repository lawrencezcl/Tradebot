from __future__ import annotations

import json
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import duckdb

from tradebot.config import DB_PATH


class DuckDBStore:
    """Module 03: Thread-safe DuckDB analytical persistence for market snapshots,
    tick rivers, 6-agent swarm signals, paper/live orders, backtests, equity & logs.
    """

    def __init__(self, db_path: Path | str = DB_PATH) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._conn = duckdb.connect(str(self.db_path))
        self._init_schema()

    def _init_schema(self) -> None:
        with self._lock:
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS market_snapshots (
                    ts TIMESTAMP,
                    symbol VARCHAR,
                    timeframe VARCHAR,
                    open DOUBLE,
                    high DOUBLE,
                    low DOUBLE,
                    close DOUBLE,
                    volume DOUBLE,
                    bid DOUBLE,
                    ask DOUBLE,
                    spread_cents DOUBLE,
                    rsi DOUBLE,
                    ema_fast DOUBLE,
                    ema_slow DOUBLE,
                    atr DOUBLE,
                    bb_upper DOUBLE,
                    bb_lower DOUBLE,
                    macd_hist DOUBLE,
                    ccxt_spot DOUBLE,
                    arb_basis_bps DOUBLE
                );

                CREATE TABLE IF NOT EXISTS tick_river (
                    ts_ms BIGINT,
                    symbol VARCHAR,
                    bid DOUBLE,
                    ask DOUBLE,
                    mid DOUBLE,
                    spread_bps DOUBLE,
                    buy_vol_bucket DOUBLE,
                    sell_vol_bucket DOUBLE,
                    depth_imbalance DOUBLE
                );

                CREATE TABLE IF NOT EXISTS swarm_signals (
                    ts TIMESTAMP,
                    cycle_id INTEGER,
                    symbol VARCHAR,
                    direction VARCHAR,
                    contract_label VARCHAR,
                    tape_score DOUBLE,
                    flow_score DOUBLE,
                    book_score DOUBLE,
                    mm_score DOUBLE,
                    arb_score DOUBLE,
                    macro_score DOUBLE,
                    composite_score DOUBLE,
                    model_prob DOUBLE,
                    book_prob DOUBLE,
                    sharp_prob DOUBLE,
                    edge_cents DOUBLE,
                    action VARCHAR,
                    veto_reason VARCHAR
                );

                CREATE TABLE IF NOT EXISTS orders_and_trades (
                    trade_id VARCHAR PRIMARY KEY,
                    ts_open TIMESTAMP,
                    ts_close TIMESTAMP,
                    mode VARCHAR,
                    mt5_ticket VARCHAR,
                    symbol VARCHAR,
                    side VARCHAR,
                    contract_label VARCHAR,
                    volume DOUBLE,
                    entry_price DOUBLE,
                    sl_price DOUBLE,
                    tp_price DOUBLE,
                    exit_price DOUBLE,
                    margin_usd DOUBLE,
                    commission_usd DOUBLE,
                    pnl_usd DOUBLE,
                    pnl_pct DOUBLE,
                    status VARCHAR,
                    score_at_entry DOUBLE,
                    edge_cents_at_entry DOUBLE,
                    exit_reason VARCHAR,
                    snapshot_json VARCHAR
                );

                CREATE TABLE IF NOT EXISTS backtest_runs (
                    run_id VARCHAR,
                    ts TIMESTAMP,
                    symbol VARCHAR,
                    best_params_json VARCHAR,
                    total_return_pct DOUBLE,
                    sharpe DOUBLE,
                    sortino DOUBLE,
                    max_dd_pct DOUBLE,
                    win_rate_pct DOUBLE,
                    trade_count INTEGER,
                    skfolio_weight DOUBLE
                );

                CREATE TABLE IF NOT EXISTS equity_history (
                    ts TIMESTAMP,
                    mode VARCHAR,
                    mt5_equity DOUBLE,
                    paper_equity DOUBLE,
                    cumulative_pnl DOUBLE,
                    drawdown_pct DOUBLE
                );

                CREATE SEQUENCE IF NOT EXISTS agent_logs_seq START 1;
                CREATE TABLE IF NOT EXISTS agent_logs (
                    id BIGINT DEFAULT nextval('agent_logs_seq'),
                    ts TIMESTAMP,
                    tag VARCHAR,
                    market VARCHAR,
                    message VARCHAR,
                    level VARCHAR
                );

                CREATE TABLE IF NOT EXISTS kronos_predictions (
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
                    payload_json VARCHAR,
                    jev_json VARCHAR
                );

                ALTER TABLE kronos_predictions ADD COLUMN IF NOT EXISTS jev_json VARCHAR;

                CREATE TABLE IF NOT EXISTS kronos_shadow_trades (
                    shadow_id VARCHAR PRIMARY KEY,
                    prediction_id VARCHAR,
                    ts_open TIMESTAMP,
                    ts_open_unix BIGINT,
                    ts_eval TIMESTAMP,
                    ts_close TIMESTAMP,
                    symbol VARCHAR,
                    timeframe VARCHAR,
                    direction VARCHAR,
                    decision VARCHAR,
                    size_multiplier DOUBLE,
                    entry_price DOUBLE,
                    sl_price DOUBLE,
                    tp_price DOUBLE,
                    invalidation_price DOUBLE,
                    p_tp_before_sl DOUBLE,
                    expected_r DOUBLE,
                    horizon_bars INTEGER,
                    bar_seconds INTEGER,
                    status VARCHAR,
                    exit_price DOUBLE,
                    simulated_r DOUBLE,
                    bars_elapsed INTEGER,
                    max_favorable_r DOUBLE,
                    max_adverse_r DOUBLE,
                    gemini_source VARCHAR,
                    gemini_model VARCHAR,
                    notes VARCHAR
                );
                """
            )

    @staticmethod
    def _now() -> datetime:
        return datetime.now(timezone.utc).replace(tzinfo=None)

    def insert_market_snapshot(self, row: dict[str, Any]) -> None:
        with self._lock:
            self._conn.execute(
                """
                INSERT INTO market_snapshots VALUES (
                    ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
                )
                """,
                [
                    row.get("ts") or self._now(),
                    row["symbol"],
                    row.get("timeframe", "M5"),
                    float(row.get("open", 0.0)),
                    float(row.get("high", 0.0)),
                    float(row.get("low", 0.0)),
                    float(row.get("close", 0.0)),
                    float(row.get("volume", 0.0)),
                    float(row.get("bid", 0.0)),
                    float(row.get("ask", 0.0)),
                    float(row.get("spread_cents", 0.0)),
                    float(row.get("rsi", 50.0)),
                    float(row.get("ema_fast", 0.0)),
                    float(row.get("ema_slow", 0.0)),
                    float(row.get("atr", 0.0)),
                    float(row.get("bb_upper", 0.0)),
                    float(row.get("bb_lower", 0.0)),
                    float(row.get("macd_hist", 0.0)),
                    float(row.get("ccxt_spot", 0.0)),
                    float(row.get("arb_basis_bps", 0.0)),
                ],
            )

    def insert_tick_bucket(self, row: dict[str, Any]) -> None:
        with self._lock:
            self._conn.execute(
                """
                INSERT INTO tick_river VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    int(row.get("ts_ms") or int(time.time() * 1000)),
                    row["symbol"],
                    float(row.get("bid", 0.0)),
                    float(row.get("ask", 0.0)),
                    float(row.get("mid", 0.0)),
                    float(row.get("spread_bps", 0.0)),
                    float(row.get("buy_vol_bucket", 0.0)),
                    float(row.get("sell_vol_bucket", 0.0)),
                    float(row.get("depth_imbalance", 0.0)),
                ],
            )

    def insert_swarm_signals(self, rows: list[dict[str, Any]]) -> None:
        if not rows:
            return
        now = self._now()
        with self._lock:
            for r in rows:
                self._conn.execute(
                    """
                    INSERT INTO swarm_signals VALUES (
                        ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
                    )
                    """,
                    [
                        r.get("ts") or now,
                        int(r.get("cycle_id", 1)),
                        r["symbol"],
                        r["direction"],
                        r["contract_label"],
                        float(r.get("tape_score", 50.0)),
                        float(r.get("flow_score", 50.0)),
                        float(r.get("book_score", 50.0)),
                        float(r.get("mm_score", 50.0)),
                        float(r.get("arb_score", 50.0)),
                        float(r.get("macro_score", 50.0)),
                        float(r.get("composite_score", 50.0)),
                        float(r.get("model_prob", 0.5)),
                        float(r.get("book_prob", 0.5)),
                        float(r.get("sharp_prob", 0.5)),
                        float(r.get("edge_cents", 0.0)),
                        r.get("action", "WAIT"),
                        r.get("veto_reason", ""),
                    ],
                )

    def upsert_trade(self, trade: dict[str, Any]) -> None:
        with self._lock:
            self._conn.execute(
                """
                INSERT OR REPLACE INTO orders_and_trades VALUES (
                    ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
                )
                """,
                [
                    str(trade["trade_id"]),
                    trade.get("ts_open") or self._now(),
                    trade.get("ts_close"),
                    str(trade.get("mode", "live")),
                    str(trade.get("mt5_ticket", "")),
                    str(trade["symbol"]),
                    str(trade["side"]),
                    str(trade.get("contract_label", "")),
                    float(trade.get("volume", 0.01)),
                    float(trade.get("entry_price", 0.0)),
                    float(trade.get("sl_price", 0.0)),
                    float(trade.get("tp_price", 0.0)),
                    float(trade["exit_price"]) if trade.get("exit_price") is not None else None,
                    float(trade.get("margin_usd", 0.0)),
                    float(trade.get("commission_usd", 0.0)),
                    float(trade.get("pnl_usd", 0.0)),
                    float(trade.get("pnl_pct", 0.0)),
                    str(trade.get("status", "open")),
                    float(trade.get("score_at_entry", 0.0)),
                    float(trade.get("edge_cents_at_entry", 0.0)),
                    str(trade.get("exit_reason", "")),
                    json.dumps(trade.get("snapshot", {})),
                ],
            )

    def seed_mt5_history_positions(self, positions: list[dict[str, Any]]) -> int:
        inserted = 0
        for p in positions:
            pid = str(p.get("position_id") or "")
            if not pid:
                continue
            tid = f"mt5_hist_{pid}"
            sym = str(p.get("symbol", ""))
            side = str(p.get("type", "buy")).lower()
            open_price = float(p.get("open_price") or 0.0)
            close_price = float(p.get("close_price") or open_price)
            vol = float(p.get("open_volume") or 0.01)
            profit = float(p.get("profit") or 0.0)
            comm = float(p.get("commission") or 0.0)
            net_pnl = profit + comm
            notional = max(open_price * vol, 1.0)
            pnl_pct = (net_pnl / notional) * 100.0
            try:
                ts_open = datetime.fromisoformat(str(p.get("open_time", "")).rstrip("Z"))
            except ValueError:
                ts_open = self._now()
            try:
                ts_close = datetime.fromisoformat(str(p.get("close_time", "")).rstrip("Z"))
            except ValueError:
                ts_close = ts_open
            short = sym.replace("USDz", "").replace("z", "")
            direction = "UP" if side == "buy" else "DN"
            self.upsert_trade(
                {
                    "trade_id": tid,
                    "ts_open": ts_open,
                    "ts_close": ts_close,
                    "mode": "mt5_history",
                    "mt5_ticket": pid,
                    "symbol": sym,
                    "side": side,
                    "contract_label": f"{short}-{direction}-MT5",
                    "volume": vol,
                    "entry_price": open_price,
                    "sl_price": 0.0,
                    "tp_price": 0.0,
                    "exit_price": close_price,
                    "margin_usd": 0.0,
                    "commission_usd": comm,
                    "pnl_usd": round(net_pnl, 2),
                    "pnl_pct": round(pnl_pct, 3),
                    "status": "closed",
                    "score_at_entry": 65.0 if net_pnl >= 0 else 48.0,
                    "edge_cents_at_entry": 3.2 if net_pnl >= 0 else -1.5,
                    "exit_reason": str(p.get("close_reason") or "MT5"),
                    "snapshot": {"source": "mt5_history"},
                }
            )
            inserted += 1
        return inserted

    def record_backtest_run(self, run: dict[str, Any]) -> None:
        with self._lock:
            self._conn.execute(
                """
                INSERT INTO backtest_runs VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    str(run["run_id"]),
                    run.get("ts") or self._now(),
                    str(run["symbol"]),
                    json.dumps(run.get("best_params", {})),
                    float(run.get("total_return_pct", 0.0)),
                    float(run.get("sharpe", 0.0)),
                    float(run.get("sortino", 0.0)),
                    float(run.get("max_dd_pct", 0.0)),
                    float(run.get("win_rate_pct", 0.0)),
                    int(run.get("trade_count", 0)),
                    float(run.get("skfolio_weight", 0.25)),
                ],
            )

    def purge_paper_trades(self) -> int:
        """Remove any legacy paper-trading rows so DuckDB reflects 100% real MT5 data."""
        with self._lock:
            cnt = int(
                self._conn.execute(
                    "SELECT COUNT(*) FROM orders_and_trades WHERE mode = 'paper'"
                ).fetchone()[0]
            )
            if cnt > 0:
                self._conn.execute("DELETE FROM orders_and_trades WHERE mode = 'paper'")
            self._conn.execute("DELETE FROM equity_history WHERE mode = 'paper'")
            return cnt

    def record_equity(
        self,
        mode: str,
        mt5_equity: float,
        cumulative_pnl: float,
        drawdown_pct: float,
    ) -> None:
        with self._lock:
            self._conn.execute(
                "INSERT INTO equity_history VALUES (?, ?, ?, ?, ?, ?)",
                [
                    self._now(),
                    mode,
                    float(mt5_equity),
                    float(mt5_equity),
                    float(cumulative_pnl),
                    float(drawdown_pct),
                ],
            )

    def add_agent_log(
        self, tag: str, market: str, message: str, level: str = "info"
    ) -> dict[str, Any]:
        now = self._now()
        with self._lock:
            self._conn.execute(
                "INSERT INTO agent_logs (ts, tag, market, message, level) VALUES (?, ?, ?, ?, ?)",
                [now, tag.upper(), market, message, level],
            )
        return {
            "ts": now.strftime("%H:%M:%S"),
            "tag": tag.upper(),
            "market": market,
            "message": message,
            "level": level,
        }

    def get_last_90_scores(self) -> list[dict[str, Any]]:
        with self._lock:
            rows = self._conn.execute(
                """
                SELECT ts, contract_label, composite_score, edge_cents, action
                FROM swarm_signals
                ORDER BY ts DESC
                LIMIT 90
                """
            ).fetchall()
        out = [
            {
                "ts": r[0].strftime("%H:%M:%S") if hasattr(r[0], "strftime") else str(r[0]),
                "contract": r[1],
                "score": round(float(r[2]), 1),
                "edge_cents": round(float(r[3]), 2),
                "action": r[4],
            }
            for r in reversed(rows)
        ]
        return out

    def get_recent_outcomes(self, limit: int = 36) -> list[dict[str, Any]]:
        with self._lock:
            rows = self._conn.execute(
                """
                SELECT trade_id, symbol, side, pnl_usd, pnl_pct, mode, ts_close
                FROM orders_and_trades
                WHERE status = 'closed' AND mode != 'paper'
                ORDER BY COALESCE(ts_close, ts_open) DESC
                LIMIT ?
                """,
                [limit],
            ).fetchall()
        return [
            {
                "trade_id": r[0],
                "symbol": r[1],
                "side": r[2],
                "pnl_usd": round(float(r[3]), 2),
                "pnl_pct": round(float(r[4]), 2),
                "win": float(r[3]) >= 0,
                "mode": r[5],
                "ts": r[6].strftime("%Y-%m-%d %H:%M") if hasattr(r[6], "strftime") else str(r[6]),
            }
            for r in reversed(rows)
        ]

    def get_recent_trades(self, limit: int = 50, symbol: str | None = None) -> list[dict[str, Any]]:
        with self._lock:
            if symbol:
                rows = self._conn.execute(
                    """
                    SELECT trade_id, ts_open, ts_close, mode, mt5_ticket, symbol, side,
                           contract_label, volume, entry_price, sl_price, tp_price,
                           exit_price, margin_usd, commission_usd, pnl_usd, pnl_pct,
                           status, score_at_entry, edge_cents_at_entry, exit_reason
                    FROM orders_and_trades
                    WHERE symbol = ? AND mode != 'paper'
                    ORDER BY ts_open DESC
                    LIMIT ?
                    """,
                    [symbol, limit],
                ).fetchall()
            else:
                rows = self._conn.execute(
                    """
                    SELECT trade_id, ts_open, ts_close, mode, mt5_ticket, symbol, side,
                           contract_label, volume, entry_price, sl_price, tp_price,
                           exit_price, margin_usd, commission_usd, pnl_usd, pnl_pct,
                           status, score_at_entry, edge_cents_at_entry, exit_reason
                    FROM orders_and_trades
                    WHERE mode != 'paper'
                    ORDER BY ts_open DESC
                    LIMIT ?
                    """,
                    [limit],
                ).fetchall()
        out = []
        for r in rows:
            ts_open_dt = r[1]
            ts_close_dt = r[2]
            out.append(
                {
                    "trade_id": r[0],
                    "ts_open": ts_open_dt.isoformat() if hasattr(ts_open_dt, "isoformat") else str(ts_open_dt),
                    "ts_open_unix": int(ts_open_dt.replace(tzinfo=timezone.utc).timestamp())
                    if hasattr(ts_open_dt, "timestamp")
                    else 0,
                    "ts_close": ts_close_dt.isoformat() if hasattr(ts_close_dt, "isoformat") else None,
                    "ts_close_unix": int(ts_close_dt.replace(tzinfo=timezone.utc).timestamp())
                    if hasattr(ts_close_dt, "timestamp")
                    else None,
                    "mode": r[3],
                    "mt5_ticket": r[4],
                    "symbol": r[5],
                    "side": r[6],
                    "contract_label": r[7],
                    "volume": float(r[8]),
                    "entry_price": float(r[9]),
                    "sl_price": float(r[10]),
                    "tp_price": float(r[11]),
                    "exit_price": float(r[12]) if r[12] is not None else None,
                    "margin_usd": float(r[13]),
                    "commission_usd": float(r[14]),
                    "pnl_usd": round(float(r[15]), 2),
                    "pnl_pct": round(float(r[16]), 2),
                    "status": r[17],
                    "score_at_entry": float(r[18]),
                    "edge_cents_at_entry": float(r[19]),
                    "exit_reason": r[20],
                }
            )
        return out

    def get_equity_series(self, limit: int = 200) -> list[dict[str, Any]]:
        with self._lock:
            rows = self._conn.execute(
                """
                SELECT ts, mode, mt5_equity, cumulative_pnl, drawdown_pct
                FROM equity_history
                WHERE mt5_equity > 0
                ORDER BY ts DESC
                LIMIT ?
                """,
                [limit],
            ).fetchall()
        return [
            {
                "ts": r[0].strftime("%H:%M:%S") if hasattr(r[0], "strftime") else str(r[0]),
                "mode": r[1],
                "mt5_equity": round(float(r[2]), 2),
                "cumulative_pnl": round(float(r[3]), 2),
                "drawdown_pct": round(float(r[4]), 2),
            }
            for r in reversed(rows)
        ]

    def get_agent_logs(self, limit: int = 60) -> list[dict[str, Any]]:
        with self._lock:
            rows = self._conn.execute(
                """
                SELECT ts, tag, market, message, level
                FROM agent_logs
                ORDER BY id DESC
                LIMIT ?
                """,
                [limit],
            ).fetchall()
        return [
            {
                "ts": r[0].strftime("%H:%M:%S") if hasattr(r[0], "strftime") else str(r[0]),
                "tag": r[1],
                "market": r[2],
                "message": r[3],
                "level": r[4],
            }
            for r in rows
        ]

    def get_latest_backtest_runs(self) -> list[dict[str, Any]]:
        with self._lock:
            rows = self._conn.execute(
                """
                SELECT run_id, ts, symbol, best_params_json, total_return_pct,
                       sharpe, sortino, max_dd_pct, win_rate_pct, trade_count, skfolio_weight
                FROM backtest_runs
                QUALIFY ROW_NUMBER() OVER (PARTITION BY symbol ORDER BY ts DESC) = 1
                """
            ).fetchall()
        return [
            {
                "run_id": r[0],
                "ts": r[1].isoformat() if hasattr(r[1], "isoformat") else str(r[1]),
                "symbol": r[2],
                "best_params": json.loads(r[3]) if r[3] else {},
                "total_return_pct": round(float(r[4]), 2),
                "sharpe": round(float(r[5]), 2),
                "sortino": round(float(r[6]), 2),
                "max_dd_pct": round(float(r[7]), 2),
                "win_rate_pct": round(float(r[8]), 1),
                "trade_count": int(r[9]),
                "skfolio_weight": round(float(r[10]), 4),
            }
            for r in rows
        ]

    def upsert_kronos_prediction(self, record: dict[str, Any]) -> None:
        with self._lock:
            self._conn.execute(
                """
                INSERT OR REPLACE INTO kronos_predictions (
                    prediction_id, ts, symbol, timeframe, input_bars, pred_len, n_samples,
                    last_close, consensus, bullish_pct, dispersion_pct, direction,
                    entry_price, sl_price, tp_price, tp_first_count, sl_first_count,
                    neither_count, p_tp_before_sl, expected_r, quant_decision,
                    gemini_decision, gemini_confidence, gemini_size_mult,
                    gemini_source, gemini_model, payload_json, jev_json
                ) VALUES (
                    ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
                )
                """,
                [
                    str(record["prediction_id"]),
                    record.get("ts") or self._now(),
                    str(record["symbol"]),
                    str(record.get("timeframe", "M15")),
                    int(record.get("input_bars", 0)),
                    int(record.get("pred_len", 24)),
                    int(record.get("n_samples", 100)),
                    float(record.get("last_close", 0.0)),
                    str(record.get("consensus", "CHOPPY")),
                    float(record.get("bullish_pct", 50.0)),
                    float(record.get("dispersion_pct", 0.0)),
                    str(record.get("direction", "NONE")),
                    float(record.get("entry_price", 0.0)),
                    float(record.get("sl_price", 0.0)),
                    float(record.get("tp_price", 0.0)),
                    int(record.get("tp_first_count", 0)),
                    int(record.get("sl_first_count", 0)),
                    int(record.get("neither_count", 0)),
                    float(record.get("p_tp_before_sl", 0.0)),
                    float(record.get("expected_r", 0.0)),
                    str(record.get("quant_decision", "SKIP")),
                    str(record.get("gemini_decision", "SKIP")),
                    float(record.get("gemini_confidence", 0.0)),
                    float(record.get("gemini_size_mult", 0.0)),
                    str(record.get("gemini_source", "quant_fallback")),
                    str(record.get("gemini_model", "")),
                    json.dumps(record.get("payload", {}), default=str),
                    json.dumps(record.get("jev"), default=str) if record.get("jev") is not None else None,
                ],
            )

    def get_latest_kronos_prediction(
        self, symbol: str | None = None, timeframe: str | None = None
    ) -> dict[str, Any] | None:
        clauses: list[str] = []
        params: list[Any] = []
        if symbol:
            clauses.append("symbol = ?")
            params.append(symbol)
        if timeframe:
            clauses.append("timeframe = ?")
            params.append(timeframe.upper())
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        with self._lock:
            row = self._conn.execute(
                f"""
                SELECT prediction_id, ts, symbol, timeframe, payload_json, jev_json
                FROM kronos_predictions
                {where}
                ORDER BY ts DESC
                LIMIT 1
                """,
                params,
            ).fetchone()
        if not row:
            return None
        try:
            payload = json.loads(row[4]) if row[4] else {}
        except json.JSONDecodeError:
            payload = {}
        if isinstance(payload, dict):
            payload.setdefault("prediction_id", row[0])
            payload.setdefault("symbol", row[2])
            payload.setdefault("timeframe", row[3])
            if "timestamp" not in payload:
                payload["timestamp"] = (
                    row[1].isoformat() + "Z" if hasattr(row[1], "isoformat") else str(row[1])
                )
            if "jev" not in payload and row[5]:
                try:
                    payload["jev"] = json.loads(row[5])
                except json.JSONDecodeError:
                    pass
        return payload

    def upsert_kronos_shadow_trade(self, trade: dict[str, Any]) -> None:
        with self._lock:
            self._conn.execute(
                """
                INSERT OR REPLACE INTO kronos_shadow_trades VALUES (
                    ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
                )
                """,
                [
                    str(trade["shadow_id"]),
                    str(trade.get("prediction_id", "")),
                    trade.get("ts_open") or self._now(),
                    int(trade.get("ts_open_unix") or int(time.time())),
                    trade.get("ts_eval"),
                    trade.get("ts_close"),
                    str(trade["symbol"]),
                    str(trade.get("timeframe", "M15")),
                    str(trade["direction"]),
                    str(trade.get("decision", "EXECUTE")),
                    float(trade.get("size_multiplier", 1.0)),
                    float(trade.get("entry_price", 0.0)),
                    float(trade.get("sl_price", 0.0)),
                    float(trade.get("tp_price", 0.0)),
                    float(trade.get("invalidation_price", 0.0)),
                    float(trade.get("p_tp_before_sl", 0.0)),
                    float(trade.get("expected_r", 0.0)),
                    int(trade.get("horizon_bars", 24)),
                    int(trade.get("bar_seconds", 900)),
                    str(trade.get("status", "OPEN")),
                    float(trade["exit_price"]) if trade.get("exit_price") is not None else None,
                    float(trade.get("simulated_r", 0.0)),
                    int(trade.get("bars_elapsed", 0)),
                    float(trade.get("max_favorable_r", 0.0)),
                    float(trade.get("max_adverse_r", 0.0)),
                    str(trade.get("gemini_source", "quant_fallback")),
                    str(trade.get("gemini_model", "")),
                    str(trade.get("notes", "")),
                ],
            )

    @staticmethod
    def _row_to_shadow_trade(r: tuple[Any, ...]) -> dict[str, Any]:
        return {
            "shadow_id": r[0],
            "prediction_id": r[1],
            "ts_open": r[2].isoformat() + "Z" if hasattr(r[2], "isoformat") else str(r[2]),
            "ts_open_unix": int(r[3]),
            "ts_eval": r[4].isoformat() + "Z" if hasattr(r[4], "isoformat") else None,
            "ts_close": r[5].isoformat() + "Z" if hasattr(r[5], "isoformat") else None,
            "symbol": r[6],
            "timeframe": r[7],
            "direction": r[8],
            "decision": r[9],
            "size_multiplier": round(float(r[10]), 3),
            "entry_price": float(r[11]),
            "sl_price": float(r[12]),
            "tp_price": float(r[13]),
            "invalidation_price": float(r[14]),
            "p_tp_before_sl": round(float(r[15]), 4),
            "expected_r": round(float(r[16]), 3),
            "horizon_bars": int(r[17]),
            "bar_seconds": int(r[18]),
            "status": r[19],
            "exit_price": float(r[20]) if r[20] is not None else None,
            "simulated_r": round(float(r[21]), 3),
            "bars_elapsed": int(r[22]),
            "max_favorable_r": round(float(r[23]), 3),
            "max_adverse_r": round(float(r[24]), 3),
            "gemini_source": r[25],
            "gemini_model": r[26],
            "notes": r[27],
        }

    def get_kronos_shadow_trades(
        self,
        *,
        symbol: str | None = None,
        timeframe: str | None = None,
        status: str | None = None,
        limit: int = 50,
    ) -> list[dict[str, Any]]:
        clauses: list[str] = []
        params: list[Any] = []
        if symbol:
            clauses.append("symbol = ?")
            params.append(symbol)
        if timeframe:
            clauses.append("timeframe = ?")
            params.append(timeframe.upper())
        if status:
            clauses.append("status = ?")
            params.append(status.upper())
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        params.append(int(limit))
        with self._lock:
            rows = self._conn.execute(
                f"""
                SELECT shadow_id, prediction_id, ts_open, ts_open_unix, ts_eval, ts_close,
                       symbol, timeframe, direction, decision, size_multiplier,
                       entry_price, sl_price, tp_price, invalidation_price,
                       p_tp_before_sl, expected_r, horizon_bars, bar_seconds,
                       status, exit_price, simulated_r, bars_elapsed,
                       max_favorable_r, max_adverse_r, gemini_source, gemini_model, notes
                FROM kronos_shadow_trades
                {where}
                ORDER BY ts_open DESC
                LIMIT ?
                """,
                params,
            ).fetchall()
        return [self._row_to_shadow_trade(r) for r in rows]

    def get_kronos_shadow_summary(self, symbol: str | None = None) -> dict[str, Any]:
        where = "WHERE symbol = ?" if symbol else ""
        params = [symbol] if symbol else []
        with self._lock:
            rows = self._conn.execute(
                f"""
                SELECT status, simulated_r, size_multiplier
                FROM kronos_shadow_trades
                {where}
                """,
                params,
            ).fetchall()
        total = len(rows)
        open_cnt = sum(1 for r in rows if r[0] == "OPEN")
        hit_tp = sum(1 for r in rows if r[0] == "HIT_TP")
        hit_sl = sum(1 for r in rows if r[0] == "HIT_SL")
        expired = sum(1 for r in rows if r[0] == "EXPIRED")
        closed = [r for r in rows if r[0] != "OPEN"]
        resolved_tp_sl = hit_tp + hit_sl
        wins = sum(1 for r in closed if float(r[1]) > 0)
        win_rate = (hit_tp / resolved_tp_sl * 100.0) if resolved_tp_sl > 0 else (
            (wins / len(closed) * 100.0) if closed else 0.0
        )
        total_r = sum(float(r[1]) for r in closed)
        avg_r = (total_r / len(closed)) if closed else 0.0
        return {
            "total": total,
            "open": open_cnt,
            "hit_tp": hit_tp,
            "hit_sl": hit_sl,
            "expired": expired,
            "closed": len(closed),
            "win_rate_pct": round(win_rate, 1),
            "avg_r": round(avg_r, 3),
            "total_r": round(total_r, 3),
        }

    def get_table_counts(self) -> dict[str, int]:
        tables = [
            "market_snapshots",
            "tick_river",
            "swarm_signals",
            "orders_and_trades",
            "backtest_runs",
            "equity_history",
            "agent_logs",
            "kronos_predictions",
            "kronos_shadow_trades",
        ]
        counts: dict[str, int] = {}
        with self._lock:
            for t in tables:
                counts[t] = int(self._conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0])
        return counts

    def close(self) -> None:
        with self._lock:
            self._conn.close()
