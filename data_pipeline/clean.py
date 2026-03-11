"""
Data cleaning utilities for OHLCV data.
"""

from __future__ import annotations

import pandas as pd
import numpy as np


def clean_ohlcv(df: pd.DataFrame) -> pd.DataFrame:
    """Clean and validate an OHLCV DataFrame."""
    df = df.copy()

    # Drop rows with all NaN values
    df.dropna(how="all", inplace=True)

    # Forward-fill small gaps (max 3 consecutive missing days)
    df.ffill(limit=3, inplace=True)

    # Drop any remaining NaN rows
    df.dropna(subset=["Close"], inplace=True)

    # Remove rows with non-positive prices
    for col in ["Open", "High", "Low", "Close"]:
        if col in df.columns:
            df = df[df[col] > 0]

    # Remove rows with zero volume
    if "Volume" in df.columns:
        df = df[df["Volume"] >= 0]

    # Sort by date ascending
    df.sort_index(inplace=True)

    # Remove duplicate dates
    df = df[~df.index.duplicated(keep="last")]

    return df


def detect_outliers(series: pd.Series, n_std: float = 3.0) -> pd.Series:
    """Return a boolean mask of outlier values (beyond n standard deviations)."""
    mean = series.mean()
    std = series.std()
    return (series - mean).abs() > (n_std * std)
