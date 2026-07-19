"""
Tracing Middleware - Propagate trace_id
"""

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
import uuid
from src.shared.utils.logger import get_logger
from src.observability.tracing import set_trace_id, get_trace_id

logger = get_logger(__name__)


class TracingMiddleware(BaseHTTPMiddleware):
    """Add trace_id to every request"""
    
    async def dispatch(self, request: Request, call_next):
        # Get or generate trace_id
        trace_id = request.headers.get("X-Trace-Id", str(uuid.uuid4())[:8])
        
        # Set in context
        set_trace_id(trace_id)
        
        # Add to response headers
        response = await call_next(request)
        response.headers["X-Trace-Id"] = trace_id
        
        logger.debug(f"Request traced: {trace_id}")
        return response
