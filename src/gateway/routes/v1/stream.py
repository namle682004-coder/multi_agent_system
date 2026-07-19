"""Stream routes"""

from fastapi import APIRouter
from fastapi.responses import StreamingResponse
import asyncio
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/v1", tags=["stream"])


@router.get("/stream/{run_id}")
async def stream(run_id: str):
    """Stream response for a run"""
    
    async def generate():
        yield "data: Starting stream...\n\n"
        await asyncio.sleep(0.5)
        yield f"data: Processing run {run_id}...\n\n"
        await asyncio.sleep(0.5)
        yield "data: Stream completed\n\n"
    
    return StreamingResponse(generate(), media_type="text/event-stream")
