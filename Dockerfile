# AI OS - Unified Base Image
FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl build-essential \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy dependency requirements
COPY pyproject.toml README.md ./

# Install all project dependencies (including optional UI deps)
RUN pip install --no-cache-dir pip --upgrade \
    && pip install --no-cache-dir -e .[all]

# Copy source code and config
COPY src/ ./src/
COPY config/ ./config/

# Set Python Path
ENV PYTHONPATH=/app
