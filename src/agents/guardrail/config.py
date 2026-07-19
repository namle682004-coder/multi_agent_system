from __future__ import annotations
"""Guardrail Agent Configuration"""
from dataclasses import dataclass

@dataclass
class GuardrailConfig:
    """Configuration for Guardrail Agent"""
    model: str = "gpt-4"
    temperature: float = 0.1
    max_tokens: int = 1024
    detect_pii: bool = True
    detect_toxicity: bool = True
    detect_injection: bool = True
    block_threshold: float = 0.7
    
    @classmethod
    def from_dict(cls, data: dict) -> "GuardrailConfig":
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})
