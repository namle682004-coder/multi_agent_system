"""Small in-memory cache for resolver results."""

from __future__ import annotations

from typing import Any, Dict, Optional


class AgentResolverCache:
    def __init__(self) -> None:
        self._store: Dict[str, Any] = {}

    def get(self, key: str) -> Optional[Any]:
        return self._store.get(key)

    def set(self, key: str, value: Any) -> None:
        self._store[key] = value

    def clear(self) -> None:
        self._store.clear()
