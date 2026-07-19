from .base import BaseGatewayConfig

class ProductionGatewayConfig(BaseGatewayConfig):
    debug: bool = False
    log_level: str = "WARNING"
    rate_limit_per_minute: int = 50
    enable_human_loop: bool = False
    llm_model: str = "gpt-4"
    db_url: str = "postgresql://user:pass@prod-db:5432/agent"
