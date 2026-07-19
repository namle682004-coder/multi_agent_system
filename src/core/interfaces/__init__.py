# src/core/interfaces/__init__.py
"""Core interfaces - Tất cả interfaces của hệ thống"""

# === Agent ===
from .agent import IAgent, AgentResult, IAgentRegistry

# === Memory ===
from .memory import IMemoryBackend

# === Message Bus ===
from .message_bus import IMessageBus

# === Workflow ===
from .workflow import IWorkflow, IWorkflowStep

# === Repositories ===
from .repositories import IRunRepository, IBaseRepository

# === Adapters ===
from .adapters import (
    ILLMProvider,
    ISearchProvider,
    IStorageProvider,
    IVectorProvider,
)

# === Services ===
from .services import (
    IChatService,
    IRunService,
    ICostService,
    IMemoryService,
    IIntentService,
    IGuardrailService,
    IHumanLoopService,
    IStreamService,
    ITokenService,
)

__all__ = [
    # Agent
    "IAgent",
    "AgentResult",
    "IAgentRegistry",
    
    # Memory
    "IMemoryBackend",
    
    # Message Bus
    "IMessageBus",
    
    # Workflow
    "IWorkflow",
    "IWorkflowStep",
    
    # Repositories
    "IRunRepository",
    "IBaseRepository",
    
    # Adapters
    "ILLMProvider",
    "ISearchProvider",
    "IStorageProvider",
    "IVectorProvider",
    
    # Services
    "IChatService",
    "IRunService",
    "ICostService",
    "IMemoryService",
    "IIntentService",
    "IGuardrailService",
    "IHumanLoopService",
    "IStreamService",
    "ITokenService",
]