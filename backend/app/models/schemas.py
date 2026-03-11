"""
Pydantic request / response schemas for the API.
"""

from __future__ import annotations
from datetime import date, datetime
from pydantic import BaseModel, Field


# ── Stock Schemas ──────────────────────────────────────────────

class StockPriceOut(BaseModel):
    ticker: str
    asset_type: str = "stock"
    date: date
    open: float
    high: float
    low: float
    close: float
    adj_close: float | None = None
    volume: int | None = None

    model_config = {"from_attributes": True}


class StockSummaryOut(BaseModel):
    ticker: str
    asset_type: str = "stock"
    name: str | None = None
    current_price: float | None = None
    change_pct: float | None = None
    prediction: float | None = None
    prediction_date: date | None = None


# ── Feature Schemas ────────────────────────────────────────────

class StockFeatureOut(BaseModel):
    ticker: str
    asset_type: str = "stock"
    date: date
    sma_20: float | None
    sma_50: float | None
    ema_12: float | None
    ema_26: float | None
    rsi_14: float | None
    macd: float | None
    macd_signal: float | None
    bollinger_upper: float | None
    bollinger_lower: float | None

    model_config = {"from_attributes": True}


# ── Risk Schemas ───────────────────────────────────────────────

class RiskMetricsOut(BaseModel):
    ticker: str
    var_95: float | None = Field(None, description="Value at Risk at 95% confidence")
    var_99: float | None = Field(None, description="Value at Risk at 99% confidence")
    sharpe_ratio: float | None = None
    sortino_ratio: float | None = None
    max_drawdown: float | None = None
    beta: float | None = None
    monte_carlo_median: float | None = None
    monte_carlo_5th: float | None = None
    monte_carlo_95th: float | None = None


# ── Sentiment Schemas ──────────────────────────────────────────

class SentimentOut(BaseModel):
    headline: str
    source: str | None = None
    sentiment_label: str
    sentiment_score: float
    published_at: datetime | None = None

    model_config = {"from_attributes": True}


class SentimentSummaryOut(BaseModel):
    ticker: str
    avg_score: float
    positive_pct: float
    negative_pct: float
    neutral_pct: float
    total_articles: int
    articles: list[SentimentOut] = []


# ── Copilot Schemas ────────────────────────────────────────────

class CopilotQueryIn(BaseModel):
    query: str = Field(..., min_length=3, max_length=1000)
    ticker: str | None = None


class CopilotResponseOut(BaseModel):
    answer: str
    sources: list[str] = []
    confidence: float | None = None


# ── Alert Schemas ──────────────────────────────────────────────

class AlertCreateIn(BaseModel):
    ticker: str
    alert_type: str = Field(..., pattern="^(price|risk|sentiment)$")
    condition: str = Field(..., pattern="^(gt|lt|eq)$")
    threshold: float


class AlertOut(BaseModel):
    id: int
    ticker: str
    alert_type: str
    condition: str
    threshold: float
    is_active: bool
    triggered: bool
    triggered_at: datetime | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


# ── Ingestion Schemas ──────────────────────────────────────────

class IngestionRequest(BaseModel):
    tickers: list[str] | None = None
    period: str = "1y"
    asset_type: str | None = None  # "stock", "crypto", "forex", or None for all


class IngestionResponse(BaseModel):
    message: str
    tickers_processed: list[str]
    rows_inserted: int
