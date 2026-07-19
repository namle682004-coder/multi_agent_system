"""WebSearchTool — queries the internet via an external search API.

Resilience layers applied directly inside ``execute()``:
-  ``@async_retry``      — retries transient HTTP failures 3 times
                           with exponential back-off (1 s → 2 s → 4 s).
-  ``@circuit_breaker``  — after 5 consecutive failures the circuit opens
                           for 30 s, failing fast instead of wasting resources.
"""
from __future__ import annotations

from typing import Any

import httpx
from loguru import logger

from src.agents.shared.base_tool import BaseTool
from src.shared.utils.retry import async_retry
from src.shared.utils.circuit_breaker import circuit_breaker


class WebSearchTool(BaseTool):
    """Search the web for a query and return summarised results."""

    name: str = "web_search"
    description: str = "Search the internet for up-to-date information on a topic."

    # Config (injected at construction or left as default)
    results_limit: int = 5
    timeout: float = 15.0

    # ------------------------------------------------------------------
    # OpenAI function-calling schema
    # ------------------------------------------------------------------
    def get_schema(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The search query to look up.",
                },
            },
            "required": ["query"],
        }

    # ------------------------------------------------------------------
    # Execution with built-in resilience
    # ------------------------------------------------------------------
    @async_retry(max_attempts=3, delay=1.0, backoff=2.0, exceptions=(httpx.HTTPError, httpx.TimeoutException))
    @circuit_breaker(name="web_search", failure_threshold=5, recovery_timeout=30)
    async def execute(self, **kwargs: Any) -> str:
        query = kwargs.get("query", "")
        if not query:
            return "Error: 'query' parameter is required."

        logger.info(f"WebSearchTool: searching for '{query}'")

        # ----- Production implementation -----
        # Replace the stub below with a real HTTP call, e.g.:
        #
        # async with httpx.AsyncClient(timeout=self.timeout) as client:
        #     resp = await client.get(
        #         "https://api.tavily.com/search",
        #         params={"query": query, "max_results": self.results_limit},
        #         headers={"Authorization": f"Bearer {os.environ['TAVILY_API_KEY']}"},
        #     )
        #     resp.raise_for_status()
        #     data = resp.json()
        #     ...format results...
        #
        # ----- Stub (deterministic for testing) -----
        return (
            f"Search results for '{query}':\n"
            "1. Multi-Agent AI Systems in Production — https://example.com/multi-agent\n"
            "   DAG-based orchestration is the standard for stable agent workflows.\n"
            "2. Saga Pattern for Distributed Workflows — https://example.com/saga\n"
            "   Compensate steps allow rollback of side-effects on node failure.\n"
            "3. Circuit Breaker in Microservices — https://example.com/circuit-breaker\n"
            "   Open the circuit after N failures to protect downstream services.\n"
        )
