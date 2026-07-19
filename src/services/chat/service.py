"""Chat Service - Xử lý chat"""
from typing import Dict, Any, Optional
from src.core.interfaces.services.chat import IChatService
from src.core.interfaces.services.run import IRunService
from src.core.interfaces.services.cost import ICostService
from src.core.interfaces.services.memory import IMemoryService
from src.core.interfaces.services.intent import IIntentService
from src.core.interfaces.services.guardrail import IGuardrailService
from src.core.interfaces.services.human_loop import IHumanLoopService
from src.infrastructure.repositories.chat_repo import ChatRepository
from src.core.orchestrator import Orchestrator
from src.schemas.chat import ChatRequest, ChatResponse
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


class ChatService(IChatService):
    def __init__(
        self,
        orchestrator: Orchestrator,
        run_service: IRunService,
        cost_service: ICostService,
        memory_service: IMemoryService,
        intent_service: IIntentService,
        guardrail_service: IGuardrailService,
        human_loop_service: IHumanLoopService,
    ):
        self.orchestrator = orchestrator
        self.run_service = run_service
        self.cost_service = cost_service
        self.memory_service = memory_service
        self.intent_service = intent_service
        self.guardrail_service = guardrail_service
        self.human_loop_service = human_loop_service
    
    async def process(self, request: ChatRequest) -> ChatResponse:
        # 1. Guardrail check
        guardrail_result = await self.guardrail_service.check(request.message)
        if not guardrail_result.get("safe", True):
            return ChatResponse(
                message="Request blocked by guardrail",
                status="blocked"
            )
        
        # 2. Intent classification
        intent = await self.intent_service.classify(request.message)
        
        # 3. Create run
        run = await self.run_service.create({
            "user_id": request.user_id,
            "intent": intent.get("intent"),
            "input": request.message
        })
        
        # 4. Check budget
        has_budget = await self.cost_service.check_budget(request.user_id, 0.01)
        if not has_budget:
            return ChatResponse(
                message="Insufficient budget",
                status="failed"
            )
        
        # 5. Execute orchestrator
        result = await self.orchestrator.run({
            "message": request.message,
            "user_id": request.user_id,
            "intent": intent
        })
        
        # 6. Store in memory
        await self.memory_service.store(
            f"chat:{request.user_id}",
            {"message": request.message, "response": result}
        )
        
        # 7. Track cost
        await self.cost_service.track_cost(
            request.user_id,
            {"input": 100, "output": 50},
            "gpt-4"
        )
        
        return ChatResponse(
            message=result.get("output", ""),
            status="completed"
        )
    
    async def get_history(self, session_id: str, limit: int) -> list:
        return await self.memory_service.search(f"chat:{session_id}", limit)
    
    async def clear_history(self, session_id: str) -> bool:
        return await self.memory_service.delete(f"chat:{session_id}")
