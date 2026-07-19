from __future__ import annotations
"""Chunker Tool"""
from typing import Dict, Any, List
from src.agents.base_tool import BaseTool
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)

class ChunkerTool(BaseTool):
    def get_name(self) -> str:
        return "chunker"
    
    def get_description(self) -> str:
        return "Chunk text into smaller pieces"
    
    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        content = params.get("content", "")
        chunk_size = params.get("chunk_size", 1000)
        overlap = params.get("overlap", 200)
        
        words = content.split()
        chunks = []
        for i in range(0, len(words), chunk_size - overlap):
            chunk = " ".join(words[i:i + chunk_size])
            if chunk:
                chunks.append(chunk)
        
        return {"chunks": chunks if chunks else [content], "count": len(chunks)}
