"""
Idempotency - Simple idempotency manager
"""

import hashlib
import json
import time
from typing import Dict, Any, Optional


class IdempotencyManager:
    """Simple idempotency manager"""
    
    def __init__(self):
        self._cache: Dict[str, Dict[str, Any]] = {}
        self._ttl = 86400  # 24 hours
    
    def generate_key(self, data: Dict[str, Any]) -> str:
        """Generate idempotency key"""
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
    
    async def set(self, key: str, response: Dict[str, Any]) -> None:
        """Cache response"""
        self._cache[key] = {
            "response": response,
            "timestamp": time.time()
        }
