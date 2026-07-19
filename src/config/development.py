"""
Development Configuration
"""

from src.config.settings import Settings


class DevelopmentSettings(Settings):
    """Development specific settings"""
    
    DEBUG: bool = True
    LOG_LEVEL: str = "DEBUG"
    LOG_FORMAT: str = "text"
    
    RATE_LIMIT_PER_MINUTE: int = 1000
    RATE_LIMIT_PER_USER: int = 10000
    
    ENABLE_HUMAN_LOOP: bool = True
    ENABLE_GUARDRAIL: bool = True
    ENABLE_STREAMING: bool = True
    
    LLM_MODEL: str = "gpt-4"
    LLM_TEMPERATURE: float = 0.9
    
    MONGODB_URL: str = "mongodb://localhost:27017"
    REDIS_URL: str = "redis://localhost:6379"
    QDRANT_URL: str = "http://localhost:6333"
    MINIO_ENDPOINT: str = "localhost:9000"
    
    class Config:
        env_file = ".env.dev"


dev_settings = DevelopmentSettings()
