"""API v1 routes"""

from .chat import router as chat_router
from .health import router as health_router
from .metrics import router as metrics_router
from .stream import router as stream_router
from .auth import router as auth_router

__all__ = [
    "chat_router",
    "health_router",
    "metrics_router",
    "stream_router",
    "auth_router",
]
