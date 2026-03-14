#!/bin/bash
# 后端启动脚本 - 确保从正确的目录运行且有正确的环境变量

# 获取脚本所在目录（项目根目录）
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$SCRIPT_DIR"
BACKEND_DIR="$PROJECT_ROOT/backend"

# 打印启动信息
echo "=========================================="
echo "Heritage Journey Backend Startup"
echo "=========================================="
echo "Project Root: $PROJECT_ROOT"
echo "Backend Dir: $BACKEND_DIR"

# 检查数据库文件
DB_FILE="$PROJECT_ROOT/life_track.db"
if [ ! -f "$DB_FILE" ]; then
    echo "❌ Error: Database file not found: $DB_FILE"
    echo "Please ensure life_track.db exists in the project root directory."
    exit 1
fi
echo "✓ Database file found: $DB_FILE"

# 检查虚拟环境
VENV_DIR="$PROJECT_ROOT/venv"
if [ ! -d "$VENV_DIR" ]; then
    echo "❌ Error: Virtual environment not found: $VENV_DIR"
    exit 1
fi
echo "✓ Virtual environment found"

# 激活虚拟环境
source "$VENV_DIR/bin/activate"
echo "✓ Virtual environment activated"

# 设置环境变量
export DB_PATH="$DB_FILE"
export PYTHONPATH="$PROJECT_ROOT:$BACKEND_DIR"

echo "✓ Environment variables set:"
echo "  DB_PATH=$DB_PATH"
echo "  PYTHONPATH=$PYTHONPATH"

# 更改到项目根目录
cd "$PROJECT_ROOT"
echo "✓ Changed directory to: $(pwd)"

echo ""
echo "Starting FastAPI server..."
echo "==========================================\n"

# 启动 FastAPI 服务
# 使用 -m uvicorn 确保使用激活的虚拟环境中的模块
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
