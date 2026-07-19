from pydantic_settings import BaseSettings
from typing import Optional

class BaseGatewayConfig(BaseSettings):
    """Base config for all environments"""
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    debug: bool = False
    log_level: str = "INFO"
    rate_limit_per_minute: int = 60
    
    llm_model: str = "gpt-4"
    llm_temperature: float = 0.7
    
    db_url: Optional[str] = None
    redis_url: Optional[str] = None
    qdrant_url: Optional[str] = None
    
    enable_streaming: bool = True
    enable_human_loop: bool = False
    
    class Config:
        env_file = ".env"
        env_prefix = "GATEWAY_"
