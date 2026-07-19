import pytest

from src.workers.consumer.agent_consumer import AgentConsumer
from src.workers.consumer.schema import TaskMessage
from src.workers.executors.base import BaseExecutor
from src.workers.executors.registry import ExecutorRegistry
from src.workers.router.queue_manager import QueueManager


class FailingExecutor(BaseExecutor):
    async def execute(self, task_id: str, query: str, user_id: str = "system", config=None, history=None):
        raise RuntimeError("executor failure")


class DummyMessage:
    def __init__(self):
        self.acked = False
        self.nacked = False
        self.requeue = None

    async def ack(self):
        self.acked = True

    async def nack(self, requeue: bool = False):
        self.nacked = True
        self.requeue = requeue


@pytest.mark.asyncio
async def test_agent_consumer_retries_to_dead_letter(monkeypatch):
    executor = FailingExecutor()
    ExecutorRegistry._registry.clear()
    ExecutorRegistry.register("rag", executor)

    published = []

    async def fake_publish_to_dead_letter(payload):
        published.append(payload)

    monkeypatch.setattr(QueueManager, "publish_to_dead_letter", fake_publish_to_dead_letter)

    consumer = AgentConsumer(
        rabbitmq_url="amqp://guest:guest@localhost/",
        queue_name="rag_queue",
        agent_type="rag",
        max_retries=1,
        timeout_seconds=1,
    )

    # Avoid actual RabbitMQ publishing and result queue
    monkeypatch.setattr(consumer, "_publish_result", lambda task_id, result: None)

    async def fake_parse_message(message):
        return TaskMessage(
            task_id="task-1",
            query="Trigger failure",
            user_id="tester",
            agent_type="rag",
            submitted_at=None,
        )

    monkeypatch.setattr(consumer, "_parse_message", fake_parse_message)

    message = DummyMessage()
    await consumer._handle_message(message)

    assert message.acked is True
    assert not message.nacked
    assert len(published) == 1
    assert published[0]["task_id"] == "task-1"
    assert published[0]["status"] == "dead_letter"
    assert "executor failure" in published[0]["previous_failure"]
