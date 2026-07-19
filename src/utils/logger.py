"""
Logger - Simple logger wrapper
"""

import logging
import sys
from typing import Optional


def get_logger(name: str = "app") -> logging.Logger:
    """Get logger instance"""
    logger = logging.getLogger(name)
    
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    
    return logger


def setup_logger(name: str = "app", level: str = "INFO") -> logging.Logger:
    """Setup logger with level"""
    logger = get_logger(name)
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))
    return logger
