"""
RAG-based Financial Copilot API routes.
"""

from fastapi import APIRouter
from backend.app.models.schemas import CopilotQueryIn, CopilotResponseOut
from backend.app.services.copilot_service import CopilotService

router = APIRouter()


@router.post("/query", response_model=CopilotResponseOut)
async def query_copilot(body: CopilotQueryIn):
    """Ask the financial copilot a natural-language question."""
    service = CopilotService()
    return await service.answer(body.query, body.ticker)
