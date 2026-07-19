from __future__ import annotations
"""Editor Agent Configuration"""
from dataclasses import dataclass
from typing import Optional

@dataclass
class EditorConfig:
    """Cấu hình cho Editor Agent"""
    model: str = "gpt-4"
    temperature: float = 0.3
    max_tokens: int = 4096
    style: str = "formal"  # formal, casual, academic
    check_grammar: bool = True
    improve_style: bool = True
    fix_structure: bool = True
    
    @classmethod
    def from_dict(cls, data: dict) -> "EditorConfig":
        return cls(**data)
