#!/bin/bash
# 启动世界遗产网站（前后端）

# 获取脚本所在目录
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

echo "🚀 启动世界遗产浏览器..."
echo ""

# 检查是否已有数据库
if [ ! -f "heritage.db" ]; then
    echo "📊 数据库不存在，正在创建并导入数据..."
    ./.venv/bin/python import_data.py
    echo ""
fi

# 启动后端 (FastAPI + Uvicorn)
echo "🔧 启动后端服务 (FastAPI) - http://localhost:5001"
.venv/bin/uvicorn backend.main:app --host 127.0.0.1 --port 5001 --reload &
BACKEND_PID=$!

sleep 3

# 启动前端
echo "🎨 启动前端开发服务 (Vite) - http://localhost:5173"
cd frontend && npm run dev &
FRONTEND_PID=$!

echo ""
echo "✅ 两个服务都已启动！"
echo "   - 前端: http://localhost:5173"
echo "   - 后端: http://localhost:5001"
echo ""
echo "按 Ctrl+C 停止服务..."

# 等待进程
wait
