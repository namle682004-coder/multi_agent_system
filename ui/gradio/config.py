"""UI Configuration"""

import os

class UIConfig:
    """UI configuration"""
    
    API_URL: str = os.getenv("API_URL", "http://localhost:8000/api/v1")
    API_KEY: str = os.getenv("API_KEY", "dev-api-key-123")
    
    UI_HOST: str = os.getenv("UI_HOST", "0.0.0.0")
    UI_PORT: int = int(os.getenv("UI_PORT", "7860"))
    UI_TITLE: str = os.getenv("UI_TITLE", "Multi-Agent Platform")
    UI_SHARE: bool = os.getenv("UI_SHARE", "false").lower() == "true"
    
    THEME: str = os.getenv("UI_THEME", "soft")
    ENABLE_STREAMING: bool = os.getenv("ENABLE_STREAMING", "true").lower() == "true"
    ENABLE_HUMAN_LOOP: bool = os.getenv("ENABLE_HUMAN_LOOP", "false").lower() == "true"

config = UIConfig()
