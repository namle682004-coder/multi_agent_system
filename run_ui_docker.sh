#!/bin/bash
# Chạy UI với Docker

echo "🐳 Starting Gradio UI with Docker..."

# Build image
docker compose -f ui/docker-compose.ui.yml up -d --build

# Show logs
docker compose -f ui/docker-compose.ui.yml logs -f
