"""
Sentiment analysis API routes.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.database import get_db
from backend.app.models.schemas import SentimentSummaryOut
from backend.app.services.sentiment_service import SentimentService

router = APIRouter()


@router.get("/{ticker}", response_model=SentimentSummaryOut)
async def get_sentiment(ticker: str, db: AsyncSession = Depends(get_db)):
    """Fetch recent news and analyse sentiment for a ticker."""
    service = SentimentService(db)
    return await service.analyze_ticker(ticker.upper())
