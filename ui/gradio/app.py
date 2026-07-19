"""Gradio UI for Multi-Agent Platform (Gradio 6.0 compatible)"""

import sys
import requests
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import gradio as gr

API_URL = "http://localhost:8000/v1/chat"  # KHÔNG có /api
API_KEY = "dev-api-key-123"


def chat_with_agent(message, history, user_id):
    """Gọi API chat"""
    if not message or not message.strip():
        return history
    
    history = history or []
    
    # Gradio 6.0 uses list of dicts with role/content
    if isinstance(history, list) and len(history) > 0 and isinstance(history[0], list):
        # Convert old format to new
        new_history = []
        for item in history:
            if isinstance(item, list) and len(item) == 2:
                new_history.append({"role": "user", "content": item[0]})
                if item[1]:
                    new_history.append({"role": "assistant", "content": item[1]})
        history = new_history
    
    history.append({"role": "user", "content": message})
    
    try:
        response = requests.post(
            API_URL,
            json={
                "message": message,
                "user_id": user_id or "user_123",
                "session_id": "gradio_session",
                "context": {"source": "gradio"}
            },
            headers={"Authorization": f"Bearer {API_KEY}"},
            timeout=60
        )
        
        if response.status_code == 200:
            data = response.json()
            answer = data.get("message", "No response")
            history.append({"role": "assistant", "content": answer})
        else:
            history.append({"role": "assistant", "content": f"❌ Error: {response.status_code}"})
            
    except Exception as e:
        history.append({"role": "assistant", "content": f"❌ Error: {str(e)}"})
    
    return history


def create_ui():
    """Tạo UI"""
    with gr.Blocks(title="Multi-Agent Platform") as demo:
        gr.Markdown("""
        # 🤖 Multi-Agent Platform
        ### Research → Writer → Editor → Evaluator → Critic
        """)
        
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
        
        with gr.Row():
            user_id = gr.Textbox(label="User ID", value="user_123", scale=2)
        
        # Gradio 6.0: Chatbot không có type parameter
        chatbot = gr.Chatbot(
            label="Conversation",
            height=400,
        )
        
        msg = gr.Textbox(
            label="Message",
            placeholder="Nhập câu hỏi...",
            lines=2
        )
        
        with gr.Row():
            send_btn = gr.Button("🚀 Send", variant="primary")
            clear_btn = gr.Button("🗑️ Clear")
        
        def respond(message, history, uid):
            return chat_with_agent(message, history, uid)
        
        def clear():
            return []
        
        send_btn.click(
            respond,
            inputs=[msg, chatbot, user_id],
            outputs=[chatbot]
        )
        
        msg.submit(
            respond,
            inputs=[msg, chatbot, user_id],
            outputs=[chatbot]
        )
        
        clear_btn.click(clear, inputs=[], outputs=[chatbot])
        
        with gr.Accordion("📖 Hướng dẫn", open=False):
            gr.Markdown("""
            ### Ví dụ:
            - "Viết bài về AI trong giáo dục"
            - "Tìm hiểu về xu hướng công nghệ 2024"
            - "Chỉnh sửa đoạn văn sau..."
            """)
    
    return demo


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=7860)
    args = parser.parse_args()
    
    demo = create_ui()
    demo.launch(
        server_name=args.host,
        server_port=args.port,
        share=False,
        debug=True,
    )
