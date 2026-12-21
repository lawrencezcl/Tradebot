from __future__ import annotations

import math
import time
from datetime import datetime, timezone
from typing import Any

import numpy as np


def _infer_digits(price: float) -> int:
    ap = abs(price)
    if ap >= 1000:
        return 2
    if ap >= 10:
        return 3
    if ap >= 1:
        return 5
    return 6


def _extract_arrays(
    bars: list[dict[str, Any]],
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    ts_list: list[int] = []
    o_list: list[float] = []
    h_list: list[float] = []
    l_list: list[float] = []
    c_list: list[float] = []
    v_list: list[float] = []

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
            ts_raw = b.get("ts")
            if ts_raw is None:
                t_val = b.get("time")
                if isinstance(t_val, (int, float)):
                    ts_int = int(t_val)
                elif isinstance(t_val, str) and t_val:
                    dt = datetime.fromisoformat(t_val.rstrip("Z")).replace(tzinfo=timezone.utc)
                    ts_int = int(dt.timestamp())
                else:
                    continue
            else:
                ts_int = int(ts_raw)
            v = float(b.get("volume", b.get("tick_volume", 1.0)) or 0.0)
            ts_list.append(ts_int)
            o_list.append(o)
            h_list.append(max(h, o, c))
            l_list.append(min(l, o, c))
            c_list.append(c)
            v_list.append(max(0.0, v) if math.isfinite(v) else 0.0)
        except (KeyError, TypeError, ValueError):
            continue

    if not ts_list:
        empty_i = np.empty(0, dtype=np.int64)
        empty_f = np.empty(0, dtype=np.float64)
        return empty_i, empty_f, empty_f, empty_f, empty_f, empty_f

    ts_arr = np.asarray(ts_list, dtype=np.int64)
    o_arr = np.asarray(o_list, dtype=np.float64)
    h_arr = np.asarray(h_list, dtype=np.float64)
    l_arr = np.asarray(l_list, dtype=np.float64)
    c_arr = np.asarray(c_list, dtype=np.float64)
    v_arr = np.asarray(v_list, dtype=np.float64)

    # Ensure ascending timestamp order
    if ts_arr.size > 1 and np.any(ts_arr[1:] < ts_arr[:-1]):
        order = np.argsort(ts_arr, kind="mergesort")
        ts_arr = ts_arr[order]
        o_arr = o_arr[order]
        h_arr = h_arr[order]
        l_arr = l_arr[order]
        c_arr = c_arr[order]
        v_arr = v_arr[order]

    return ts_arr, o_arr, h_arr, l_arr, c_arr, v_arr


def _compute_atr_series(
    highs: np.ndarray, lows: np.ndarray, closes: np.ndarray, period: int = 14
) -> np.ndarray:
    n = closes.size
    if n == 0:
        return np.empty(0, dtype=np.float64)
    tr = np.empty(n, dtype=np.float64)
    tr[0] = highs[0] - lows[0]
    if n > 1:
        prev_c = closes[:-1]
        tr[1:] = np.maximum(
            highs[1:] - lows[1:],
            np.maximum(np.abs(highs[1:] - prev_c), np.abs(lows[1:] - prev_c)),
        )
    atr = np.empty(n, dtype=np.float64)
    alpha = 1.0 / max(1, period)
    running = float(tr[0])
    atr[0] = max(running, closes[0] * 1e-4, 1e-9)
    for i in range(1, n):
        if i < period:
            running = ((running * i) + float(tr[i])) / (i + 1)
        else:
            running = (1.0 - alpha) * running + alpha * float(tr[i])
        atr[i] = max(running, closes[i] * 1e-4, 1e-9)
    return atr


def _detect_fractal_swings(
    highs: np.ndarray, lows: np.ndarray, left: int = 4, right: int = 4
) -> tuple[list[int], list[int]]:
    """Detect institutional fractal swing highs & swing lows (confirmed at idx + right)."""
    n = highs.size
    sh_indices: list[int] = []
    sl_indices: list[int] = []
    if n < left + right + 1:
        return sh_indices, sl_indices

    for k in range(left, n - right):
        win_h = highs[k - left : k + right + 1]
        hk = highs[k]
        # Strict on left (prevents duplicate plateaus), >= on right
        if hk >= np.max(win_h) and hk > np.max(highs[k - left : k]) and hk >= np.max(highs[k + 1 : k + right + 1]):
            if hk > np.min(win_h):
                sh_indices.append(k)

        win_l = lows[k - left : k + right + 1]
        lk = lows[k]
        if lk <= np.min(win_l) and lk < np.min(lows[k - left : k]) and lk <= np.min(lows[k + 1 : k + right + 1]):
            if lk < np.max(win_l):
                sl_indices.append(k)

    return sh_indices, sl_indices


def compute_ict_smc(
    bars: list[dict[str, Any]],
    *,
    max_fvgs: int = 8,
    max_obs: int = 6,
    max_structures: int = 10,
    max_liquidity: int = 6,
    min_fvg_atr: float = 0.25,
    swing_left: int = 4,
    swing_right: int = 4,
) -> dict[str, Any]:
    """Deterministic institutional ICT Smart Money Concepts (SMC) detector.

    Detects FVG/IFVG, Order Blocks (OB), Market Structure (BOS & CHoCH),
    Liquidity Pools (BSL/SSL/EQH/EQL) + Live Sweeps, and Dealing Range (Premium/Discount/OTE).
    Optimized to run in <15ms on 800 OHLCV bars with zero lookahead.
    """
    t0 = time.perf_counter()
    ts, opens, highs, lows, closes, _vols = _extract_arrays(bars)
    n = closes.size

    if n < 15:
        return {
            "ok": False,
            "bar_count": int(n),
            "compute_ms": round((time.perf_counter() - t0) * 1000.0, 2),
            "fvgs": [],
            "order_blocks": [],
            "structures": [],
            "liquidity_pools": [],
            "sweeps": [],
            "dealing_range": None,
            "summary": {
                "bias": "NEUTRAL",
                "zone": "EQUILIBRIUM",
                "current_pos_pct": 50.0,
                "active_fvg_bull": 0,
                "active_fvg_bear": 0,
                "active_ifvg": 0,
                "active_ob_bull": 0,
                "active_ob_bear": 0,
                "last_structure": "NONE",
                "nearest_fvg": None,
                "nearest_liquidity": None,
                "summary_zh": "K线数量不足，暂无法计算 ICT 机构结构。",
                "summary_en": "Insufficient candles to compute ICT SMC structure.",
            },
        }

    atr = _compute_atr_series(highs, lows, closes, period=14)
    last_close = float(closes[-1])
    last_ts = int(ts[-1])
    cur_atr = float(atr[-1])
    digits = _infer_digits(last_close)

    # Adaptive fractal wings for shorter series
    eff_left = min(int(swing_left), max(2, n // 20))
    eff_right = min(int(swing_right), max(2, n // 20))
    sh_indices, sl_indices = _detect_fractal_swings(highs, lows, left=eff_left, right=eff_right)

    # =========================================================================
    # 1. FVG & IFVG (Fair Value Gaps & Inversion FVGs)
    # =========================================================================
    raw_fvgs: list[dict[str, Any]] = []
    fvg_displacement_bars: list[tuple[int, str, float]] = []  # (bar_idx, side, strength_atr)

    for i in range(2, n):
        ai = float(atr[i])
        if ai <= 0:
            continue

        bull_gap = float(lows[i] - highs[i - 2])
        bear_gap = float(lows[i - 2] - highs[i])

        if bull_gap >= min_fvg_atr * ai:
            side = "bull"
            bottom = float(highs[i - 2])
            top = float(lows[i])
            gap = bull_gap
        elif bear_gap >= min_fvg_atr * ai:
            side = "bear"
            top = float(lows[i - 2])
            bottom = float(highs[i])
            gap = bear_gap
        else:
            continue

        # Record strong FVG displacement origin for Order Block detection
        disp_range = float(highs[i - 1] - lows[i - 1])
        disp_strength = max(disp_range / ai, gap / ai)
        if disp_strength >= 1.2:
            fvg_displacement_bars.append((i - 1, side, disp_strength))

        is_ifvg = False
        mitigated = False
        mitigated_ts: int | None = None
        fill_pct = 0.0
        start_ts = int(ts[i - 1])

        if i + 1 < n:
            fut_h = highs[i + 1 :]
            fut_l = lows[i + 1 :]
            fut_c = closes[i + 1 :]
            fut_ts = ts[i + 1 :]

            if side == "bull":
                # Check inversion: opposing close cleanly below far edge (bottom)
                inv_hits = np.nonzero(fut_c < bottom)[0]
                full_hits = np.nonzero(fut_l <= bottom)[0]
                if inv_hits.size > 0 and (full_hits.size == 0 or int(inv_hits[0]) <= int(full_hits[0]) + 1):
                    j_inv = int(inv_hits[0])
                    is_ifvg = True
                    side = "bear"  # flipped bullish FVG -> bearish IFVG
                    start_ts = int(fut_ts[j_inv])
                    # Track mitigation of the new bearish IFVG after inversion
                    if j_inv + 1 < fut_c.size:
                        rem_c = fut_c[j_inv + 1 :]
                        rem_h = fut_h[j_inv + 1 :]
                        rem_ts = fut_ts[j_inv + 1 :]
                        re_inv = np.nonzero(rem_c > top)[0]
                        if re_inv.size > 0:
                            mitigated = True
                            mitigated_ts = int(rem_ts[int(re_inv[0])])
                            fill_pct = 100.0
                        else:
                            max_pen = float(np.max(rem_h))
                            fill_pct = max(0.0, min(99.0, (max_pen - bottom) / max(gap, 1e-9) * 100.0))
                    else:
                        fill_pct = 0.0
                else:
                    if full_hits.size > 0:
                        j_mit = int(full_hits[0])
                        mitigated = True
                        mitigated_ts = int(fut_ts[j_mit])
                        fill_pct = 100.0
                    else:
                        min_pen = float(np.min(fut_l))
                        fill_pct = max(0.0, min(100.0, (top - min_pen) / max(gap, 1e-9) * 100.0))
            else:
                # Bearish FVG
                inv_hits = np.nonzero(fut_c > top)[0]
                full_hits = np.nonzero(fut_h >= top)[0]
                if inv_hits.size > 0 and (full_hits.size == 0 or int(inv_hits[0]) <= int(full_hits[0]) + 1):
                    j_inv = int(inv_hits[0])
                    is_ifvg = True
                    side = "bull"  # flipped bearish FVG -> bullish IFVG
                    start_ts = int(fut_ts[j_inv])
                    if j_inv + 1 < fut_c.size:
                        rem_c = fut_c[j_inv + 1 :]
                        rem_l = fut_l[j_inv + 1 :]
                        rem_ts = fut_ts[j_inv + 1 :]
                        re_inv = np.nonzero(rem_c < bottom)[0]
                        if re_inv.size > 0:
                            mitigated = True
                            mitigated_ts = int(rem_ts[int(re_inv[0])])
                            fill_pct = 100.0
                        else:
                            min_pen = float(np.min(rem_l))
                            fill_pct = max(0.0, min(99.0, (top - min_pen) / max(gap, 1e-9) * 100.0))
                    else:
                        fill_pct = 0.0
                else:
                    if full_hits.size > 0:
                        j_mit = int(full_hits[0])
                        mitigated = True
                        mitigated_ts = int(fut_ts[j_mit])
                        fill_pct = 100.0
                    else:
                        max_pen = float(np.max(fut_h))
                        fill_pct = max(0.0, min(100.0, (max_pen - bottom) / max(gap, 1e-9) * 100.0))

        ce_mid = (top + bottom) / 2.0
        raw_fvgs.append(
            {
                "id": f"{'ifvg' if is_ifvg else 'fvg'}_{side}_{start_ts}",
                "side": side,
                "is_ifvg": is_ifvg,
                "start_ts": start_ts,
                "end_ts": mitigated_ts if mitigated else None,
                "mitigated_ts": mitigated_ts,
                "top": round(top, digits),
                "bottom": round(bottom, digits),
                "ce_mid": round(ce_mid, digits),
                "size_atr": round(gap / ai, 3),
                "mitigated": mitigated,
                "fill_pct": round(fill_pct, 1),
            }
        )

    active_fvgs = [f for f in raw_fvgs if not f["mitigated"]]
    mitigated_fvgs = [f for f in raw_fvgs if f["mitigated"]]

    active_fvg_bull_total = sum(1 for f in active_fvgs if f["side"] == "bull" and not f["is_ifvg"])
    active_fvg_bear_total = sum(1 for f in active_fvgs if f["side"] == "bear" and not f["is_ifvg"])
    active_ifvg_total = sum(1 for f in active_fvgs if f["is_ifvg"])

    active_fvgs.sort(key=lambda f: abs(f["ce_mid"] - last_close))
    mitigated_fvgs.sort(key=lambda f: int(f["mitigated_ts"] or f["start_ts"]), reverse=True)

    mit_slots = min(2, len(mitigated_fvgs)) if max_fvgs >= 4 else 0
    act_slots = max(0, max_fvgs - mit_slots)
    if len(active_fvgs) < act_slots:
        mit_slots = min(len(mitigated_fvgs), max_fvgs - len(active_fvgs))
    selected_fvgs = active_fvgs[:act_slots] + mitigated_fvgs[:mit_slots]
    selected_fvgs.sort(key=lambda f: f["start_ts"])

    # =========================================================================
    # 2. Market Structure (BOS & CHoCH) — causal confirmation at swing_idx + right
    # =========================================================================
    sh_confirm_map: dict[int, int] = {k + eff_right: k for k in sh_indices}
    sl_confirm_map: dict[int, int] = {k + eff_right: k for k in sl_indices}

    last_sh_idx: int | None = None
    last_sh_broken = False
    last_sl_idx: int | None = None
    last_sl_broken = False
    trend_bias = 0  # +1 bullish, -1 bearish, 0 neutral

    all_structures: list[dict[str, Any]] = []
    structure_break_origins: list[tuple[int, int, str, float]] = []  # (pivot_idx, break_idx, side, strength)

    for i in range(n):
        if i in sh_confirm_map:
            last_sh_idx = sh_confirm_map[i]
            last_sh_broken = False
        if i in sl_confirm_map:
            last_sl_idx = sl_confirm_map[i]
            last_sl_broken = False

        ci = float(closes[i])
        if last_sh_idx is not None and not last_sh_broken and ci > float(highs[last_sh_idx]):
            ev_type = "CHoCH" if trend_bias == -1 else "BOS"
            trend_bias = 1
            last_sh_broken = True
            lvl = float(highs[last_sh_idx])
            all_structures.append(
                {
                    "id": f"{ev_type.lower()}_bull_{int(ts[i])}",
                    "type": ev_type,
                    "side": "bull",
                    "pivot_ts": int(ts[last_sh_idx]),
                    "break_ts": int(ts[i]),
                    "price": round(lvl, digits),
                }
            )
            strength = max(1.2, (ci - float(lows[max(0, i - 3) : i + 1].min())) / max(float(atr[i]), 1e-9))
            structure_break_origins.append((last_sh_idx, i, "bull", strength))

        if last_sl_idx is not None and not last_sl_broken and ci < float(lows[last_sl_idx]):
            ev_type = "CHoCH" if trend_bias == 1 else "BOS"
            trend_bias = -1
            last_sl_broken = True
            lvl = float(lows[last_sl_idx])
            all_structures.append(
                {
                    "id": f"{ev_type.lower()}_bear_{int(ts[i])}",
                    "type": ev_type,
                    "side": "bear",
                    "pivot_ts": int(ts[last_sl_idx]),
                    "break_ts": int(ts[i]),
                    "price": round(lvl, digits),
                }
            )
            strength = max(1.2, (float(highs[max(0, i - 3) : i + 1].max()) - ci) / max(float(atr[i]), 1e-9))
            structure_break_origins.append((last_sl_idx, i, "bear", strength))

    selected_structures = all_structures[-max_structures:] if max_structures > 0 else []

    # =========================================================================
    # 3. Order Blocks (OB) — last opposing candle before BOS or >=1.2 ATR FVG displacement
    # =========================================================================
    ob_candidates: dict[tuple[int, str], tuple[int, float]] = {}  # (ob_idx, side) -> (disp_end_idx, strength_atr)

    def _register_ob(origin_idx: int, disp_end_idx: int, side: str, strength: float) -> None:
        search_start = max(0, origin_idx - 10)
        ob_idx: int | None = None
        for j in range(origin_idx, search_start - 1, -1):
            if side == "bull" and closes[j] < opens[j]:
                ob_idx = j
                break
            if side == "bear" and closes[j] > opens[j]:
                ob_idx = j
                break
        if ob_idx is None:
            # Fallback to extreme candle of the base
            window_slice = slice(search_start, origin_idx + 1)
            if side == "bull":
                ob_idx = search_start + int(np.argmin(lows[window_slice]))
            else:
                ob_idx = search_start + int(np.argmax(highs[window_slice]))
        key = (ob_idx, side)
        prev = ob_candidates.get(key)
        if prev is None or strength > prev[1]:
            ob_candidates[key] = (max(disp_end_idx, ob_idx + 1), strength)

    for _piv_idx, brk_idx, side, strength in structure_break_origins:
        # Locate base of the impulse leg leading into the break
        look_lo = max(0, brk_idx - 12)
        if side == "bull":
            leg_origin = look_lo + int(np.argmin(lows[look_lo : brk_idx + 1]))
        else:
            leg_origin = look_lo + int(np.argmax(highs[look_lo : brk_idx + 1]))
        _register_ob(leg_origin, brk_idx, side, strength)

    for fvg_bar_idx, side, strength in fvg_displacement_bars:
        _register_ob(max(0, fvg_bar_idx - 1), min(n - 1, fvg_bar_idx + 1), side, strength)

    raw_obs: list[dict[str, Any]] = []
    for (ob_idx, side), (disp_end_idx, strength) in ob_candidates.items():
        top = float(highs[ob_idx])
        bottom = float(lows[ob_idx])
        mid = (top + bottom) / 2.0
        start_ts = int(ts[ob_idx])

        mitigated = False
        mitigated_ts = None
        if disp_end_idx + 1 < n:
            fut_c = closes[disp_end_idx + 1 :]
            fut_l = lows[disp_end_idx + 1 :]
            fut_h = highs[disp_end_idx + 1 :]
            fut_ts = ts[disp_end_idx + 1 :]
            if side == "bull":
                # Mitigated/violated once candle closes below OB low or sweeps fully through low
                hits = np.nonzero((fut_c < bottom) | (fut_l <= bottom))[0]
            else:
                hits = np.nonzero((fut_c > top) | (fut_h >= top))[0]
            if hits.size > 0:
                mitigated = True
                mitigated_ts = int(fut_ts[int(hits[0])])

        raw_obs.append(
            {
                "id": f"ob_{side}_{start_ts}",
                "side": side,
                "start_ts": start_ts,
                "end_ts": mitigated_ts if mitigated else None,
                "mitigated_ts": mitigated_ts,
                "top": round(top, digits),
                "bottom": round(bottom, digits),
                "mid": round(mid, digits),
                "strength_atr": round(strength, 2),
                "mitigated": mitigated,
            }
        )

    active_obs = [o for o in raw_obs if not o["mitigated"]]
    mitigated_obs = [o for o in raw_obs if o["mitigated"]]
    active_ob_bull_total = sum(1 for o in active_obs if o["side"] == "bull")
    active_ob_bear_total = sum(1 for o in active_obs if o["side"] == "bear")

    active_obs.sort(key=lambda o: abs(o["mid"] - last_close))
    mitigated_obs.sort(key=lambda o: int(o["mitigated_ts"] or o["start_ts"]), reverse=True)
    selected_obs = active_obs[:max_obs]
    if len(selected_obs) < max_obs:
        selected_obs += mitigated_obs[: max_obs - len(selected_obs)]
    selected_obs.sort(key=lambda o: o["start_ts"])

    # =========================================================================
    # 4. Liquidity Pools (BSL / SSL / EQH / EQL) & Live Sweeps
    # =========================================================================
    eq_tol = max(0.15 * cur_atr, last_close * 1e-5)

    def _build_pools(indices: list[int], pool_type: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
        pools: list[dict[str, Any]] = []
        sweeps_found: list[dict[str, Any]] = []
        prices = highs if pool_type == "BSL" else lows

        # Mark equal highs/lows within 0.15 * ATR among recent swing pivots
        eq_flags: dict[int, bool] = {}
        for idx_pos, k in enumerate(indices):
            pk = float(prices[k])
            is_eq = False
            for j_pos in range(max(0, idx_pos - 6), idx_pos):
                prev_k = indices[j_pos]
                if abs(pk - float(prices[prev_k])) <= eq_tol:
                    is_eq = True
                    eq_flags[prev_k] = True
                    break
            eq_flags[k] = eq_flags.get(k, False) or is_eq

        for k in indices:
            level = float(prices[k])
            confirm_idx = k + eff_right
            swept = False
            sweep_ts: int | None = None

            if confirm_idx + 1 < n:
                fut_h = highs[confirm_idx + 1 :]
                fut_l = lows[confirm_idx + 1 :]
                fut_c = closes[confirm_idx + 1 :]
                fut_ts = ts[confirm_idx + 1 :]
                if pool_type == "BSL":
                    breaches = np.nonzero(fut_h > level)[0]
                    if breaches.size > 0:
                        b0 = int(breaches[0])
                        swept = True
                        sweep_ts = int(fut_ts[b0])
                        # Wick beyond level & close back inside -> liquidity sweep!
                        if float(fut_c[b0]) < level:
                            sweeps_found.append(
                                {
                                    "ts": sweep_ts,
                                    "side": "BSL",
                                    "level": round(level, digits),
                                    "wick_price": round(float(fut_h[b0]), digits),
                                }
                            )
                else:
                    breaches = np.nonzero(fut_l < level)[0]
                    if breaches.size > 0:
                        b0 = int(breaches[0])
                        swept = True
                        sweep_ts = int(fut_ts[b0])
                        if float(fut_c[b0]) > level:
                            sweeps_found.append(
                                {
                                    "ts": sweep_ts,
                                    "side": "SSL",
                                    "level": round(level, digits),
                                    "wick_price": round(float(fut_l[b0]), digits),
                                }
                            )

            pools.append(
                {
                    "id": f"{pool_type.lower()}_{'eq_' if eq_flags.get(k) else ''}{int(ts[k])}",
                    "type": pool_type,
                    "is_equal": bool(eq_flags.get(k, False)),
                    "start_ts": int(ts[k]),
                    "end_ts": sweep_ts if swept else None,
                    "price": round(level, digits),
                    "swept": swept,
                    "sweep_ts": sweep_ts,
                }
            )
        return pools, sweeps_found

    bsl_pools, bsl_sweeps = _build_pools(sh_indices, "BSL")
    ssl_pools, ssl_sweeps = _build_pools(sl_indices, "SSL")

    active_bsl = [p for p in bsl_pools if not p["swept"] and p["price"] >= last_close]
    active_ssl = [p for p in ssl_pools if not p["swept"] and p["price"] <= last_close]

    # Deduplicate overlapping equal-high/equal-low pivots within eq_tol into a single clean pool
    def _dedup_pools(pool_list: list[dict[str, Any]]) -> list[dict[str, Any]]:
        ordered = sorted(pool_list, key=lambda p: abs(p["price"] - last_close) * (0.75 if p["is_equal"] else 1.0))
        kept: list[dict[str, Any]] = []
        for p in ordered:
            if any(abs(p["price"] - k["price"]) <= eq_tol for k in kept):
                # Merge is_equal flag and keep earliest start_ts for longer visual ray
                for k in kept:
                    if abs(p["price"] - k["price"]) <= eq_tol:
                        k["is_equal"] = True
                        k["start_ts"] = min(k["start_ts"], p["start_ts"])
                        break
                continue
            kept.append(dict(p))
        return kept

    active_bsl = _dedup_pools(active_bsl)
    active_ssl = _dedup_pools(active_ssl)

    half_liq = max(1, max_liquidity // 2)
    selected_liq = active_bsl[:half_liq] + active_ssl[: max_liquidity - min(half_liq, len(active_bsl))]
    if len(selected_liq) < max_liquidity:
        # Fill remaining with other active pools or most recent swept pools
        used_ids = {p["id"] for p in selected_liq}
        rest_active = [p for p in (active_bsl + active_ssl) if p["id"] not in used_ids]
        rest_active.sort(key=lambda p: abs(p["price"] - last_close))
        selected_liq += rest_active[: max_liquidity - len(selected_liq)]
    if len(selected_liq) < max_liquidity:
        swept_recent = [p for p in (bsl_pools + ssl_pools) if p["swept"]]
        swept_recent.sort(key=lambda p: int(p["sweep_ts"] or 0), reverse=True)
        selected_liq += swept_recent[: max_liquidity - len(selected_liq)]
    selected_liq.sort(key=lambda p: p["start_ts"])

    # Deduplicate sweeps on same (ts, side) keeping tightest level, keep last 6
    all_sweeps = bsl_sweeps + ssl_sweeps
    all_sweeps.sort(key=lambda s: s["ts"])
    dedup_sweeps: list[dict[str, Any]] = []
    seen_sw: set[tuple[int, str]] = set()
    for sw in reversed(all_sweeps):
        key = (sw["ts"], sw["side"])
        if key not in seen_sw:
            seen_sw.add(key)
            dedup_sweeps.append(sw)
        if len(dedup_sweeps) >= 6:
            break
    dedup_sweeps.reverse()

    # =========================================================================
    # 5. Dealing Range (Premium / Discount / Equilibrium 50% / OTE 0.618–0.786)
    # =========================================================================
    lookback_dr = min(n, 160)
    dr_start_idx = n - lookback_dr
    recent_sh = [k for k in sh_indices if k >= dr_start_idx]
    recent_sl = [k for k in sl_indices if k >= dr_start_idx]

    if recent_sh:
        hi_idx = max(recent_sh, key=lambda k: float(highs[k]))
    else:
        hi_idx = dr_start_idx + int(np.argmax(highs[dr_start_idx:]))

    if recent_sl:
        lo_idx = min(recent_sl, key=lambda k: float(lows[k]))
    else:
        lo_idx = dr_start_idx + int(np.argmin(lows[dr_start_idx:]))

    range_high = float(highs[hi_idx])
    range_low = float(lows[lo_idx])
    if range_high <= range_low:
        range_high = float(np.max(highs[dr_start_idx:]))
        range_low = float(np.min(lows[dr_start_idx:]))

    span = max(range_high - range_low, 1e-9)
    equilibrium = (range_high + range_low) / 2.0
    pos_pct = max(0.0, min(100.0, (last_close - range_low) / span * 100.0))

    if pos_pct > 55.0:
        zone = "PREMIUM"
    elif pos_pct < 45.0:
        zone = "DISCOUNT"
    else:
        zone = "EQUILIBRIUM"

    bias = "BULLISH" if trend_bias > 0 else ("BEARISH" if trend_bias < 0 else "NEUTRAL")
    # OTE aligned with current ICT bias (bullish -> discount retracement; bearish -> premium retracement)
    bull_leg = (bias == "BULLISH") or (bias == "NEUTRAL" and hi_idx >= lo_idx)
    if bull_leg:
        ote_top = range_high - 0.618 * span
        ote_bottom = range_high - 0.786 * span
        ote_side = "bull"
    else:
        ote_bottom = range_low + 0.618 * span
        ote_top = range_low + 0.786 * span
        ote_side = "bear"

    dealing_range = {
        "range_high": round(range_high, digits),
        "range_low": round(range_low, digits),
        "equilibrium": round(equilibrium, digits),
        "start_ts": int(ts[min(hi_idx, lo_idx)]),
        "end_ts": last_ts,
        "high_ts": int(ts[hi_idx]),
        "low_ts": int(ts[lo_idx]),
        "current_pos_pct": round(pos_pct, 1),
        "zone": zone,
        "ote_side": ote_side,
        "ote_top": round(ote_top, digits),
        "ote_bottom": round(ote_bottom, digits),
        "in_ote": bool(ote_bottom <= last_close <= ote_top),
    }

    # =========================================================================
    # 6. Summary
    # =========================================================================
    if selected_structures:
        ls = selected_structures[-1]
        last_structure = f"{ls['type'].upper()}_{ls['side'].upper()}"
    else:
        last_structure = "NONE"

    nearest_fvg: dict[str, Any] | None = None
    if active_fvgs:
        nf = active_fvgs[0]
        dist_atr = abs(nf["ce_mid"] - last_close) / max(cur_atr, 1e-9)
        nearest_fvg = {
            "side": nf["side"],
            "is_ifvg": nf["is_ifvg"],
            "top": nf["top"],
            "bottom": nf["bottom"],
            "ce_mid": nf["ce_mid"],
            "dist_atr": round(dist_atr, 2),
        }

    untouched_liq = active_bsl + active_ssl
    untouched_liq.sort(key=lambda p: abs(p["price"] - last_close))
    nearest_liquidity: dict[str, Any] | None = None
    if untouched_liq:
        nl = untouched_liq[0]
        dist_atr = abs(nl["price"] - last_close) / max(cur_atr, 1e-9)
        nearest_liquidity = {
            "type": nl["type"],
            "is_equal": nl["is_equal"],
            "price": nl["price"],
            "dist_atr": round(dist_atr, 2),
        }

    bias_zh = {"BULLISH": "看多结构", "BEARISH": "看空结构", "NEUTRAL": "中性震荡"}[bias]
    zone_zh = {"PREMIUM": "溢价区(Premium)", "DISCOUNT": "折价区(Discount)", "EQUILIBRIUM": "均衡区(EQ)"}[zone]
    nf_zh = (
        f"最近{'IFVG' if nearest_fvg['is_ifvg'] else 'FVG'}({nearest_fvg['side'].upper()} {nearest_fvg['bottom']}–{nearest_fvg['top']}, 距 {nearest_fvg['dist_atr']} ATR)"
        if nearest_fvg
        else "无活跃FVG"
    )
    nl_zh = (
        f"最近流动性 {nearest_liquidity['type']}{'(EQ)' if nearest_liquidity['is_equal'] else ''} @ {nearest_liquidity['price']} ({nearest_liquidity['dist_atr']} ATR)"
        if nearest_liquidity
        else "无临近流动性池"
    )
    summary_zh = (
        f"ICT {bias_zh}（最新 {last_structure}）· 位于{zone_zh} {pos_pct:.0f}% · "
        f"活跃FVG 多{active_fvg_bull_total}/空{active_fvg_bear_total}(IFVG {active_ifvg_total}) · "
        f"OB 多{active_ob_bull_total}/空{active_ob_bear_total} · {nf_zh} · {nl_zh}。"
    )

    nf_en = (
        f"nearest {'IFVG' if nearest_fvg['is_ifvg'] else 'FVG'} {nearest_fvg['side'].upper()} [{nearest_fvg['bottom']}–{nearest_fvg['top']}] ({nearest_fvg['dist_atr']} ATR)"
        if nearest_fvg
        else "no active FVG"
    )
    nl_en = (
        f"nearest {nearest_liquidity['type']}{'(EQ)' if nearest_liquidity['is_equal'] else ''} @ {nearest_liquidity['price']} ({nearest_liquidity['dist_atr']} ATR)"
        if nearest_liquidity
        else "no resting liquidity"
    )
    summary_en = (
        f"ICT {bias} ({last_structure}) in {zone} ({pos_pct:.0f}%) · "
        f"Active FVG {active_fvg_bull_total}B/{active_fvg_bear_total}S (IFVG {active_ifvg_total}), "
        f"OB {active_ob_bull_total}B/{active_ob_bear_total}S · {nf_en} · {nl_en}."
    )

    return {
        "ok": True,
        "bar_count": int(n),
        "atr": round(cur_atr, digits),
        "last_close": round(last_close, digits),
        "last_ts": last_ts,
        "compute_ms": round((time.perf_counter() - t0) * 1000.0, 2),
        "fvgs": selected_fvgs,
        "order_blocks": selected_obs,
        "structures": selected_structures,
        "liquidity_pools": selected_liq,
        "sweeps": dedup_sweeps,
        "dealing_range": dealing_range,
        "summary": {
            "bias": bias,
            "zone": zone,
            "current_pos_pct": round(pos_pct, 1),
            "active_fvg_bull": active_fvg_bull_total,
            "active_fvg_bear": active_fvg_bear_total,
            "active_ifvg": active_ifvg_total,
            "active_ob_bull": active_ob_bull_total,
            "active_ob_bear": active_ob_bear_total,
            "last_structure": last_structure,
            "nearest_fvg": nearest_fvg,
            "nearest_liquidity": nearest_liquidity,
            "summary_zh": summary_zh,
            "summary_en": summary_en,
        },
    }
