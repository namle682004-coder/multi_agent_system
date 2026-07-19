import pytest
from fastapi.testclient import TestClient

from src.workers.health_api import app
from src.workers.consumer.health import ConsumerHealth, register_consumer


@pytest.fixture(autouse=True)
def clean_registry():
    from src.workers.consumer.health import ConsumerHealthRegistry
    ConsumerHealthRegistry._registry.clear()
    yield
    ConsumerHealthRegistry._registry.clear()


def test_worker_health_endpoints():
    health = ConsumerHealth("test-dispatcher")
    health.is_running = True
    health.record_received()
    health.record_processed(success=True)
    register_consumer("test-dispatcher", health)

    client = TestClient(app)
    response = client.get("/workers/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

    detail_response = client.get("/workers/health/details")
    assert detail_response.status_code == 200
    assert "test-dispatcher" in detail_response.json()
    assert detail_response.json()["test-dispatcher"]["status"] == "healthy"
