from __future__ import annotations
"""Writer Agent Configuration"""
from dataclasses import dataclass

@dataclass
class WriterConfig:
    model: str = "gpt-4"
    temperature: float = 0.7
    max_tokens: int = 4096
    style: str = "formal"
    tone: str = "professional"
    word_count: int = 500
    max_retries: int = 3
    
    @classmethod
    def from_dict(cls, data: dict) -> "WriterConfig":
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})
