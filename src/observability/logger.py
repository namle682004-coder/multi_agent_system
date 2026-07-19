"""Structured JSON Logger using loguru."""
from __future__ import annotations

import sys
from contextlib import contextmanager
from typing import Any, Generator

from loguru import logger


def setup_logger(level: str = "INFO", json_format: bool = True) -> None:
    """Configure loguru logger for the application."""
    logger.remove()
    
    if json_format:
        logger.add(
            sys.stdout,
            format="{message}",
            level=level,
            serialize=True,
            enqueue=True,
        )
    else:
        logger.add(
            sys.stdout,
            format="<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
            level=level,
            enqueue=True,
        )


def get_logger(name: str) -> Any:
    """Get a logger instance bound with a name."""
    return logger.bind(name=name)


@contextmanager
def log_context(**kwargs: Any) -> Generator[None, None, None]:
    """Context manager to bind extra fields to the logger for a block of code."""
    with logger.contextualize(**kwargs):
        yield
