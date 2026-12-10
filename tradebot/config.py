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
DB_PATH = DATA_DIR / "tradebot.duckdb"
MCP_JSON_PATH = PROJECT_ROOT / ".mcp.json"
CODEX_TOML_PATH = PROJECT_ROOT / ".codex" / "config.toml"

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
        "M1": 16,
        "M5": 96,
        "M15": 168,
        "M30": 336,
        "H1": 720,
        "H4": 2160,
        "D1": 8760,
    }
    return mapping.get(str(period).upper(), 96)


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
class AppConfig:
    mcp_servers: dict[str, MCPServerConfig]
    risk: RiskLimits = field(default_factory=RiskLimits)
    execution_mode: str = "monitor"
    mt5_only_market_data: bool = True
    server_host: str = "127.0.0.1"
    server_port: int = 8787
    codex_config_valid: bool = False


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
    return AppConfig(mcp_servers=servers, codex_config_valid=codex_valid)
