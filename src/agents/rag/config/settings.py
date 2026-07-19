from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Toàn bộ config đọc từ biến môi trường hoặc file .env.
    Thứ tự ưu tiên: env var > .env file > default value.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",  
        env_prefix="RAG_"  # 👈 Thêm dòng này để specify environment variable prefix
    )

    # ------------------------------------------------------------------
    # App
    # ------------------------------------------------------------------
    app_env: Literal["development", "staging", "production"] = "development"
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    log_level: str = "INFO"

    # ------------------------------------------------------------------
    # Qdrant
    # ------------------------------------------------------------------
    qdrant_host: str = "localhost"
    qdrant_port: int = 6333
    qdrant_grpc_port: int = 6334
    qdrant_api_key: str | None = None
    qdrant_use_grpc: bool = False
    collection_name: str = "documents"

    # ------------------------------------------------------------------
    # Embedding (local model)
    # ------------------------------------------------------------------
    embedding_model_name: str = "BAAI/bge-m3"
    embedding_dim: int = 1024
    embedding_device: Literal["cpu", "cuda", "mps"] = "cpu"
    embedding_batch_size: int = 32

    # ------------------------------------------------------------------
    # Ingest
    # ------------------------------------------------------------------
    data_dir: str = "./data/documents"
    max_chunk_size: int = 512
    batch_size: int = 64

    # ------------------------------------------------------------------
    # Sparse (hybrid search)
    # ------------------------------------------------------------------
    sparse_model_name: str = "prithivida/Splade_PP_en_v1"

    # ------------------------------------------------------------------
    # Retrieve
    # ------------------------------------------------------------------
    retrieval_top_k: int = 20          # lấy từ Qdrant
    rerank_top_k: int = 5              # sau rerank trả về
    reranker_model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"
    score_threshold: float = 0.0

    # ------------------------------------------------------------------
    # Redis (ARQ job queue + rate limiting)
    # ------------------------------------------------------------------
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_password: str | None = None
    redis_db: int = 0

    # ------------------------------------------------------------------
    # Auth (internal service-to-service)
    # ------------------------------------------------------------------
    internal_api_key: str = Field(
        default=...,                   # bắt buộc — không có thì không start được
        description="Shared secret giữa Gateway/Agent và RAG service",
    )
    jwt_secret: str | None = None      # nếu dùng JWT thay vì API key
    jwt_algorithm: str = "HS256"

    # ------------------------------------------------------------------
    # Rate limiting
    # ------------------------------------------------------------------
    rate_limit_enabled: bool = True
    rate_limit_requests: int = 100     # requests
    rate_limit_window: int = 60        # per N seconds

    # ------------------------------------------------------------------
    # Validators
    # ------------------------------------------------------------------

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        allowed = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        upper = v.upper()
        if upper not in allowed:
            raise ValueError(f"log_level must be one of {allowed}")
        return upper

    @field_validator("embedding_dim")
    @classmethod
    def validate_embedding_dim(cls, v: int) -> int:
        if v <= 0:
            raise ValueError("embedding_dim must be positive")
        return v

    @model_validator(mode="after")
    def validate_production_requirements(self) -> Settings:
        """Một số field bắt buộc phải set khi chạy production."""
        if self.app_env == "production":
            if not self.qdrant_api_key:
                raise ValueError("qdrant_api_key is required in production")
            if not self.jwt_secret and not self.internal_api_key:
                raise ValueError(
                    "jwt_secret or internal_api_key is required in production"
                )
        return self

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @property
    def qdrant_url(self) -> str:
        return f"http://{self.qdrant_host}:{self.qdrant_port}"

    @property
    def redis_url(self) -> str:
        if self.redis_password:
            return f"redis://:{self.redis_password}@{self.redis_host}:{self.redis_port}/{self.redis_db}"
        return f"redis://{self.redis_host}:{self.redis_port}/{self.redis_db}"

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """
    Singleton — gọi bao nhiêu lần cũng chỉ parse .env 1 lần.
    Dùng trong FastAPI Depends: Depends(get_settings)
    """
    return Settings()

