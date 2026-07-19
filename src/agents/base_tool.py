"""BaseTool — contract every agent tool must satisfy.

Production rules:
1.  Every tool declares its OpenAI-compatible JSON schema via ``get_schema()``.
2.  Resilience decorators (retry / circuit-breaker) are applied *inside*
    the concrete ``execute()`` method so the ReAct loop never sees infra details.
3.  Tools are stateless; any configuration is injected via constructor.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel, ConfigDict


class BaseTool(ABC, BaseModel):
    """Abstract base for all agent tools."""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    name: str
    description: str

    @abstractmethod
    def get_schema(self) -> dict[str, Any]:
        """Return ``parameters`` dict in OpenAI function-calling format."""

    @abstractmethod
    async def execute(self, **kwargs: Any) -> str:
        """Run the tool and return a plain-text result string."""

    # Convenience ----------------------------------------------------------
    def to_openai_tool(self) -> dict[str, Any]:
        """Serialise to the ``tools`` array element expected by the API."""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.get_schema(),
            },
        }
