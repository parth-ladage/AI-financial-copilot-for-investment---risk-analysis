"""
Application configuration using pydantic-settings.
Reads from environment variables / .env file.
"""

from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    # ── Database ───────────────────────────────────────────────
    DATABASE_URL: str = "mysql+aiomysql://root:root@localhost:3306/financial_copilot"

    # ── API Keys ───────────────────────────────────────────────
    ALPHA_VANTAGE_API_KEY: str = ""

    # ── Application ────────────────────────────────────────────
    APP_ENV: str = "development"
    APP_SECRET_KEY: str = "change-me-in-production"

    # ── Model Paths ────────────────────────────────────────────
    MODEL_DIR: str = str(Path(__file__).resolve().parent.parent.parent / "ml_models" / "saved_models")

    # ── Tracked Tickers ────────────────────────────────────────
    DEFAULT_TICKERS: list[str] = [
        "AAPL", "GOOGL", "MSFT", "AMZN", "TSLA",
        "META", "NVDA", "JPM", "V", "JNJ",
    ]

    # ── Crypto ─────────────────────────────────────────────────
    DEFAULT_CRYPTO: list[str] = [
        "BTC-USD", "ETH-USD", "BNB-USD", "SOL-USD", "XRP-USD", "ADA-USD",
    ]

    # ── Forex ──────────────────────────────────────────────────
    DEFAULT_FOREX: list[str] = [
        "EURUSD=X", "GBPUSD=X", "USDJPY=X", "AUDUSD=X", "USDCAD=X", "USDCHF=X", "XAUUSD=X",
    ]

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "extra": "ignore"}


settings = Settings()
