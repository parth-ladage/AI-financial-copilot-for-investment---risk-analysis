"""
Feature engineering — technical indicators from OHLCV data.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def compute_features(df: pd.DataFrame) -> pd.DataFrame:
    """Compute technical indicators and return as a DataFrame with the same index."""
    features = pd.DataFrame(index=df.index)

    close = df["Close"]

    # Simple Moving Averages
    features["sma_20"] = close.rolling(window=20).mean()
    features["sma_50"] = close.rolling(window=50).mean()

    # Exponential Moving Averages
    features["ema_12"] = close.ewm(span=12, adjust=False).mean()
    features["ema_26"] = close.ewm(span=26, adjust=False).mean()

    # RSI (Relative Strength Index)
    features["rsi_14"] = _compute_rsi(close, 14)

    # MACD
    features["macd"] = features["ema_12"] - features["ema_26"]
    features["macd_signal"] = features["macd"].ewm(span=9, adjust=False).mean()

    # Bollinger Bands
    rolling_mean = close.rolling(window=20).mean()
    rolling_std = close.rolling(window=20).std()
    features["bollinger_upper"] = rolling_mean + (rolling_std * 2)
    features["bollinger_lower"] = rolling_mean - (rolling_std * 2)

    return features


def _compute_rsi(series: pd.Series, period: int = 14) -> pd.Series:
    """Calculate RSI for a price series."""
    delta = series.diff()
    gain = delta.where(delta > 0, 0.0)
    loss = (-delta).where(delta < 0, 0.0)

    avg_gain = gain.rolling(window=period, min_periods=period).mean()
    avg_loss = loss.rolling(window=period, min_periods=period).mean()

    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    return rsi
