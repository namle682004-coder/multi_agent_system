"""Gateway routes"""

from .v1 import chat_router, health_router, metrics_router, stream_router

__all__ = [
    "chat_router",
    "health_router",
    "metrics_router",
    "stream_router",
]
