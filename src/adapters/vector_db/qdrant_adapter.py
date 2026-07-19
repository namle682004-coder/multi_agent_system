"""
Qdrant Adapter - Qdrant vector database integration
"""

import uuid
from typing import List, Dict, Any, Optional, Union
from qdrant_client import QdrantClient
from qdrant_client.http import models
from src.core.interfaces.adapters.vector import IVectorProvider
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


class QdrantAdapter(IVectorProvider):
    """Qdrant vector database adapter"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.client = QdrantClient(
            url=config.get("url", "http://localhost:6333"),
            api_key=config.get("api_key"),
        )
        self.collection = config.get("collection", "documents")
        self._ensure_collection()
    
    def _ensure_collection(self):
        """Ensure collection exists"""
        try:
            collections = self.client.get_collections().collections
            if not any(c.name == self.collection for c in collections):
                self.client.create_collection(
                    collection_name=self.collection,
                    vectors_config=models.VectorParams(
                        size=self.config.get("vector_size", 384),
                        distance=models.Distance.COSINE,
                    )
                )
                logger.info(f"Created collection: {self.collection}")
        except Exception as e:
            logger.error(f"Failed to create collection: {e}")
            raise
    
    async def search(self, vector: List[float], limit: int = 10, **kwargs) -> List[Dict[str, Any]]:
        """Search similar vectors"""
        try:
            results = self.client.search(
                collection_name=self.collection,
                query_vector=vector,
                limit=limit,
                with_payload=True,
            )
            return [
                {
                    "id": hit.id,
                    "score": hit.score,
                    "payload": hit.payload,
                }
                for hit in results
            ]
        except Exception as e:
            logger.error(f"Qdrant search failed: {e}")
            raise
    
    async def insert(self, vector: List[float], payload: Dict[str, Any], **kwargs) -> str:
        """Insert vector with payload"""
        try:
            point_id = str(uuid.uuid4())
            self.client.upsert(
                collection_name=self.collection,
                points=[
                    models.PointStruct(
                        id=point_id,
                        vector=vector,
                        payload=payload,
                    )
                ]
            )
            return point_id
        except Exception as e:
            logger.error(f"Qdrant insert failed: {e}")
            raise
    
    async def delete(self, vector_id: str) -> bool:
        """Delete vector by ID"""
        try:
            self.client.delete(
                collection_name=self.collection,
                points_selector=models.PointIdsList(points=[vector_id])
            )
            return True
        except Exception as e:
            logger.error(f"Qdrant delete failed: {e}")
            return False

    async def update(self, vector_id: str, vector: List[float], payload: Dict[str, Any], **kwargs) -> bool:
        """Update vector by ID"""
        try:
            self.client.upsert(
                collection_name=self.collection,
                points=[
                    models.PointStruct(
                        id=vector_id,
                        vector=vector,
                        payload=payload,
                    )
                ]
            )
            return True
        except Exception as e:
            logger.error(f"Qdrant update failed: {e}")
            return False
