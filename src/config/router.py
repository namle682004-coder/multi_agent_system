"""
Router Configuration
"""

from dataclasses import dataclass


@dataclass
class RouterConfig:
    """Router configuration"""
    
    # Intent classification
    model: str = "gpt-4"
    temperature: float = 0.1
    max_tokens: int = 256
    
    # Thresholds
    confidence_threshold: float = 0.7
    
    # Cache
    cache_ttl: int = 3600  # 1 hour


# Singleton
router_config = RouterConfig()
