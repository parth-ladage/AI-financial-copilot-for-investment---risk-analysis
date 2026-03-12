"""
Stock data service — ingestion, feature lookup, prediction wrapper.
Supports stocks, cryptocurrencies, and forex pairs.
"""

from __future__ import annotations

import logging
from datetime import datetime

import numpy as np
import pandas as pd
import yfinance as yf
from sqlalchemy import select, desc, func
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.config import settings
from backend.app.models.stock import StockPrice, StockFeature
from backend.app.models.schemas import StockSummaryOut, StockFeatureOut, IngestionResponse
from backend.app.pipelines.data_ingestion import fetch_data
from backend.app.pipelines.feature_engineering import compute_features

logger = logging.getLogger(__name__)


def _detect_asset_type(ticker: str) -> str:
    """Infer asset type from ticker format."""
    if ticker.endswith("=X"):
        return "forex"
    if ticker.endswith("-USD") or ticker.endswith("-USDT"):
        return "crypto"
    return "stock"


class StockService:
    def __init__(self, db: AsyncSession | None = None):
        self.db = db

    # ── Helpers ────────────────────────────────────────────────

    def _tickers_for_type(self, asset_type: str | None) -> list[str]:
        """Return default ticker list based on asset type."""
        if asset_type == "crypto":
            return settings.DEFAULT_CRYPTO
        if asset_type == "forex":
            return settings.DEFAULT_FOREX
        if asset_type == "stock":
            return settings.DEFAULT_TICKERS
        # None → all
        return settings.DEFAULT_TICKERS + settings.DEFAULT_CRYPTO + settings.DEFAULT_FOREX

    # ── Public ─────────────────────────────────────────────────

    async def get_all_summaries(self, asset_type: str | None = None) -> list[StockSummaryOut]:
        """Return summary cards for tracked tickers, optionally filtered by asset_type."""
        tickers = self._tickers_for_type(asset_type)
        summaries: list[StockSummaryOut] = []
        for ticker in tickers:
            result = await self.db.execute(
                select(StockPrice)
                .where(StockPrice.ticker == ticker)
                .order_by(desc(StockPrice.date))
                .limit(2)
            )
            rows = result.scalars().all()
            atype = _detect_asset_type(ticker)
            if rows:
                latest = rows[0]
                prev_close = rows[1].close if len(rows) > 1 else latest.close
                change_pct = ((latest.close - prev_close) / prev_close) * 100 if prev_close else 0
                summaries.append(
                    StockSummaryOut(
                        ticker=ticker,
                        asset_type=atype,
                        current_price=latest.close,
                        change_pct=round(change_pct, 2),
                    )
                )
            else:
                summaries.append(StockSummaryOut(ticker=ticker, asset_type=atype))
        return summaries

    async def get_features(self, ticker: str, limit: int) -> list[StockFeatureOut]:
        """Return latest technical features for a ticker."""
        result = await self.db.execute(
            select(StockFeature)
            .where(StockFeature.ticker == ticker)
            .order_by(desc(StockFeature.date))
            .limit(limit)
        )
        return result.scalars().all()

    async def ingest(self, tickers: list[str] | None, period: str, asset_type: str | None = None) -> IngestionResponse:
        """Download OHLCV data from yfinance, compute features, store in DB."""
        if tickers:
            ticker_list = tickers
        else:
            ticker_list = self._tickers_for_type(asset_type)
        total_rows = 0

        for ticker in ticker_list:
            try:
                df = fetch_data(ticker, period)
                if df.empty:
                    logger.warning(f"No data returned for {ticker}")
                    continue

                # Flatten MultiIndex columns if present
                if isinstance(df.columns, pd.MultiIndex):
                    df.columns = df.columns.get_level_values(0)

                atype = _detect_asset_type(ticker)
                rows_inserted = await self._store_prices(ticker, df, atype)
                total_rows += rows_inserted

                # Compute and store features
                await self._store_features(ticker, df, atype)

            except Exception as e:
                logger.error(f"Failed to ingest {ticker}: {e}")

        return IngestionResponse(
            message="Ingestion complete",
            tickers_processed=ticker_list,
            rows_inserted=total_rows,
        )

    async def predict(self, ticker: str, horizon: int) -> dict:
        """Load trained model and predict next N days."""
        try:
            from ml_models.stock_predictor import StockPredictor
            predictor = StockPredictor()
            predictor.load(ticker)
            predictions = predictor.predict(ticker, horizon)
            return {
                "ticker": ticker,
                "horizon_days": horizon,
                "predictions": predictions,
            }
        except FileNotFoundError:
            return {
                "ticker": ticker,
                "horizon_days": horizon,
                "predictions": [],
                "message": f"No trained model found for {ticker}. Run training first.",
            }

    # ── Private ────────────────────────────────────────────────

    async def _store_prices(self, ticker: str, df: pd.DataFrame, asset_type: str = "stock") -> int:
        """Persist OHLCV DataFrame rows to the database."""
        count = 0
        for idx, row in df.iterrows():
            date_val = idx.date() if hasattr(idx, "date") else idx
            vol = row.get("Volume")
            volume = int(vol) if vol is not None and not (isinstance(vol, float) and np.isnan(vol)) else None
            price = StockPrice(
                ticker=ticker,
                asset_type=asset_type,
                date=date_val,
                open=float(row["Open"]),
                high=float(row["High"]),
                low=float(row["Low"]),
                close=float(row["Close"]),
                adj_close=float(row.get("Adj Close", row["Close"])),
                volume=volume,
            )
            self.db.add(price)
            count += 1
        await self.db.flush()
        return count

    async def _store_features(self, ticker: str, df: pd.DataFrame, asset_type: str = "stock") -> None:
        """Compute and store technical indicators."""
        features_df = compute_features(df)
        # MySQL cannot store NaN — convert to None (SQL NULL)
        _clean = lambda v: None if (v is None or (isinstance(v, float) and np.isnan(v))) else float(v)
        for idx, row in features_df.iterrows():
            date_val = idx.date() if hasattr(idx, "date") else idx
            feature = StockFeature(
                ticker=ticker,
                asset_type=asset_type,
                date=date_val,
                sma_20=_clean(row.get("sma_20")),
                sma_50=_clean(row.get("sma_50")),
                ema_12=_clean(row.get("ema_12")),
                ema_26=_clean(row.get("ema_26")),
                rsi_14=_clean(row.get("rsi_14")),
                macd=_clean(row.get("macd")),
                macd_signal=_clean(row.get("macd_signal")),
                bollinger_upper=_clean(row.get("bollinger_upper")),
                bollinger_lower=_clean(row.get("bollinger_lower")),
            )
            self.db.add(feature)
        await self.db.flush()
