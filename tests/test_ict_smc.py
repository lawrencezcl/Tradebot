from __future__ import annotations

import math
import time
from datetime import datetime, timezone
from typing import Any

import numpy as np

from tradebot.indicators.ict_smc import compute_ict_smc


def _bar(idx: int, o: float, h: float, l: float, c: float, v: float = 1000.0) -> dict[str, Any]:
    ts = 1790000000 + idx * 300
    return {
        "time": datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%S"),
        "ts": ts,
        "open": o,
        "high": h,
        "low": l,
        "close": c,
        "volume": v,
    }


def _make_random_walk_bars(n: int = 800, start: float = 27000.0, seed: int = 42) -> list[dict[str, Any]]:
    rng = np.random.default_rng(seed)
    bars: list[dict[str, Any]] = []
    price = start
    for i in range(n):
        ret = rng.normal(0.0, 0.0014)
        o = price
        c = max(10.0, o * (1.0 + ret))
        wu = abs(rng.normal(0.0, 0.0008)) * o
        wd = abs(rng.normal(0.0, 0.0008)) * o
        h = max(o, c) + wu
        l = min(o, c) - wd
        bars.append(_bar(i, round(o, 2), round(h, 2), round(l, 2), round(c, 2), float(rng.integers(500, 3000))))
        price = c
    return bars


def test_ict_smc_fvg_ifvg_and_mitigation() -> None:
    # Build deterministic series with:
    # 1) Bullish FVG that gets inverted (IFVG -> bear)
    # 2) Fresh unmitigated Bullish FVG near the end
    bars: list[dict[str, Any]] = []
    for i in range(15):
        bars.append(_bar(i, 100.0, 100.5, 99.5, 100.2))

    # Bullish FVG #1 at i=17: high[15]=100.5, displacement at 16, low[17]=103.5 -> gap 3.0
    bars.append(_bar(15, 100.0, 100.5, 99.6, 100.2))
    bars.append(_bar(16, 100.2, 104.0, 100.1, 103.8))
    bars.append(_bar(17, 103.8, 105.0, 103.5, 104.5))
    # Strong opposing candle closes below 100.5 -> flips FVG #1 into Bearish IFVG!
    bars.append(_bar(18, 104.5, 104.6, 99.0, 99.2))
    bars.append(_bar(19, 99.2, 100.0, 98.5, 99.0))
    # Now create a fresh unmitigated Bearish FVG at i=22: low[20]=98.5, high[22]=95.5
    bars.append(_bar(20, 99.0, 99.4, 98.5, 98.8))
    bars.append(_bar(21, 98.8, 98.9, 95.0, 95.2))
    bars.append(_bar(22, 95.2, 95.5, 94.0, 94.5))
    bars.append(_bar(23, 94.5, 95.0, 94.0, 94.4))

    res = compute_ict_smc(bars, max_fvgs=8, min_fvg_atr=0.25)
    assert res["ok"] is True
    fvgs = res["fvgs"]
    assert any(f["is_ifvg"] and f["side"] == "bear" for f in fvgs), f"Expected Bearish IFVG in {fvgs}"
    assert any((not f["is_ifvg"]) and f["side"] == "bear" and (not f["mitigated"]) for f in fvgs)
    for f in fvgs:
        assert math.isclose(f["ce_mid"], (f["top"] + f["bottom"]) / 2.0, abs_tol=0.01)
        assert 0.0 <= f["fill_pct"] <= 100.0


def test_ict_smc_bos_choch_ob_and_liquidity_sweep() -> None:
    # Construct clean institutional swings:
    # Peak at 105 (idx 8) -> Trough at 98 (idx 16) -> BOS bull break above 105 at idx 22 ->
    # Peak at 112 (idx 28) -> BSL sweep wick above 112 & close below at idx 35 ->
    # CHoCH bear break below trough 104 (idx 32) at idx 39
    prices = [
        100, 101, 102, 103, 104, 104.5, 104.8, 104.9, 105.0,  # 0..8 (SH @ 8 = 105)
        104.2, 103.5, 102.5, 101.5, 100.5, 99.5, 98.8, 98.0,  # 9..16 (SL @ 16 = 98)
        99.0, 100.5, 102.0, 103.5, 104.5, 106.5, 108.0, 109.5,  # 17..24 (BOS bull @ 22!)
        110.5, 111.0, 111.5, 112.0,  # 25..28 (SH @ 28 = 112)
        110.5, 109.0, 106.5, 104.0,  # 29..32 (SL @ 32 = 104)
        106.0, 109.0, 111.0,  # 33..35 (idx 35 will wick to 113.0 and close 110.5 -> BSL SWEEP!)
        108.5, 106.0, 104.5, 102.5,  # 36..39 (CHoCH bear @ 39!)
        102.0, 101.8, 101.5,
    ]
    bars: list[dict[str, Any]] = []
    for i, c in enumerate(prices):
        o = prices[i - 1] if i > 0 else c - 0.3
        h = max(o, c) + 0.2
        l = min(o, c) - 0.2
        if i == 8:
            h = 105.0
        elif i == 16:
            l = 98.0
        elif i == 28:
            h = 112.0
        elif i == 32:
            l = 104.0
        elif i == 35:
            # Explicit BSL liquidity sweep above 112.0 with close back below!
            o, h, l, c = 109.0, 113.2, 108.8, 110.2
        bars.append(_bar(i, o, h, l, c))

    res = compute_ict_smc(bars, swing_left=3, swing_right=3)
    assert res["ok"] is True

    structs = res["structures"]
    assert any(s["type"] == "BOS" and s["side"] == "bull" for s in structs), f"Expected BOS bull in {structs}"
    assert any(s["type"] == "CHoCH" and s["side"] == "bear" for s in structs), f"Expected CHoCH bear in {structs}"
    assert res["summary"]["bias"] == "BEARISH"
    assert res["summary"]["last_structure"] == "CHOCH_BEAR"

    # Order blocks detected
    assert len(res["order_blocks"]) >= 1
    for ob in res["order_blocks"]:
        assert ob["top"] >= ob["mid"] >= ob["bottom"]

    # BSL sweep detected at idx 35
    assert any(sw["side"] == "BSL" and sw["wick_price"] > 112.0 for sw in res["sweeps"]), f"Expected BSL sweep in {res['sweeps']}"

    # Dealing range valid
    dr = res["dealing_range"]
    assert dr is not None
    assert dr["range_high"] > dr["equilibrium"] > dr["range_low"]
    assert dr["ote_top"] > dr["ote_bottom"]
    assert dr["zone"] in ("PREMIUM", "DISCOUNT", "EQUILIBRIUM")


def test_ict_smc_performance_800_bars() -> None:
    bars = _make_random_walk_bars(800, start=27800.0, seed=101)
    # Warmup
    _ = compute_ict_smc(bars)

    t0 = time.perf_counter()
    res = compute_ict_smc(bars, max_fvgs=8, max_obs=6, max_structures=10, max_liquidity=6)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    assert res["ok"] is True
    assert res["bar_count"] == 800
    assert elapsed_ms < 25.0, f"Too slow on 800 bars: {elapsed_ms:.2f}ms"
    assert len(res["fvgs"]) <= 8
    assert len(res["order_blocks"]) <= 6
    assert len(res["structures"]) <= 10
    assert len(res["liquidity_pools"]) <= 6
    assert len(res["sweeps"]) <= 6
    assert res["summary"]["bias"] in ("BULLISH", "BEARISH", "NEUTRAL")
    assert res["summary"]["summary_zh"] and res["summary"]["summary_en"]


def test_ict_smc_short_input_graceful() -> None:
    bars = _make_random_walk_bars(8)
    res = compute_ict_smc(bars)
    assert res["ok"] is False
    assert res["fvgs"] == []
    assert res["dealing_range"] is None
    assert res["summary"]["bias"] == "NEUTRAL"
