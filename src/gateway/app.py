"""Gateway App - FastAPI application"""

import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from src.gateway.routes.v1 import (
    chat_router,
    health_router,
    metrics_router,
    stream_router,
    auth_router,
)
from src.gateway.middleware import (
    AuthMiddleware,
    LoggingMiddleware,
    TracingMiddleware,
    PrometheusMiddleware,
    metrics_endpoint,
)
from src.gateway.rate_limit import RateLimitMiddleware
from src.gateway.dependencies.container import container
from src.shared.utils.logger import get_logger
from src.config import settings

logger = get_logger(__name__)


# Security scheme cho Swagger
security_scheme = HTTPBearer(
    scheme_name="Bearer",
    description="Enter your JWT token. Format: `Bearer <token>`"
)


def create_app(env: str = None) -> FastAPI:
    env = env or os.getenv("ENV", "development")
    container.init()
    
    app = FastAPI(
        title="Multi-Agent Platform",
        version="1.0.0",
        debug=settings.DEBUG,
        docs_url="/docs" if settings.DEBUG else None,
        redoc_url="/redoc" if settings.DEBUG else None,
        swagger_ui_parameters={
            "persistAuthorization": True,  # Giữ token khi refresh
        }
    )
    
    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Middleware
    app.add_middleware(TracingMiddleware)
    app.add_middleware(LoggingMiddleware)
    app.add_middleware(PrometheusMiddleware)
    app.add_middleware(RateLimitMiddleware)
    app.add_middleware(AuthMiddleware)
    
    # Routes
    app.include_router(auth_router)
    app.include_router(chat_router)
    app.include_router(health_router)
    app.include_router(metrics_router)
    app.include_router(stream_router)
    
    # Metrics endpoint
    app.get("/metrics")(metrics_endpoint)
    
    logger.info(f"Gateway created with env: {env}")
    return app


app = create_app()
