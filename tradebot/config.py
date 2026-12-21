from __future__ import annotations

import json
import os
import tomllib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
REPORTS_DIR = DATA_DIR / "reports"
DB_PATH = Path(os.getenv("TRADEBOT_DB_PATH", str(DATA_DIR / "tradebot.duckdb")))
MCP_JSON_PATH = PROJECT_ROOT / ".mcp.json"
CODEX_TOML_PATH = PROJECT_ROOT / ".codex" / "config.toml"
ENV_PATH = PROJECT_ROOT / ".env"
ENV_LOCAL_PATH = PROJECT_ROOT / ".env.local"

GEMINI_AVAILABLE_MODELS: tuple[str, ...] = (
    "gemini-2.5-flash",
    "gemini-2.5-pro",
    "gemini-2.0-flash",
)
DEFAULT_GEMINI_MODEL: str = "gemini-2.5-flash"

JEV_AVAILABLE_MODELS: tuple[str, ...] = (
    "jev-latest",
    "jev-2026-09-15",
)
DEFAULT_JEV_BASE_URL: str = "https://api.typesafe.ai"
DEFAULT_JEV_MODEL: str = "jev-latest"

DEFAULT_FALLBACK_SYMBOLS: list[str] = [
    "USTECz",
    "BTCUSDz",
    "ETHUSDz",
    "USOILz",
    "XAGUSDz",
    "XAUUSDz",
]

MACRO_REFERENCE_SYMBOLS: list[str] = ["USTECz", "XAUUSDz", "DXYz", "US500z"]
SUBMINUTE_PERIODS: tuple[str, ...] = ("S5", "S15", "S30")
VALID_PERIODS: tuple[str, ...] = ("S5", "S15", "S30", "M1", "M5", "M15", "M30", "H1", "H4", "D1")

ASSET_MAP: dict[str, str] = {
    "BTC": "BTCUSDz",
    "ETH": "ETHUSDz",
    "SOL": "SOLUSDz",
    "XRP": "XRPUSDz",
}
PRIMARY_ASSETS: list[str] = ["BTC", "ETH", "SOL", "XRP"]


def short_symbol_label(symbol: str) -> str:
    s = str(symbol).strip()
    if len(s) > 3 and s.endswith("z"):
        return s[:-1]
    return s


def is_subminute_period(period: str) -> bool:
    return str(period).upper() in SUBMINUTE_PERIODS


def period_seconds(period: str) -> int:
    mapping = {
        "S5": 5,
        "S15": 15,
        "S30": 30,
        "M1": 60,
        "M5": 300,
        "M15": 900,
        "M30": 1800,
        "H1": 3600,
        "H4": 14400,
        "D1": 86400,
    }
    return mapping.get(str(period).upper(), 300)


def period_to_vbt_freq(period: str) -> str:
    mapping = {
        "S5": "5s",
        "S15": "15s",
        "S30": "30s",
        "M1": "1min",
        "M5": "5min",
        "M15": "15min",
        "M30": "30min",
        "H1": "1h",
        "H4": "4h",
        "D1": "1D",
    }
    return mapping.get(str(period).upper(), "5min")


def period_to_lookback_hours(period: str) -> int:
    mapping = {
        "S5": 2,
        "S15": 3,
        "S30": 4,
        "M1": 36,
        "M5": 180,
        "M15": 480,
        "M30": 960,
        "H1": 1920,
        "H4": 6000,
        "D1": 36000,
    }
    return mapping.get(str(period).upper(), 180)


@dataclass(frozen=True)
class MCPServerConfig:
    name: str
    url: str
    headers: dict[str, str] = field(default_factory=dict)
    enabled: bool = True


@dataclass(frozen=True)
class RiskLimits:
    entry_score_min: float = 60.0
    min_edge_cents: float = 2.5
    max_spread_cents: float = 3.0
    kelly_fraction: float = 0.25
    max_risk_per_trade_pct: float = 0.02
    max_min_lot_risk_pct: float = 0.04
    max_daily_drawdown_pct: float = 0.03
    cooldown_seconds: int = 90
    min_lot: float = 0.01
    max_lot: float = 0.05
    max_open_positions: int = 4
    max_margin_utilization_pct: float = 0.25
    min_tp_to_cost_ratio: float = 3.0  # Reject sub-cost micro-noise entries
    round_trip_comm_bps: float = 2.2
    sl_atr_mult: float = 1.6
    tp_atr_mult: float = 2.2
    cycle_seconds: int = 300


@dataclass
class GeminiSettings:
    api_key: str = ""
    model: str = DEFAULT_GEMINI_MODEL
    proxy_url: str = ""

    @property
    def configured(self) -> bool:
        return bool(self.api_key.strip())

    def public_dict(self, sdk_available: bool = True) -> dict[str, Any]:
        live_ready = self.configured and sdk_available
        return {
            "configured": self.configured,
            "model": self.model or DEFAULT_GEMINI_MODEL,
            "available_models": list(GEMINI_AVAILABLE_MODELS),
            "key_masked": mask_secret(self.api_key),
            "sdk_available": bool(sdk_available),
            "source_mode": "gemini_live" if live_ready else "quant_fallback",
        }


@dataclass
class JevSettings:
    api_key: str = ""
    base_url: str = DEFAULT_JEV_BASE_URL
    model: str = DEFAULT_JEV_MODEL
    enabled: bool = True
    veto_skips_gemini: bool = True
    timeout_ms: int = 2500
    proxy_url: str = ""

    @property
    def configured(self) -> bool:
        return bool(self.api_key.strip())

    def public_dict(
        self,
        last_latency_ms: float | None = None,
        last_error: str | None = None,
    ) -> dict[str, Any]:
        return {
            "configured": self.configured,
            "enabled": bool(self.enabled),
            "base_url": (self.base_url or DEFAULT_JEV_BASE_URL).rstrip("/"),
            "model": self.model or DEFAULT_JEV_MODEL,
            "available_models": list(JEV_AVAILABLE_MODELS),
            "key_masked": mask_secret(self.api_key, visible_tail=4),
            "veto_skips_gemini": bool(self.veto_skips_gemini),
            "timeout_ms": int(self.timeout_ms),
            "source_mode": "jev_live" if self.configured else "calibrated_local_fallback",
            "last_latency_ms": last_latency_ms,
            "last_error": last_error,
        }


@dataclass
class TelegramSettings:
    bot_token: str = ""
    chat_id: str = ""
    enabled: bool = False
    cooldown_seconds: int = 300
    proxy_url: str = ""

    @property
    def configured(self) -> bool:
        return bool(self.bot_token.strip() and self.chat_id.strip())

    def public_dict(
        self,
        last_sent_at: str | None = None,
        last_error: str | None = None,
    ) -> dict[str, Any]:
        return {
            "configured": self.configured,
            "enabled": bool(self.enabled),
            "chat_id_masked": mask_secret(self.chat_id, visible_tail=4),
            "bot_token_masked": mask_secret(self.bot_token, visible_tail=4),
            "cooldown_seconds": int(self.cooldown_seconds),
            "last_sent_at": last_sent_at,
            "last_error": last_error,
        }


def mask_secret(value: str | None, visible_tail: int = 4) -> str:
    raw = str(value or "").strip()
    if not raw:
        return ""
    if len(raw) <= visible_tail + 2:
        return "****"
    return f"****{raw[-visible_tail:]}"


def _parse_env_file(path: Path) -> dict[str, str]:
    parsed: dict[str, str] = {}
    if not path.exists():
        return parsed
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return parsed
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
            val = val[1:-1]
        if key:
            parsed[key] = val
    return parsed


def _write_env_file(path: Path, data: dict[str, str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Local runtime configuration (gitignored - never commit secrets)",
    ]
    for k in sorted(data.keys()):
        v = str(data[k]).replace("\n", "").replace("\r", "")
        if any(ch in v for ch in (" ", "#", '"', "'")):
            escaped = v.replace("\\", "\\\\").replace('"', '\\"')
            lines.append(f'{k}="{escaped}"')
        else:
            lines.append(f"{k}={v}")
    tmp_path = path.with_suffix(path.suffix + ".tmp")
    tmp_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    try:
        os.chmod(tmp_path, 0o600)
    except OSError:
        pass
    tmp_path.replace(path)
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass


def load_runtime_env(
    env_path: Path = ENV_PATH,
    local_path: Path = ENV_LOCAL_PATH,
) -> dict[str, str]:
    """Merge .env < process environment < .env.local (UI runtime overrides)."""
    merged: dict[str, str] = {}
    merged.update(_parse_env_file(env_path))
    for key in (
        "GEMINI_API_KEY",
        "GOOGLE_API_KEY",
        "GEMINI_MODEL",
        "TYPESAFE_API_KEY",
        "JEV_API_KEY",
        "TYPESAFE_BASE_URL",
        "JEV_BASE_URL",
        "TYPESAFE_DEFAULT_MODEL",
        "JEV_MODEL",
        "JEV_ENABLED",
        "JEV_VETO_SKIPS_GEMINI",
        "JEV_TIMEOUT_MS",
        "TELEGRAM_BOT_TOKEN",
        "TELEGRAM_CHAT_ID",
        "TELEGRAM_ENABLED",
        "TELEGRAM_COOLDOWN_SECONDS",
        "HTTPS_PROXY",
        "https_proxy",
        "HTTP_PROXY",
        "http_proxy",
    ):
        env_val = os.getenv(key)
        if env_val is not None and env_val.strip() != "":
            merged[key] = env_val.strip()
    local_vals = _parse_env_file(local_path)
    for k, v in local_vals.items():
        merged[k] = v
    return merged


def _resolve_proxy_url(env_map: dict[str, str]) -> str:
    for key in ("HTTPS_PROXY", "https_proxy", "HTTP_PROXY", "http_proxy"):
        val = str(env_map.get(key) or "").strip()
        if val:
            return val
    return ""


def load_gemini_settings(
    env_path: Path = ENV_PATH,
    local_path: Path = ENV_LOCAL_PATH,
) -> GeminiSettings:
    env_map = load_runtime_env(env_path=env_path, local_path=local_path)
    api_key = str(env_map.get("GEMINI_API_KEY") or env_map.get("GOOGLE_API_KEY") or "").strip()
    model = str(env_map.get("GEMINI_MODEL") or DEFAULT_GEMINI_MODEL).strip() or DEFAULT_GEMINI_MODEL
    return GeminiSettings(
        api_key=api_key,
        model=model,
        proxy_url=_resolve_proxy_url(env_map),
    )


def load_telegram_settings(
    env_path: Path = ENV_PATH,
    local_path: Path = ENV_LOCAL_PATH,
) -> TelegramSettings:
    env_map = load_runtime_env(env_path=env_path, local_path=local_path)
    bot_token = str(env_map.get("TELEGRAM_BOT_TOKEN") or "").strip()
    chat_id = str(env_map.get("TELEGRAM_CHAT_ID") or "").strip()
    enabled_raw = str(env_map.get("TELEGRAM_ENABLED") or "").strip().lower()
    enabled = enabled_raw in ("1", "true", "yes", "on")
    try:
        cooldown = max(10, int(env_map.get("TELEGRAM_COOLDOWN_SECONDS") or 300))
    except (TypeError, ValueError):
        cooldown = 300
    return TelegramSettings(
        bot_token=bot_token,
        chat_id=chat_id,
        enabled=enabled,
        cooldown_seconds=cooldown,
        proxy_url=_resolve_proxy_url(env_map),
    )


def load_jev_settings(
    env_path: Path = ENV_PATH,
    local_path: Path = ENV_LOCAL_PATH,
) -> JevSettings:
    env_map = load_runtime_env(env_path=env_path, local_path=local_path)
    api_key = str(env_map.get("TYPESAFE_API_KEY") or env_map.get("JEV_API_KEY") or "").strip()
    base_url = (
        str(env_map.get("TYPESAFE_BASE_URL") or env_map.get("JEV_BASE_URL") or DEFAULT_JEV_BASE_URL)
        .strip()
        .rstrip("/")
        or DEFAULT_JEV_BASE_URL
    )
    model = (
        str(env_map.get("TYPESAFE_DEFAULT_MODEL") or env_map.get("JEV_MODEL") or DEFAULT_JEV_MODEL)
        .strip()
        or DEFAULT_JEV_MODEL
    )
    enabled_raw = str(env_map.get("JEV_ENABLED") or "true").strip().lower()
    enabled = enabled_raw not in ("0", "false", "no", "off")
    veto_raw = str(env_map.get("JEV_VETO_SKIPS_GEMINI") or "true").strip().lower()
    veto_skips_gemini = veto_raw not in ("0", "false", "no", "off")
    try:
        timeout_ms = max(300, min(15000, int(env_map.get("JEV_TIMEOUT_MS") or 2500)))
    except (TypeError, ValueError):
        timeout_ms = 2500
    return JevSettings(
        api_key=api_key,
        base_url=base_url,
        model=model,
        enabled=enabled,
        veto_skips_gemini=veto_skips_gemini,
        timeout_ms=timeout_ms,
        proxy_url=_resolve_proxy_url(env_map),
    )


def save_runtime_settings(
    *,
    gemini_api_key: str | None = None,
    gemini_model: str | None = None,
    telegram_bot_token: str | None = None,
    telegram_chat_id: str | None = None,
    telegram_enabled: bool | None = None,
    telegram_cooldown_seconds: int | None = None,
    jev_api_key: str | None = None,
    jev_base_url: str | None = None,
    jev_model: str | None = None,
    jev_enabled: bool | None = None,
    jev_veto_skips_gemini: bool | None = None,
    jev_timeout_ms: int | None = None,
    env_path: Path = ENV_PATH,
    local_path: Path = ENV_LOCAL_PATH,
) -> tuple[GeminiSettings, TelegramSettings]:
    """Persist runtime Gemini, JEV & Telegram settings into gitignored .env.local.

    Empty or None secret fields preserve existing stored secrets.
    Pass '__CLEAR__' explicitly to clear a stored secret.
    """
    existing = _parse_env_file(local_path)

    def _apply_secret(env_key: str, new_val: str | None) -> None:
        if new_val is None:
            return
        cleaned = str(new_val).strip()
        if cleaned == "__CLEAR__":
            existing.pop(env_key, None)
        elif cleaned:
            existing[env_key] = cleaned

    _apply_secret("GEMINI_API_KEY", gemini_api_key)
    if gemini_model is not None and str(gemini_model).strip():
        existing["GEMINI_MODEL"] = str(gemini_model).strip()
    _apply_secret("TELEGRAM_BOT_TOKEN", telegram_bot_token)
    _apply_secret("TELEGRAM_CHAT_ID", telegram_chat_id)
    if telegram_enabled is not None:
        existing["TELEGRAM_ENABLED"] = "true" if bool(telegram_enabled) else "false"
    if telegram_cooldown_seconds is not None:
        existing["TELEGRAM_COOLDOWN_SECONDS"] = str(max(10, int(telegram_cooldown_seconds)))

    _apply_secret("TYPESAFE_API_KEY", jev_api_key)
    if jev_api_key is not None and str(jev_api_key).strip() == "__CLEAR__":
        existing.pop("JEV_API_KEY", None)
    if jev_base_url is not None and str(jev_base_url).strip():
        existing["TYPESAFE_BASE_URL"] = str(jev_base_url).strip().rstrip("/")
    if jev_model is not None and str(jev_model).strip():
        existing["JEV_MODEL"] = str(jev_model).strip()
    if jev_enabled is not None:
        existing["JEV_ENABLED"] = "true" if bool(jev_enabled) else "false"
    if jev_veto_skips_gemini is not None:
        existing["JEV_VETO_SKIPS_GEMINI"] = "true" if bool(jev_veto_skips_gemini) else "false"
    if jev_timeout_ms is not None:
        existing["JEV_TIMEOUT_MS"] = str(max(300, min(15000, int(jev_timeout_ms))))

    _write_env_file(local_path, existing)
    return (
        load_gemini_settings(env_path=env_path, local_path=local_path),
        load_telegram_settings(env_path=env_path, local_path=local_path),
    )


@dataclass
class AppConfig:
    mcp_servers: dict[str, MCPServerConfig]
    risk: RiskLimits = field(default_factory=RiskLimits)
    execution_mode: str = "monitor"
    mt5_only_market_data: bool = True
    server_host: str = "127.0.0.1"
    server_port: int = 8787
    codex_config_valid: bool = False
    gemini: GeminiSettings = field(default_factory=GeminiSettings)
    telegram: TelegramSettings = field(default_factory=TelegramSettings)
    jev: JevSettings = field(default_factory=JevSettings)


def load_mcp_configs() -> tuple[dict[str, MCPServerConfig], bool]:
    servers: dict[str, MCPServerConfig] = {}
    codex_valid = False

    if MCP_JSON_PATH.exists():
        raw: dict[str, Any] = json.loads(MCP_JSON_PATH.read_text(encoding="utf-8"))
        for name, cfg in raw.get("mcpServers", {}).items():
            servers[name] = MCPServerConfig(
                name=name,
                url=str(cfg["url"]),
                headers=dict(cfg.get("headers", {})),
                enabled=True,
            )

    if CODEX_TOML_PATH.exists():
        toml_raw = tomllib.loads(CODEX_TOML_PATH.read_text(encoding="utf-8"))
        codex_servers = toml_raw.get("mcp_servers", {})
        if codex_servers:
            codex_valid = True
        for name, cfg in codex_servers.items():
            if name not in servers:
                servers[name] = MCPServerConfig(
                    name=name,
                    url=str(cfg["url"]),
                    headers=dict(cfg.get("http_headers", {})),
                    enabled=bool(cfg.get("enabled", True)),
                )

    env_tok = os.getenv("MT5_MCP_TOKEN", "").strip()
    env_hdr = {"Authorization": f"Bearer {env_tok}"} if env_tok else {}
    if "terminal" not in servers:
        servers["terminal"] = MCPServerConfig(
            name="terminal",
            url=os.getenv("MT5_TERMINAL_MCP_URL", "http://127.0.0.1:22346/mcp"),
            headers=dict(env_hdr),
        )
    if "metaeditor" not in servers:
        servers["metaeditor"] = MCPServerConfig(
            name="metaeditor",
            url=os.getenv("MT5_METAEDITOR_MCP_URL", "http://127.0.0.1:22345/mcp"),
            headers=dict(env_hdr),
        )

    return servers, codex_valid


def load_config() -> AppConfig:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    servers, codex_valid = load_mcp_configs()
    return AppConfig(
        mcp_servers=servers,
        codex_config_valid=codex_valid,
        gemini=load_gemini_settings(),
        telegram=load_telegram_settings(),
        jev=load_jev_settings(),
    )
