from __future__ import annotations
"""MinIO Storage Tool"""
import io
from typing import Dict, Any
from datetime import datetime
from minio import Minio
from minio.error import S3Error

from src.agents.base_tool import BaseTool
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)

class MinIOStorageTool(BaseTool):
    """Tool for storing files in MinIO (S3-compatible)"""
    
    def __init__(self, config: dict):
        self.config = config
        self.client = Minio(
            config.get("minio_endpoint", "localhost:9000"),
            access_key=config.get("minio_access_key", ""),
            secret_key=config.get("minio_secret_key", ""),
            secure=config.get("minio_secure", False)
        )
        self.bucket = config.get("minio_bucket", "documents")
        self._ensure_bucket()
    
    def _ensure_bucket(self):
        try:
            if not self.client.bucket_exists(self.bucket):
                self.client.make_bucket(self.bucket)
                logger.info(f"Created bucket: {self.bucket}")
        except S3Error as e:
            logger.error(f"Failed to create bucket: {e}")
    
    def get_name(self) -> str:
        return "minio_storage"
    
    def get_description(self) -> str:
        return "Store files in MinIO S3-compatible storage"
    
    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        content = params.get("content", "")
        filename = params.get("filename", "document.txt")
        metadata = params.get("metadata", {})
        
        date_path = datetime.now().strftime("%Y/%m/%d")
        path = f"{date_path}/{filename}"
        
        try:
            content_bytes = content.encode('utf-8')
            content_stream = io.BytesIO(content_bytes)
            
            self.client.put_object(
                self.bucket,
                path,
                content_stream,
                len(content_bytes),
                content_type="text/plain",
                metadata=metadata
            )
            
            url = f"http://{self.config.get('minio_endpoint', 'localhost:9000')}/{self.bucket}/{path}"
            logger.info(f"Stored file in MinIO: {path}")
            
            return {"path": path, "url": url, "bucket": self.bucket, "size": len(content_bytes), "stored": True}
            
        except S3Error as e:
            logger.error(f"MinIO storage failed: {e}")
            return {"stored": False, "error": str(e)}
