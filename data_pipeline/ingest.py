"""
Standalone ingestion script — can be run as a cron job or CLI tool.

Usage:
    python -m data_pipeline.ingest --tickers AAPL GOOGL MSFT --period 2y
"""

from __future__ import annotations

import argparse
import logging

import yfinance as yf
import pandas as pd

from data_pipeline.clean import clean_ohlcv

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def ingest(tickers: list[str], period: str = "1y", output_dir: str = "./data") -> None:
    """Download, clean, and save OHLCV data as parquet files."""
    import os
    os.makedirs(output_dir, exist_ok=True)

    for ticker in tickers:
        logger.info(f"Downloading {ticker}...")
        df = yf.download(ticker, period=period, progress=False)
        if df.empty:
            logger.warning(f"No data for {ticker}, skipping")
            continue

        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        df = clean_ohlcv(df)
        out_path = os.path.join(output_dir, f"{ticker}.parquet")
        df.to_parquet(out_path)
        logger.info(f"Saved {len(df)} rows to {out_path}")


def main():
    parser = argparse.ArgumentParser(description="Financial data ingestion CLI")
    parser.add_argument("--tickers", nargs="+", default=["AAPL", "GOOGL", "MSFT", "AMZN", "TSLA"])
    parser.add_argument("--period", default="1y")
    parser.add_argument("--output", default="./data")
    args = parser.parse_args()

    ingest(args.tickers, args.period, args.output)


if __name__ == "__main__":
    main()
