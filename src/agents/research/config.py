from __future__ import annotations
"""Research Agent Configuration"""
from dataclasses import dataclass

@dataclass
class ResearchConfig:
    """Configuration for Research Agent"""
    model: str = "gpt-4"
    temperature: float = 0.3
    max_tokens: int = 4096
    max_search_results: int = 10
    max_crawl_depth: int = 1
    search_timeout: int = 30
    crawl_timeout: int = 15
    
    @classmethod
    def from_dict(cls, data: dict) -> "ResearchConfig":
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})
