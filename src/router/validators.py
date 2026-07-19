"""Router input validators."""
from __future__ import annotations

from typing import Any

from src.core.exceptions import AgentException


class ValidationError(AgentException):
    def __init__(self, message: str, details: dict[str, Any] | None = None) -> None:
        super().__init__(message=message, code="VALIDATION_ERROR", details=details)


def validate_query_length(query: str, max_len: int = 10000) -> None:
    if not query or not query.strip():
        raise ValidationError("Query cannot be empty")
    if len(query) > max_len:
        raise ValidationError(f"Query too long. Max length is {max_len} chars", {"length": len(query)})


def validate_agent_type(agent_type: str | None, allowed_types: list[str]) -> None:
    if agent_type and agent_type not in allowed_types:
        raise ValidationError(
            f"Invalid agent_type '{agent_type}'",
            {"allowed_types": allowed_types},
        )
