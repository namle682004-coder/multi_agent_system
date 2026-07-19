#!/bin/bash
# scripts/create_config.sh

echo "================================================================"
echo "🔧 CREATING CONFIG - PRODUCTION STANDARD"
echo "================================================================"

# 1. settings.py
cat > src/config/settings.py << 'EOF'
"""
Application Settings - Pydantic Settings
Load từ environment variables
"""

from typing import Optional, List, Dict, Any
from pydantic_settings import BaseSettings
from pydantic import Field, validator


class Settings(BaseSettings):
    """Application settings"""
    
    # ============ APP ============
    APP_NAME: str = Field(default="Multi-Agent Platform", env="APP_NAME")
    APP_VERSION: str = Field(default="1.0.0", env="APP_VERSION")
    ENV: str = Field(default="development", env="ENV")
    DEBUG: bool = Field(default=True, env="DEBUG")
    
    # ============ API ============
    API_HOST: str = Field(default="0.0.0.0", env="API_HOST")
    API_PORT: int = Field(default=8000, env="API_PORT")
    API_PREFIX: str = Field(default="/api/v1", env="API_PREFIX")
    CORS_ORIGINS: List[str] = Field(default=["*"], env="CORS_ORIGINS")
    
    # ============ SECURITY ============
    SECRET_KEY: str = Field(default="dev-secret-key-change-me", env="SECRET_KEY")
    API_KEY_HEADER: str = Field(default="X-API-Key", env="API_KEY_HEADER")
    JWT_ALGORITHM: str = Field(default="HS256", env="JWT_ALGORITHM")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30, env="ACCESS_TOKEN_EXPIRE_MINUTES")
    
    # ============ DATABASE (MongoDB) ============
    MONGODB_URL: str = Field(
        default="mongodb://localhost:27017",
        env="MONGODB_URL"
    )
    MONGODB_DB: str = Field(default="agent_db", env="MONGODB_DB")
    MONGODB_MAX_POOL_SIZE: int = Field(default=10, env="MONGODB_MAX_POOL_SIZE")
    MONGODB_MIN_POOL_SIZE: int = Field(default=1, env="MONGODB_MIN_POOL_SIZE")
    
    # ============ REDIS ============
    REDIS_URL: str = Field(default="redis://localhost:6379", env="REDIS_URL")
    REDIS_DB: int = Field(default=0, env="REDIS_DB")
    REDIS_MAX_CONNECTIONS: int = Field(default=10, env="REDIS_MAX_CONNECTIONS")
    
    # ============ QDRANT (Vector DB) ============
    QDRANT_URL: str = Field(default="http://localhost:6333", env="QDRANT_URL")
    QDRANT_API_KEY: Optional[str] = Field(default=None, env="QDRANT_API_KEY")
    QDRANT_COLLECTION: str = Field(default="documents", env="QDRANT_COLLECTION")
    EMBEDDING_DIMENSION: int = Field(default=384, env="EMBEDDING_DIMENSION")
    
    # ============ MINIO (File Storage) ============
    MINIO_ENDPOINT: str = Field(default="localhost:9000", env="MINIO_ENDPOINT")
    MINIO_ACCESS_KEY: str = Field(default="minioadmin", env="MINIO_ACCESS_KEY")
    MINIO_SECRET_KEY: str = Field(default="minioadmin", env="MINIO_SECRET_KEY")
    MINIO_BUCKET: str = Field(default="documents", env="MINIO_BUCKET")
    MINIO_SECURE: bool = Field(default=False, env="MINIO_SECURE")
    
    # ============ LLM ============
    OPENAI_API_KEY: Optional[str] = Field(default=None, env="OPENAI_API_KEY")
    ANTHROPIC_API_KEY: Optional[str] = Field(default=None, env="ANTHROPIC_API_KEY")
    LLM_PROVIDER: str = Field(default="openai", env="LLM_PROVIDER")
    LLM_MODEL: str = Field(default="gpt-4", env="LLM_MODEL")
    LLM_TEMPERATURE: float = Field(default=0.7, env="LLM_TEMPERATURE")
    LLM_MAX_TOKENS: int = Field(default=4096, env="LLM_MAX_TOKENS")
    
    # ============ AGENT ============
    AGENT_MAX_STEPS: int = Field(default=10, env="AGENT_MAX_STEPS")
    AGENT_TIMEOUT: int = Field(default=300, env="AGENT_TIMEOUT")
    AGENT_MAX_RETRIES: int = Field(default=3, env="AGENT_MAX_RETRIES")
    
    # ============ RATE LIMIT ============
    RATE_LIMIT_PER_MINUTE: int = Field(default=60, env="RATE_LIMIT_PER_MINUTE")
    RATE_LIMIT_PER_USER: int = Field(default=100, env="RATE_LIMIT_PER_USER")
    
    # ============ HUMAN LOOP ============
    HUMAN_LOOP_TIMEOUT: int = Field(default=300, env="HUMAN_LOOP_TIMEOUT")
    HUMAN_LOOP_AUTO_APPROVE: bool = Field(default=False, env="HUMAN_LOOP_AUTO_APPROVE")
    
    # ============ IDEMPOTENCY ============
    IDEMPOTENCY_TTL: int = Field(default=86400, env="IDEMPOTENCY_TTL")  # 24 hours
    
    # ============ LOGGING ============
    LOG_LEVEL: str = Field(default="INFO", env="LOG_LEVEL")
    LOG_FORMAT: str = Field(default="json", env="LOG_FORMAT")
    LOG_FILE: Optional[str] = Field(default="logs/app.log", env="LOG_FILE")
    
    # ============ FEATURES ============
    ENABLE_STREAMING: bool = Field(default=True, env="ENABLE_STREAMING")
    ENABLE_METRICS: bool = Field(default=True, env="ENABLE_METRICS")
    ENABLE_TRACING: bool = Field(default=True, env="ENABLE_TRACING")
    ENABLE_GUARDRAIL: bool = Field(default=True, env="ENABLE_GUARDRAIL")
    ENABLE_HUMAN_LOOP: bool = Field(default=False, env="ENABLE_HUMAN_LOOP")
    
    # ============ VALIDATION ============
    @validator("ENV")
    def validate_env(cls, v):
        allowed = ["development", "staging", "production", "testing"]
        if v not in allowed:
            raise ValueError(f"ENV must be one of: {allowed}")
        return v
    
    @validator("LLM_PROVIDER")
    def validate_llm_provider(cls, v):
        allowed = ["openai", "anthropic", "ollama", "local"]
        if v not in allowed:
            raise ValueError(f"LLM_PROVIDER must be one of: {allowed}")
        return v
    
    @validator("LOG_LEVEL")
    def validate_log_level(cls, v):
        allowed = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if v.upper() not in allowed:
            raise ValueError(f"LOG_LEVEL must be one of: {allowed}")
        return v.upper()
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True
        extra = "ignore"


# Singleton instance
settings = Settings()
EOF

# 2. development.py
cat > src/config/development.py << 'EOF'
"""
Development Configuration
"""

from src.config.settings import Settings


class DevelopmentSettings(Settings):
    """Development specific settings"""
    
    DEBUG: bool = True
    LOG_LEVEL: str = "DEBUG"
    LOG_FORMAT: str = "text"
    
    # Rate limit relaxed for dev
    RATE_LIMIT_PER_MINUTE: int = 1000
    RATE_LIMIT_PER_USER: int = 10000
    
    # Enable all features
    ENABLE_HUMAN_LOOP: bool = True
    ENABLE_GUARDRAIL: bool = True
    ENABLE_STREAMING: bool = True
    
    # Use local models
    LLM_MODEL: str = "gpt-4"
    LLM_TEMPERATURE: float = 0.9
    
    # Database
    MONGODB_URL: str = "mongodb://localhost:27017"
    REDIS_URL: str = "redis://localhost:6379"
    QDRANT_URL: str = "http://localhost:6333"
    MINIO_ENDPOINT: str = "localhost:9000"
    
    class Config:
        env_file = ".env.dev"


# Singleton
dev_settings = DevelopmentSettings()
EOF

# 3. staging.py
cat > src/config/staging.py << 'EOF'
"""
Staging Configuration - Production-like but with debug
"""

from src.config.settings import Settings


class StagingSettings(Settings):
    """Staging specific settings"""
    
    DEBUG: bool = True
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"
    
    # Staging rate limits
    RATE_LIMIT_PER_MINUTE: int = 200
    RATE_LIMIT_PER_USER: int = 500
    
    # Features
    ENABLE_HUMAN_LOOP: bool = True
    ENABLE_GUARDRAIL: bool = True
    ENABLE_STREAMING: bool = True
    
    # Use cheaper model for staging
    LLM_MODEL: str = "gpt-3.5-turbo"
    LLM_TEMPERATURE: float = 0.5
    
    class Config:
        env_file = ".env.staging"


# Singleton
staging_settings = StagingSettings()
EOF

# 4. production.py
cat > src/config/production.py << 'EOF'
"""
Production Configuration - Optimized for performance and security
"""

from src.config.settings import Settings


class ProductionSettings(Settings):
    """Production specific settings"""
    
    DEBUG: bool = False
    LOG_LEVEL: str = "WARNING"
    LOG_FORMAT: str = "json"
    
    # Strict rate limits
    RATE_LIMIT_PER_MINUTE: int = 50
    RATE_LIMIT_PER_USER: int = 100
    
    # Features
    ENABLE_HUMAN_LOOP: bool = False
    ENABLE_GUARDRAIL: bool = True
    ENABLE_STREAMING: bool = True
    
    # Production security
    CORS_ORIGINS: list = [
        "https://example.com",
        "https://api.example.com",
    ]
    
    # Best model
    LLM_MODEL: str = "gpt-4"
    LLM_TEMPERATURE: float = 0.3
    
    class Config:
        env_file = ".env.production"


# Singleton
prod_settings = ProductionSettings()
EOF

# 5. __init__.py
cat > src/config/__init__.py << 'EOF'
"""
Configuration module - Export settings based on environment
"""

import os
from src.config.settings import settings

# Export base settings
__all__ = ["settings", "get_settings"]

def get_settings(env: str = None) -> object:
    """
    Get settings based on environment
    
    Args:
        env: Environment name (development, staging, production)
        
    Returns:
        Settings instance for the environment
    """
    env = env or os.getenv("ENV", "development")
    
    if env == "production":
        from src.config.production import prod_settings
        return prod_settings
    elif env == "staging":
        from src.config.staging import staging_settings
        return staging_settings
    else:
        from src.config.development import dev_settings
        return dev_settings
EOF

echo ""
echo "================================================================"
echo "✅ Config created successfully!"
echo "================================================================"
echo ""
echo "📋 Files created:"
echo "  ✅ src/config/__init__.py"
echo "  ✅ src/config/settings.py"
echo "  ✅ src/config/development.py"
echo "  ✅ src/config/staging.py"
echo "  ✅ src/config/production.py"
echo ""
echo "📋 Add to requirements.txt:"
echo "  pydantic-settings>=2.0.0"
echo ""
echo "📋 Create .env file:"
echo "  ENV=development"
echo "  OPENAI_API_KEY=your_key"
echo "  MONGODB_URL=mongodb://localhost:27017"
echo "================================================================"