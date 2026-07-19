"""Contextvars-based request context."""
from __future__ import annotations

import contextvars
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class RequestContext:
    """Context holding request-scoped variables."""
    trace_id: str
    user_id: str
    run_id: str = ""
    org_id: str = "default"


_request_context: contextvars.ContextVar[Optional[RequestContext]] = contextvars.ContextVar(
    "_request_context", default=None
)


def current_context() -> Optional[RequestContext]:
    """Get current request context."""
    return _request_context.get()


def set_context(ctx: RequestContext) -> contextvars.Token:
    """Set request context and return token for resetting."""
    return _request_context.set(ctx)


def reset_context(token: contextvars.Token) -> None:
    """Reset context using token."""
    _request_context.reset(token)
