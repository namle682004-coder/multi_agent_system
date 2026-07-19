"""Dead-letter handling helpers for worker retries."""

from __future__ import annotations

from typing import Any, Dict, List


class DeadLetterHandler:
    def __init__(self) -> None:
        self._events: List[Dict[str, Any]] = []

    def record(self, task_id: str, error: str) -> None:
        self._events.append({"task_id": task_id, "error": error})

    def list_events(self) -> List[Dict[str, Any]]:
        return list(self._events)
