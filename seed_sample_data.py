"""
Seed sample market data for development/testing.
Generates realistic OHLCV data for stocks, crypto, and forex.
"""

import asyncio
from datetime import datetime, timedelta
import numpy as np
from sqlalchemy import select, delete, text
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from backend.app.models.stock import StockPrice, StockFeature
from backend.app.models.schemas import StockSummaryOut
from backend.app.config import settings
from backend.app.database import Base


async def generate_sample_prices(
    ticker: str, 
    asset_type: str = "stock", 
    days: int = 365, 
    start_price: float = 150.0
) -> list[dict]:
    """Generate realistic OHLCV data."""
    prices = []
    current_price = start_price
    volatility = 0.02 if asset_type == "stock" else 0.03
    
    for i in range(days, 0, -1):
        date = datetime.now().date() - timedelta(days=i)
        
        # Realistic price movement
        daily_return = np.random.normal(0.0005, volatility)
        open_price = current_price
        close_price = current_price * (1 + daily_return)
        high_price = max(open_price, close_price) * (1 + abs(np.random.normal(0, volatility/2)))
        low_price = min(open_price, close_price) * (1 - abs(np.random.normal(0, volatility/2)))
        volume = int(np.random.lognormal(15, 1))
        
        prices.append({
            "ticker": ticker,
            "asset_type": asset_type,
            "date": date,
            "open": round(open_price, 2),
            "high": round(high_price, 2),
            "low": round(low_price, 2),
            "close": round(close_price, 2),
            "adj_close": round(close_price, 2),
            "volume": volume,
        })
        
        current_price = close_price
    
    return prices


async def seed_database():
    """Create sample data and populate database."""
    # Create async engine and session
    engine = create_async_engine(settings.DATABASE_URL, echo=False)
    
    async_session = sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    async with async_session() as session:
        # Clear existing data
        await session.execute(delete(StockFeature))
        await session.execute(delete(StockPrice))
        await session.commit()
        
        print("Seeding sample market data...")
        
        # Define tickers to seed
        stocks_to_seed = {
            ("AAPL", "stock", 180.0),
            ("GOOGL", "stock", 140.0),
            ("MSFT", "stock", 380.0),
            ("AMZN", "stock", 170.0),
            ("TSLA", "stock", 250.0),
            ("META", "stock", 320.0),
            ("NVDA", "stock", 900.0),
            ("JPM", "stock", 160.0),
            ("V", "stock", 280.0),
            ("JNJ", "stock", 160.0),
            ("BTC-USD", "crypto", 42000.0),
            ("ETH-USD", "crypto", 2200.0),
            ("BNB-USD", "crypto", 600.0),
            ("SOL-USD", "crypto", 180.0),
            ("XRP-USD", "crypto", 0.60),
            ("ADA-USD", "crypto", 0.80),
            ("EURUSD=X", "forex", 1.08),
            ("GBPUSD=X", "forex", 1.27),
            ("USDJPY=X", "forex", 150.0),
            ("AUDUSD=X", "forex", 0.67),
        }
        
        total_inserted = 0
        for ticker, asset_type, start_price in stocks_to_seed:
            prices_data = await generate_sample_prices(
                ticker, asset_type, days=365, start_price=start_price
            )
            
            for price_dict in prices_data:
                stock_price = StockPrice(**price_dict)
                session.add(stock_price)
            
            await session.commit()
            total_inserted += len(prices_data)
            print(f"  ✓ {ticker}: {len(prices_data)} records")
        
        print(f"\n✓ Seeded {total_inserted} price records for {len(stocks_to_seed)} tickers")
    
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed_database())
