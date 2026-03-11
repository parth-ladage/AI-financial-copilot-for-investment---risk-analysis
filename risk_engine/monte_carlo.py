"""
Monte Carlo simulation for price forecasting.
Uses Geometric Brownian Motion (GBM).
"""

from __future__ import annotations

import numpy as np


def monte_carlo_simulation(
    last_price: float,
    returns: np.ndarray,
    days: int = 252,
    simulations: int = 10000,
) -> dict:
    """
    Run Monte Carlo simulation using GBM.

    Args:
        last_price: Latest closing price.
        returns: Historical log returns.
        days: Forecast horizon in trading days.
        simulations: Number of simulation paths.

    Returns:
        dict with median, p5, p95, and full paths summary.
    """
    if len(returns) == 0:
        return {"median": last_price, "p5": last_price, "p95": last_price}

    mu = np.mean(returns)
    sigma = np.std(returns)

    # GBM: S(t) = S(0) * exp((mu - sigma^2/2)*t + sigma*W(t))
    dt = 1  # daily
    paths = np.zeros((simulations, days))

    for i in range(simulations):
        prices = [last_price]
        for d in range(days):
            shock = np.random.normal(mu * dt, sigma * np.sqrt(dt))
            price = prices[-1] * np.exp(shock)
            prices.append(price)
        paths[i] = prices[1:]

    final_prices = paths[:, -1]

    return {
        "median": float(np.median(final_prices)),
        "p5": float(np.percentile(final_prices, 5)),
        "p95": float(np.percentile(final_prices, 95)),
        "mean": float(np.mean(final_prices)),
        "std": float(np.std(final_prices)),
        "min": float(np.min(final_prices)),
        "max": float(np.max(final_prices)),
    }
