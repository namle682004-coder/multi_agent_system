"""
Production Configuration
"""

from src.config.settings import Settings


class ProductionSettings(Settings):
    """Production specific settings"""
    
    DEBUG: bool = False
    LOG_LEVEL: str = "WARNING"
    LOG_FORMAT: str = "json"
    
    RATE_LIMIT_PER_MINUTE: int = 50
    RATE_LIMIT_PER_USER: int = 100
    
    ENABLE_HUMAN_LOOP: bool = False
    ENABLE_GUARDRAIL: bool = True
    ENABLE_STREAMING: bool = True
    
    CORS_ORIGINS: list = [
        "https://example.com",
        "https://api.example.com",
    ]
    
    LLM_MODEL: str = "gpt-4"
    LLM_TEMPERATURE: float = 0.3
    
    class Config:
        env_file = ".env.production"


prod_settings = ProductionSettings()
