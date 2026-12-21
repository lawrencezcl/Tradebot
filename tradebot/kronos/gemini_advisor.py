from __future__ import annotations

import asyncio
import json
import logging
import re
import time
from typing import Any, Literal

from pydantic import BaseModel, Field

from tradebot.config import DEFAULT_GEMINI_MODEL, GeminiSettings, load_gemini_settings

logger = logging.getLogger(__name__)

try:
    from google import genai
    from google.genai import types as genai_types

    GENAI_SDK_AVAILABLE = True
except Exception:  # pragma: no cover - defensive import guard
    genai = None  # type: ignore[assignment]
    genai_types = None  # type: ignore[assignment]
    GENAI_SDK_AVAILABLE = False


VALID_DECISIONS = ("EXECUTE", "REDUCE_SIZE", "SKIP")


class GeminiDecisionSchema(BaseModel):
    decision: Literal["EXECUTE", "REDUCE_SIZE", "SKIP"] = Field(
        description="Final trade decision: EXECUTE, REDUCE_SIZE, or SKIP."
    )
    size_multiplier: float = Field(
        ge=0.0,
        le=1.0,
        description="Position risk multiplier from 0.0 (skip) to 1.0 (full size).",
    )
    confidence: int = Field(
        ge=0,
        le=100,
        description="Confidence score from 0 to 100.",
    )
    thesis_zh: str = Field(
        description="Concise 1-2 sentence Chinese institutional trading thesis citing Kronos path statistics."
    )
    thesis_en: str = Field(
        description="Concise 1-2 sentence English institutional trading thesis citing Kronos path statistics."
    )
    risk_notes_zh: str = Field(
        description="Concise Chinese risk assessment covering spread, dispersion, invalidation, and existing MT5 exposure."
    )
    risk_notes_en: str = Field(
        description="Concise English risk assessment covering spread, dispersion, invalidation, and existing MT5 exposure."
    )
    invalidation_price: float = Field(
        description="Exact price level that invalidates the trade thesis (typically stop_loss or tighter structural level)."
    )


SYSTEM_PROMPT = """You are an institutional quantitative portfolio risk manager and trading decision reviewer (Google Gemini replacing GPT-6.3 Astra) inside a live MetaTrader 5 trading terminal.
You receive:
1. Kronos K-line Foundation Model 100-path Monte Carlo forecast statistics (consensus regime, p_up/bullish_pct, snr, vol_ratio, percentile cone p10/p25/p50/p75/p90, dispersion, median return, ATR).
2. Path-by-path TP/SL race simulation metrics (tp_first_count, sl_first_count, neither_count, p_tp_before_sl, gross/net expected R after spread & slippage, Entry/SL/TP levels, and optional long/short bracket comparison).
3. Live MT5 quote & spread, plus current MT5 open positions and account equity/margin.

Decision discipline & hard risk constraints:
- Default to capital preservation. Do NOT invent numbers; cite only the provided data.
- Anchor confidence (0-100) tightly to the empirical path win ratio p_tp / (p_tp + p_sl) * 100 (within ±15 points).
- You may approve (EXECUTE), shrink size (REDUCE_SIZE, 0 < size_multiplier < 1), tighten invalidation_price (never widen beyond stop_loss), or reject (SKIP).
- NEVER recommend flipping direction, NEVER widen stop_loss, NEVER upsize above 1.0, and NEVER override a quant SKIP / NONE / EXTREME_VOL_SKIP into EXECUTE.
- Return SKIP (size_multiplier=0.0) if direction is NONE, consensus is EXTREME_VOL_SKIP or CHOPPY without strong edge, p_tp_before_sl < 0.50, or net expected R <= 0.
- Return REDUCE_SIZE (size_multiplier between 0.25 and 0.65) when edge is moderate, dispersion/vol_ratio is elevated, spread is wide, or account already has correlated/same-symbol MT5 exposure.
- Return EXECUTE (size_multiplier between 0.70 and 1.0) only when directional consensus aligns with strong p_tp_before_sl, positive net expected R, and healthy portfolio exposure.
- Respond strictly in the requested JSON schema with crisp, actionable bilingual (Chinese + English) thesis and risk notes.
"""


def _as_dict(obj: Any) -> dict[str, Any]:
    if obj is None:
        return {}
    if isinstance(obj, dict):
        return obj
    if hasattr(obj, "to_dict") and callable(obj.to_dict):
        return dict(obj.to_dict())
    if hasattr(obj, "__dict__"):
        return dict(obj.__dict__)
    return {}


def _safe_float(val: Any, default: float = 0.0) -> float:
    try:
        f = float(val)
        if f != f or f in (float("inf"), float("-inf")):
            return default
        return f
    except (TypeError, ValueError):
        return default


def _safe_int(val: Any, default: int = 0) -> int:
    try:
        return int(round(float(val)))
    except (TypeError, ValueError):
        return default


def _extract_json_block(text: str) -> dict[str, Any]:
    raw = str(text or "").strip()
    if not raw:
        raise ValueError("Empty Gemini response")
    try:
        parsed = json.loads(raw)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass
    match = re.search(r"\{[\s\S]*\}", raw)
    if match:
        parsed = json.loads(match.group(0))
        if isinstance(parsed, dict):
            return parsed
    raise ValueError("Could not parse JSON object from Gemini response")


def build_decision_context(
    *,
    forecast: dict[str, Any] | Any,
    signal: dict[str, Any] | Any,
    quote: dict[str, Any] | None = None,
    account_info: dict[str, Any] | None = None,
    mt5_open_positions: list[dict[str, Any]] | None = None,
    jev_result: dict[str, Any] | None = None,
    ict_summary: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Normalize Kronos forecast + signal + live MT5 telemetry into a compact context dict."""
    fc = _as_dict(forecast)
    sig = _as_dict(signal)
    q = dict(quote or {})
    acct = dict(account_info or {})
    positions = list(mt5_open_positions or [])

    symbol = str(sig.get("symbol") or fc.get("symbol") or q.get("symbol") or "UNKNOWN")
    timeframe = str(sig.get("timeframe") or fc.get("timeframe") or "M15")

    bull_pct = fc.get("bullish_pct")
    if bull_pct is None and fc.get("bull_path_ratio") is not None:
        bull_pct = _safe_float(fc.get("bull_path_ratio")) * 100.0
    bear_pct = fc.get("bearish_pct")
    if bear_pct is None and fc.get("bear_path_ratio") is not None:
        bear_pct = _safe_float(fc.get("bear_path_ratio")) * 100.0

    last_close = _safe_float(
        fc.get("last_close")
        or (fc.get("last_bar", {}) or {}).get("close")
        or q.get("mid")
        or sig.get("entry"),
        0.0,
    )
    entry = _safe_float(sig.get("entry"), last_close)
    stop_loss = _safe_float(sig.get("stop_loss") or sig.get("sl"), 0.0)
    take_profit = _safe_float(sig.get("take_profit") or sig.get("tp"), 0.0)
    invalidation = _safe_float(sig.get("invalidation_price"), stop_loss or entry)

    quant_decision = str(sig.get("quant_decision") or sig.get("decision") or "SKIP").upper()
    if quant_decision not in VALID_DECISIONS:
        quant_decision = "SKIP"

    risk_mult = _safe_float(
        sig.get("risk_multiplier")
        if sig.get("risk_multiplier") is not None
        else sig.get("size_multiplier"),
        0.0 if quant_decision == "SKIP" else (0.5 if quant_decision == "REDUCE_SIZE" else 1.0),
    )

    same_symbol_positions = [
        p for p in positions if str(p.get("symbol") or "").upper() == symbol.upper()
    ]
    total_floating_pnl = sum(_safe_float(p.get("profit"), 0.0) for p in positions)

    # Extract final-bar percentile cone summary if available
    cone_summary: dict[str, float] = {}
    pcts = fc.get("percentiles")
    if isinstance(pcts, dict):
        for k in ("p10", "p25", "p50", "p75", "p90"):
            arr = pcts.get(k)
            if isinstance(arr, list) and arr:
                cone_summary[k] = round(_safe_float(arr[-1]), 5)
    elif isinstance(pcts, list) and pcts and isinstance(pcts[-1], dict):
        for k in ("p10", "p25", "p50", "p75", "p90"):
            if pcts[-1].get(k) is not None:
                cone_summary[k] = round(_safe_float(pcts[-1][k]), 5)

    return {
        "symbol": symbol,
        "timeframe": timeframe,
        "consensus": str(fc.get("consensus") or sig.get("consensus") or "CHOPPY"),
        "n_samples": _safe_int(sig.get("n_samples") or fc.get("n_samples"), 100),
        "pred_len": _safe_int(fc.get("pred_len"), 100),
        "bullish_pct": round(_safe_float(bull_pct, 50.0), 1),
        "bearish_pct": round(_safe_float(bear_pct, 50.0), 1),
        "snr": round(_safe_float(fc.get("snr"), 0.0), 3),
        "vol_ratio": round(_safe_float(fc.get("vol_ratio"), 1.0), 3),
        "expected_move_pct": round(
            _safe_float(fc.get("expected_move_pct") or fc.get("median_return_pct"), 0.0), 3
        ),
        "dispersion_pct": round(_safe_float(fc.get("dispersion_pct"), 0.0), 3),
        "final_cone": cone_summary,
        "atr": round(_safe_float(sig.get("atr") or fc.get("atr"), 0.0), 5),
        "direction": str(sig.get("direction") or "NONE").upper(),
        "entry": entry,
        "stop_loss": stop_loss,
        "take_profit": take_profit,
        "invalidation_price": invalidation,
        "rr_ratio": round(_safe_float(sig.get("rr_ratio"), 0.0), 2),
        "tp_first_count": _safe_int(sig.get("tp_first_count"), 0),
        "sl_first_count": _safe_int(sig.get("sl_first_count"), 0),
        "neither_count": _safe_int(sig.get("neither_count"), 0),
        "p_tp_before_sl": round(_safe_float(sig.get("p_tp_before_sl"), 0.0), 4),
        "expected_r": round(_safe_float(sig.get("net_ev_r") if sig.get("net_ev_r") is not None else sig.get("expected_r"), 0.0), 3),
        "gross_expected_r": round(_safe_float(sig.get("gross_expected_r") if sig.get("gross_expected_r") is not None else sig.get("expected_r"), 0.0), 3),
        "cost_r": round(_safe_float(sig.get("cost_r"), 0.0), 3),
        "quant_decision": quant_decision,
        "quant_risk_multiplier": round(max(0.0, min(1.0, risk_mult)), 2),
        "quant_reason": str(sig.get("reason") or ("; ".join(sig.get("reasons", [])) if isinstance(sig.get("reasons"), list) else "")),
        "market": {
            "bid": _safe_float(q.get("bid"), last_close),
            "ask": _safe_float(q.get("ask"), last_close),
            "mid": _safe_float(q.get("mid"), last_close),
            "spread": round(_safe_float(q.get("spread"), 0.0), 5),
            "digits": _safe_int(q.get("digits"), 2),
        },
        "portfolio": {
            "equity": round(_safe_float(acct.get("equity"), 0.0), 2),
            "balance": round(_safe_float(acct.get("balance"), 0.0), 2),
            "margin_free": round(_safe_float(acct.get("margin_free"), 0.0), 2),
            "open_positions_count": len(positions),
            "same_symbol_positions_count": len(same_symbol_positions),
            "total_floating_pnl": round(total_floating_pnl, 2),
            "open_symbols": [str(p.get("symbol") or "") for p in positions[:10]],
        },
        "jev_system1": (
            {
                "verdict": jev_result.get("verdict"),
                "recommended_action": jev_result.get("recommended_action"),
                "confidence": jev_result.get("confidence"),
                "signal_quality_pct": jev_result.get("signal_quality_pct"),
                "probs": jev_result.get("probs"),
                "regime": jev_result.get("regime"),
                "regime_probs": jev_result.get("regime_probs"),
                "source": jev_result.get("source"),
            }
            if isinstance(jev_result, dict) and jev_result
            else None
        ),
        "ict_smc": (
            {
                "bias": ict_summary.get("bias"),
                "zone": ict_summary.get("zone"),
                "current_pos_pct": ict_summary.get("current_pos_pct"),
                "last_structure": ict_summary.get("last_structure"),
                "nearest_fvg": ict_summary.get("nearest_fvg"),
                "nearest_liquidity": ict_summary.get("nearest_liquidity"),
            }
            if isinstance(ict_summary, dict) and ict_summary
            else None
        ),
    }


def build_jev_veto_skip_decision(
    ctx: dict[str, Any],
    jev_result: dict[str, Any],
) -> dict[str, Any]:
    """Build an immediate SKIP decision when JEV System-1 FAST_VETO short-circuits Gemini System-2."""
    sym = ctx["symbol"]
    tf = ctx["timeframe"]
    qual = int(jev_result.get("signal_quality_pct") or 0)
    reg = str(jev_result.get("regime") or "CHOP_TRAP")
    rec = str(jev_result.get("recommended_action") or "WAIT")
    jev_src = str(jev_result.get("source") or "calibrated_local_fallback")
    jev_model = str(jev_result.get("model_used") or "local-calibrated-s1-v1")

    return {
        "decision": "SKIP",
        "size_multiplier": 0.0,
        "confidence": 0,
        "short_circuited": True,
        "thesis_zh": (
            f"[System-1 快速否决] JEV ({jev_src}) 判定 {sym} {tf} 属于 {reg} / 建议={rec}（信号质量 {qual}%），"
            f"已短路跳过 Google Gemini (System 2) 深度推理并直接返回 SKIP。"
        ),
        "thesis_en": (
            f"[System-1 Fast Veto] JEV ({jev_src}) classified {sym} {tf} as {reg} / action={rec} "
            f"(signal quality {qual}%), short-circuiting Google Gemini (System 2) directly to SKIP."
        ),
        "risk_notes_zh": (
            f"System-1 → System-2 级联风控生效（veto_skips_gemini=true），避免在低信噪比/高震荡窗口浪费 System-2 推理延迟与资金风险。"
        ),
        "risk_notes_en": (
            f"System-1 -> System-2 cascade filter engaged (veto_skips_gemini=true), avoiding low-SNR / chop-trap exposure and skipping System-2 latency."
        ),
        "invalidation_price": round(
            _safe_float(ctx.get("invalidation_price") or ctx.get("stop_loss") or ctx.get("entry"), 0.0),
            max(2, min(6, ctx["market"]["digits"])),
        ),
        "model_used": f"short-circuited-by:{jev_model}",
        "source": "jev_s1_short_circuit",
        "latency_ms": 0.0,
        "error": None,
    }


def _normalize_decision_payload(
    raw: dict[str, Any],
    ctx: dict[str, Any],
    *,
    model_used: str,
    source: str,
    latency_ms: float,
    error: str | None = None,
) -> dict[str, Any]:
    """Enforce hard Python risk guardrails on any LLM or fallback decision."""
    decision = str(raw.get("decision") or "SKIP").upper().strip()
    if decision not in VALID_DECISIONS:
        decision = "SKIP"

    # Hard risk guardrail #1: LLM can NEVER override a quant SKIP, NONE direction, or EXTREME_VOL_SKIP
    direction = str(ctx.get("direction") or "NONE").upper()
    if (
        direction == "NONE"
        or ctx.get("consensus") == "EXTREME_VOL_SKIP"
        or ctx.get("quant_decision") == "SKIP"
    ):
        decision = "SKIP"
    # Hard risk guardrail #2: LLM can NEVER upgrade REDUCE_SIZE to full EXECUTE
    elif ctx.get("quant_decision") == "REDUCE_SIZE" and decision == "EXECUTE":
        decision = "REDUCE_SIZE"

    # Hard risk guardrail #3: Never upsize above quant_risk_multiplier or 1.0
    max_mult = min(1.0, max(0.0, _safe_float(ctx.get("quant_risk_multiplier"), 1.0)))
    size_mult = max(0.0, min(1.0, _safe_float(raw.get("size_multiplier"), 0.0)))
    if decision == "SKIP":
        size_mult = 0.0
    elif decision == "REDUCE_SIZE":
        size_mult = min(max_mult or 0.65, max(0.15, min(0.75, size_mult or 0.5)))
    elif decision == "EXECUTE":
        size_mult = min(max_mult or 1.0, max(0.5, min(1.0, size_mult or 1.0)))

    # Hard risk guardrail #4: Anchor confidence within ±15 pts of empirical TP/(TP+SL) when decisive
    tp_c = max(0, int(ctx.get("tp_first_count", 0)))
    sl_c = max(0, int(ctx.get("sl_first_count", 0)))
    confidence = max(0, min(100, _safe_int(raw.get("confidence"), 50)))
    if (tp_c + sl_c) >= 5:
        anchor = round(tp_c / (tp_c + sl_c) * 100.0)
        confidence = max(0, min(100, max(anchor - 15, min(anchor + 15, confidence))))

    # Hard risk guardrail #5: Never widen stop_loss; tighten only within >= 0.5 * ATR from entry
    entry = _safe_float(ctx.get("entry"), 0.0)
    sl = _safe_float(ctx.get("stop_loss"), 0.0)
    atr = max(0.0, _safe_float(ctx.get("atr"), 0.0))
    min_stop_dist = 0.5 * atr
    inv_price = _safe_float(raw.get("invalidation_price"), ctx["invalidation_price"])
    if inv_price <= 0:
        inv_price = sl or entry
    if entry > 0 and sl > 0 and direction in ("LONG", "SHORT"):
        if direction == "LONG":
            # Cannot widen below sl; cannot tighten closer than entry - 0.5*ATR
            upper_bound = entry - min_stop_dist if min_stop_dist > 0 else entry
            inv_price = max(sl, min(upper_bound, inv_price)) if upper_bound >= sl else sl
        else:
            # SHORT: cannot widen above sl; cannot tighten closer than entry + 0.5*ATR
            lower_bound = entry + min_stop_dist if min_stop_dist > 0 else entry
            inv_price = min(sl, max(lower_bound, inv_price)) if lower_bound <= sl else sl

    return {
        "decision": decision,
        "size_multiplier": round(size_mult, 2),
        "confidence": int(confidence),
        "thesis_zh": str(raw.get("thesis_zh") or "").strip(),
        "thesis_en": str(raw.get("thesis_en") or "").strip(),
        "risk_notes_zh": str(raw.get("risk_notes_zh") or "").strip(),
        "risk_notes_en": str(raw.get("risk_notes_en") or "").strip(),
        "invalidation_price": round(inv_price, max(2, min(6, ctx["market"]["digits"]))),
        "model_used": model_used,
        "source": source,
        "latency_ms": round(latency_ms, 1),
        "error": error,
    }


def build_quant_fallback_decision(
    ctx: dict[str, Any],
    *,
    configured_model: str = DEFAULT_GEMINI_MODEL,
    error: str | None = None,
) -> dict[str, Any]:
    """Honest deterministic quant fallback used when GEMINI_API_KEY is absent or Gemini call fails.

    NEVER pretends to be a live Gemini response: always sets source='quant_fallback'.
    """
    direction = ctx["direction"]
    consensus = ctx["consensus"]
    p_tp = ctx["p_tp_before_sl"]
    ev_r = ctx["expected_r"]
    tp_cnt = ctx["tp_first_count"]
    sl_cnt = ctx["sl_first_count"]
    n_samples = max(1, ctx["n_samples"])
    pred_len = max(1, int(ctx.get("pred_len") or 100))
    open_cnt = ctx["portfolio"]["open_positions_count"]
    same_sym_cnt = ctx["portfolio"]["same_symbol_positions_count"]
    dispersion = ctx["dispersion_pct"]
    symbol = ctx["symbol"]
    tf = ctx["timeframe"]

    decision = ctx["quant_decision"]
    size_mult = ctx["quant_risk_multiplier"]

    # Conservative deterministic risk overrides
    if direction == "NONE" or consensus == "EXTREME_VOL_SKIP" or p_tp < 0.50 or ev_r <= 0.0:
        decision = "SKIP"
        size_mult = 0.0
    elif decision == "EXECUTE":
        if same_sym_cnt > 0 or open_cnt >= 3 or p_tp < 0.60:
            decision = "REDUCE_SIZE"
            size_mult = min(size_mult or 0.5, 0.5)
        else:
            size_mult = min(1.0, max(0.75, size_mult or 1.0))
    elif decision == "REDUCE_SIZE":
        size_mult = min(0.65, max(0.35, size_mult or 0.5))

    # Confidence derived honestly from path probability & EV
    if decision == "SKIP":
        confidence = int(max(15, min(55, round(p_tp * 70))))
    else:
        confidence = int(max(45, min(92, round(p_tp * 100 + max(0.0, ev_r) * 12))))

    fallback_reason_en = (
        f"Gemini API fallback ({error})" if error else "Quant fallback (GEMINI_API_KEY not configured)"
    )
    fallback_reason_zh = (
        f"Gemini 调用异常，已切换量化规则回退（{error}）"
        if error
        else "未配置 GEMINI_API_KEY，当前为透明量化规则回退（非 Gemini 实时推理）"
    )

    dir_zh = {"LONG": "做多", "SHORT": "做空", "NONE": "观望"}.get(direction, direction)
    dec_zh = {"EXECUTE": "执行", "REDUCE_SIZE": "减仓执行", "SKIP": "跳过"}.get(decision, decision)

    thesis_zh = (
        f"[量化回退] {symbol} {tf} Kronos {pred_len}根×{n_samples}条路径共识={consensus}，"
        f"方向={dir_zh}，先触及TP={tp_cnt}次 vs 先触及SL={sl_cnt}次"
        f"（P(TP先于SL)={p_tp*100:.1f}%，净期望={ev_r:+.2f}R），规则判定：{dec_zh}。"
    )
    thesis_en = (
        f"[Quant Fallback] {symbol} {tf} Kronos {pred_len}-bar × {n_samples}-path consensus={consensus}, "
        f"direction={direction}, TP-first={tp_cnt} vs SL-first={sl_cnt} "
        f"(P(TP<SL)={p_tp*100:.1f}%, net EV={ev_r:+.2f}R); rule verdict: {decision}."
    )

    risk_notes_zh = (
        f"{fallback_reason_zh}。路径离散度={dispersion:.2f}%，当前点差={ctx['market']['spread']}，"
        f"MT5 持仓={open_cnt}笔（同品种={same_sym_cnt}笔），失效位={ctx['invalidation_price']}。"
        f"配置 GEMINI_API_KEY 后可启用 {configured_model} 实时推理。"
    )
    risk_notes_en = (
        f"{fallback_reason_en}. Path dispersion={dispersion:.2f}%, spread={ctx['market']['spread']}, "
        f"MT5 open positions={open_cnt} (same symbol={same_sym_cnt}), invalidation={ctx['invalidation_price']}. "
        f"Configure GEMINI_API_KEY to enable live {configured_model} reasoning."
    )

    return _normalize_decision_payload(
        {
            "decision": decision,
            "size_multiplier": size_mult,
            "confidence": confidence,
            "thesis_zh": thesis_zh,
            "thesis_en": thesis_en,
            "risk_notes_zh": risk_notes_zh,
            "risk_notes_en": risk_notes_en,
            "invalidation_price": ctx["invalidation_price"],
        },
        ctx,
        model_used="quant_fallback",
        source="quant_fallback",
        latency_ms=0.0,
        error=error,
    )


class GeminiDecisionAdvisor:
    """Google AI (Gemini) Trading Decision Agent using the official google-genai SDK."""

    def __init__(self, settings: GeminiSettings | None = None) -> None:
        self.settings: GeminiSettings = settings or load_gemini_settings()

    def reload_settings(self, settings: GeminiSettings | None = None) -> GeminiSettings:
        self.settings = settings or load_gemini_settings()
        return self.settings

    def get_public_status(self) -> dict[str, Any]:
        return self.settings.public_dict(sdk_available=GENAI_SDK_AVAILABLE)

    def _build_client(self) -> Any:
        if not GENAI_SDK_AVAILABLE or genai is None or genai_types is None:
            raise RuntimeError("google-genai SDK is not installed in .venv")
        if not self.settings.configured:
            raise RuntimeError("GEMINI_API_KEY is not configured")

        http_kwargs: dict[str, Any] = {"timeout": 30_000}
        proxy = (self.settings.proxy_url or "").strip()
        if proxy:
            http_kwargs["client_args"] = {"proxy": proxy}

        return genai.Client(
            api_key=self.settings.api_key.strip(),
            http_options=genai_types.HttpOptions(**http_kwargs),
        )

    def advise_sync(
        self,
        *,
        forecast: dict[str, Any] | Any,
        signal: dict[str, Any] | Any,
        quote: dict[str, Any] | None = None,
        account_info: dict[str, Any] | None = None,
        mt5_open_positions: list[dict[str, Any]] | None = None,
        jev_result: dict[str, Any] | None = None,
        ict_summary: dict[str, Any] | None = None,
        model_override: str | None = None,
    ) -> dict[str, Any]:
        """Synchronously call Google Gemini (or return honest quant_fallback if unconfigured/failed)."""
        ctx = build_decision_context(
            forecast=forecast,
            signal=signal,
            quote=quote,
            account_info=account_info,
            mt5_open_positions=mt5_open_positions,
            jev_result=jev_result,
            ict_summary=ict_summary,
        )
        target_model = (model_override or self.settings.model or DEFAULT_GEMINI_MODEL).strip()

        if not self.settings.configured:
            return build_quant_fallback_decision(
                ctx,
                configured_model=target_model,
                error=None,
            )

        if not GENAI_SDK_AVAILABLE or genai_types is None:
            return build_quant_fallback_decision(
                ctx,
                configured_model=target_model,
                error="google-genai SDK unavailable",
            )

        user_prompt = (
            "Analyze this live Kronos K-line 100-path forecast + MT5 portfolio snapshot and "
            "output your strict structured JSON trade decision:\n"
            + json.dumps(ctx, ensure_ascii=False, indent=2)
        )

        t0 = time.perf_counter()
        try:
            client = self._build_client()
            config = genai_types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                temperature=0.15,
                response_mime_type="application/json",
                response_schema=GeminiDecisionSchema,
            )
            response = client.models.generate_content(
                model=target_model,
                contents=user_prompt,
                config=config,
            )
            latency_ms = (time.perf_counter() - t0) * 1000.0

            parsed_obj = getattr(response, "parsed", None)
            if isinstance(parsed_obj, BaseModel):
                raw_dict = parsed_obj.model_dump()
            elif isinstance(parsed_obj, dict):
                raw_dict = parsed_obj
            else:
                raw_dict = _extract_json_block(getattr(response, "text", "") or "")

            return _normalize_decision_payload(
                raw_dict,
                ctx,
                model_used=target_model,
                source="gemini_live",
                latency_ms=latency_ms,
                error=None,
            )
        except Exception as exc:
            latency_ms = (time.perf_counter() - t0) * 1000.0
            err_msg = f"{type(exc).__name__}: {str(exc)[:220]}"
            logger.warning("Gemini live decision failed (%s); returning honest quant_fallback", err_msg)
            fallback = build_quant_fallback_decision(
                ctx,
                configured_model=target_model,
                error=err_msg,
            )
            fallback["latency_ms"] = round(latency_ms, 1)
            return fallback

    async def advise(
        self,
        *,
        forecast: dict[str, Any] | Any,
        signal: dict[str, Any] | Any,
        quote: dict[str, Any] | None = None,
        account_info: dict[str, Any] | None = None,
        mt5_open_positions: list[dict[str, Any]] | None = None,
        jev_result: dict[str, Any] | None = None,
        ict_summary: dict[str, Any] | None = None,
        model_override: str | None = None,
    ) -> dict[str, Any]:
        """Non-blocking async wrapper for FastAPI routes."""
        return await asyncio.to_thread(
            self.advise_sync,
            forecast=forecast,
            signal=signal,
            quote=quote,
            account_info=account_info,
            mt5_open_positions=mt5_open_positions,
            jev_result=jev_result,
            ict_summary=ict_summary,
            model_override=model_override,
        )
