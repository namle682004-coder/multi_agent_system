"""
Episodic Store - Store and retrieve episodic memories
"""

from typing import Dict, Any, List, Optional
from src.core.types.task import Task
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


class EpisodicStore:
    """Store and retrieve episodic memories"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self._store: Dict[str, List[Dict]] = {}
    
    async def save(self, memory: Dict[str, Any]) -> str:
        """Save an episodic memory"""
        memory_id = f"ep_{len(self._store)}"
        if memory_id not in self._store:
            self._store[memory_id] = []
        self._store[memory_id].append(memory)
        return memory_id
    
    async def get(self, memory_id: str) -> Optional[Dict[str, Any]]:
        """Get an episodic memory"""
        return self._store.get(memory_id, [{}])[0] if self._store.get(memory_id) else None
    
    async def search(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search episodic memories"""
        results = []
        for memories in self._store.values():
            for mem in memories:
                if query.lower() in str(mem).lower():
                    results.append(mem)
        return results[:limit]
    
    async def delete(self, memory_id: str) -> bool:
        """Delete an episodic memory"""
        if memory_id in self._store:
            del self._store[memory_id]
            return True
        return False
