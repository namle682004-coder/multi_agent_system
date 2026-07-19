"""Resolve an incoming task to an agent type."""

from __future__ import annotations

from typing import Any, Optional

from ..consumer.schema import TaskMessage


class AgentResolver:
    """Simple resolver that prefers an explicit agent_type but falls back heuristically."""

    async def resolve(self, task: TaskMessage) -> str:
        if task.agent_type:
            return task.agent_type.strip().lower()

        text = f"{task.query} {task.config.get('intent', '')}".strip().lower()
        if any(keyword in text for keyword in ["rag", "document", "context", "knowledge"]):
            return "rag"
        if any(keyword in text for keyword in ["research", "study", "investigate", "find"]):
            return "research"
        if any(keyword in text for keyword in ["code", "python", "debug", "implement"]):
            return "coding"
        return "general"
