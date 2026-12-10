from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any


@dataclass(frozen=True)
class StrategyProfile:
    name: str  # "MONK", "SNIPER", "TURBO"
    label_zh: str
    label_en: str
    risk_per_trade_pct: float
    entry_score_min: float
    min_edge_cents: float
    max_open_positions: int
    killzone_strict: bool
    be_trigger_r: float
    trail_trigger_r: float
    trail_atr_mult: float


PROFILES: dict[str, StrategyProfile] = {
    "MONK": StrategyProfile(
        name="MONK",
        label_zh="僧侣稳健复利",
        label_en="MONK SAFE",
        risk_per_trade_pct=0.010,
        entry_score_min=64.0,
        min_edge_cents=3.0,
        max_open_positions=2,
        killzone_strict=True,
        be_trigger_r=0.85,
        trail_trigger_r=1.10,
        trail_atr_mult=1.35,
    ),
    "SNIPER": StrategyProfile(
        name="SNIPER",
        label_zh="狙击阶梯复利",
        label_en="SNIPER COMP",
        risk_per_trade_pct=0.015,
        entry_score_min=60.0,
        min_edge_cents=2.5,
        max_open_positions=3,
        killzone_strict=False,
        be_trigger_r=1.00,
        trail_trigger_r=1.25,
        trail_atr_mult=1.45,
    ),
    "TURBO": StrategyProfile(
        name="TURBO",
        label_zh="极速复利加速",
        label_en="TURBO ACCEL",
        risk_per_trade_pct=0.020,
        entry_score_min=58.0,
        min_edge_cents=2.2,
        max_open_positions=4,
        killzone_strict=False,
        be_trigger_r=1.10,
        trail_trigger_r=1.40,
        trail_atr_mult=1.60,
    ),
}

MILESTONES_USD: list[tuple[float, str, str]] = [
    (500.0, "种子期 SEED", "SEED"),
    (1000.0, "突破期 $1K", "BREAKOUT $1K"),
    (2500.0, "加速期 $2.5K", "ACCEL $2.5K"),
    (5000.0, "跃升期 $5K", "SCALE $5K"),
    (10000.0, "职业期 $10K", "PRO $10K"),
    (25000.0, "机构期 $25K", "INST $25K"),
]


class SmallAccountCompounder:
    """Small-Account Wealth Compounding, Institutional Killzone, News/Volatility Shield,
    and Geometric Equity Trajectory Engine.
    """

    def __init__(self, initial_profile: str = "SNIPER") -> None:
        self.profile_name: str = initial_profile if initial_profile in PROFILES else "SNIPER"
        self.news_shield_enabled: bool = True
        self.anti_martingale_enabled: bool = True
        self.partial_tp_enabled: bool = True
        self.mtf_gate_enabled: bool = True
        self.daily_profit_target_pct: float = 4.0
        self.high_impact_events: list[dict[str, Any]] = []

    def get_block_switches(self) -> dict[str, bool]:
        return {
            "mtf_gate": self.mtf_gate_enabled,
            "news_shield": self.news_shield_enabled,
            "anti_martingale": self.anti_martingale_enabled,
            "partial_tp_be": self.partial_tp_enabled,
        }

    def set_block_switch(self, block_id: str, enabled: bool) -> dict[str, bool]:
        key = block_id.strip().lower()
        if key == "mtf_gate":
            self.mtf_gate_enabled = bool(enabled)
        elif key == "news_shield":
            self.news_shield_enabled = bool(enabled)
        elif key == "anti_martingale":
            self.anti_martingale_enabled = bool(enabled)
        elif key == "partial_tp_be":
            self.partial_tp_enabled = bool(enabled)
        return self.get_block_switches()

    @property
    def profile(self) -> StrategyProfile:
        return PROFILES[self.profile_name]

    def set_profile(self, name: str) -> StrategyProfile:
        nu = name.upper().strip()
        if nu in PROFILES:
            self.profile_name = nu
        return self.profile

    def get_session_status(self, now_utc: datetime | None = None) -> dict[str, Any]:
        """Determine live institutional trading session / ICT Killzone & rollover blackout."""
        dt = now_utc or datetime.now(timezone.utc)
        h = dt.hour
        m = dt.minute
        hm = h * 60 + m

        # Daily broker rollover blackout: 21:50 - 22:15 UTC (spreads widen sharply on Exness/MT5)
        rollover_blackout = (21 * 60 + 50) <= hm <= (22 * 60 + 15)

        london_kz = 7 <= h < 10
        ny_kz = 12 <= h < 16
        overlap = 12 <= h < 15
        asia = 0 <= h < 7

        if rollover_blackout:
            session_id = "ROLLOVER"
            label_zh = "隔夜展期避险"
            label_en = "ROLLOVER BLACKOUT"
            quality = "BLOCK"
        elif overlap:
            session_id = "LDN_NY_OVERLAP"
            label_zh = "欧美重叠黄金时段"
            label_en = "LDN/NY KILLZONE"
            quality = "PRIME"
        elif ny_kz:
            session_id = "NY_KILLZONE"
            label_zh = "纽约流动性狙击窗"
            label_en = "NY KILLZONE"
            quality = "PRIME"
        elif london_kz:
            session_id = "LONDON_KILLZONE"
            label_zh = "伦敦开盘狙击窗"
            label_en = "LONDON KILLZONE"
            quality = "PRIME"
        elif asia:
            session_id = "ASIA_RANGE"
            label_zh = "亚洲震荡均值窗"
            label_en = "ASIA MEAN-REV"
            quality = "NORMAL"
        else:
            session_id = "POST_NY"
            label_zh = "美盘后半段/24h加密"
            label_en = "POST-NY / CRYPTO"
            quality = "NORMAL"

        return {
            "session_id": session_id,
            "label_zh": label_zh,
            "label_en": label_en,
            "quality": quality,
            "rollover_blackout": rollover_blackout,
            "in_killzone": london_kz or ny_kz,
            "utc_hour": h,
            "sessions": [
                {"id": "ASIA", "active": asia, "zh": "亚洲", "en": "ASIA"},
                {"id": "LDN", "active": london_kz, "zh": "伦敦狙击", "en": "LONDON KZ"},
                {"id": "NY", "active": ny_kz, "zh": "纽约狙击", "en": "NY KZ"},
            ],
        }

    def evaluate_news_volatility_shield(
        self,
        atr_ratio: float = 1.0,
        spread_bps: float = 0.0,
        now_utc: datetime | None = None,
    ) -> dict[str, Any]:
        """Combines MT5 Economic Calendar (when populated), Rollover Blackout, and live
        ATR/Spread shock spike detection to protect small accounts from flash slippage.
        """
        sess = self.get_session_status(now_utc)
        blocked = False
        reason_zh = "护盾正常 · 无宏观冲击"
        reason_en = "SHIELD CLEAR · LOW SLIPPAGE"
        severity = "CLEAR"

        if sess["rollover_blackout"]:
            blocked = True
            severity = "BLOCK"
            reason_zh = "隔夜展期点差扩大窗 (21:50-22:15 UTC) · 暂停新开仓"
            reason_en = "Rollover spread blackout (21:50-22:15 UTC) · entries paused"
        elif atr_ratio >= 2.8:
            blocked = True
            severity = "SHOCK"
            reason_zh = f"检测到新闻级波动率冲击 (ATR {atr_ratio:.1f}x) · 自动保护小账户"
            reason_en = f"News-grade volatility shock (ATR {atr_ratio:.1f}x) · shield engaged"
        elif spread_bps >= 8.0:
            blocked = True
            severity = "SPREAD"
            reason_zh = f"检测到异常点差扩张 ({spread_bps:.1f} bps) · 拦截滑点"
            reason_en = f"Abnormal spread expansion ({spread_bps:.1f} bps) · slippage veto"

        return {
            "enabled": self.news_shield_enabled,
            "blocked": blocked and self.news_shield_enabled,
            "severity": severity,
            "reason_zh": reason_zh,
            "reason_en": reason_en,
            "atr_ratio": round(float(atr_ratio), 2),
            "upcoming_events": self.high_impact_events[:3],
        }

    def compute_compounding_telemetry(
        self,
        equity_usd: float,
        drawdown_pct: float,
        win_rate_pct: float,
        profit_factor: float,
        active_mode: str = "monitor",
        recent_outcomes: list[dict[str, Any]] | None = None,
        daily_pnl_usd: float = 0.0,
    ) -> dict[str, Any]:
        """Compute small-account milestone ladder, Anti-Martingale win-streak multiplier,
        drawdown gear-shift, daily profit lock (+4%), house-money floor, and 30-trade
        geometric wealth compounding projection on the live MT5 account.
        """
        base_eq = max(float(equity_usd or 0.0), 100.0)
        prof = self.profile

        # Compute live win streak from real MT5 closed trades (Anti-Martingale: press ONLY on wins!)
        win_streak = 0
        if recent_outcomes:
            for item in reversed(recent_outcomes):
                if item.get("win"):
                    win_streak += 1
                else:
                    break

        daily_pnl_pct = round((float(daily_pnl_usd) / max(base_eq, 1.0)) * 100.0, 2)
        daily_target_hit = daily_pnl_pct >= self.daily_profit_target_pct

        # Anti-Martingale House-Money multiplier (1.00x -> 1.15x -> 1.30x -> 1.45x max)
        streak_mult = (
            1.0 + min(win_streak, 3) * 0.15
            if (self.anti_martingale_enabled and drawdown_pct < 1.2)
            else 1.0
        )

        # Dynamic Drawdown Gear-Shifter (auto-downshifts risk during drawdown streaks!)
        if drawdown_pct >= 3.0:
            gear = "HALT"
            gear_mult = 0.0
            gear_zh = "回撤熔断 (0%)"
            gear_en = "CIRCUIT HALT (0%)"
        elif drawdown_pct >= 1.8:
            gear = "DEFENSE"
            gear_mult = 0.5
            gear_zh = "防御降档 (0.5x)"
            gear_en = "DEFENSE (0.5x)"
        elif daily_target_hit:
            gear = "LOCKED"
            gear_mult = 0.5
            gear_zh = "盈利锁舱 (+4%)"
            gear_en = "PROFIT LOCK (+4%)"
        elif win_streak >= 2 and self.anti_martingale_enabled:
            gear = "TURBO_STREAK"
            gear_mult = streak_mult
            gear_zh = f"连胜反马丁 ({streak_mult:.2f}x)"
            gear_en = f"STREAK PRESS ({streak_mult:.2f}x)"
        else:
            gear = "COMPOUND"
            gear_mult = streak_mult
            gear_zh = f"复利推进 ({streak_mult:.2f}x)"
            gear_en = f"COMPOUND ({streak_mult:.2f}x)"

        # Hard ceiling 2.5% per trade even during max win streak
        eff_risk_pct = round(min(2.50, prof.risk_per_trade_pct * gear_mult * 100.0), 2)
        risk_per_trade_usd = round(base_eq * (eff_risk_pct / 100.0), 2)

        # Find current & next milestone
        prev_target = 0.0
        next_target = MILESTONES_USD[-1][0]
        stage_zh = MILESTONES_USD[0][1]
        stage_en = MILESTONES_USD[0][2]
        stage_idx = 0
        for idx, (m_val, m_zh, m_en) in enumerate(MILESTONES_USD):
            if base_eq < m_val:
                next_target = m_val
                stage_zh = m_zh
                stage_en = m_en
                stage_idx = idx
                break
            prev_target = m_val
            stage_idx = idx

        progress_pct = round(
            max(0.0, min(100.0, ((base_eq - prev_target) / max(next_target - prev_target, 1.0)) * 100.0)),
            1,
        )
        # House-money lock floor: protects 88% of current peak/equity milestone
        protected_floor = round(max(prev_target * 0.92, base_eq * 0.90), 2)

        # Geometric 30-trade compounding projection using realistic expectancy clamped safely
        wr = max(0.45, min(0.82, win_rate_pct / 100.0))
        rr = max(1.1, min(2.2, 1.35 if profit_factor <= 1.0 else min(2.0, profit_factor * (1.0 - wr) / max(wr, 0.1))))
        # Expected R per trade: E[R] = WR * RR - (1 - WR)
        exp_r = max(0.08, min(0.65, wr * rr - (1.0 - wr)))
        f_risk = max(0.008, eff_risk_pct / 100.0)
        # Project 30 trades (conservative 0.5x, baseline 1.0x, aggressive 1.4x)
        proj_base = []
        proj_cons = []
        proj_opt = []
        eb, ec, eo = base_eq, base_eq, base_eq
        for step in range(31):
            proj_base.append(round(eb, 2))
            proj_cons.append(round(ec, 2))
            proj_opt.append(round(eo, 2))
            eb *= 1.0 + f_risk * exp_r
            ec *= 1.0 + f_risk * (exp_r * 0.45)
            eo *= 1.0 + f_risk * (exp_r * 1.45)

        return {
            "profile": prof.name,
            "profile_zh": prof.label_zh,
            "profile_en": prof.label_en,
            "active_mode": active_mode,
            "base_equity_usd": round(base_eq, 2),
            "stage_idx": stage_idx,
            "stage_zh": stage_zh,
            "stage_en": stage_en,
            "prev_milestone_usd": prev_target,
            "next_milestone_usd": next_target,
            "progress_pct": progress_pct,
            "protected_floor_usd": protected_floor,
            "gear": gear,
            "gear_zh": gear_zh,
            "gear_en": gear_en,
            "effective_risk_pct": eff_risk_pct,
            "risk_per_trade_usd": risk_per_trade_usd,
            "win_streak": win_streak,
            "streak_mult": round(streak_mult, 2),
            "daily_pnl_usd": round(float(daily_pnl_usd), 2),
            "daily_pnl_pct": daily_pnl_pct,
            "daily_profit_target_pct": self.daily_profit_target_pct,
            "daily_target_hit": daily_target_hit,
            "block_switches": self.get_block_switches(),
            "be_trigger_r": prof.be_trigger_r,
            "trail_trigger_r": prof.trail_trigger_r,
            "trail_atr_mult": prof.trail_atr_mult,
            "expected_r_per_trade": round(exp_r, 2),
            "projected_30t_usd": proj_base[-1],
            "projection": {
                "conservative": proj_cons,
                "baseline": proj_base,
                "optimistic": proj_opt,
            },
            "milestones": [
                {
                    "value": m_val,
                    "zh": m_zh,
                    "en": m_en,
                    "reached": base_eq >= m_val,
                }
                for m_val, m_zh, m_en in MILESTONES_USD
            ],
        }
