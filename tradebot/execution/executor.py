from __future__ import annotations

import logging
import uuid
from datetime import datetime, timezone
from typing import Any

from tradebot.config import RiskLimits, short_symbol_label
from tradebot.mcp.mt5_client import MT5MCPClient
from tradebot.risk.guard import DeterministicRiskGuard, GuardDecision
from tradebot.storage.duckdb_store import DuckDBStore
from tradebot.strategies.symbol_profiles import get_symbol_profile

logger = logging.getLogger(__name__)


class OrderExecutor:
    """100% Pure MT5 MCP Execution & Position Management Engine (no paper trading):
    - MONITOR (default at startup, safe): Live MT5 account telemetry, signals & risk audit without auto-sending orders.
    - LIVE (explicit opt-in via confirm_live=true): Real MT5 orders gated by backtest_passed,
      DeterministicRiskGuard, and terminal.experts_trade_allowed, with live MT5 Auto Break-Even & ATR Trailing Stop.
    """

    def __init__(
        self,
        mt5: MT5MCPClient,
        store: DuckDBStore,
        guard: DeterministicRiskGuard,
        limits: RiskLimits | None = None,
    ) -> None:
        self.mt5 = mt5
        self.store = store
        self.guard = guard
        self.limits = limits or RiskLimits()
        self.mode: str = "monitor"  # "monitor" (armed OFF) | "live" (armed ON)
        self.confirm_live_armed: bool = False
        self.peak_equity: float = 0.0
        self._be_locked_tickets: set[int] = set()
        self.be_locks_count: int = 0
        self.trail_updates_count: int = 0

    def set_mode(self, mode: str, confirm_live: bool = False) -> dict[str, Any]:
        mode_clean = mode.strip().lower()
        if mode_clean not in ("monitor", "live"):
            return {"ok": False, "error": "Mode must be 'monitor' or 'live'"}
        if mode_clean == "live":
            if not confirm_live:
                return {
                    "ok": False,
                    "error": "Explicit confirm_live=true required before arming LIVE MT5 auto-execution",
                }
            if not self.guard.backtest_passed:
                return {"ok": False, "error": "Backtest validation gate has not passed yet"}
            self.mode = "live"
            self.confirm_live_armed = True
            self.store.add_agent_log(
                "MCP",
                "MT5-LIVE",
                "LIVE MT5 auto-execution ARMED by operator (Guard Veto ON · 1/4 Kelly · BE/Trail active)",
                level="warn",
            )
        else:
            self.mode = "monitor"
            self.confirm_live_armed = False
            self.store.add_agent_log(
                "MCP",
                "MT5-MON",
                "MT5 auto-execution DISARMED (read-only live monitor · no automatic orders)",
                level="info",
            )
        return {"ok": True, "mode": self.mode, "confirm_live_armed": self.confirm_live_armed}

    def get_account_metrics(
        self,
        account_info: dict[str, Any],
        mt5_open_positions: list[dict[str, Any]],
        quotes: dict[str, dict[str, Any]],
    ) -> dict[str, Any]:
        balance = float(account_info.get("balance") or 0.0)
        equity = float(account_info.get("equity") or balance)
        margin_free = float(account_info.get("margin_free") or equity)
        if equity > 0:
            self.peak_equity = max(self.peak_equity, equity)
        dd_pct = (
            round(max(0.0, (self.peak_equity - equity) / max(self.peak_equity, 1.0) * 100.0), 2)
            if self.peak_equity > 0
            else 0.0
        )

        enriched_open: list[dict[str, Any]] = []
        floating_pnl = 0.0
        for p in mt5_open_positions:
            sym = str(p.get("symbol") or "")
            raw_type = str(p.get("action") or p.get("type") or p.get("side") or "buy").lower()
            side = "sell" if ("sell" in raw_type or raw_type == "1") else "buy"
            ticket = int(p.get("position_id") or p.get("ticket") or p.get("identifier") or 0)
            vol = float(p.get("volume") or 0.0)
            entry = float(p.get("price_open") or p.get("entry_price") or 0.0)
            q = quotes.get(sym, {})
            cur = float(
                p.get("price_last")
                or p.get("price_current")
                or (q.get("bid") if side == "buy" else q.get("ask"))
                or entry
            )
            spec = self.mt5.symbol_specs.get(sym, {})
            digits = int(spec.get("digits") or 2)
            profit = float(p.get("profit") or 0.0) + float(p.get("swap") or 0.0)
            floating_pnl += profit
            enriched_open.append(
                {
                    "ticket": ticket,
                    "symbol": sym,
                    "side": side,
                    "volume": vol,
                    "entry_price": round(entry, digits),
                    "current_price": round(cur, digits),
                    "sl_price": round(float(p.get("sl") or 0.0), digits),
                    "tp_price": round(float(p.get("tp") or 0.0), digits),
                    "unrealized_pnl_usd": round(profit, 2),
                    "be_locked": ticket in self._be_locked_tickets,
                    "comment": str(p.get("comment") or ""),
                }
            )

        if balance > 0 and not enriched_open:
            floating_pnl = round(equity - balance, 2)
        else:
            floating_pnl = round(floating_pnl, 2)

        return {
            "mt5_balance": round(balance, 2),
            "mt5_equity": round(equity, 2),
            "mt5_margin_free": round(margin_free, 2),
            "mt5_floating_pnl": floating_pnl,
            "drawdown_pct": dd_pct,
            "open_mt5_positions": enriched_open,
        }

    async def execute_signal(
        self,
        signal: dict[str, Any],
        account_info: dict[str, Any],
        terminal_info: dict[str, Any],
        quotes: dict[str, dict[str, Any]],
        mt5_open_positions: list[dict[str, Any]],
        news_shield_blocked: bool = False,
        news_shield_reason: str = "",
        profile_overrides: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        symbol = str(signal["symbol"])
        side = str(signal["side"]).lower()
        asset = short_symbol_label(symbol)
        direction = str(signal["direction"])

        acct = self.get_account_metrics(account_info, mt5_open_positions, quotes)
        equity_usd = acct["mt5_equity"]
        margin_free = acct["mt5_margin_free"]
        daily_dd = acct["drawdown_pct"]

        spec = self.mt5.symbol_specs.get(symbol, {})
        entry_price = float(
            signal.get("ask") if side == "buy" else signal.get("bid")
        ) or float(signal.get("price", 0.0))

        est_margin_min = None
        unit_usd = await self.mt5.get_usd_unit_value(symbol, entry_price)
        if self.mt5.connected and entry_price > 0:
            try:
                m_res = await self.mt5.calc_margin(
                    symbol, side, float(spec.get("volume_min") or 0.01), entry_price
                )
                if m_res.get("ok"):
                    est_margin_min = float(m_res.get("margin", 0.0))
            except Exception:
                pass

        po = profile_overrides or {}
        sym_prof = get_symbol_profile(symbol)
        decision: GuardDecision = self.guard.evaluate(
            signal=signal,
            equity_usd=equity_usd,
            margin_free_usd=margin_free,
            daily_drawdown_pct=daily_dd,
            open_positions=acct["open_mt5_positions"],
            symbol_spec=spec,
            estimated_margin_per_min_lot=est_margin_min,
            usd_unit_value=unit_usd,
            news_shield_blocked=news_shield_blocked,
            news_shield_reason=news_shield_reason,
            risk_pct_override=po.get("risk_per_trade_pct"),
            entry_score_override=po.get("entry_score_min"),
            min_edge_override=po.get("min_edge_cents"),
            max_pos_override=po.get("max_open_positions"),
            sl_atr_mult_override=sym_prof.sl_atr_mult if sym_prof else None,
            tp_atr_mult_override=sym_prof.tp_atr_mult if sym_prof else None,
            cooldown_override=sym_prof.cooldown_seconds if sym_prof else None,
        )

        signal["veto_reason"] = "" if decision.approved else decision.reason
        if not decision.approved:
            if decision.veto_code not in ("SCORE_LOW", "ALREADY_OPEN"):
                self.store.add_agent_log("VETO", f"{asset} {direction}", decision.reason, level="warn")
            return {"executed": False, "decision": decision}

        # Read-only MONITOR mode: signal passed deterministic guard, awaiting operator to arm LIVE
        if self.mode != "live" or not self.confirm_live_armed:
            signal["veto_reason"] = "MT5 MONITOR mode (auto-trade disarmed)"
            return {"executed": False, "mode": "monitor", "decision": decision}

        # LIVE MT5 Execution Path (strictly gated by MT5 terminal Algo Trading button)
        if not bool(terminal_info.get("experts_trade_allowed", False)):
            msg = "MT5 Algo Trading button is OFF in terminal toolbar · live order vetoed safely"
            signal["veto_reason"] = msg
            self.store.add_agent_log("VETO", f"{asset} {direction}", msg, level="error")
            return {"executed": False, "error": msg, "decision": decision}

        try:
            chk = await self.mt5.check_market_order(
                symbol, side, decision.volume_lots, sl=decision.sl_price, tp=decision.tp_price
            )
            if not chk.get("ok", True) or chk.get("is_error") or "not permitted" in str(chk).lower():
                msg = f"MT5 pre-check veto: {chk.get('error', chk)}"
                signal["veto_reason"] = msg
                self.store.add_agent_log("VETO", f"{asset} {direction}", msg, level="error")
                return {"executed": False, "error": msg, "decision": decision}

            res = await self.mt5.send_market_order(
                symbol=symbol,
                side=side,
                volume=decision.volume_lots,
                sl=decision.sl_price,
                tp=decision.tp_price,
                comment=f"GROK_{asset}_{direction}",
            )
            if res.get("is_error") or res.get("ok") is False:
                msg = f"MT5 order rejected: {res.get('error', res)}"
                self.store.add_agent_log("VETO", f"{asset} {direction}", msg, level="error")
                return {"executed": False, "error": msg, "decision": decision}

            ticket = str(res.get("order") or res.get("deal") or res.get("ticket") or uuid.uuid4().hex[:8])
            trade_id = f"mt5_live_{ticket}"
            notional_usd = max(entry_price * decision.volume_lots * unit_usd, 1.0)
            trade = {
                "trade_id": trade_id,
                "ts_open": datetime.now(timezone.utc).replace(tzinfo=None),
                "ts_close": None,
                "mode": "live",
                "mt5_ticket": ticket,
                "symbol": symbol,
                "side": side,
                "contract_label": signal["contract_label"],
                "volume": decision.volume_lots,
                "entry_price": entry_price,
                "sl_price": decision.sl_price,
                "tp_price": decision.tp_price,
                "exit_price": None,
                "margin_usd": round(
                    (est_margin_min or 0.5)
                    * (decision.volume_lots / max(float(spec.get("volume_min") or 0.01), 0.01)),
                    2,
                ),
                "commission_usd": round(-max(0.01, notional_usd * 0.00022), 2),
                "pnl_usd": 0.0,
                "pnl_pct": 0.0,
                "status": "open",
                "score_at_entry": signal["score"],
                "edge_cents_at_entry": signal["edge_cents"],
                "exit_reason": "",
                "snapshot": {"tracks": signal.get("tracks", {}), "mt5_resp": res},
            }
            self.store.upsert_trade(trade)
            self.guard.record_entry(symbol)
            self.store.add_agent_log(
                "TRADE",
                f"{asset} {direction}",
                f"LIVE MT5 {side.upper()} {decision.volume_lots} {symbol} @ {entry_price} · SL {decision.sl_price} TP {decision.tp_price} (#{ticket})",
                level="trade",
            )
            return {"executed": True, "mode": "live", "trade": trade, "decision": decision}
        except Exception as exc:
            msg = f"MT5 live order exception: {exc}"
            self.store.add_agent_log("VETO", f"{asset} {direction}", msg, level="error")
            return {"executed": False, "error": msg, "decision": decision}

    async def monitor_mt5_positions(
        self,
        mt5_open_positions: list[dict[str, Any]],
        quotes: dict[str, dict[str, Any]],
        terminal_info: dict[str, Any],
        ladder_by_symbol: dict[str, dict[str, Any]] | None = None,
        be_trigger_r: float = 1.0,
        trail_trigger_r: float = 1.25,
        trail_atr_mult: float = 1.45,
    ) -> list[dict[str, Any]]:
        """Manage live MT5 positions with Auto Break-Even & ATR Trailing Stop when LIVE is armed
        and MT5 terminal Algo Trading is enabled.
        """
        if self.mode != "live" or not self.confirm_live_armed:
            return []
        if not bool(terminal_info.get("experts_trade_allowed", False)):
            return []

        updates: list[dict[str, Any]] = []
        for p in mt5_open_positions:
            sym = str(p.get("symbol") or "")
            ticket = int(p.get("position_id") or p.get("ticket") or p.get("identifier") or 0)
            if not sym or ticket <= 0:
                continue
            raw_type = str(p.get("action") or p.get("type") or p.get("side") or "buy").lower()
            side = "sell" if ("sell" in raw_type or raw_type == "1") else "buy"
            entry = float(p.get("price_open") or 0.0)
            sl = float(p.get("sl") or 0.0)
            tp = float(p.get("tp") or 0.0)
            q = quotes.get(sym, {})
            cur = float(
                p.get("price_last")
                or p.get("price_current")
                or (q.get("bid") if side == "buy" else q.get("ask"))
                or 0.0
            )
            if entry <= 0 or cur <= 0:
                continue

            spec = self.mt5.symbol_specs.get(sym, {})
            digits = int(spec.get("digits") or 2)
            sig_info = (ladder_by_symbol or {}).get(sym, {})
            atr = float(sig_info.get("atr") or 0.0) or max(abs(entry - sl) / 1.5 if sl > 0 else entry * 0.001, entry * 0.0005)
            init_r = max(abs(entry - sl) if sl > 0 else atr * 1.5, atr * 1.1, 1e-6)

            sym_prof = get_symbol_profile(sym)
            eff_be_r = sym_prof.be_trigger_r if sym_prof else be_trigger_r
            eff_tr_r = sym_prof.trail_trigger_r if sym_prof else trail_trigger_r
            eff_tr_atr = sym_prof.trail_atr_mult if sym_prof else trail_atr_mult

            new_sl = sl
            new_tp = tp
            changed = False

            if side == "buy":
                r_mult = (cur - entry) / init_r
                if r_mult >= eff_be_r and ticket not in self._be_locked_tickets:
                    be_price = round(entry + atr * 0.08, digits)
                    if be_price > new_sl:
                        new_sl = be_price
                        changed = True
                        self._be_locked_tickets.add(ticket)
                        self.be_locks_count += 1
                if r_mult >= eff_tr_r:
                    trail_sl = round(cur - atr * eff_tr_atr, digits)
                    if trail_sl > new_sl + atr * 0.05:
                        new_sl = trail_sl
                        changed = True
                        self.trail_updates_count += 1
                        if new_tp > 0 and cur > new_tp - atr * 0.6:
                            new_tp = round(new_tp + atr * 1.0, digits)
            else:
                r_mult = (entry - cur) / init_r
                if r_mult >= eff_be_r and ticket not in self._be_locked_tickets:
                    be_price = round(entry - atr * 0.08, digits)
                    if new_sl <= 0 or be_price < new_sl:
                        new_sl = be_price
                        changed = True
                        self._be_locked_tickets.add(ticket)
                        self.be_locks_count += 1
                if r_mult >= eff_tr_r:
                    trail_sl = round(cur + atr * eff_tr_atr, digits)
                    if new_sl <= 0 or trail_sl < new_sl - atr * 0.05:
                        new_sl = trail_sl
                        changed = True
                        self.trail_updates_count += 1
                        if new_tp > 0 and cur < new_tp + atr * 0.6:
                            new_tp = round(new_tp - atr * 1.0, digits)

            if changed:
                try:
                    res = await self.mt5.modify_sl_tp(
                        symbol=sym,
                        position_ticket=ticket,
                        sl=new_sl if new_sl > 0 else None,
                        tp=new_tp if new_tp > 0 else None,
                    )
                    if res.get("ok", True) and not res.get("is_error"):
                        self.store.add_agent_log(
                            "TRADE",
                            f"{short_symbol_label(sym)} #{ticket}",
                            f"⚡ MT5 LIVE SL/TP UPDATED -> SL {new_sl} TP {new_tp} (+{r_mult:.2f}R)",
                            level="trade",
                        )
                        updates.append({"ticket": ticket, "symbol": sym, "sl": new_sl, "tp": new_tp})
                except Exception as exc:
                    logger.debug("MT5 modify_sl_tp #%s error: %s", ticket, exc)
        return updates

    async def close_mt5_position(
        self, symbol: str, ticket: int, terminal_info: dict[str, Any]
    ) -> dict[str, Any]:
        if not bool(terminal_info.get("experts_trade_allowed", False)):
            msg = "MT5 Algo Trading button is OFF in terminal toolbar · cannot close position via MCP"
            self.store.add_agent_log("VETO", f"{short_symbol_label(symbol)} #{ticket}", msg, level="error")
            return {"ok": False, "error": msg}
        res = await self.mt5.close_position(symbol=symbol, position_ticket=ticket)
        if res.get("is_error") or res.get("ok") is False:
            msg = f"MT5 close #{ticket} rejected: {res.get('error', res)}"
            self.store.add_agent_log("VETO", f"{short_symbol_label(symbol)} #{ticket}", msg, level="error")
            return {"ok": False, "error": msg}
        self.store.add_agent_log(
            "TRADE",
            f"{short_symbol_label(symbol)} #{ticket}",
            f"CLOSED MT5 position #{ticket} ({symbol}) via MCP",
            level="trade",
        )
        return {"ok": True, "ticket": ticket, "symbol": symbol, "result": res}

    async def close_all_mt5_positions(
        self, mt5_open_positions: list[dict[str, Any]], terminal_info: dict[str, Any]
    ) -> list[dict[str, Any]]:
        closed = []
        for p in mt5_open_positions:
            sym = str(p.get("symbol") or "")
            ticket = int(p.get("position_id") or p.get("ticket") or p.get("identifier") or 0)
            if sym and ticket > 0:
                res = await self.close_mt5_position(sym, ticket, terminal_info)
                if res.get("ok"):
                    closed.append(res)
        return closed
