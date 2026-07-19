#!/bin/bash
# scripts/fix_config.sh

echo "================================================================"
echo "🔧 FIXING CONFIG - REMOVE EXTRA FILES"
echo "================================================================"

# 1. Xóa file thừa (gateway.py và router.py)
rm -f src/config/gateway.py
rm -f src/config/router.py

echo "  ✅ Removed gateway.py and router.py (should be in gateway/config.py and router/config.py)"

# 2. Fix imports trong config files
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
EOF

cat > src/config/staging.py << 'EOF'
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
EOF

cat > src/config/production.py << 'EOF'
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
EOF

# 3. Fix __init__.py
cat > src/config/__init__.py << 'EOF'
"""
Configuration module
"""

from src.config.settings import settings


def get_settings(env: str = None):
    """Get settings based on environment"""
    import os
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


__all__ = ["settings", "get_settings"]
EOF

echo ""
echo "================================================================"
echo "✅ Config fixed!"
echo "================================================================"
echo ""
echo "📋 Files removed:"
echo "  ❌ src/config/gateway.py"
echo "  ❌ src/config/router.py"
echo ""
echo "📋 Files fixed:"
echo "  ✅ src/config/development.py"
echo "  ✅ src/config/staging.py"
echo "  ✅ src/config/production.py"
echo "  ✅ src/config/__init__.py"
echo ""
echo "📋 Run: python scripts/validate_config_production.py"
echo "================================================================"