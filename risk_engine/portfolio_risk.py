"""
Portfolio risk metrics — Sharpe, Sortino, Max Drawdown, Beta.
"""

from __future__ import annotations

import numpy as np


def sharpe_ratio(returns: np.ndarray, risk_free_rate: float = 0.02, periods: int = 252) -> float:
    """
    Annualised Sharpe Ratio.

    Args:
        returns: Daily log-returns.
        risk_free_rate: Annual risk-free rate (default 2%).
        periods: Trading days per year.
    """
    if len(returns) == 0 or np.std(returns) == 0:
        return 0.0
    daily_rf = risk_free_rate / periods
    excess = returns - daily_rf
    return float(np.mean(excess) / np.std(excess) * np.sqrt(periods))


def sortino_ratio(returns: np.ndarray, risk_free_rate: float = 0.02, periods: int = 252) -> float:
    """
    Annualised Sortino Ratio (downside deviation only).
    """
    if len(returns) == 0:
        return 0.0
    daily_rf = risk_free_rate / periods
    excess = returns - daily_rf
    downside = excess[excess < 0]
    if len(downside) == 0 or np.std(downside) == 0:
        return 0.0
    return float(np.mean(excess) / np.std(downside) * np.sqrt(periods))


def max_drawdown(prices: np.ndarray) -> float:
    """
    Maximum drawdown as a fraction (0 to 1).

    Args:
        prices: Array of price levels (not returns).
    """
    if len(prices) < 2:
        return 0.0
    cummax = np.maximum.accumulate(prices)
    drawdown = (cummax - prices) / cummax
    return float(np.max(drawdown))


def beta(stock_returns: np.ndarray, market_returns: np.ndarray) -> float:
    """
    Beta coefficient: Cov(stock, market) / Var(market).
    """
    min_len = min(len(stock_returns), len(market_returns))
    if min_len < 2:
        return 0.0
    sr = stock_returns[-min_len:]
    mr = market_returns[-min_len:]
    cov = np.cov(sr, mr)
    if cov[1, 1] == 0:
        return 0.0
    return float(cov[0, 1] / cov[1, 1])
