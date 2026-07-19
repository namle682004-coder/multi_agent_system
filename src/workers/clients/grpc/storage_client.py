"""Storage client placeholder for worker services."""

from __future__ import annotations

from .base import GrpcBaseClient


class StorageClient(GrpcBaseClient):
    async def put(self, key: str, value: str) -> bool:
        return True
