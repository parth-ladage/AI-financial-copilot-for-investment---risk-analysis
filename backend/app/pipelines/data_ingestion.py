"""
Data ingestion pipeline — pulls data from yfinance and Alpha Vantage.
"""

from __future__ import annotations

import logging
from datetime import datetime

import pandas as pd
import yfinance as yf
from alpha_vantage.timeseries import TimeSeries
from alpha_vantage.cryptocurrencies import CryptoCurrencies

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
        is_crypto = ticker.endswith("-USD") or ticker.endswith("-USDT")
        
        if is_crypto:
            cc = CryptoCurrencies(key=api_key, output_format="pandas")
            sym = ticker.split("-")[0]
            data, _ = cc.get_digital_currency_daily(symbol=sym, market="USD")
            data = data[['1. open', '2. high', '3. low', '4. close', '5. volume']]
            data.columns = ["Open", "High", "Low", "Close", "Volume"]
        else:
            ts = TimeSeries(key=api_key, output_format="pandas")
            data, _ = ts.get_daily(symbol=ticker, outputsize="full")
            data.columns = ["Open", "High", "Low", "Close", "Volume"]
            
        data.index = pd.to_datetime(data.index)
        return data.sort_index()
    except Exception as e:
        logger.error(f"Alpha Vantage fetch failed for {ticker}: {e}")
        return pd.DataFrame()


def fetch_stooq(ticker: str) -> pd.DataFrame:
    """Download daily OHLCV from Stooq (fallback for forex/metals)."""
    stooq_ticker = ticker.lower().replace('=x', '')
    url = f"https://stooq.com/q/d/l/?s={stooq_ticker}&i=d"
    logger.info(f"Fetching {ticker} from Stooq ({stooq_ticker})")
    try:
        df = pd.read_csv(url)
        if df.empty or 'Date' not in df.columns:
            return pd.DataFrame()
        
        df['Date'] = pd.to_datetime(df['Date'])
        df.set_index('Date', inplace=True)
        return df.sort_index()
    except Exception as e:
        logger.error(f"Stooq fetch failed for {ticker}: {e}")
        return pd.DataFrame()


def fetch_data(ticker: str, period: str = "1y") -> pd.DataFrame:
    """Fetch data with yfinance as primary, Alpha Vantage/Stooq as fallbacks."""
    df = fetch_yfinance(ticker, period)
    if df.empty:
        logger.info(f"yfinance returned no data for {ticker}, trying Alpha Vantage")
        df = fetch_alpha_vantage(ticker)
    if df.empty:
        logger.info(f"Alpha Vantage returned no data for {ticker}, trying Stooq")
        df = fetch_stooq(ticker)
        
    if not df.empty and period == "1y" and len(df) > 365:
        try:
            cutoff = pd.Timestamp.now().normalize() - pd.DateOffset(years=1)
            # Make sure cutoff has same tz info as index
            if df.index.tz is not None:
                cutoff = cutoff.tz_localize(df.index.tz)
            df = df[df.index >= cutoff]
        except Exception as e:
            logger.warning(f"Failed to trim dates for {ticker}: {e}")
            
    return df
