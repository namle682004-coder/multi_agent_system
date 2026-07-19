"""CORS Middleware - Cross-Origin Resource Sharing"""

from fastapi.middleware.cors import CORSMiddleware as FastAPICORSMiddleware
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


def setup_cors(app, origins=None):
    """Setup CORS for FastAPI app"""
    if origins is None:
        origins = ["*"]
    
    app.add_middleware(
        FastAPICORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    logger.info(f"CORS configured with origins: {origins}")
    return app
