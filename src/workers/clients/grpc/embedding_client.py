"""Embedding client placeholder for worker services."""

from __future__ import annotations

from .base import GrpcBaseClient


class EmbeddingClient(GrpcBaseClient):
    async def embed(self, text: str) -> list[float]:
        return [0.0, 0.0, 1.0]
