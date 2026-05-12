"""
FastAPI application entry point.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.database import init_db
from backend.app.api import stocks, crypto, forex, risk, sentiment, copilot, alerts


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup / shutdown lifecycle hooks."""
    # ── Startup ────────────────────────────────────────────────
    await init_db()
    yield
    # ── Shutdown ───────────────────────────────────────────────


app = FastAPI(
    title="AI Financial Copilot",
    description="Investment insights & risk analysis powered by AI",
    version="1.0.0",
    lifespan=lifespan,
)

# ── CORS ───────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ────────────────────────────────────────────────────
app.include_router(stocks.router, prefix="/api/stocks", tags=["Stocks"])
app.include_router(crypto.router, prefix="/api/crypto", tags=["Crypto"])
app.include_router(forex.router, prefix="/api/forex", tags=["Forex"])
app.include_router(risk.router, prefix="/api/risk", tags=["Risk"])
app.include_router(sentiment.router, prefix="/api/sentiment", tags=["Sentiment"])
app.include_router(copilot.router, prefix="/api/copilot", tags=["Copilot"])
app.include_router(alerts.router, prefix="/api/alerts", tags=["Alerts"])


@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "healthy", "service": "AI Financial Copilot"}
