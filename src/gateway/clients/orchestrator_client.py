from __future__ import annotations
"""
Orchestrator client — gateway gọi sang orchestrator qua HTTP (hoặc gRPC
nếu sau này đổi). Đây là client layer DUY NHẤT route handler nên dùng để
liên lạc với orchestrator — không tự ý httpx.get trực tiếp trong route.

Convention: timeout ngắn cho operation đồng bộ (submit task), nhưng
streaming (SSE/WebSocket) không áp timeout tổng — xem websocket/.
"""

import os
from typing import Any, AsyncIterator

import httpx

from src.services.core.logging import get_logger

logger = get_logger(__name__)

ORCHESTRATOR_BASE_URL = os.environ.get("ORCHESTRATOR_BASE_URL", "http://orchestrator:8001")
DEFAULT_TIMEOUT_SECONDS = float(os.environ.get("ORCHESTRATOR_TIMEOUT", "30"))


class OrchestratorError(Exception):
    """Raise khi orchestrator trả lỗi hoặc không reachable — route handler
    bắt exception này và convert thành HTTPException phù hợp."""

    def __init__(self, message: str, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code


class OrchestratorClient:
    def __init__(
        self,
        base_url: str = ORCHESTRATOR_BASE_URL,
        timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout_seconds
        self._client: httpx.AsyncClient | None = None

    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None:
            self._client = httpx.AsyncClient(base_url=self._base_url, timeout=self._timeout)
        return self._client

    async def close(self) -> None:
        if self._client is not None:
            await self._client.aclose()
            self._client = None

    async def submit_task(
        self,
        agent_type: str,
        payload: dict[str, Any],
        user_id: str,
        org_id: str | None = None,
        request_id: str | None = None,
    ) -> dict[str, Any]:
        """
        Submit 1 task tới orchestrator, trả về run metadata (run_id, status)
        ngay lập tức — orchestrator xử lý async, client poll/stream sau.
        """
        client = await self._get_client()

        body = {
            "agent_type": agent_type,
            "payload": payload,
            "user_id": user_id,
            "org_id": org_id,
        }
        headers = {"X-Request-ID": request_id} if request_id else {}

        try:
            response = await client.post("/internal/v1/tasks", json=body, headers=headers)
        except httpx.RequestError as e:
            logger.error("orchestrator unreachable: %s", e)
            raise OrchestratorError("Orchestrator service unavailable") from e

        if response.status_code >= 400:
            logger.error("orchestrator returned %d: %s", response.status_code, response.text)
            raise OrchestratorError(
                f"Orchestrator error: {response.text}", status_code=response.status_code
            )

        return response.json()

    async def get_run_status(self, run_id: str) -> dict[str, Any]:
        client = await self._get_client()

        try:
            response = await client.get(f"/internal/v1/runs/{run_id}")
        except httpx.RequestError as e:
            raise OrchestratorError("Orchestrator service unavailable") from e

        if response.status_code == 404:
            raise OrchestratorError("Run not found", status_code=404)
        if response.status_code >= 400:
            raise OrchestratorError(f"Orchestrator error: {response.text}", status_code=response.status_code)

        return response.json()

    async def stream_run_events(self, run_id: str) -> AsyncIterator[dict[str, Any]]:
        """
        Stream step-by-step events từ orchestrator qua SSE — dùng bởi
        websocket/sse_stream.py để forward tiếp xuống client của gateway.
        """
        client = await self._get_client()

        async with client.stream("GET", f"/internal/v1/runs/{run_id}/stream") as response:
            if response.status_code >= 400:
                raise OrchestratorError(
                    f"Cannot stream run {run_id}: {response.status_code}",
                    status_code=response.status_code,
                )

            async for line in response.aiter_lines():
                if not line or not line.startswith("data:"):
                    continue
                import json
                yield json.loads(line[len("data:"):].strip())

    async def cancel_run(self, run_id: str) -> None:
        client = await self._get_client()
        try:
            response = await client.post(f"/internal/v1/runs/{run_id}/cancel")
        except httpx.RequestError as e:
            raise OrchestratorError("Orchestrator service unavailable") from e

        if response.status_code >= 400:
            raise OrchestratorError(f"Cannot cancel run: {response.text}", status_code=response.status_code)


_default_client: OrchestratorClient | None = None


def get_orchestrator_client() -> OrchestratorClient:
    global _default_client
    if _default_client is None:
        _default_client = OrchestratorClient()
    return _default_client