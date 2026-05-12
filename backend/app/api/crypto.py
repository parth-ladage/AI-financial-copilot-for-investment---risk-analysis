"""
Crypto data API routes.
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
async def list_crypto(db: AsyncSession = Depends(get_db)):
    """Return a summary of all tracked cryptocurrencies."""
    service = StockService(db)
    return await service.get_all_summaries("crypto")


@router.get("/{ticker}", response_model=list[StockPriceOut])
async def get_crypto_history(
    ticker: str,
    limit: int = Query(60, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
):
    """Return recent crypto price history."""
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
async def get_crypto_features(
    ticker: str,
    limit: int = Query(30, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    """Return computed crypto technical features for a ticker."""
    service = StockService(db)
    return await service.get_features(ticker.upper(), limit)


@router.post("/ingest", response_model=IngestionResponse)
async def ingest_crypto_data(
    body: IngestionRequest,
    db: AsyncSession = Depends(get_db),
):
    """Trigger crypto data ingestion from yfinance."""
    service = StockService(db)
    return await service.ingest(body.tickers, body.period, "crypto")


@router.get("/{ticker}/predict")
async def predict_crypto(ticker: str, horizon: int = Query(5, ge=1, le=30), db: AsyncSession = Depends(get_db)):
    """Predict future crypto prices for a ticker."""
    service = StockService(db)
    return await service.predict(ticker.upper(), horizon)


@router.post("/{ticker}/train")
async def train_crypto_model(ticker: str, horizon: int = Query(5, ge=1, le=30), db: AsyncSession = Depends(get_db)):
    """Train ML model for a crypto ticker."""
    service = StockService(db)
    return await service.train(ticker.upper(), horizon)


@router.post("/train/all")
async def train_all_crypto(horizon: int = Query(5, ge=1, le=30), db: AsyncSession = Depends(get_db)):
    """Train ML models for all tracked cryptocurrencies."""
    service = StockService(db)
    tickers = service._tickers_for_type("crypto")
    results = {}
    for ticker in tickers:
        results[ticker] = await service.train(ticker, horizon)
    return {
        "message": "Bulk crypto training complete",
        "total_tickers": len(tickers),
        "results": results,
    }
