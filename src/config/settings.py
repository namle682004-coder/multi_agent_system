"""
Application Settings - Pydantic Settings
"""

from typing import Optional, List
from pydantic_settings import BaseSettings
from pydantic import Field, field_validator


class Settings(BaseSettings):
    """Application settings"""
    
    # === APP ===
    APP_NAME: str = "Multi-Agent Platform"
    APP_VERSION: str = "1.0.0"
    ENV: str = "development"
    DEBUG: bool = True
    
    # === API ===
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_PREFIX: str = "/api/v1"
    CORS_ORIGINS: List[str] = ["*"]
    
    # === SECURITY ===
    SECRET_KEY: str = "dev-secret-key-change-me-in-production"
    API_KEY: str = "dev-api-key-123"
    INTERNAL_API_KEY: str = "internal-key-123"
    API_KEY_HEADER: str = "X-API-Key"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # === DATABASE (MongoDB) ===
    MONGODB_URL: str = "mongodb+srv://namle:1234@namle.52nsi1k.mongodb.net/?appName=namle"
    MONGODB_DB: str = "agent_db"
    MONGODB_MAX_POOL_SIZE: int = 10
    MONGODB_MIN_POOL_SIZE: int = 1
    
    # === REDIS ===
    REDIS_URL: str = "redis://localhost:6379"
    REDIS_DB: int = 0
    REDIS_MAX_CONNECTIONS: int = 10
    
    # === QDRANT ===
    QDRANT_URL: str = "http://localhost:6333"
    QDRANT_API_KEY: Optional[str] = None
    QDRANT_COLLECTION: str = "documents"
    EMBEDDING_DIMENSION: int = 384
    
    # === MINIO ===
    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin"
    MINIO_BUCKET: str = "documents"
    MINIO_SECURE: bool = False
    
    # === LLM ===
    OPENAI_API_KEY: Optional[str] = None
    ANTHROPIC_API_KEY: Optional[str] = None
    LLM_PROVIDER: str = "ollama"
    LLM_MODEL: str = "qwen2.5:3b"
    LLM_TEMPERATURE: float = 0.7
    LLM_MAX_TOKENS: int = 4096

        
    # === OLLAMA ===
    OLLAMA_BASE_URL: str = "http://192.168.0.101:11434"
    
    # === AGENT ===
    AGENT_MAX_STEPS: int = 10
    AGENT_TIMEOUT: int = 300
    AGENT_MAX_RETRIES: int = 3
    
    # === RATE LIMIT ===
    RATE_LIMIT_PER_MINUTE: int = 60
    RATE_LIMIT_PER_USER: int = 100
    
    # === HUMAN LOOP ===
    HUMAN_LOOP_TIMEOUT: int = 300
    HUMAN_LOOP_AUTO_APPROVE: bool = False
    
    # === IDEMPOTENCY ===
    IDEMPOTENCY_TTL: int = 86400
    
    # === LOGGING ===
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"
    LOG_FILE: Optional[str] = "logs/app.log"
    
    # === FEATURES ===
    ENABLE_STREAMING: bool = True
    ENABLE_METRICS: bool = True
    ENABLE_TRACING: bool = True
    ENABLE_GUARDRAIL: bool = True
    ENABLE_HUMAN_LOOP: bool = False
    
    @field_validator("ENV")
    @classmethod
    def validate_env(cls, v: str) -> str:
        allowed = ["development", "staging", "production", "testing"]
        if v not in allowed:
            raise ValueError(f"ENV must be one of: {allowed}")
        return v
    
    @field_validator("LLM_PROVIDER")
    @classmethod
    def validate_llm_provider(cls, v: str) -> str:
        allowed = ["openai", "anthropic", "ollama", "local"]
        if v not in allowed:
            raise ValueError(f"LLM_PROVIDER must be one of: {allowed}")
        return v
    
    @field_validator("LOG_LEVEL")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        allowed = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if v.upper() not in allowed:
            raise ValueError(f"LOG_LEVEL must be one of: {allowed}")
        return v.upper()
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True
        extra = "ignore"


# Singleton
settings = Settings()

