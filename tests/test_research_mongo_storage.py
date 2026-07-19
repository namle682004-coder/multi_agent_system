import asyncio

from src.agents.research.services.storage.redis.repository import RedisRepository


class FakeCollection:
    def __init__(self):
        self.documents = {}

    async def find_one(self, filter):
        return self.documents.get(filter.get("key"))

    async def insert_one(self, document):
        self.documents[document["key"]] = document
        return type("Result", (), {"inserted_id": document["key"]})()

    async def replace_one(self, filter, replacement, upsert=True):
        self.documents[filter.get("key")] = replacement
        return type("Result", (), {"modified_count": 1})()


class FakeDb:
    def __init__(self):
        self.collection = FakeCollection()

    def __getitem__(self, name):
        if name != "research_storage":
            raise AssertionError("unexpected collection")
        return self.collection


def test_repository_roundtrip_with_fake_db():
    async def run_test():
        repo = RedisRepository(db_client=FakeDb())
        assert await repo.set("research:123", {"status": "running"})
        value = await repo.get("research:123")
        assert value == {"status": "running"}

    asyncio.run(run_test())
