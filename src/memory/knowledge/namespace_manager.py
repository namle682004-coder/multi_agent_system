"""
Namespace Manager - Manage knowledge namespaces
"""

from typing import Dict, Any, Optional
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


class NamespaceManager:
    """Manage namespaces for knowledge storage"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self._namespaces: Dict[str, Dict] = {}
        logger.info("NamespaceManager initialized")
    
    async def create(self, name: str, metadata: Optional[Dict[str, Any]] = None) -> str:
        """Create a new namespace"""
        if name in self._namespaces:
            return name
        self._namespaces[name] = {"metadata": metadata or {}, "created_at": "now"}
        return name
    
    async def get(self, name: str) -> Optional[Dict[str, Any]]:
        """Get namespace by name"""
        return self._namespaces.get(name)
    
    async def delete(self, name: str) -> bool:
        """Delete a namespace"""
        if name in self._namespaces:
            del self._namespaces[name]
            return True
        return False
    
    async def list(self) -> list:
        """List all namespaces"""
        return list(self._namespaces.keys())
