from __future__ import annotations

import asyncio
import logging
import math
import threading
import time
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any

import numpy as np
import pandas as pd
import torch
import torch.nn.functional as F

from tradebot.config import period_seconds
from tradebot.kronos.signal_engine import compute_atr, infer_price_digits
from tradebot.kronos.vendor.kronos import (
    Kronos,
    KronosTokenizer,
    calc_time_stamps,
    sample_from_logits,
)

logger = logging.getLogger(__name__)

DEFAULT_MODEL_ID = "NeoQuasar/Kronos-small"
DEFAULT_TOKENIZER_ID = "NeoQuasar/Kronos-Tokenizer-base"
DEFAULT_MAX_CONTEXT = 512


def detect_torch_device(preferred: str | None = None) -> str:
    if preferred:
        return preferred
    if torch.cuda.is_available():
        return "cuda:0"
    if hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
        return "mps"
    return "cpu"


def _compute_ema(values: np.ndarray, span: int) -> float:
    if values.size == 0:
        return 0.0
    if values.size == 1:
        return float(values[0])
    alpha = 2.0 / (span + 1.0)
    ema = float(values[0])
    for v in values[1:]:
        ema = alpha * float(v) + (1.0 - alpha) * ema
    return ema


def _compute_rsi(closes: np.ndarray, period: int = 14) -> float:
    if closes.size < period + 1:
        return 50.0
    deltas = np.diff(closes)
    gains = np.where(deltas > 0, deltas, 0.0)
    losses = np.where(deltas < 0, -deltas, 0.0)
    avg_gain = float(np.mean(gains[:period]))
    avg_loss = float(np.mean(losses[:period]))
    for i in range(period, len(deltas)):
        avg_gain = (avg_gain * (period - 1) + float(gains[i])) / period
        avg_loss = (avg_loss * (period - 1) + float(losses[i])) / period
    if avg_loss <= 1e-12:
        return 100.0 if avg_gain > 0 else 50.0
    rs = avg_gain / avg_loss
    return float(100.0 - (100.0 / (1.0 + rs)))


def _apply_rope_pos(tensor: torch.Tensor, rotary: Any, start_pos: int) -> torch.Tensor:
    seq_len = tensor.shape[-2]
    total = start_pos + seq_len
    cos, sin = rotary._update_cos_sin_cache(tensor, total)
    c = cos[:, :, start_pos:total, :]
    s = sin[:, :, start_pos:total, :]
    x1, x2 = tensor.chunk(2, dim=-1)
    rot = torch.cat((-x2, x1), dim=-1)
    return (tensor * c) + (rot * s)


def _select_representative_paths(
    closes_2d: np.ndarray,
    last_close: float,
    k: int = 25,
    digits: int = 2,
) -> tuple[list[list[float]], list[dict[str, Any]]]:
    """Select k quantile-spaced representative trajectories spanning bearish to bullish."""
    n = closes_2d.shape[0]
    if n == 0:
        return [], []
    k = max(1, min(k, n))
    finals = closes_2d[:, -1]
    order = np.argsort(finals)
    if k == n:
        idxs = order
    else:
        grid = np.linspace(0, n - 1, k)
        idxs = order[np.round(grid).astype(int)]

    paths_lists: list[list[float]] = []
    paths_meta: list[dict[str, Any]] = []
    for rank, idx in enumerate(idxs):
        arr = [round(float(v), digits) for v in closes_2d[idx]]
        ret_pct = ((float(closes_2d[idx, -1]) - last_close) / last_close * 100.0) if last_close > 0 else 0.0
        paths_lists.append(arr)
        paths_meta.append(
            {
                "path_id": int(rank),
                "source_index": int(idx),
                "final_return_pct": round(ret_pct, 3),
                "final_close": arr[-1],
            }
        )
    return paths_lists, paths_meta


def _sanitize_ohlcv(paths: np.ndarray) -> np.ndarray:
    """Enforce OHLC consistency: high >= max(o,c), low <= min(o,c), volume/amount >= 0."""
    out = paths.copy()
    o = out[:, :, 0]
    h = out[:, :, 1]
    l = out[:, :, 2]
    c = out[:, :, 3]
    out[:, :, 1] = np.maximum(h, np.maximum(o, c))
    out[:, :, 2] = np.minimum(l, np.minimum(o, c))
    if out.shape[2] > 4:
        out[:, :, 4:] = np.maximum(out[:, :, 4:], 0.0)
    return out


def _normalize_bars(bars: list[dict[str, Any]], max_context: int) -> list[dict[str, Any]]:
    cleaned: list[dict[str, Any]] = []
    for b in bars:
        try:
            o = float(b["open"])
            h = float(b["high"])
            l = float(b["low"])
            c = float(b["close"])
            if not (math.isfinite(o) and math.isfinite(h) and math.isfinite(l) and math.isfinite(c)):
                continue
            if c <= 0:
                continue
            vol = float(b.get("volume", b.get("tick_volume", 1.0)) or 0.0)
            if not math.isfinite(vol) or vol < 0:
                vol = 0.0
            ts_val = b.get("ts")
            t_str = str(b.get("time", ""))
            if ts_val is None and t_str:
                dt = datetime.fromisoformat(t_str.rstrip("Z")).replace(tzinfo=timezone.utc)
                ts_val = int(dt.timestamp())
            ts_int = int(ts_val or 0)
            if not t_str and ts_int > 0:
                t_str = datetime.fromtimestamp(ts_int, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
            cleaned.append(
                {
                    "time": t_str,
                    "ts": ts_int,
                    "open": o,
                    "high": max(h, o, c),
                    "low": min(l, o, c),
                    "close": c,
                    "volume": vol,
                }
            )
        except (KeyError, TypeError, ValueError):
            continue
    cleaned.sort(key=lambda r: r["ts"])
    if len(cleaned) > max_context:
        cleaned = cleaned[-max_context:]
    return cleaned


@dataclass
class KronosForecastResult:
    symbol: str
    timeframe: str
    timestamp: str
    model_id: str
    tokenizer_id: str
    device: str
    latency_ms: float
    input_bars: int
    pred_len: int
    n_samples: int
    temperature: float
    top_p: float
    last_close: float
    last_ts: int
    bar_seconds: int
    last_bar: dict[str, Any]
    history_tail: list[dict[str, Any]]
    future_timestamps: list[int]
    future_times: list[str]
    percentiles: dict[str, list[float]]  # {p10, p25, p50, p75, p90} each len=pred_len
    percentile_steps: list[dict[str, Any]]  # [{step, ts, time, p10..p90, mean, std, high_p90, low_p10}]
    median_ohlc: list[dict[str, Any]]  # [{ts, time, open, high, low, close}]
    sample_paths: list[list[float]]  # 25 representative close paths
    sample_paths_meta: list[dict[str, Any]]
    consensus: str  # TREND_BULL | TREND_BEAR | CHOPPY | EXTREME_VOL_SKIP
    bullish_pct: float  # 0..100
    bearish_pct: float  # 0..100
    bull_path_ratio: float  # 0..1 (p_up)
    bear_path_ratio: float  # 0..1
    agreement: float  # max(p_up, 1-p_up)
    snr: float  # |mean(log_ret)| / std(log_ret)
    vol_ratio: float  # forecast_vol / realized_vol
    expected_move_pct: float  # median terminal return %
    p10_return_pct: float
    p90_return_pct: float
    dispersion_pct: float  # (p90_end - p10_end) / last_close * 100
    dispersion_atr_ratio: float
    atr: float
    atr_pct: float
    ema20: float
    ema50: float
    rsi14: float
    # Full N x H x 4 OHLC array kept in-memory for signal_engine (excluded from HTTP JSON)
    history_bars: int = 0
    paths_ohlc: np.ndarray | None = field(default=None, repr=False)

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d.pop("paths_ohlc", None)
        # Convenient aliases for cross-component compatibility
        d["generated_at"] = self.timestamp
        d["inference_ms"] = self.latency_ms
        d["context_bars"] = self.input_bars
        d["median_return_pct"] = self.expected_move_pct
        d["p_up"] = self.bull_path_ratio
        return d

    def get(self, key: str, default: Any = None) -> Any:
        return self.to_dict().get(key, default)

    def __getitem__(self, key: str) -> Any:
        return self.to_dict()[key]


class KronosModelRunner:
    """Thread-safe local Kronos-small (24.7M) K-line Foundation Model engine.

    Uses KV-cached autoregressive sampling on Apple Silicon MPS / CUDA / CPU so
    512-bar -> 24-bar x 100 Monte Carlo sample paths run in ~0.7s on Apple Silicon
    while preserving 100% independent sample trajectories (never averaging across paths).
    """

    def __init__(
        self,
        model_id: str = DEFAULT_MODEL_ID,
        tokenizer_id: str = DEFAULT_TOKENIZER_ID,
        device: str | None = None,
        max_context: int = DEFAULT_MAX_CONTEXT,
        clip: float = 5.0,
    ) -> None:
        self.model_id = model_id
        self.tokenizer_id = tokenizer_id
        self.device = detect_torch_device(device)
        self.max_context = int(max_context)
        self.clip = float(clip)

        self._lock = threading.RLock()
        self._infer_lock = threading.Lock()
        self._model: Kronos | None = None
        self._tokenizer: KronosTokenizer | None = None

        self._state: str = "not_loaded"  # not_loaded | downloading | loading | ready | error
        self._progress_pct: float = 0.0
        self._message: str = "Kronos-small not loaded yet. Click Setup or Run Forecast to load."
        self._error: str | None = None
        self._last_latency_ms: float | None = None

        # Cache: (symbol, timeframe) -> (mono_ts, last_bar_ts, last_close, n_samples, pred_len, KronosForecastResult)
        self._cache: dict[tuple[str, str], tuple[float, int, float, int, int, KronosForecastResult]] = {}
        self._latest_key: tuple[str, str] | None = None

    def get_status(self) -> dict[str, Any]:
        with self._lock:
            ready = self._state == "ready" and self._model is not None and self._tokenizer is not None
            loading = self._state in ("downloading", "loading")
            return {
                "status": self._state,
                "state": self._state,
                "ready": ready,
                "loading": loading,
                "progress_pct": round(self._progress_pct, 1),
                "message": self._message,
                "device": self.device,
                "model_id": self.model_id,
                "tokenizer_id": self.tokenizer_id,
                "max_context": self.max_context,
                "error": self._error,
                "last_latency_ms": self._last_latency_ms,
                "last_inference_ms": self._last_latency_ms,
                "cache_entries": len(self._cache),
            }

    def setup(self, force: bool = False) -> dict[str, Any]:
        """Download (if needed) and load Kronos-small + Tokenizer onto MPS/CPU."""
        with self._lock:
            if not force and self._state == "ready" and self._model is not None and self._tokenizer is not None:
                return self.get_status()
            self._state = "downloading"
            self._progress_pct = 10.0
            self._error = None
            self._message = f"Loading tokenizer {self.tokenizer_id}..."

        try:
            t0 = time.perf_counter()
            try:
                tokenizer = KronosTokenizer.from_pretrained(self.tokenizer_id, local_files_only=True)
            except Exception:
                tokenizer = KronosTokenizer.from_pretrained(self.tokenizer_id)
            with self._lock:
                self._state = "loading"
                self._progress_pct = 45.0
                self._message = f"Loading model {self.model_id}..."

            try:
                model = Kronos.from_pretrained(self.model_id, local_files_only=True)
            except Exception:
                model = Kronos.from_pretrained(self.model_id)
            with self._lock:
                self._progress_pct = 80.0
                self._message = f"Moving Kronos-small to {self.device}..."

            tokenizer = tokenizer.to(self.device).eval()
            model = model.to(self.device).eval()
            elapsed = time.perf_counter() - t0

            with self._lock:
                self._tokenizer = tokenizer
                self._model = model
                self._state = "ready"
                self._progress_pct = 100.0
                self._error = None
                self._message = f"Kronos-small ready on {self.device.upper()} ({elapsed:.1f}s)"
            logger.info("Kronos-small ready on %s in %.2fs", self.device, elapsed)
        except Exception as exc:
            logger.exception("Failed to load Kronos model")
            with self._lock:
                self._state = "error"
                self._error = str(exc)
                self._message = f"Failed to load Kronos: {exc}"
        return self.get_status()

    ensure_loaded = setup

    def start_setup_background(self, force: bool = False) -> dict[str, Any]:
        """Trigger non-blocking background warmup and immediately return current status."""
        with self._lock:
            if not force and self._state in ("downloading", "loading", "ready"):
                return self.get_status()
            self._state = "downloading"
            self._progress_pct = 5.0
            self._error = None
            self._message = "Starting Kronos-small setup in background..."

        t = threading.Thread(target=self.setup, kwargs={"force": True}, daemon=True, name="kronos-setup")
        t.start()
        return self.get_status()

    @torch.no_grad()
    def _sample_paths_kv_cached(
        self,
        x_norm: np.ndarray,
        x_stamp: np.ndarray,
        y_stamp: np.ndarray,
        pred_len: int,
        n_samples: int,
        temperature: float = 1.0,
        top_k: int = 0,
        top_p: float = 0.9,
        chunk_size: int = 100,
    ) -> np.ndarray:
        """Fast KV-cached Monte Carlo sampling returning all (n_samples, pred_len, 6) paths.

        Prefills the shared 512-bar historical context ONCE (batch_size=1), expands KV caches
        to chunk batch size, and samples all independent trajectories autoregressively.
        """
        assert self._model is not None and self._tokenizer is not None
        mdl = self._model
        tok = self._tokenizer
        device = self.device

        x_t = torch.from_numpy(x_norm[None].astype(np.float32)).to(device)
        x_s1, x_s2 = tok.encode(x_t, half=True)
        xs_t = torch.from_numpy(x_stamp[None].astype(np.float32)).to(device)
        ys_t = torch.from_numpy(y_stamp[None].astype(np.float32)).to(device)
        init_len = int(x_t.size(1))
        total_len = init_len + pred_len

        # 1) Shared prefix prefill (batch_size=1)
        h = mdl.embedding([x_s1, x_s2]) + mdl.time_emb(xs_t)
        prefill_kv: list[tuple[torch.Tensor, torch.Tensor]] = []
        for layer in mdl.transformer:
            res = h
            hn = layer.norm1(h)
            attn = layer.self_attn
            B, L, _ = hn.shape
            q = attn.q_proj(hn).view(B, L, attn.n_heads, attn.head_dim).transpose(1, 2)
            k = attn.k_proj(hn).view(B, L, attn.n_heads, attn.head_dim).transpose(1, 2)
            v = attn.v_proj(hn).view(B, L, attn.n_heads, attn.head_dim).transpose(1, 2)
            q = _apply_rope_pos(q, attn.rotary, 0)
            k = _apply_rope_pos(k, attn.rotary, 0)
            out = F.scaled_dot_product_attention(q, k, v, is_causal=True)
            out = out.transpose(1, 2).contiguous().view(B, L, attn.d_model)
            h = res + attn.out_proj(out)
            h = h + layer.ffn(layer.norm2(h))
            prefill_kv.append((k, v))

        ctx_prefill = mdl.norm(h)  # (1, init_len, d_model)

        # Precompute cross-attention prefix K/V for DependencyAwareLayer
        ca = mdl.dep_layer.cross_attn
        ca_k_pre = ca.k_proj(ctx_prefill).view(1, init_len, ca.n_heads, ca.head_dim).transpose(1, 2)
        ca_v_pre = ca.v_proj(ctx_prefill).view(1, init_len, ca.n_heads, ca.head_dim).transpose(1, 2)
        cos0, sin0 = ca.rotary._update_cos_sin_cache(ca_k_pre, 1)
        k1, k2 = ca_k_pre.chunk(2, dim=-1)
        ca_k_pre_rot = (ca_k_pre * cos0) + (torch.cat((-k2, k1), dim=-1) * sin0)

        # 2) Sample independent Monte Carlo trajectories in chunks
        chunks_out: list[np.ndarray] = []
        remaining = int(n_samples)
        eff_chunk = max(1, min(int(chunk_size), remaining))

        while remaining > 0:
            bs = min(eff_chunk, remaining)
            remaining -= bs

            k_bufs: list[torch.Tensor] = []
            v_bufs: list[torch.Tensor] = []
            for k0, v0 in prefill_kv:
                kb = torch.empty(bs, k0.size(1), total_len, k0.size(3), device=device, dtype=k0.dtype)
                vb = torch.empty(bs, v0.size(1), total_len, v0.size(3), device=device, dtype=v0.dtype)
                kb[:, :, :init_len, :] = k0.expand(bs, -1, -1, -1)
                vb[:, :, :init_len, :] = v0.expand(bs, -1, -1, -1)
                k_bufs.append(kb)
                v_bufs.append(vb)

            ca_kb = torch.empty(bs, ca.n_heads, total_len, ca.head_dim, device=device, dtype=ca_k_pre_rot.dtype)
            ca_vb = torch.empty(bs, ca.n_heads, total_len, ca.head_dim, device=device, dtype=ca_v_pre.dtype)
            ca_kb[:, :, :init_len, :] = ca_k_pre_rot.expand(bs, -1, -1, -1)
            ca_vb[:, :, :init_len, :] = ca_v_pre.expand(bs, -1, -1, -1)

            gen_pre = torch.empty(bs, pred_len, dtype=torch.long, device=device)
            gen_post = torch.empty(bs, pred_len, dtype=torch.long, device=device)

            last_ctx = ctx_prefill[:, -1:, :].expand(bs, -1, -1)
            cur_len = init_len

            for step in range(pred_len):
                s1_logits = mdl.head(last_ctx)[:, -1, :]
                sp_pre = sample_from_logits(
                    s1_logits,
                    temperature=temperature,
                    top_k=top_k,
                    top_p=top_p,
                    sample_logits=True,
                )

                sib = mdl.embedding.emb_s1(sp_pre)
                q_ca = ca.q_proj(sib).view(bs, 1, ca.n_heads, ca.head_dim).transpose(1, 2)
                q1, q2 = q_ca.chunk(2, dim=-1)
                q_ca = (q_ca * cos0) + (torch.cat((-q2, q1), dim=-1) * sin0)
                ca_out = F.scaled_dot_product_attention(
                    q_ca,
                    ca_kb[:, :, :cur_len, :],
                    ca_vb[:, :, :cur_len, :],
                    is_causal=False,
                )
                ca_out = ca_out.transpose(1, 2).contiguous().view(bs, 1, ca.d_model)
                x2 = mdl.dep_layer.norm(last_ctx + ca.out_proj(ca_out))
                s2_logits = mdl.head.cond_forward(x2)[:, -1, :]
                sp_post = sample_from_logits(
                    s2_logits,
                    temperature=temperature,
                    top_k=top_k,
                    top_p=top_p,
                    sample_logits=True,
                )

                gen_pre[:, step] = sp_pre.squeeze(-1)
                gen_post[:, step] = sp_post.squeeze(-1)

                if step + 1 < pred_len:
                    step_stamp = ys_t[:, step : step + 1, :].expand(bs, -1, -1)
                    h_step = mdl.embedding([sp_pre, sp_post]) + mdl.time_emb(step_stamp)
                    for l_idx, layer in enumerate(mdl.transformer):
                        res = h_step
                        hn = layer.norm1(h_step)
                        attn = layer.self_attn
                        q = attn.q_proj(hn).view(bs, 1, attn.n_heads, attn.head_dim).transpose(1, 2)
                        k = attn.k_proj(hn).view(bs, 1, attn.n_heads, attn.head_dim).transpose(1, 2)
                        v = attn.v_proj(hn).view(bs, 1, attn.n_heads, attn.head_dim).transpose(1, 2)
                        q = _apply_rope_pos(q, attn.rotary, cur_len)
                        k = _apply_rope_pos(k, attn.rotary, cur_len)
                        k_bufs[l_idx][:, :, cur_len : cur_len + 1, :] = k
                        v_bufs[l_idx][:, :, cur_len : cur_len + 1, :] = v
                        out = F.scaled_dot_product_attention(
                            q,
                            k_bufs[l_idx][:, :, : cur_len + 1, :],
                            v_bufs[l_idx][:, :, : cur_len + 1, :],
                            is_causal=False,
                        )
                        out = out.transpose(1, 2).contiguous().view(bs, 1, attn.d_model)
                        h_step = res + attn.out_proj(out)
                        h_step = h_step + layer.ffn(layer.norm2(h_step))
                    last_ctx = mdl.norm(h_step)
                    ck = ca.k_proj(last_ctx).view(bs, 1, ca.n_heads, ca.head_dim).transpose(1, 2)
                    ck1, ck2 = ck.chunk(2, dim=-1)
                    ca_kb[:, :, cur_len : cur_len + 1, :] = (ck * cos0) + (torch.cat((-ck2, ck1), dim=-1) * sin0)
                    ca_vb[:, :, cur_len : cur_len + 1, :] = (
                        ca.v_proj(last_ctx).view(bs, 1, ca.n_heads, ca.head_dim).transpose(1, 2)
                    )
                    cur_len += 1

            # Decode with tokenizer using last max_context tokens
            s1_rep = x_s1.expand(bs, -1)
            s2_rep = x_s2.expand(bs, -1)
            full_pre = torch.cat([s1_rep, gen_pre], dim=1)[:, -self.max_context :].contiguous()
            full_post = torch.cat([s2_rep, gen_post], dim=1)[:, -self.max_context :].contiguous()
            z = tok.decode([full_pre, full_post], half=True)[:, -pred_len:, :]
            chunks_out.append(z.cpu().numpy())

        if device == "mps":
            torch.mps.synchronize()
        elif device.startswith("cuda"):
            torch.cuda.synchronize()

        return np.concatenate(chunks_out, axis=0)

    def predict(
        self,
        bars: list[dict[str, Any]],
        symbol: str,
        timeframe: str = "M15",
        n_samples: int = 100,
        pred_len: int = 100,
        temperature: float = 1.0,
        top_p: float = 0.9,
        top_k: int = 0,
        ui_sample_paths: int = 25,
        history_tail_bars: int = 512,
        use_cache: bool = True,
        cache_ttl_sec: float = 15.0,
        seed: int | None = None,
    ) -> KronosForecastResult:
        """Run Kronos-small N-path Monte Carlo K-line forecast on historical OHLCV bars.

        Strictly keeps (model_context + pred_len) <= max_context (512) so RoPE positions
        never extrapolate past Kronos-small's pre-trained 512-token window, while returning
        up to `history_tail_bars` (default 512) full historical bars for deep chart panning.
        """
        tf = str(timeframe).upper()
        n_samples = max(4, min(int(n_samples), 250))
        pred_len = max(4, min(int(pred_len), 120))
        tail_limit = max(48, min(int(history_tail_bars), 1000))

        # Keep full cleaned history (up to max(max_context, tail_limit)) for indicators & TV chart
        clean_bars = _normalize_bars(bars, max_context=max(self.max_context, tail_limit))
        if len(clean_bars) < 32:
            raise ValueError(f"Need at least 32 valid OHLCV bars for Kronos forecast, got {len(clean_bars)}")

        # Strictly bound model token budget: init_len + pred_len <= max_context (512)
        model_ctx_cap = max(32, self.max_context - pred_len)
        model_bars = clean_bars[-model_ctx_cap:]

        last_bar = model_bars[-1]
        last_ts = int(last_bar["ts"])
        last_close_raw = float(last_bar["close"])
        cache_key = (symbol, tf)
        now_mono = time.monotonic()

        if use_cache:
            with self._lock:
                cached = self._cache.get(cache_key)
                if (
                    cached
                    and (now_mono - cached[0]) <= cache_ttl_sec
                    and cached[1] == last_ts
                    and abs(cached[2] - last_close_raw) <= 1e-9
                    and cached[3] == n_samples
                    and cached[4] == pred_len
                ):
                    return cached[5]

        status = self.get_status()
        if not status["ready"]:
            status = self.setup()
            if not status["ready"]:
                raise RuntimeError(f"Kronos model failed to load: {status.get('error')}")

        step_sec = period_seconds(tf)
        if len(model_bars) >= 3:
            diffs = [
                model_bars[i]["ts"] - model_bars[i - 1]["ts"]
                for i in range(max(1, len(model_bars) - 20), len(model_bars))
                if model_bars[i]["ts"] > model_bars[i - 1]["ts"]
            ]
            if diffs:
                med_diff = int(np.median(diffs))
                if med_diff > 0:
                    step_sec = med_diff

        df = pd.DataFrame(model_bars)
        price_cols = ["open", "high", "low", "close"]
        df["amount"] = df["volume"] * df[price_cols].mean(axis=1)

        x_raw = df[price_cols + ["volume", "amount"]].values.astype(np.float32)
        x_mean = np.mean(x_raw, axis=0)
        x_std = np.std(x_raw, axis=0)
        x_norm = np.clip((x_raw - x_mean) / (x_std + 1e-5), -self.clip, self.clip)

        x_ts_series = pd.Series(pd.to_datetime(df["ts"].values, unit="s", utc=True))
        future_timestamps = [int(last_ts + step_sec * (i + 1)) for i in range(pred_len)]
        future_times = [
            datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
            for ts in future_timestamps
        ]
        y_ts_series = pd.Series(pd.to_datetime(future_timestamps, unit="s", utc=True))

        x_stamp = calc_time_stamps(x_ts_series).values.astype(np.float32)
        y_stamp = calc_time_stamps(y_ts_series).values.astype(np.float32)

        t0 = time.perf_counter()
        with self._infer_lock:
            if seed is not None:
                torch.manual_seed(int(seed))
            chunk_sz = 100 if self.device in ("mps", "cuda:0") else 25
            raw_norm_paths = self._sample_paths_kv_cached(
                x_norm=x_norm,
                x_stamp=x_stamp,
                y_stamp=y_stamp,
                pred_len=pred_len,
                n_samples=n_samples,
                temperature=temperature,
                top_k=top_k,
                top_p=top_p,
                chunk_size=chunk_sz,
            )
        latency_ms = round((time.perf_counter() - t0) * 1000.0, 1)

        # Inverse z-score + OHLC sanitization
        paths_full = raw_norm_paths * (x_std + 1e-5) + x_mean
        paths_full = _sanitize_ohlcv(paths_full)
        paths_ohlc = paths_full[:, :, :4].astype(np.float64)

        last_close = float(last_bar["close"])
        digits = infer_price_digits(last_close)

        closes_2d = paths_ohlc[:, :, 3]  # (N, H)
        highs_2d = paths_ohlc[:, :, 1]
        lows_2d = paths_ohlc[:, :, 2]

        p10_arr = np.percentile(closes_2d, 10, axis=0)
        p25_arr = np.percentile(closes_2d, 25, axis=0)
        p50_arr = np.percentile(closes_2d, 50, axis=0)
        p75_arr = np.percentile(closes_2d, 75, axis=0)
        p90_arr = np.percentile(closes_2d, 90, axis=0)
        mean_arr = np.mean(closes_2d, axis=0)
        std_arr = np.std(closes_2d, axis=0)
        high_p90_arr = np.percentile(highs_2d, 90, axis=0)
        low_p10_arr = np.percentile(lows_2d, 10, axis=0)

        percentiles = {
            "p10": [round(float(v), digits) for v in p10_arr],
            "p25": [round(float(v), digits) for v in p25_arr],
            "p50": [round(float(v), digits) for v in p50_arr],
            "p75": [round(float(v), digits) for v in p75_arr],
            "p90": [round(float(v), digits) for v in p90_arr],
        }

        percentile_steps: list[dict[str, Any]] = []
        median_ohlc: list[dict[str, Any]] = []
        med_open = np.median(paths_ohlc[:, :, 0], axis=0)
        med_high = np.median(paths_ohlc[:, :, 1], axis=0)
        med_low = np.median(paths_ohlc[:, :, 2], axis=0)
        for i in range(pred_len):
            percentile_steps.append(
                {
                    "step": i + 1,
                    "ts": future_timestamps[i],
                    "time": future_times[i],
                    "p10": percentiles["p10"][i],
                    "p25": percentiles["p25"][i],
                    "p50": percentiles["p50"][i],
                    "p75": percentiles["p75"][i],
                    "p90": percentiles["p90"][i],
                    "mean": round(float(mean_arr[i]), digits),
                    "std": round(float(std_arr[i]), digits),
                    "high_p90": round(float(high_p90_arr[i]), digits),
                    "low_p10": round(float(low_p10_arr[i]), digits),
                }
            )
            mo = float(med_open[i])
            mc = float(p50_arr[i])
            mh = max(float(med_high[i]), mo, mc)
            ml = min(float(med_low[i]), mo, mc)
            median_ohlc.append(
                {
                    "ts": future_timestamps[i],
                    "time": future_times[i],
                    "open": round(mo, digits),
                    "high": round(mh, digits),
                    "low": round(ml, digits),
                    "close": round(mc, digits),
                }
            )

        sample_paths, sample_paths_meta = _select_representative_paths(
            closes_2d, last_close=last_close, k=ui_sample_paths, digits=digits
        )

        # Distribution & regime statistics (aligned with Astra-Kronos / video spec)
        final_closes = closes_2d[:, -1]
        safe_ratio = np.clip(final_closes / max(last_close, 1e-9), 1e-6, 1e6)
        log_rets = np.log(safe_ratio)

        p_up = float(np.mean(final_closes > last_close))
        p_down = float(np.mean(final_closes < last_close))
        agreement = max(p_up, 1.0 - p_up)

        mean_lr = float(np.mean(log_rets))
        std_lr = float(np.std(log_rets))
        snr = abs(mean_lr) / max(std_lr, 1e-9)

        # Compute matching horizon realized vol over full cleaned history
        full_closes = np.asarray([float(b["close"]) for b in clean_bars], dtype=np.float64)
        log_full = np.log(np.maximum(full_closes, 1e-9))
        eff_h = max(4, min(pred_len, len(full_closes) // 3))
        if len(log_full) > eff_h + 4:
            horiz_rets = log_full[eff_h:] - log_full[:-eff_h]
            emp_h_vol = float(np.std(horiz_rets))
            bar_lr = np.diff(log_full[-min(len(log_full), max(64, pred_len * 2) + 1) :])
            sqrt_h_vol = float(np.std(bar_lr)) * math.sqrt(pred_len) if bar_lr.size > 2 else emp_h_vol
            # Scale emp_h_vol if eff_h < pred_len, and blend robustly with sqrt(H) bar vol
            emp_scaled = emp_h_vol * math.sqrt(pred_len / max(1, eff_h))
            realized_horizon_vol = max(0.5 * emp_scaled + 0.5 * sqrt_h_vol, 1e-6)
        else:
            bar_lr = np.diff(log_full)
            realized_bar_vol = float(np.std(bar_lr)) if bar_lr.size > 2 else 1e-4
            realized_horizon_vol = max(realized_bar_vol * math.sqrt(pred_len), 1e-6)
        vol_ratio = std_lr / realized_horizon_vol

        if vol_ratio >= 1.6:
            consensus = "EXTREME_VOL_SKIP"
        elif p_up >= 0.62 and snr >= 0.25:
            consensus = "TREND_BULL"
        elif p_up <= 0.38 and snr >= 0.25:
            consensus = "TREND_BEAR"
        else:
            consensus = "CHOPPY"

        atr = compute_atr(clean_bars, period=14)
        atr_pct = (atr / max(last_close, 1e-9)) * 100.0
        ema20 = _compute_ema(full_closes[-120:], 20)
        ema50 = _compute_ema(full_closes[-200:], 50)
        rsi14 = _compute_rsi(full_closes[-120:], 14)

        expected_move_pct = ((float(p50_arr[-1]) - last_close) / max(last_close, 1e-9)) * 100.0
        p10_ret_pct = ((float(p10_arr[-1]) - last_close) / max(last_close, 1e-9)) * 100.0
        p90_ret_pct = ((float(p90_arr[-1]) - last_close) / max(last_close, 1e-9)) * 100.0
        dispersion_price = float(p90_arr[-1] - p10_arr[-1])
        dispersion_pct = (dispersion_price / max(last_close, 1e-9)) * 100.0
        dispersion_atr_ratio = dispersion_price / max(atr * math.sqrt(pred_len), 1e-9)

        history_tail = clean_bars[-tail_limit:]

        result = KronosForecastResult(
            symbol=symbol,
            timeframe=tf,
            timestamp=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            model_id=self.model_id,
            tokenizer_id=self.tokenizer_id,
            device=self.device,
            latency_ms=latency_ms,
            input_bars=len(model_bars),
            pred_len=pred_len,
            n_samples=n_samples,
            temperature=float(temperature),
            top_p=float(top_p),
            last_close=round(last_close, digits),
            last_ts=last_ts,
            bar_seconds=step_sec,
            last_bar=last_bar,
            history_tail=history_tail,
            future_timestamps=future_timestamps,
            future_times=future_times,
            percentiles=percentiles,
            percentile_steps=percentile_steps,
            median_ohlc=median_ohlc,
            sample_paths=sample_paths,
            sample_paths_meta=sample_paths_meta,
            consensus=consensus,
            bullish_pct=round(p_up * 100.0, 2),
            bearish_pct=round(p_down * 100.0, 2),
            bull_path_ratio=round(p_up, 4),
            bear_path_ratio=round(p_down, 4),
            agreement=round(agreement, 4),
            snr=round(snr, 4),
            vol_ratio=round(vol_ratio, 4),
            expected_move_pct=round(expected_move_pct, 4),
            p10_return_pct=round(p10_ret_pct, 4),
            p90_return_pct=round(p90_ret_pct, 4),
            dispersion_pct=round(dispersion_pct, 4),
            dispersion_atr_ratio=round(dispersion_atr_ratio, 4),
            atr=round(atr, digits),
            atr_pct=round(atr_pct, 4),
            ema20=round(ema20, digits),
            ema50=round(ema50, digits),
            rsi14=round(rsi14, 2),
            history_bars=len(history_tail),
            paths_ohlc=paths_ohlc,
        )

        with self._lock:
            self._last_latency_ms = latency_ms
            self._cache[cache_key] = (time.monotonic(), last_ts, last_close_raw, n_samples, pred_len, result)
            self._latest_key = cache_key

        return result

    predict_bars = predict

    async def predict_from_mt5(
        self,
        mt5_client: Any,
        symbol: str,
        timeframe: str = "M15",
        lookback: int = 512,
        pred_len: int = 100,
        n_samples: int = 100,
        temperature: float = 1.0,
        top_p: float = 0.9,
        ui_sample_paths: int = 25,
        history_tail_bars: int = 512,
        use_cache: bool = True,
    ) -> KronosForecastResult:
        """Fetch >=512 recent OHLCV bars from local MT5 MCP and run Kronos in a worker thread."""
        tf = str(timeframe).upper()
        sec = period_seconds(tf)
        req_bars = max(int(lookback), int(history_tail_bars), 512)
        # Scale lookback hours generously (2.2x) to cover weekend/session gaps cleanly
        needed_hours = max(4, int(math.ceil((req_bars * sec / 3600.0) * 2.2)))
        limit = max(req_bars + 96, 640)
        bars = await mt5_client.get_candles(symbol, period=tf, lookback_hours=needed_hours, limit=limit)
        if len(bars) < min(req_bars, 256):
            # Retry with wider lookback window for instruments with weekend closures
            bars = await mt5_client.get_candles(
                symbol, period=tf, lookback_hours=needed_hours * 2, limit=limit
            )
        return await asyncio.to_thread(
            self.predict,
            bars=bars,
            symbol=symbol,
            timeframe=tf,
            n_samples=n_samples,
            pred_len=pred_len,
            temperature=temperature,
            top_p=top_p,
            ui_sample_paths=ui_sample_paths,
            history_tail_bars=history_tail_bars,
            use_cache=use_cache,
        )

    def get_latest(self, symbol: str | None = None, timeframe: str | None = None) -> dict[str, Any] | None:
        with self._lock:
            if symbol and timeframe:
                entry = self._cache.get((symbol, str(timeframe).upper()))
                return entry[5].to_dict() if entry else None
            if symbol:
                for (sym, _tf), entry in reversed(list(self._cache.items())):
                    if sym == symbol:
                        return entry[5].to_dict()
                return None
            if self._latest_key and self._latest_key in self._cache:
                return self._cache[self._latest_key][5].to_dict()
            return None


_GLOBAL_RUNNER: KronosModelRunner | None = None
_RUNNER_LOCK = threading.Lock()


def get_kronos_runner() -> KronosModelRunner:
    global _GLOBAL_RUNNER
    if _GLOBAL_RUNNER is None:
        with _RUNNER_LOCK:
            if _GLOBAL_RUNNER is None:
                _GLOBAL_RUNNER = KronosModelRunner()
    return _GLOBAL_RUNNER
