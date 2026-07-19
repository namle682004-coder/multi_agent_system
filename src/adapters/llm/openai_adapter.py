"""
OpenAI Adapter - OpenAI API integration
"""

import openai
from typing import List, Dict, Any, Optional
from src.core.interfaces.adapters.llm import ILLMProvider
from src.shared.utils.logger import get_logger
from src.shared.utils.retry import retry

logger = get_logger(__name__)


class OpenAIAdapter(ILLMProvider):
    """OpenAI API adapter"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        openai.api_key = config.get("api_key")
        self.model = config.get("model", "gpt-4")
        self.temperature = config.get("temperature", 0.7)
        self.max_tokens = config.get("max_tokens", 4096)
    
    @retry(max_attempts=3, delay=1.0)
    async def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """Send chat completion"""
        try:
            response = await openai.ChatCompletion.acreate(
                model=kwargs.get("model", self.model),
                messages=messages,
                temperature=kwargs.get("temperature", self.temperature),
                max_tokens=kwargs.get("max_tokens", self.max_tokens),
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"OpenAI chat failed: {e}")
            raise
    
    @retry(max_attempts=3, delay=1.0)
    async def chat_with_tools(self, messages: List[Dict[str, str]], tools: List[Dict[str, Any]], **kwargs) -> Dict[str, Any]:
        """Send chat with tools"""
        try:
            response = await openai.ChatCompletion.acreate(
                model=kwargs.get("model", self.model),
                messages=messages,
                tools=tools,
                tool_choice=kwargs.get("tool_choice", "auto"),
            )
            return response
        except Exception as e:
            logger.error(f"OpenAI chat with tools failed: {e}")
            raise
