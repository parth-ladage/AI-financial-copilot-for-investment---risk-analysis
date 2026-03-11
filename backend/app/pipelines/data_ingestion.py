"""
Data ingestion pipeline — pulls data from yfinance and Alpha Vantage.
"""

from __future__ import annotations

import logging
from datetime import datetime

import pandas as pd
import yfinance as yf
from alpha_vantage.timeseries import TimeSeries

from backend.app.config import settings

logger = logging.getLogger(__name__)


def fetch_yfinance(ticker: str, period: str = "1y") -> pd.DataFrame:
    """Download OHLCV data from Yahoo Finance."""
    logger.info(f"Fetching {ticker} from yfinance (period={period})")
    df = yf.download(ticker, period=period, progress=False)
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    return df


def fetch_alpha_vantage(ticker: str) -> pd.DataFrame:
    """Download daily OHLCV from Alpha Vantage (fallback source)."""
    api_key = settings.ALPHA_VANTAGE_API_KEY
    if not api_key:
        logger.warning("Alpha Vantage API key not configured")
        return pd.DataFrame()

    try:
        ts = TimeSeries(key=api_key, output_format="pandas")
        data, _ = ts.get_daily(symbol=ticker, outputsize="full")
        data.columns = ["Open", "High", "Low", "Close", "Volume"]
        data.index = pd.to_datetime(data.index)
        return data.sort_index()
    except Exception as e:
        logger.error(f"Alpha Vantage fetch failed for {ticker}: {e}")
        return pd.DataFrame()


def fetch_data(ticker: str, period: str = "1y") -> pd.DataFrame:
    """Fetch data with yfinance as primary and Alpha Vantage as fallback."""
    df = fetch_yfinance(ticker, period)
    if df.empty:
        logger.info(f"yfinance returned no data for {ticker}, trying Alpha Vantage")
        df = fetch_alpha_vantage(ticker)
    return df
