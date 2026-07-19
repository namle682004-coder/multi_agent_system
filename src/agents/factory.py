from __future__ import annotations
"""Agent Factory - Tạo agents theo yêu cầu"""
from typing import Dict, Any, Optional
from src.agents.base import BaseAgent
from src.agents.registry import AgentRegistry
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)

class AgentFactory:
    """Factory để tạo và quản lý agents"""
    
    def __init__(self):
        self.registry = AgentRegistry()
    
    def create_agent(self, agent_type: str, config: Optional[Dict[str, Any]] = None) -> BaseAgent:
        """Tạo agent theo loại"""
        # Import các agent
        if agent_type == "rag":
            from src.agents.rag.agent import RAGAgent
            return RAGAgent(config)
        elif agent_type == "research":
            from src.agents.research.agent import ResearchAgent
            return ResearchAgent(config)
        elif agent_type == "writer":
            from src.agents.writer.agent import WriterAgent
            return WriterAgent(config)
        elif agent_type == "editor":
            from src.agents.editor.agent import EditorAgent
            return EditorAgent(config)
        elif agent_type == "evaluator":
            from src.agents.evaluator.agent import EvaluatorAgent
            return EvaluatorAgent(config)
        elif agent_type == "critic":
            from src.agents.critic.agent import CriticAgent
            return CriticAgent(config)
        elif agent_type == "guardrail":
            from src.agents.guardrail.agent import GuardrailAgent
            return GuardrailAgent(config)
        else:
            raise ValueError(f"Unknown agent type: {agent_type}")
    
    def register_all_agents(self, configs: Optional[Dict[str, Dict]] = None) -> None:
        """Đăng ký tất cả agents"""
        agents = [
            ("rag", configs.get("rag", {}) if configs else {}),
            ("research", configs.get("research", {}) if configs else {}),
            ("writer", configs.get("writer", {}) if configs else {}),
            ("editor", configs.get("editor", {}) if configs else {}),
            ("evaluator", configs.get("evaluator", {}) if configs else {}),
            ("critic", configs.get("critic", {}) if configs else {}),
            ("guardrail", configs.get("guardrail", {}) if configs else {}),
        ]
        
        for agent_type, config in agents:
            try:
                agent = self.create_agent(agent_type, config)
                self.registry.register(agent)
            except Exception as e:
                logger.error(f"Failed to register {agent_type}: {e}")
        
        logger.info(f"Registered {len(self.registry.list())} agents: {self.registry.list()}")