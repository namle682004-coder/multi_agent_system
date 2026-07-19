"""Metrics routes"""

from fastapi import APIRouter

router = APIRouter(prefix="/v1", tags=["metrics"])


@router.get("/metrics")
async def metrics():
    """Metrics endpoint"""
    return {
        "requests_total": 0,
        "requests_per_second": 0,
        "active_connections": 0,
    }
