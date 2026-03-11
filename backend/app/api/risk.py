"""
Risk analysis API routes.
"""

from fastapi import APIRouter, Query
from backend.app.models.schemas import RiskMetricsOut
from backend.app.services.risk_service import RiskService

router = APIRouter()


@router.get("/{ticker}", response_model=RiskMetricsOut)
async def get_risk_metrics(
    ticker: str,
    period: str = Query("1y", description="Historical period for risk calc"),
    simulations: int = Query(10000, ge=100, le=100000),
):
    """Compute risk metrics for a single ticker."""
    service = RiskService()
    return await service.compute_risk(ticker.upper(), period, simulations)
