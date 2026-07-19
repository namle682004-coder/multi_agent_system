"""MongoDB Database Connection"""

from typing import Optional, Dict, Any, List
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from src.config.settings import settings
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


class MongoDBDatabase:
    """MongoDB database connection manager"""
    
    _instance = None
    _client: Optional[AsyncIOMotorClient] = None
    _db: Optional[AsyncIOMotorDatabase] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    async def connect(self) -> None:
        if self._client is not None:
            return
        try:
            self._client = AsyncIOMotorClient(settings.MONGODB_URL)
            self._db = self._client[settings.MONGODB_DB]
            await self._client.admin.command('ping')
            logger.info(f"MongoDB connected: {settings.MONGODB_DB}")
        except Exception as e:
            logger.error(f"MongoDB connection failed: {e}")
            raise
    
    async def disconnect(self) -> None:
        if self._client:
            self._client.close()
            self._client = None
            self._db = None
            logger.info("MongoDB disconnected")
    
    @property
    def db(self) -> AsyncIOMotorDatabase:
        if self._db is None:
            raise RuntimeError("Database not connected. Call connect() first.")
        return self._db
    
    async def insert_one(self, collection: str, document: Dict[str, Any]) -> str:
        if self._db is None:
            await self.connect()
        result = await self._db[collection].insert_one(document)
        return str(result.inserted_id)
    
    async def insert_many(self, collection: str, documents: List[Dict[str, Any]]) -> List[str]:
        if self._db is None:
            await self.connect()
        result = await self._db[collection].insert_many(documents)
        return [str(id) for id in result.inserted_ids]
    
    async def find_one(self, collection: str, filter: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        if self._db is None:
            await self.connect()
        doc = await self._db[collection].find_one(filter)
        if doc:
            doc["_id"] = str(doc["_id"])
        return doc
    
    async def find_many(
        self,
        collection: str,
        filter: Dict[str, Any],
        limit: int = 20,
        skip: int = 0,
        sort: Optional[List[tuple]] = None,
    ) -> List[Dict[str, Any]]:
        if self._db is None:
            await self.connect()
        cursor = self._db[collection].find(filter)
        if sort:
            cursor = cursor.sort(sort)
        cursor = cursor.skip(skip).limit(limit)
        docs = await cursor.to_list(length=limit)
        for doc in docs:
            doc["_id"] = str(doc["_id"])
        return docs
    
    async def update_one(
        self,
        collection: str,
        filter: Dict[str, Any],
        update: Dict[str, Any],
        upsert: bool = False,
    ) -> bool:
        if self._db is None:
            await self.connect()
        result = await self._db[collection].update_one(filter, update, upsert=upsert)
        return result.modified_count > 0 or result.upserted_id is not None
    
    async def update_many(
        self,
        collection: str,
        filter: Dict[str, Any],
        update: Dict[str, Any],
    ) -> int:
        if self._db is None:
            await self.connect()
        result = await self._db[collection].update_many(filter, update)
        return result.modified_count
    
    async def delete_one(self, collection: str, filter: Dict[str, Any]) -> bool:
        if self._db is None:
            await self.connect()
        result = await self._db[collection].delete_one(filter)
        return result.deleted_count > 0
    
    async def delete_many(self, collection: str, filter: Dict[str, Any]) -> int:
        if self._db is None:
            await self.connect()
        result = await self._db[collection].delete_many(filter)
        return result.deleted_count
    
    async def count(self, collection: str, filter: Dict[str, Any]) -> int:
        if self._db is None:
            await self.connect()
        return await self._db[collection].count_documents(filter)
    
    async def aggregate(self, collection: str, pipeline: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        if self._db is None:
            await self.connect()
        cursor = self._db[collection].aggregate(pipeline)
        docs = await cursor.to_list(length=None)
        for doc in docs:
            if "_id" in doc:
                doc["_id"] = str(doc["_id"])
        return docs
