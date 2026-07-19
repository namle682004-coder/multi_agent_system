from __future__ import annotations
"""Critic Agent Configuration"""
from dataclasses import dataclass

@dataclass
class CriticConfig:
    """Cấu hình cho Critic Agent"""
    model: str = "gpt-4"
    temperature: float = 0.3
    max_tokens: int = 2048
    min_score: float = 0.8
    max_revisions: int = 3
    
    @classmethod
    def from_dict(cls, data: dict) -> "CriticConfig":
        return cls(**data)
