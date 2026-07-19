"""
Staging Configuration
"""

from src.config.settings import Settings


class StagingSettings(Settings):
    """Staging specific settings"""
    
    DEBUG: bool = True
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"
    
    RATE_LIMIT_PER_MINUTE: int = 200
    RATE_LIMIT_PER_USER: int = 500
    
    ENABLE_HUMAN_LOOP: bool = True
    ENABLE_GUARDRAIL: bool = True
    ENABLE_STREAMING: bool = True
    
    LLM_MODEL: str = "gpt-3.5-turbo"
    LLM_TEMPERATURE: float = 0.5
    
    class Config:
        env_file = ".env.staging"


staging_settings = StagingSettings()
