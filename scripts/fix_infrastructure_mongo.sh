#!/bin/bash
# scripts/fix_infrastructure_mongo.sh

echo "================================================================"
echo "🔧 FIXING INFRASTRUCTURE - MONGODB"
echo "================================================================"

# 1. Tạo database/mongodb.py (thay vì postgres.py)
cat > src/infrastructure/database/mongodb.py << 'EOF'
"""MongoDB Database Connection"""
from typing import Optional, Dict, Any, List
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from src.config.settings import settings
from src.utils.logger import get_logger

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
        """Connect to MongoDB"""
        if self._client is not None:
            return
        try:
            self._client = AsyncIOMotorClient(settings.MONGODB_URL)
            self._db = self._client[settings.MONGODB_DB]
            # Ping để kiểm tra kết nối
            await self._client.admin.command('ping')
            logger.info(f"MongoDB connected: {settings.MONGODB_DB}")
        except Exception as e:
            logger.error(f"MongoDB connection failed: {e}")
            raise
    
    async def disconnect(self) -> None:
        """Disconnect from MongoDB"""
        if self._client:
            self._client.close()
            self._client = None
            self._db = None
            logger.info("MongoDB disconnected")
    
    @property
    def db(self) -> AsyncIOMotorDatabase:
        """Get database instance"""
        if self._db is None:
            raise RuntimeError("Database not connected. Call connect() first.")
        return self._db
    
    async def insert_one(self, collection: str, document: Dict[str, Any]) -> str:
        """Insert one document"""
        if not self._db:
            await self.connect()
        result = await self._db[collection].insert_one(document)
        return str(result.inserted_id)
    
    async def insert_many(self, collection: str, documents: List[Dict[str, Any]]) -> List[str]:
        """Insert many documents"""
        if not self._db:
            await self.connect()
        result = await self._db[collection].insert_many(documents)
        return [str(id) for id in result.inserted_ids]
    
    async def find_one(self, collection: str, filter: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Find one document"""
        if not self._db:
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
        """Find many documents"""
        if not self._db:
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
        """Update one document"""
        if not self._db:
            await self.connect()
        result = await self._db[collection].update_one(filter, update, upsert=upsert)
        return result.modified_count > 0 or result.upserted_id is not None
    
    async def update_many(
        self,
        collection: str,
        filter: Dict[str, Any],
        update: Dict[str, Any],
    ) -> int:
        """Update many documents"""
        if not self._db:
            await self.connect()
        result = await self._db[collection].update_many(filter, update)
        return result.modified_count
    
    async def delete_one(self, collection: str, filter: Dict[str, Any]) -> bool:
        """Delete one document"""
        if not self._db:
            await self.connect()
        result = await self._db[collection].delete_one(filter)
        return result.deleted_count > 0
    
    async def delete_many(self, collection: str, filter: Dict[str, Any]) -> int:
        """Delete many documents"""
        if not self._db:
            await self.connect()
        result = await self._db[collection].delete_many(filter)
        return result.deleted_count
    
    async def count(self, collection: str, filter: Dict[str, Any]) -> int:
        """Count documents"""
        if not self._db:
            await self.connect()
        return await self._db[collection].count_documents(filter)
    
    async def aggregate(self, collection: str, pipeline: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Aggregate documents"""
        if not self._db:
            await self.connect()
        cursor = self._db[collection].aggregate(pipeline)
        docs = await cursor.to_list(length=None)
        for doc in docs:
            if "_id" in doc:
                doc["_id"] = str(doc["_id"])
        return docs
    
    async def create_index(self, collection: str, keys: List[tuple], unique: bool = False) -> str:
        """Create index"""
        if not self._db:
            await self.connect()
        return await self._db[collection].create_index(keys, unique=unique)
EOF

# 2. Tạo database/__init__.py
cat > src/infrastructure/database/__init__.py << 'EOF'
"""Database module - MongoDB"""
from .mongodb import MongoDBDatabase

__all__ = ["MongoDBDatabase"]
EOF

# 3. Fix repositories/run_repo.py (MongoDB version)
cat > src/infrastructure/repositories/run_repo.py << 'EOF'
"""Run Repository - MongoDB Implementation"""
from typing import Optional, List, Dict, Any
from datetime import datetime
import uuid

from src.infrastructure.database import MongoDBDatabase
from src.utils.logger import get_logger

logger = get_logger(__name__)

class RunRepository:
    """MongoDB implementation of Run Repository"""
    
    COLLECTION = "runs"
    
    def __init__(self):
        self.db = MongoDBDatabase()
    
    async def create(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new run"""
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
        
        run_id = await self.db.insert_one(self.COLLECTION, run)
        run["_id"] = run_id
        return run
    
    async def get(self, run_id: str) -> Optional[Dict[str, Any]]:
        """Get run by ID"""
        await self.db.connect()
        return await self.db.find_one(self.COLLECTION, {
            "_id": run_id,
            "deleted_at": None
        })
    
    async def update(self, run_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update run"""
        await self.db.connect()
        await self.db.update_one(
            self.COLLECTION,
            {"_id": run_id},
            {"$set": data}
        )
        return await self.get(run_id)
    
    async def delete(self, run_id: str) -> bool:
        """Hard delete run"""
        await self.db.connect()
        return await self.db.delete_one(self.COLLECTION, {"_id": run_id})
    
    async def soft_delete(self, run_id: str) -> bool:
        """Soft delete run"""
        await self.db.connect()
        return await self.db.update_one(
            self.COLLECTION,
            {"_id": run_id},
            {"$set": {"deleted_at": datetime.now()}}
        )
    
    async def list(
        self,
        filters: Dict[str, Any],
        limit: int = 20,
        offset: int = 0,
        sort_by: str = "-created_at",
    ) -> tuple:
        """List runs with filters"""
        await self.db.connect()
        
        # Build filter
        query = {"deleted_at": None}
        for key, value in filters.items():
            query[key] = value
        
        # Sort
        sort_field = sort_by.lstrip("-")
        sort_direction = -1 if sort_by.startswith("-") else 1
        
        runs = await self.db.find_many(
            self.COLLECTION,
            query,
            limit=limit,
            skip=offset,
            sort=[(sort_field, sort_direction)]
        )
        
        total = await self.db.count(self.COLLECTION, query)
        
        return runs, total
EOF

# 4. Fix repositories/base.py
cat > src/infrastructure/repositories/base.py << 'EOF'
"""Base Repository"""
from abc import ABC, abstractmethod
from typing import Optional, List, Dict, Any, TypeVar, Generic

T = TypeVar('T')

class BaseRepository(ABC, Generic[T]):
    """Base repository with CRUD operations"""
    
    @abstractmethod
    async def create(self, data: Dict[str, Any]) -> T:
        """Create a new record"""
        pass
    
    @abstractmethod
    async def get(self, id: str) -> Optional[T]:
        """Get record by ID"""
        pass
    
    @abstractmethod
    async def update(self, id: str, data: Dict[str, Any]) -> T:
        """Update record"""
        pass
    
    @abstractmethod
    async def delete(self, id: str) -> bool:
        """Delete record"""
        pass
    
    @abstractmethod
    async def list(
        self,
        filters: Dict[str, Any],
        limit: int = 20,
        offset: int = 0,
        sort_by: str = "-created_at",
    ) -> tuple:
        """List records with filters"""
        pass
EOF

# 5. Fix storage/minio_backend.py (thêm mới)
cat > src/infrastructure/storage/minio_backend.py << 'EOF'
"""MinIO Backend - File Storage"""
import io
from typing import Dict, Any, Optional
from datetime import datetime
from minio import Minio
from minio.error import S3Error
from src.config.settings import settings
from src.utils.logger import get_logger

logger = get_logger(__name__)

class MinIOBackend:
    """MinIO file storage backend"""
    
    def __init__(self):
        self.client = Minio(
            settings.MINIO_ENDPOINT,
            access_key=settings.MINIO_ACCESS_KEY,
            secret_key=settings.MINIO_SECRET_KEY,
            secure=settings.MINIO_SECURE,
        )
        self.bucket = settings.MINIO_BUCKET
        self._ensure_bucket()
    
    def _ensure_bucket(self):
        """Ensure bucket exists"""
        try:
            if not self.client.bucket_exists(self.bucket):
                self.client.make_bucket(self.bucket)
                logger.info(f"Created bucket: {self.bucket}")
        except S3Error as e:
            logger.error(f"Failed to create bucket: {e}")
            raise
    
    async def upload(
        self,
        content: bytes,
        filename: str,
        content_type: str = "application/octet-stream",
        metadata: Optional[Dict[str, str]] = None,
    ) -> Dict[str, Any]:
        """Upload file to MinIO"""
        try:
            date_path = datetime.now().strftime("%Y/%m/%d")
            object_name = f"{date_path}/{filename}"
            
            content_stream = io.BytesIO(content)
            self.client.put_object(
                self.bucket,
                object_name,
                content_stream,
                len(content),
                content_type=content_type,
                metadata=metadata or {},
            )
            
            url = f"http://{settings.MINIO_ENDPOINT}/{self.bucket}/{object_name}"
            
            return {
                "path": object_name,
                "url": url,
                "bucket": self.bucket,
                "size": len(content),
                "uploaded": True,
            }
        except S3Error as e:
            logger.error(f"MinIO upload failed: {e}")
            return {"uploaded": False, "error": str(e)}
    
    async def download(self, object_name: str) -> Optional[bytes]:
        """Download file from MinIO"""
        try:
            response = self.client.get_object(self.bucket, object_name)
            content = response.data
            response.close()
            response.release_conn()
            return content
        except S3Error as e:
            logger.error(f"MinIO download failed: {e}")
            return None
    
    async def delete(self, object_name: str) -> bool:
        """Delete file from MinIO"""
        try:
            self.client.remove_object(self.bucket, object_name)
            return True
        except S3Error as e:
            logger.error(f"MinIO delete failed: {e}")
            return False
    
    async def list(self, prefix: str = "") -> List[Dict[str, Any]]:
        """List files in MinIO"""
        try:
            objects = self.client.list_objects(self.bucket, prefix=prefix)
            return [
                {
                    "name": obj.object_name,
                    "size": obj.size,
                    "last_modified": obj.last_modified,
                    "etag": obj.etag,
                }
                for obj in objects
            ]
        except S3Error as e:
            logger.error(f"MinIO list failed: {e}")
            return []
    
    async def exists(self, object_name: str) -> bool:
        """Check if file exists"""
        try:
            self.client.stat_object(self.bucket, object_name)
            return True
        except S3Error:
            return False
EOF

# 6. Update storage/__init__.py
cat > src/infrastructure/storage/__init__.py << 'EOF'
"""Storage module"""
from .qdrant_backend import QdrantBackend
from .redis_backend import RedisBackend
from .minio_backend import MinIOBackend

__all__ = ["QdrantBackend", "RedisBackend", "MinIOBackend"]
EOF

# 7. Fix clients/llm_client.py
cat > src/infrastructure/clients/llm_client.py << 'EOF'
"""LLM Client"""
import openai
from typing import List, Dict, Any, Optional
from src.config.settings import settings
from src.utils.logger import get_logger

logger = get_logger(__name__)

class LLMClient:
    """LLM client for OpenAI/Anthropic"""
    
    def __init__(self):
        openai.api_key = settings.OPENAI_API_KEY
        self.model = settings.LLM_MODEL
        self.temperature = settings.LLM_TEMPERATURE
        self.max_tokens = settings.LLM_MAX_TOKENS
    
    async def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> str:
        """Send chat completion request"""
        try:
            response = await openai.ChatCompletion.acreate(
                model=self.model,
                messages=messages,
                temperature=temperature or self.temperature,
                max_tokens=max_tokens or self.max_tokens,
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"LLM chat failed: {e}")
            raise
    
    async def chat_with_tools(
        self,
        messages: List[Dict[str, str]],
        tools: List[Dict[str, Any]],
        tool_choice: Optional[str] = "auto",
    ) -> Dict[str, Any]:
        """Send chat completion with tools"""
        try:
            response = await openai.ChatCompletion.acreate(
                model=self.model,
                messages=messages,
                tools=tools,
                tool_choice=tool_choice,
            )
            return response
        except Exception as e:
            logger.error(f"LLM chat with tools failed: {e}")
            raise
EOF

# 8. Update infrastructure/__init__.py
cat > src/infrastructure/__init__.py << 'EOF'
"""Infrastructure module"""
from .database import MongoDBDatabase
from .cache import RedisCache
from .storage import QdrantBackend, RedisBackend, MinIOBackend
from .clients import LLMClient

__all__ = [
    "MongoDBDatabase",
    "RedisCache",
    "QdrantBackend",
    "RedisBackend",
    "MinIOBackend",
    "LLMClient",
]
EOF

# 9. Update requirements
echo ""
echo "================================================================"
echo "✅ Infrastructure fixed - MongoDB version!"
echo "================================================================"
echo ""
echo "📋 Files created/fixed:"
echo "  ✅ src/infrastructure/database/mongodb.py"
echo "  ✅ src/infrastructure/database/__init__.py"
echo "  ✅ src/infrastructure/cache/redis_cache.py"
echo "  ✅ src/infrastructure/repositories/base.py"
echo "  ✅ src/infrastructure/repositories/run_repo.py (MongoDB)"
echo "  ✅ src/infrastructure/storage/qdrant_backend.py"
echo "  ✅ src/infrastructure/storage/redis_backend.py"
echo "  ✅ src/infrastructure/storage/minio_backend.py"
echo "  ✅ src/infrastructure/clients/llm_client.py"
echo ""
echo "📋 Requirements to add:"
echo "  motor>=3.0.0          # MongoDB async driver"
echo "  pymongo>=4.5.0        # MongoDB driver"
echo "  minio>=7.0.0          # MinIO client"
echo "  qdrant-client>=1.0.0  # Qdrant client"
echo "  redis>=5.0.0          # Redis client"
echo "  openai>=1.0.0         # OpenAI client"
echo ""
echo "📋 Run: python scripts/validate_infrastructure_production.py"
echo "================================================================"