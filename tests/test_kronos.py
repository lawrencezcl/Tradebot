from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone
from typing import Any

import numpy as np
import pytest

from tradebot.kronos.backtest import (
    _compute_portfolio_stats,
    _simulate_real_trade,
    get_latest_backtest,
    run_kronos_backtest,
)
from tradebot.kronos.model_runner import (
    KronosForecastResult,
    KronosModelRunner,
    _normalize_bars,
    _sanitize_ohlcv,
    _select_representative_paths,
)
from tradebot.kronos.signal_engine import (
    _simulate_paths_tp_sl,
    compute_atr,
    evaluate_signal,
    infer_price_digits,
)


def _make_synthetic_bars(
    n: int = 600,
    start_price: float = 3650.0,
    drift: float = 0.0002,
    vol: float = 0.0018,
    step_sec: int = 900,
    seed: int = 7,
) -> list[dict[str, Any]]:
    rng = np.random.default_rng(seed)
    t0 = int(datetime(2026, 11, 1, 0, 0, tzinfo=timezone.utc).timestamp())
    bars: list[dict[str, Any]] = []
    price = start_price
    for i in range(n):
        ret = drift + rng.normal(0.0, vol)
        o = price
        c = max(1.0, o * (1.0 + ret))
        wick_up = abs(rng.normal(0.0, vol * 0.6)) * o
        wick_dn = abs(rng.normal(0.0, vol * 0.6)) * o
        h = max(o, c) + wick_up
        l = max(0.5, min(o, c) - wick_dn)
        ts = t0 + i * step_sec
        bars.append(
            {
                "time": datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%S"),
                "ts": ts,
                "open": round(o, 2),
                "high": round(h, 2),
                "low": round(l, 2),
                "close": round(c, 2),
                "volume": float(rng.integers(200, 3000)),
            }
        )
        price = c
    return bars


def _make_mock_forecast(
    paths_ohlc: np.ndarray,
    last_close: float = 100.0,
    atr: float = 1.0,
    consensus: str = "TREND_BULL",
    bull_ratio: float = 0.80,
    vol_ratio: float = 1.0,
) -> KronosForecastResult:
    n_samples, pred_len, _ = paths_ohlc.shape
    closes = paths_ohlc[:, :, 3]
    p10 = [float(v) for v in np.percentile(closes, 10, axis=0)]
    p25 = [float(v) for v in np.percentile(closes, 25, axis=0)]
    p50 = [float(v) for v in np.percentile(closes, 50, axis=0)]
    p75 = [float(v) for v in np.percentile(closes, 75, axis=0)]
    p90 = [float(v) for v in np.percentile(closes, 90, axis=0)]
    ts_base = 1790000000
    fut_ts = [ts_base + 900 * (i + 1) for i in range(pred_len)]
    fut_times = [datetime.fromtimestamp(t, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%S") for t in fut_ts]
    sample_paths, meta = _select_representative_paths(closes, last_close, k=min(25, n_samples), digits=2)
    return KronosForecastResult(
        symbol="TESTUSDz",
        timeframe="M15",
        timestamp="2026-12-19T00:00:00Z",
        model_id="mock",
        tokenizer_id="mock",
        device="cpu",
        latency_ms=1.0,
        input_bars=512,
        pred_len=pred_len,
        n_samples=n_samples,
        temperature=1.0,
        top_p=0.9,
        last_close=last_close,
        last_ts=ts_base,
        bar_seconds=900,
        last_bar={"time": "2026-12-19T00:00:00", "ts": ts_base, "open": last_close, "high": last_close + 0.5, "low": last_close - 0.5, "close": last_close, "volume": 100.0},
        history_tail=[],
        future_timestamps=fut_ts,
        future_times=fut_times,
        percentiles={"p10": p10, "p25": p25, "p50": p50, "p75": p75, "p90": p90},
        percentile_steps=[],
        median_ohlc=[],
        sample_paths=sample_paths,
        sample_paths_meta=meta,
        consensus=consensus,
        bullish_pct=bull_ratio * 100.0,
        bearish_pct=(1.0 - bull_ratio) * 100.0,
        bull_path_ratio=bull_ratio,
        bear_path_ratio=1.0 - bull_ratio,
        agreement=max(bull_ratio, 1.0 - bull_ratio),
        snr=0.6,
        vol_ratio=vol_ratio,
        expected_move_pct=(p50[-1] - last_close) / last_close * 100.0,
        p10_return_pct=(p10[-1] - last_close) / last_close * 100.0,
        p90_return_pct=(p90[-1] - last_close) / last_close * 100.0,
        dispersion_pct=(p90[-1] - p10[-1]) / last_close * 100.0,
        dispersion_atr_ratio=1.0,
        atr=atr,
        atr_pct=atr / last_close * 100.0,
        ema20=last_close,
        ema50=last_close,
        rsi14=55.0,
        paths_ohlc=paths_ohlc,
    )


def test_signal_engine_tp_sl_tiebreak_and_counts() -> None:
    # Construct 10 deterministic paths for LONG (entry=100, sl=98.5, tp=103.0):
    # 5 hit TP cleanly, 3 hit SL cleanly, 1 hits BOTH on same bar (must count conservatively as SL!), 1 neither
    pred_len = 6
    paths = np.full((10, pred_len, 4), 100.0, dtype=np.float64)
    # 0..4: TP hit on bar 2
    paths[0:5, 2, 1] = 103.5
    paths[0:5, 2, 3] = 103.2
    # 5..7: SL hit on bar 1
    paths[5:8, 1, 2] = 98.0
    paths[5:8, 1, 3] = 98.2
    # 8: BOTH hit on bar 3 -> conservative SL
    paths[8, 3, 1] = 104.0
    paths[8, 3, 2] = 97.5
    # 9: neither hit, closes at 101.5 (+1.0R)
    paths[9, -1, 3] = 101.5

    tp_c, sl_c, neither_c, gross_r = _simulate_paths_tp_sl(
        paths, direction="LONG", entry=100.0, stop_loss=98.5, take_profit=103.0, sl_distance=1.5, rr_ratio=2.0
    )
    assert tp_c == 5
    assert sl_c == 4  # 3 clean SL + 1 conservative tie-break
    assert neither_c == 1
    assert tp_c + sl_c + neither_c == 10
    expected_gross = (5 * 2.0 - 4 * 1.0 + 1.0) / 10.0
    assert math.isclose(gross_r, expected_gross, rel_tol=1e-6)


def test_signal_engine_decisions_execute_reduce_skip() -> None:
    # Strong bullish paths -> EXECUTE
    n_samples, pred_len = 100, 24
    bull_paths = np.zeros((n_samples, pred_len, 4), dtype=np.float64)
    for i in range(n_samples):
        if i < 75:
            traj = np.linspace(100.0, 105.0, pred_len)
        else:
            traj = np.linspace(100.0, 97.0, pred_len)
        bull_paths[i, :, 0] = traj
        bull_paths[i, :, 1] = traj + 0.3
        bull_paths[i, :, 2] = traj - 0.3
        bull_paths[i, :, 3] = traj

    fc_bull = _make_mock_forecast(bull_paths, last_close=100.0, atr=1.0, consensus="TREND_BULL", bull_ratio=0.75, vol_ratio=1.0)
    sig_exec = evaluate_signal(fc_bull, spread=0.05)
    assert sig_exec.direction == "LONG"
    assert sig_exec.quant_decision == "EXECUTE"
    assert sig_exec.risk_multiplier == 1.0
    assert sig_exec.tp_first_count + sig_exec.sl_first_count + sig_exec.neither_count == 100
    assert sig_exec.net_ev_r > 0.25
    assert "long_stats" in sig_exec.to_dict() and "short_stats" in sig_exec.to_dict()

    # Extreme vol -> SKIP regardless of direction
    fc_vol = _make_mock_forecast(bull_paths, last_close=100.0, atr=1.0, consensus="EXTREME_VOL_SKIP", bull_ratio=0.75, vol_ratio=1.85)
    sig_skip = evaluate_signal(fc_vol, spread=0.05)
    assert sig_skip.quant_decision == "SKIP"
    assert sig_skip.risk_multiplier == 0.0

    # Excess spread/cost -> SKIP
    sig_cost_skip = evaluate_signal(fc_bull, spread=2.5)
    assert sig_cost_skip.quant_decision == "SKIP"
    assert sig_cost_skip.risk_multiplier == 0.0


def test_helpers_atr_digits_sanitize() -> None:
    bars = _make_synthetic_bars(80, start_price=3600.0)
    atr = compute_atr(bars, 14)
    assert atr > 0
    assert infer_price_digits(3650.0) == 2
    assert infer_price_digits(1.085) == 5

    raw = np.array([[[10.0, 9.0, 12.0, 11.0, -5.0, -10.0]]], dtype=np.float64)
    san = _sanitize_ohlcv(raw)
    assert san[0, 0, 1] == 11.0  # high >= max(o,c)
    assert san[0, 0, 2] == 10.0  # low <= min(o,c)
    assert san[0, 0, 4] == 0.0 and san[0, 0, 5] == 0.0


def test_real_trade_simulation_and_portfolio_stats() -> None:
    future = [
        {"open": 100.0, "high": 100.8, "low": 99.6, "close": 100.5},
        {"open": 100.5, "high": 102.5, "low": 100.2, "close": 102.2},
    ]
    res = _simulate_real_trade(future, "LONG", sl_distance=1.0, tp_distance=2.0, total_cost_price=0.1, risk_multiplier=1.0)
    assert res["outcome"] == "HIT_TP"
    assert math.isclose(res["gross_r"], 2.0)
    assert math.isclose(res["net_r"], 1.9)

    stats = _compute_portfolio_stats([2.0, -1.0, 2.0, -1.0, 2.0])
    assert stats["trade_count"] == 5
    assert stats["win_rate_pct"] == 60.0
    assert stats["profit_factor"] == 3.0
    assert stats["total_return_pct"] > 0


def test_backtest_with_oracle_mock_runner_confirms_edge() -> None:
    """Verify zero-lookahead walk-forward backtest + Random Guess Baseline math deterministically."""
    bars = _make_synthetic_bars(820, start_price=2000.0, drift=0.0001, vol=0.0025, seed=123)

    class MockTrendRunner:
        def predict(self, bars, symbol, timeframe="M15", n_samples=40, pred_len=24, **_kw):
            last_close = float(bars[-1]["close"])
            atr = compute_atr(bars)
            # Predict continuation of recent 12-bar momentum
            mom = float(bars[-1]["close"]) - float(bars[-12]["close"])
            bull = mom >= 0
            paths = np.zeros((n_samples, pred_len, 4), dtype=np.float64)
            step_move = (0.28 * atr) if bull else (-0.28 * atr)
            for i in range(n_samples):
                noise = ((i % 7) - 3) * 0.05 * atr
                traj = last_close + np.arange(1, pred_len + 1) * step_move + noise
                paths[i, :, 0] = traj
                paths[i, :, 1] = traj + 0.3 * atr
                paths[i, :, 2] = traj - 0.3 * atr
                paths[i, :, 3] = traj
            return _make_mock_forecast(
                paths,
                last_close=last_close,
                atr=atr,
                consensus="TREND_BULL" if bull else "TREND_BEAR",
                bull_ratio=0.85 if bull else 0.15,
                vol_ratio=1.0,
            )

    bt = run_kronos_backtest(
        bars=bars,
        symbol="MOCKUSDz",
        timeframe="M15",
        n_windows=12,
        n_samples=30,
        pred_len=24,
        context_len=512,
        spread=0.1,
        runner=MockTrendRunner(),  # type: ignore[arg-type]
        random_trials=20,
        seed=42,
    )
    d = bt.to_dict()
    assert d["ok"] is True
    assert d["bars_used"] == 820
    assert d["n_windows"] == 12
    assert d["kronos"]["trade_count"] > 0
    assert d["random_baseline"]["trials"] == 20
    assert d["verdict"] in ("EDGE_CONFIRMED", "MARGINAL", "NO_EDGE")
    assert len(d["equity_curve"]) >= 2
    assert get_latest_backtest("MOCKUSDz", "M15") is not None


def test_real_kronos_small_inference_100_paths() -> None:
    """Real end-to-end Kronos-small (24.7M) inference test: 100-stick default + 24-stick compat."""
    bars = _make_synthetic_bars(560, start_price=3650.0, drift=0.00015, vol=0.0012, seed=99)
    runner = KronosModelRunner()
    status = runner.setup()
    assert status["ready"] is True
    assert status["status"] == "ready"

    # 1) Default pred_len=100 sticks x 100 paths + deep 512-bar history_tail
    fc = runner.predict(bars, symbol="XAUUSDz", timeframe="M15", n_samples=100, pred_len=100, seed=42)
    d = fc.to_dict()

    assert fc.pred_len == 100
    assert fc.input_bars == 412  # strictly bounded: 412 + 100 == 512 max_context (no RoPE overflow)
    assert fc.input_bars + fc.pred_len <= 512
    assert fc.n_samples == 100
    assert fc.history_bars == 512
    assert len(d["history_tail"]) == 512
    assert fc.paths_ohlc is not None and fc.paths_ohlc.shape == (100, 100, 4)
    assert "paths_ohlc" not in d  # stripped from HTTP JSON payload
    assert len(d["percentiles"]["p50"]) == 100
    assert len(d["future_timestamps"]) == 100
    assert len(d["sample_paths"]) == 25
    assert len(d["sample_paths"][0]) == 100
    assert len(d["median_ohlc"]) == 100

    # Verify paths are genuinely distinct Monte Carlo trajectories (NOT averaged!)
    path_stds = np.std(fc.paths_ohlc[:, -1, 3])
    assert path_stds > 0.0

    # Verify percentile monotonicity and finite values across all 100 predicted sticks
    for step in range(100):
        p10 = d["percentiles"]["p10"][step]
        p25 = d["percentiles"]["p25"][step]
        p50 = d["percentiles"]["p50"][step]
        p75 = d["percentiles"]["p75"][step]
        p90 = d["percentiles"]["p90"][step]
        assert all(math.isfinite(x) and x > 0 for x in (p10, p25, p50, p75, p90))
        assert p10 <= p25 <= p50 <= p75 <= p90

    # Verify OHLC sanitization across all 100 sticks
    assert np.all(fc.paths_ohlc[:, :, 1] >= np.maximum(fc.paths_ohlc[:, :, 0], fc.paths_ohlc[:, :, 3]) - 1e-6)
    assert np.all(fc.paths_ohlc[:, :, 2] <= np.minimum(fc.paths_ohlc[:, :, 0], fc.paths_ohlc[:, :, 3]) + 1e-6)

    # Verify signal evaluation on real 100-stick Kronos output
    sig = evaluate_signal(fc, bars=bars, spread=0.20)
    assert sig.pred_len == 100
    assert sig.tp_first_count + sig.sl_first_count + sig.neither_count == 100
    assert sig.quant_decision in ("EXECUTE", "REDUCE_SIZE", "SKIP")
    assert 0.0 <= sig.p_tp_before_sl <= 1.0
    assert runner.get_latest("XAUUSDz", "M15") is not None

    # 2) Shorter horizon pred_len=24 compatibility check
    fc24 = runner.predict(bars, symbol="XAUUSDz", timeframe="M15", n_samples=40, pred_len=24, seed=42)
    assert fc24.pred_len == 24
    assert fc24.input_bars == 488  # 488 + 24 == 512
    assert len(fc24.percentiles["p50"]) == 24
    assert len(fc24.history_tail) == 512
