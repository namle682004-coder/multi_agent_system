"""
Gateway Configuration
"""

from dataclasses import dataclass
from typing import List, Optional


@dataclass
class GatewayConfig:
    """Gateway service configuration"""
    
    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = False
    
    # CORS
    cors_origins: List[str] = None
    
    # Rate limits
    rate_limit_per_minute: int = 60
    rate_limit_per_user: int = 100
    
    # Timeouts
    request_timeout: int = 300
    stream_timeout: int = 600
    
    # Security
    secret_key: str = "dev-secret-key-change-me"
    api_key_header: str = "X-API-Key"
    
    def __post_init__(self):
        if self.cors_origins is None:
            self.cors_origins = ["*"]


# Singleton
gateway_config = GatewayConfig()
