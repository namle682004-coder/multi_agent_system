from .base import BaseGatewayConfig

class DevelopmentGatewayConfig(BaseGatewayConfig):
    debug: bool = True
    log_level: str = "DEBUG"
    rate_limit_per_minute: int = 1000
    enable_human_loop: bool = True
    llm_model: str = "ollama/llama2"
    db_url: str = "sqlite:///./data/dev.db"
