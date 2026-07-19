import asyncio

import pytest

from src.workers.consumer.schema import TaskMessage
from src.workers.executors.registry import ExecutorRegistry
from src.workers.resolver.agent_resolver import AgentResolver
from src.workers.router.agent_router import AgentRouter


@pytest.mark.asyncio
async def test_workers_pipeline_components_load_and_route():
    ExecutorRegistry.load_defaults()

    assert ExecutorRegistry.get("rag") is not None
    assert ExecutorRegistry.get("research") is not None

    resolver = AgentResolver()
    task = TaskMessage(
        user_id="demo",
        query="Tìm tài liệu về RAG",
        agent_type="rag",
    )

    resolved = await resolver.resolve(task)
    assert resolved == "rag"

    router = AgentRouter()
    route_result = await router.route(
        task_id=task.task_id,
        agent_type="rag",
        task_data=task.to_dict(),
        dry_run=True,
    )
    assert route_result["status"] == "queued"
    assert route_result["queue"] == "rag_queue"
