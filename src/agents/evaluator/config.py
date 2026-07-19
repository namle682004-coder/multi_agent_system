from __future__ import annotations
"""Evaluator Agent Configuration"""
from dataclasses import dataclass

@dataclass
class EvaluatorConfig:
    model: str = "gpt-4"
    temperature: float = 0.1
    max_tokens: int = 2048
    relevance_weight: float = 0.4
    coherence_weight: float = 0.3
    accuracy_weight: float = 0.3
    
    @classmethod
    def from_dict(cls, data: dict) -> "EvaluatorConfig":
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})
