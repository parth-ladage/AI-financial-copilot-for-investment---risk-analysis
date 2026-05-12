"""
Forex data API routes.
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
async def list_forex(db: AsyncSession = Depends(get_db)):
    """Return a summary of all tracked forex pairs."""
    service = StockService(db)
    return await service.get_all_summaries("forex")


@router.get("/{ticker}", response_model=list[StockPriceOut])
async def get_forex_history(
    ticker: str,
    limit: int = Query(60, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
):
    """Return recent forex price history."""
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
async def get_forex_features(
    ticker: str,
    limit: int = Query(30, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    """Return computed forex technical features for a ticker."""
    service = StockService(db)
    return await service.get_features(ticker.upper(), limit)


@router.post("/ingest", response_model=IngestionResponse)
async def ingest_forex_data(
    body: IngestionRequest,
    db: AsyncSession = Depends(get_db),
):
    """Trigger forex data ingestion from yfinance."""
    service = StockService(db)
    return await service.ingest(body.tickers, body.period, "forex")


@router.get("/{ticker}/predict")
async def predict_forex(ticker: str, horizon: int = Query(5, ge=1, le=30), db: AsyncSession = Depends(get_db)):
    """Predict future forex prices for a ticker."""
    service = StockService(db)
    return await service.predict(ticker.upper(), horizon)


@router.post("/{ticker}/train")
async def train_forex_model(ticker: str, horizon: int = Query(5, ge=1, le=30), db: AsyncSession = Depends(get_db)):
    """Train ML model for a forex ticker."""
    service = StockService(db)
    return await service.train(ticker.upper(), horizon)


@router.post("/train/all")
async def train_all_forex(horizon: int = Query(5, ge=1, le=30), db: AsyncSession = Depends(get_db)):
    """Train ML models for all tracked forex pairs."""
    service = StockService(db)
    tickers = service._tickers_for_type("forex")
    results = {}
    for ticker in tickers:
        results[ticker] = await service.train(ticker, horizon)
    return {
        "message": "Bulk forex training complete",
        "total_tickers": len(tickers),
        "results": results,
    }
