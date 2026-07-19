from __future__ import annotations
"""Utility functions for orchestrator"""

import time
import json
from typing import Dict, Any, Optional, List
from uuid import UUID
from datetime import datetime


def calculate_cost(tokens: int, model: str = "claude-3-5-sonnet-20241022") -> float:
    """Calculate cost based on tokens"""
    rates = {
        "claude-3-5-sonnet-20241022": 0.000003,  # $3 per 1M tokens
        "gpt-4o": 0.000005,  # $5 per 1M tokens
        "text-embedding-3-large": 0.00000013,  # $0.13 per 1M tokens
    }
    rate = rates.get(model, 0.000003)
    return tokens * rate


def estimate_tokens(text: str) -> int:
    """Rough token estimation (4 chars ~ 1 token)"""
    return len(text) // 4


def format_duration(seconds: float) -> str:
    """Format duration in human readable format"""
    if seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        minutes = seconds / 60
        return f"{minutes:.1f}m"
    else:
        hours = seconds / 3600
        return f"{hours:.1f}h"


def safe_json_loads(data: str) -> Dict:
    """Safe JSON loading"""
    try:
        return json.loads(data)
    except:
        return {}


def uuid_to_str(uuid_obj: Optional[UUID]) -> str:
    """Convert UUID to string"""
    return str(uuid_obj) if uuid_obj else ""


def get_timestamp() -> str:
    """Get current timestamp as string"""
    return datetime.utcnow().isoformat()


def merge_dicts(dict1: Dict, dict2: Dict) -> Dict:
    """Deep merge two dictionaries"""
    result = dict1.copy()
    for key, value in dict2.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = merge_dicts(result[key], value)
        else:
            result[key] = value
    return result


def truncate_text(text: str, max_length: int = 1000) -> str:
    """Truncate text to max length"""
    if len(text) <= max_length:
        return text
    return text[:max_length] + "..."