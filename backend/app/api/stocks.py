"""
Stock data API routes.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from backend.app.database import get_db
from backend.app.models.stock import StockPrice
from backend.app.models.schemas import (
    StockPriceOut,
    StockSummaryOut,
    StockFeatureOut,
    IngestionRequest,
    IngestionResponse,
)
from backend.app.services.stock_service import StockService

router = APIRouter(redirect_slashes=False)


@router.get("/", response_model=list[StockSummaryOut])
async def list_stocks(
    asset_type: str | None = Query(None, description="Filter by asset type: stock, crypto, forex"),
    db: AsyncSession = Depends(get_db),
):
    """Return a summary of all tracked tickers, optionally filtered by asset type."""
    service = StockService(db)
    return await service.get_all_summaries(asset_type)


@router.get("/{ticker}", response_model=list[StockPriceOut])
async def get_stock_history(
    ticker: str,
    limit: int = Query(60, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
):
    """Return recent price history for a ticker."""
    result = await db.execute(
        select(StockPrice)
        .where(StockPrice.ticker == ticker.upper())
        .order_by(desc(StockPrice.date))
        .limit(limit)
    )
    rows = result.scalars().all()
    if not rows:
        raise HTTPException(404, f"No data found for {ticker.upper()}")
    return rows


@router.get("/{ticker}/features", response_model=list[StockFeatureOut])
async def get_stock_features(
    ticker: str,
    limit: int = Query(30, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    """Return computed technical features for a ticker."""
    service = StockService(db)
    return await service.get_features(ticker.upper(), limit)


@router.post("/ingest", response_model=IngestionResponse)
async def ingest_stock_data(
    body: IngestionRequest,
    db: AsyncSession = Depends(get_db),
):
    """Trigger data ingestion from yfinance. Supports stocks, crypto, and forex."""
    service = StockService(db)
    return await service.ingest(body.tickers, body.period, body.asset_type)


@router.get("/{ticker}/predict")
async def predict_stock(ticker: str, horizon: int = Query(5, ge=1, le=30), db: AsyncSession = Depends(get_db)):
    """Predict future prices for ticker (stocks, crypto, forex)."""
    service = StockService(db)
    return await service.predict(ticker.upper(), horizon)


@router.post("/{ticker}/train")
async def train_stock_model(ticker: str, horizon: int = Query(5, ge=1, le=30), db: AsyncSession = Depends(get_db)):
    """Train ML model for ticker using historical data."""
    service = StockService(db)
    return await service.train(ticker.upper(), horizon)


@router.post("/train/all")
async def train_all_models(horizon: int = Query(5, ge=1, le=30), db: AsyncSession = Depends(get_db)):
    """Train ML models for all tracked tickers."""
    service = StockService(db)
    tickers = service._tickers_for_type(None)  # All tickers
    
    results = {}
    for ticker in tickers:
        result = await service.train(ticker, horizon)
        results[ticker] = result
    
    return {
        "message": "Bulk training initiated",
        "total_tickers": len(tickers),
        "results": results,
    }
