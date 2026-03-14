# Heritage Journey - 世界遗产浏览器

一个用于浏览、记录和管理全球世界遗产的个人工具。

## ✨ 功能特性

### 🏛️ 世界遗产浏览器
- 浏览全球 1,200+ 处世界遗产
- 支持按国家、类别、年份等多维度筛选
- 标记已到访的遗产，记录访问日期
- 国家统计视图，查看各国遗产分布

## 🚀 快速开始

### 环境要求
- Python 3.10+
- Node.js 18+
- pnpm（推荐）或 npm

### 安装

```bash
# 克隆项目
git clone https://github.com/SummerSolstice622/heritage_journey.git
cd heritage_journey

# 一键安装（推荐）
./setup.sh

# 或手动安装
# 后端
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 前端
cd ../frontend
pnpm install
```

### 配置

创建 `.env` 文件：

```env
# 数据库配置
DB_TYPE=sqlite
DB_PATH=./life_track.db
```

### 启动

```bash
# 一键启动
./start.sh

# 或分别启动
# 后端
cd backend
python -m uvicorn main:app --reload --port 5001

# 前端
cd frontend
pnpm dev
```

访问 http://localhost:5173

## 📁 项目结构

```
heritage_journey/
├── backend/                # 后端代码
│   ├── common/             # 公共模块（日志等）
│   ├── heritage/           # 遗产模块
│   │   ├── services/       # 服务层
│   │   ├── db/             # 数据库层
│   │   └── ...
│   ├── db/                 # 数据库层
│   │   ├── base.py         # 基类定义
│   │   └── ...
│   ├── router.py           # API 路由
│   ├── models.py           # 数据模型
│   ├── schemas.py          # 请求/响应 Schema
│   ├── manager.py          # 业务管理器
│   ├── builder.py          # 数据构建器
│   ├── cache.py            # 缓存管理
│   ├── excel_utils.py      # Excel 导入导出工具
│   ├── exceptions.py       # 异常定义
│   └── main.py             # 应用入口
├── frontend/               # 前端代码
│   ├── src/                #
│   │   ├── components/     # 组件库
│   │   ├── composables/    # 组合式 API
│   │   ├── App.vue         # 主应用组件
│   │   ├── api.js          # API 请求
│   │   └── ...
│   ├── index.html          # 入口 HTML
│   ├── package.json        # 依赖配置
│   ├── vite.config.js      # Vite 配置
│   └── tests/              # 测试文件
├── logs/                   # 日志目录
└── ...
```

## 🔧 技术栈

### 后端
- **FastAPI** - 高性能异步 Web 框架
- **SQLite / Supabase** - 数据存储
- **httpx** - 异步 HTTP 客户端
- **requests** - HTTP 客户端

### 前端
- **Vue 3** - 渐进式 JavaScript 框架
- **Vite** - 下一代前端构建工具
- **Element Plus** - Vue 3 组件库
- **Axios** - HTTP 客户端
- **Leaflet** - 地图库（世界遗产地图展示）

## 📖 API 文档

启动后端后访问：
- Swagger UI: http://localhost:5001/docs
- ReDoc: http://localhost:5001/redoc

## 📝 更新日志

### v1.0.0 (2024-12)
- 🎉 初始版本发布
- 世界遗产浏览器功能
- 按国家、类别、年份筛选
- 访问记录和统计功能

## 📄 许可证

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！
