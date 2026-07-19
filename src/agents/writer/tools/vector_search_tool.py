from __future__ import annotations
"""Vector Search Tool - Tìm kiếm vector trong Qdrant"""

from typing import Optional, List, Dict, Any
from loguru import logger


class VectorSearchTool:
    """Tool for vector search operations"""
    
    def __init__(
        self,
        url: str = "http://localhost:6333",
        api_key: Optional[str] = None,
        default_collection: str = "writer_documents",
        vector_size: int = 384,
    ):
        self.url = url
        self.api_key = api_key
        self.default_collection = default_collection
        self.vector_size = vector_size
        self._client = None
        self._connected = False
        
        # Try to connect
        try:
            from qdrant_client import QdrantClient
            self._client = QdrantClient(
                url=url,
                api_key=api_key,
                timeout=60,
            )
            self._connected = True
            logger.info(f"✅ VectorSearchTool connected to Qdrant: {url}")
        except Exception as e:
            logger.warning(f"⚠️ VectorSearchTool: Qdrant not available: {e}")
            self._client = None
    
    async def search(
        self,
        query: str,
        collection: Optional[str] = None,
        top_k: int = 5,
        filter: Optional[Dict[str, Any]] = None,
        query_vector: Optional[List[float]] = None,
    ) -> List[Dict[str, Any]]:
        """
        Search vector database
        
        Args:
            query: Text query (will be embedded if no query_vector provided)
            collection: Collection name (default: writer_documents)
            top_k: Number of results
            filter: Filter conditions
            query_vector: Pre-computed query vector
        
        Returns:
            List of search results with content and metadata
        """
        if not self._connected or self._client is None:
            logger.warning("VectorSearchTool: Not connected to Qdrant")
            return self._mock_search(query, top_k)
        
        try:
            collection_name = collection or self.default_collection
            
            # If no query_vector, generate embedding
            if query_vector is None:
                query_vector = await self._generate_embedding(query)
            
            # Build filter if provided
            filter_condition = None
            if filter:
                from qdrant_client.http import models
                conditions = []
                for key, value in filter.items():
                    conditions.append(
                        models.FieldCondition(
                            key=key,
                            match=models.MatchValue(value=value)
                        )
                    )
                filter_condition = models.Filter(must=conditions) if conditions else None
            
            # Search
            search_result = self._client.search(
                collection_name=collection_name,
                query_vector=query_vector,
                limit=top_k,
                query_filter=filter_condition,
                with_payload=True,
            )
            
            # Format results
            results = []
            for point in search_result:
                results.append({
                    "id": point.id,
                    "score": point.score,
                    "content": point.payload.get("content", ""),
                    "metadata": point.payload.get("metadata", {}),
                    "document_id": point.payload.get("document_id"),
                    "chunk_id": point.payload.get("chunk_id"),
                })
            
            return results
            
        except Exception as e:
            logger.error(f"Vector search failed: {e}")
            return self._mock_search(query, top_k)
    
    async def search_by_vector(
        self,
        vector: List[float],
        collection: Optional[str] = None,
        top_k: int = 5,
        filter: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        """Search by pre-computed vector"""
        return await self.search(
            query="",
            collection=collection,
            top_k=top_k,
            filter=filter,
            query_vector=vector,
        )
    
    async def upsert(
        self,
        documents: List[Dict[str, Any]],
        vectors: Optional[List[List[float]]] = None,
        collection: Optional[str] = None,
        batch_size: int = 100,
    ) -> bool:
        """
        Upsert documents to vector database
        
        Args:
            documents: List of documents with content and metadata
            vectors: Pre-computed vectors (optional, will generate if not provided)
            collection: Collection name
            batch_size: Batch size for upsert
        """
        if not self._connected or self._client is None:
            logger.warning("VectorSearchTool: Not connected to Qdrant")
            return False
        
        try:
            collection_name = collection or self.default_collection
            
            # Ensure collection exists
            await self._ensure_collection(collection_name)
            
            # Prepare points
            points = []
            for i, doc in enumerate(documents):
                # Get or generate vector
                if vectors and i < len(vectors):
                    vector = vectors[i]
                else:
                    vector = await self._generate_embedding(doc.get("content", ""))
                
                point = {
                    "id": doc.get("id", f"doc_{i}"),
                    "vector": vector,
                    "payload": {
                        "content": doc.get("content", ""),
                        "metadata": doc.get("metadata", {}),
                        "document_id": doc.get("document_id"),
                        "chunk_id": doc.get("chunk_id"),
                        "created_at": doc.get("created_at"),
                    }
                }
                points.append(point)
            
            # Upsert in batches
            for i in range(0, len(points), batch_size):
                batch = points[i:i+batch_size]
                self._client.upsert(
                    collection_name=collection_name,
                    points=batch,
                )
            
            logger.info(f"✅ Upserted {len(points)} documents to {collection_name}")
            return True
            
        except Exception as e:
            logger.error(f"Upsert failed: {e}")
            return False
    
    async def delete(
        self,
        ids: List[str],
        collection: Optional[str] = None,
    ) -> bool:
        """Delete documents from vector database"""
        if not self._connected or self._client is None:
            return False
        
        try:
            collection_name = collection or self.default_collection
            
            self._client.delete(
                collection_name=collection_name,
                points_selector=ids,
            )
            
            logger.info(f"✅ Deleted {len(ids)} documents from {collection_name}")
            return True
            
        except Exception as e:
            logger.error(f"Delete failed: {e}")
            return False
    
    async def delete_by_filter(
        self,
        filter: Dict[str, Any],
        collection: Optional[str] = None,
    ) -> int:
        """Delete documents by filter"""
        if not self._connected or self._client is None:
            return 0
        
        try:
            collection_name = collection or self.default_collection
            
            # Build filter
            from qdrant_client.http import models
            conditions = []
            for key, value in filter.items():
                conditions.append(
                    models.FieldCondition(
                        key=key,
                        match=models.MatchValue(value=value)
                    )
                )
            filter_condition = models.Filter(must=conditions) if conditions else None
            
            # Delete
            result = self._client.delete(
                collection_name=collection_name,
                points_selector=filter_condition,
            )
            
            deleted_count = getattr(result, 'deleted_count', 0)
            logger.info(f"✅ Deleted {deleted_count} documents from {collection_name}")
            return deleted_count
            
        except Exception as e:
            logger.error(f"Delete by filter failed: {e}")
            return 0
    
    async def get_collection_info(self, collection: Optional[str] = None) -> Dict[str, Any]:
        """Get collection information"""
        if not self._connected or self._client is None:
            return {}
        
        try:
            collection_name = collection or self.default_collection
            
            info = self._client.get_collection(collection_name)
            
            return {
                "name": collection_name,
                "vectors_count": info.vectors_count,
                "points_count": info.points_count,
                "segments_count": info.segments_count,
                "status": info.status,
                "vector_size": info.config.params.vectors.size,
                "distance": info.config.params.vectors.distance,
            }
            
        except Exception as e:
            logger.error(f"Get collection info failed: {e}")
            return {}
    
    async def list_collections(self) -> List[str]:
        """List all collections"""
        if not self._connected or self._client is None:
            return []
        
        try:
            collections = self._client.get_collections()
            return [c.name for c in collections.collections]
        except Exception as e:
            logger.error(f"List collections failed: {e}")
            return []
    
    async def create_collection(
        self,
        collection: Optional[str] = None,
        vector_size: Optional[int] = None,
        distance: str = "Cosine",
    ) -> bool:
        """Create new collection"""
        if not self._connected or self._client is None:
            return False
        
        try:
            collection_name = collection or self.default_collection
            size = vector_size or self.vector_size
            
            from qdrant_client.http import models
            self._client.create_collection(
                collection_name=collection_name,
                vectors_config=models.VectorParams(
                    size=size,
                    distance=models.Distance.COSINE,
                ),
            )
            
            logger.info(f"✅ Collection created: {collection_name}")
            return True
            
        except Exception as e:
            logger.error(f"Create collection failed: {e}")
            return False
    
    async def _ensure_collection(self, collection_name: str) -> None:
        """Ensure collection exists, create if not"""
        try:
            self._client.get_collection(collection_name)
        except Exception:
            await self.create_collection(collection_name)
    
    async def _generate_embedding(self, text: str) -> List[float]:
        """Generate embedding for text"""
        # Try to use embedding model
        try:
            # Option 1: Use Ollama embedding
            import httpx
            response = await httpx.post(
                "http://172.18.80.1:11434/api/embeddings",
                json={"model": "nomic-embed-text", "prompt": text},
                timeout=30.0,
            )
            if response.status_code == 200:
                data = response.json()
                return data.get("embedding", [])
        except Exception as e:
            logger.warning(f"Failed to generate embedding via Ollama: {e}")
        
        # Option 2: Use sentence-transformers (fallback)
        try:
            from sentence_transformers import SentenceTransformer
            model = SentenceTransformer('all-MiniLM-L6-v2')
            embedding = model.encode(text)
            return embedding.tolist()
        except Exception as e:
            logger.warning(f"Failed to generate embedding via sentence-transformers: {e}")
        
        # Final fallback: random vector
        import random
        return [random.random() for _ in range(self.vector_size)]
    
    def _mock_search(self, query: str, top_k: int) -> List[Dict[str, Any]]:
        """Mock search for development"""
        return [
            {
                "id": f"mock_{i}",
                "score": 0.9 - (i * 0.1),
                "content": f"Mock result {i+1} for query: {query[:50]}...",
                "metadata": {"source": "mock", "relevance": 0.9 - (i * 0.1)},
                "document_id": f"doc_{i}",
                "chunk_id": f"chunk_{i}",
            }
            for i in range(top_k)
        ]
    
    async def is_connected(self) -> bool:
        """Check connection status"""
        return self._connected
    
    async def close(self):
        """Close connection"""
        if self._client:
            self._client.close()
        self._connected = False
        logger.info("✅ VectorSearchTool closed")