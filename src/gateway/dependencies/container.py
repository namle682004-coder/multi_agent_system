"""DI Container - Dependency Injection"""

from typing import Dict, Any
from src.core.orchestrator import Orchestrator
from src.agents.research.agent import ResearchAgent
from src.agents.writer.agent import WriterAgent
from src.agents.editor.agent import EditorAgent
from src.agents.evaluator.agent import EvaluatorAgent
from src.agents.critic.agent import CriticAgent
from src.services.run.service import RunService
from src.services.cost.service import CostService
from src.services.memory.service import MemoryService
from src.services.intent.service import IntentService
from src.services.guardrail.service import GuardrailService
from src.services.human_loop.service import HumanLoopService
from src.services.chat.service import ChatService
from src.infrastructure.repositories.run_repo import RunRepository
from src.infrastructure.repositories.cost_repo import CostRepository
from src.infrastructure.repositories.memory_repo import MemoryRepository
from src.infrastructure.repositories.chat_repo import ChatRepository
from src.infrastructure.repositories.approval_repo import ApprovalRepository
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


class Container:
    """DI Container"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        self._services = {}
        self._repositories = {}
        self._initialized = False
    
    def init(self) -> None:
        """Initialize all services and register agents"""
        if self._initialized:
            return
        
        logger.info("Initializing DI container...")
        
        # 1. Create Orchestrator
        orchestrator = Orchestrator()
        
        # 2. Register all agents
        logger.info("Registering agents...")
        orchestrator.register_agent("research", ResearchAgent())
        orchestrator.register_agent("writer", WriterAgent())
        orchestrator.register_agent("editor", EditorAgent())
        orchestrator.register_agent("evaluator", EvaluatorAgent())
        orchestrator.register_agent("critic", CriticAgent())
        logger.info(f"Registered {len(orchestrator.list_agents())} agents: {orchestrator.list_agents()}")
        
        # 3. Repositories
        self._repositories["run"] = RunRepository()
        self._repositories["cost"] = CostRepository()
        self._repositories["memory"] = MemoryRepository()
        self._repositories["chat"] = ChatRepository()
        self._repositories["approval"] = ApprovalRepository()
        
        # 4. Services
        run_service = RunService(self._repositories["run"])
        cost_service = CostService(self._repositories["cost"])
        memory_service = MemoryService(self._repositories["memory"])
        intent_service = IntentService()
        guardrail_service = GuardrailService()
        human_loop_service = HumanLoopService(
            self._repositories["approval"],
            run_service
        )
        
        # 5. Chat Service with orchestrator
        self._services["orchestrator"] = orchestrator
        self._services["chat"] = ChatService(
            orchestrator=orchestrator,
            run_service=run_service,
            cost_service=cost_service,
            memory_service=memory_service,
            intent_service=intent_service,
            guardrail_service=guardrail_service,
            human_loop_service=human_loop_service,
        )
        self._services["run"] = run_service
        self._services["cost"] = cost_service
        self._services["memory"] = memory_service
        self._services["intent"] = intent_service
        self._services["guardrail"] = guardrail_service
        self._services["human_loop"] = human_loop_service
        
        self._initialized = True
        logger.info("DI container initialized with all agents!")
    
    def get(self, name: str) -> Any:
        if not self._initialized:
            self.init()
        return self._services.get(name)


container = Container()


def get_chat_service() -> ChatService:
    return container.get("chat")


def get_orchestrator() -> Orchestrator:
    return container.get("orchestrator")


def get_run_service() -> RunService:
    return container.get("run")


def get_cost_service() -> CostService:
    return container.get("cost")


def get_memory_service() -> MemoryService:
    return container.get("memory")


def get_intent_service() -> IntentService:
    return container.get("intent")


def get_guardrail_service() -> GuardrailService:
    return container.get("guardrail")


def get_human_loop_service() -> HumanLoopService:
    return container.get("human_loop")
