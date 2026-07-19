# src/config/__init__.py
"""
Configuration module - Export settings based on environment
"""

import os
from typing import Optional, Union, Type

from .settings import Settings
from .development import DevelopmentSettings
from .staging import StagingSettings
from .production import ProductionSettings

# Instance settings
settings = Settings()
dev_settings = DevelopmentSettings()
staging_settings = StagingSettings()
prod_settings = ProductionSettings()

__all__ = [
    "settings",
    "get_settings",
    "dev_settings",
    "staging_settings",
    "prod_settings",
    "Settings",
    "DevelopmentSettings",
    "StagingSettings",
    "ProductionSettings",
]


def get_settings(env: Optional[str] = None) -> Union[Settings, DevelopmentSettings]:
    """
    Get settings based on environment
    
    Args:
        env: Environment name (development, staging, production)
             Default: reads from ENV environment variable or "development"
    
    Returns:
        Settings instance for the environment
    """
    env = env or os.getenv("ENV", "development")
    
    if env == "production":
        return prod_settings
    elif env == "staging":
        return staging_settings
    else:
        return dev_settings