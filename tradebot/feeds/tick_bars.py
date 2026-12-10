from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import numpy as np
import pandas as pd


class TickBarEngine:
    """High-precision sub-minute tick-bar aggregator for MT5 millisecond ticks.

    Incrementally caches raw millisecond ticks per symbol (deduplicated by time_ms)
    and resamples them into exact 5s (S5), 15s (S15), and 30s (S30) OHLCV +
    Microstructure bars containing:
      - open, high, low, close, volume (tick count), ts (integer Unix sec)
      - upticks, downticks, delta, ofi (Order Flow Imbalance), cvd (Cumulative Volume Delta)
      - vwap (rolling 30-minute tick-weighted VWAP)
      - tick_intensity (bar tick arrival rate / rolling 20-bar mean)
      - spread_bps (mean bid-ask spread in basis points)
    """

    def __init__(self, max_ticks_per_symbol: int = 90000) -> None:
        self.max_ticks = max_ticks_per_symbol
        self._ticks_by_symbol: dict[str, list[dict[str, Any]]] = {}
        self._last_time_str: dict[str, str] = {}

    def has_history(self, symbol: str) -> bool:
        return len(self._ticks_by_symbol.get(symbol, [])) >= 100

    def get_last_timestamp(self, symbol: str) -> datetime | None:
        raw = self._last_time_str.get(symbol)
        if not raw:
            return None
        try:
            clean = raw.rstrip("Z").split(".")[0]
            return datetime.fromisoformat(clean)
        except ValueError:
            return None

    def ingest_ticks(self, symbol: str, ticks: list[dict[str, Any]]) -> int:
        if not ticks:
            return len(self._ticks_by_symbol.get(symbol, []))
        existing = self._ticks_by_symbol.get(symbol, [])
        if not existing:
            clean = [t for t in ticks if t.get("time_ms") and float(t.get("bid", 0)) > 0]
            clean = clean[-self.max_ticks :]
            self._ticks_by_symbol[symbol] = clean
            if clean:
                self._last_time_str[symbol] = str(clean[-1]["time_ms"])
            return len(clean)

        # Deduplicate overlap boundary cleanly by (time_ms, bid, ask)
        tail_keys = {
            (str(t["time_ms"]), float(t["bid"]), float(t["ask"]))
            for t in existing[-200:]
        }
        added = []
        last_ts = self._last_time_str.get(symbol, "")
        for t in ticks:
            tms = str(t.get("time_ms") or "")
            bid = float(t.get("bid") or 0.0)
            ask = float(t.get("ask") or bid)
            if not tms or bid <= 0:
                continue
            key = (tms, bid, ask)
            if key in tail_keys:
                continue
            if last_ts and tms < last_ts[:19]:
                continue
            added.append({"time_ms": tms, "bid": bid, "ask": ask, "mid": (bid + ask) / 2.0, "spread": max(0.0, ask - bid)})
            tail_keys.add(key)

        if added:
            merged = existing + added
            if len(merged) > self.max_ticks:
                merged = merged[-self.max_ticks :]
            self._ticks_by_symbol[symbol] = merged
            self._last_time_str[symbol] = str(merged[-1]["time_ms"])
        return len(self._ticks_by_symbol[symbol])

    def get_raw_ticks(self, symbol: str, limit: int = 200) -> list[dict[str, Any]]:
        return self._ticks_by_symbol.get(symbol, [])[-limit:]

    def build_bars_df(self, symbol: str, seconds: int = 15, limit: int = 420) -> pd.DataFrame:
        ticks = self._ticks_by_symbol.get(symbol, [])
        if len(ticks) < 5:
            return pd.DataFrame()

        df = pd.DataFrame(ticks)
        df["dt"] = pd.to_datetime(df["time_ms"], utc=True, format="mixed", errors="coerce")
        df = df.dropna(subset=["dt"]).sort_values("dt").set_index("dt")
        if df.empty:
            return pd.DataFrame()

        df["mid"] = (df["bid"].astype(float) + df["ask"].astype(float)) / 2.0
        df["spread"] = (df["ask"].astype(float) - df["bid"].astype(float)).clip(lower=0.0)
        dmid = df["mid"].diff().fillna(0.0)
        df["up"] = (dmid > 0).astype(float)
        df["dn"] = (dmid < 0).astype(float)

        rule = f"{int(seconds)}s"
        ohlc = df["mid"].resample(rule).ohlc()
        vol = df["mid"].resample(rule).count().rename("volume")
        up = df["up"].resample(rule).sum().rename("upticks")
        dn = df["dn"].resample(rule).sum().rename("downticks")
        spr = df["spread"].resample(rule).mean().rename("spread")

        out = pd.concat([ohlc, vol, up, dn, spr], axis=1)
        out = out[out["volume"] > 0].dropna(subset=["open", "high", "low", "close"]).copy()
        if out.empty:
            return pd.DataFrame()

        out["delta"] = out["upticks"] - out["downticks"]
        out["ofi"] = out["delta"] / (out["upticks"] + out["downticks"]).clip(lower=1.0)
        out["cvd"] = out["delta"].cumsum()
        out["spread_bps"] = (out["spread"] / out["close"].clip(lower=1e-9)) * 10000.0
        out["tick_intensity"] = out["volume"] / out["volume"].rolling(20, min_periods=3).mean().clip(lower=1.0)

        # Rolling 30-minute tick-volume VWAP
        vwap_win = max(40, int(1800 / max(seconds, 5)))
        tp = (out["high"] + out["low"] + out["close"]) / 3.0
        out["vwap"] = (
            (tp * out["volume"]).rolling(vwap_win, min_periods=10).sum()
            / out["volume"].rolling(vwap_win, min_periods=10).sum().clip(lower=1.0)
        ).bfill()

        out["ts"] = ((out.index - pd.Timestamp("1970-01-01", tz="UTC")) // pd.Timedelta(seconds=1)).astype(int)
        out["time"] = out.index.strftime("%Y-%m-%dT%H:%M:%S")
        out["dt"] = out.index
        return out.tail(limit)

    def build_bars_list(self, symbol: str, seconds: int = 15, limit: int = 420) -> list[dict[str, Any]]:
        df = self.build_bars_df(symbol, seconds=seconds, limit=limit)
        if df.empty:
            return []
        records: list[dict[str, Any]] = []
        for _, r in df.iterrows():
            records.append(
                {
                    "time": str(r["time"]),
                    "ts": int(r["ts"]),
                    "open": float(r["open"]),
                    "high": float(r["high"]),
                    "low": float(r["low"]),
                    "close": float(r["close"]),
                    "volume": float(r["volume"]),
                    "upticks": float(r["upticks"]),
                    "downticks": float(r["downticks"]),
                    "delta": float(r["delta"]),
                    "ofi": round(float(r["ofi"]), 4),
                    "cvd": float(r["cvd"]),
                    "vwap": float(r["vwap"]),
                    "tick_intensity": round(float(r["tick_intensity"]), 3),
                    "spread_bps": round(float(r["spread_bps"]), 3),
                }
            )
        return records
