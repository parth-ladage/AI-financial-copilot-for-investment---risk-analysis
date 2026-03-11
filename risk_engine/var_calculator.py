"""
Value at Risk (VaR) calculations.
"""

from __future__ import annotations

import numpy as np
from scipy import stats


def historical_var(returns: np.ndarray, confidence_level: float = 0.05) -> float:
    """
    Historical Value at Risk.

    Args:
        returns: Array of log returns.
        confidence_level: e.g. 0.05 for 95% VaR, 0.01 for 99% VaR.

    Returns:
        VaR as a positive number (expected max loss).
    """
    if len(returns) == 0:
        return 0.0
    var = np.percentile(returns, confidence_level * 100)
    return float(-var)


def parametric_var(returns: np.ndarray, confidence_level: float = 0.05) -> float:
    """
    Parametric VaR assuming normal distribution.

    Args:
        returns: Array of log returns.
        confidence_level: e.g. 0.05 for 95% VaR.

    Returns:
        VaR as a positive number.
    """
    if len(returns) == 0:
        return 0.0
    mu = np.mean(returns)
    sigma = np.std(returns)
    z = stats.norm.ppf(confidence_level)
    var = -(mu + z * sigma)
    return float(var)


def conditional_var(returns: np.ndarray, confidence_level: float = 0.05) -> float:
    """
    Conditional VaR (Expected Shortfall) — average loss beyond VaR.

    Args:
        returns: Array of log returns.
        confidence_level: e.g. 0.05 for 95% CVaR.

    Returns:
        CVaR as a positive number.
    """
    if len(returns) == 0:
        return 0.0
    var = np.percentile(returns, confidence_level * 100)
    cvar = returns[returns <= var].mean()
    return float(-cvar) if not np.isnan(cvar) else 0.0
