"""Cost Repository"""

from typing import Optional, Dict, Any
from datetime import datetime
import uuid

from src.infrastructure.repositories.base import BaseRepository
from src.infrastructure.database.mongodb import MongoDBDatabase
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


class CostRepository(BaseRepository):
    """Cost repository implementation"""
    
    COLLECTION = "costs"
    
    def __init__(self):
        super().__init__(self.COLLECTION)
        self.db = MongoDBDatabase()
    
    async def create(self, data: Dict[str, Any]) -> Dict[str, Any]:
        await self.db.connect()
        cost = {
            "_id": data.get("cost_id") or str(uuid.uuid4()),
            "run_id": data.get("run_id"),
            "user_id": data.get("user_id"),
            "model": data.get("model"),
            "input_tokens": data.get("input_tokens", 0),
            "output_tokens": data.get("output_tokens", 0),
            "total_tokens": data.get("total_tokens", 0),
            "cost": data.get("cost", 0.0),
            "currency": data.get("currency", "USD"),
            "metadata": data.get("metadata", {}),
            "created_at": data.get("created_at", datetime.now()),
        }
        result = await self.db.insert_one(self.COLLECTION, cost)
        cost["_id"] = result
        return cost
    
    async def get(self, cost_id: str) -> Optional[Dict[str, Any]]:
        await self.db.connect()
        return await self.db.find_one(self.COLLECTION, {"_id": cost_id})
    
    async def update(self, cost_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
        await self.db.connect()
        await self.db.update_one(self.COLLECTION, {"_id": cost_id}, {"$set": data})
        return await self.get(cost_id)
    
    async def delete(self, cost_id: str) -> bool:
        await self.db.connect()
        return await self.db.delete_one(self.COLLECTION, {"_id": cost_id})
    
    async def list(self, filters: Dict[str, Any], limit: int, offset: int) -> tuple:
        await self.db.connect()
        results = await self.db.find_many(self.COLLECTION, filters, limit, offset, sort=[("created_at", -1)])
        total = await self.db.count(self.COLLECTION, filters)
        return results, total
