"""
Idempotency - Idempotency key management
"""

import hashlib
import json
import time
from typing import Optional, Dict, Any
from collections import defaultdict


class IdempotencyManager:
    """Manage idempotency keys"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self._cache: Dict[str, Dict[str, Any]] = {}
        self._ttl = self.config.get("ttl", 86400)  # 24 hours default
    
    def generate_key(self, data: Dict[str, Any]) -> str:
        """Generate idempotency key from data"""
        content = json.dumps(data, sort_keys=True)
        return hashlib.sha256(content.encode()).hexdigest()[:16]
    
    async def get(self, key: str) -> Optional[Dict[str, Any]]:
        """Get cached response"""
        if key in self._cache:
            entry = self._cache[key]
            if time.time() - entry.get("timestamp", 0) < self._ttl:
                return entry.get("response")
            else:
                del self._cache[key]
        return None
    
    async def set(self, key: str, response: Dict[str, Any], ttl: Optional[int] = None) -> None:
        """Cache response"""
        self._cache[key] = {
            "response": response,
            "timestamp": time.time(),
            "ttl": ttl or self._ttl
        }
    
    async def exists(self, key: str) -> bool:
        """Check if key exists and is not expired"""
        if key in self._cache:
            entry = self._cache[key]
            if time.time() - entry.get("timestamp", 0) < self._ttl:
                return True
            else:
                del self._cache[key]
        return False
    
    async def delete(self, key: str) -> bool:
        """Delete cached response"""
        if key in self._cache:
            del self._cache[key]
            return True
        return False
    
    def clear(self) -> None:
        """Clear all cached responses"""
        self._cache.clear()
