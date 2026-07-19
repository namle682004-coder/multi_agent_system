"""
Tavily Adapter - Tavily Search API integration
"""

from typing import List, Dict, Any, Optional
import httpx
from src.core.interfaces.adapters.search import ISearchProvider
from src.shared.utils.logger import get_logger
from src.shared.utils.retry import retry

logger = get_logger(__name__)


class TavilyAdapter(ISearchProvider):
    """Tavily Search API adapter"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.api_key = config.get("api_key")
        self.base_url = config.get("base_url", "https://api.tavily.com")
    
    @retry(max_attempts=3, delay=1.0)
    async def search(self, query: str, **kwargs) -> List[Dict[str, Any]]:
        """Search for information"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/search",
                    json={
                        "api_key": self.api_key,
                        "query": query,
                        "max_results": kwargs.get("max_results", 5),
                    },
                    timeout=30.0,
                )
                response.raise_for_status()
                data = response.json()
                return data.get("results", [])
        except Exception as e:
            logger.error(f"Tavily search failed: {e}")
            raise

    async def search_with_context(self, query: str, **kwargs) -> Dict[str, Any]:
        """Search and return with context"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/search",
                    json={
                        "api_key": self.api_key,
                        "query": query,
                        "max_results": kwargs.get("max_results", 5),
                        "include_context": kwargs.get("include_context", True),
                    },
                    timeout=30.0,
                )
                response.raise_for_status()
                data = response.json()
                return {
                    "results": data.get("results", []),
                    "context": data.get("context", ""),
                    "query": query,
                }
        except Exception as e:
            logger.error(f"Tavily search with context failed: {e}")
            raise
