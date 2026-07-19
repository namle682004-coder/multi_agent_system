from __future__ import annotations
"""RAG Agent Configuration"""
from dataclasses import dataclass
from typing import Optional

@dataclass
class RAGConfig:
    """Configuration for RAG Agent"""
    
    # LLM Config
    model: str = "gpt-4"
    temperature: float = 0.3
    max_tokens: int = 2048
    
    # Retrieval Config
    top_k: int = 5
    similarity_threshold: float = 0.7
    rerank_enabled: bool = True
    rerank_top_k: int = 3
    
    # Vector DB Config
    collection_name: str = "documents"
    
    @classmethod
    def from_dict(cls, data: dict) -> "RAGConfig":
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})
