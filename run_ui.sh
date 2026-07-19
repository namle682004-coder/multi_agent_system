#!/bin/bash
# Chạy UI

echo "🚀 Starting Gradio UI..."

# Activate venv
source .venv/bin/activate

# Install dependencies
pip install -q gradio httpx

# Run UI
python -m ui.gradio.app
