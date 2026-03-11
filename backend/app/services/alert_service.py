"""
Alert evaluation service.
"""

from __future__ import annotations

import logging
from datetime import datetime

import yfinance as yf
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.alert import Alert
from backend.app.models.schemas import AlertOut

logger = logging.getLogger(__name__)


class AlertService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def evaluate_all(self) -> list[AlertOut]:
        """Evaluate all active alerts against current market data."""
        result = await self.db.execute(
            select(Alert).where(Alert.is_active == True, Alert.triggered == False)
        )
        alerts = result.scalars().all()
        triggered: list[AlertOut] = []

        for alert in alerts:
            try:
                current_value = self._get_current_value(alert)
                if current_value is None:
                    continue

                fired = False
                if alert.condition == "gt" and current_value > alert.threshold:
                    fired = True
                elif alert.condition == "lt" and current_value < alert.threshold:
                    fired = True
                elif alert.condition == "eq" and abs(current_value - alert.threshold) < 0.01:
                    fired = True

                if fired:
                    alert.triggered = True
                    alert.triggered_at = datetime.utcnow()
                    triggered.append(AlertOut.model_validate(alert))
                    logger.info(
                        f"Alert {alert.id} triggered: {alert.ticker} "
                        f"{alert.alert_type} {alert.condition} {alert.threshold}"
                    )

            except Exception as e:
                logger.error(f"Error evaluating alert {alert.id}: {e}")

        await self.db.flush()
        return triggered

    def _get_current_value(self, alert: Alert) -> float | None:
        """Get the current value for comparison based on alert type."""
        if alert.alert_type == "price":
            info = yf.Ticker(alert.ticker).info
            return info.get("currentPrice") or info.get("regularMarketPrice")
        # For risk and sentiment alerts, we'd query respective services
        return None
