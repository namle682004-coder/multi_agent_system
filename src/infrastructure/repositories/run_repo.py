"""Run Repository"""

from typing import Optional, Dict, Any
from datetime import datetime
import uuid

from src.infrastructure.repositories.base import BaseRepository
from src.infrastructure.database.mongodb import MongoDBDatabase


class RunRepository(BaseRepository):
    COLLECTION = "runs"
    
    def __init__(self):
        super().__init__(self.COLLECTION)
        self.db = MongoDBDatabase()
    
    async def create(self, data: Dict[str, Any]) -> Dict[str, Any]:
        await self.db.connect()
        run = {
            "_id": data.get("run_id") or str(uuid.uuid4()),
            "user_id": data.get("user_id"),
            "session_id": data.get("session_id"),
            "intent": data.get("intent"),
            "input_message": data.get("input_message"),
            "output": data.get("output"),
            "status": data.get("status", "pending"),
            "priority": data.get("priority", "normal"),
            "tokens_used": data.get("tokens_used", 0),
            "cost": data.get("cost", 0.0),
            "execution_time": data.get("execution_time", 0.0),
            "error": data.get("error"),
            "metadata": data.get("metadata", {}),
            "created_at": data.get("created_at", datetime.now()),
            "updated_at": data.get("updated_at", datetime.now()),
            "completed_at": data.get("completed_at"),
            "deleted_at": None,
        }
        result = await self.db.insert_one(self.COLLECTION, run)
        run["_id"] = result
        return run
    
    async def get(self, run_id: str) -> Optional[Dict[str, Any]]:
        await self.db.connect()
        return await self.db.find_one(self.COLLECTION, {"_id": run_id, "deleted_at": None})
    
    async def update(self, run_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
        await self.db.connect()
        data["updated_at"] = datetime.now()
        await self.db.update_one(self.COLLECTION, {"_id": run_id}, {"$set": data})
        return await self.get(run_id)
    
    async def delete(self, run_id: str) -> bool:
        await self.db.connect()
        return await self.db.delete_one(self.COLLECTION, {"_id": run_id})
    
    async def soft_delete(self, run_id: str) -> bool:
        await self.db.connect()
        return await self.db.update_one(
            self.COLLECTION,
            {"_id": run_id},
            {"$set": {"deleted_at": datetime.now()}}
        )
    
    async def list(self, filters: Dict[str, Any], limit: int, offset: int) -> tuple:
        await self.db.connect()
        query = {"deleted_at": None}
        for key, value in filters.items():
            query[key] = value
        
        sort_field = "-created_at".lstrip("-")
        sort_direction = -1
        
        runs = await self.db.find_many(
            self.COLLECTION,
            query,
            limit=limit,
            skip=offset,
            sort=[(sort_field, sort_direction)]
        )
        
        total = await self.db.count(self.COLLECTION, query)
        return runs, total
