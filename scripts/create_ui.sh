#!/bin/bash
# scripts/create_ui.sh

echo "================================================================"
echo "🎨 CREATING UI FOLDER WITH COMPLETE CODE"
echo "================================================================"

# 1. Tạo cấu trúc thư mục
mkdir -p ui/gradio
mkdir -p ui/react/src/components
mkdir -p ui/react/src/services

# 2. Tạo UI config
cat > ui/gradio/config.py << 'EOF'
"""UI Configuration"""

import os

class UIConfig:
    """UI configuration"""
    
    API_URL: str = os.getenv("API_URL", "http://localhost:8000/api/v1")
    API_KEY: str = os.getenv("API_KEY", "dev-api-key-123")
    
    UI_HOST: str = os.getenv("UI_HOST", "0.0.0.0")
    UI_PORT: int = int(os.getenv("UI_PORT", "7860"))
    UI_TITLE: str = os.getenv("UI_TITLE", "Multi-Agent Platform")
    UI_SHARE: bool = os.getenv("UI_SHARE", "false").lower() == "true"
    
    THEME: str = os.getenv("UI_THEME", "soft")
    ENABLE_STREAMING: bool = os.getenv("ENABLE_STREAMING", "true").lower() == "true"
    ENABLE_HUMAN_LOOP: bool = os.getenv("ENABLE_HUMAN_LOOP", "false").lower() == "true"

config = UIConfig()
EOF

# 3. Tạo components
cat > ui/gradio/components.py << 'EOF'
"""UI Components"""

import gradio as gr

def create_chat_interface():
    """Tạo chat interface"""
    
    with gr.Blocks(theme=gr.themes.Soft(), title="Multi-Agent Platform") as demo:
        # Header
        gr.Markdown("""
        # 🤖 Multi-Agent Platform
        ### Hệ thống đa agent với: Research → Writer → Editor → Evaluator → Critic
        """)
        
        # Agent status
        with gr.Row():
            with gr.Column(scale=1):
                gr.Markdown("""
                **🟢 Agents:**
                - 📝 Writer
                - 🔍 Research  
                - ✏️ Editor
                - 📊 Evaluator
                - 🔄 Critic
                """)
            
            with gr.Column(scale=2):
                gr.Markdown("""
                **📋 Workflow:**
                1. Research → Tìm kiếm
                2. Writer → Viết bài
                3. Editor → Chỉnh sửa
                4. Evaluator → Đánh giá
                5. Critic → Phản biện
                """)
        
        # Chat area
        with gr.Row():
            with gr.Column(scale=4):
                chatbot = gr.Chatbot(
                    label="Conversation",
                    height=500,
                    show_copy_button=True,
                    avatar_images=(None, "🤖"),
                )
            
            with gr.Column(scale=1):
                user_id = gr.Textbox(
                    label="User ID",
                    value="user_123",
                    placeholder="Enter user ID"
                )
                
                with gr.Accordion("⚙️ Settings", open=False):
                    enable_stream = gr.Checkbox(
                        label="Enable Streaming",
                        value=True
                    )
                    show_steps = gr.Checkbox(
                        label="Show Agent Steps",
                        value=True
                    )
                
                clear_btn = gr.Button("🗑️ Clear Chat", variant="secondary", size="sm")
        
        # Input
        with gr.Row():
            msg = gr.Textbox(
                label="Message",
                placeholder="Nhập câu hỏi hoặc yêu cầu...",
                scale=9,
                lines=2,
            )
            send_btn = gr.Button("🚀 Send", variant="primary", scale=1)
        
        # Guide
        with gr.Accordion("📖 Hướng dẫn", open=False):
            gr.Markdown("""
            ### Ví dụ:
            - "Viết bài về AI trong giáo dục"
            - "Tìm hiểu về xu hướng công nghệ 2024"
            - "Chỉnh sửa đoạn văn sau..."
            """)
    
    return demo
EOF

# 4. Tạo handlers
cat > ui/gradio/handlers.py << 'EOF'
"""Event handlers"""

import httpx
from typing import List, Tuple

from .config import config


class ChatHandler:
    """Xử lý chat events"""
    
    def __init__(self):
        self.api_url = config.API_URL
        self.api_key = config.API_KEY
    
    async def process_message(
        self,
        message: str,
        history: List[List[str]],
        user_id: str,
        show_steps: bool = True,
    ) -> Tuple[List[List[str]], str]:
        """Process user message"""
        
        if not message or not message.strip():
            return history, ""
        
        history.append([message, None])
        
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    f"{self.api_url}/chat",
                    json={
                        "message": message,
                        "user_id": user_id or "user_123",
                        "session_id": "gradio_session",
                        "context": {"source": "gradio", "show_steps": show_steps}
                    },
                    headers={"Authorization": f"Bearer {self.api_key}"}
                )
                
                if response.status_code == 200:
                    data = response.json()
                    answer = data.get("message", "No response")
                    
                    if show_steps and data.get("metadata", {}).get("steps"):
                        steps = data["metadata"]["steps"]
                        answer += f"\n\n📊 *Steps: {steps}*"
                    
                    history[-1][1] = answer
                else:
                    history[-1][1] = f"❌ Error: {response.status_code}"
                    
        except Exception as e:
            history[-1][1] = f"❌ Error: {str(e)}"
        
        return history, ""
    
    async def clear_chat(self) -> List[List[str]]:
        return []
EOF

# 5. Tạo app.py
cat > ui/gradio/app.py << 'EOF'
"""Main Gradio Application"""

import gradio as gr
import asyncio

from .config import config
from .components import create_chat_interface
from .handlers import ChatHandler


handler = ChatHandler()


def create_app():
    demo = create_chat_interface()
    
    # Lấy components
    chatbot = demo.blocks["chatbot"]
    msg = demo.blocks["msg"]
    send_btn = demo.blocks["send_btn"]
    clear_btn = demo.blocks["clear_btn"]
    user_id = demo.blocks["user_id"]
    show_steps = demo.blocks["show_steps"]
    
    async def respond(message, history, uid, steps):
        return await handler.process_message(message, history, uid, steps)
    
    send_btn.click(
        respond,
        inputs=[msg, chatbot, user_id, show_steps],
        outputs=[chatbot, msg]
    )
    
    msg.submit(
        respond,
        inputs=[msg, chatbot, user_id, show_steps],
        outputs=[chatbot, msg]
    )
    
    async def clear():
        return await handler.clear_chat()
    
    clear_btn.click(clear, inputs=[], outputs=[chatbot])
    
    return demo


def run():
    demo = create_app()
    demo.launch(
        server_name=config.UI_HOST,
        server_port=config.UI_PORT,
        share=config.UI_SHARE,
    )


if __name__ == "__main__":
    run()
EOF

# 6. Tạo __init__.py
cat > ui/gradio/__init__.py << 'EOF'
"""Gradio UI package"""
from .app import run, create_app

__all__ = ["run", "create_app"]
EOF

# 7. Tạo requirements
cat > ui/requirements.ui.txt << 'EOF'
gradio>=4.0.0
httpx>=0.25.0
python-dotenv>=1.0.0
EOF

# 8. Tạo Dockerfile
cat > ui/Dockerfile.ui << 'EOF'
FROM python:3.11-slim

WORKDIR /app

COPY ui/requirements.ui.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY src /app/src
COPY ui/gradio /app/ui

ENV PYTHONPATH=/app
CMD ["python", "-m", "ui.gradio.app"]
EOF

# 9. Tạo docker-compose
cat > ui/docker-compose.ui.yml << 'EOF'
version: '3.8'

services:
  ui:
    build:
      context: ..
      dockerfile: ui/Dockerfile.ui
    container_name: gradio-ui
    restart: unless-stopped
    ports:
      - "7860:7860"
    environment:
      API_URL: http://gateway:8000/api/v1
      API_KEY: dev-api-key-123
    depends_on:
      - gateway
    networks:
      - internal

networks:
  internal:
    driver: bridge
EOF

# 10. Tạo script chạy UI
cat > run_ui.sh << 'EOF'
#!/bin/bash
# Chạy UI

echo "🚀 Starting Gradio UI..."

# Activate venv
source .venv/bin/activate

# Install dependencies
pip install -q gradio httpx

# Run UI
python -m ui.gradio.app
EOF

chmod +x run_ui.sh

# 11. Tạo script chạy UI với Docker
cat > run_ui_docker.sh << 'EOF'
#!/bin/bash
# Chạy UI với Docker

echo "🐳 Starting Gradio UI with Docker..."

# Build image
docker compose -f ui/docker-compose.ui.yml up -d --build

# Show logs
docker compose -f ui/docker-compose.ui.yml logs -f
EOF

chmod +x run_ui_docker.sh

# 12. Tạo README
cat > ui/README.md << 'EOF'
# Multi-Agent UI

## Cách chạy

### 1. Chạy local (Python)
```bash
./run_ui.sh
# hoặc
python -m ui.gradio.app