"""WebCrawlTool — fetches and extracts text from a single URL.

Same resilience strategy as WebSearchTool (retry + circuit breaker).
"""
from __future__ import annotations

from typing import Any

import httpx
from loguru import logger

from src.agents.shared.base_tool import BaseTool
from src.shared.utils.retry import async_retry
from src.shared.utils.circuit_breaker import circuit_breaker


class WebCrawlTool(BaseTool):
    """Fetch the readable text content of a specific webpage."""

    name: str = "web_crawl"
    description: str = "Fetch and read the full text of a URL."

    timeout: float = 20.0

    def get_schema(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "The absolute URL of the page to crawl.",
                },
            },
            "required": ["url"],
        }

    @async_retry(max_attempts=2, delay=2.0, exceptions=(httpx.HTTPError, httpx.TimeoutException))
    @circuit_breaker(name="web_crawl", failure_threshold=3, recovery_timeout=45)
    async def execute(self, **kwargs: Any) -> str:
        url = kwargs.get("url", "")
        if not url:
            return "Error: 'url' parameter is required."

        logger.info(f"WebCrawlTool: crawling {url}")

        # ----- Production implementation -----
        # async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=True) as client:
        #     resp = await client.get(url)
        #     resp.raise_for_status()
        #     # Use BeautifulSoup / readability-lxml to extract article text
        #     from readability import Document
        #     doc = Document(resp.text)
        #     return doc.summary()[:4000]
        #
        # ----- Stub -----
        return (
            f"[Crawled content from {url}]\n"
            "A production multi-agent system requires strict separation between "
            "the Gateway API layer (which handles auth + rate-limiting and returns "
            "immediately) and background Worker nodes (which execute the DAG plan). "
            "This ensures that network partitions or slow LLM calls never block "
            "the HTTP thread serving user requests."
        )
