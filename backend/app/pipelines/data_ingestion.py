"""
Data ingestion pipeline — pulls data from yfinance, Alpha Vantage, and CoinGecko.
"""

from __future__ import annotations

import io
import logging
from datetime import datetime
from typing import Optional

import pandas as pd
import requests
import yfinance as yf
from alpha_vantage.foreignexchange import ForeignExchange
from alpha_vantage.timeseries import TimeSeries
from alpha_vantage.cryptocurrencies import CryptoCurrencies

from backend.app.config import settings

logger = logging.getLogger(__name__)

COINGECKO_TICKER_MAP = {
    "BTC": "bitcoin",
    "ETH": "ethereum",
    "BNB": "binancecoin",
    "SOL": "solana",
    "XRP": "ripple",
    "ADA": "cardano",
}


def fetch_yfinance(ticker: str, period: str = "1y", start: Optional[str] = None, end: Optional[str] = None) -> pd.DataFrame:
    """Download OHLCV data from Yahoo Finance. Accepts optional start/end strings (YYYY-MM-DD)."""
    logger.info(f"Fetching {ticker} from yfinance (period={period} start={start} end={end})")
    try:
        if start or end:
            df = yf.download(ticker, start=start, end=end, progress=False)
        else:
            df = yf.download(ticker, period=period, progress=False)

        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        return df
    except Exception as e:
        logger.warning(f"yfinance fetch failed for {ticker}: {e}")
        return pd.DataFrame()


def fetch_alpha_vantage(ticker: str) -> pd.DataFrame:
    """Download daily OHLCV from Alpha Vantage (fallback source)."""
    api_key = settings.ALPHA_VANTAGE_API_KEY
    if not api_key:
        logger.warning("Alpha Vantage API key not configured")
        return pd.DataFrame()

    try:
        if ticker.endswith("-USD") or ticker.endswith("-USDT"):
            sym = ticker.split("-")[0]
            cc = CryptoCurrencies(key=api_key, output_format="pandas")
            data, _ = cc.get_digital_currency_daily(symbol=sym, market="USD")
            if data.empty:
                return pd.DataFrame()
            data = data[["1. open", "2. high", "3. low", "4. close", "5. volume"]]
            data.columns = ["Open", "High", "Low", "Close", "Volume"]
        elif ticker.endswith("=X"):
            symbol = ticker.replace("=X", "")
            fx = ForeignExchange(key=api_key, output_format="pandas")
            from_symbol = symbol[:3]
            to_symbol = symbol[3:]
            data, _ = fx.get_currency_exchange_daily(from_symbol=from_symbol, to_symbol=to_symbol, outputsize="compact")
            if data.empty:
                return pd.DataFrame()
            data = data[["1. open", "2. high", "3. low", "4. close"]]
            data.columns = ["Open", "High", "Low", "Close"]
            data["Volume"] = None
        else:
            ts = TimeSeries(key=api_key, output_format="pandas")
            data, _ = ts.get_daily(symbol=ticker, outputsize="compact")
            if data.empty:
                return pd.DataFrame()
            data = data[["1. open", "2. high", "3. low", "4. close", "5. volume"]]
            data.columns = ["Open", "High", "Low", "Close", "Volume"]

        data.index = pd.to_datetime(data.index)
        return data.sort_index()
    except Exception as e:
        logger.error(f"Alpha Vantage fetch failed for {ticker}: {e}")
        return pd.DataFrame()


def fetch_coin_gecko(ticker: str, period: str = "1y") -> pd.DataFrame:
    """Fetch crypto OHLCV from CoinGecko as a fallback source."""
    sym = ticker.replace("-USD", "").replace("-USDT", "")
    coin_id = COINGECKO_TICKER_MAP.get(sym)
    if not coin_id:
        logger.warning(f"CoinGecko lookup not configured for {ticker}")
        return pd.DataFrame()

    logger.info(f"Fetching {ticker} from CoinGecko ({coin_id})")
    try:
        url = f"https://api.coingecko.com/api/v3/coins/{coin_id}/market_chart"
        params = {"vs_currency": "usd", "days": 365, "interval": "daily"}
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        payload = response.json()

        prices = payload.get("prices", [])
        volumes = payload.get("total_volumes", [])
        if not prices:
            return pd.DataFrame()

        rows = []
        for i, (timestamp, price) in enumerate(prices):
            date = pd.to_datetime(timestamp, unit="ms").normalize()
            volume = volumes[i][1] if i < len(volumes) else None
            rows.append({
                "Date": date,
                "Open": price,
                "High": price,
                "Low": price,
                "Close": price,
                "Volume": volume,
            })

        df = pd.DataFrame(rows).set_index("Date")
        return df.sort_index()
    except Exception as e:
        logger.error(f"CoinGecko fetch failed for {ticker}: {e}")
        return pd.DataFrame()


def fetch_exchangerate_host(ticker: str, period: str = "1y") -> pd.DataFrame:
    """Fetch forex timeseries from exchangerate.host as a fallback for currency pairs."""
    if not ticker.endswith("=X"):
        return pd.DataFrame()

    symbol = ticker.replace("=X", "")
    base = symbol[:3]
    quote = symbol[3:]
    logger.info(f"Fetching {ticker} from exchangerate.host ({base}->{quote})")
    try:
        end = pd.Timestamp.now().normalize()
        if period == "1y":
            start = end - pd.DateOffset(years=1)
        else:
            # default to 365 days for other unspecified periods
            start = end - pd.DateOffset(days=365)

        params = {
            "start_date": start.strftime("%Y-%m-%d"),
            "end_date": end.strftime("%Y-%m-%d"),
            "base": base,
            "symbols": quote,
        }
        url = "https://api.exchangerate.host/timeseries"
        resp = requests.get(url, params=params, timeout=30)
        resp.raise_for_status()
        payload = resp.json()
        rates = payload.get("rates", {})
        if not rates:
            return pd.DataFrame()

        rows = []
        for date_str in sorted(rates.keys()):
            day = rates[date_str]
            rate = day.get(quote)
            if rate is None:
                continue
            date = pd.to_datetime(date_str).normalize()
            rows.append({
                "Date": date,
                "Open": rate,
                "High": rate,
                "Low": rate,
                "Close": rate,
                "Volume": None,
            })

        df = pd.DataFrame(rows).set_index("Date")
        return df.sort_index()
    except Exception as e:
        logger.error(f"ExchangeRateHost fetch failed for {ticker}: {e}")
        return pd.DataFrame()


def fetch_stooq(ticker: str) -> pd.DataFrame:
    """Download daily OHLCV from Stooq if still available."""
    stooq_ticker = ticker.lower().replace("=x", "")
    url = f"https://stooq.com/q/d/l/?s={stooq_ticker}&i=d"
    logger.info(f"Fetching {ticker} from Stooq ({stooq_ticker})")
    try:
        response = requests.get(url, timeout=30)
        if response.status_code != 200 or "Get your apikey" in response.text:
            return pd.DataFrame()
        df = pd.read_csv(io.StringIO(response.text))
        if df.empty or "Date" not in df.columns:
            return pd.DataFrame()

        df["Date"] = pd.to_datetime(df["Date"])
        df.set_index("Date", inplace=True)
        return df.sort_index()
    except Exception as e:
        logger.error(f"Stooq fetch failed for {ticker}: {e}")
        return pd.DataFrame()


def fetch_data(ticker: str, period: str = "1y", start: Optional[str] = None, end: Optional[str] = None) -> pd.DataFrame:
    """Fetch data with yfinance as primary, Alpha Vantage and CoinGecko as fallbacks.

    Supports optional `start`/`end` (YYYY-MM-DD) for incremental fetches. If `start`/`end`
    are provided, `yfinance` will be called with those bounds and results from other
    providers will be filtered to that range.
    """
    df = fetch_yfinance(ticker, period, start=start, end=end)
    if df.empty:
        logger.info(f"yfinance returned no data for {ticker}, trying Alpha Vantage")
        df = fetch_alpha_vantage(ticker)

    if df.empty and ticker.endswith("-USD"):
        logger.info(f"Alpha Vantage returned no data for {ticker}, trying CoinGecko")
        df = fetch_coin_gecko(ticker, period)

    if df.empty:
        # Try exchangerate.host for forex pairs first
        if ticker.endswith("=X"):
            logger.info(f"Alpha Vantage returned no data for {ticker}, trying exchangerate.host")
            df = fetch_exchangerate_host(ticker, period)

        if df.empty:
            logger.info(f"Alpha Vantage returned no data for {ticker}, trying Stooq")
            df = fetch_stooq(ticker)

    if not df.empty and period == "1y" and len(df) > 365:
        try:
            cutoff = pd.Timestamp.now().normalize() - pd.DateOffset(years=1)
            if df.index.tz is not None:
                cutoff = cutoff.tz_localize(df.index.tz)
            df = df[df.index >= cutoff]
        except Exception as e:
            logger.warning(f"Failed to trim dates for {ticker}: {e}")

    # If a start/end range was requested, filter any provider output to the requested window
    if not df.empty and (start or end):
        try:
            if start:
                s = pd.to_datetime(start)
                df = df[df.index >= s]
            if end:
                e = pd.to_datetime(end)
                df = df[df.index <= e]
        except Exception as e:
            logger.warning(f"Failed to filter by start/end for {ticker}: {e}")

    return df
