from __future__ import annotations

import html
import logging
import time
from datetime import datetime, timezone
from typing import Any

import httpx

from tradebot.config import TelegramSettings, load_telegram_settings, mask_secret

logger = logging.getLogger(__name__)

TELEGRAM_API_BASE = "https://api.telegram.org"


def _escape(val: Any) -> str:
    return html.escape(str(val if val is not None else ""))


def _as_dict(obj: Any) -> dict[str, Any]:
    if obj is None:
        return {}
    if isinstance(obj, dict):
        return obj
    if hasattr(obj, "to_dict") and callable(obj.to_dict):
        return dict(obj.to_dict())
    return {}


class TelegramNotifier:
    """Telegram Bot API alert sender with per-symbol cooldown deduplication and proxy support."""

    def __init__(
        self,
        settings: TelegramSettings | None = None,
        *,
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        self.settings: TelegramSettings = settings or load_telegram_settings()
        self._injected_client = http_client
        self._last_sent_by_symbol: dict[str, float] = {}
        self.last_sent_at: str | None = None
        self.last_error: str | None = None

    def reload_settings(self, settings: TelegramSettings | None = None) -> TelegramSettings:
        self.settings = settings or load_telegram_settings()
        return self.settings

    def get_public_status(self) -> dict[str, Any]:
        return self.settings.public_dict(
            last_sent_at=self.last_sent_at,
            last_error=self.last_error,
        )

    def _build_client(self) -> httpx.AsyncClient:
        proxy = (self.settings.proxy_url or "").strip() or None
        return httpx.AsyncClient(
            proxy=proxy,
            trust_env=True,
            timeout=15.0,
        )

    def is_on_cooldown(self, symbol: str, now: float | None = None) -> tuple[bool, float]:
        ts_now = time.monotonic() if now is None else now
        sym_key = str(symbol or "").upper()
        last = self._last_sent_by_symbol.get(sym_key)
        if last is None:
            return False, 0.0
        elapsed = ts_now - last
        remaining = float(self.settings.cooldown_seconds) - elapsed
        if remaining > 0:
            return True, remaining
        return False, 0.0

    def reset_cooldown(self, symbol: str | None = None) -> None:
        if symbol is None:
            self._last_sent_by_symbol.clear()
        else:
            self._last_sent_by_symbol.pop(str(symbol).upper(), None)

    @staticmethod
    def format_signal_message(
        *,
        symbol: str,
        timeframe: str,
        forecast: dict[str, Any] | Any,
        signal: dict[str, Any] | Any,
        gemini: dict[str, Any] | None = None,
    ) -> str:
        fc = _as_dict(forecast)
        sig = _as_dict(signal)
        gem = _as_dict(gemini)

        decision = str(
            gem.get("decision") or sig.get("quant_decision") or sig.get("decision") or "SKIP"
        ).upper()
        direction = str(sig.get("direction") or "NONE").upper()
        icon = "🟢" if direction == "LONG" else ("🔴" if direction == "SHORT" else "⚪")
        badge = "⚡ EXECUTE" if decision == "EXECUTE" else f"🟡 {decision}"

        entry = sig.get("entry", 0.0)
        sl = sig.get("stop_loss", sig.get("sl", 0.0))
        tp = sig.get("take_profit", sig.get("tp", 0.0))
        tp_cnt = sig.get("tp_first_count", 0)
        sl_cnt = sig.get("sl_first_count", 0)
        n_samples = sig.get("n_samples", fc.get("n_samples", 100))
        p_tp = float(sig.get("p_tp_before_sl", 0.0)) * 100.0
        ev_r = float(
            sig.get("net_ev_r") if sig.get("net_ev_r") is not None else sig.get("expected_r", 0.0)
        )
        consensus = fc.get("consensus", sig.get("consensus", "N/A"))
        size_mult = gem.get("size_multiplier", sig.get("risk_multiplier", 0.0))
        confidence = gem.get("confidence", 0)
        source = gem.get("source", "quant_fallback")
        model_used = gem.get("model_used", "quant_fallback")
        thesis_zh = gem.get("thesis_zh") or ""
        thesis_en = gem.get("thesis_en") or ""
        risk_zh = gem.get("risk_notes_zh") or ""

        lines = [
            f"{icon} <b>KRONOS × GEMINI SIGNAL</b> | <code>{_escape(symbol)}</code> ({_escape(timeframe)})",
            f"<b>Verdict:</b> {_escape(badge)} · <b>Dir:</b> {_escape(direction)} · <b>Size:</b> {float(size_mult):.2f}x · <b>Conf:</b> {int(confidence)}%",
            f"<b>Consensus:</b> <code>{_escape(consensus)}</code> ({int(n_samples)} paths)",
            f"<b>TP/SL Race:</b> TP-first <b>{int(tp_cnt)}</b> vs SL-first <b>{int(sl_cnt)}</b> · P(TP&lt;SL)=<b>{p_tp:.1f}%</b> · Net EV=<b>{ev_r:+.2f}R</b>",
            f"<b>Levels:</b> Entry <code>{_escape(entry)}</code> | SL <code>{_escape(sl)}</code> | TP <code>{_escape(tp)}</code>",
            f"<b>Advisor:</b> <code>{_escape(model_used)}</code> ({_escape(source)})",
        ]
        if thesis_zh:
            lines.append(f"<b>逻辑:</b> {_escape(thesis_zh)}")
        if thesis_en:
            lines.append(f"<b>Thesis:</b> {_escape(thesis_en)}")
        if risk_zh:
            lines.append(f"<b>风控:</b> {_escape(risk_zh)}")
        lines.append("<i>Shadow/Alert mode — verify in MT5 terminal before live execution.</i>")
        return "\n".join(lines)

    async def _post_send_message(self, text: str) -> dict[str, Any]:
        if not self.settings.configured:
            err = "Telegram bot_token and chat_id are not configured"
            self.last_error = err
            return {
                "ok": False,
                "status_code": None,
                "message_id": None,
                "error": err,
                "chat_id_masked": mask_secret(self.settings.chat_id),
            }

        url = f"{TELEGRAM_API_BASE}/bot{self.settings.bot_token.strip()}/sendMessage"
        payload = {
            "chat_id": self.settings.chat_id.strip(),
            "text": text,
            "parse_mode": "HTML",
            "disable_web_page_preview": True,
        }

        close_after = self._injected_client is None
        client = self._injected_client or self._build_client()
        try:
            resp = await client.post(url, json=payload)
            status_code = resp.status_code
            try:
                body = resp.json()
            except Exception:
                body = {}
            if status_code == 200 and body.get("ok"):
                msg_id = (body.get("result") or {}).get("message_id")
                self.last_sent_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                self.last_error = None
                return {
                    "ok": True,
                    "status_code": status_code,
                    "message_id": msg_id,
                    "error": None,
                    "chat_id_masked": mask_secret(self.settings.chat_id),
                }
            desc = body.get("description") or resp.text[:240] or f"HTTP {status_code}"
            err = f"Telegram API error ({status_code}): {desc}"
            self.last_error = err
            return {
                "ok": False,
                "status_code": status_code,
                "message_id": None,
                "error": err,
                "chat_id_masked": mask_secret(self.settings.chat_id),
            }
        except Exception as exc:
            err = f"{type(exc).__name__}: {str(exc)[:220]}"
            self.last_error = err
            logger.warning("Telegram sendMessage failed: %s", err)
            return {
                "ok": False,
                "status_code": None,
                "message_id": None,
                "error": err,
                "chat_id_masked": mask_secret(self.settings.chat_id),
            }
        finally:
            if close_after:
                await client.aclose()

    async def send_test_alert(self) -> dict[str, Any]:
        """Send a live diagnostic alert to verify Telegram Bot API delivery."""
        now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
        text = (
            "🤖 <b>GROK // KRONOS × GEMINI TERMINAL</b>\n"
            f"Telegram alert pipeline connected successfully at <code>{now_str}</code>.\n"
            f"Cooldown: <code>{int(self.settings.cooldown_seconds)}s</code> per symbol · "
            f"Auto-alerts: <b>{'ENABLED' if self.settings.enabled else 'PAUSED'}</b>"
        )
        return await self._post_send_message(text)

    async def notify_signal(
        self,
        *,
        symbol: str,
        timeframe: str,
        forecast: dict[str, Any] | Any,
        signal: dict[str, Any] | Any,
        gemini: dict[str, Any] | None = None,
        force: bool = False,
        ignore_disabled: bool = False,
    ) -> dict[str, Any]:
        """Send a Telegram alert when decision is EXECUTE or REDUCE_SIZE, honoring per-symbol cooldown."""
        gem = _as_dict(gemini)
        sig = _as_dict(signal)
        decision = str(
            gem.get("decision") or sig.get("quant_decision") or sig.get("decision") or "SKIP"
        ).upper()

        if decision not in ("EXECUTE", "REDUCE_SIZE"):
            return {
                "attempted": False,
                "sent": False,
                "skipped_reason": f"decision_is_{decision.lower()}",
                "error": None,
            }

        if not force and not ignore_disabled and not self.settings.enabled:
            return {
                "attempted": False,
                "sent": False,
                "skipped_reason": "telegram_disabled",
                "error": None,
            }

        if not self.settings.configured:
            return {
                "attempted": False,
                "sent": False,
                "skipped_reason": "telegram_not_configured",
                "error": None,
            }

        on_cd, remaining = self.is_on_cooldown(symbol)
        if on_cd and not force:
            return {
                "attempted": False,
                "sent": False,
                "skipped_reason": f"cooldown_active_{int(round(remaining))}s",
                "error": None,
            }

        msg = self.format_signal_message(
            symbol=symbol,
            timeframe=timeframe,
            forecast=forecast,
            signal=signal,
            gemini=gemini,
        )
        res = await self._post_send_message(msg)
        if res.get("ok"):
            self._last_sent_by_symbol[str(symbol).upper()] = time.monotonic()
            return {
                "attempted": True,
                "sent": True,
                "skipped_reason": None,
                "message_id": res.get("message_id"),
                "error": None,
            }
        return {
            "attempted": True,
            "sent": False,
            "skipped_reason": None,
            "message_id": None,
            "error": res.get("error"),
        }
