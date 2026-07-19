"""Pydantic v2 schemas for standardised HTTP response envelopes."""
from __future__ import annotations

from typing import Any, Generic, Optional, TypeVar

from pydantic import BaseModel, ConfigDict, Field

T = TypeVar("T")


class SuccessResponse(BaseModel):
    """Envelope for successful API responses."""

    model_config = ConfigDict(populate_by_name=True)

    success: bool = Field(default=True, description="Always True for this response type")
    message: str = Field(..., description="Human-readable success message")
    data: Optional[dict[str, Any]] = Field(default=None, description="Optional response payload")


class ErrorResponse(BaseModel):
    """Envelope for error API responses."""

    model_config = ConfigDict(populate_by_name=True)

    success: bool = Field(default=False, description="Always False for this response type")
    error: str = Field(..., description="Human-readable error message")
    error_code: str = Field(..., description="Machine-readable error code (e.g. 'NOT_FOUND')")
    details: Optional[dict[str, Any]] = Field(
        default=None,
        description="Optional structured details (e.g. validation errors)",
    )


class PaginatedResponse(BaseModel, Generic[T]):
    """Generic paginated list response."""

    model_config = ConfigDict(populate_by_name=True)

    items: list[Any] = Field(..., description="Page of results")
    total: int = Field(..., ge=0, description="Total number of items across all pages")
    page: int = Field(..., ge=1, description="Current page number (1-indexed)")
    size: int = Field(..., ge=1, le=500, description="Number of items per page")

    @property
    def pages(self) -> int:
        """Total number of pages."""
        return max(1, -(-self.total // self.size))  # ceil division

    @property
    def has_next(self) -> bool:
        """True when more pages are available."""
        return self.page < self.pages

    @property
    def has_prev(self) -> bool:
        """True when a previous page exists."""
        return self.page > 1
