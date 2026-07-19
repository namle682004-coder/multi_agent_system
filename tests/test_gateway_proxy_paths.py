from src.gateway.proxy.base import build_target_url


def test_rag_proxy_uses_api_v1_prefix():
    assert build_target_url("http://rag", "rag", "chat") == "http://rag/api/v1/chat"


def test_research_proxy_keeps_research_prefix():
    assert build_target_url("http://research", "research", "status/123") == "http://research/api/v1/research/status/123"


def test_files_proxy_uses_files_prefix():
    assert build_target_url("http://files", "files", "upload") == "http://files/api/v1/files/upload"
