"""
Training script for stock prediction models.

Usage:
    python -m ml_models.trainer --tickers AAPL GOOGL --period 2y --horizon 5
"""

from __future__ import annotations

import argparse
import logging

import yfinance as yf
import pandas as pd

from ml_models.predictor_factory import get_predictor_for_ticker

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def train_models(tickers: list[str], period: str = "2y", horizon: int = 5) -> dict:
    """Train prediction models for each ticker."""
    results = {}

    for ticker in tickers:
        logger.info(f"Training model for {ticker}...")
        predictor = get_predictor_for_ticker(ticker)
        try:
            df = yf.download(ticker, period=period, progress=False)
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)

            if df.empty or len(df) < 100:
                logger.warning(f"Insufficient data for {ticker} ({len(df)} rows), skipping")
                continue

            metrics = predictor.train(ticker, df, horizon)
            results[ticker] = metrics
            logger.info(f"{ticker} metrics: {metrics}")

        except Exception as e:
            logger.error(f"Training failed for {ticker}: {e}")
            results[ticker] = {"error": str(e)}

    return results


def main():
    parser = argparse.ArgumentParser(description="Train stock prediction models")
    parser.add_argument("--tickers", nargs="+", default=["AAPL", "GOOGL", "MSFT", "AMZN", "TSLA"])
    parser.add_argument("--period", default="2y")
    parser.add_argument("--horizon", type=int, default=5)
    args = parser.parse_args()

    results = train_models(args.tickers, args.period, args.horizon)
    print("\n=== Training Results ===")
    for ticker, metrics in results.items():
        print(f"  {ticker}: {metrics}")


if __name__ == "__main__":
    main()
