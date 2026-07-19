"""Input validation and sanitization utilities."""
from __future__ import annotations

import re


def validate_query(query: str) -> None:
    """Validate query content and length."""
    if not query:
        raise ValueError("Query cannot be empty")
    if len(query) > 10000:
        raise ValueError("Query exceeds maximum allowed length of 10000 characters")


def sanitize_input(text: str) -> str:
    """Basic input sanitization (strip whitespace, normalize whitespace)."""
    if not text:
        return ""
    # Strip leading/trailing whitespace
    text = text.strip()
    # Normalize internal whitespace
    text = re.sub(r"\s+", " ", text)
    return text


def is_safe_url(url: str) -> bool:
    """Validate URL safety (must be HTTP/HTTPS, no private IPs)."""
    # Simple regex check for http/https
    if not re.match(r"^https?://[^\s/$.?#].[^\s]*$", url):
        return False
    # Avoid local/private loops in production
    private_patterns = [
        r"localhost",
        r"127\.0\.0\.1",
        r"10\.\d+\.\d+\.\d+",
        r"192\.168\.\d+\.\d+",
        r"172\.(1[6-9]|2\d|3[0-1])\.\d+\.\d+"
    ]
    for pattern in private_patterns:
        if re.search(pattern, url):
            return False
    return True
