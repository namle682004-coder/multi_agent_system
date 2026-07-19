"""Search client placeholder for worker services."""

from __future__ import annotations

from .base import GrpcBaseClient


class SearchClient(GrpcBaseClient):
    async def search(self, query: str) -> list[dict]:
        return [{"query": query, "score": 0.0}]
