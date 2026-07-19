#!/usr/bin/env python3
"""Entry point for Multi-Agent Platform"""
import os
import uvicorn
from src.gateway.app import create_app

ENV = os.getenv("ENV", "development")
app = create_app(ENV)

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=(ENV == "development"),
    )
