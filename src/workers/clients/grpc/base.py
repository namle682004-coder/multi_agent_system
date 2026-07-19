"""Base gRPC client wrapper for worker services."""

from __future__ import annotations


class GrpcBaseClient:
    def __init__(self, endpoint: str = "localhost:50051") -> None:
        self.endpoint = endpoint

    def ping(self) -> bool:
        return bool(self.endpoint)
