"""
Stream Service - Streaming response
"""

from typing import AsyncIterator, Dict, Any
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


class StreamService:
    """Streaming service"""
    
    async def stream(self, data: Dict[str, Any]) -> AsyncIterator[Dict[str, Any]]:
        """Stream response"""
        yield {"type": "start", "data": "Processing..."}
        yield {"type": "progress", "data": "Working..."}
        yield {"type": "done", "data": "Completed"}
