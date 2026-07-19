#!/bin/bash
# scripts/cleanup_writer_agent.sh

echo "================================================================"
echo "🧹 CLEANING UP WRITER AGENT"
echo "================================================================"

cd src/agents/writer || exit

# 1. Xóa các folder không cần thiết
echo "🗑️ Removing unnecessary folders..."
rm -rf __pycache__
rm -rf clients
rm -rf config
rm -rf eval
rm -rf models
rm -rf monitoring
rm -rf prompts
rm -rf repositories

# 2. Kiểm tra templates (giữ lại nếu có nội dung)
if [ -d "templates" ]; then
    if [ -z "$(ls -A templates)" ]; then
        rm -rf templates
        echo "  ✅ Removed empty templates/"
    else
        echo "  ✅ Keeping templates/ (has content)"
    fi
fi

# 3. Kiểm tra tools (giữ lại)
if [ -d "tools" ]; then
    echo "  ✅ Keeping tools/ (has content)"
fi

# 4. Liệt kê cấu trúc sau khi dọn
echo ""
echo "📁 Writer Agent structure after cleanup:"
ls -la

echo ""
echo "================================================================"
echo "✅ Cleanup complete!"
echo "================================================================"