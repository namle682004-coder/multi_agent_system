"""Approval Repository"""

from typing import Optional, Dict, Any
from datetime import datetime
import uuid

from src.infrastructure.repositories.base import BaseRepository
from src.infrastructure.database.mongodb import MongoDBDatabase


class ApprovalRepository(BaseRepository):
    COLLECTION = "approvals"
    
    def __init__(self):
        super().__init__(self.COLLECTION)
        self.db = MongoDBDatabase()
    
    async def create(self, data: Dict[str, Any]) -> Dict[str, Any]:
        await self.db.connect()
        doc = {
            "_id": str(uuid.uuid4()),
            **data,
            "created_at": datetime.now(),
            "updated_at": datetime.now(),
        }
        result = await self.db.insert_one(self.COLLECTION, doc)
        doc["_id"] = result
        return doc
    
    async def get(self, doc_id: str) -> Optional[Dict[str, Any]]:
        await self.db.connect()
        return await self.db.find_one(self.COLLECTION, {"_id": doc_id})
    
    async def update(self, doc_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
        await self.db.connect()
        data["updated_at"] = datetime.now()
        await self.db.update_one(self.COLLECTION, {"_id": doc_id}, {"": data})
        return await self.get(doc_id)
    
    async def delete(self, doc_id: str) -> bool:
        await self.db.connect()
        return await self.db.delete_one(self.COLLECTION, {"_id": doc_id})
    
    async def list(self, filters: Dict[str, Any], limit: int, offset: int) -> tuple:
        await self.db.connect()
        results = await self.db.find_many(self.COLLECTION, filters, limit, offset, sort=[("created_at", -1)])
        total = await self.db.count(self.COLLECTION, filters)
        return results, total
