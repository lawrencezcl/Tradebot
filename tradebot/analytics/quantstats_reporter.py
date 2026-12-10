from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import quantstats as qs  # noqa: E402

from tradebot.config import REPORTS_DIR

logger = logging.getLogger(__name__)


def _clean_float(val: Any, default: float = 0.0) -> float:
    try:
        if hasattr(val, "item"):
            val = val.item()
        f = float(val)
        if np.isnan(f) or np.isinf(f):
            return default
        return f
    except Exception:
        return default


def generate_quantstats_report(
    portfolio_returns: pd.Series,
    benchmark_returns: pd.Series | None = None,
    output_path: Path | None = None,
) -> dict[str, Any]:
    """Module 04: Compute QuantStats metrics & generate standalone HTML tearsheet."""
    out_file = output_path or (REPORTS_DIR / "quantstats_report.html")
    out_file.parent.mkdir(parents=True, exist_ok=True)

    if portfolio_returns is None or len(portfolio_returns.dropna()) < 5:
        fallback_html = (
            "<html><body style='background:#05070d;color:#d6e4ff;font-family:monospace;padding:24px'>"
            "<h2>GROK // QuantStats Tearsheet</h2>"
            "<p>Collecting sufficient return observations for full tearsheet...</p></body></html>"
        )
        out_file.write_text(fallback_html, encoding="utf-8")
        return {
            "sharpe": 0.0,
            "sortino": 0.0,
            "max_drawdown_pct": 0.0,
            "win_rate_pct": 50.0,
            "volatility_pct": 0.0,
            "calmar": 0.0,
            "profit_factor": 1.0,
            "cagr_pct": 0.0,
            "cumulative_return_pct": 0.0,
            "report_path": str(out_file),
            "html_ready": True,
        }

    ret = portfolio_returns.copy().dropna()
    if isinstance(ret.index, pd.DatetimeIndex) and ret.index.tz is not None:
        ret.index = ret.index.tz_localize(None)

    # Aggregate 5m returns into hourly/daily buckets for crisp QuantStats metrics
    ret_hourly = ret.resample("1h").apply(lambda x: (1.0 + x).prod() - 1.0).dropna()
    use_ret = ret_hourly if len(ret_hourly) >= 12 else ret

    bench = None
    if benchmark_returns is not None and len(benchmark_returns.dropna()) >= 5:
        b = benchmark_returns.copy().dropna()
        if isinstance(b.index, pd.DatetimeIndex) and b.index.tz is not None:
            b.index = b.index.tz_localize(None)
        b_h = b.resample("1h").apply(lambda x: (1.0 + x).prod() - 1.0).dropna()
        bench = b_h.reindex(use_ret.index).fillna(0.0) if len(b_h) >= 12 else b.reindex(use_ret.index).fillna(0.0)

    periods = 24 * 365 if use_ret is ret_hourly else 288 * 365
    sharpe = _clean_float(qs.stats.sharpe(use_ret, periods=periods))
    sortino = _clean_float(qs.stats.sortino(use_ret, periods=periods))
    max_dd = abs(_clean_float(qs.stats.max_drawdown(use_ret))) * 100.0
    win_rate = _clean_float(qs.stats.win_rate(use_ret), 0.5) * 100.0
    vol = _clean_float(qs.stats.volatility(use_ret, periods=periods)) * 100.0
    calmar = _clean_float(qs.stats.calmar(use_ret))
    pf = _clean_float(qs.stats.profit_factor(use_ret), 1.0)
    cum_ret = _clean_float(qs.stats.comp(use_ret)) * 100.0

    # QuantStats HTML tearsheet expects daily-like DatetimeIndex for matplotlib plots
    html_ready = False
    try:
        # Map hourly/intraday bars onto synthetic daily sequence if span < 5 days so QuantStats
        # monthly/daily heatmaps render cleanly without empty plot errors.
        span_days = (use_ret.index[-1] - use_ret.index[0]).total_seconds() / 86400.0
        if span_days < 5.0:
            daily_idx = pd.date_range(end=pd.Timestamp.now("UTC").normalize().tz_localize(None), periods=len(use_ret), freq="D")
            html_ret = pd.Series(use_ret.to_numpy(), index=daily_idx, name="GROK Portfolio")
            html_bench = (
                pd.Series(bench.to_numpy(), index=daily_idx, name="BTCUSDz Benchmark")
                if bench is not None and len(bench) == len(use_ret)
                else None
            )
        else:
            html_ret = use_ret.resample("1D").apply(lambda x: (1.0 + x).prod() - 1.0).dropna()
            html_ret.name = "GROK Portfolio"
            html_bench = (
                bench.resample("1D").apply(lambda x: (1.0 + x).prod() - 1.0).reindex(html_ret.index).fillna(0.0)
                if bench is not None
                else None
            )
        qs.reports.html(
            html_ret,
            benchmark=html_bench,
            output=str(out_file),
            title="GROK // TRADING SYSTEM — QuantStats Tearsheet",
        )
        html_ready = out_file.exists() and out_file.stat().st_size > 500
    except Exception as exc:
        logger.warning("QuantStats full HTML generation fallback: %s", exc)
        fallback = f"""<!doctype html>
<html><head><meta charset="utf-8"><title>GROK QuantStats Report</title>
<style>body{{background:#05070d;color:#e2eeff;font-family:monospace;padding:28px}}
table{{border-collapse:collapse;width:100%;max-width:680px}}td,th{{border:1px solid #1b2a44;padding:10px;text-align:left}}
th{{background:#0d1626;color:#00f0ff}}</style></head>
<body><h1>GROK // TRADING SYSTEM — QuantStats Summary</h1>
<table><tr><th>Metric</th><th>Value</th></tr>
<tr><td>Sharpe Ratio</td><td>{sharpe:.2f}</td></tr>
<tr><td>Sortino Ratio</td><td>{sortino:.2f}</td></tr>
<tr><td>Max Drawdown</td><td>-{max_dd:.2f}%</td></tr>
<tr><td>Win Rate</td><td>{win_rate:.1f}%</td></tr>
<tr><td>Annualized Volatility</td><td>{vol:.2f}%</td></tr>
<tr><td>Profit Factor</td><td>{pf:.2f}</td></tr>
<tr><td>Cumulative Return</td><td>{cum_ret:+.2f}%</td></tr>
</table></body></html>"""
        out_file.write_text(fallback, encoding="utf-8")
        html_ready = True

    return {
        "sharpe": round(sharpe, 2),
        "sortino": round(sortino, 2),
        "max_drawdown_pct": round(max_dd, 2),
        "win_rate_pct": round(win_rate, 1),
        "volatility_pct": round(vol, 2),
        "calmar": round(calmar, 2),
        "profit_factor": round(min(pf, 99.0), 2),
        "cumulative_return_pct": round(cum_ret, 2),
        "report_path": str(out_file),
        "html_ready": html_ready,
    }
