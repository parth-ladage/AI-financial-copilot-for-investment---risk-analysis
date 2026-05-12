"""
Bulk training script for ML models.
Trains XGBoost models for all tracked tickers (stocks, crypto, forex).
Can be run manually or via API endpoint.
"""

import asyncio
import logging
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from backend.app.config import settings
from backend.app.services.stock_service import StockService

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)


async def train_all_models(horizon: int = 5):
    """Train models for all tickers."""
    engine = create_async_engine(settings.DATABASE_URL, echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        service = StockService(session)
        tickers = service._tickers_for_type(None)  # All tickers
        
        logger.info(f"Training models for {len(tickers)} tickers (horizon={horizon} days)...")
        
        success_count = 0
        failed_count = 0
        failed_tickers = []
        
        for ticker in tickers:
            try:
                logger.info(f"Training {ticker}...")
                result = await service.train(ticker, horizon)
                
                if result.get("success"):
                    logger.info(f"  ✓ {ticker}: {result.get('message')}")
                    success_count += 1
                else:
                    logger.warning(f"  ✗ {ticker}: {result.get('message')}")
                    failed_count += 1
                    failed_tickers.append(ticker)
                    
            except Exception as e:
                logger.error(f"  ✗ {ticker}: {str(e)}")
                failed_count += 1
                failed_tickers.append(ticker)
        
        logger.info("\n" + "="*60)
        logger.info(f"Training Complete: {success_count} succeeded, {failed_count} failed")
        logger.info("="*60)
        if failed_tickers:
            logger.info(f"Failed tickers: {', '.join(failed_tickers)}")
    
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(train_all_models(horizon=5))
