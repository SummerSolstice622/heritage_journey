#!/bin/bash
# 项目安装和首次运行指南

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🌍 世界遗产浏览器 - 安装向导"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

PROJECT_DIR="/Users/wangchao/Downloads/heritage_journey"
cd "$PROJECT_DIR"

echo "📋 检查前置环境..."
echo ""

# 检查 Python
python_version=$(/Users/wangchao/Downloads/heritage_journey/.venv/bin/python --version 2>&1)
echo "✓ Python: $python_version"

# 检查 Node.js
if command -v node &> /dev/null; then
    node_version=$(node --version)
    npm_version=$(npm --version)
    echo "✓ Node.js: $node_version"
    echo "✓ npm: $npm_version"
else
    echo "❌ 未找到 Node.js，请安装 Node.js 18+"
    exit 1
fi

echo ""
echo "📦 检查依赖..."
echo ""

# 检查 Python 依赖
echo "检查 Python 依赖..."
/Users/wangchao/Downloads/heritage_journey/.venv/bin/pip list | grep -q Flask
if [ $? -eq 0 ]; then
    echo "✓ Python 依赖已安装"
else
    echo "📥 安装 Python 依赖..."
    /Users/wangchao/Downloads/heritage_journey/.venv/bin/pip install -r requirements.txt -q
    echo "✓ Python 依赖已安装"
fi

# 检查 npm 依赖
echo ""
if [ -d "frontend/node_modules" ]; then
    echo "✓ Node.js 依赖已安装"
else
    echo "📥 安装 Node.js 依赖..."
    cd frontend
    npm install -q
    cd ..
    echo "✓ Node.js 依赖已安装"
fi

echo ""
echo "💾 检查数据库..."
echo ""

if [ -f "heritage.db" ]; then
    count=$(sqlite3 heritage.db "SELECT COUNT(*) FROM sites;" 2>/dev/null)
    echo "✓ 数据库已存在，包含 $count 条记录"
else
    echo "📥 导入数据到数据库..."
    /Users/wangchao/Downloads/heritage_journey/.venv/bin/python import_data.py
    echo "✓ 数据库已创建"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ 所有检查完成！"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "现在您可以运行:"
echo "  bash start.sh"
echo ""
echo "或者分别启动:"
echo "  终端 1: /Users/wangchao/Downloads/heritage_journey/.venv/bin/python app.py"
echo "  终端 2: cd frontend && npm run dev"
echo ""
echo "然后访问: http://localhost:5173"
echo ""
