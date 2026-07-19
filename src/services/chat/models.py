"""Chat models"""
from pydantic import BaseModel

class ChatConfig(BaseModel):
    max_tokens: int = 4096
    temperature: float = 0.7
