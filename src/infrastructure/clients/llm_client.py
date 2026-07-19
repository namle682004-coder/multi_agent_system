"""LLM Client"""
import openai
from typing import List, Dict, Any, Optional
from src.config.settings import settings
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


class LLMClient:
    """LLM client for OpenAI/Anthropic"""
    
    def __init__(self):
        openai.api_key = settings.OPENAI_API_KEY
        self.model = settings.LLM_MODEL
        self.temperature = settings.LLM_TEMPERATURE
        self.max_tokens = settings.LLM_MAX_TOKENS
        logger.info(f"LLMClient initialized with model: {self.model}")
    
    async def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> str:
        """Send chat completion request"""
        try:
            response = await openai.ChatCompletion.acreate(
                model=self.model,
                messages=messages,
                temperature=temperature or self.temperature,
                max_tokens=max_tokens or self.max_tokens,
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"LLM chat failed: {e}")
            raise
    
    async def chat_with_tools(
        self,
        messages: List[Dict[str, str]],
        tools: List[Dict[str, Any]],
        tool_choice: Optional[str] = "auto",
    ) -> Dict[str, Any]:
        """Send chat completion with tools"""
        try:
            response = await openai.ChatCompletion.acreate(
                model=self.model,
                messages=messages,
                tools=tools,
                tool_choice=tool_choice,
            )
            return response
        except Exception as e:
            logger.error(f"LLM chat with tools failed: {e}")
            raise
