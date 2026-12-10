from __future__ import annotations

import logging
from typing import Any

import numpy as np
import pandas as pd
from skfolio import RiskMeasure
from skfolio.optimization import MeanRisk, ObjectiveFunction, RiskBudgeting
from skfolio.preprocessing import prices_to_returns

logger = logging.getLogger(__name__)


def optimize_portfolio_skfolio(
    candles_by_symbol: dict[str, pd.DataFrame],
    max_weight: float | None = None,
    min_weight: float | None = None,
    transaction_cost: float = 0.00022,
) -> dict[str, Any]:
    """Module 05: Dynamic multi-asset capital allocation using skfolio across any
    selected set of MT5 symbols (1 to 20+ pairs).
    """
    symbols = [
        s for s, df in candles_by_symbol.items() if df is not None and not df.empty and len(df) >= 25
    ]
    if len(symbols) == 1:
        sym = symbols[0]
        return {
            "method": "single_symbol_full_allocation",
            "weights": {sym: 1.0},
            "expected_sharpe": 0.0,
            "expected_vol_pct": 0.0,
            "assets": [sym],
        }
    if len(symbols) < 2:
        n = max(len(candles_by_symbol), 1)
        equal = {s: round(1.0 / n, 4) for s in candles_by_symbol}
        return {
            "method": "equal_fallback",
            "weights": equal,
            "expected_sharpe": 0.0,
            "expected_vol_pct": 0.0,
            "assets": list(equal.keys()),
        }

    price_cols = {}
    for sym in symbols:
        s = candles_by_symbol[sym]["close"].astype(float)
        s = s[~s.index.duplicated(keep="last")]
        # Align mixed M5/H1 series cleanly by resampling to 1h or 5min common grid when needed
        price_cols[sym] = s

    prices_df = pd.DataFrame(price_cols).sort_index().ffill().dropna()
    if len(prices_df) < 20:
        # Fallback: take last N aligned positional closes when mixed timeframes don't overlap densely
        min_len = min(len(v) for v in price_cols.values())
        take = min(min_len, 160)
        prices_df = pd.DataFrame({k: v.tail(take).to_numpy() for k, v in price_cols.items()})

    X = prices_to_returns(prices_df)
    valid_syms = [c for c in X.columns if float(X[c].std()) > 1e-10]
    if len(valid_syms) < 2:
        n = len(symbols)
        equal = {s: round(1.0 / n, 4) for s in symbols}
        return {
            "method": "equal_low_variance",
            "weights": equal,
            "expected_sharpe": 0.0,
            "expected_vol_pct": 0.0,
            "assets": symbols,
        }
    X = X[valid_syms]

    n_valid = len(valid_syms)
    eff_min = min_weight if min_weight is not None else round(min(0.05, 0.45 / n_valid), 4)
    eff_max = max_weight if max_weight is not None else round(max(0.25, min(0.60, 2.6 / n_valid)), 4)
    if eff_min * n_valid >= 0.95:
        eff_min = round(0.5 / n_valid, 4)
    if eff_max * n_valid <= 1.05:
        eff_max = round(min(1.0, 1.8 / n_valid), 4)

    method_used = "skfolio.RiskBudgeting(VARIANCE)"
    try:
        model = RiskBudgeting(
            risk_measure=RiskMeasure.VARIANCE,
            min_weights=eff_min,
            max_weights=eff_max,
            transaction_costs=transaction_cost,
        )
        model.fit(X)
        raw_w = np.asarray(model.weights_, dtype=float)
    except Exception as exc:
        logger.debug("skfolio RiskBudgeting fallback to MeanRisk: %s", exc)
        try:
            method_used = "skfolio.MeanRisk(MINIMIZE_RISK)"
            model = MeanRisk(
                objective_function=ObjectiveFunction.MINIMIZE_RISK,
                risk_measure=RiskMeasure.VARIANCE,
                min_weights=eff_min,
                max_weights=eff_max,
                transaction_costs=transaction_cost,
            )
            model.fit(X)
            raw_w = np.asarray(model.weights_, dtype=float)
        except Exception as exc2:
            logger.debug("skfolio MeanRisk fallback to inverse-vol: %s", exc2)
            method_used = "inverse_volatility_fallback"
            vols = X.std().to_numpy(dtype=float)
            inv = 1.0 / np.maximum(vols, 1e-8)
            raw_w = inv / inv.sum()

    raw_w = np.clip(raw_w, 0.0, 1.0)
    raw_w = raw_w / max(raw_w.sum(), 1e-12)
    weights = {s: round(float(w), 4) for s, w in zip(valid_syms, raw_w)}
    for s in candles_by_symbol:
        weights.setdefault(s, 0.0)
    total_w = sum(weights.values())
    if total_w > 0:
        first_k = valid_syms[0]
        weights[first_k] = round(weights[first_k] + (1.0 - total_w), 4)

    port_ret = X.to_numpy() @ raw_w
    ann_factor = np.sqrt(288.0 * 365.0)
    vol_pct = float(np.std(port_ret) * ann_factor * 100.0)
    sharpe = float((np.mean(port_ret) / max(np.std(port_ret), 1e-10)) * ann_factor)

    return {
        "method": method_used,
        "weights": weights,
        "expected_sharpe": round(sharpe, 2),
        "expected_vol_pct": round(vol_pct, 2),
        "assets": valid_syms,
        "constraints": {
            "min_weight": eff_min,
            "max_weight": eff_max,
            "transaction_cost": transaction_cost,
        },
    }
