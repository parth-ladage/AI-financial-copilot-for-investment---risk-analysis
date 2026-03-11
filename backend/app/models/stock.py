"""
SQLAlchemy ORM model for stock prices and features.
"""

from datetime import datetime, date
from sqlalchemy import String, Float, BigInteger, Date, DateTime, Integer
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.database import Base


class StockPrice(Base):
    __tablename__ = "stock_prices"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ticker: Mapped[str] = mapped_column(String(10), index=True, nullable=False)
    asset_type: Mapped[str] = mapped_column(String(10), default="stock", nullable=False)
    date: Mapped[date] = mapped_column(Date, nullable=False)
    open: Mapped[float] = mapped_column(Float, nullable=False)
    high: Mapped[float] = mapped_column(Float, nullable=False)
    low: Mapped[float] = mapped_column(Float, nullable=False)
    close: Mapped[float] = mapped_column(Float, nullable=False)
    adj_close: Mapped[float] = mapped_column(Float, nullable=True)
    volume: Mapped[int] = mapped_column(BigInteger, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class StockFeature(Base):
    __tablename__ = "stock_features"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ticker: Mapped[str] = mapped_column(String(10), index=True, nullable=False)
    asset_type: Mapped[str] = mapped_column(String(10), default="stock", nullable=False)
    date: Mapped[date] = mapped_column(Date, nullable=False)
    sma_20: Mapped[float] = mapped_column(Float, nullable=True)
    sma_50: Mapped[float] = mapped_column(Float, nullable=True)
    ema_12: Mapped[float] = mapped_column(Float, nullable=True)
    ema_26: Mapped[float] = mapped_column(Float, nullable=True)
    rsi_14: Mapped[float] = mapped_column(Float, nullable=True)
    macd: Mapped[float] = mapped_column(Float, nullable=True)
    macd_signal: Mapped[float] = mapped_column(Float, nullable=True)
    bollinger_upper: Mapped[float] = mapped_column(Float, nullable=True)
    bollinger_lower: Mapped[float] = mapped_column(Float, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class SentimentRecord(Base):
    __tablename__ = "sentiment_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ticker: Mapped[str] = mapped_column(String(10), index=True, nullable=False)
    headline: Mapped[str] = mapped_column(String(500), nullable=False)
    source: Mapped[str] = mapped_column(String(100), nullable=True)
    sentiment_label: Mapped[str] = mapped_column(String(20), nullable=False)
    sentiment_score: Mapped[float] = mapped_column(Float, nullable=False)
    published_at: Mapped[datetime] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
