from __future__ import annotations
"""Presenter - Format response for output"""
from typing import Dict, Any

class Presenter:
    """Format response for different output formats"""
    
    def format(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Format data for output"""
        return data
    
    @staticmethod
    def to_json(data: Dict[str, Any]) -> Dict[str, Any]:
        """Format as JSON"""
        return data
    
    @staticmethod
    def to_sse(data: Dict[str, Any]) -> str:
        """Format as SSE event"""
        import json
        return f"data: {json.dumps(data)}\n\n"
