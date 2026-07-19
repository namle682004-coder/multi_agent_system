"""Health check routes"""

from fastapi import APIRouter
from datetime import datetime

router = APIRouter(prefix="/v1", tags=["health"])


@router.get("/health")
async def health():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "multi-agent-platform"
    }
