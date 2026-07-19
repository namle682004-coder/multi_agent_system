"""Token counting utilities — tiktoken with word-count fallback."""
from __future__ import annotations

from typing import Any

# ── Token cost table (per 1K tokens, USD) ──────────────────────────────────
TOKEN_COSTS: dict[str, dict[str, float]] = {
    "gpt-4o": {"input": 0.005, "output": 0.015},
    "gpt-4o-mini": {"input": 0.00015, "output": 0.0006},
    "gpt-4-turbo": {"input": 0.01, "output": 0.03},
    "gpt-3.5-turbo": {"input": 0.0005, "output": 0.0015},
    "claude-3-5-sonnet": {"input": 0.003, "output": 0.015},
    "claude-3-haiku": {"input": 0.00025, "output": 0.00125},
    "gemini-1.5-pro": {"input": 0.00125, "output": 0.005},
    "default": {"input": 0.001, "output": 0.002},
}

# ── Tiktoken (optional) ────────────────────────────────────────────────────
try:
    import tiktoken as _tiktoken

    def _tiktoken_count(text: str, model: str) -> int:
        try:
            enc = _tiktoken.encoding_for_model(model)
        except KeyError:
            enc = _tiktoken.get_encoding("cl100k_base")
        return len(enc.encode(text))

    _has_tiktoken = True
except ImportError:
    _has_tiktoken = False


def _fallback_count(text: str) -> int:
    """Estimate tokens from word count × 1.3 (rough BPE approximation)."""
    return int(len(text.split()) * 1.3)


def count_tokens(text: str, model: str = "gpt-4o") -> int:
    """Count tokens in a string for a given model.

    Uses tiktoken if installed, otherwise falls back to word-count estimate.
    """
    if not text:
        return 0
    if _has_tiktoken:
        return _tiktoken_count(text, model)
    return _fallback_count(text)


def count_messages_tokens(messages: list[dict[str, Any]], model: str = "gpt-4o") -> int:
    """Count tokens for a list of chat messages (OpenAI format)."""
    total = 0
    for msg in messages:
        total += count_tokens(msg.get("content", ""), model)
        total += count_tokens(msg.get("role", ""), model)
        total += 4  # message overhead per turn
    total += 2  # reply priming
    return total


def estimate_cost(
    input_tokens: int,
    output_tokens: int = 0,
    model: str = "gpt-4o",
) -> float:
    """Estimate USD cost for a given token usage.

    Returns cost in USD (float, e.g. 0.00123).
    """
    prices = TOKEN_COSTS.get(model, TOKEN_COSTS["default"])
    return (input_tokens * prices["input"] + output_tokens * prices["output"]) / 1000
