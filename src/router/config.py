"""Router configuration"""
from dataclasses import dataclass


@dataclass
class RouterConfig:
    """Configuration for router"""
    model: str = "gpt-4"
    temperature: float = 0.1
    max_tokens: int = 256
    confidence_threshold: float = 0.5
    cache_ttl: int = 3600
