"""API Key authentication"""
import secrets
import hashlib
from typing import Optional
from datetime import datetime, timedelta
from src.config.settings import settings


def generate_api_key() -> tuple:
    """Generate a new API key"""
    key = secrets.token_urlsafe(32)
    key_id = key[:8]
    key_secret = key[8:]
    return key_id, key_secret, key


def hash_api_key(key: str) -> str:
    """Hash API key for storage"""
    return hashlib.sha256(key.encode()).hexdigest()


def get_api_key_from_header(authorization: Optional[str]) -> Optional[str]:
    """Extract API key from Authorization header"""
    if not authorization:
        return None
    
    # Bearer <key>
    if authorization.startswith("Bearer "):
        return authorization[7:]
    
    # Direct key
    return authorization


def verify_internal_api_key(key: str) -> bool:
    """Verify internal service API key"""
    internal_key = getattr(settings, "INTERNAL_API_KEY", None)
    if not internal_key:
        return False
    return key == internal_key
