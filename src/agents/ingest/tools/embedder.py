from __future__ import annotations
"""Embedder Tool"""
from typing import Dict, Any, List
from src.agents.base_tool import BaseTool
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)

class EmbedderTool(BaseTool):
    def get_name(self) -> str:
        return "embedder"
    
    def get_description(self) -> str:
        return "Generate embeddings for text chunks"
    
    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        chunks = params.get("chunks", [])
        dimension = params.get("dimension", 384)
        logger.info(f"Generating embeddings for {len(chunks)} chunks")
        return {"embeddings": [[0.0] * dimension for _ in chunks], "count": len(chunks)}
