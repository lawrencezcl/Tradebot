from __future__ import annotations

import math
import time
from dataclasses import dataclass
from typing import Any

from tradebot.config import RiskLimits


@dataclass
class GuardDecision:
    approved: bool
    volume_lots: float
    sl_price: float
    tp_price: float
    risk_usd: float
    kelly_lots: float
    veto_code: str | None
    reason: str


class DeterministicRiskGuard:
    """Independent, non-AI deterministic execution gate enforcing hard risk limits
    across all MT5 asset classes (Forex, Indices, Metals, Energy, Crypto).
    """

    def __init__(self, limits: RiskLimits | None = None) -> None:
        self.limits = limits or RiskLimits()
        self.kill_switch: bool = False
        self.backtest_passed: bool = False
        self._last_entry_ts: dict[str, float] = {}

    def record_entry(self, symbol: str, ts: float | None = None) -> None:
        self._last_entry_ts[symbol] = ts if ts is not None else time.time()

    def cooldown_remaining(
        self, symbol: str, now: float | None = None, cooldown_override: int | None = None
    ) -> float:
        last = self._last_entry_ts.get(symbol)
        if last is None:
            return 0.0
        elapsed = (now if now is not None else time.time()) - last
        cd = cooldown_override if cooldown_override is not None else self.limits.cooldown_seconds
        return max(0.0, cd - elapsed)

    def evaluate(
        self,
        signal: dict[str, Any],
        equity_usd: float,
        margin_free_usd: float,
        daily_drawdown_pct: float,
        open_positions: list[dict[str, Any]],
        symbol_spec: dict[str, Any] | None = None,
        estimated_margin_per_min_lot: float | None = None,
        usd_unit_value: float | None = None,
        news_shield_blocked: bool = False,
        news_shield_reason: str = "",
        risk_pct_override: float | None = None,
        entry_score_override: float | None = None,
        min_edge_override: float | None = None,
        max_pos_override: int | None = None,
        sl_atr_mult_override: float | None = None,
        tp_atr_mult_override: float | None = None,
        cooldown_override: int | None = None,
        now: float | None = None,
    ) -> GuardDecision:
        now_ts = now if now is not None else time.time()
        symbol = str(signal["symbol"])
        side = str(signal["side"]).lower()
        score = float(signal.get("score", 0.0))
        edge_cents = float(signal.get("edge_cents", 0.0))
        spread_cents = float(signal.get("spread_cents", 0.0))
        model_prob = float(signal.get("model_prob", 0.5))
        price = float(signal.get("ask") if side == "buy" else signal.get("bid")) or float(
            signal.get("price", 0.0)
        )
        atr = max(float(signal.get("atr", 0.0)), price * 0.0005, 1e-6)
        depth_usd = float(signal.get("depth_usd", 0.0))
        sk_weight = max(0.03, min(1.0, float(signal.get("skfolio_weight", 0.25))))

        spec = symbol_spec or {}
        digits = int(spec.get("digits", 2))
        vol_min = float(spec.get("volume_min", self.limits.min_lot))
        vol_step = float(spec.get("volume_step", 0.01))
        broker_vol_max = float(spec.get("volume_max", 200.0))
        # Dynamic max volume cap: never below broker volume_min, capped at 5x vol_min (or default max_lot)
        vol_max = min(broker_vol_max, max(vol_min * 5.0, self.limits.max_lot))
        unit_usd = float(usd_unit_value or spec.get("contract_size") or 1.0)

        eff_sl_mult = sl_atr_mult_override if sl_atr_mult_override is not None else self.limits.sl_atr_mult
        eff_tp_mult = tp_atr_mult_override if tp_atr_mult_override is not None else self.limits.tp_atr_mult
        sl_dist = atr * eff_sl_mult
        tp_dist = atr * eff_tp_mult
        if side == "buy":
            sl_price = round(price - sl_dist, digits)
            tp_price = round(price + tp_dist, digits)
        else:
            sl_price = round(price + sl_dist, digits)
            tp_price = round(price - tp_dist, digits)

        def veto(code: str, msg: str) -> GuardDecision:
            return GuardDecision(
                approved=False,
                volume_lots=0.0,
                sl_price=sl_price,
                tp_price=tp_price,
                risk_usd=0.0,
                kelly_lots=0.0,
                veto_code=code,
                reason=msg,
            )

        if self.kill_switch:
            return veto("KILL_SWITCH", "kill switch engaged · trading halted")

        if news_shield_blocked:
            return veto("NEWS_SHIELD", news_shield_reason or "news/volatility shield active")

        if not self.backtest_passed:
            return veto("BACKTEST_GATE", "backtest gate pending · verify VectorBT first")

        if daily_drawdown_pct >= self.limits.max_daily_drawdown_pct * 100.0:
            return veto(
                "DAILY_DD_CAP",
                f"daily drawdown {daily_drawdown_pct:.2f}% >= {self.limits.max_daily_drawdown_pct*100:.1f}% stop",
            )

        min_score = entry_score_override if entry_score_override is not None else self.limits.entry_score_min
        if score < min_score:
            return veto("SCORE_LOW", f"score {score:.1f} < {min_score:.0f} entry floor")

        min_edge = min_edge_override if min_edge_override is not None else self.limits.min_edge_cents
        if edge_cents < min_edge:
            return veto("EDGE_LOW", f"edge {edge_cents:.1f}c < {min_edge:.1f}c min")

        if spread_cents >= self.limits.max_spread_cents:
            return veto(
                "SPREAD_CAP",
                f"spread {spread_cents:.1f}c >= {self.limits.max_spread_cents:.1f}c cap · guard veto",
            )

        # Cost-Edge Gate: reject sub-minute noise whose raw ATR TP horizon doesn't clear 3x total RT cost
        raw_atr = float(signal.get("atr", 0.0))
        spread_bps = float(signal.get("spread_bps", 0.0))
        rt_cost_bps = self.limits.round_trip_comm_bps + max(0.0, spread_bps)
        expected_tp_bps = ((raw_atr if raw_atr > 0 else atr) * eff_tp_mult / max(price, 1e-9)) * 10000.0
        if expected_tp_bps < rt_cost_bps * self.limits.min_tp_to_cost_ratio:
            return veto(
                "COST_RATIO_LOW",
                f"tp {expected_tp_bps:.1f}bps < {self.limits.min_tp_to_cost_ratio:.1f}x cost ({rt_cost_bps:.1f}bps) · noise veto",
            )

        if depth_usd > 0 and depth_usd < 250.0:
            return veto("THIN_BOOK", f"depth ${depth_usd:.0f} < size · thin book veto")

        cd_sec = cooldown_override if cooldown_override is not None else self.limits.cooldown_seconds
        rem_cd = self.cooldown_remaining(symbol, now=now_ts, cooldown_override=cd_sec)
        if rem_cd > 0:
            return veto("COOLDOWN", f"cooldown {int(math.ceil(rem_cd))}s < {cd_sec}s")

        max_pos = max_pos_override if max_pos_override is not None else self.limits.max_open_positions
        if len(open_positions) >= max_pos:
            return veto(
                "MAX_POSITIONS",
                f"open positions {len(open_positions)} >= {max_pos} cap",
            )

        if any(str(p.get("symbol")) == symbol for p in open_positions):
            return veto("ALREADY_OPEN", f"position already active on {symbol}")

        # 1/4 Kelly sizing in exact USD using MT5 broker unit value + drawdown gear-shift
        b_odds = tp_dist / max(sl_dist, 1e-9)
        p_win = max(0.501, min(0.80, model_prob))
        q_loss = 1.0 - p_win
        raw_kelly = max(0.0, (p_win * b_odds - q_loss) / max(b_odds, 1e-9))
        quarter_kelly_frac = raw_kelly * self.limits.kelly_fraction * min(2.0, sk_weight / 0.20)

        eff_risk_pct = risk_pct_override if risk_pct_override is not None else self.limits.max_risk_per_trade_pct
        if daily_drawdown_pct >= 1.8:
            eff_risk_pct *= 0.5  # Automatic drawdown defense downshift
        risk_cap_usd = max(equity_usd * eff_risk_pct, 1.0)
        kelly_risk_usd = min(equity_usd * max(quarter_kelly_frac, 0.004), risk_cap_usd)
        loss_per_lot_usd = max(sl_dist * unit_usd, 1e-6)

        # Reject if even broker's minimum lot violates 4% hard risk ceiling
        min_lot_risk_usd = vol_min * loss_per_lot_usd
        if equity_usd > 0 and min_lot_risk_usd > equity_usd * self.limits.max_min_lot_risk_pct:
            return veto(
                "MIN_LOT_RISK_HIGH",
                f"min lot {vol_min} risk ${min_lot_risk_usd:.2f} > {self.limits.max_min_lot_risk_pct*100:.0f}% equity cap",
            )

        raw_lots = kelly_risk_usd / loss_per_lot_usd
        stepped = math.floor(raw_lots / max(vol_step, 1e-6)) * vol_step
        lot_decimals = max(0, len(f"{vol_step:.8f}".rstrip("0").split(".")[-1])) if "." in f"{vol_step}" else 0
        final_lots = round(max(vol_min, min(vol_max, stepped)), min(lot_decimals, 2))
        est_risk_usd = round(final_lots * loss_per_lot_usd, 2)

        if estimated_margin_per_min_lot is not None and margin_free_usd > 0:
            est_margin = estimated_margin_per_min_lot * (final_lots / max(vol_min, 0.01))
            if est_margin > margin_free_usd * self.limits.max_margin_utilization_pct:
                return veto(
                    "MARGIN_CAP",
                    f"margin ${est_margin:.2f} > {self.limits.max_margin_utilization_pct*100:.0f}% free margin",
                )

        return GuardDecision(
            approved=True,
            volume_lots=final_lots,
            sl_price=sl_price,
            tp_price=tp_price,
            risk_usd=est_risk_usd,
            kelly_lots=round(raw_lots, 4),
            veto_code=None,
            reason=f"1/4 kelly {final_lots} lot · risk ${est_risk_usd:.2f} <= 2% cap",
        )
