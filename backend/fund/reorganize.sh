#!/bin/bash

# Fund Backend 目录重组脚本
# 将分散的文件整理到合理的目录结构中

set -e

FUND_DIR="/Users/wangchao/Downloads/life_tracker/backend/fund"
cd "$FUND_DIR"

echo "开始重组 fund backend 目录结构..."

# 1. 创建新目录
mkdir -p core
mkdir -p utils
mkdir -p api

# 2. 移动文件到 core/ (核心业务逻辑)
echo "移动核心文件到 core/..."
mv manager.py core/
mv cache.py core/
mv container.py core/

# 3. 移动文件到 utils/ (工具类)
echo "移动工具文件到 utils/..."
mv excel_utils.py utils/
mv return_calculator.py utils/
mv index_config.py utils/

# 4. 移动文件到 api/ (外部API客户端)
echo "移动API客户端到 api/..."
mv east_money.py api/

# 5. 创建 __init__.py 文件
touch core/__init__.py
touch utils/__init__.py
touch api/__init__.py

# 6. 删除废弃文件
echo "删除废弃文件..."
rm -f processor.py

echo "目录重组完成！"
echo ""
echo "新的目录结构："
echo "fund/"
echo "├── __init__.py"
echo "├── models.py          # 数据模型"
echo "├── schemas.py         # API模型"
echo "├── builder.py         # 数据构建器"
echo "├── exceptions.py      # 异常定义"
echo "├── config/            # 配置文件"
echo "│   └── index_config.json"
echo "├── core/              # 核心业务逻辑"
echo "│   ├── __init__.py"
echo "│   ├── manager.py"
echo "│   ├── cache.py"
echo "│   └── container.py"
echo "├── services/          # 服务层"
echo "│   ├── __init__.py"
echo "│   ├── loader.py"
echo "│   ├── query.py"
echo "│   ├── detail.py"
echo "│   └── filter_options.py"
echo "├── api/               # 外部API客户端"
echo "│   ├── __init__.py"
echo "│   └── east_money.py"
echo "└── utils/             # 工具类"
echo "    ├── __init__.py"
echo "    ├── excel_utils.py"
echo "    ├── return_calculator.py"
echo "    └── index_config.py"
