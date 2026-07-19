"""Agents module"""
from .base import BaseAgent
from .registry import AgentRegistry

# Các agent
from .rag import RAGAgent
from .research import ResearchAgent
from .writer import WriterAgent
from .editor import EditorAgent
from .evaluator import EvaluatorAgent
from .critic import CriticAgent

__all__ = [
    "BaseAgent",
    "AgentRegistry",
    "RAGAgent",
    "ResearchAgent",
    "WriterAgent",
    "EditorAgent",
    "EvaluatorAgent",
    "CriticAgent",
]
