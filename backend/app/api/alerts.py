"""
Alert management API routes.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from backend.app.database import get_db
from backend.app.models.alert import Alert
from backend.app.models.schemas import AlertCreateIn, AlertOut
from backend.app.services.alert_service import AlertService

router = APIRouter(redirect_slashes=False)


@router.get("/", response_model=list[AlertOut])
async def list_alerts(db: AsyncSession = Depends(get_db)):
    """List all configured alerts."""
    result = await db.execute(select(Alert).order_by(Alert.created_at.desc()))
    return result.scalars().all()


@router.post("/", response_model=AlertOut, status_code=201)
async def create_alert(body: AlertCreateIn, db: AsyncSession = Depends(get_db)):
    """Create a new alert rule."""
    alert = Alert(**body.model_dump())
    db.add(alert)
    await db.flush()
    await db.refresh(alert)
    return alert


@router.delete("/{alert_id}", status_code=204)
async def delete_alert(alert_id: int, db: AsyncSession = Depends(get_db)):
    """Delete an alert by ID."""
    result = await db.execute(select(Alert).where(Alert.id == alert_id))
    alert = result.scalar_one_or_none()
    if not alert:
        raise HTTPException(404, "Alert not found")
    await db.delete(alert)


@router.get("/check")
async def check_alerts(db: AsyncSession = Depends(get_db)):
    """Evaluate all active alerts against current data."""
    service = AlertService(db)
    triggered = await service.evaluate_all()
    return {"triggered": len(triggered), "alerts": triggered}
