"""
Shared utility functions.
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta
from functools import lru_cache


def setup_logging(level: str = "INFO") -> None:
    """Configure application-wide logging."""
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s | %(name)-28s | %(levelname)-7s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def trading_days_between(start: datetime, end: datetime) -> int:
    """Estimate the number of trading days between two dates."""
    total_days = (end - start).days
    weeks = total_days // 7
    remainder = total_days % 7
    return weeks * 5 + min(remainder, 5)


def format_currency(value: float, currency: str = "USD") -> str:
    """Format a float as a currency string."""
    if currency == "USD":
        return f"${value:,.2f}"
    return f"{value:,.2f} {currency}"


def pct_change(old: float, new: float) -> float:
    """Calculate percentage change."""
    if old == 0:
        return 0.0
    return ((new - old) / abs(old)) * 100
