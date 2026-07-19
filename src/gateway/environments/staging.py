from .base import BaseGatewayConfig

class StagingGatewayConfig(BaseGatewayConfig):
    debug: bool = True
    log_level: str = "DEBUG"
    rate_limit_per_minute: int = 200
    enable_human_loop: bool = True
    llm_model: str = "gpt-3.5-turbo"
    db_url: str = "postgresql://user:pass@staging-db:5432/agent"
